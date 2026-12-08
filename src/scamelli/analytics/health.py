"""Transparent Financial Health Diagnostics (0-100 score)."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from scamelli.config import CommunicationMode, HealthScoreWeights
from scamelli.finance.ratios import FinancialRatios, compute_financial_ratios


class HealthDiagnosticReport(BaseModel):
    """Transparent financial health assessment with documented formula breakdown."""

    score: float = Field(..., ge=0.0, le=100.0)
    grade: str
    sub_scores: dict[str, float]
    indicators: dict[str, str]
    insight: str
    recommendation: str
    ratios: FinancialRatios
    disclaimer: str = (
        "Illustrative financial health score based on transparent configurable weights; "
        "not a regulated credit score or personalized financial advice."
    )


def _clamp(val: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, val))


def evaluate_financial_health(
    *,
    monthly_income: Decimal | None = None,
    monthly_expenses: Decimal | None = None,
    liquid_assets: Decimal | None = None,
    total_assets: Decimal | None = None,
    total_liabilities: Decimal | None = None,
    monthly_debt_service: Decimal | None = None,
    monthly_expense_history: list[Decimal] | None = None,
    weights: HealthScoreWeights | None = None,
    mode: CommunicationMode = CommunicationMode.SCAMELLI,
) -> HealthDiagnosticReport:
    """Compute a transparent 0–100 financial health score from available metrics."""
    w = weights or HealthScoreWeights()
    ratios = compute_financial_ratios(
        total_assets=total_assets,
        liquid_assets=liquid_assets,
        total_liabilities=total_liabilities,
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_debt_service=monthly_debt_service,
        monthly_expense_history=monthly_expense_history,
    )

    # Component scores (each 0-100; if missing, scored neutrally at 50 and flagged as N/A)
    if ratios.savings_rate is not None:
        # 25%+ savings rate -> 100; <=0% -> linearly down to 0 at -50%
        if ratios.savings_rate >= 0:
            s_savings = _clamp((ratios.savings_rate / 0.25) * 100.0)
        else:
            s_savings = _clamp(30.0 + (ratios.savings_rate / 0.50) * 30.0)
        savings_label = f"{ratios.savings_rate * 100:.1f}%"
    else:
        s_savings = 50.0
        savings_label = "N/A"

    if ratios.debt_to_income_ratio is not None:
        # Lower DTI is healthier: <= 0.15 -> 100, >= 0.80 -> 0
        s_dti = _clamp(100.0 - max(0.0, ratios.debt_to_income_ratio - 0.10) * 140.0)
        dti_label = f"{ratios.debt_to_income_ratio * 100:.1f}%"
    elif ratios.debt_to_asset_ratio is not None:
        s_dti = _clamp(100.0 - ratios.debt_to_asset_ratio * 100.0)
        dti_label = f"{ratios.debt_to_asset_ratio * 100:.1f}% (debt/asset)"
    else:
        s_dti = 50.0
        dti_label = "N/A"

    if ratios.emergency_fund_months is not None:
        # 6+ months liquid runway -> 100
        s_emerg = _clamp((ratios.emergency_fund_months / 6.0) * 100.0)
        emerg_label = f"{ratios.emergency_fund_months:.1f} months"
    else:
        s_emerg = 50.0
        emerg_label = "N/A"

    if monthly_income is not None and monthly_expenses is not None:
        surplus = monthly_income - monthly_expenses
        if surplus > 0:
            s_cf = 100.0
            cf_label = "Positive"
        elif surplus == 0:
            s_cf = 55.0
            cf_label = "Break-even"
        else:
            s_cf = 15.0
            cf_label = "Negative"
    else:
        s_cf = 50.0
        cf_label = "N/A"

    if ratios.expense_volatility_cv is not None:
        # CV <= 0.10 -> 100, CV >= 0.60 -> 15
        s_vol = _clamp(100.0 - max(0.0, ratios.expense_volatility_cv - 0.10) * 170.0)
        if ratios.expense_volatility_cv <= 0.15:
            vol_label = "Low"
        elif ratios.expense_volatility_cv <= 0.35:
            vol_label = "Moderate"
        else:
            vol_label = "High"
    else:
        s_vol = 60.0
        vol_label = "Not tracked"

    total = round(
        s_savings * w.savings_rate
        + s_dti * w.debt_to_income
        + s_emerg * w.emergency_coverage
        + s_cf * w.cash_flow_margin
        + s_vol * w.expense_stability,
        1,
    )

    if total >= 85:
        grade = "A (Resilient)"
    elif total >= 70:
        grade = "B (Healthy)"
    elif total >= 50:
        grade = "C (Needs Attention)"
    elif total >= 30:
        grade = "D (Fragile)"
    else:
        grade = "F (Critical)"

    if mode == CommunicationMode.PROFESSIONAL:
        insight = (
            "Financial indicators show strong surplus and liquidity."
            if total >= 70
            else "Liquidity buffer or debt-to-income indicators show elevated pressure."
        )
    elif mode == CommunicationMode.BRUTAL_TRUTH:
        insight = (
            "Your numbers actually make sense. Keep compounding."
            if total >= 70
            else "You are spending faster than your safety net can catch you."
        )
    elif mode == CommunicationMode.EXECUTIVE:
        insight = (
            "Treasury balance and operating margins support strategic expansion."
            if total >= 70
            else "Balance sheet requires immediate cost discipline and liquidity preservation."
        )
    else:
        insight = (
            "Your income is doing its job. Your expenses are getting a little too comfortable."
            if total >= 55
            else "The empire is glowing on Instagram, while the savings account is sending SOS signals."
        )

    recommendation = (
        "Maintain current savings discipline and diversify long-term investments."
        if total >= 75
        else "Review recurring expenses, prioritize high-interest debt reduction, and build a 3–6 month liquid reserve."
    )

    return HealthDiagnosticReport(
        score=total,
        grade=grade,
        sub_scores={
            "savings_rate": round(s_savings, 1),
            "debt_to_income": round(s_dti, 1),
            "emergency_coverage": round(s_emerg, 1),
            "cash_flow_margin": round(s_cf, 1),
            "expense_stability": round(s_vol, 1),
        },
        indicators={
            "Savings rate": savings_label,
            "Debt-to-income": dti_label,
            "Emergency coverage": emerg_label,
            "Monthly cash flow": cf_label,
            "Expense volatility": vol_label,
        },
        insight=insight,
        recommendation=recommendation,
        ratios=ratios,
    )
