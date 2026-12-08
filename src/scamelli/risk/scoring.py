"""Explainable risk indicators, findings, and overall audit scoring."""

from __future__ import annotations

from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Explainable indicator severity levels."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Finding(BaseModel):
    """A single explainable anomaly or inconsistency indicator."""

    transaction_id: str
    amount: Decimal
    currency: str
    category: str
    merchant: str
    indicator_type: str  # e.g., "category_spike", "duplicate_invoice", "potential_duplicate", "ml_outlier"
    severity: Severity
    confidence: float = Field(..., ge=0.0, le=1.0)
    reason: str
    recommendation: str = "Review supporting receipt or invoice documentation."


class AuditResult(BaseModel):
    """Complete explainable audit report returned by TransactionAuditor."""

    transactions_analyzed: int
    findings: list[Finding]
    unusual_transactions: int
    potential_duplicates: int
    spending_spikes: int
    cashflow_irregularities: int
    risk_indicator_score: float = Field(..., ge=0.0, le=100.0)
    verdict: str
    disclaimer: str = (
        "Anomaly indicators and calibrated confidence scores highlight patterns for review; "
        "they are not proof of fraud, creditworthiness, or wrongdoing."
    )

    @property
    def top_finding(self) -> Finding | None:
        """Return the highest-severity / highest-confidence finding."""
        if not self.findings:
            return None
        order = {Severity.CRITICAL: 4, Severity.HIGH: 3, Severity.MEDIUM: 2, Severity.LOW: 1}
        return max(self.findings, key=lambda f: (order[f.severity], f.confidence))

    def summary(self) -> str:
        """Return a formatted text summary of audit findings."""
        top = self.top_finding
        lines = [
            "SCAMELLI INTELLIGENCE ENGINE",
            "-" * 42,
            f"Transactions analysed:   {self.transactions_analyzed:,}",
            f"Total findings:          {len(self.findings)}",
            f"Unusual transactions:    {self.unusual_transactions}",
            f"Potential duplicates:    {self.potential_duplicates}",
            f"Spending spikes:         {self.spending_spikes}",
            f"Cash flow irregularities:{self.cashflow_irregularities}",
            f"Risk indicator score:    {self.risk_indicator_score:.1f} / 100",
        ]
        if top:
            lines.extend(
                [
                    "",
                    "TOP FINDING:",
                    f"  Transaction: {top.transaction_id}",
                    f"  Amount:      {top.amount:,.2f} {top.currency}",
                    f"  Reason:      {top.reason}",
                    f"  Severity:    {top.severity.value}",
                    f"  Confidence:  {int(round(top.confidence * 100))}% (indicator confidence, not fraud probability)",
                ]
            )
        lines.extend(["", f"VERDICT: {self.verdict}", f"NOTE: {self.disclaimer}", "-" * 42])
        return "\n".join(lines)


def compute_audit_score(findings: list[Finding], total_txns: int) -> float:
    """Compute a transparent 0–100 risk indicator density score."""
    if total_txns <= 0 or not findings:
        return 0.0
    weights = {
        Severity.LOW: 4.0,
        Severity.MEDIUM: 10.0,
        Severity.HIGH: 20.0,
        Severity.CRITICAL: 32.0,
    }
    raw = sum(weights[f.severity] * f.confidence for f in findings)
    # Normalize gently by transaction volume so 1 flagged item in 10,000 doesn't max out
    density_factor = 1.0 + (total_txns / 50.0) ** 0.35
    score = min(100.0, (raw / density_factor) * 1.8)
    return round(score, 1)
