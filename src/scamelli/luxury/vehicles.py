"""Supercar depreciation and private jet operating cost models."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from scamelli.core import Money, validate_currency_code


class SupercarReport(BaseModel):
    """Depreciation and carrying cost analysis for a luxury vehicle."""

    model_name: str
    purchase_price: Money
    current_estimated_value: Money
    cumulative_depreciation: Money
    annual_insurance_and_maintenance: Money
    monthly_burn: Money


class Supercar(BaseModel):
    """Models supercar depreciation and annual upkeep."""

    model_name: str = Field(..., min_length=1)
    purchase_price: Decimal = Field(..., gt=0)
    currency: str = Field(default="USD")
    annual_depreciation_rate: float = Field(default=0.15, ge=0.0, le=0.80)
    annual_upkeep_rate: float = Field(default=0.05, ge=0.0, le=0.50)

    def project(self, years_owned: int = 1) -> SupercarReport:
        """Estimate value after `years_owned` and ongoing monthly burn."""
        if years_owned < 0:
            raise ValueError("years_owned must be non-negative.")
        curr = validate_currency_code(self.currency)
        price = Money(amount=self.purchase_price, currency=curr)
        retention = Decimal(str((1.0 - self.annual_depreciation_rate) ** years_owned))
        current = Money(amount=price.amount * retention, currency=curr)
        depreciation = price - current
        upkeep = Money(amount=price.amount * Decimal(str(self.annual_upkeep_rate)), currency=curr)
        avg_annual_dep = (
            depreciation.amount / Decimal(str(max(1, years_owned)))
            if years_owned > 0
            else Decimal("0")
        )
        monthly = Money(amount=(upkeep.amount + avg_annual_dep) / Decimal("12"), currency=curr)
        return SupercarReport(
            model_name=self.model_name,
            purchase_price=price,
            current_estimated_value=current,
            cumulative_depreciation=depreciation,
            annual_insurance_and_maintenance=upkeep,
            monthly_burn=monthly,
        )


class PrivateJetReport(BaseModel):
    """Operating cost breakdown for a private jet."""

    aircraft_name: str
    acquisition_cost: Money
    annual_flight_hours: int
    variable_flight_cost: Money
    annual_fixed_cost: Money
    total_annual_cost: Money
    cost_per_flight_hour: Money
    monthly_burn: Money


class PrivateJet(BaseModel):
    """Models private jet fixed and variable operating expenses."""

    aircraft_name: str = Field(default="Gulfstream G650")
    acquisition_cost: Decimal = Field(default=Decimal("65000000"), gt=0)
    currency: str = Field(default="USD")
    annual_flight_hours: int = Field(default=250, ge=0, le=3000)
    hourly_operating_cost: Decimal = Field(default=Decimal("7500"), gt=0)
    annual_crew_hangar_insurance: Decimal = Field(default=Decimal("1400000"), ge=0)

    def estimate_operating_costs(self) -> PrivateJetReport:
        """Compute annual and hourly operating costs."""
        curr = validate_currency_code(self.currency)
        acq = Money(amount=self.acquisition_cost, currency=curr)
        variable = Money(
            amount=Decimal(str(self.annual_flight_hours)) * self.hourly_operating_cost,
            currency=curr,
        )
        fixed = Money(amount=self.annual_crew_hangar_insurance, currency=curr)
        total = variable + fixed
        per_hour = (
            Money(amount=total.amount / Decimal(str(self.annual_flight_hours)), currency=curr)
            if self.annual_flight_hours > 0
            else Money.zero(curr)
        )
        monthly = Money(amount=total.amount / Decimal("12"), currency=curr)
        return PrivateJetReport(
            aircraft_name=self.aircraft_name,
            acquisition_cost=acq,
            annual_flight_hours=self.annual_flight_hours,
            variable_flight_cost=variable,
            annual_fixed_cost=fixed,
            total_annual_cost=total,
            cost_per_flight_hour=per_hour,
            monthly_burn=monthly,
        )
