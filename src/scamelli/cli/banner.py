"""True-color Unicode half-block pixel-art renderer for scamelli.png."""

from __future__ import annotations

import base64
import os
import zlib

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# Pre-baked 48x46 contrast-enhanced grayscale pixels cropped from scamelli.png (zero external dependencies)
_BAKED_WIDTH = 48
_BAKED_HEIGHT = 46
_BAKED_ZLIB_B64 = (
    "eNqFVWtMHFUUPjOzLGxXlIXhadtVJKvbkhqkGlLiHyMaJWpMGk00jY0xqdE/GlOraawmbYjGH6JC"
    "sDUxbVKzmC1L05RdFkFgIanSUMvu8gjdhZYoUB6yL/Y1M/d4Z1haHsvs9+PMzZ1zz3zn3O+cQdwK"
    "iSAuT9tb5+laxIygLq66kgcACl4+PYdSZveZF4GCYakpPpnpgIRWHliOYYDhcrQAP6tTksiQFjTU"
    "l+OyNQBa1hhFosrmMGQBBwpydMAcSBIVf4LhEpl40Rtnz3/a5B8/Ch+goBp+CFimsHFmfcPypmrC"
    "BO/mMVAejy8sx+JJMRnHL6Kq5SF4EGD3tMJBlCN3qPsL5G2Ws+OYxWZfRFy95LqtXn4Bv4VHZtym"
    "XSxUNDv3QVXDoGo9pejFx43dJ/Qlhw7lfu6tP1bzdTeq1nPqlOvDRPhKa59wyYaTS8KdWdX4JHGx"
    "vmE2OruSCA0H/L6V8EIsg3yGj791FiX/5Y9ry7V7X//hegZ5Eox9lH+qjocUTBLJ8AF3sSJnjmMZ"
    "NlvzqiRkEHSyisnmmLXoGvhx7dp2Rhy/oW4pMMwZT1KtQBIN1gYM3Adr/nVnydFe6qpjNrmzYNwx"
    "ZYJjr8EWMJzGs8MHJNKip7275YAGvhOF9KWcY+6nusH/ePoeI7jEb+KeIsQW/kLSESICmoGF7eBK"
    "oyS5LWd6L59sIy9XSP/YK91KK22ppNBWzaUJr6Epsc9ZoltyFS88CWnZyLdMTcXpwL1JRERsr6Y8"
    "WWAg/QmOEq27NxoJ1Qyk40JDr4FlNTpoWjsgidGTkJ0FmXETRSKrL/7nlM93a+KWb2x0dHzCM+od"
    "m3R7PW7v6E2v1+MZuT58bXDANdhjH1fYLNFhFkEMBYPLuP5LCSlvohgJh8MRVGoTkc3daPxIcVmZ"
    "4Tf/E7pcXW1MEA8+HEhIXbtaUPjP/JJfbyjIz+vffVkUF/QOURL3nnfDGaulG1/YN3Tjxr8SfpWV"
    "dwSJA+AKPgP1k/B9u9W5qLVJ0jLTIYlCXsvqO+bK/RU9pgaFwQRzrh+uos1wLKfWdPjZKdZUVdmL"
    "WidiQNtL3xf8hF6btc3w/nvGnr7+gejTYCyH/IgdxHc1c58dmIZGm3VgXtfo9sxnNXtGAoamkRK+"
    "qMj893zNg/m5Ry8Y2l19f5R9ea1AxNt44vk7PF/IP9T3FF9Y+lclX8z/Xn0ushIMBmS5hkMhDIRl"
    "UrHFRGTAiSQWIcFAIBAUQ9QqRgglUlIWRUVFmKSgK18NdFG5SKnr32hWOx2OTgqH/JBXzo5/PLl7"
    "KkotoavyJt1eN52OpfSN2avb/2imX+/GThP7YU9rIsPo3ITmRkw/1/4HciL54Q=="
)


def _load_pixel_grid(width: int = 48) -> tuple[int, int, list[int]]:
    """Load grayscale pixel grid, dynamically via Pillow if custom width, else baked."""
    if width == _BAKED_WIDTH:
        raw = zlib.decompress(base64.b64decode(_BAKED_ZLIB_B64))
        return _BAKED_WIDTH, _BAKED_HEIGHT, list(raw)

    try:
        from PIL import Image, ImageEnhance

        from scamelli.assets import get_logo_path

        im = Image.open(get_logo_path()).convert("L").crop((80, 110, 1170, 1125))
        im = ImageEnhance.Contrast(im).enhance(1.35)
        h = max(2, int(round(width * (im.height / im.width))))
        if h % 2 == 1:
            h += 1
        im = im.resize((width, h), Image.Resampling.LANCZOS)
        return width, h, list(im.tobytes())
    except Exception:
        raw = zlib.decompress(base64.b64decode(_BAKED_ZLIB_B64))
        return _BAKED_WIDTH, _BAKED_HEIGHT, list(raw)


def render_logo_text(width: int = 48) -> Text:
    """Render scamelli.png as crisp Unicode half-block (▀) true-color Rich pixel art."""
    w, h, pixels = _load_pixel_grid(width=width)
    art = Text(no_wrap=True)
    for y in range(0, h, 2):
        for x in range(w):
            top = pixels[y * w + x]
            bot = pixels[(y + 1) * w + x] if (y + 1) < h else 255
            # Snap near-white to crisp off-white badge and deepen dark ink for sharp contrast
            top = 250 if top > 235 else (max(0, top - 15) if top < 120 else top)
            bot = 250 if bot > 235 else (max(0, bot - 15) if bot < 120 else bot)
            fg = f"rgb({top},{top},{top})"
            bg = f"rgb({bot},{bot},{bot})"
            art.append("▀", style=f"{fg} on {bg}")
        if y + 2 < h:
            art.append("\n")
    return art


def print_logo(
    console: Console | None = None,
    width: int = 48,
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
    info.append("v0.1.2\n", style="bold white")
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

    panel = Panel(art, border_style="gold1", padding=(0, 1), expand=False)
    if out.width >= width + 48:
        grid = Table.grid(padding=(0, 2))
        grid.add_column(no_wrap=True)
        grid.add_column(vertical="middle")
        grid.add_row(panel, info)
        out.print(grid)
    else:
        out.print(panel)
        out.print(info)


def banner_enabled(flag: bool) -> bool:
    """Return True when the terminal banner should be displayed."""
    env_off = os.environ.get("SCAMELLI_NO_BANNER", "").strip().lower() in {"1", "true", "yes"}
    return flag and not env_off
