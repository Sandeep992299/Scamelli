"""Example 3: Explainable transaction auditing & FinancialAnalyzer CSV workflow."""

from pathlib import Path
from scamelli import FinancialAnalyzer, TransactionAuditor

csv_path = Path(__file__).with_name("sample_transactions.csv")

analyzer = FinancialAnalyzer.from_csv(csv_path, starting_balance=12_000)
report = analyzer.analyze()
print(report.summary())

auditor = TransactionAuditor()
audit = auditor.audit(csv_path)
print()
print(audit.summary())
