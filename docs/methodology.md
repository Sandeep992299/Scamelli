# Methodology, Formulas & Disclaimers

## 1. Financial Health Score (0–100)

Computed with configurable weights (`HealthScoreWeights`, default sum = `1.0`):

| Component | Default Weight | Benchmark |
| --- | --- | --- |
| Savings Rate | 0.25 | 25%+ monthly savings rate scores 100 |
| Debt-to-Income | 0.20 | <= 10% DTI scores 100 |
| Emergency Coverage | 0.25 | 6+ months liquid reserve scores 100 |
| Cash Flow Margin | 0.15 | Positive = 100, Break-even = 55, Negative = 15 |
| Expense Stability | 0.15 | Coefficient of variation <= 0.10 scores 100 |

## 2. Anomaly Detection Confidence

`TransactionAuditor` reports statistical and rule-based indicators (`spending_spike`, `duplicate_invoice`, `potential_duplicate`, `cashflow_irregularity`, `unusual_round_amount`, and optional `ml_outlier`). Confidence values reflect indicator strength (`0.0–1.0`) and are **not** probabilities of fraud.

## 3. The Scamelli Meter™ & Scamelli Reality Index™ (SRI)

Both are **entertainment and self-reflection indices** designed with transparent weights (`ScamelliMeterWeights`, `RealityIndexWeights`):

- **0–19**: The Financial Monk
- **20–39**: The Junior Scamelli
- **40–59**: The Professional Flexer
- **60–79**: The Scamelli Executive
- **80–94**: The Certified Scamelli
- **95–100**: THE LOLAN SUPREME
