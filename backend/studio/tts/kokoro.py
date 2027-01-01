from __future__ import annotations

from pathlib import Path

from ..audio import change_pitch, save_wav
from ..paths import models_dir
from .base import SynthRequest, TTSEngine, VoiceInfo

KOKORO_VOICES = [
    ("af_heart", "Heart (US female)", "female"),
    ("af_bella", "Bella (US female)", "female"),
    ("af_nicole", "Nicole (US female)", "female"),
    ("af_sarah", "Sarah (US female)", "female"),
    ("af_sky", "Sky (US female)", "female"),
    ("am_adam", "Adam (US male)", "male"),
    ("am_michael", "Michael (US male)", "male"),
    ("am_echo", "Echo (US male)", "male"),
    ("bf_emma", "Emma (UK female)", "female"),
    ("bf_isabella", "Isabella (UK female)", "female"),
    ("bm_george", "George (UK male)", "male"),
    ("bm_lewis", "Lewis (UK male)", "male"),
]


def _model_files() -> tuple[Path, Path] | None:
    folder = models_dir() / "kokoro"
    voices = folder / "voices-v1.0.bin"
    for name in ("kokoro-v1.0.int8.onnx", "kokoro-v1.0.onnx", "kokoro-v1.0.fp16.onnx"):
        model = folder / name
        if model.exists() and voices.exists():
            return model, voices
    return None


class KokoroEngine(TTSEngine):
    id = "kokoro"
    name = "Kokoro-82M"
    neural = True

    def __init__(self) -> None:
        self._kokoro = None

    def available(self) -> bool:
        if _model_files() is None:
            return False
        try:
            import kokoro_onnx  # noqa: F401
            import onnxruntime  # noqa: F401
        except ImportError:
            return False
        return True

    def list_voices(self) -> list[VoiceInfo]:
        if not self.available():
            return []
        return [
            VoiceInfo(
                id=vid,
                name=name,
                engine=self.id,
                language="en",
                gender=gender,
                supports_emotion=True,
            )
            for vid, name, gender in KOKORO_VOICES
        ]

    def _load(self):
        if self._kokoro is None:
            from kokoro_onnx import Kokoro

            files = _model_files()
            if not files:
                raise RuntimeError("Kokoro model files are missing")
            model, voices = files
            self._kokoro = Kokoro(str(model), str(voices))
        return self._kokoro

    def synthesize(self, request: SynthRequest, dest: Path) -> Path:
        kokoro = self._load()
        voice = request.voice or "af_heart"
        speed = max(0.5, min(2.0, request.speed))
        # Emotion is approximated with small speed/pitch offsets; Kokoro has no dedicated emotion tags.
        emotion_speed = {
            "happy": 1.06,
            "angry": 1.08,
            "sad": 0.9,
            "surprised": 1.1,
            "neutral": 1.0,
        }.get(request.emotion, 1.0)
        emotion_pitch = {
            "happy": 1.04,
            "angry": 0.96,
            "sad": 0.94,
            "surprised": 1.08,
            "neutral": 1.0,
        }.get(request.emotion, 1.0)
        samples, sample_rate = kokoro.create(
            request.text,
            voice=voice,
            speed=speed * emotion_speed,
            lang="en-us" if voice.startswith(("af_", "am_")) else "en-gb",
        )
        pitch = request.pitch * emotion_pitch
        if abs(pitch - 1.0) > 1e-3:
            samples = change_pitch(samples, pitch)
        save_wav(dest, samples, int(sample_rate))
        return dest
