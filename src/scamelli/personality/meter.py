"""The Scamelli Meter™: 5-dimension Financial Delusion Index & Classification System."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field

from scamelli.config import RoastIntensity, ScamelliMeterWeights
from scamelli.core import InsufficientDataError

if TYPE_CHECKING:
    from scamelli.core import Empire


RANK_TIERS: list[tuple[int, int, str, str, str]] = [
    (0, 19, "The Financial Monk", "Beginner", "No flex. No drama. Lolan doesn't know you."),
    (20, 39, "The Junior Scamelli", "Rookie", "A little lifestyle inflation. You're learning."),
    (40, 59, "The Professional Flexer", "Rising", "Your Instagram is richer than your spreadsheet."),
    (60, 79, "The Scamelli Executive", "Executive", "Big dreams. Bigger expenses. Questionable decisions."),
    (80, 94, "The Certified Scamelli", "Elite", "The empire is booming. The bank is concerned."),
    (95, 100, "THE LOLAN SUPREME", "Legendary", "There is only one Lolan. And apparently, it's you."),
]


def classify_scamelli_rank(score: int) -> tuple[str, str, str]:
    """Return (rank_title, tier_badge, tagline) for a 0–100 Scamelli Meter score."""
    for low, high, title, badge, tagline in RANK_TIERS:
        if low <= score <= high:
            return title, badge, tagline
    return RANK_TIERS[-1][2], RANK_TIERS[-1][3], RANK_TIERS[-1][4]


class ScamelliMeterResult(BaseModel):
    """Output of The Scamelli Meter™ calculation."""

    score: int = Field(..., ge=0, le=100)
    rank: str
    tier_badge: str
    rank_tagline: str
    dimensions: dict[str, int]
    dimension_explanations: dict[str, str]
    mode: str  # "data_driven" or "entertainment_manual"
    headline_quote: str
    disclaimer: str = (
        "The Scamelli Meter™ is an entertainment index measuring lifestyle flair vs financial buffer; "
        "it is not a real credit rating, financial advice, or character judgment."
    )

    def roast(self, intensity: RoastIntensity | str = RoastIntensity.SAVAGE) -> str:
        """Return a personalized Lolan Scamelli roast for this result."""
        from scamelli.personality.roast import RoastEngine

        engine = RoastEngine(intensity=RoastIntensity(intensity))
        report = engine.roast_meter_result(self)
        return report.lolan_quote

    def full_roast(self, intensity: RoastIntensity | str = RoastIntensity.SAVAGE) -> Any:
        """Return the complete RoastReport object."""
        from scamelli.personality.roast import RoastEngine

        engine = RoastEngine(intensity=RoastIntensity(intensity))
        return engine.roast_meter_result(self)

    def card(self) -> str:
        """Render the signature box-drawn Scamelli Meter™ card."""
        conf = self.dimensions.get("ceo_confidence", 0)
        reality_status = (
            "UNDER REVIEW"
            if self.score >= 60
            else "BANK IS WATCHING"
            if self.score >= 40
            else "SUSPICIOUSLY SENSIBLE"
        )
        quote = self.headline_quote
        lines = [
            "╔══════════════════════════════════════════════╗",
            "║             THE SCAMELLI METER™              ║",
            "╠══════════════════════════════════════════════╣",
            f"║  SCORE: {self.score:>3} / 100                            ║",
            f"║  RANK:  {self.rank:<36} ║",
            f"║  TIER:  {self.tier_badge:<36} ║",
            "║                                              ║",
            f"║  CEO CONFIDENCE:    {conf:>3}%                     ║",
            f"║  FINANCIAL REALITY: {reality_status:<24} ║",
            "╠══════════════════════════════════════════════╣",
        ]
        # Wrap quote cleanly to 42 chars inside box
        words = quote.split()
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= 42:
                cur = f"{cur} {w}".strip()
            else:
                lines.append(f"║  {cur:<42}  ║")
                cur = w
        if cur:
            lines.append(f"║  {cur:<42}  ║")
        lines.append("╚══════════════════════════════════════════════╝")
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.card()


def _clamp_int(val: float) -> int:
    return int(round(max(0.0, min(100.0, val))))


class ScamelliMeter:
    """Calculates The Scamelli Meter™ either from manual sliders or actual financial metrics."""

    def __init__(self, weights: ScamelliMeterWeights | None = None) -> None:
        self.weights = weights or ScamelliMeterWeights()

    def calculate(
        self,
        *,
        flex_factor: int | float | None = None,
        empire_illusion: int | float | None = None,
        luxury_addiction: int | float | None = None,
        cash_flow_drama: int | float | None = None,
        ceo_confidence: int | float | None = None,
    ) -> ScamelliMeterResult:
        """Entertainment / manual slider calculation. Rejects missing dimensions instead of defaulting to zero."""
        raw = {
            "flex_factor": flex_factor,
            "empire_illusion": empire_illusion,
            "luxury_addiction": luxury_addiction,
            "cash_flow_drama": cash_flow_drama,
            "ceo_confidence": ceo_confidence,
        }
        missing = [k for k, v in raw.items() if v is None]
        if missing:
            raise InsufficientDataError(
                f"Missing Scamelli Meter dimensions: {', '.join(missing)}. "
                "Provide all 5 dimensions (0–100) or use .from_financials() / .from_empire()."
            )

        dims = {k: _clamp_int(float(v)) for k, v in raw.items() if v is not None}
        explanations = {
            "flex_factor": "User-supplied lifestyle flex slider.",
            "empire_illusion": "User-supplied ambition vs reality slider.",
            "luxury_addiction": "User-supplied luxury appetite slider.",
            "cash_flow_drama": "User-supplied cash flow volatility slider.",
            "ceo_confidence": "User-supplied executive confidence slider.",
        }
        return self._finalize(dims, explanations, mode="entertainment_manual")

    def from_financials(
        self,
        *,
        monthly_income: Decimal | int | float,
        monthly_expenses: Decimal | int | float,
        total_assets: Decimal | int | float,
        total_liabilities: Decimal | int | float,
        liquid_assets: Decimal | int | float | None = None,
        luxury_monthly_spend: Decimal | int | float = 0,
        luxury_assets_value: Decimal | int | float = 0,
        ceo_confidence: int = 85,
    ) -> ScamelliMeterResult:
        """Calculate The Scamelli Meter™ transparently from user-provided financial numbers."""
        inc = float(monthly_income)
        exp = float(monthly_expenses)
        assets = float(total_assets)
        liab = float(total_liabilities)
        liq = float(liquid_assets) if liquid_assets is not None else max(0.0, assets * 0.25)
        lux_m = float(luxury_monthly_spend)
        lux_a = float(luxury_assets_value)

        # 1. Flex Factor: monthly expense-to-income burn + debt ratio
        if inc > 0:
            spend_ratio = exp / inc
            flex = _clamp_int((spend_ratio - 0.35) * 95.0)
            flex_exp = f"Monthly expenses are {spend_ratio * 100:.0f}% of monthly income."
        else:
            flex = 85 if exp > 0 else 20
            flex_exp = "No monthly income recorded while expenses continue."

        # 2. Empire Illusion: gap between CEO confidence and actual solvency/liquidity reality
        debt_ratio = (liab / assets) if assets > 0 else (1.0 if liab > 0 else 0.0)
        reality_strength = max(0.0, 100.0 - debt_ratio * 90.0)
        illusion = _clamp_int(max(0.0, float(ceo_confidence) - reality_strength * 0.55))
        illusion_exp = f"Confidence ({ceo_confidence}%) vs debt-to-asset ratio ({debt_ratio * 100:.1f}%)."

        # 3. Luxury Addiction: luxury spend share & luxury asset concentration
        lux_income_share = (lux_m / inc) if inc > 0 else (0.5 if lux_m > 0 else 0.0)
        lux_asset_share = (lux_a / assets) if assets > 0 else 0.0
        lux_score = _clamp_int(lux_income_share * 140.0 + lux_asset_share * 65.0)
        lux_exp = f"Luxury spending is {lux_income_share * 100:.1f}% of income; luxury assets are {lux_asset_share * 100:.1f}% of portfolio."

        # 4. Cash Flow Drama: negative cash flow + low emergency buffer
        net_cf = inc - exp
        runway_months = (liq / exp) if exp > 0 else 12.0
        drama_base = 65.0 if net_cf < 0 else max(5.0, 45.0 - (net_cf / max(1.0, inc)) * 50.0)
        runway_penalty = max(0.0, (3.0 - min(3.0, runway_months)) * 12.0)
        drama = _clamp_int(drama_base + runway_penalty + debt_ratio * 25.0)
        drama_exp = f"Monthly net cash flow is {net_cf:,.0f}; liquid runway is {runway_months:.1f} months."

        # 5. CEO Confidence
        conf = _clamp_int(float(ceo_confidence))
        conf_exp = f"Self-assessed / configured executive confidence at {conf}%."

        dims = {
            "flex_factor": flex,
            "empire_illusion": illusion,
            "luxury_addiction": lux_score,
            "cash_flow_drama": drama,
            "ceo_confidence": conf,
        }
        explanations = {
            "flex_factor": flex_exp,
            "empire_illusion": illusion_exp,
            "luxury_addiction": lux_exp,
            "cash_flow_drama": drama_exp,
            "ceo_confidence": conf_exp,
        }
        return self._finalize(dims, explanations, mode="data_driven")

    def from_empire(self, empire: Empire) -> ScamelliMeterResult:
        """Compute The Scamelli Meter™ directly from an Empire instance."""
        lux_asset_val = sum(
            a.value.amount
            for a in empire.assets.items
            if a.category in {"luxury", "jet", "mansion", "supercar", "yacht", "lifestyle"}
            or any(k in a.name.lower() for k in ("mansion", "jet", "yacht", "lambo", "ferrari", "rolex", "villa"))
        )
        return self.from_financials(
            monthly_income=empire.cashflow.total_income().amount,
            monthly_expenses=empire.cashflow.total_expenses().amount,
            total_assets=empire.total_assets.amount,
            total_liabilities=empire.total_liabilities.amount,
            liquid_assets=empire.liquid_assets.amount,
            luxury_monthly_spend=empire.luxury_monthly_spend,
            luxury_assets_value=lux_asset_val,
            ceo_confidence=empire.executive_confidence,
        )

    def _finalize(
        self,
        dims: dict[str, int],
        explanations: dict[str, str],
        mode: str,
    ) -> ScamelliMeterResult:
        w = self.weights
        weighted = (
            dims["flex_factor"] * w.flex_factor
            + dims["empire_illusion"] * w.empire_illusion
            + dims["luxury_addiction"] * w.luxury_addiction
            + dims["cash_flow_drama"] * w.cash_flow_drama
            + dims["ceo_confidence"] * w.ceo_confidence
        )
        score = _clamp_int(weighted)
        rank, badge, tagline = classify_scamelli_rank(score)

        if score >= 80:
            headline = "Your empire has no limits. Unfortunately, neither do your expenses."
        elif score >= 60:
            headline = "Your confidence is worth millions. Your bank balance would like a word."
        elif score >= 40:
            headline = "The lifestyle is expanding. The treasury department is sweating."
        elif score >= 20:
            headline = "You're not yet at Lolan Scamelli level, darling. Keep flexing responsibly."
        else:
            headline = "Suspiciously responsible. Lolan refuses to validate your parking."

        return ScamelliMeterResult(
            score=score,
            rank=rank,
            tier_badge=badge,
            rank_tagline=tagline,
            dimensions=dims,
            dimension_explanations=explanations,
            mode=mode,
            headline_quote=headline,
        )
