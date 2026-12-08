"""EmpireReport builder uniting finance, SRI, Scamelli Meter, and Executive personality."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import BaseModel

from scamelli.analytics.health import HealthDiagnosticReport, evaluate_financial_health
from scamelli.analytics.performance import RealityIndexReport
from scamelli.config import CommunicationMode
from scamelli.core import Money
from scamelli.personality.executive import Executive
from scamelli.personality.meter import ScamelliMeterResult

if TYPE_CHECKING:
    from scamelli.core import Empire


class EmpireReport(BaseModel):
    """Complete printable and exportable report for an Empire."""

    ceo: str
    mode: CommunicationMode
    declared_net_worth: Money
    actual_net_worth: Money
    total_liabilities: Money
    liquid_assets: Money
    debt_to_asset_ratio: float
    asset_distribution: dict[str, float]
    luxury_status: str
    liquidity_status: str
    credit_status: str
    executive_confidence: int
    financial_reality_score: int
    official_verdict: str
    health: HealthDiagnosticReport
    reality_index: RealityIndexReport
    meter: ScamelliMeterResult

    def __str__(self) -> str:
        lines = [
            "=" * 46,
            "          SCAMELLI EMPIRE ANALYTICS           ",
            "=" * 46,
            f"CEO:                  {self.ceo.upper()}",
            f"DECLARED NET WORTH:   {self.declared_net_worth}",
            f"ACTUAL NET WORTH:     {self.actual_net_worth}",
            f"TOTAL LIABILITIES:    {self.total_liabilities}",
            f"DEBT-TO-ASSET RATIO:  {self.debt_to_asset_ratio * 100:.1f}%",
            f"LUXURY STATUS:        {self.luxury_status}",
            f"LIQUIDITY STATUS:     {self.liquidity_status}",
            f"DEBT / CREDIT STATUS: {self.credit_status}",
            f"EXECUTIVE CONFIDENCE: {self.executive_confidence}%",
            f"FINANCIAL REALITY:    {self.financial_reality_score}%",
            f"SCAMELLI METER™:      {self.meter.score}/100 ({self.meter.rank})",
            f"REALITY INDEX™ (SRI): {self.reality_index.score}/100 ({self.reality_index.financial_reality})",
            f"OFFICIAL VERDICT:     {self.official_verdict}",
            "=" * 46,
        ]
        return "\n".join(lines)

    def to_json(self, indent: int = 2) -> str:
        """Serialize report to JSON."""
        return self.model_dump_json(indent=indent)

    def export(self, output_path: str | Path) -> Path:
        """Export EmpireReport to .html or .json."""
        from scamelli.reporting.html_report import export_empire_html

        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.suffix.lower() == ".json":
            target.write_text(self.to_json(), encoding="utf-8")
            return target
        return export_empire_html(self, target)


def build_empire_report(
    empire: Empire,
    mode: CommunicationMode = CommunicationMode.SCAMELLI,
) -> EmpireReport:
    """Build an EmpireReport from an Empire instance."""
    declared = empire.total_assets
    actual = empire.net_worth
    liab = empire.total_liabilities
    liq = empire.liquid_assets
    debt_ratio = empire.debt_to_asset_ratio
    dist = empire.asset_distribution()

    sri = empire.reality_index()
    meter = empire.scamelli_meter()

    monthly_inc = empire.cashflow.total_income().amount
    monthly_exp = empire.cashflow.total_expenses().amount
    health = evaluate_financial_health(
        monthly_income=monthly_inc if monthly_inc > 0 else None,
        monthly_expenses=monthly_exp if monthly_exp > 0 else None,
        liquid_assets=liq.amount,
        total_assets=declared.amount,
        total_liabilities=liab.amount,
        weights=empire.config.health_weights,
        mode=mode,
    )

    luxury_status = (
        "LEGENDARY" if sri.luxury_lifestyle >= 75 else "ASPIRATIONAL" if sri.luxury_lifestyle >= 40 else "MODEST"
    )
    liquidity_status = (
        "UNDER INVESTIGATION"
        if sri.cash_liquidity < 20
        else "THIN ICE"
        if sri.cash_liquidity < 45
        else "HEALTHY RESERVES"
    )
    credit_status = (
        "DECLINED"
        if any("credit" in liab.name.lower() for liab in empire.liabilities.items) and sri.cash_liquidity < 25
        else "ELEVATED LEVERAGE"
        if debt_ratio > 0.5
        else "MANAGEABLE"
    )

    reality_pct = int(round((sri.financial_stability + sri.cash_liquidity + sri.empire_sustainability) / 3.0))
    exec_ai = Executive(empire.name, mode=mode)
    verdict = exec_ai.verdict(
        net_worth_positive=actual.amount > 0,
        cashflow_positive=(monthly_inc >= monthly_exp),
        debt_ratio=debt_ratio,
    )

    return EmpireReport(
        ceo=empire.name,
        mode=mode,
        declared_net_worth=declared,
        actual_net_worth=actual,
        total_liabilities=liab,
        liquid_assets=liq,
        debt_to_asset_ratio=debt_ratio,
        asset_distribution=dist,
        luxury_status=luxury_status,
        liquidity_status=liquidity_status,
        credit_status=credit_status,
        executive_confidence=empire.executive_confidence,
        financial_reality_score=reality_pct,
        official_verdict=verdict,
        health=health,
        reality_index=sri,
        meter=meter,
    )
