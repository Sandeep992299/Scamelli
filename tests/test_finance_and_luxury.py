"""Tests for business P&L, financial ratios, health diagnostics, and luxury simulator."""

from decimal import Decimal
import pytest

from scamelli import LuxuryLifestyleAnalyzer, calculate_business_pnl, evaluate_financial_health
from scamelli.luxury import MansionProfile, PrivateJet, Supercar


def test_business_pnl_calculations() -> None:
    pnl = calculate_business_pnl(
        entity_name="Scamelli Corp",
        revenue=200_000,
        cogs=50_000,
        operating_expenses=80_000,
        taxes_and_interest=20_000,
    )
    assert pnl.gross_profit.amount == Decimal("150000.00")
    assert pnl.ebit.amount == Decimal("70000.00")
    assert pnl.net_income.amount == Decimal("50000.00")
    assert pnl.gross_margin_pct == 75.0
    assert pnl.net_margin_pct == 25.0


def test_health_diagnostics_transparent_scoring() -> None:
    healthy = evaluate_financial_health(
        monthly_income=Decimal("8000"),
        monthly_expenses=Decimal("4500"),
        liquid_assets=Decimal("30000"),
        total_assets=Decimal("150000"),
        total_liabilities=Decimal("10000"),
        monthly_debt_service=Decimal("400"),
        monthly_expense_history=[Decimal("4400"), Decimal("4500"), Decimal("4600")],
    )
    struggling = evaluate_financial_health(
        monthly_income=Decimal("4000"),
        monthly_expenses=Decimal("4800"),
        liquid_assets=Decimal("1000"),
        total_assets=Decimal("10000"),
        total_liabilities=Decimal("40000"),
        monthly_debt_service=Decimal("1800"),
        monthly_expense_history=[Decimal("2000"), Decimal("7500"), Decimal("3000")],
    )
    assert healthy.score > struggling.score
    assert healthy.score >= 80.0
    assert struggling.score < 40.0


def test_luxury_mansion_jet_supercar_and_affordability() -> None:
    mansion = MansionProfile(name="Villa", value=Decimal("10000000")).estimate_costs()
    assert mansion.total_annual_cost.amount > Decimal("0")

    jet = PrivateJet(aircraft_name="G650", annual_flight_hours=200).estimate_operating_costs()
    assert jet.cost_per_flight_hour.amount > Decimal("7500")

    car = Supercar(model_name="Huracan", purchase_price=Decimal("300000")).project(years_owned=2)
    assert car.current_estimated_value.amount < car.purchase_price.amount

    lux = LuxuryLifestyleAnalyzer("Test VIP")
    lux.add_mansion("Villa", 10_000_000)
    lux.add_private_jet("G650", 65_000_000, annual_flight_hours=200)
    lux.add_supercar("Huracan", 300_000, years_owned=2)
    report = lux.analyze(annual_income=300_000, liquid_net_worth=500_000)
    assert report.affordability_status == "FULL SCAMELLI"
    assert report.luxury_to_income_ratio > 1.0
