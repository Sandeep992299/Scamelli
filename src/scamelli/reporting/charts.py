"""Chart generation with optional Plotly and built-in pure SVG fallback."""

from __future__ import annotations

import html


def render_bar_chart_html(title: str, items: dict[str, float], unit_prefix: str = "$") -> str:
    """Render an interactive Plotly bar chart if available, else a crisp SVG horizontal bar chart."""
    if not items:
        return f"<div class='card'><h3>{html.escape(title)}</h3><p>No data available.</p></div>"

    try:
        import plotly.graph_objects as go

        fig = go.Figure(
            go.Bar(
                x=list(items.values()),
                y=list(items.keys()),
                orientation="h",
                marker_color="#d4af37",
            )
        )
        fig.update_layout(
            title=title,
            paper_bgcolor="#14161d",
            plot_bgcolor="#14161d",
            font_color="#e8eaf0",
            height=max(260, 48 * len(items)),
            margin=dict(l=20, r=20, t=45, b=20),
        )
        return fig.to_html(full_html=False, include_plotlyjs="cdn")
    except ImportError:
        pass

    # Pure SVG fallback (works everywhere with zero dependencies)
    max_val = max(abs(v) for v in items.values()) or 1.0
    rows_svg: list[str] = []
    y = 14
    for label, val in items.items():
        width = max(4.0, (abs(val) / max_val) * 320.0)
        safe_lbl = html.escape(str(label)[:24])
        rows_svg.append(
            f'<text x="8" y="{y + 13}" fill="#cfd5e2" font-size="12" font-family="system-ui,sans-serif">{safe_lbl}</text>'
            f'<rect x="160" y="{y}" width="{width:.1f}" height="18" rx="4" fill="#d4af37" />'
            f'<text x="{168 + width:.1f}" y="{y + 13}" fill="#f7e39c" font-size="12" font-family="monospace">{unit_prefix}{val:,.2f}</text>'
        )
        y += 30

    height = max(80, y + 10)
    return (
        f"<div class='card'><h3>{html.escape(title)}</h3>"
        f"<svg width='100%' viewBox='0 0 600 {height}' xmlns='http://www.w3.org/2000/svg'>"
        + "".join(rows_svg)
        + "</svg></div>"
    )
