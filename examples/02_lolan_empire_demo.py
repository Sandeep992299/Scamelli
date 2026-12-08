"""Example 2: Lolan Scamelli's canonical fake billionaire empire & Reality Index™."""

from scamelli import Empire, Executive, LuxuryLifestyleAnalyzer

lolan = Empire("Lolan Scamelli", executive_confidence=100)
lolan.add_asset("Dubai Mansion", 50_000_000, category="mansion")
lolan.add_asset("Private Jet", 85_000_000, category="jet")
lolan.add_asset("Checking Account", 3_500, category="cash", liquid=True)
lolan.add_liability("Unpaid Credit Card", 250_000, category="credit_card", interest_rate=0.24)
lolan.add_income("VIP Mindset Webinars", 35_000)
lolan.add_expense("Jet Fuel & Penthouse Staff", 110_000, category="luxury", is_luxury=True)

print(lolan.generate_report())
print()
print(lolan.reality_index())
print()
print(lolan.roast(intensity="billionaire"))
print()

ceo = Executive("Lolan Scamelli")
print("CEO Statement:", ceo.generate_statement("low_liquidity"))

lux = LuxuryLifestyleAnalyzer("Lolan Scamelli")
lux.add_mansion("Dubai Villa", 50_000_000)
lux.add_private_jet("Gulfstream G650", 65_000_000, annual_flight_hours=300)
lux.add_supercar("Lamborghini Aventador", 520_000, years_owned=2)
lux_report = lux.analyze(annual_income=420_000, liquid_net_worth=3_500)
print(f"\nLuxury Burn: {lux_report.total_annual_luxury_cost}/yr — {lux_report.affordability_status}")
print(lux_report.lolan_commentary)
