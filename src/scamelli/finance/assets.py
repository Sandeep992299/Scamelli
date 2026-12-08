"""Asset portfolio models and valuation utilities."""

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


class Asset(BaseModel):
    """Represents a single financial or physical asset."""

    name: str = Field(..., min_length=1)
    value: Money
    category: str = Field(default="general")
    liquid: bool = Field(default=False)
    annual_yield_rate: float = Field(default=0.0, ge=-1.0, le=5.0)
    annual_depreciation_rate: float = Field(default=0.0, ge=0.0, le=1.0)


class AssetPortfolio:
    """Collection of assets with allocation and liquidity analysis."""

    def __init__(self, default_currency: str = "USD") -> None:
        self.currency = validate_currency_code(default_currency)
        self.items: list[Asset] = []

    def add(
        self,
        name: str,
        value: Money | Decimal | int | float | str,
        category: str = "general",
        liquid: bool = False,
        annual_yield_rate: float = 0.0,
        annual_depreciation_rate: float = 0.0,
    ) -> Asset:
        """Add a validated asset to the portfolio."""
        money = value if isinstance(value, Money) else Money(amount=value, currency=self.currency)
        if money.currency != self.currency:
            raise CurrencyMismatchError(
                f"Asset currency {money.currency} does not match portfolio currency {self.currency}."
            )
        if money.amount < 0:
            raise MonetaryValidationError("Asset value cannot be negative.")
        asset = Asset(
            name=name.strip(),
            value=money,
            category=category.strip().lower() or "general",
            liquid=liquid,
            annual_yield_rate=annual_yield_rate,
            annual_depreciation_rate=annual_depreciation_rate,
        )
        self.items.append(asset)
        return asset

    def total(self) -> Money:
        """Return total portfolio asset value."""
        total_dec = sum((a.value.amount for a in self.items), start=Decimal("0"))
        return Money(amount=total_dec, currency=self.currency)

    def liquid_total(self) -> Money:
        """Return total value of liquid assets."""
        total_dec = sum((a.value.amount for a in self.items if a.liquid), start=Decimal("0"))
        return Money(amount=total_dec, currency=self.currency)

    def allocation_by_category(self) -> dict[str, float]:
        """Return percentage allocation (0–100) per category."""
        total_val = self.total().amount
        if total_val <= 0:
            return {}
        buckets: dict[str, Decimal] = defaultdict(Decimal)
        for asset in self.items:
            buckets[asset.category] += asset.value.amount
        return {
            cat: float(((amt / total_val) * Decimal("100")).quantize(Decimal("0.01")))
            for cat, amt in sorted(buckets.items(), key=lambda x: x[1], reverse=True)
        }

    def concentration_hhi(self) -> float:
        """Compute Herfindahl-Hirschman Index (0 to 10,000) for asset concentration."""
        total_val = self.total().amount
        if total_val <= 0 or not self.items:
            return 0.0
        shares = [(a.value.amount / total_val) * Decimal("100") for a in self.items]
        hhi = sum(s * s for s in shares)
        return float(hhi.quantize(Decimal("0.01")))
