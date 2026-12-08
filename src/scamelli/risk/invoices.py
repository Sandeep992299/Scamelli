"""Duplicate invoice and near-duplicate payment detection."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime

from scamelli.core import TransactionRecord
from scamelli.risk.scoring import Finding, Severity


def _as_date(val: datetime | date) -> date:
    return val.date() if isinstance(val, datetime) else val


def detect_duplicate_invoices_and_payments(
    records: list[TransactionRecord],
    duplicate_window_days: int = 3,
) -> list[Finding]:
    """Identify duplicate invoice IDs and near-duplicate merchant/amount payments."""
    findings: list[Finding] = []

    # 1. Exact duplicate invoice_id across transactions
    by_invoice: dict[str, list[TransactionRecord]] = defaultdict(list)
    for rec in records:
        if rec.invoice_id and rec.invoice_id.strip():
            by_invoice[rec.invoice_id.strip().upper()].append(rec)

    for inv_id, group in by_invoice.items():
        if len(group) > 1:
            for rec in group[1:]:
                findings.append(
                    Finding(
                        transaction_id=rec.transaction_id,
                        amount=rec.amount,
                        currency=rec.currency,
                        category=rec.category,
                        merchant=rec.merchant,
                        indicator_type="duplicate_invoice",
                        severity=Severity.HIGH,
                        confidence=0.95,
                        reason=(
                            f"Invoice ID '{inv_id}' appears {len(group)} times across transactions "
                            f"(originally seen on {group[0].transaction_id})."
                        ),
                        recommendation="Verify whether this invoice was billed or settled more than once.",
                    )
                )

    # 2. Near-duplicate payments: same merchant + currency + amount + direction within window
    by_signature: dict[tuple[str, str, str, str], list[TransactionRecord]] = defaultdict(list)
    for rec in records:
        sig = (
            rec.merchant.strip().lower(),
            rec.currency,
            str(rec.amount),
            rec.direction,
        )
        by_signature[sig].append(rec)

    seen_dup_txns: set[str] = set()
    for _sig, group in by_signature.items():
        if len(group) < 2:
            continue
        sorted_group = sorted(group, key=lambda r: _as_date(r.timestamp))
        for i in range(1, len(sorted_group)):
            prev_rec = sorted_group[i - 1]
            curr_rec = sorted_group[i]
            delta_days = (_as_date(curr_rec.timestamp) - _as_date(prev_rec.timestamp)).days
            if delta_days <= duplicate_window_days and curr_rec.transaction_id not in seen_dup_txns:
                seen_dup_txns.add(curr_rec.transaction_id)
                conf = 0.92 if delta_days == 0 else max(0.72, 0.90 - delta_days * 0.05)
                findings.append(
                    Finding(
                        transaction_id=curr_rec.transaction_id,
                        amount=curr_rec.amount,
                        currency=curr_rec.currency,
                        category=curr_rec.category,
                        merchant=curr_rec.merchant,
                        indicator_type="potential_duplicate",
                        severity=Severity.HIGH if delta_days == 0 else Severity.MEDIUM,
                        confidence=round(conf, 2),
                        reason=(
                            f"Potential duplicate {curr_rec.direction} to '{curr_rec.merchant}' for "
                            f"{curr_rec.amount:,.2f} {curr_rec.currency} within {delta_days} day(s) "
                            f"of {prev_rec.transaction_id}."
                        ),
                        recommendation="Confirm with merchant or statement whether this was an accidental double charge.",
                    )
                )

    return findings
