"""Cash flow tracking for income, expenses, and savings capacity."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

from pydantic import BaseModel, Field

from scamelli.core import (
    CurrencyMismatchError,
    MonetaryValidationError,
    Money,
    validate_currency_code,
)


class CashFlowItem(BaseModel):
    """A recurring monthly cash inflow or outflow."""

    source: str = Field(..., min_length=1)
    amount: Money
    category: str = Field(default="general")
    direction: str = Field(default="income")  # "income" or "expense"


class CashFlowSummary(BaseModel):
    """Summary of monthly cash flow performance."""

    currency: str
    monthly_income: Money
    monthly_expenses: Money
    net_monthly_cashflow: Money
    savings_rate: float | None
    expense_by_category: dict[str, Money]


class CashFlowLedger:
    """Tracks recurring monthly income and expenses."""

    def __init__(self, default_currency: str = "USD") -> None:
        self.currency = validate_currency_code(default_currency)
        self.inflows: list[CashFlowItem] = []
        self.outflows: list[CashFlowItem] = []

    def add_income(
        self,
        source: str,
        amount: Money | Decimal | int | float | str,
        category: str = "income",
    ) -> CashFlowItem:
        """Register a monthly income stream."""
        money = amount if isinstance(amount, Money) else Money(amount=amount, currency=self.currency)
        if money.currency != self.currency:
            raise CurrencyMismatchError(
                f"Income currency {money.currency} does not match ledger currency {self.currency}."
            )
        if money.amount < 0:
            raise MonetaryValidationError("Income amount cannot be negative.")
        item = CashFlowItem(
            source=source.strip(),
            amount=money,
            category=category.strip().lower() or "income",
            direction="income",
        )
        self.inflows.append(item)
        return item

    def add_expense(
        self,
        source: str,
        amount: Money | Decimal | int | float | str,
        category: str = "operating",
    ) -> CashFlowItem:
        """Register a monthly expense item."""
        money = amount if isinstance(amount, Money) else Money(amount=amount, currency=self.currency)
        if money.currency != self.currency:
            raise CurrencyMismatchError(
                f"Expense currency {money.currency} does not match ledger currency {self.currency}."
            )
        if money.amount < 0:
            raise MonetaryValidationError("Expense amount cannot be negative.")
        item = CashFlowItem(
            source=source.strip(),
            amount=money,
            category=category.strip().lower() or "operating",
            direction="expense",
        )
        self.outflows.append(item)
        return item

    def total_income(self) -> Money:
        """Return total monthly income."""
        total_dec = sum((item.amount.amount for item in self.inflows), start=Decimal("0"))
        return Money(amount=total_dec, currency=self.currency)

    def total_expenses(self) -> Money:
        """Return total monthly expenses."""
        total_dec = sum((item.amount.amount for item in self.outflows), start=Decimal("0"))
        return Money(amount=total_dec, currency=self.currency)

    def net_cash_flow(self) -> Money:
        """Return monthly surplus or deficit."""
        return self.total_income() - self.total_expenses()

    def savings_rate(self) -> float | None:
        """Return monthly savings rate as ratio (0.25 = 25%), or None if income is zero."""
        inc = self.total_income().amount
        if inc <= 0:
            return None
        net = self.net_cash_flow().amount
        return float((net / inc).quantize(Decimal("0.0001")))

    def summary(self) -> CashFlowSummary:
        """Return structured cash flow summary."""
        buckets: dict[str, Decimal] = defaultdict(Decimal)
        for item in self.outflows:
            buckets[item.category] += item.amount.amount
        return CashFlowSummary(
            currency=self.currency,
            monthly_income=self.total_income(),
            monthly_expenses=self.total_expenses(),
            net_monthly_cashflow=self.net_cash_flow(),
            savings_rate=self.savings_rate(),
            expense_by_category={
                k: Money(amount=v, currency=self.currency) for k, v in buckets.items()
            },
        )
