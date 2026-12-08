"""Explainable statistical and optional ML transaction anomaly detection."""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from scamelli.config import AnomalyConfig
from scamelli.core import TransactionRecord
from scamelli.risk.invoices import detect_duplicate_invoices_and_payments
from scamelli.risk.scoring import AuditResult, Finding, Severity, compute_audit_score


def _coerce_records(transactions: Any) -> list[TransactionRecord]:
    """Normalize CSV path, DataFrame, or iterable of dicts/TransactionRecord."""
    if isinstance(transactions, (str, Path)):
        from scamelli.analytics.loaders import load_transactions_from_file

        return load_transactions_from_file(transactions)

    # Optional Pandas DataFrame support without hard dependency
    if hasattr(transactions, "to_dict") and callable(transactions.to_dict):
        rows = transactions.to_dict(orient="records")
        return [_row_to_record(row, idx) for idx, row in enumerate(rows, start=1)]

    if isinstance(transactions, Iterable):
        out: list[TransactionRecord] = []
        for idx, item in enumerate(transactions, start=1):
            if isinstance(item, TransactionRecord):
                out.append(item)
            elif isinstance(item, dict):
                out.append(_row_to_record(item, idx))
            else:
                raise TypeError(f"Unsupported transaction item type: {type(item).__name__}")
        return out

    raise TypeError(f"Unsupported transactions input: {type(transactions).__name__}")


def _row_to_record(row: dict[str, Any], idx: int) -> TransactionRecord:
    tx_id = str(row.get("transaction_id") or row.get("id") or f"TXN-{idx:05d}")
    ts = row.get("timestamp") or row.get("date") or date.today()
    if isinstance(ts, str):
        ts = ts.strip()
        for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                ts = datetime.strptime(ts, fmt)
                break
            except ValueError:
                continue
    amt = row.get("amount", 0)
    # Support signed amounts if direction omitted
    direction = row.get("direction")
    if direction is None:
        dec_amt = Decimal(str(amt))
        if dec_amt < 0:
            direction = "debit"
            amt = abs(dec_amt)
        else:
            direction = str(row.get("type", "debit"))

    return TransactionRecord(
        transaction_id=tx_id,
        timestamp=ts,
        amount=abs(Decimal(str(amt))),
        currency=str(row.get("currency", "USD")),
        category=str(row.get("category", "general")),
        merchant=str(row.get("merchant") or row.get("description") or "unknown"),
        direction=str(direction),
        invoice_id=str(row["invoice_id"]) if row.get("invoice_id") else None,
        description=str(row.get("description", "")),
    )


def _median(vals: list[float]) -> float:
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    return s[mid] if n % 2 == 1 else (s[mid - 1] + s[mid]) / 2.0


def _mad(vals: list[float], med: float) -> float:
    devs = [abs(v - med) for v in vals]
    return _median(devs)


