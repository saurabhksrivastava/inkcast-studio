from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from ..audio import change_pitch, change_speed, load_audio, save_wav
from ..paths import models_dir, vendor_dir
from .base import SynthRequest, TTSEngine, VoiceInfo


def _piper_bin() -> Path | None:
    candidates = [
        vendor_dir() / "piper" / "piper",
        vendor_dir() / "piper" / "piper.exe",
        vendor_dir() / "piper" / "piper" / "piper",
        vendor_dir() / "piper" / "piper" / "piper.exe",
    ]
    for path in candidates:
        if path.exists():
            return path
    which = shutil.which("piper")
    return Path(which) if which else None


def _voice_dir() -> Path:
    path = models_dir() / "piper"
    path.mkdir(parents=True, exist_ok=True)
    return path


class PiperEngine(TTSEngine):
    id = "piper"
    name = "Piper"
    neural = True

    def available(self) -> bool:
        return _piper_bin() is not None and any(_voice_dir().glob("*.onnx"))

    def list_voices(self) -> list[VoiceInfo]:
        voices = []
        for onnx in sorted(_voice_dir().glob("*.onnx")):
            meta_path = Path(str(onnx) + ".json")
            language = "en"
            name = onnx.stem
            if meta_path.exists():
                try:
                    meta = json.loads(meta_path.read_text(encoding="utf-8"))
                    language = (
                        meta.get("language", {}).get("code")
                        or meta.get("espeak", {}).get("voice")
                        or "en"
                    )
                    name = meta.get("dataset") or onnx.stem
                except json.JSONDecodeError:
                    pass
            voices.append(VoiceInfo(id=onnx.stem, name=str(name), engine=self.id, language=str(language)))
        return voices

    def synthesize(self, request: SynthRequest, dest: Path) -> Path:
        binary = _piper_bin()
        if not binary:
            raise RuntimeError("Piper binary is not installed")
        model = _voice_dir() / f"{request.voice}.onnx"
        if not model.exists():
            found = list(_voice_dir().glob("*.onnx"))
            if not found:
                raise RuntimeError("No Piper voices installed")
            model = found[0]
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = dest.with_suffix(".piper.wav")
        length_scale = 1.0 / max(0.5, min(2.0, request.speed))
        cmd = [
            str(binary),
            "--model",
            str(model),
            "--output_file",
            str(raw),
            "--length_scale",
            f"{length_scale:.3f}",
        ]
        subprocess.run(cmd, input=request.text.encode("utf-8"), check=True, capture_output=True)
        samples, sr = load_audio(raw)
        if abs(request.pitch - 1.0) > 1e-3:
            samples = change_pitch(samples, request.pitch)
        save_wav(dest, samples, sr)
        raw.unlink(missing_ok=True)
        return dest
