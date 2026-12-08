"""Core monetary primitives, validation errors, currency handling, and Empire facade."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

from pydantic import BaseModel, Field, field_validator

from scamelli.config import (
    CURRENCY_SYMBOLS,
    ZERO_DECIMAL_CURRENCIES,
    CommunicationMode,
    RoastIntensity,
    ScamelliConfig,
)


class ScamelliError(Exception):
    """Base exception for all Scamelli errors."""


class MonetaryValidationError(ScamelliError, ValueError):
    """Raised when an invalid monetary value or currency is supplied."""


class CurrencyMismatchError(ScamelliError, TypeError):
    """Raised when combining monetary values of different currencies without conversion."""


class InsufficientDataError(ScamelliError, ValueError):
    """Raised when a calculation requires data that was not provided."""


def validate_currency_code(code: str) -> str:
    """Validate and normalize a 3-letter ISO-4217 currency code."""
    if not isinstance(code, str):
        raise MonetaryValidationError(f"Currency code must be a string, got {type(code).__name__}")
    normalized = code.strip().upper()
    if len(normalized) != 3 or not normalized.isalpha():
        raise MonetaryValidationError(f"Invalid ISO currency code: {code!r}")
    return normalized


def to_decimal(value: Decimal | int | float | str, currency: str = "USD") -> Decimal:
    """Safely convert numeric or string values to a quantized Decimal."""
    if isinstance(value, bool):
        raise MonetaryValidationError("Boolean values cannot be converted to monetary amounts.")
    try:
        dec = value if isinstance(value, Decimal) else Decimal(str(value).strip().replace(",", ""))
    except (InvalidOperation, AttributeError, ValueError) as exc:
        raise MonetaryValidationError(f"Invalid monetary amount: {value!r}") from exc

    if not dec.is_finite():
        raise MonetaryValidationError(f"Monetary amount must be finite, got {value!r}")

    curr = validate_currency_code(currency)
    quant = Decimal("1") if curr in ZERO_DECIMAL_CURRENCIES else Decimal("0.01")
    return dec.quantize(quant, rounding=ROUND_HALF_UP)


class Money(BaseModel):
    """Immutable, precision-safe monetary value with explicit currency enforcement."""

    model_config = {"frozen": True}

    amount: Decimal
    currency: str = "USD"

    def __init__(self, **data: Any) -> None:
        curr = validate_currency_code(str(data.get("currency", "USD")))
        if "amount" in data:
            data = {**data, "currency": curr, "amount": to_decimal(data["amount"], currency=curr)}
        else:
            data = {**data, "currency": curr}
        super().__init__(**data)

    @classmethod
    def zero(cls, currency: str = "USD") -> Money:
        """Return a zero Money value in the given currency."""
        return cls(amount=Decimal("0"), currency=currency)

    def _assert_same_currency(self, other: Money) -> None:
        if not isinstance(other, Money):
            raise TypeError(f"Expected Money, got {type(other).__name__}")
        if self.currency != other.currency:
            raise CurrencyMismatchError(
                f"Cannot combine {self.currency} and {other.currency} without explicit currency conversion."
            )

    def __add__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(amount=self.amount + other.amount, currency=self.currency)

    def __sub__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(amount=self.amount - other.amount, currency=self.currency)

    def __neg__(self) -> Money:
        return Money(amount=-self.amount, currency=self.currency)

    def __mul__(self, factor: int | float | Decimal) -> Money:
        if isinstance(factor, bool):
            raise MonetaryValidationError("Cannot multiply Money by boolean.")
        dec_factor = Decimal(str(factor))
        return Money(amount=self.amount * dec_factor, currency=self.currency)

    def __rmul__(self, factor: int | float | Decimal) -> Money:
        return self.__mul__(factor)

    def __lt__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount < other.amount

    def __le__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount <= other.amount

    def __gt__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount > other.amount

    def __ge__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount >= other.amount

    def format(self, include_code: bool = False) -> str:
        """Format monetary amount cleanly with currency symbol."""
        symbol = CURRENCY_SYMBOLS.get(self.currency, f"{self.currency} ")
        decimals = 0 if self.currency in ZERO_DECIMAL_CURRENCIES else 2
        sign = "-" if self.amount < 0 else ""
        abs_amt = abs(self.amount)
        formatted = f"{abs_amt:,.{decimals}f}"
        base = f"{sign}{symbol}{formatted}"
        return f"{base} {self.currency}" if include_code else base

    def __str__(self) -> str:
        return self.format()


class ExchangeRates(BaseModel):
    """Explicit currency conversion table so multi-currency operations stay safe."""

    base_currency: str = "USD"
    rates_to_base: dict[str, Decimal] = Field(default_factory=lambda: {"USD": Decimal("1.0")})

    @field_validator("base_currency", mode="before")
    @classmethod
    def _val_base(cls, v: Any) -> str:
        return validate_currency_code(str(v))

    def set_rate(self, currency: str, rate_to_base: Decimal | float | int | str) -> None:
        """Set how many units of `base_currency` equal 1 unit of `currency`."""
        curr = validate_currency_code(currency)
        dec = Decimal(str(rate_to_base))
        if dec <= 0:
            raise MonetaryValidationError("Exchange rate must be positive.")
        self.rates_to_base[curr] = dec

    def convert(self, money: Money, target_currency: str) -> Money:
        """Convert Money from its currency into `target_currency`."""
        target = validate_currency_code(target_currency)
        if money.currency == target:
            return money
        if money.currency not in self.rates_to_base:
            raise CurrencyMismatchError(
                f"No exchange rate registered for source currency {money.currency}."
            )
        if target not in self.rates_to_base:
            raise CurrencyMismatchError(
                f"No exchange rate registered for target currency {target}."
            )
        in_base = money.amount * self.rates_to_base[money.currency]
        converted = in_base / self.rates_to_base[target]
        return Money(amount=converted, currency=target)


def sum_money(items: Iterable[Money], currency: str = "USD") -> Money:
    """Sum a sequence of Money items safely, enforcing currency consistency."""
    curr = validate_currency_code(currency)
    total = Decimal("0")
    for item in items:
        if item.currency != curr:
            raise CurrencyMismatchError(
                f"Expected currency {curr}, found {item.currency}. Convert currencies explicitly."
            )
        total += item.amount
    return Money(amount=total, currency=curr)


class TransactionRecord(BaseModel):
    """Standardized financial transaction record for auditing and analysis."""

    transaction_id: str = Field(..., min_length=1)
    timestamp: datetime | date
    amount: Decimal
    currency: str = Field(default="USD")
    category: str = Field(default="general")
    merchant: str = Field(default="unknown")
    direction: str = Field(default="debit")  # "debit" (expense) or "credit" (income)
    invoice_id: str | None = None
    description: str = ""

    @field_validator("currency", mode="before")
    @classmethod
    def _val_curr(cls, v: Any) -> str:
        return validate_currency_code(str(v))

    @field_validator("amount", mode="before")
    @classmethod
    def _val_amt(cls, v: Any, info: Any) -> Decimal:
        curr = info.data.get("currency", "USD") if hasattr(info, "data") else "USD"
        return to_decimal(v, currency=curr)

    @field_validator("direction", mode="before")
    @classmethod
    def _val_dir(cls, v: Any) -> str:
        val = str(v).strip().lower()
        if val in {"debit", "expense", "out", "outflow", "dr"}:
            return "debit"
        if val in {"credit", "income", "in", "inflow", "cr"}:
            return "credit"
        raise MonetaryValidationError(
            f"Transaction direction must be 'debit' or 'credit', got {v!r}"
        )


class Empire:
    """High-level Scamelli Empire facade combining wealth tracking, health, SRI, and personality.

    Example:
        >>> from scamelli import Empire
        >>> lolan = Empire("Lolan Scamelli")
        >>> lolan.add_asset("Dubai Mansion", 50_000_000)
        >>> lolan.add_asset("Private Jet", 85_000_000)
        >>> lolan.add_liability("Unpaid Credit Card", 250_000)
        >>> report = lolan.generate_report()
        >>> print(report)
    """

    def __init__(
        self,
        name: str,
        currency: str = "USD",
        executive_confidence: int = 100,
        config: ScamelliConfig | None = None,
        exchange_rates: ExchangeRates | None = None,
    ) -> None:
        from scamelli.finance.assets import AssetPortfolio
        from scamelli.finance.cashflow import CashFlowLedger
        from scamelli.finance.liabilities import LiabilityLedger

        if not name or not name.strip():
            raise ValueError("Empire name must not be empty.")
        self.name = name.strip()
        self.currency = validate_currency_code(currency)
        self.executive_confidence = max(0, min(100, int(executive_confidence)))
        self.config = config or ScamelliConfig(default_currency=self.currency)
        self.exchange_rates = exchange_rates
        self.assets = AssetPortfolio(default_currency=self.currency)
        self.liabilities = LiabilityLedger(default_currency=self.currency)
        self.cashflow = CashFlowLedger(default_currency=self.currency)
        self.luxury_monthly_spend: Decimal = Decimal("0.00")

    def add_asset(
        self,
        name: str,
        value: Decimal | int | float | str,
        category: str = "general",
        liquid: bool = False,
        currency: str | None = None,
    ) -> None:
        """Add an asset to the empire."""
        curr = validate_currency_code(currency) if currency else self.currency
        money = Money(amount=value, currency=curr)
        if curr != self.currency:
            if not self.exchange_rates:
                raise CurrencyMismatchError(
                    f"Asset currency {curr} differs from empire currency {self.currency}. "
                    "Provide ExchangeRates to convert."
                )
            money = self.exchange_rates.convert(money, self.currency)
        self.assets.add(name=name, value=money, category=category, liquid=liquid)

    def add_liability(
        self,
        name: str,
        amount: Decimal | int | float | str,
        category: str = "debt",
        interest_rate: float = 0.0,
        currency: str | None = None,
    ) -> None:
        """Add a liability to the empire."""
        curr = validate_currency_code(currency) if currency else self.currency
        money = Money(amount=amount, currency=curr)
        if curr != self.currency:
            if not self.exchange_rates:
                raise CurrencyMismatchError(
                    f"Liability currency {curr} differs from empire currency {self.currency}. "
                    "Provide ExchangeRates to convert."
                )
            money = self.exchange_rates.convert(money, self.currency)
        self.liabilities.add(
            name=name,
            amount=money,
            category=category,
            interest_rate=interest_rate,
        )

    def add_income(
        self,
        source: str,
        monthly_amount: Decimal | int | float | str,
        category: str = "income",
    ) -> None:
        """Add a recurring monthly income stream."""
        self.cashflow.add_income(
            source=source,
            amount=Money(amount=monthly_amount, currency=self.currency),
            category=category,
        )

    def add_expense(
        self,
        name: str,
        monthly_amount: Decimal | int | float | str,
        category: str = "operating",
        is_luxury: bool = False,
    ) -> None:
        """Add a recurring monthly expense."""
        amt = Money(amount=monthly_amount, currency=self.currency)
        self.cashflow.add_expense(source=name, amount=amt, category=category)
        if is_luxury or category.lower() in {"luxury", "lifestyle", "vip", "yacht", "jet"}:
            self.luxury_monthly_spend += amt.amount

    @property
    def total_assets(self) -> Money:
        """Return total asset value."""
        return self.assets.total()

    @property
    def total_liabilities(self) -> Money:
        """Return total liability value."""
        return self.liabilities.total()

    @property
    def liquid_assets(self) -> Money:
        """Return total liquid asset value."""
        return self.assets.liquid_total()

    @property
    def net_worth(self) -> Money:
        """Return net worth (total assets minus total liabilities)."""
        return self.total_assets - self.total_liabilities

    @property
    def debt_to_asset_ratio(self) -> float:
        """Return debt-to-asset ratio (0.0 if no assets and no liabilities)."""
        assets_val = self.total_assets.amount
        liab_val = self.total_liabilities.amount
        if assets_val <= 0:
            return 1.0 if liab_val > 0 else 0.0
        return float((liab_val / assets_val).quantize(Decimal("0.0001")))

    def asset_distribution(self) -> dict[str, float]:
        """Return asset percentage breakdown by category."""
        return self.assets.allocation_by_category()

    def reality_index(self) -> Any:
        """Compute the Scamelli Reality Index™ (SRI) for this empire."""
        from scamelli.analytics.performance import compute_reality_index

        return compute_reality_index(self)

    def scamelli_meter(self) -> Any:
        """Compute The Scamelli Meter™ from this empire's real financial indicators."""
        from scamelli.personality.meter import ScamelliMeter

        meter = ScamelliMeter(weights=self.config.meter_weights)
        return meter.from_empire(self)

    def roast(self, intensity: RoastIntensity | str | None = None) -> Any:
        """Generate a data-driven Lolan Scamelli roast for this empire."""
        from scamelli.personality.roast import RoastEngine

        chosen = (
            RoastIntensity(intensity)
            if intensity is not None
            else self.config.roast_intensity
        )
        engine = RoastEngine(intensity=chosen)
        return engine.roast_empire(self)

    def generate_report(
        self,
        mode: CommunicationMode | str | None = None,
    ) -> Any:
        """Generate a complete EmpireReport in the chosen personality mode."""
        from scamelli.reporting.empire_report import build_empire_report

        chosen_mode = (
            CommunicationMode(mode) if mode is not None else self.config.default_mode
        )
        return build_empire_report(self, mode=chosen_mode)
