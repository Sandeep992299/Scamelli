"""Billionaire lifestyle affordability analyzer and VIP lifestyle report."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel

from scamelli.core import Money, validate_currency_code
from scamelli.luxury.mansion import MansionCostReport, MansionProfile
from scamelli.luxury.vehicles import PrivateJet, PrivateJetReport, Supercar, SupercarReport


class LuxuryAffordabilityReport(BaseModel):
    """Combined luxury burn and affordability verdict."""

    owner: str
    currency: str
    annual_income: Money
    liquid_net_worth: Money
    total_annual_luxury_cost: Money
    total_monthly_luxury_cost: Money
    luxury_to_income_ratio: float
    years_runway_on_liquid_wealth: float | None
    affordability_status: str
    lolan_commentary: str
    mansions: list[MansionCostReport]
    jets: list[PrivateJetReport]
    supercars: list[SupercarReport]


class LuxuryLifestyleAnalyzer:
    """Evaluates luxury asset carrying costs against income and liquid reserves."""

    def __init__(self, owner: str = "Anonymous VIP", currency: str = "USD") -> None:
        self.owner = owner
        self.currency = validate_currency_code(currency)
        self.mansions: list[MansionProfile] = []
        self.jets: list[PrivateJet] = []
        self.supercars: list[tuple[Supercar, int]] = []

    def add_mansion(
        self,
        name: str,
        value: Decimal | int | float | str,
        monthly_staff_cost: Decimal | int | float | str = 12_000,
    ) -> None:
        """Add a luxury property."""
        self.mansions.append(
            MansionProfile(
                name=name,
                value=Decimal(str(value)),
                currency=self.currency,
                monthly_staff_cost=Decimal(str(monthly_staff_cost)),
            )
        )

    def add_private_jet(
        self,
        aircraft_name: str = "Gulfstream G650",
        acquisition_cost: Decimal | int | float | str = 65_000_000,
        annual_flight_hours: int = 250,
        hourly_operating_cost: Decimal | int | float | str = 7_500,
    ) -> None:
        """Add a private jet."""
        self.jets.append(
            PrivateJet(
                aircraft_name=aircraft_name,
                acquisition_cost=Decimal(str(acquisition_cost)),
                currency=self.currency,
                annual_flight_hours=annual_flight_hours,
                hourly_operating_cost=Decimal(str(hourly_operating_cost)),
            )
        )

    def add_supercar(
        self,
        model_name: str,
        purchase_price: Decimal | int | float | str,
        years_owned: int = 1,
    ) -> None:
        """Add a supercar."""
        car = Supercar(
            model_name=model_name,
            purchase_price=Decimal(str(purchase_price)),
            currency=self.currency,
        )
        self.supercars.append((car, years_owned))

    def analyze(
        self,
        annual_income: Decimal | int | float | str,
        liquid_net_worth: Decimal | int | float | str,
    ) -> LuxuryAffordabilityReport:
        """Compute total luxury burn and affordability verdict."""
        inc = Money(amount=annual_income, currency=self.currency)
        liq = Money(amount=liquid_net_worth, currency=self.currency)

        mansion_reports = [m.estimate_costs() for m in self.mansions]
        jet_reports = [j.estimate_operating_costs() for j in self.jets]
        car_reports = [car.project(years_owned=yrs) for car, yrs in self.supercars]

        annual_total = Decimal("0")
        for m in mansion_reports:
            annual_total += m.total_annual_cost.amount
        for j in jet_reports:
            annual_total += j.total_annual_cost.amount
        for c in car_reports:
            annual_total += c.monthly_burn.amount * Decimal("12")

        tot_ann = Money(amount=annual_total, currency=self.currency)
        tot_mon = Money(amount=annual_total / Decimal("12"), currency=self.currency)

        ratio = (
            float((tot_ann.amount / inc.amount).quantize(Decimal("0.0001")))
            if inc.amount > 0
            else (999.0 if tot_ann.amount > 0 else 0.0)
        )

        runway: float | None = None
        if tot_ann.amount > 0:
            runway = float((max(Decimal("0"), liq.amount) / tot_ann.amount).quantize(Decimal("0.01")))

        if tot_ann.amount == 0:
            status = "MINIMALIST"
            commentary = "Zero luxury fleet detected. Lolan is deeply concerned by your restraint."
        elif ratio <= 0.15 and (runway is None or runway >= 5.0):
            status = "SUSTAINABLY ELITE"
            commentary = "Annoying news for Lolan: you can actually afford your own toys."
        elif ratio <= 0.35:
            status = "STRETCHED VIP"
            commentary = "Your lifestyle is flying first class while your cash flow is in economy."
        elif ratio <= 0.75:
            status = "CRITICAL FLEX"
            commentary = "You bought the lifestyle. Unfortunately, you forgot to buy the revenue."
        else:
            status = "FULL SCAMELLI"
            commentary = (
                "The jet is fueled by pure optimism. Your accountant just updated their resume."
            )

        return LuxuryAffordabilityReport(
            owner=self.owner,
            currency=self.currency,
            annual_income=inc,
            liquid_net_worth=liq,
            total_annual_luxury_cost=tot_ann,
            total_monthly_luxury_cost=tot_mon,
            luxury_to_income_ratio=ratio,
            years_runway_on_liquid_wealth=runway,
            affordability_status=status,
            lolan_commentary=commentary,
            mansions=mansion_reports,
            jets=jet_reports,
            supercars=car_reports,
        )
