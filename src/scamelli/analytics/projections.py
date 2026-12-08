"""Growth projections and compound wealth forecasting utilities."""

from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel


class ProjectionPoint(BaseModel):
    """A single year/month projection snapshot."""

    period: int
    projected_wealth: float
    total_contributions: float
    investment_growth: float


def project_compound_wealth(
    starting_capital: float,
    monthly_contribution: float,
    annual_return_rate: float = 0.07,
    months: int = 60,
) -> list[ProjectionPoint]:
    """Project deterministic compound wealth growth over `months`."""
    if months < 1:
        raise ValueError("months must be >= 1")
    monthly_rate = annual_return_rate / 12.0
    balance = float(starting_capital)
    contributed = float(starting_capital)
    points: list[ProjectionPoint] = []

    for m in range(1, months + 1):
        balance = balance * (1.0 + monthly_rate) + float(monthly_contribution)
        contributed += float(monthly_contribution)
        points.append(
            ProjectionPoint(
                period=m,
                projected_wealth=round(balance, 2),
                total_contributions=round(contributed, 2),
                investment_growth=round(balance - contributed, 2),
            )
        )
    return points