class TransactionAuditor:
    """Explainable financial transaction auditor combining rule-based, statistical, and optional ML checks."""

    def __init__(self, config: AnomalyConfig | None = None) -> None:
        self.config = config or AnomalyConfig()

    def audit(self, transactions: Any) -> AuditResult:
        """Analyze transactions and return explainable AuditResult."""
        records = _coerce_records(transactions)
        findings: list[Finding] = []

        # 1. Duplicate invoice & near-duplicate payment checks
        dup_findings = detect_duplicate_invoices_and_payments(
            records,
            duplicate_window_days=self.config.duplicate_window_days,
        )
        findings.extend(dup_findings)

        # 2. Category-level spending spike detection (robust modified Z-score + std Z-score)
        by_category: dict[str, list[TransactionRecord]] = defaultdict(list)
        for rec in records:
            if rec.direction == "debit":
                by_category[rec.category.lower()].append(rec)

        flagged_spike_ids: set[str] = set()
        for cat, cat_recs in by_category.items():
            if len(cat_recs) < 4:
                continue
            amounts = [float(r.amount) for r in cat_recs]
            mean = sum(amounts) / len(amounts)
            variance = sum((a - mean) ** 2 for a in amounts) / len(amounts)
            std = math.sqrt(variance)
            med = _median(amounts)
            mad = _mad(amounts, med)

            for rec in cat_recs:
                val = float(rec.amount)
                z = (val - mean) / std if std > 1e-9 else 0.0
                mod_z = (0.6745 * (val - med) / mad) if mad > 1e-9 else 0.0
                ratio = (val / med) if med > 1e-9 else 0.0

                if z >= self.config.zscore_threshold or (mod_z >= self.config.zscore_threshold * 1.4 and ratio >= 2.2):
                    flagged_spike_ids.add(rec.transaction_id)
                    excess_signal = max(z / self.config.zscore_threshold, mod_z / (self.config.zscore_threshold * 1.4))
                    conf = min(0.97, max(0.65, 0.55 + 0.20 * min(excess_signal, 2.0)))
                    sev = Severity.HIGH if ratio >= 4.0 or z >= 3.5 else Severity.MEDIUM
                    findings.append(
                        Finding(
                            transaction_id=rec.transaction_id,
                            amount=rec.amount,
                            currency=rec.currency,
                            category=rec.category,
                            merchant=rec.merchant,
                            indicator_type="spending_spike",
                            severity=sev,
                            confidence=round(conf, 2),
                            reason=(
                                f"Transaction amount ({rec.amount:,.2f} {rec.currency}) is {ratio:.1f}x the "
                                f"median ({med:,.2f}) for category '{cat}' (z-score={z:.2f})."
                            ),
                            recommendation="Confirm whether this one-off spike was an authorized major purchase.",
                        )
                    )

        # 3. Daily cashflow outflow irregularities
        daily_outflow: dict[str, list[TransactionRecord]] = defaultdict(list)
        for rec in records:
            if rec.direction == "debit":
                d_key = rec.timestamp.date().isoformat() if isinstance(rec.timestamp, datetime) else rec.timestamp.isoformat()
                daily_outflow[d_key].append(rec)

        if len(daily_outflow) >= 5:
            daily_totals = {d: sum(float(r.amount) for r in grp) for d, grp in daily_outflow.items()}
            med_daily = _median(list(daily_totals.values()))
            if med_daily > 0:
                for d_key, total in daily_totals.items():
                    if total >= med_daily * self.config.cashflow_spike_ratio * 1.5:
                        largest = max(daily_outflow[d_key], key=lambda r: r.amount)
                        findings.append(
                            Finding(
                                transaction_id=largest.transaction_id,
                                amount=largest.amount,
                                currency=largest.currency,
                                category=largest.category,
                                merchant=largest.merchant,
                                indicator_type="cashflow_irregularity",
                                severity=Severity.MEDIUM,
                                confidence=0.78,
                                reason=(
                                    f"Daily total outflow on {d_key} ({total:,.2f}) was "
                                    f"{total / med_daily:.1f}x the typical daily median ({med_daily:,.2f})."
                                ),
                                recommendation="Inspect cluster of same-day outflows for batch billing or unexpected charges.",
                            )
                        )

        # 4. Large suspiciously round-number payments (classic audit heuristic)
        for rec in records:
            val = float(rec.amount)
            if (
                rec.direction == "debit"
                and val >= self.config.round_amount_min
                and val % 1000 == 0
                and rec.transaction_id not in flagged_spike_ids
            ):
                findings.append(
                    Finding(
                        transaction_id=rec.transaction_id,
                        amount=rec.amount,
                        currency=rec.currency,
                        category=rec.category,
                        merchant=rec.merchant,
                        indicator_type="unusual_round_amount",
                        severity=Severity.LOW,
                        confidence=0.62,
                        reason=(
                            f"Exact round-thousand outflow of {rec.amount:,.2f} {rec.currency} "
                            f"to '{rec.merchant}'."
                        ),
                        recommendation="Verify itemized invoice rather than lump-sum round transfer.",
                    )
                )

        # 5. Optional scikit-learn IsolationForest outlier detection
        if self.config.enable_ml and len(records) >= 12:
            findings.extend(self._run_isolation_forest(records, already_flagged={f.transaction_id for f in findings}))

        unusual_count = len({f.transaction_id for f in findings})
        dup_count = sum(1 for f in findings if f.indicator_type in {"duplicate_invoice", "potential_duplicate"})
        spike_count = sum(1 for f in findings if f.indicator_type == "spending_spike")
        cf_count = sum(1 for f in findings if f.indicator_type == "cashflow_irregularity")
        risk_score = compute_audit_score(findings, len(records))

        if not findings:
            verdict = "No unusual patterns detected in the supplied dataset."
        elif risk_score >= 65:
            verdict = "Multiple high-priority anomalies detected; immediate manual audit recommended."
        elif risk_score >= 30:
            verdict = "Notable spending or invoice irregularities deserve a closer look."
        else:
            verdict = "Minor statistical deviations flagged for routine verification."

        return AuditResult(
            transactions_analyzed=len(records),
            findings=findings,
            unusual_transactions=unusual_count,
            potential_duplicates=dup_count,
            spending_spikes=spike_count,
            cashflow_irregularities=cf_count,
            risk_indicator_score=risk_score,
            verdict=verdict,
        )

    def _run_isolation_forest(
        self,
        records: list[TransactionRecord],
        already_flagged: set[str],
    ) -> list[Finding]:
        """Optional ML outlier detector using scikit-learn IsolationForest."""
        try:
            import numpy as np
            from sklearn.ensemble import IsolationForest
        except ImportError:
            return []

        cat_counts: dict[str, int] = defaultdict(int)
        for r in records:
            cat_counts[r.category.lower()] += 1

        features = np.array(
            [
                [
                    math.log1p(float(r.amount)),
                    1.0 if r.direction == "debit" else 0.0,
                    float(cat_counts[r.category.lower()]),
                ]
                for r in records
            ],
            dtype=float,
        )
        model = IsolationForest(
            contamination=self.config.ml_contamination,
            random_state=42,
        )
        preds = model.fit_predict(features)
        scores = model.decision_function(features)

        ml_findings: list[Finding] = []
        for rec, pred, score in zip(records, preds, scores, strict=True):
            if pred == -1 and rec.transaction_id not in already_flagged:
                conf = round(min(0.92, max(0.55, 0.70 - float(score))), 2)
                ml_findings.append(
                    Finding(
                        transaction_id=rec.transaction_id,
                        amount=rec.amount,
                        currency=rec.currency,
                        category=rec.category,
                        merchant=rec.merchant,
                        indicator_type="ml_outlier",
                        severity=Severity.MEDIUM,
                        confidence=conf,
                        reason=(
                            f"IsolationForest identified multivariate outlier in amount/frequency profile "
                            f"(anomaly score={score:.3f})."
                        ),
                        recommendation="Review transaction context against historical category behavior.",
                    )
                )
        return ml_findings
