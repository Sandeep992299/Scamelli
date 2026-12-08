"""Core financial ratios and personal/portfolio diagnostics."""

from __future__ import annotations

import math
from decimal import Decimal

from pydantic import BaseModel


class FinancialRatios(BaseModel):
    """Standardized financial health & liquidity indicators."""

    savings_rate: float | None = None
    debt_to_asset_ratio: float | None = None
    debt_to_income_ratio: float | None = None
    emergency_fund_months: float | None = None
    liquidity_ratio: float | None = None
    expense_volatility_cv: float | None = None


def compute_financial_ratios(
    *,
    total_assets: Decimal | None = None,
    liquid_assets: Decimal | None = None,
    total_liabilities: Decimal | None = None,
    monthly_income: Decimal | None = None,
    monthly_expenses: Decimal | None = None,
    monthly_debt_service: Decimal | None = None,
    monthly_expense_history: list[Decimal] | None = None,
) -> FinancialRatios:
    """Compute transparent financial ratios without fabricating missing fields."""
    savings_rate: float | None = None
    if monthly_income is not None and monthly_expenses is not None and monthly_income > 0:
        savings_rate = float(((monthly_income - monthly_expenses) / monthly_income).quantize(Decimal("0.0001")))

    debt_to_asset: float | None = None
    if total_assets is not None and total_liabilities is not None:
        if total_assets > 0:
            debt_to_asset = float((total_liabilities / total_assets).quantize(Decimal("0.0001")))
        elif total_liabilities > 0:
            debt_to_asset = 1.0
        else:
            debt_to_asset = 0.0

    debt_to_income: float | None = None
    if monthly_income is not None and monthly_income > 0:
        if monthly_debt_service is not None:
            debt_to_income = float((monthly_debt_service / monthly_income).quantize(Decimal("0.0001")))
        elif total_liabilities is not None:
            annual_inc = monthly_income * Decimal("12")
            debt_to_income = float((total_liabilities / annual_inc).quantize(Decimal("0.0001")))

    emergency_months: float | None = None
    if liquid_assets is not None and monthly_expenses is not None and monthly_expenses > 0:
        emergency_months = float((liquid_assets / monthly_expenses).quantize(Decimal("0.01")))

    liquidity_ratio: float | None = None
    if liquid_assets is not None and total_assets is not None and total_assets > 0:
        liquidity_ratio = float((liquid_assets / total_assets).quantize(Decimal("0.0001")))

    volatility_cv: float | None = None
    if monthly_expense_history and len(monthly_expense_history) >= 2:
        vals = [float(x) for x in monthly_expense_history]
        mean = sum(vals) / len(vals)
        if mean > 0:
            var = sum((v - mean) ** 2 for v in vals) / len(vals)
            volatility_cv = round(math.sqrt(var) / mean, 4)

    return FinancialRatios(
        savings_rate=savings_rate,
        debt_to_asset_ratio=debt_to_asset,
        debt_to_income_ratio=debt_to_income,
        emergency_fund_months=emergency_months,
        liquidity_ratio=liquidity_ratio,
        expense_volatility_cv=volatility_cv,
    )
