"""Tests for core monetary validation, currency safety, and Empire facade."""

from decimal import Decimal

import pytest

from scamelli import (
    CommunicationMode,
    CurrencyMismatchError,
    Empire,
    ExchangeRates,
    MonetaryValidationError,
    Money,
)


def test_money_decimal_precision_and_currency_enforcement() -> None:
    usd_a = Money(amount="100.125", currency="usd")
    usd_b = Money(amount=50, currency="USD")
    assert usd_a.currency == "USD"
    assert usd_a.amount == Decimal("100.13")
    assert (usd_a + usd_b).amount == Decimal("150.13")

    eur = Money(amount=25, currency="EUR")
    with pytest.raises(CurrencyMismatchError):
        _ = usd_a + eur


def test_money_rejects_invalid_inputs() -> None:
    with pytest.raises(MonetaryValidationError):
        Money(amount=True, currency="USD")
    with pytest.raises(MonetaryValidationError):
        Money(amount="NaN", currency="USD")
    with pytest.raises(MonetaryValidationError):
        Money(amount=10, currency="INVALID")


def test_exchange_rates_explicit_conversion() -> None:
    rates = ExchangeRates(base_currency="USD")
    rates.set_rate("EUR", "1.10")
    eur = Money(amount=100, currency="EUR")
    converted = rates.convert(eur, "USD")
    assert converted.currency == "USD"
    assert converted.amount == Decimal("110.00")


def test_empire_balance_sheet_and_report(tmp_path) -> None:
    lolan = Empire("Lolan Scamelli", currency="USD", executive_confidence=100)
    lolan.add_asset("Dubai Mansion", 50_000_000, category="mansion")
    lolan.add_asset("Private Jet", 85_000_000, category="jet")
    lolan.add_asset("Cash", 10_000, category="cash", liquid=True)
    lolan.add_liability("Unpaid Credit Card", 250_000)
    lolan.add_income("Masterclasses", 40_000)
    lolan.add_expense("Jet Fuel", 90_000, category="luxury", is_luxury=True)

    assert lolan.total_assets.amount == Decimal("135010000.00")
    assert lolan.total_liabilities.amount == Decimal("250000.00")
    assert lolan.net_worth.amount == Decimal("134760000.00")
    assert lolan.debt_to_asset_ratio < 0.01

    report = lolan.generate_report(mode=CommunicationMode.SCAMELLI)
    rendered = str(report)
    assert "LOLAN SCAMELLI" in rendered
    assert "SCAMELLI METER" in rendered

    html_out = report.export(tmp_path / "empire.html")
    assert html_out.exists()
    assert "Lolan Scamelli" in html_out.read_text(encoding="utf-8")

    json_out = report.export(tmp_path / "empire.json")
    assert json_out.exists()
    assert '"ceo": "Lolan Scamelli"' in json_out.read_text(encoding="utf-8")


def test_empire_rejects_unconverted_mixed_currency() -> None:
    emp = Empire("Mixed", currency="USD")
    with pytest.raises(CurrencyMismatchError):
        emp.add_asset("Paris Flat", 500_000, currency="EUR")
