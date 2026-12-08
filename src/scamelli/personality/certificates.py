"""Shareable Lolan Approval Certificates, Membership Cards, Awards, and Leaderboard helpers."""

from __future__ import annotations

from datetime import date
import hashlib
from typing import Any

from scamelli.personality.meter import ScamelliMeterResult


def _membership_id(name: str, score: int) -> str:
    digest = hashlib.sha256(f"{name.strip().lower()}:{score}".encode("utf-8")).hexdigest()[:6].upper()
    return f"SCM-2026-{digest}-VIP"


def generate_approval_certificate(
    holder_name: str,
    meter_result: ScamelliMeterResult,
    issued_on: date | None = None,
) -> str:
    """Generate a shareable Lolan's Approval Certificate."""
    dt = (issued_on or date.today()).isoformat()
    cert_id = _membership_id(holder_name, meter_result.score)
    return "\n".join(
        [
            "╔══════════════════════════════════════════════════════════════╗",
            "║            👑 LOLAN SCAMELLI APPROVAL CERTIFICATE 👑          ║",
            "╠══════════════════════════════════════════════════════════════╣",
            f"║  Certificate ID: {cert_id:<43} ║",
            f"║  Issued To:      {holder_name[:43]:<43} ║",
            f"║  Date:           {dt:<43} ║",
            "║                                                              ║",
            f"║  Scamelli Score: {meter_result.score:>3} / 100                                   ║",
            f"║  Official Rank:  {meter_result.rank:<43} ║",
            f"║  Tier Status:    {meter_result.tier_badge:<43} ║",
            "║                                                              ║",
            "║  Signed: Lolan Scamelli, Imaginary Chief Executive Officer   ║",
            "║  Note:   Entertainment certificate—not valid at any bank.    ║",
            "╚══════════════════════════════════════════════════════════════╝",
        ]
    )


def generate_membership_card(
    holder_name: str,
    meter_result: ScamelliMeterResult,
) -> str:
    """Generate a Fake Billionaire Club Membership Card."""
    member_id = _membership_id(holder_name, meter_result.score)
    tier = "BLACK TITANIUM ILLUSION" if meter_result.score >= 80 else "GOLD OPTIMISM" if meter_result.score >= 40 else "STARTER BRONZE"
    return "\n".join(
        [
            "┌──────────────────────────────────────────────┐",
            "│  SCAMELLI EMPIRE • FAKE BILLIONAIRE CLUB™    │",
            f"│  MEMBER: {holder_name[:35]:<35} │",
            f"│  ID:     {member_id:<35} │",
            f"│  CARD:   {tier:<35} │",
            f"│  RANK:   {meter_result.rank:<35} │",
            "│  CREDIT LIMIT: IMAGINARY                     │",
            "└──────────────────────────────────────────────┘",
        ]
    )


def generate_lolan_supreme_award(holder_name: str, score: int) -> str:
    """Generate the special award for users reaching 95–100 (THE LOLAN SUPREME)."""
    qualified = score >= 95
    status = "AWARD GRANTED" if qualified else f"LOCKED (Need {95 - score} more points)"
    return "\n".join(
        [
            "==========================================================",
            "🏆 THE LOLAN SUPREME AWARD — HALL OF QUESTIONABLE WEALTH 🏆",
            "==========================================================",
            f"  Nominee: {holder_name}",
            f"  Score:   {score}/100",
            f"  Status:  {status}",
            "  Message: "
            + (
                "You have ascended beyond mere spreadsheets into pure executive legend."
                if qualified
                else "Keep polishing your yacht dreams—the Supreme Crown awaits at 95+."
            ),
            "==========================================================",
        ]
    )


def format_leaderboard_entry(
    pseudonym: str,
    meter_result: ScamelliMeterResult,
) -> dict[str, Any]:
    """Create an opt-in, privacy-safe leaderboard payload containing zero raw financial data."""
    return {
        "pseudonym": pseudonym.strip() or "Anonymous Mogul",
        "scamelli_id": _membership_id(pseudonym, meter_result.score),
        "score": meter_result.score,
        "rank": meter_result.rank,
        "tier": meter_result.tier_badge,
        "dimensions": dict(meter_result.dimensions),
        "privacy_guarantee": "Contains score and rank only; zero personal financial figures.",
    }
