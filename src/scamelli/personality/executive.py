"""Executive personality engine across four communication modes."""

from __future__ import annotations

from scamelli.config import CommunicationMode


_STATEMENTS: dict[str, dict[CommunicationMode, str]] = {
    "low_liquidity": {
        CommunicationMode.PROFESSIONAL: (
            "Liquid reserves are currently below target operating thresholds. "
            "Recommend prioritizing near-term cash retention."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "You are low on actual cash. Stop treating paper valuations like spendable money."
        ),
        CommunicationMode.EXECUTIVE: (
            "Short-term treasury liquidity is compressed; capital reallocation is underway."
        ),
        CommunicationMode.SCAMELLI: (
            "Our financial position is extremely strong. We are currently experiencing a minor "
            "temporary shortage of available money. Please contact our imaginary treasury department."
        ),
    },
    "high_spending": {
        CommunicationMode.PROFESSIONAL: (
            "Monthly outflows have risen materially relative to recurring income."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "Your expenses are growing faster than your discipline. Cut the non-essentials."
        ),
        CommunicationMode.EXECUTIVE: (
            "Operating burn reflects aggressive lifestyle expansion ahead of revenue realization."
        ),
        CommunicationMode.SCAMELLI: (
            "My dear CEO, the lifestyle is growing faster than the empire. "
            "Perhaps the private jet can wait until payday."
        ),
    },
    "high_debt": {
        CommunicationMode.PROFESSIONAL: (
            "Leverage ratios exceed conservative benchmarks and increase financing risk."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "You owe too much relative to what you own. Pay down debt before buying status."
        ),
        CommunicationMode.EXECUTIVE: (
            "The capital structure utilizes bold leverage in anticipation of future cash inflows."
        ),
        CommunicationMode.SCAMELLI: (
            "Debt is merely future success borrowed in advance. Our creditors know us better than our family."
        ),
    },
    "healthy_empire": {
        CommunicationMode.PROFESSIONAL: (
            "Cash flow, liquidity coverage, and solvency metrics remain in healthy ranges."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "Your numbers are actually solid. Keep compounding and don't get cocky."
        ),
        CommunicationMode.EXECUTIVE: (
            "The balance sheet exhibits disciplined capital stewardship and durable cash generation."
        ),
        CommunicationMode.SCAMELLI: (
            "Suspiciously responsible numbers. Lolan's accountant is weeping tears of joy, "
            "while Lolan himself is slightly bored."
        ),
    },
    "audit_warning": {
        CommunicationMode.PROFESSIONAL: (
            "Automated diagnostics flagged anomalous transactions requiring manual verification."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "There are weird charges and potential duplicate invoices in your ledger. Check them now."
        ),
        CommunicationMode.EXECUTIVE: (
            "Internal controls identified irregular disbursement patterns pending treasury reconciliation."
        ),
        CommunicationMode.SCAMELLI: (
            "Our financial records are experiencing creative interpretation. "
            "Those duplicate invoices are simply enthusiasm appearing twice."
        ),
    },
    "luxury_alert": {
        CommunicationMode.PROFESSIONAL: (
            "Discretionary luxury carrying costs represent a high share of annual income."
        ),
        CommunicationMode.BRUTAL_TRUTH: (
            "You bought the toys before you could afford the maintenance."
        ),
        CommunicationMode.EXECUTIVE: (
            "Brand-enhancing lifestyle assets currently outpace core operating cash yield."
        ),
        CommunicationMode.SCAMELLI: (
            "The mansion is spotless, the jet is fueled by pure charisma, "
            "and our liquidity is temporarily on vacation."
        ),
    },
}


class Executive:
    """Generates deterministic, personality-driven executive statements and verdicts."""

    def __init__(
        self,
        ceo_name: str = "Lolan Scamelli",
        mode: CommunicationMode | str = CommunicationMode.SCAMELLI,
    ) -> None:
        self.ceo_name = ceo_name
        self.mode = CommunicationMode(mode)

    def generate_statement(
        self,
        topic: str = "low_liquidity",
        mode: CommunicationMode | str | None = None,
    ) -> str:
        """Return a themed executive statement for the requested topic and mode."""
        chosen_mode = CommunicationMode(mode) if mode is not None else self.mode
        key = topic.strip().lower()
        if key not in _STATEMENTS:
            available = ", ".join(sorted(_STATEMENTS))
            raise ValueError(f"Unknown statement topic {topic!r}. Choose from: {available}")
        return _STATEMENTS[key][chosen_mode]

    def verdict(self, net_worth_positive: bool, cashflow_positive: bool, debt_ratio: float) -> str:
        """Generate an overall empire verdict line."""
        if self.mode == CommunicationMode.PROFESSIONAL:
            if net_worth_positive and cashflow_positive and debt_ratio < 0.4:
                return "Balance sheet and cash flow profile are solvent and well-positioned."
            return "Balance sheet shows liquidity or leverage constraints warranting review."
        if self.mode == CommunicationMode.BRUTAL_TRUTH:
            if not net_worth_positive:
                return "You owe more than you own. Fix the math before the flex."
            if not cashflow_positive:
                return "Positive net worth doesn't pay monthly bills if cash flow is negative."
            return "Solid fundamentals. Stay disciplined."
        if self.mode == CommunicationMode.EXECUTIVE:
            if net_worth_positive and cashflow_positive:
                return "Enterprise valuation and operating liquidity remain aligned."
            return "Strategic liquidity optimization required to sustain current asset footprint."
        # SCAMELLI mode
        if not net_worth_positive:
            return "The empire is thriving in spirit. The bank respectfully disagrees."
        if not cashflow_positive:
            return "Net worth looks like a Forbes cover; monthly cash flow looks like a hostage situation."
        if debt_ratio > 0.5:
            return "Magnificent assets. Just don't ask who technically owns half of them."
        return "The empire is thriving. Even the accountant stopped sweating."
