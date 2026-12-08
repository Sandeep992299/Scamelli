"""Cross-platform synthesized sound effects for Scamelli (zero external dependencies)."""

from __future__ import annotations

import io
import math
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import tempfile
import wave


SOUND_CAPTIONS: dict[str, str] = {
    "cha_ching": "🔊 *CHA-CHING!* (Imaginary millions incoming)",
    "card_declined": "🔊 *BZZZT—SAD TROMBONE!* (Card respectfully declined)",
    "lolan_fanfare": "🔊 *TRUMPET FANFARE!* (Lolan enters the penthouse)",
    "roast_burn": "🔊 *AIRHORN + SIZZLE!* (Ego status: well done)",
    "audit_alarm": "🔊 *WEE-WOO WEE-WOO!* (Accountant panic alarm)",
    "jet_takeoff": "🔊 *WHOOOOSH!* (Gulfstream G650 burning someone else's fuel)",
}


def _synth_pcm(
    segments: list[tuple[float, float, float, str]],
    sample_rate: int = 22050,
) -> bytes:
    """Synthesize 16-bit mono PCM audio from (start_freq, end_freq, duration_s, wave_type) segments."""
    frames = bytearray()
    for start_hz, end_hz, dur, kind in segments:
        n_samples = max(1, int(sample_rate * dur))
        for i in range(n_samples):
            t = i / sample_rate
            progress = i / n_samples
            freq = start_hz + (end_hz - start_hz) * progress
            # Smooth attack/decay envelope to avoid clicks
            env = min(1.0, progress * 18.0) * min(1.0, (1.0 - progress) * 8.0 + 0.1)
            if kind == "square":
                val = 1.0 if math.sin(2.0 * math.pi * freq * t) >= 0 else -1.0
            elif kind == "saw":
                phase = (freq * t) % 1.0
                val = 2.0 * phase - 1.0
            else:
                val = math.sin(2.0 * math.pi * freq * t)
            sample = int(max(-1.0, min(1.0, val * env * 0.45)) * 32767)
            frames.extend(struct.pack("<h", sample))
    return bytes(frames)


def synthesize_wav_bytes(effect: str) -> bytes:
    """Generate in-memory WAV bytes for a named Scamelli sound effect."""
    key = effect.strip().lower()
    if key == "cha_ching":
        segs = [(987.77, 987.77, 0.08, "sine"), (1318.51, 1318.51, 0.24, "sine")]
    elif key == "card_declined":
        segs = [
            (233.08, 220.0, 0.16, "saw"),
            (207.65, 196.0, 0.16, "saw"),
            (185.00, 174.61, 0.16, "saw"),
            (164.81, 130.81, 0.32, "saw"),
        ]
    elif key == "lolan_fanfare":
        segs = [
            (523.25, 523.25, 0.10, "square"),
            (659.25, 659.25, 0.10, "square"),
            (783.99, 783.99, 0.10, "square"),
            (1046.50, 1046.50, 0.28, "square"),
        ]
    elif key == "roast_burn":
        segs = [
            (440.0, 880.0, 0.12, "saw"),
            (880.0, 320.0, 0.26, "saw"),
        ]
    elif key == "audit_alarm":
        segs = [
            (880.0, 880.0, 0.12, "square"),
            (660.0, 660.0, 0.12, "square"),
            (880.0, 880.0, 0.12, "square"),
            (660.0, 660.0, 0.12, "square"),
        ]
    elif key == "jet_takeoff":
        segs = [(140.0, 960.0, 0.45, "saw")]
    else:
        available = ", ".join(sorted(SOUND_CAPTIONS))
        raise ValueError(f"Unknown sound effect {effect!r}. Available: {available}")

    pcm = _synth_pcm(segs)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(pcm)
    return buf.getvalue()


class SoundEngine:
    """Plays synthesized Scamelli audio cues across Windows, macOS, and Linux."""

    def __init__(self, enabled: bool = True) -> None:
        env_disabled = os.environ.get("SCAMELLI_NO_SOUND", "").strip().lower() in {"1", "true", "yes"}
        self.enabled = enabled and not env_disabled

    @staticmethod
    def available_effects() -> list[str]:
        """Return list of supported sound effect names."""
        return list(SOUND_CAPTIONS.keys())

    def caption(self, effect: str) -> str:
        """Return the humorous text caption for a sound effect."""
        key = effect.strip().lower()
        if key not in SOUND_CAPTIONS:
            raise ValueError(f"Unknown sound effect {effect!r}")
        return SOUND_CAPTIONS[key]

    def export_wav(self, effect: str, output_path: str | Path) -> Path:
        """Write synthesized WAV sound effect to disk."""
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(synthesize_wav_bytes(effect))
        return target

    def play(self, effect: str, blocking: bool = True) -> str:
        """Play a sound effect if enabled and return its caption."""
        cap = self.caption(effect)
        if not self.enabled:
            return cap

        wav_data = synthesize_wav_bytes(effect)
        system = platform.system()

        try:
            if system == "Windows":
                import winsound

                flags = winsound.SND_MEMORY | (0 if blocking else winsound.SND_ASYNC)
                winsound.PlaySound(wav_data, flags)
                return cap

            player = None
            if system == "Darwin":
                player = shutil.which("afplay")
            else:
                player = shutil.which("paplay") or shutil.which("aplay")

            if player:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    tmp.write(wav_data)
                    tmp_path = tmp.name
                try:
                    if blocking:
                        subprocess.run([player, tmp_path], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    else:
                        subprocess.Popen([player, tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                finally:
                    if blocking:
                        Path(tmp_path).unlink(missing_ok=True)
                return cap
        except Exception:
            pass

        # Safe fallback: terminal bell
        print("\a", end="", flush=True)
        return cap
