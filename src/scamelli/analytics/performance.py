"""Scamelli Reality Index™ (SRI) and Empire performance analytics."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING
from pydantic import BaseModel, Field

from scamelli.config import RealityIndexWeights

if TYPE_CHECKING:
    from scamelli.core import Empire


class RealityIndexReport(BaseModel):
    """The signature Scamelli Reality Index™ (SRI) assessment."""

    owner: str
    score: int = Field(..., ge=0, le=100)
    financial_stability: int = Field(..., ge=0, le=100)
    luxury_lifestyle: int = Field(..., ge=0, le=100)
    executive_confidence: int = Field(..., ge=0, le=100)
    cash_liquidity: int = Field(..., ge=0, le=100)
    empire_sustainability: int = Field(..., ge=0, le=100)
    confidence_level: str
    financial_reality: str
    official_verdict: str
    disclaimer: str = (
        "The Scamelli Reality Index™ (SRI) is a transparent, configurable scoring summary "
        "for entertainment and educational exploration—not a real credit rating or fraud assessment."
    )

    def __str__(self) -> str:
        lines = [
            "=" * 48,
            f"SCAMELLI REALITY INDEX™ — {self.owner.upper()}",
            "=" * 48,
            f"  Financial stability:    {self.financial_stability}/100",
            f"  Luxury lifestyle:       {self.luxury_lifestyle}/100",
            f"  Executive confidence:   {self.executive_confidence}/100",
            f"  Cash liquidity:         {self.cash_liquidity}/100",
            f"  Empire sustainability:  {self.empire_sustainability}/100",
            "-" * 48,
            f"  SCAMELLI REALITY INDEX: {self.score}/100",
            f"  Confidence level:       {self.confidence_level}",
            f"  Financial reality:      {self.financial_reality}",
            f"  OFFICIAL VERDICT:       {self.official_verdict}",
            "=" * 48,
        ]
        return "\n".join(lines)


def _bound(val: float) -> int:
    return int(round(max(0.0, min(100.0, val))))


def compute_reality_index(
    empire: Empire,
    weights: RealityIndexWeights | None = None,
) -> RealityIndexReport:
    """Compute the Scamelli Reality Index™ (SRI) from an Empire's balance sheet & cash flow."""
    w = weights or empire.config.reality_weights
    tot_assets = float(empire.total_assets.amount)
    tot_liab = float(empire.total_liabilities.amount)
    liq_assets = float(empire.liquid_assets.amount)
    monthly_inc = float(empire.cashflow.total_income().amount)
    monthly_exp = float(empire.cashflow.total_expenses().amount)

    # 1. Financial stability (net worth positive + low debt ratio)
    if tot_assets <= 0:
        stability = 10 if tot_liab == 0 else 0
    else:
        debt_ratio = tot_liab / tot_assets
        stability = _bound(100.0 * max(0.0, 1.0 - debt_ratio * 1.15))

    # 2. Luxury lifestyle (share of luxury assets / luxury monthly spend)
    luxury_asset_val = sum(
        float(a.value.amount)
        for a in empire.assets.items
        if a.category in {"luxury", "jet", "mansion", "supercar", "yacht", "lifestyle"}
        or any(k in a.name.lower() for k in ("mansion", "jet", "yacht", "lambo", "ferrari", "rolex", "villa"))
    )
    if tot_assets > 0:
        lux_asset_ratio = luxury_asset_val / tot_assets
        luxury_score = _bound(25.0 + lux_asset_ratio * 75.0)
    else:
        luxury_score = 15

    # 3. Executive confidence
    exec_conf = empire.executive_confidence

    # 4. Cash liquidity
    if tot_assets > 0:
        liq_ratio = liq_assets / tot_assets
        cash_liquidity = _bound(min(100.0, liq_ratio * 220.0))
    else:
        cash_liquidity = 50 if liq_assets > 0 else 5

    # 5. Empire sustainability (cash flow surplus + runway)
    if monthly_inc > 0:
        margin = (monthly_inc - monthly_exp) / monthly_inc
        sustainability = _bound(55.0 + margin * 90.0)
    elif monthly_exp > 0:
        months_left = liq_assets / monthly_exp
        sustainability = _bound(min(100.0, months_left * 8.0))
    else:
        sustainability = _bound(stability * 0.5 + cash_liquidity * 0.5)

    # Note: high luxury & high executive confidence actually boost flamboyance, while
    # overall SRI reflects reality vs delusion:
    # Reality-grounded SRI weights actual stability, liquidity, and sustainability heavily,
    # blended with confidence & luxury for the signature index.
    composite = _bound(
        stability * w.financial_stability
        + luxury_score * w.luxury_lifestyle
        + exec_conf * w.executive_confidence
        + cash_liquidity * w.cash_liquidity
        + sustainability * w.empire_sustainability
    )

    conf_level = (
        "MAXIMUM" if exec_conf >= 90 else "HIGH" if exec_conf >= 70 else "MODERATE" if exec_conf >= 40 else "HUMBLE"
    )

    reality_score = (stability + cash_liquidity + sustainability) / 3.0
    if reality_score < 25:
        reality_label = "CRITICAL"
        verdict = (
            "The empire has unlimited potential, extraordinary confidence, and absolutely no intention of checking its bank balance."
        )
    elif reality_score < 50:
        reality_label = "FRAGILE"
        verdict = "The assets look loud on paper, but the liquidity department is on extended vacation."
    elif reality_score < 75:
        reality_label = "SOLID"
        verdict = "A surprisingly respectable operation—Lolan is suspicious of your actual discipline."
    else:
        reality_label = "BULLETPROOF"
        verdict = "Real liquidity, real solvency, zero excuses. You might actually know what you're doing."

    return RealityIndexReport(
        owner=empire.name,
        score=composite,
        financial_stability=stability,
        luxury_lifestyle=luxury_score,
        executive_confidence=exec_conf,
        cash_liquidity=cash_liquidity,
        empire_sustainability=sustainability,
        confidence_level=conf_level,
        financial_reality=reality_label,
        official_verdict=verdict,
    )
