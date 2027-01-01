from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..audio import change_pitch, change_speed, load_audio, save_wav
from ..tools import find_espeak
from .base import SynthRequest, TTSEngine, VoiceInfo

ESPEAK_VOICES = [
    ("en", "English"),
    ("en-us", "English US"),
    ("en-gb", "English UK"),
    ("en-gb-scotland", "English Scottish"),
    ("en-us-nyc", "English NYC"),
]


class EspeakEngine(TTSEngine):
    id = "espeak"
    name = "eSpeak NG"
    neural = False

    def _bin(self) -> str | None:
        return find_espeak()

    def available(self) -> bool:
        return self._bin() is not None

    def list_voices(self) -> list[VoiceInfo]:
        if not self.available():
            return []
        return [
            VoiceInfo(id=vid, name=name, engine=self.id, language="en", supports_emotion=False)
            for vid, name in ESPEAK_VOICES
        ]

    def synthesize(self, request: SynthRequest, dest: Path) -> Path:
        binary = self._bin()
        if not binary:
            raise RuntimeError("eSpeak NG is not installed")
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = dest.with_suffix(".espeak.wav")
        # speed 1.0 ~= 165 wpm
        wpm = int(max(80, min(320, 165 * request.speed)))
        # pitch 1.0 ~= 50
        pitch = int(max(0, min(99, 50 * request.pitch)))
        cmd = [
            binary,
            "-v",
            request.voice or "en-us",
            "-s",
            str(wpm),
            "-p",
            str(pitch),
            "-w",
            str(raw),
            request.text,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        samples, sr = load_audio(raw)
        # eSpeak already applied speed/pitch; keep a light extra pitch if requested beyond engine range
        if abs(request.pitch - 1.0) > 0.35:
            samples = change_pitch(samples, request.pitch)
        if abs(request.speed - 1.0) > 0.4:
            samples = change_speed(samples, 1.0)
        save_wav(dest, samples, sr)
        raw.unlink(missing_ok=True)
        return dest
