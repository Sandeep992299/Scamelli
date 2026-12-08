"""Packaged assets (scamelli.png logo/icon) accessible via importlib.resources."""

from __future__ import annotations

import base64
from importlib import resources
from pathlib import Path


def get_logo_path() -> Path:
    """Return filesystem Path to the packaged scamelli.png icon/logo."""
    ref = resources.files("scamelli.assets").joinpath("scamelli.png")
    return Path(str(ref))


def get_logo_bytes() -> bytes:
    """Return raw PNG bytes of the packaged scamelli.png icon/logo."""
    return resources.files("scamelli.assets").joinpath("scamelli.png").read_bytes()


def get_logo_data_uri() -> str:
    """Return a base64 data URI for embedding scamelli.png in HTML reports."""
    encoded = base64.b64encode(get_logo_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"
