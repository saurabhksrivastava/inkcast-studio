from pathlib import Path

from studio.audio import wav_duration
from studio.tts.espeak import EspeakEngine
from studio.tts.base import SynthRequest
from studio.tts.registry import default_engine_id, synthesize_to_file


def test_espeak_available_and_synthesizes(tmp_path: Path):
    engine = EspeakEngine()
    assert engine.available()
    dest = tmp_path / "line.wav"
    engine.synthesize(SynthRequest(text="Hello from InkCast.", voice="en-us", speed=1.0, pitch=1.0), dest)
    assert dest.exists()
    assert wav_duration(dest) > 0.3


def test_registry_falls_back_and_writes_wav(tmp_path: Path):
    dest = tmp_path / "fallback.wav"
    path, engine, voice = synthesize_to_file("Testing local speech.", dest, engine_id="espeak", voice="en-us")
    assert path.exists()
    assert engine == "espeak"
    assert voice
    assert default_engine_id() in {"kokoro", "piper", "espeak"}
