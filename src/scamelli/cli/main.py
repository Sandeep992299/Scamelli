"""Scamelli CLI powered by Click and Rich, complete with sound effects and Lolan comedy."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, FloatPrompt, IntPrompt, Prompt

from scamelli.analytics.analyzer import FinancialAnalyzer
from scamelli.cli.banner import banner_enabled, print_logo
from scamelli.cli.dashboard import (
    build_lolan_demo_empire,
    render_analysis_dashboard,
    render_audit_table,
    render_empire_dashboard,
)
from scamelli.config import CommunicationMode, RoastIntensity
from scamelli.core import Empire
from scamelli.luxury.lifestyle import LuxuryLifestyleAnalyzer
from scamelli.personality.certificates import (
    generate_approval_certificate,
    generate_lolan_supreme_award,
    generate_membership_card,
)
from scamelli.personality.comedy import (
    estimate_forbes_rank,
    generate_excuse,
    generate_fortune_cookie,
    generate_press_release,
)
from scamelli.personality.meter import ScamelliMeter
from scamelli.personality.roast import RoastEngine
from scamelli.risk.anomalies import TransactionAuditor
from scamelli.simulation.lab import ScenarioLab
from scamelli.sound import SoundEngine

console = Console()


def _sound_engine(sound_flag: bool) -> SoundEngine:
    """Disable audio automatically in non-interactive test streams unless explicitly forced."""
    interactive_tty = sys.stdout.isatty()
    return SoundEngine(enabled=sound_flag and interactive_tty)


def _play_cue(ctx: click.Context, effect: str) -> None:
    engine: SoundEngine = ctx.obj["sound"]
    caption = engine.play(effect, blocking=False)
    console.print(f"[bold gold1]{caption}[/bold gold1]")


@click.group(invoke_without_command=True)
@click.version_option(version="0.1.0", prog_name="scamelli")
@click.option("--sound/--no-sound", default=True, show_default=True, help="Enable or mute sound effects.")
@click.option("--banner/--no-banner", default=True, show_default=True, help="Show Scamelli pixel-art terminal banner.")
@click.pass_context
def cli(ctx: click.Context, sound: bool, banner: bool) -> None:
    """👑 SCAMELLI — Financial Intelligence. Questionable Confidence."""
    ctx.ensure_object(dict)
    ctx.obj["sound"] = _sound_engine(sound)
    show_banner = banner_enabled(banner)
    ctx.obj["banner"] = show_banner
    if ctx.invoked_subcommand is None:
        if show_banner:
            print_logo(console)
        console.print(ctx.get_help())
    elif show_banner and ctx.invoked_subcommand != "logo":
        print_logo(console)


@cli.command()
@click.option(
    "--mode",
    type=click.Choice([m.value for m in CommunicationMode], case_sensitive=False),
    default="scamelli",
    show_default=True,
    help="Executive commentary style.",
)
@click.pass_context
def demo(ctx: click.Context, mode: str) -> None:
    """Run Lolan Scamelli's legendary imaginary billionaire empire demo."""
    _play_cue(ctx, "lolan_fanfare")
    lolan = build_lolan_demo_empire()
    report = lolan.generate_report(mode=CommunicationMode(mode))
    render_empire_dashboard(console, report)
    console.print(str(report.reality_index))
    console.print(report.meter.card())
    roast_report = lolan.roast(intensity=RoastIntensity.BILLIONAIRE)
    console.print(roast_report.render_confidential_dossier())
    console.print(generate_membership_card("Lolan Scamelli", report.meter))
    console.print(generate_press_release("Lolan Scamelli", str(report.declared_net_worth), report.meter.rank))
    _play_cue(ctx, "card_declined")


@cli.command()
@click.option("--name", default="Lolan Scamelli", show_default=True, help="Empire owner name.")
@click.option("--currency", default="USD", show_default=True, help="3-letter ISO currency.")
@click.pass_context
def status(ctx: click.Context, name: str, currency: str) -> None:
    """Show quick status of a sample or named Scamelli empire."""
    _play_cue(ctx, "cha_ching")
    emp = build_lolan_demo_empire() if name == "Lolan Scamelli" else Empire(name, currency=currency)
    if name != "Lolan Scamelli":
        emp.add_asset("Cash Reserve", 25_000, category="cash", liquid=True)
        emp.add_income("Primary Income", 5_000)
        emp.add_expense("Living Expenses", 3_200)
    report = emp.generate_report()
    render_empire_dashboard(console, report)


