"""CLI integration tests via Click CliRunner."""

from pathlib import Path

from click.testing import CliRunner

from scamelli.cli.main import cli


def test_cli_demo_status_luxury_simulate_and_roast() -> None:
    runner = CliRunner()

    res_demo = runner.invoke(cli, ["demo"])
    assert res_demo.exit_code == 0
    assert "SCAMELLI EMPIRE ANALYTICS" in res_demo.output
    assert "THE SCAMELLI METER" in res_demo.output

    res_status = runner.invoke(cli, ["status", "--name", "John"])
    assert res_status.exit_code == 0
    assert "John" in res_status.output

    res_lux = runner.invoke(cli, ["luxury", "--income", "120000", "--jet-hours", "100"])
    assert res_lux.exit_code == 0
    assert "SCAMELLI LUXURY SIMULATOR" in res_lux.output

    res_sim = runner.invoke(cli, ["simulate", "--monte-carlo"])
    assert res_sim.exit_code == 0
    assert "Monte Carlo Simulation" in res_sim.output

    res_roast = runner.invoke(
        cli,
        [
            "roast",
            "--name",
            "Jane",
            "--income",
            "5000",
            "--expenses",
            "4800",
            "--assets",
            "20000",
            "--liabilities",
            "35000",
            "--luxury-spend",
            "1500",
            "--certificate",
        ],
    )
    assert res_roast.exit_code == 0
    assert "SCAMELLI CONFIDENTIAL" in res_roast.output
    assert "APPROVAL CERTIFICATE" in res_roast.output


def test_cli_analyze_and_audit_csv(tmp_path: Path) -> None:
    runner = CliRunner()
    csv_path = str(Path(__file__).resolve().parents[1] / "examples" / "sample_transactions.csv")
    export_html = str(tmp_path / "cli_report.html")

    res_analyze = runner.invoke(cli, ["analyze", csv_path, "--export", export_html])
    assert res_analyze.exit_code == 0
    assert "SCAMELLI INTELLIGENCE ENGINE" in res_analyze.output
    assert Path(export_html).exists()

    res_audit = runner.invoke(cli, ["audit", csv_path])
    assert res_audit.exit_code == 0
    assert "SCAMELLI ANOMALY AUDITOR" in res_audit.output
