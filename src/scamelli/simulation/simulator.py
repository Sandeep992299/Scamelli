"""EmpireSimulator: deterministic cash-flow, depreciation, and runway simulation."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel

from scamelli.core import Money, validate_currency_code


class MonthlySimulationPoint(BaseModel):
    """Single month state in an empire simulation."""

    month: int
    starting_balance: Money
    income: Money
    expenses: Money
    net_cashflow: Money
    ending_balance: Money


class SimulationSummary(BaseModel):
    """Summary of an EmpireSimulator run."""

    currency: str
    months_requested: int
    starting_capital: Money
    ending_capital: Money
    total_income: Money
    total_expenses: Money
    runway_months: int | None  # None if capital never hit zero during horizon
    sustainable: bool
    verdict: str
    timeline: list[MonthlySimulationPoint]

    def summary(self) -> str:
        """Render formatted simulation summary."""
        runway = f"{self.runway_months} months" if self.runway_months is not None else f">{self.months_requested} months (Solvent)"
        lines = [
            "=" * 50,
            "SCAMELLI EMPIRE SIMULATOR",
            "=" * 50,
            f"  Horizon:          {self.months_requested} months",
            f"  Starting capital: {self.starting_capital}",
            f"  Ending capital:   {self.ending_capital}",
            f"  Total income:     {self.total_income}",
            f"  Total expenses:   {self.total_expenses}",
            f"  Runway:           {runway}",
            f"  Sustainable:      {'YES' if self.sustainable else 'NO'}",
            f"  VERDICT:          {self.verdict}",
            "=" * 50,
        ]
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.summary()


class EmpireSimulator:
    """Simulates empire capital trajectory, cash burn, and asset depreciation."""

    def __init__(
        self,
        starting_capital: Decimal | int | float | str,
        monthly_expenses: Decimal | int | float | str,
        monthly_income: Decimal | int | float | str = 0,
        annual_yield_rate: float = 0.0,
        monthly_expense_growth_rate: float = 0.0,
        currency: str = "USD",
    ) -> None:
        self.currency = validate_currency_code(currency)
        self.starting_capital = Money(amount=starting_capital, currency=self.currency)
        self.monthly_expenses = Money(amount=monthly_expenses, currency=self.currency)
        self.monthly_income = Money(amount=monthly_income, currency=self.currency)
        self.annual_yield_rate = annual_yield_rate
        self.monthly_expense_growth_rate = monthly_expense_growth_rate

    def run(self, months: int = 12) -> SimulationSummary:
        """Execute deterministic month-by-month cash flow simulation."""
        if months < 1:
            raise ValueError("months must be >= 1")

        balance = self.starting_capital.amount
        expense = self.monthly_expenses.amount
        monthly_yield = Decimal(str(self.annual_yield_rate / 12.0))
        exp_growth = Decimal(str(self.monthly_expense_growth_rate))

        timeline: list[MonthlySimulationPoint] = []
        tot_inc = Decimal("0")
        tot_exp = Decimal("0")
        runway: int | None = None

        for m in range(1, months + 1):
            start_bal = balance
            yield_earned = max(Decimal("0"), balance) * monthly_yield
            inc = self.monthly_income.amount + yield_earned
            net = inc - expense
            balance = balance + net

            tot_inc += inc
            tot_exp += expense

            if runway is None and balance <= 0:
                runway = m

            timeline.append(
                MonthlySimulationPoint(
                    month=m,
                    starting_balance=Money(amount=start_bal, currency=self.currency),
                    income=Money(amount=inc, currency=self.currency),
                    expenses=Money(amount=expense, currency=self.currency),
                    net_cashflow=Money(amount=net, currency=self.currency),
                    ending_balance=Money(amount=balance, currency=self.currency),
                )
            )
            expense = expense * (Decimal("1") + exp_growth)

        sustainable = balance > 0 and (timeline[-1].net_cashflow.amount >= 0 or runway is None)
        if balance <= 0:
            verdict = f"Capital depleted in month {runway}. The champagne budget needs emergency intervention."
        elif timeline[-1].net_cashflow.amount < 0:
            verdict = "Solvent over horizon, but burning reserves every month."
        else:
            verdict = "Cash-flow positive empire. Reserves are compounding."

        return SimulationSummary(
            currency=self.currency,
            months_requested=months,
            starting_capital=self.starting_capital,
            ending_capital=Money(amount=balance, currency=self.currency),
            total_income=Money(amount=tot_inc, currency=self.currency),
            total_expenses=Money(amount=tot_exp, currency=self.currency),
            runway_months=runway,
            sustainable=sustainable,
            verdict=verdict,
            timeline=timeline,
        )
