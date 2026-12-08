"""Tests for TransactionAuditor, FinancialAnalyzer, and Simulation Lab."""

from pathlib import Path

from scamelli import (
    AnomalyConfig,
    EmpireSimulator,
    FinancialAnalyzer,
    ScenarioLab,
    TransactionAuditor,
)


def test_transaction_auditor_detects_duplicates_and_spikes() -> None:
    txns = [
        {"transaction_id": "T1", "timestamp": "2026-01-01", "amount": 90, "category": "groceries", "merchant": "FreshMart", "direction": "debit"},
        {"transaction_id": "T2", "timestamp": "2026-01-03", "amount": 95, "category": "groceries", "merchant": "FreshMart", "direction": "debit"},
        {"transaction_id": "T3", "timestamp": "2026-01-05", "amount": 100, "category": "groceries", "merchant": "FreshMart", "direction": "debit"},
        {"transaction_id": "T4", "timestamp": "2026-01-07", "amount": 88, "category": "groceries", "merchant": "FreshMart", "direction": "debit"},
        {"transaction_id": "T5", "timestamp": "2026-01-09", "amount": 92, "category": "groceries", "merchant": "FreshMart", "direction": "debit"},
        {"transaction_id": "T6", "timestamp": "2026-01-10", "amount": 4500, "category": "groceries", "merchant": "Luxury Caviar", "direction": "debit"},
        {"transaction_id": "T7", "timestamp": "2026-01-12", "amount": 250, "category": "software", "merchant": "CloudCo", "direction": "debit", "invoice_id": "INV-99"},
        {"transaction_id": "T8", "timestamp": "2026-01-13", "amount": 250, "category": "software", "merchant": "CloudCo", "direction": "debit", "invoice_id": "INV-99"},
    ]
    auditor = TransactionAuditor()
    result = auditor.audit(txns)

    assert result.transactions_analyzed == 8
    assert result.potential_duplicates >= 1
    assert result.spending_spikes >= 1
    assert any(f.transaction_id == "T6" and f.indicator_type == "spending_spike" for f in result.findings)
    assert any(f.transaction_id == "T8" and f.indicator_type == "duplicate_invoice" for f in result.findings)
    assert "not proof of fraud" in result.disclaimer


def test_transaction_auditor_optional_ml_mode() -> None:
    txns = [
        {"transaction_id": f"N{i}", "timestamp": f"2026-01-{(i % 28) + 1:02d}", "amount": 50 + (i % 5), "category": "dining", "merchant": "Cafe", "direction": "debit"}
        for i in range(1, 20)
    ]
    txns.append({"transaction_id": "OUT1", "timestamp": "2026-01-25", "amount": 9999.99, "category": "misc", "merchant": "Mystery", "direction": "debit"})
    auditor = TransactionAuditor(config=AnomalyConfig(enable_ml=True))
    res = auditor.audit(txns)
    assert res.transactions_analyzed == 20


def test_financial_analyzer_csv_and_export(tmp_path: Path) -> None:
    csv_path = Path(__file__).resolve().parents[1] / "examples" / "sample_transactions.csv"
    analyzer = FinancialAnalyzer.from_csv(csv_path, starting_balance=5000)
    report = analyzer.analyze()

    assert report.transactions_count == 13
    assert report.total_income.amount > 0
    assert report.total_expenses.amount > 0
    assert len(report.audit.findings) >= 2

    out_html = report.export(tmp_path / "analysis.html")
    assert out_html.exists()
    assert "Scamelli Intelligence Report" in out_html.read_text(encoding="utf-8")


def test_empire_simulator_and_scenario_lab_reproducibility() -> None:
    sim = EmpireSimulator(starting_capital=100_000, monthly_expenses=25_000)
    summary = sim.run(months=12)
    assert summary.runway_months == 4
    assert not summary.sustainable

    lab = ScenarioLab(monthly_income=5_000, monthly_expenses=3_500, savings=15_000)
    sc = lab.simulate(income_change=-0.20, expense_change=0.10, months=12)
    assert sc.adjusted_monthly_income.amount == 4000
    assert sc.adjusted_monthly_expenses.amount == 3850

    mc1 = lab.monte_carlo(trials=100, months=12, seed=42)
    mc2 = lab.monte_carlo(trials=100, months=12, seed=42)
    assert mc1.median_ending_savings == mc2.median_ending_savings
    assert mc1.probability_of_depletion == mc2.probability_of_depletion
