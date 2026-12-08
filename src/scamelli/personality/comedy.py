"""Extra Lolan Scamelli comedy generators: press releases, excuses, Forbes estimator & fortunes."""

from __future__ import annotations

from datetime import date
import random
from pydantic import BaseModel


_EXCUSES: dict[str, list[str]] = {
    "creditors": [
        "Our wire transfer is currently touring the Swiss Alps for scenic verification.",
        "The treasury department is migrating from spreadsheets to pure manifestation.",
        "Your invoice has been promoted to 'strategic priority pending celestial alignment.'",
    ],
    "auditors": [
        "Those duplicate invoices are simply enthusiasm appearing twice in the ledger.",
        "We classify private jet catering under 'Research & Emotional Development.'",
        "All missing receipts were consumed by our shredding-based sustainability initiative.",
    ],
    "landlord": [
        "Rent is delayed because our liquidity is temporarily on a wellness retreat in Monaco.",
        "Please invoice our imaginary Cayman holding subsidiary, Scamelli Mirage Ltd.",
    ],
    "general": [
        "We are pre-revenue on paper, post-billionaire in spirit.",
        "Cash flow is resting before an aggressive Q4 comeback.",
    ],
}

_FORTUNES: list[str] = [
    "Never check your bank balance on an empty stomach—order truffle fries first.",
    "A luxury watch does not tell time; it tells people you ignored your budget.",
    "Compound interest works slowly. Fake confidence works immediately.",
    "Behind every questionable empire is a spreadsheet crying quietly in the background.",
    "If the credit card declines twice, blame the terminal's negative mindset.",
    "True wealth is passive income. Scamelli wealth is passive denial.",
]


class ForbesEstimate(BaseModel):
    """Humorous fake Forbes billionaire ranking comparison."""

    name: str
    declared_rank: str
    liquid_rank: str
    headline: str


def generate_press_release(
    ceo_name: str = "Lolan Scamelli",
    declared_assets: str = "$135,000,000.00",
    scamelli_rank: str = "THE LOLAN SUPREME",
) -> str:
    """Generate an absurdly confident Lolan Scamelli fake press release."""
    today = date.today().isoformat()
    return "\n".join(
        [
            "================================================================",
            "📰 SCAMELLI GLOBAL NEWSWIRE — FOR IMMEDIATE RELEASE",
            "================================================================",
            f"DATE: {today} | LOCATION: DUBAI / MONACO / IMAGINARY HQ",
            "",
            f"  {ceo_name.upper()} ANNOUNCES RECORD-BREAKING CONFIDENCE",
            f"  DESPITE 'TEMPORARY LIQUIDITY RECONFIGURATION'",
            "",
            f"Today, visionary icon {ceo_name} ({scamelli_rank}) reaffirmed the",
            f"empire's bold valuation of {declared_assets} in aspirational assets.",
            "When asked about the checking account balance, a spokesperson replied:",
            '"Money is a mindset. Our bank simply lacks the vision to process it."',
            "================================================================",
        ]
    )


def generate_excuse(situation: str = "general", seed: int | None = None) -> str:
    """Return a Lolan Scamelli emergency financial excuse."""
    key = situation.strip().lower()
    pool = _EXCUSES.get(key, _EXCUSES["general"])
    rng = random.Random(seed) if seed is not None else random
    return rng.choice(pool)


def generate_fortune_cookie(seed: int | None = None) -> str:
    """Return a humorous Scamelli Empire fortune cookie quote."""
    rng = random.Random(seed) if seed is not None else random
    return rng.choice(_FORTUNES)


def estimate_forbes_rank(
    name: str,
    declared_assets: float,
    liquid_assets: float,
) -> ForbesEstimate:
    """Compare imaginary Forbes hype rank vs actual liquid reality rank."""
    if declared_assets >= 1_000_000_000:
        dec_rank = "Forbes #42 (Imaginary Division)"
    elif declared_assets >= 100_000_000:
        dec_rank = "Forbes #318 (Aspirational Mogul List)"
    elif declared_assets >= 1_000_000:
        dec_rank = "Forbes Local Coffee Shop VIP"
    else:
        dec_rank = "Forbes Waiting Room"

    if liquid_assets >= 10_000_000:
        liq_rank = "#1,200 (Actually Liquid)"
    elif liquid_assets >= 100_000:
        liq_rank = "#842,110 (Solidly Solvent)"
    else:
        liq_rank = "#4,912,884 (Bring Coupons)"

    return ForbesEstimate(
        name=name,
        declared_rank=dec_rank,
        liquid_rank=liq_rank,
        headline=f"{name}: {dec_rank} on Instagram, {liq_rank} at the ATM.",
    )
