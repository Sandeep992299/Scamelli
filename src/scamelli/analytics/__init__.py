"""Analytics module exports."""

from scamelli.analytics.analyzer import AnalysisReport, FinancialAnalyzer
from scamelli.analytics.health import HealthDiagnosticReport, evaluate_financial_health
from scamelli.analytics.performance import RealityIndexReport, compute_reality_index
from scamelli.analytics.projections import ProjectionPoint, project_compound_wealth

__all__ = [
    "AnalysisReport",
    "FinancialAnalyzer",
    "HealthDiagnosticReport",
    "ProjectionPoint",
    "RealityIndexReport",
    "compute_reality_index",
    "evaluate_financial_health",
    "project_compound_wealth",
]
