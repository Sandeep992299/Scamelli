"""ScenarioLab: what-if sensitivity analysis and seeded Monte Carlo simulation."""

from __future__ import annotations

import random
from decimal import Decimal

from pydantic import BaseModel

from scamelli.core import Money, validate_currency_code


class ScenarioResult(BaseModel):
    """Result of a single deterministic what-if scenario."""

    currency: str
    months: int
    adjusted_monthly_income: Money
    adjusted_monthly_expenses: Money
    monthly_net_cashflow: Money
    starting_savings: Money
    ending_savings: Money
    runway_months: int | None
    lolan_take: str

    def __str__(self) -> str:
        runway = f"{self.runway_months} months" if self.runway_months is not None else "Indefinite (positive cash flow)"
        return (
            f"Scenario ({self.months} mo) | Monthly Net: {self.monthly_net_cashflow} | "
            f"Ending Savings: {self.ending_savings} | Runway: {runway} | {self.lolan_take}"
        )


class MonteCarloResult(BaseModel):
    """Probabilistic summary across seeded Monte Carlo trajectories."""

    currency: str
    trials: int
    months: int
    seed: int
    median_ending_savings: Money
    p10_ending_savings: Money
    p90_ending_savings: Money
    probability_of_depletion: float
    verdict: str


class ScenarioLab:
    """Interactive financial simulation laboratory for hypothetical stress-testing."""

    def __init__(
        self,
        monthly_income: Decimal | int | float | str,
        monthly_expenses: Decimal | int | float | str,
        savings: Decimal | int | float | str = 0,
        currency: str = "USD",
    ) -> None:
        self.currency = validate_currency_code(currency)
        self.monthly_income = Money(amount=monthly_income, currency=self.currency)
        self.monthly_expenses = Money(amount=monthly_expenses, currency=self.currency)
        self.savings = Money(amount=savings, currency=self.currency)
        self.results: ScenarioResult | None = None

    def simulate(
        self,
        income_change: float = 0.0,
        expense_change: float = 0.0,
        extra_monthly_savings: Decimal | int | float | str = 0,
        extra_debt_payment: Decimal | int | float | str = 0,
        months: int = 12,
    ) -> ScenarioResult:
        """Simulate a hypothetical percentage shock to income and expenses."""
        if months < 1:
            raise ValueError("months must be >= 1")

        adj_inc = Money(
            amount=self.monthly_income.amount * Decimal(str(1.0 + income_change)),
            currency=self.currency,
        )
        extra_sav = Money(amount=extra_monthly_savings, currency=self.currency)
        extra_debt = Money(amount=extra_debt_payment, currency=self.currency)
        adj_exp = Money(
            amount=self.monthly_expenses.amount * Decimal(str(1.0 + expense_change))
            + extra_debt.amount,
            currency=self.currency,
        )
        net = adj_inc - adj_exp + extra_sav

        bal = self.savings.amount
        runway: int | None = None
        for m in range(1, months + 1):
            bal += net.amount
            if runway is None and bal <= 0:
                runway = m

        if bal <= 0:
            take = "Emergency austerity protocol triggered. Cancel the yacht rental."
        elif net.amount < 0:
            take = "Survivable for now, but your savings are silently paying your rent."
        else:
            take = "Positive monthly compounding. The empire survives the stress test."

        res = ScenarioResult(
            currency=self.currency,
            months=months,
            adjusted_monthly_income=adj_inc,
            adjusted_monthly_expenses=adj_exp,
            monthly_net_cashflow=net,
            starting_savings=self.savings,
            ending_savings=Money(amount=bal, currency=self.currency),
            runway_months=runway,
            lolan_take=take,
        )
        self.results = res
        return res

    def monte_carlo(
        self,
        trials: int = 500,
        months: int = 24,
        income_volatility: float = 0.10,
        expense_volatility: float = 0.12,
        annual_investment_return: float = 0.06,
        return_volatility: float = 0.12,
        seed: int = 42,
    ) -> MonteCarloResult:
        """Run reproducible seeded Monte Carlo trials for savings runway & terminal wealth."""
        if trials < 10 or months < 1:
            raise ValueError("trials must be >= 10 and months >= 1")

        rng = random.Random(seed)
        base_inc = float(self.monthly_income.amount)
        base_exp = float(self.monthly_expenses.amount)
        start_sav = float(self.savings.amount)
        monthly_mu = annual_investment_return / 12.0
        monthly_sigma = return_volatility / (12.0 ** 0.5)

        ending_balances: list[float] = []
        depleted_count = 0

        for _ in range(trials):
            bal = start_sav
            depleted = False
            for _m in range(months):
                inc = max(0.0, rng.gauss(base_inc, base_inc * income_volatility))
                exp = max(0.0, rng.gauss(base_exp, base_exp * expense_volatility))
                r = rng.gauss(monthly_mu, monthly_sigma)
                if bal > 0:
                    bal = bal * (1.0 + r)
                bal += inc - exp
                if bal <= 0:
                    depleted = True
            if depleted:
                depleted_count += 1
            ending_balances.append(bal)

        ending_balances.sort()
        p10_idx = max(0, int(0.10 * (trials - 1)))
        p50_idx = trials // 2
        p90_idx = min(trials - 1, int(0.90 * (trials - 1)))
        prob_dep = round(depleted_count / trials, 4)

        if prob_dep >= 0.50:
            verdict = "High depletion risk under realistic volatility. Build buffer immediately."
        elif prob_dep >= 0.15:
            verdict = "Moderate vulnerability to income or expense shocks."
        else:
            verdict = "Resilient trajectory across simulated market and cash-flow shocks."

        return MonteCarloResult(
            currency=self.currency,
            trials=trials,
            months=months,
            seed=seed,
            median_ending_savings=Money(amount=Decimal(str(ending_balances[p50_idx])), currency=self.currency),
            p10_ending_savings=Money(amount=Decimal(str(ending_balances[p10_idx])), currency=self.currency),
            p90_ending_savings=Money(amount=Decimal(str(ending_balances[p90_idx])), currency=self.currency),
            probability_of_depletion=prob_dep,
            verdict=verdict,
        )

    def sensitivity_matrix(
        self,
        income_shocks: list[float] | None = None,
        expense_shocks: list[float] | None = None,
        months: int = 12,
    ) -> list[ScenarioResult]:
        """Evaluate a grid of income and expense shocks."""
        inc_list = income_shocks or [-0.20, -0.10, 0.0, 0.10]
        exp_list = expense_shocks or [0.0, 0.10, 0.25]
        return [
            self.simulate(income_change=inc, expense_change=exp, months=months)
            for inc in inc_list
            for exp in exp_list
        ]
