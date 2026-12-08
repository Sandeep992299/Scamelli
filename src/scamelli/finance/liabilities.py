"""Liability models and debt ledger utilities."""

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


class Liability(BaseModel):
    """Represents a single financial liability or debt."""

    name: str = Field(..., min_length=1)
    amount: Money
    category: str = Field(default="debt")
    interest_rate: float = Field(default=0.0, ge=0.0, le=5.0)
    monthly_payment: Money | None = None


class LiabilityLedger:
    """Tracks liabilities, interest burden, and debt composition."""

    def __init__(self, default_currency: str = "USD") -> None:
        self.currency = validate_currency_code(default_currency)
        self.items: list[Liability] = []

    def add(
        self,
        name: str,
        amount: Money | Decimal | int | float | str,
        category: str = "debt",
        interest_rate: float = 0.0,
        monthly_payment: Money | Decimal | int | float | str | None = None,
    ) -> Liability:
        """Add a validated liability to the ledger."""
        money = amount if isinstance(amount, Money) else Money(amount=amount, currency=self.currency)
        if money.currency != self.currency:
            raise CurrencyMismatchError(
                f"Liability currency {money.currency} does not match ledger currency {self.currency}."
            )
        if money.amount < 0:
            raise MonetaryValidationError("Liability amount cannot be negative.")
        payment_money: Money | None = None
        if monthly_payment is not None:
            payment_money = (
                monthly_payment
                if isinstance(monthly_payment, Money)
                else Money(amount=monthly_payment, currency=self.currency)
            )
            if payment_money.currency != self.currency:
                raise CurrencyMismatchError(
                    f"Monthly payment currency {payment_money.currency} does not match ledger currency {self.currency}."
                )
        item = Liability(
            name=name.strip(),
            amount=money,
            category=category.strip().lower() or "debt",
            interest_rate=interest_rate,
            monthly_payment=payment_money,
        )
        self.items.append(item)
        return item

    def total(self) -> Money:
        """Return total liability amount."""
        total_dec = sum((item.amount.amount for item in self.items), start=Decimal("0"))
        return Money(amount=total_dec, currency=self.currency)

    def weighted_average_interest(self) -> float:
        """Compute debt-weighted annual interest rate."""
        total_dec = self.total().amount
        if total_dec <= 0:
            return 0.0
        weighted = sum(
            (item.amount.amount * Decimal(str(item.interest_rate)) for item in self.items),
            start=Decimal("0"),
        )
        return float((weighted / total_dec).quantize(Decimal("0.0001")))

    def breakdown_by_category(self) -> dict[str, Money]:
        """Return liability totals grouped by category."""
        buckets: dict[str, Decimal] = defaultdict(Decimal)
        for item in self.items:
            buckets[item.category] += item.amount.amount
        return {k: Money(amount=v, currency=self.currency) for k, v in buckets.items()}