@cli.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--mode",
    type=click.Choice([m.value for m in CommunicationMode], case_sensitive=False),
    default="scamelli",
    show_default=True,
)
@click.option("--export", "export_path", type=click.Path(path_type=Path), default=None, help="Export to .html or .json")
@click.pass_context
def analyze(ctx: click.Context, file_path: Path, mode: str, export_path: Path | None) -> None:
    """Analyze transactions from CSV, JSON, or Excel."""
    analyzer = FinancialAnalyzer.from_file(file_path)
    report = analyzer.analyze(mode=CommunicationMode(mode))
    _play_cue(ctx, "audit_alarm" if report.audit.findings else "cha_ching")
    render_analysis_dashboard(console, report)
    if export_path is not None:
        out = report.export(export_path)
        console.print(f"[green]Report exported to:[/green] {out}")


@cli.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--mode",
    type=click.Choice([m.value for m in CommunicationMode], case_sensitive=False),
    default="scamelli",
    show_default=True,
)
@click.option("--export", "export_path", type=click.Path(path_type=Path), default=None, help="Export to .html or .json")
@click.pass_context
def report(ctx: click.Context, file_path: Path, mode: str, export_path: Path | None) -> None:
    """Generate a full financial report from a transaction file."""
    analyzer = FinancialAnalyzer.from_file(file_path)
    rep = analyzer.analyze(mode=CommunicationMode(mode))
    _play_cue(ctx, "cha_ching")
    render_analysis_dashboard(console, rep)
    if export_path is not None:
        out = rep.export(export_path)
        console.print(f"[green]Report saved to:[/green] {out}")


@cli.command()
@click.argument("file_path", type=click.Path(exists=True, path_type=Path))
@click.option("--ml", is_flag=True, help="Enable optional scikit-learn IsolationForest outlier detection.")
@click.pass_context
def audit(ctx: click.Context, file_path: Path, ml: bool) -> None:
    """Audit transactions for anomalies, spending spikes, and duplicate invoices."""
    from scamelli.config import AnomalyConfig

    auditor = TransactionAuditor(config=AnomalyConfig(enable_ml=ml))
    result = auditor.audit(file_path)
    _play_cue(ctx, "audit_alarm" if result.findings else "cha_ching")
    render_audit_table(console, result)


@cli.command()
@click.option("--owner", default="Aspiring Mogul", show_default=True)
@click.option("--income", type=float, default=250_000.0, show_default=True, help="Annual income.")
@click.option("--liquid", type=float, default=180_000.0, show_default=True, help="Liquid net worth.")
@click.option("--jet-hours", type=int, default=120, show_default=True, help="Annual private jet flight hours.")
@click.option("--mansion-value", type=float, default=3_500_000.0, show_default=True, help="Mansion value.")
@click.option("--supercar-price", type=float, default=280_000.0, show_default=True, help="Supercar purchase price.")
@click.pass_context
def luxury(
    ctx: click.Context,
    owner: str,
    income: float,
    liquid: float,
    jet_hours: int,
    mansion_value: float,
    supercar_price: float,
) -> None:
    """Simulate luxury mansion, supercar, and private jet affordability."""
    _play_cue(ctx, "jet_takeoff")
    sim = LuxuryLifestyleAnalyzer(owner=owner)
    if mansion_value > 0:
        sim.add_mansion("Primary Villa", mansion_value)
    if jet_hours > 0:
        sim.add_private_jet("Gulfstream G550", 45_000_000, annual_flight_hours=jet_hours)
    if supercar_price > 0:
        sim.add_supercar("Lamborghini Huracan", supercar_price, years_owned=2)

    res = sim.analyze(annual_income=income, liquid_net_worth=liquid)
    console.print(
        Panel.fit(
            f"[bold gold1]🥂 SCAMELLI LUXURY SIMULATOR — {res.owner}[/bold gold1]\n"
            f"Annual Luxury Burn: [bold red]{res.total_annual_luxury_cost}[/bold red] "
            f"({res.total_monthly_luxury_cost}/mo)\n"
            f"Luxury / Income Ratio: [bold]{res.luxury_to_income_ratio * 100:.1f}%[/bold]\n"
            f"Liquid Runway: [bold]{res.years_runway_on_liquid_wealth or 0:.2f} years[/bold]\n"
            f"Status: [bold yellow]{res.affordability_status}[/bold yellow]\n\n"
            f"[italic]{res.lolan_commentary}[/italic]",
            border_style="gold1",
        )
    )


