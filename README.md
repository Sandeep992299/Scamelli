<p align="center">
  <img src="https://raw.githubusercontent.com/Sandeep992299/Scamelli/main/scamelli.png" alt="Scamelli Logo" width="220" />
</p>

<h1 align="center">👑 SCAMELLI</h1>

<p align="center">
  <strong>The Financial Intelligence Engine That Doesn't Believe Your Excuses.</strong><br/>
  <em>Know your numbers. Challenge your empire.</em>
</p>

> *"Your financial numbers don't lie. But Lolan Scamelli can make them sound expensive."* 👑

Scamelli is a local-first, open-source Python financial intelligence, simulation, and anomaly-detection toolkit — featuring **Lolan Scamelli** as the most financially questionable CEO in open-source history.

---

## 🚀 What Can Scamelli Do?

- **💰 Wealth & Business Intelligence (`scamelli.finance`)** — Decimal-precision net worth, multi-currency safety (`Money`, `ExchangeRates`), assets & liabilities, cash flow, savings rate, portfolio concentration (HHI), and business P&L margins.
- **📊 Financial Health Diagnostics (`scamelli.analytics`)** — Transparent 0–100 financial health score with published formulas, liquidity runway, debt-to-income, and CSV / JSON / Excel / Pandas loaders.
- **🔍 Explainable Anomaly Detection (`scamelli.risk`)** — `TransactionAuditor` flags spending spikes (Z-score & MAD), duplicate invoices, near-duplicate charges, daily cashflow irregularities, round-number transfers, and optional scikit-learn `IsolationForest` outliers — every finding includes a human-readable `reason`, `severity`, and calibrated `confidence`.
- **🧪 Financial Simulation Lab (`scamelli.simulation`)** — `EmpireSimulator` & `ScenarioLab` with deterministic runway modeling, sensitivity grids, and seeded Monte Carlo stress tests.
- **🥂 Luxury Lifestyle Simulator (`scamelli.luxury`)** — Private jet operating costs, mansion carrying costs, supercar depreciation, and luxury-to-income affordability analysis.
- **🔥 The Scamelli Meter™ & Roast Engine (`scamelli.personality`)** — Measure *"How much of a Lolan Scamelli are you?"* across 5 documented dimensions, unlock ranks from *The Financial Monk* to *THE LOLAN SUPREME*, get roasted in `friendly`, `savage`, or `billionaire` mode, and print Approval Certificates, Fake Billionaire Membership Cards, Fake Press Releases, and Emergency Excuses.
- **🔊 Synthesized Sound Effects (`scamelli.sound`)** — Built-in zero-dependency WAV synthesizer (`cha_ching`, `card_declined`, `lolan_fanfare`, `roast_burn`, `audit_alarm`, `jet_takeoff`) with cross-platform playback and `--no-sound` mute mode.
- **🖥️ Rich CLI & HTML Reports (`scamelli.cli`, `scamelli.reporting`)** — Interactive terminal wealth analyzer, Rich dashboards, and self-contained HTML/JSON exports stamped with the official `scamelli.png` icon.

---

## ⚡ Quick Start

### Installation

```bash
pip install scamelli

# Optional extras:
pip install "scamelli[analytics]"   # Pandas, NumPy, Excel & Plotly interactive charts
pip install "scamelli[ai]"          # Scikit-learn IsolationForest anomaly detection
pip install "scamelli[all]"         # Everything
```

### 1. Build Your Own Empire (or Lolan's)

```python
from scamelli import Empire

lolan = Empire("Lolan Scamelli")
lolan.add_asset("Dubai Mansion", 50_000_000, category="mansion")
lolan.add_asset("Private Jet", 85_000_000, category="jet")
lolan.add_asset("Checking Account", 3_500, category="cash", liquid=True)
lolan.add_liability("Unpaid Credit Card", 250_000)

print(lolan.generate_report())
print(lolan.reality_index())
print(lolan.roast(intensity="billionaire"))
```

### 2. Analyze Real Transactions & Detect Anomalies

```python
from scamelli import FinancialAnalyzer, TransactionAuditor

analyzer = FinancialAnalyzer.from_csv("examples/sample_transactions.csv")
report = analyzer.analyze()
print(report.summary())
report.export("scamelli-report.html")

auditor = TransactionAuditor()
audit = auditor.audit("examples/sample_transactions.csv")
for finding in audit.findings:
    print(finding.severity, finding.reason)
```

### 3. Simulate Financial Scenarios & Monte Carlo

```python
from scamelli import ScenarioLab

lab = ScenarioLab(monthly_income=5_000, monthly_expenses=3_500, savings=15_000)
print(lab.simulate(income_change=-0.20, expense_change=0.10, months=12))
mc = lab.monte_carlo(trials=500, months=24, seed=42)
print(mc.median_ending_savings, mc.probability_of_depletion)
```

### 4. Test Yourself on The Scamelli Meter™

```python
from scamelli import ScamelliMeter

meter = ScamelliMeter()
result = meter.calculate(
    flex_factor=85,
    empire_illusion=90,
    luxury_addiction=75,
    cash_flow_drama=20,
    ceo_confidence=100,
)
print(result.card())
print(result.roast(intensity="savage"))
```

---

## 💻 CLI Commands

```bash
scamelli logo                                   # Render scamelli.png as true-color terminal pixel art
scamelli demo                                   # Lolan Scamelli's imaginary empire demo
scamelli interactive                            # Interactive wealth & Scamelli Meter assessment
scamelli status --name "John"                   # Quick empire status
scamelli analyze examples/sample_transactions.csv --export report.html
scamelli audit examples/sample_transactions.csv   # Explainable anomaly & duplicate invoice scan
scamelli luxury --income 120000 --jet-hours 100 # Luxury affordability simulator
scamelli roast --certificate                    # Personalized roast + Approval Certificate
scamelli fortune --situation creditors          # Fortune cookie, emergency excuse & press release
scamelli sound-test                             # Preview synthesized billionaire sound effects
scamelli simulate --monte-carlo                 # ScenarioLab & Monte Carlo CLI
```

---

## 🛡️ Privacy & Disclaimer

- **Local-First:** All financial data stays strictly on your machine. Nothing is ever uploaded or transmitted.
- **Precision & Currency Safety:** All monetary amounts use `decimal.Decimal` and enforce explicit currency matching (`CurrencyMismatchError` if currencies are mixed without explicit `ExchangeRates`).
- **Disclaimer:** Scamelli is an educational and financial analytics software toolkit, not a financial adviser, regulated credit scoring service, or fraud determination system. The **Scamelli Meter™**, **Scamelli Reality Index™**, and **Roast Engine™** are entertainment layers clearly separated from underlying financial calculations.

---

## 📄 License

MIT License — see [LICENSE](https://github.com/Sandeep992299/Scamelli/blob/main/LICENSE).
