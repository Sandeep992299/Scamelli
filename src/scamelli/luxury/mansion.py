"""Mansion and luxury real-estate carrying cost models."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from scamelli.core import Money, validate_currency_code


class MansionCostReport(BaseModel):
    """Annual and monthly carrying cost estimate for a luxury property."""

    name: str
    property_value: Money
    annual_maintenance: Money
    annual_property_tax: Money
    annual_staff_and_security: Money
    annual_insurance_and_utilities: Money
    total_annual_cost: Money
    total_monthly_cost: Money


class MansionProfile(BaseModel):
    """Configuration for a mansion or penthouse asset."""

    name: str = Field(..., min_length=1)
    value: Decimal = Field(..., gt=0)
    currency: str = Field(default="USD")
    maintenance_rate: float = Field(default=0.015, ge=0.0, le=0.25)
    property_tax_rate: float = Field(default=0.012, ge=0.0, le=0.15)
    insurance_rate: float = Field(default=0.006, ge=0.0, le=0.10)
    monthly_staff_cost: Decimal = Field(default=Decimal("12000"))

    def estimate_costs(self) -> MansionCostReport:
        """Compute itemized annual and monthly carrying costs."""
        curr = validate_currency_code(self.currency)
        val = Money(amount=self.value, currency=curr).amount

        maint = Money(amount=val * Decimal(str(self.maintenance_rate)), currency=curr)
        tax = Money(amount=val * Decimal(str(self.property_tax_rate)), currency=curr)
        staff = Money(amount=self.monthly_staff_cost * Decimal("12"), currency=curr)
        ins_util = Money(amount=val * Decimal(str(self.insurance_rate)), currency=curr)

        total_annual = maint + tax + staff + ins_util
        total_monthly = Money(amount=total_annual.amount / Decimal("12"), currency=curr)

        return MansionCostReport(
            name=self.name,
            property_value=Money(amount=val, currency=curr),
            annual_maintenance=maint,
            annual_property_tax=tax,
            annual_staff_and_security=staff,
            annual_insurance_and_utilities=ins_util,
            total_annual_cost=total_annual,
            total_monthly_cost=total_monthly,
        )
