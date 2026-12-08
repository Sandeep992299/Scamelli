"""Example 4: Simulation Lab, Monte Carlo, Scamelli Meter, and Roast Engine."""

from scamelli import (
    EmpireSimulator,
    RoastEngine,
    ScamelliMeter,
    ScenarioLab,
    generate_approval_certificate,
    generate_membership_card,
)

# 1. EmpireSimulator
sim = EmpireSimulator(starting_capital=100_000, monthly_expenses=25_000, monthly_income=10_000)
print(sim.run(months=12).summary())

# 2. ScenarioLab + Monte Carlo
lab = ScenarioLab(monthly_income=5_000, monthly_expenses=3_500, savings=15_000)
print("\nStress Test:", lab.simulate(income_change=-0.20, expense_change=0.10, months=12))
mc = lab.monte_carlo(trials=500, months=24, seed=42)
print(
    f"Monte Carlo (24mo): median={mc.median_ending_savings}, "
    f"depletion_prob={mc.probability_of_depletion * 100:.1f}%"
)

# 3. Scamelli Meter + Roast Engine + Certificates
meter = ScamelliMeter().calculate(
    flex_factor=85,
    empire_illusion=90,
    luxury_addiction=75,
    cash_flow_drama=20,
    ceo_confidence=100,
)
print("\n" + meter.card())
print("\n" + str(RoastEngine("savage").roast_meter_result(meter, subject="Alex Flex")))
print("\n" + generate_approval_certificate("Alex Flex", meter))
print("\n" + generate_membership_card("Alex Flex", meter))
