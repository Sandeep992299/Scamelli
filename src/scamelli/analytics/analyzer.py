"""FinancialAnalyzer: end-to-end transaction & wealth analyzer."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from scamelli.analytics.health import HealthDiagnosticReport, evaluate_financial_health
from scamelli.analytics.loaders import (
    load_transactions_from_csv,
    load_transactions_from_dataframe,
    load_transactions_from_excel,
    load_transactions_from_file,
    load_transactions_from_json,
)
from scamelli.config import CommunicationMode, ScamelliConfig
from scamelli.core import CurrencyMismatchError, Money, TransactionRecord, validate_currency_code
from scamelli.risk.anomalies import TransactionAuditor
from scamelli.risk.scoring import AuditResult


class AnalysisReport(BaseModel):
    """Comprehensive financial report produced by FinancialAnalyzer.analyze()."""

    title: str
    currency: str
    transactions_count: int
    total_income: Money
    total_expenses: Money
    net_worth: Money
    cash_flow: Money
    savings_rate: float | None
    spending_by_category: dict[str, Money]
    top_merchants: list[tuple[str, Money]]
    health: HealthDiagnosticReport
    audit: AuditResult
    scamelli_score: int
    scamelli_rank: str
    executive_commentary: str

    def summary(self) -> str:
        """Render a clean, human-readable summary string."""
        sr_text = f"{self.savings_rate * 100:.1f}%" if self.savings_rate is not None else "N/A"
        lines = [
            "=" * 56,
            f"SCAMELLI FINANCIAL ANALYSIS — {self.title}",
            "=" * 56,
            f"Transactions analyzed:  {self.transactions_count:,}",
            f"Total inflows:          {self.total_income}",
            f"Total outflows:         {self.total_expenses}",
            f"Net cash flow:          {self.cash_flow}",
            f"Estimated net position: {self.net_worth}",
            f"Savings rate:           {sr_text}",
            f"Financial Health Score: {self.health.score:.1f}/100 ({self.health.grade})",
            f"Scamelli Meter™:        {self.scamelli_score}/100 ({self.scamelli_rank})",
            f"Anomaly findings:       {len(self.audit.findings)} (Risk score: {self.audit.risk_indicator_score:.1f}/100)",
            "-" * 56,
            f"COMMENTARY: {self.executive_commentary}",
            "=" * 56,
        ]
        return "\n".join(lines)

    def to_json(self, indent: int = 2) -> str:
        """Serialize report to JSON."""
        return self.model_dump_json(indent=indent)

    def export(self, output_path: str | Path) -> Path:
        """Export report to HTML or JSON depending on file extension."""
        from scamelli.reporting.html_report import export_analysis_html

        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.suffix.lower() == ".json":
            target.write_text(self.to_json(), encoding="utf-8")
            return target
        return export_analysis_html(self, target)


class FinancialAnalyzer:
    """Unified developer-friendly entry point for transaction & financial data analysis."""

    def __init__(
        self,
        records: list[TransactionRecord],
        title: str = "Portfolio & Cashflow Analysis",
        starting_balance: Decimal | int | float | str = 0,
        total_liabilities: Decimal | int | float | str = 0,
        currency: str | None = None,
        config: ScamelliConfig | None = None,
    ) -> None:
        if not records:
            raise ValueError("FinancialAnalyzer requires at least one transaction record.")
        currencies = {r.currency for r in records}
        if currency is None:
            if len(currencies) > 1:
                raise CurrencyMismatchError(
                    f"Transactions contain multiple currencies {sorted(currencies)}. "
                    "Convert currencies before analysis or filter to a single currency."
                )
            self.currency = next(iter(currencies))
        else:
            self.currency = validate_currency_code(currency)
            if currencies != {self.currency}:
                raise CurrencyMismatchError(
                    f"Transaction currencies {sorted(currencies)} do not match expected {self.currency}."
                )

        self.records = records
        self.title = title
        self.starting_balance = Money(amount=starting_balance, currency=self.currency)
        self.total_liabilities = Money(amount=total_liabilities, currency=self.currency)
        self.config = config or ScamelliConfig(default_currency=self.currency)

    @classmethod
    def from_csv(cls, path: str | Path, **kwargs: Any) -> FinancialAnalyzer:
        """Load transactions from a CSV file."""
        return cls(load_transactions_from_csv(path), title=Path(path).stem, **kwargs)

    @classmethod
    def from_json(cls, path: str | Path, **kwargs: Any) -> FinancialAnalyzer:
        """Load transactions from a JSON file."""
        return cls(load_transactions_from_json(path), title=Path(path).stem, **kwargs)

    @classmethod
    def from_excel(cls, path: str | Path, sheet_name: str | int = 0, **kwargs: Any) -> FinancialAnalyzer:
        """Load transactions from an Excel workbook."""
        return cls(load_transactions_from_excel(path, sheet_name=sheet_name), title=Path(path).stem, **kwargs)

    @classmethod
    def from_dataframe(cls, df: Any, **kwargs: Any) -> FinancialAnalyzer:
        """Load transactions from a Pandas DataFrame."""
        return cls(load_transactions_from_dataframe(df), **kwargs)

    @classmethod
    def from_records(cls, records: Any, **kwargs: Any) -> FinancialAnalyzer:
        """Load transactions from an iterable of dicts or TransactionRecord models."""
        from scamelli.risk.anomalies import _coerce_records

        return cls(_coerce_records(records), **kwargs)

    @classmethod
    def from_file(cls, path: str | Path, **kwargs: Any) -> FinancialAnalyzer:
        """Auto-detect file format (.csv, .json, .xlsx) and load."""
        return cls(load_transactions_from_file(path), title=Path(path).stem, **kwargs)

    def detect_anomalies(self) -> AuditResult:
        """Run explainable anomaly & duplicate invoice detection on loaded records."""
        auditor = TransactionAuditor(config=self.config.anomaly)
        return auditor.audit(self.records)

    def analyze(self, mode: CommunicationMode | str | None = None) -> AnalysisReport:
        """Run full financial diagnostics, cash flow breakdown, anomaly scan, and Scamelli Meter."""
        from scamelli.personality.executive import Executive
        from scamelli.personality.meter import ScamelliMeter

        chosen_mode = CommunicationMode(mode) if mode is not None else self.config.default_mode

        total_in = Decimal("0")
        total_out = Decimal("0")
        cat_spend: dict[str, Decimal] = defaultdict(Decimal)
        merch_spend: dict[str, Decimal] = defaultdict(Decimal)
        monthly_spend: dict[str, Decimal] = defaultdict(Decimal)
        monthly_inc: dict[str, Decimal] = defaultdict(Decimal)
        luxury_spend = Decimal("0")

        for rec in self.records:
            month_key = (
                rec.timestamp.strftime("%Y-%m")
                if isinstance(rec.timestamp, datetime)
                else rec.timestamp.strftime("%Y-%m")
            )
            if rec.direction == "credit":
                total_in += rec.amount
                monthly_inc[month_key] += rec.amount
            else:
                total_out += rec.amount
                cat = rec.category.lower()
                cat_spend[cat] += rec.amount
                merch_spend[rec.merchant] += rec.amount
                monthly_spend[month_key] += rec.amount
                if cat in {"luxury", "lifestyle", "vip", "travel", "dining", "entertainment", "jet", "yacht"}:
                    luxury_spend += rec.amount

        inc_money = Money(amount=total_in, currency=self.currency)
        exp_money = Money(amount=total_out, currency=self.currency)
        cash_flow = inc_money - exp_money
        est_assets = self.starting_balance + cash_flow
        net_worth = est_assets - self.total_liabilities
        savings_rate = (
            float((cash_flow.amount / total_in).quantize(Decimal("0.0001")))
            if total_in > 0
            else None
        )

        num_months = max(1, len(set(monthly_spend.keys()) | set(monthly_inc.keys())))
        avg_monthly_inc = total_in / Decimal(str(num_months)) if total_in > 0 else Decimal("0")
        avg_monthly_exp = total_out / Decimal(str(num_months))

        health = evaluate_financial_health(
            monthly_income=avg_monthly_inc if total_in > 0 else None,
            monthly_expenses=avg_monthly_exp,
            liquid_assets=max(Decimal("0"), est_assets.amount),
            total_assets=max(Decimal("0"), est_assets.amount),
            total_liabilities=self.total_liabilities.amount,
            monthly_expense_history=list(monthly_spend.values()),
            weights=self.config.health_weights,
            mode=chosen_mode,
        )

        audit = self.detect_anomalies()

        # Compute Scamelli Meter from real transaction behavior
        meter = ScamelliMeter(weights=self.config.meter_weights)
        flex = min(100, int(round((float(total_out) / max(1.0, float(total_in))) * 65.0))) if total_in > 0 else 80
        lux_ratio = float(luxury_spend / total_out) if total_out > 0 else 0.0
        lux_score = min(100, int(round(lux_ratio * 150.0 + 15.0)))
        drama = min(100, int(round(audit.risk_indicator_score * 0.7 + (40.0 if cash_flow.amount < 0 else 10.0))))
        illusion = min(100, max(10, int(round(100.0 - health.score))))
        conf = 85 if flex > 60 else 65
        meter_res = meter.calculate(
            flex_factor=flex,
            empire_illusion=illusion,
            luxury_addiction=lux_score,
            cash_flow_drama=drama,
            ceo_confidence=conf,
        )

        exec_ai = Executive("Lolan Scamelli", mode=chosen_mode)
        topic = "low_liquidity" if cash_flow.amount < 0 else "healthy_empire" if health.score >= 70 else "high_spending"
        commentary = exec_ai.generate_statement(topic)

        spending_cat_money = {
            k: Money(amount=v, currency=self.currency)
            for k, v in sorted(cat_spend.items(), key=lambda x: x[1], reverse=True)
        }
        top_merch = [
            (k, Money(amount=v, currency=self.currency))
            for k, v in sorted(merch_spend.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

        return AnalysisReport(
            title=self.title,
            currency=self.currency,
            transactions_count=len(self.records),
            total_income=inc_money,
            total_expenses=exp_money,
            net_worth=net_worth,
            cash_flow=cash_flow,
            savings_rate=savings_rate,
            spending_by_category=spending_cat_money,
            top_merchants=top_merch,
            health=health,
            audit=audit,
            scamelli_score=meter_res.score,
            scamelli_rank=meter_res.rank,
            executive_commentary=commentary,
        )
