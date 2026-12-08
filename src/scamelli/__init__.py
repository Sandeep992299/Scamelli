"""Scamelli: The Fake Empire Financial Intelligence & Analytics Engine.

Engineering wealth. Simulating success. Auditing imaginary empires.
"""

from scamelli.analytics.analyzer import AnalysisReport, FinancialAnalyzer
from scamelli.analytics.health import HealthDiagnosticReport, evaluate_financial_health
from scamelli.analytics.performance import RealityIndexReport, compute_reality_index
from scamelli.assets import get_logo_bytes, get_logo_data_uri, get_logo_path
from scamelli.cli.banner import print_logo, render_logo_text
from scamelli.config import (
    AnomalyConfig,
    CommunicationMode,
    HealthScoreWeights,
    RealityIndexWeights,
    RoastIntensity,
    ScamelliConfig,
    ScamelliMeterWeights,
)
from scamelli.core import (
    CurrencyMismatchError,
    Empire,
    ExchangeRates,
    InsufficientDataError,
    MonetaryValidationError,
    Money,
    ScamelliError,
    TransactionRecord,
)
from scamelli.finance.networth import calculate_business_pnl
from scamelli.luxury.lifestyle import LuxuryLifestyleAnalyzer
from scamelli.luxury.mansion import MansionProfile
from scamelli.luxury.vehicles import PrivateJet, Supercar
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
from scamelli.personality.meter import ScamelliMeter, ScamelliMeterResult
from scamelli.personality.roast import RoastEngine, RoastReport
from scamelli.risk.anomalies import TransactionAuditor
from scamelli.risk.scoring import AuditResult, Finding, Severity
from scamelli.simulation.lab import MonteCarloResult, ScenarioLab, ScenarioResult
from scamelli.simulation.simulator import EmpireSimulator, SimulationSummary
from scamelli.sound import SoundEngine

__version__ = "0.1.0"

__all__ = [
    "AnalysisReport",
    "AnomalyConfig",
    "AuditResult",
    "CommunicationMode",
    "CurrencyMismatchError",
    "Empire",
    "EmpireSimulator",
    "ExchangeRates",
    "Executive",
    "FinancialAnalyzer",
    "Finding",
    "ForbesEstimate",
    "HealthDiagnosticReport",
    "HealthScoreWeights",
    "InsufficientDataError",
    "LuxuryLifestyleAnalyzer",
    "MansionProfile",
    "MonetaryValidationError",
    "Money",
    "MonteCarloResult",
    "PrivateJet",
    "RealityIndexReport",
    "RealityIndexWeights",
    "RoastEngine",
    "RoastIntensity",
    "RoastReport",
    "ScamelliConfig",
    "ScamelliError",
    "ScamelliMeter",
    "ScamelliMeterResult",
    "ScamelliMeterWeights",
    "ScenarioLab",
    "ScenarioResult",
    "Severity",
    "SimulationSummary",
    "SoundEngine",
    "Supercar",
    "TransactionAuditor",
    "TransactionRecord",
    "__version__",
    "calculate_business_pnl",
    "compute_reality_index",
    "estimate_forbes_rank",
    "evaluate_financial_health",
    "format_leaderboard_entry",
    "generate_approval_certificate",
    "generate_excuse",
    "generate_fortune_cookie",
    "generate_lolan_supreme_award",
    "generate_membership_card",
    "generate_press_release",
    "get_logo_bytes",
    "get_logo_data_uri",
    "get_logo_path",
    "print_logo",
    "render_logo_text",
]
