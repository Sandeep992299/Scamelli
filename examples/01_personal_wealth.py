"""Example 1: Personal wealth & business P&L analysis using Scamelli."""

from scamelli import Empire, calculate_business_pnl

# Personal wealth setup
my_empire = Empire("John Doe", currency="USD", executive_confidence=75)
my_empire.add_asset("Primary Residence", 180_000, category="real_estate", liquid=False)
my_empire.add_asset("Index ETFs", 45_000, category="investments", liquid=True)
my_empire.add_asset("Emergency Savings", 25_000, category="cash", liquid=True)
my_empire.add_liability("Mortgage", 95_000, category="mortgage", interest_rate=0.045)
my_empire.add_liability("Credit Card", 2_500, category="credit_card", interest_rate=0.19)
my_empire.add_income("Software Engineering Salary", 6_500)
my_empire.add_expense("Living & Housing", 3_800, category="operating")
my_empire.add_expense("Weekend Travel", 450, category="lifestyle", is_luxury=True)

print(my_empire.generate_report(mode="professional"))
print()
print(my_empire.scamelli_meter().card())
print()

# Business P&L analysis
pnl = calculate_business_pnl(
    entity_name="Scamelli Cloud SaaS LLC",
    revenue=420_000,
    cogs=85_000,
    operating_expenses=190_000,
    taxes_and_interest=32_000,
)
print(f"Business Net Income: {pnl.net_income} (Net Margin: {pnl.net_margin_pct}%)")
