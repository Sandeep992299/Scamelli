"""The Scamelli Roast Engine™: intelligent, data-driven Lolan Scamelli commentary."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel

from scamelli.config import RoastIntensity
from scamelli.personality.meter import RANK_TIERS, ScamelliMeter, ScamelliMeterResult

if TYPE_CHECKING:
    from scamelli.core import Empire


class RoastReport(BaseModel):
    """Personalized Lolan Scamelli-style financial roast."""

    subject: str
    score: int
    rank: str
    tier_badge: str
    intensity: RoastIntensity
    lolan_quote: str
    official_verdict: str
    behavioral_roasts: list[str]
    fake_billionaire_status: str
    next_mission: str

    def render_confidential_dossier(self) -> str:
        """Render the iconic SCAMELLI CONFIDENTIAL terminal dossier."""
        lines = [
            "=" * 56,
            "👑 SCAMELLI CONFIDENTIAL — LOLAN SCAMELLI HEADQUARTERS",
            "=" * 56,
            f"  SUBJECT:     {self.subject}",
            f"  SCORE:       {self.score} / 100",
            f"  RANK:        {self.rank.upper()} ({self.tier_badge})",
            f"  STATUS:      {self.fake_billionaire_status}",
            f"  ROAST MODE:  {self.intensity.value.upper()}",
            "-" * 56,
            f'  "{self.lolan_quote}"',
            "",
            "  LOLAN'S OFFICIAL VERDICT:",
            f'  "{self.official_verdict}"',
            "",
            "  BEHAVIORAL OBSERVATIONS:",
        ]
        for item in self.behavioral_roasts:
            lines.append(f"   • {item}")
        lines.extend(
            [
                "",
                "  NEXT MISSION:",
                f"  {self.next_mission}",
                "=" * 56,
                "  Lolan Scamelli™ — Billionaire in imagination. Legend by reputation.",
            ]
        )
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.render_confidential_dossier()


_BASE_QUOTES: dict[str, dict[RoastIntensity, str]] = {
    "The Financial Monk": {
        RoastIntensity.FRIENDLY: (
            "You're not yet at Lolan Scamelli level! Even your calculator respects your restraint."
        ),
        RoastIntensity.SAVAGE: (
            "You don't need a financial advisor. You need a champagne hobby. Even Lolan's spreadsheet fell asleep."
        ),
        RoastIntensity.BILLIONAIRE: (
            "My dear minimalist, Lolan cannot even see your flex from the penthouse terrace. Return when you own at least one irrational watch."
        ),
    },
    "The Junior Scamelli": {
        RoastIntensity.FRIENDLY: (
            "You're not yet at Lolan Scamelli level, darling—you haven't even unlocked the free trial of billionaire lifestyle."
        ),
        RoastIntensity.SAVAGE: (
            "Congratulations! Your spending habits applied for a CEO role, and HR put them on probation."
        ),
        RoastIntensity.BILLIONAIRE: (
            "I've seen bigger empires inside a Monopoly game. Keep building, young mogul—your Lamborghini is currently a three-wheeler."
        ),
    },
    "The Professional Flexer": {
        RoastIntensity.FRIENDLY: (
            "Look at that energy! Your Instagram says CEO while your budget says 'let's split the check'."
        ),
        RoastIntensity.SAVAGE: (
            "Your Instagram says CEO. Your bank statement says please contact customer support."
        ),
        RoastIntensity.BILLIONAIRE: (
            "Impressive theater, darling. You wear the tuxedo well—now let us work on owning the building."
        ),
    },
    "The Scamelli Executive": {
        RoastIntensity.FRIENDLY: (
            "Now we're talking! Your confidence is international while your actual empire is still under construction."
        ),
        RoastIntensity.SAVAGE: (
            "Congratulations! Your spending habits have officially been promoted to CEO. Your savings have resigned effective immediately."
        ),
        RoastIntensity.BILLIONAIRE: (
            "Exquisite ambition. Your creditors are nervous, your tailor is thrilled, and Lolan is mildly intrigued."
        ),
    },
    "The Certified Scamelli": {
        RoastIntensity.FRIENDLY: (
            "Lolan has noticed you! His accountant is concerned, but his ego is deeply impressed."
        ),
        RoastIntensity.SAVAGE: (
            "The empire is booming and the bank has placed your account in a witness protection program."
        ),
        RoastIntensity.BILLIONAIRE: (
            "Magnificent! You have mastered the sacred art of looking wildly liquid while your treasury files for emotional support."
        ),
    },
    "THE LOLAN SUPREME": {
        RoastIntensity.FRIENDLY: (
            "THE MASTER HAS ARRIVED! Forget Forbes—Forbes should be asking YOU for an interview!"
        ),
        RoastIntensity.SAVAGE: (
            "There is only one Lolan Scamelli, and somehow your spreadsheet just stole his crown."
        ),
        RoastIntensity.BILLIONAIRE: (
            "Bow before the Supreme Executive! Reality is merely a suggestion, and your accountant has achieved enlightenment."
        ),
    },
}


class RoastEngine:
    """Produces intelligent, context-aware Lolan Scamelli roasts."""

    def __init__(self, intensity: RoastIntensity | str = RoastIntensity.SAVAGE) -> None:
        self.intensity = RoastIntensity(intensity)

    def roast_meter_result(
        self,
        meter_result: ScamelliMeterResult,
        subject: str = "Valued Moguls-in-Training",
    ) -> RoastReport:
        """Generate a personalized roast from a ScamelliMeterResult."""
        dims = meter_result.dimensions
        score = meter_result.score
        rank = meter_result.rank
        badge = meter_result.tier_badge

        quote = _BASE_QUOTES.get(rank, _BASE_QUOTES["The Scamelli Executive"])[self.intensity]

        # Intelligent context-aware roasts inspecting why the user got their score
        observations: list[str] = []
        if dims.get("luxury_addiction", 0) >= 65 and dims.get("cash_flow_drama", 0) >= 55:
            observations.append("You bought the lifestyle. Unfortunately, you forgot to buy the liquidity.")
        elif dims.get("luxury_addiction", 0) >= 65:
            observations.append("Your luxury appetite has a penthouse view and a very patient bank.")

        if dims.get("ceo_confidence", 0) >= 80 and dims.get("empire_illusion", 0) >= 55:
            observations.append("Your confidence has a billion-dollar valuation. Your balance sheet respectfully disagrees.")

        if dims.get("flex_factor", 0) >= 70:
            observations.append("Your money leaves faster than your business partners.")

        if dims.get("cash_flow_drama", 0) >= 70:
            observations.append("Your savings account is basically a historical monument.")
        elif dims.get("cash_flow_drama", 0) <= 25:
            observations.append("Money is actually working for you instead of running away from you. Very suspicious.")

        if score < 40:
            observations.append("You are not yet qualified to park Lolan Scamelli's Lamborghini. Keep leveling up your stats.")

        if not observations:
            observations.append("Balanced delusion levels detected. Lolan sees potential in your spreadsheet.")

        # Next mission calculation
        next_mission = "You sit atop the Scamelli Throne. Guard your crown."
        for low, _high, tier_name, _b, _t in RANK_TIERS:
            if score < low:
                next_mission = f"Reach {low} points to unlock the '{tier_name}' rank."
                break

        if score >= 80:
            status = "UNSTOPPABLE MIRAGE"
            verdict = "Lolan personally signs your fake billionaire press release. Keep the sunglasses on."
        elif score >= 40:
            status = "EMPIRE UNDER CONSTRUCTION"
            verdict = "I've seen bigger empires inside a Monopoly game, yet your confidence is already international."
        else:
            status = "FINANCIAL CIVILIAN"
            verdict = "Too responsible for a scandal, too solvent for a documentary. Respectable—if slightly boring."

        return RoastReport(
            subject=subject,
            score=score,
            rank=rank,
            tier_badge=badge,
            intensity=self.intensity,
            lolan_quote=quote,
            official_verdict=verdict,
            behavioral_roasts=observations,
            fake_billionaire_status=status,
            next_mission=next_mission,
        )

    def roast_empire(self, empire: Empire) -> RoastReport:
        """Compute Scamelli Meter on an Empire and generate its RoastReport."""
        meter = ScamelliMeter(weights=empire.config.meter_weights).from_empire(empire)
        return self.roast_meter_result(meter, subject=empire.name)
