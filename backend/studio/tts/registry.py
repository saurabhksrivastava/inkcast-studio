from __future__ import annotations

from pathlib import Path
from typing import Any

from .base import SynthRequest, TTSEngine
from .espeak import EspeakEngine
from .kokoro import KokoroEngine
from .piper import PiperEngine
from .xtts import XttsEngine

_ENGINES: dict[str, TTSEngine] | None = None


def engines() -> dict[str, TTSEngine]:
    global _ENGINES
    if _ENGINES is None:
        _ENGINES = {
            "kokoro": KokoroEngine(),
            "piper": PiperEngine(),
            "espeak": EspeakEngine(),
            "xtts": XttsEngine(),
        }
    return _ENGINES


def default_engine_id() -> str:
    catalog = engines()
    for key in ("kokoro", "piper", "espeak"):
        if catalog[key].available():
            return key
    return "espeak"


def get_engine(engine_id: str | None) -> TTSEngine:
    catalog = engines()
    if engine_id and engine_id in catalog and catalog[engine_id].available():
        return catalog[engine_id]
    return catalog[default_engine_id()]


def list_engine_status() -> list[dict[str, Any]]:
    return [engine.status() for engine in engines().values()]


def synthesize_to_file(
    text: str,
    dest: Path,
    engine_id: str | None = None,
    voice: str | None = None,
    speed: float = 1.0,
    pitch: float = 1.0,
    emotion: str = "neutral",
    speaker_wav: str | None = None,
) -> tuple[Path, str, str]:
    engine = get_engine(engine_id)
    voices = engine.list_voices()
    chosen = voice
    if not chosen or (voices and chosen not in {v.id for v in voices} and not chosen.startswith("clone:")):
        chosen = voices[0].id if voices else "en-us"
    request = SynthRequest(
        text=text,
        voice=chosen,
        speed=speed,
        pitch=pitch,
        emotion=emotion,
        speaker_wav=speaker_wav,
    )
    engine.synthesize(request, dest)
    return dest, engine.id, chosen
