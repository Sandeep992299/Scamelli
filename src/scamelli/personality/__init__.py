"""Personality module exports."""

from scamelli.personality.certificates import (
    format_leaderboard_entry,
    generate_approval_certificate,
    generate_lolan_supreme_award,
    generate_membership_card,
)
from scamelli.personality.comedy import (
    ForbesEstimate,
    estimate_forbes_rank,
    generate_excuse,
    generate_fortune_cookie,
    generate_press_release,
)
from scamelli.personality.executive import Executive
from scamelli.personality.meter import (
    RANK_TIERS,
    ScamelliMeter,
    ScamelliMeterResult,
    classify_scamelli_rank,
)
from scamelli.personality.roast import RoastEngine, RoastReport

__all__ = [
    "Executive",
    "ForbesEstimate",
    "RANK_TIERS",
    "RoastEngine",
    "RoastReport",
    "ScamelliMeter",
    "ScamelliMeterResult",
    "classify_scamelli_rank",
    "estimate_forbes_rank",
    "format_leaderboard_entry",
    "generate_approval_certificate",
    "generate_excuse",
    "generate_fortune_cookie",
    "generate_lolan_supreme_award",
    "generate_membership_card",
    "generate_press_release",
]
