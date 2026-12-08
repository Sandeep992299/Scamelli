"""Self-contained HTML and JSON report exporters."""

from __future__ import annotations

import html
from pathlib import Path
from typing import TYPE_CHECKING

from scamelli.assets import get_logo_data_uri
from scamelli.reporting.charts import render_bar_chart_html

if TYPE_CHECKING:
    from scamelli.analytics.analyzer import AnalysisReport
    from scamelli.reporting.empire_report import EmpireReport


_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" type="image/png" href="{logo_uri}" />
  <title>{title}</title>
  <style>
    :root {{
      --bg: #0c0e13;
      --card: #151923;
      --gold: #d4af37;
      --gold-soft: #f5df96;
      --text: #e9ecf4;
      --muted: #98a2b3;
      --border: #262c3d;
    }}
    body {{
      margin: 0;
      padding: 32px 20px;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 980px; margin: 0 auto; }}
    .hero {{
      display: flex;
      align-items: center;
      gap: 20px;
      border: 1px solid var(--gold);
      background: linear-gradient(135deg, #171a24, #11131a);
      border-radius: 14px;
      padding: 20px 26px;
      margin-bottom: 24px;
    }}
    .hero img.logo {{
      width: 76px;
      height: 76px;
      border-radius: 12px;
      object-fit: cover;
      border: 1px solid var(--gold);
      background: #ffffff;
    }}
    .hero h1 {{ margin: 0 0 6px; color: var(--gold-soft); font-size: 26px; }}
    .tagline {{ color: var(--muted); font-size: 14px; margin: 0; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, minmax(0, 1fr)));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .metric {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
    }}
    .metric .label {{ color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; }}
    .metric .value {{ font-size: 22px; font-weight: 700; color: var(--gold-soft); margin-top: 6px; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 18px;
    }}
    .card h3 {{ margin-top: 0; color: var(--gold-soft); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--border); }}
    th {{ color: var(--muted); font-weight: 600; }}
    .quote {{
      border-left: 4px solid var(--gold);
      padding: 12px 16px;
      background: #1a1f2c;
      border-radius: 0 10px 10px 0;
      font-style: italic;
    }}
    .disclaimer {{ color: var(--muted); font-size: 12px; margin-top: 24px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <img class="logo" src="{logo_uri}" alt="Scamelli Logo" />
      <div>
        <h1>{title}</h1>
        <p class="tagline">{subtitle}</p>
      </div>
    </div>
    <div class="grid">{metrics_html}</div>
    <div class="card">
      <h3>Executive Commentary</h3>
      <div class="quote">{commentary}</div>
    </div>
    {body_sections}
    <p class="disclaimer">{disclaimer}</p>
  </div>
</body>
</html>
"""


def _metric_box(label: str, value: str) -> str:
    return (
        f"<div class='metric'><div class='label'>{html.escape(label)}</div>"
        f"<div class='value'>{html.escape(value)}</div></div>"
    )


def export_analysis_html(report: AnalysisReport, output_path: Path) -> Path:
    """Render an AnalysisReport to a self-contained HTML file."""
    metrics = "".join(
        [
            _metric_box("Total Inflows", str(report.total_income)),
            _metric_box("Total Outflows", str(report.total_expenses)),
            _metric_box("Net Cash Flow", str(report.cash_flow)),
            _metric_box("Health Score", f"{report.health.score:.1f}/100"),
            _metric_box("Scamelli Meter™", f"{report.scamelli_score}/100 ({report.scamelli_rank})"),
            _metric_box("Audit Findings", str(len(report.audit.findings))),
        ]
    )

    cat_items = {k: float(v.amount) for k, v in report.spending_by_category.items()}
    chart_html = render_bar_chart_html("Spending by Category", cat_items, unit_prefix="")

    findings_rows = "".join(
        f"<tr><td>{html.escape(f.transaction_id)}</td><td>{html.escape(f.severity.value)}</td>"
        f"<td>{f.amount:,.2f} {html.escape(f.currency)}</td><td>{html.escape(f.reason)}</td></tr>"
        for f in report.audit.findings[:25]
    )
    findings_html = (
        f"<div class='card'><h3>Explainable Anomaly Findings</h3>"
        f"<table><thead><tr><th>ID</th><th>Severity</th><th>Amount</th><th>Reason</th></tr></thead>"
        f"<tbody>{findings_rows or '<tr><td colspan=4>No anomalies flagged.</td></tr>'}</tbody></table></div>"
    )

    rendered = _HTML_TEMPLATE.format(
        logo_uri=get_logo_data_uri(),
        title=html.escape(f"Scamelli Intelligence Report — {report.title}"),
        subtitle="Know your numbers. Challenge your empire.",
        metrics_html=metrics,
        commentary=html.escape(report.executive_commentary),
        body_sections=chart_html + findings_html,
        disclaimer=html.escape(report.health.disclaimer + " " + report.audit.disclaimer),
    )
    output_path.write_text(rendered, encoding="utf-8")
    return output_path


def export_empire_html(report: EmpireReport, output_path: Path) -> Path:
    """Render an EmpireReport to a self-contained HTML file."""
    metrics = "".join(
        [
            _metric_box("Declared Assets", str(report.declared_net_worth)),
            _metric_box("Actual Net Worth", str(report.actual_net_worth)),
            _metric_box("Total Liabilities", str(report.total_liabilities)),
            _metric_box("Debt / Asset", f"{report.debt_to_asset_ratio * 100:.1f}%"),
            _metric_box("Reality Index™", f"{report.reality_index.score}/100"),
            _metric_box("Scamelli Meter™", f"{report.meter.score}/100"),
        ]
    )
    chart_html = render_bar_chart_html("Asset Distribution (%)", report.asset_distribution, unit_prefix="% ")
    rendered = _HTML_TEMPLATE.format(
        logo_uri=get_logo_data_uri(),
        title=html.escape(f"Scamelli Empire Report — {report.ceo}"),
        subtitle=f"Mode: {report.mode.value} | Luxury Status: {report.luxury_status}",
        metrics_html=metrics,
        commentary=html.escape(report.official_verdict),
        body_sections=chart_html,
        disclaimer=html.escape(report.reality_index.disclaimer),
    )
    output_path.write_text(rendered, encoding="utf-8")
    return output_path
