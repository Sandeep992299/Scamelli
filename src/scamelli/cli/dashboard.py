"""Rich terminal dashboard rendering helpers and Lolan Scamelli demo builder."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from scamelli.analytics.analyzer import AnalysisReport
from scamelli.core import Empire
from scamelli.reporting.empire_report import EmpireReport
from scamelli.risk.scoring import AuditResult


def build_lolan_demo_empire() -> Empire:
    """Create the canonical fictional Lolan Scamelli demo empire."""
    lolan = Empire("Lolan Scamelli", currency="USD", executive_confidence=100)
    lolan.add_asset("Dubai Penthouse Illusion", 50_000_000, category="mansion", liquid=False)
    lolan.add_asset("Gulfstream G650 (Leased Vibes)", 85_000_000, category="jet", liquid=False)
    lolan.add_asset("Checking Account (Emergency Latte Fund)", 4_200, category="cash", liquid=True)
    lolan.add_liability("Unpaid Black Card", 250_000, category="credit_card", interest_rate=0.24)
    lolan.add_liability("Yacht Broker Invoice", 1_400_000, category="luxury_debt", interest_rate=0.14)
    lolan.add_income("Motivational Masterclasses", 45_000, category="business")
    lolan.add_expense("Private Jet Fuel & Crew", 85_000, category="luxury", is_luxury=True)
    lolan.add_expense("Dubai Penthouse Staff", 32_000, category="luxury", is_luxury=True)
    lolan.add_expense("Designer Wardrobe & Espresso", 18_000, category="lifestyle", is_luxury=True)
    return lolan


def render_empire_dashboard(console: Console, report: EmpireReport) -> None:
    """Render a full Rich dashboard for an EmpireReport."""
    console.print(
        Panel.fit(
            f"[bold gold1]👑 SCAMELLI EMPIRE ANALYTICS[/bold gold1]\n"
            f"[dim]CEO:[/dim] [bold white]{report.ceo}[/bold white]   "
            f"[dim]Mode:[/dim] [cyan]{report.mode.value}[/cyan]",
            border_style="gold1",
        )
    )

    metrics_table = Table(title="Financial & Reality Snapshot", show_header=True, header_style="bold gold1")
    metrics_table.add_column("Metric", style="bold")
    metrics_table.add_column("Value", justify="right")
    metrics_table.add_column("Assessment", style="dim")

    metrics_table.add_row("Declared Assets", str(report.declared_net_worth), "Headline flex")
    metrics_table.add_row("Total Liabilities", str(report.total_liabilities), report.credit_status)
    metrics_table.add_row("Actual Net Worth", str(report.actual_net_worth), "Assets minus liabilities")
    metrics_table.add_row("Liquid Assets", str(report.liquid_assets), report.liquidity_status)
    metrics_table.add_row("Debt-to-Asset Ratio", f"{report.debt_to_asset_ratio * 100:.1f}%", "Leverage")
    metrics_table.add_row("Financial Health", f"{report.health.score:.1f}/100", report.health.grade)
    metrics_table.add_row("Reality Index™ (SRI)", f"{report.reality_index.score}/100", report.reality_index.financial_reality)
    metrics_table.add_row("Scamelli Meter™", f"{report.meter.score}/100", report.meter.rank)
    console.print(metrics_table)

    if report.asset_distribution:
        dist_table = Table(title="Asset Distribution", show_header=True, header_style="bold cyan")
        dist_table.add_column("Category")
        dist_table.add_column("Share", justify="right")
        for cat, pct in report.asset_distribution.items():
            dist_table.add_row(cat, f"{pct:.2f}%")
        console.print(dist_table)

    console.print(
        Panel(
            f"[bold yellow]OFFICIAL VERDICT:[/bold yellow] {report.official_verdict}\n"
            f"[dim]{report.reality_index.disclaimer}[/dim]",
            border_style="yellow",
        )
    )


def render_analysis_dashboard(console: Console, report: AnalysisReport) -> None:
    """Render a Rich dashboard for an AnalysisReport."""
    console.print(
        Panel.fit(
            f"[bold gold1]👑 SCAMELLI INTELLIGENCE ENGINE — {report.title}[/bold gold1]\n"
            f"[dim]Transactions:[/dim] {report.transactions_count:,}   "
            f"[dim]Scamelli Meter™:[/dim] [bold magenta]{report.scamelli_score}/100 ({report.scamelli_rank})[/bold magenta]",
            border_style="gold1",
        )
    )

    tbl = Table(show_header=True, header_style="bold gold1")
    tbl.add_column("Metric")
    tbl.add_column("Value", justify="right")
    tbl.add_row("Total Inflows", str(report.total_income))
    tbl.add_row("Total Outflows", str(report.total_expenses))
    tbl.add_row("Net Cash Flow", str(report.cash_flow))
    tbl.add_row("Estimated Net Position", str(report.net_worth))
    tbl.add_row("Savings Rate", f"{report.savings_rate * 100:.1f}%" if report.savings_rate is not None else "N/A")
    tbl.add_row("Financial Health Score", f"{report.health.score:.1f}/100 ({report.health.grade})")
    tbl.add_row("Anomaly Risk Score", f"{report.audit.risk_indicator_score:.1f}/100 ({len(report.audit.findings)} findings)")
    console.print(tbl)

    if report.spending_by_category:
        cat_tbl = Table(title="Top Spending Categories", header_style="bold cyan")
        cat_tbl.add_column("Category")
        cat_tbl.add_column("Amount", justify="right")
        for cat, amt in list(report.spending_by_category.items())[:8]:
            cat_tbl.add_row(cat, str(amt))
        console.print(cat_tbl)

    console.print(Panel(f"[italic]{report.executive_commentary}[/italic]", title="Lolan Insight", border_style="yellow"))


def render_audit_table(console: Console, audit: AuditResult) -> None:
    """Render explainable TransactionAuditor findings with Rich."""
    console.print(
        Panel.fit(
            f"[bold gold1]🔍 SCAMELLI ANOMALY AUDITOR[/bold gold1]\n"
            f"Analyzed: [bold]{audit.transactions_analyzed:,}[/bold] | "
            f"Findings: [bold red]{len(audit.findings)}[/bold red] | "
            f"Risk Indicator Score: [bold]{audit.risk_indicator_score:.1f}/100[/bold]",
            border_style="gold1",
        )
    )

    if audit.findings:
        t = Table(show_header=True, header_style="bold cyan")
        t.add_column("Txn ID", style="bold")
        t.add_column("Type")
        t.add_column("Severity")
        t.add_column("Conf.", justify="right")
        t.add_column("Amount", justify="right")
        t.add_column("Explanation")
        for f in audit.findings[:30]:
            sev_color = {"CRITICAL": "red", "HIGH": "bright_red", "MEDIUM": "yellow", "LOW": "green"}[f.severity.value]
            t.add_row(
                f.transaction_id,
                f.indicator_type,
                f"[{sev_color}]{f.severity.value}[/{sev_color}]",
                f"{int(round(f.confidence * 100))}%",
                f"{f.amount:,.2f} {f.currency}",
                f.reason,
            )
        console.print(t)
    else:
        console.print("[green]No unusual patterns detected in the supplied transactions.[/green]")

    console.print(f"[bold]VERDICT:[/bold] {audit.verdict}")
    console.print(f"[dim]{audit.disclaimer}[/dim]")
