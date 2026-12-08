"""True-color Unicode half-block pixel-art renderer for scamelli.png."""

from __future__ import annotations

import base64
import os
from pathlib import Path
import zlib

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# Pre-baked 30x28 grayscale pixels cropped from scamelli.png (zero external dependencies)
_BAKED_WIDTH = 30
_BAKED_HEIGHT = 28
_BAKED_ZLIB_B64 = (
    "eNplUF1IU2EY/r6z7bizn7YxM7rQi0BYihfiRYRFBEGBhWFlgRAGFi6EViKhZBQ2dtHopkJBopsK"
    "g6IICgNjojl/0sLMMfajm5OWvyXtdHY85/vezhITz3l4eeHl4X3e53kp3YQMsDz+YnQdgGpBgL9d"
    "qEeOci9PiJqUyWwZQijPiFAjldWsBKcVks3jSlAFVS8TWCtg9voGRz79eugm6l1Csy7UATz9vQq9"
    "PGiVqwxjHzufp751D69rLEtSqyuwv2i31+dqmQdZrcx33Yr3fQ2PpBcSGVBHkqHfE5h55j5ysOk1"
    "1eRV6HpnvhIKo8NUe1ggdxBidDqnvk37S+XLjxkGI73Vnr/vLZVU33hfiYwYYb2FQ+iQvM20TG8i"
    "ZDZj5SxGlp2OtW2ZRKhijGaUO4ztu+y6VhD/a8sSZMoYW27VwFodLDaVxmEzs2Jo4BTGJivLYMai"
    "U5yx1sLG4Q1xGSaOopyoQWmGXOANdIBEiQTBIrzDZuYsds5kdJidHMcZDaxNjwMgAWSmU5lIJDG/"
    "spRKrc6tLMzFQuHZmVg0lAQaP1l/LdZQdz4Nx17Ck7MwUNtTfcnX8Rm8Q3D/afiEp/n6RQDwVJY"
    "udRfUVBxor2wOXRiCul5o86cvnynxV1+50VPccrzx3qOuvqb28lp/w7lOd83dqw+Wh8djkB76El8"
    "DCK+8C0Ly5+T49I/RqcWxie+rwCdnp6Kp5ExkanIp6LK9Wg4l5xJRpVKJRSCiIIhZQchmxT/ZwT3"
    "Fb9Z5QZn+lUgobIFA/welbYH+BWC2Tlk="
)


def _load_pixel_grid(width: int = 30) -> tuple[int, int, list[int]]:
    """Load grayscale pixel grid, dynamically via Pillow if custom width, else baked."""
    if width == _BAKED_WIDTH:
        raw = zlib.decompress(base64.b64decode(_BAKED_ZLIB_B64))
        return _BAKED_WIDTH, _BAKED_HEIGHT, list(raw)

    try:
        from PIL import Image
        from scamelli.assets import get_logo_path

        im = Image.open(get_logo_path()).convert("L").crop((70, 100, 1180, 1135))
        h = max(2, int(round(width * (im.height / im.width))))
        if h % 2 == 1:
            h += 1
        im = im.resize((width, h), Image.Resampling.LANCZOS)
        return width, h, list(im.tobytes())
    except Exception:
        raw = zlib.decompress(base64.b64decode(_BAKED_ZLIB_B64))
        return _BAKED_WIDTH, _BAKED_HEIGHT, list(raw)


def render_logo_text(width: int = 30) -> Text:
    """Render scamelli.png as crisp Unicode half-block (▀) true-color Rich pixel art."""
    w, h, pixels = _load_pixel_grid(width=width)
    art = Text(no_wrap=True)
    for y in range(0, h, 2):
        for x in range(w):
            top = pixels[y * w + x]
            bot = pixels[(y + 1) * w + x] if (y + 1) < h else 255
            # Snap near-white to crisp off-white badge and near-black to deep ink
            top = 248 if top > 240 else top
            bot = 248 if bot > 240 else bot
            fg = f"rgb({top},{top},{top})"
            bg = f"rgb({bot},{bot},{bot})"
            art.append("▀", style=f"{fg} on {bg}")
        if y + 2 < h:
            art.append("\n")
    return art


def print_logo(
    console: Console | None = None,
    width: int = 30,
    neofetch: bool = True,
) -> None:
    """Print the Scamelli pixel-art logo (optionally with neofetch-style system summary)."""
    out = console or Console()
    art = render_logo_text(width=width)
    if not neofetch:
        out.print(art)
        return

    info = Text(no_wrap=True)
    info.append("👑 SCAMELLI ", style="bold gold1")
    info.append("v0.1.0\n", style="bold white")
    info.append("──────────────────────────────────────\n", style="dim")
    rows = [
        ("CEO", "Lolan Scamelli (Imaginary)"),
        ("Engine", "Wealth • Anomalies • Simulation"),
        ("Signature", "Scamelli Meter™ & Roast Engine"),
        ("Modes", "pro | brutal | exec | scamelli"),
        ("Privacy", "100% Local-First (Zero Cloud)"),
        ("Sound", "Synthesized WAV FX"),
        ("Motto", '"Show Me Your Numbers."'),
    ]
    for k, v in rows:
        info.append(f"{k:<9}", style="bold cyan")
        info.append(": ", style="dim")
        info.append(f"{v}\n", style="white")
    info.append("\n")
    for c in ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"):
        info.append("███", style=c)

    grid = Table.grid(padding=(0, 2))
    grid.add_column(no_wrap=True)
    grid.add_column(vertical="middle")
    grid.add_row(Panel(art, border_style="gold1", padding=(0, 1), expand=False), info)
    out.print(grid)


def banner_enabled(flag: bool) -> bool:
    """Return True when the terminal banner should be displayed."""
    env_off = os.environ.get("SCAMELLI_NO_BANNER", "").strip().lower() in {"1", "true", "yes"}
    return flag and not env_off
