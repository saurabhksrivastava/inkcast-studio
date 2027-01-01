from __future__ import annotations

from pathlib import Path

from ..audio import change_pitch, change_speed, load_audio, save_wav
from ..paths import models_dir
from .base import SynthRequest, TTSEngine, VoiceInfo


class XttsEngine(TTSEngine):
    """Optional Coqui XTTS-v2 voice cloning. Non-commercial CPML license."""

    id = "xtts"
    name = "Coqui XTTS-v2 (optional)"
    neural = True

    def __init__(self) -> None:
        self._tts = None

    def available(self) -> bool:
        try:
            import TTS  # noqa: F401
        except ImportError:
            return False
        return True

    def list_voices(self) -> list[VoiceInfo]:
        if not self.available():
            return []
        voices = [
            VoiceInfo(
                id="xtts-default",
                name="XTTS default speaker",
                engine=self.id,
                supports_clone=True,
                supports_emotion=True,
            )
        ]
        clone_dir = models_dir() / "xtts" / "speakers"
        if clone_dir.exists():
            for wav in sorted(clone_dir.glob("*.wav")):
                voices.append(
                    VoiceInfo(
                        id=f"clone:{wav.stem}",
                        name=f"Clone: {wav.stem}",
                        engine=self.id,
                        supports_clone=True,
                    )
                )
        return voices

    def _load(self):
        if self._tts is None:
            from TTS.api import TTS

            self._tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        return self._tts

    def synthesize(self, request: SynthRequest, dest: Path) -> Path:
        tts = self._load()
        dest.parent.mkdir(parents=True, exist_ok=True)
        speaker_wav = request.speaker_wav
        if request.voice.startswith("clone:"):
            speaker_wav = str(models_dir() / "xtts" / "speakers" / f"{request.voice.split(':', 1)[1]}.wav")
        kwargs = {"text": request.text, "file_path": str(dest), "language": "en"}
        if speaker_wav:
            kwargs["speaker_wav"] = speaker_wav
        else:
            kwargs["speaker"] = "Claribel Dervla"
        tts.tts_to_file(**kwargs)
        samples, sr = load_audio(dest)
        if abs(request.speed - 1.0) > 1e-3:
            samples = change_speed(samples, request.speed)
        if abs(request.pitch - 1.0) > 1e-3:
            samples = change_pitch(samples, request.pitch)
        save_wav(dest, samples, sr)
        return dest
