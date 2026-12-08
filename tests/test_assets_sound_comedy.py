"""Tests for packaged scamelli.png logo, SoundEngine WAV synthesis, and extra comedy tools."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from scamelli import (
    Empire,
    SoundEngine,
    estimate_forbes_rank,
    generate_excuse,
    generate_fortune_cookie,
    generate_press_release,
    get_logo_bytes,
    get_logo_data_uri,
    get_logo_path,
    render_logo_text,
)
from scamelli.cli.main import cli


def test_packaged_logo_assets_and_html_embedding(tmp_path: Path) -> None:
    logo_path = get_logo_path()
    assert logo_path.exists()
    raw = get_logo_bytes()
    assert raw.startswith(b"\x89PNG")
    uri = get_logo_data_uri()
    assert uri.startswith("data:image/png;base64,")

    emp = Empire("Logo Tester")
    emp.add_asset("Cash", 5000, liquid=True)
    html_file = emp.generate_report().export(tmp_path / "logo_check.html")
    content = html_file.read_text(encoding="utf-8")
    assert "data:image/png;base64," in content
    assert 'rel="icon"' in content


def test_sound_engine_synthesis_and_export(tmp_path: Path) -> None:
    engine = SoundEngine(enabled=False)
    effects = engine.available_effects()
    assert {"cha_ching", "card_declined", "lolan_fanfare", "roast_burn", "audit_alarm", "jet_takeoff"} <= set(effects)

    for eff in effects:
        wav_file = engine.export_wav(eff, tmp_path / f"{eff}.wav")
        assert wav_file.exists()
        assert wav_file.read_bytes()[:4] == b"RIFF"
        cap = engine.play(eff)
        assert "🔊" in cap

    with pytest.raises(ValueError):
        engine.play("nonexistent_sound")


def test_extra_comedy_generators_and_cli() -> None:
    pr = generate_press_release("Lolan Scamelli", "$135M", "THE LOLAN SUPREME")
    assert "NEWSWIRE" in pr
    assert "LOLAN SCAMELLI" in pr

    excuse = generate_excuse("creditors", seed=42)
    assert isinstance(excuse, str) and len(excuse) > 10

    fortune = generate_fortune_cookie(seed=42)
    assert isinstance(fortune, str) and len(fortune) > 10

    forbes = estimate_forbes_rank("Lolan", declared_assets=150_000_000, liquid_assets=2_000)
    assert "Forbes" in forbes.declared_rank
    assert "ATM" in forbes.headline

    runner = CliRunner()
    res_fortune = runner.invoke(cli, ["--no-sound", "fortune", "--situation", "auditors"])
    assert res_fortune.exit_code == 0
    assert "Scamelli Empire Fortune" in res_fortune.output

    res_sound = runner.invoke(cli, ["--no-sound", "sound-test"])
    assert res_sound.exit_code == 0
    assert "cha_ching" in res_sound.output

    res_logo = runner.invoke(cli, ["--no-sound", "logo"])
    assert res_logo.exit_code == 0
    assert "SCAMELLI" in res_logo.output
    assert "▀" in render_logo_text().plain

    res_root = runner.invoke(cli, ["--no-sound"])
    assert res_root.exit_code == 0
    assert "Lolan Scamelli" in res_root.output
