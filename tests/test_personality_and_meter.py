"""Tests for Scamelli Meter, Roast Engine, Executive Personality, and Certificates."""

import pytest

from scamelli import (
    CommunicationMode,
    Executive,
    InsufficientDataError,
    RoastEngine,
    RoastIntensity,
    ScamelliMeter,
    format_leaderboard_entry,
    generate_approval_certificate,
    generate_lolan_supreme_award,
    generate_membership_card,
)


def test_scamelli_meter_manual_and_missing_data_guard() -> None:
    meter = ScamelliMeter()
    with pytest.raises(InsufficientDataError):
        meter.calculate(flex_factor=80, empire_illusion=70)

    res = meter.calculate(
        flex_factor=85,
        empire_illusion=90,
        luxury_addiction=75,
        cash_flow_drama=20,
        ceo_confidence=100,
    )
    assert res.score == 74
    assert res.rank == "The Scamelli Executive"
    assert "THE SCAMELLI METER" in res.card()


def test_scamelli_meter_from_financials_and_ranks() -> None:
    meter = ScamelliMeter()
    monk = meter.from_financials(
        monthly_income=10_000,
        monthly_expenses=3_000,
        total_assets=200_000,
        total_liabilities=0,
        liquid_assets=100_000,
        ceo_confidence=30,
    )
    assert monk.score < 20
    assert monk.rank == "The Financial Monk"

    lolan_tier = meter.from_financials(
        monthly_income=4_000,
        monthly_expenses=9_000,
        total_assets=50_000,
        total_liabilities=120_000,
        liquid_assets=200,
        luxury_monthly_spend=4_000,
        luxury_assets_value=45_000,
        ceo_confidence=100,
    )
    assert lolan_tier.score >= 80


def test_roast_engine_intensities_and_context_awareness() -> None:
    meter = ScamelliMeter().calculate(
        flex_factor=20,
        empire_illusion=25,
        luxury_addiction=15,
        cash_flow_drama=20,
        ceo_confidence=40,
    )
    roast_friendly = RoastEngine(RoastIntensity.FRIENDLY).roast_meter_result(meter, subject="Rookie")
    assert "not yet at Lolan Scamelli level" in roast_friendly.lolan_quote
    assert any("Lamborghini" in line for line in roast_friendly.behavioral_roasts)

    roast_savage = RoastEngine(RoastIntensity.SAVAGE).roast_meter_result(
        ScamelliMeter().calculate(
            flex_factor=90,
            empire_illusion=95,
            luxury_addiction=95,
            cash_flow_drama=95,
            ceo_confidence=100,
        )
    )
    assert roast_savage.score == 95
    assert roast_savage.rank == "THE LOLAN SUPREME"
    assert "SCAMELLI CONFIDENTIAL" in str(roast_savage)


def test_executive_modes_and_certificates() -> None:
    ceo = Executive("Lolan Scamelli")
    scamelli_stmt = ceo.generate_statement("low_liquidity", mode=CommunicationMode.SCAMELLI)
    pro_stmt = ceo.generate_statement("low_liquidity", mode=CommunicationMode.PROFESSIONAL)
    assert "imaginary treasury" in scamelli_stmt
    assert "Liquid reserves" in pro_stmt

    meter_res = ScamelliMeter().calculate(
        flex_factor=95,
        empire_illusion=95,
        luxury_addiction=95,
        cash_flow_drama=95,
        ceo_confidence=100,
    )
    cert = generate_approval_certificate("Lolan Junior", meter_res)
    card = generate_membership_card("Lolan Junior", meter_res)
    award = generate_lolan_supreme_award("Lolan Junior", meter_res.score)
    lb = format_leaderboard_entry("AnonMogul", meter_res)

    assert "APPROVAL CERTIFICATE" in cert
    assert "FAKE BILLIONAIRE CLUB" in card
    assert "AWARD GRANTED" in award
    assert lb["score"] == 96
    assert "zero personal financial figures" in lb["privacy_guarantee"]