@cli.command()
@click.option("--name", default="Player One", show_default=True)
@click.option("--income", type=float, default=None, help="Monthly income.")
@click.option("--expenses", type=float, default=None, help="Monthly expenses.")
@click.option("--assets", type=float, default=None, help="Total assets.")
@click.option("--liabilities", type=float, default=None, help="Total liabilities.")
@click.option("--luxury-spend", type=float, default=0.0, show_default=True, help="Monthly luxury spend.")
@click.option("--confidence", type=int, default=90, show_default=True, help="CEO confidence (0-100).")
@click.option(
    "--intensity",
    type=click.Choice([r.value for r in RoastIntensity], case_sensitive=False),
    default="savage",
    show_default=True,
)
@click.option("--certificate", is_flag=True, help="Print Lolan's Approval Certificate & Membership Card.")
@click.pass_context
def roast(
    ctx: click.Context,
    name: str,
    income: float | None,
    expenses: float | None,
    assets: float | None,
    liabilities: float | None,
    luxury_spend: float,
    confidence: int,
    intensity: str,
    certificate: bool,
) -> None:
    """Get roasted by Lolan Scamelli based on your financial stats!"""
    if income is None:
        income = FloatPrompt.ask("Monthly income", default=5000.0)
    if expenses is None:
        expenses = FloatPrompt.ask("Monthly expenses", default=4200.0)
    if assets is None:
        assets = FloatPrompt.ask("Total assets", default=45000.0)
    if liabilities is None:
        liabilities = FloatPrompt.ask("Total liabilities", default=18000.0)

    meter = ScamelliMeter().from_financials(
        monthly_income=income,
        monthly_expenses=expenses,
        total_assets=assets,
        total_liabilities=liabilities,
        luxury_monthly_spend=luxury_spend,
        ceo_confidence=confidence,
    )
    _play_cue(ctx, "lolan_fanfare" if meter.score >= 80 else "roast_burn")
    roast_rep = RoastEngine(intensity=RoastIntensity(intensity)).roast_meter_result(meter, subject=name)
    console.print(meter.card())
    console.print(roast_rep.render_confidential_dossier())
    forbes = estimate_forbes_rank(name, declared_assets=assets, liquid_assets=max(0.0, assets - liabilities))
    console.print(Panel(forbes.headline, title="Fake Forbes Ranking", border_style="magenta"))
    if certificate:
        console.print(generate_approval_certificate(name, meter))
        console.print(generate_membership_card(name, meter))
        if meter.score >= 95:
            console.print(generate_lolan_supreme_award(name, meter.score))


@cli.command()
@click.pass_context
def interactive(ctx: click.Context) -> None:
    """Interactive Scamelli Wealth Analyzer, Meter, and Roast session."""
    _play_cue(ctx, "lolan_fanfare")
    console.print(
        Panel.fit(
            "[bold gold1]👑 SCAMELLI INTERACTIVE WEALTH ANALYZER[/bold gold1]\n"
            "[dim]Local-first calculation. Your numbers never leave your terminal.[/dim]",
            border_style="gold1",
        )
    )
    name = Prompt.ask("Your name or empire title", default="Future Mogul")
    currency = Prompt.ask("Currency code", default="USD").upper()
    total_assets = FloatPrompt.ask("Total assets", default=120000.0)
    liquid_assets = FloatPrompt.ask("Liquid cash / emergency savings", default=20000.0)
    total_liabilities = FloatPrompt.ask("Total liabilities / debts", default=35000.0)
    monthly_income = FloatPrompt.ask("Monthly income", default=6000.0)
    monthly_expenses = FloatPrompt.ask("Monthly expenses", default=3700.0)
    luxury_spend = FloatPrompt.ask("Monthly luxury / flex spending", default=600.0)
    confidence = IntPrompt.ask("CEO Confidence (0-100)", default=88)
    intensity = Prompt.ask(
        "Roast intensity (friendly / savage / billionaire)",
        default="savage",
        choices=["friendly", "savage", "billionaire"],
    )

    emp = Empire(name, currency=currency, executive_confidence=confidence)
    emp.add_asset("Liquid Reserves", liquid_assets, category="cash", liquid=True)
    non_liquid = max(0.0, total_assets - liquid_assets)
    if non_liquid > 0:
        emp.add_asset("Illiquid & Long-Term Assets", non_liquid, category="investments", liquid=False)
    if total_liabilities > 0:
        emp.add_liability("Total Liabilities", total_liabilities)
    emp.add_income("Primary Income", monthly_income)
    core_exp = max(0.0, monthly_expenses - luxury_spend)
    if core_exp > 0:
        emp.add_expense("Core Living & Operating", core_exp, category="operating")
    if luxury_spend > 0:
        emp.add_expense("Luxury & Lifestyle", luxury_spend, category="luxury", is_luxury=True)

    rep = emp.generate_report()
    _play_cue(ctx, "cha_ching" if rep.actual_net_worth.amount > 0 else "card_declined")
    render_empire_dashboard(console, rep)
    console.print(rep.meter.card())
    roast_rep = emp.roast(intensity=intensity)
    console.print(roast_rep.render_confidential_dossier())

    if Confirm.ask("Generate your Lolan Approval Certificate & Fake Billionaire Card?", default=True):
        console.print(generate_approval_certificate(name, rep.meter))
        console.print(generate_membership_card(name, rep.meter))


@cli.command()
@click.option("--income", type=float, default=5000.0, show_default=True)
@click.option("--expenses", type=float, default=3500.0, show_default=True)
@click.option("--savings", type=float, default=15000.0, show_default=True)
@click.option("--income-change", type=float, default=-0.20, show_default=True, help="Fractional change, e.g. -0.20")
@click.option("--expense-change", type=float, default=0.10, show_default=True, help="Fractional change, e.g. 0.10")
@click.option("--months", type=int, default=12, show_default=True)
@click.option("--monte-carlo", is_flag=True, help="Also run seeded Monte Carlo trials.")
@click.pass_context
def simulate(
    ctx: click.Context,
    income: float,
    expenses: float,
    savings: float,
    income_change: float,
    expense_change: float,
    months: int,
    monte_carlo: bool,
) -> None:
    """Run ScenarioLab what-if stress tests and optional Monte Carlo simulation."""
    lab = ScenarioLab(monthly_income=income, monthly_expenses=expenses, savings=savings)
    res = lab.simulate(income_change=income_change, expense_change=expense_change, months=months)
    _play_cue(ctx, "cha_ching" if res.monthly_net_cashflow.amount >= 0 else "card_declined")
    console.print(Panel(str(res), title="🧪 Scamelli Scenario Lab", border_style="cyan"))
    if monte_carlo:
        mc = lab.monte_carlo(months=months)
        console.print(
            Panel(
                f"Trials: {mc.trials} (seed={mc.seed})\n"
                f"P10 Ending Savings:    {mc.p10_ending_savings}\n"
                f"Median Ending Savings: {mc.median_ending_savings}\n"
                f"P90 Ending Savings:    {mc.p90_ending_savings}\n"
                f"Depletion Probability: {mc.probability_of_depletion * 100:.1f}%\n"
                f"Verdict: {mc.verdict}",
                title="🎲 Monte Carlo Simulation",
                border_style="gold1",
            )
        )


@cli.command()
@click.option("--situation", default="creditors", show_default=True, help="creditors / auditors / landlord / general")
@click.option("--name", default="Lolan Scamelli", show_default=True)
@click.pass_context
def fortune(ctx: click.Context, situation: str, name: str) -> None:
    """Dispense a Scamelli Fortune Cookie, Emergency Excuse, and Fake Press Release."""
    _play_cue(ctx, "cha_ching")
    console.print(Panel(generate_fortune_cookie(), title="🥠 Scamelli Empire Fortune", border_style="gold1"))
    console.print(Panel(generate_excuse(situation), title=f"🎭 Emergency Excuse ({situation})", border_style="cyan"))
    console.print(generate_press_release(ceo_name=name))


@cli.command()
@click.option("--width", type=int, default=30, show_default=True, help="Character width of pixel art.")
@click.option("--raw", is_flag=True, help="Print pixel art only without neofetch info panel.")
def logo(width: int, raw: bool) -> None:
    """Display the Scamelli pixel-art logo in your terminal."""
    print_logo(console, width=width, neofetch=not raw)


@cli.command(name="sound-test")
@click.pass_context
def sound_test(ctx: click.Context) -> None:
    """Preview all synthesized Scamelli sound effects."""
    engine: SoundEngine = ctx.obj["sound"]
    for eff in engine.available_effects():
        cap = engine.play(eff, blocking=True)
        console.print(f"[bold gold1]{eff}[/bold gold1] -> {cap}")


if __name__ == "__main__":
    cli()
