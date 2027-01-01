from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from .audio import load_audio
from .paths import vendor_dir

RHUBARB_VISEMES = ["X", "A", "B", "C", "D", "E", "F", "G", "H"]


def rhubarb_bin() -> Path | None:
    names = ["rhubarb", "rhubarb.exe"]
    roots = [
        vendor_dir() / "rhubarb",
        vendor_dir() / "rhubarb" / "Rhubarb-Lip-Sync-1.14.0-Linux",
        vendor_dir() / "rhubarb" / "Rhubarb-Lip-Sync-1.14.0-Windows",
        vendor_dir() / "rhubarb" / "Rhubarb-Lip-Sync-1.14.0-macOS",
    ]
    for root in roots:
        for name in names:
            path = root / name
            if path.exists():
                return path
    which = shutil.which("rhubarb")
    return Path(which) if which else None


def _fallback_visemes(wav_path: Path) -> list[dict[str, Any]]:
    samples, sr = load_audio(wav_path)
    if len(samples) == 0:
        return [{"start": 0.0, "end": 0.2, "value": "X"}]
    hop = max(1, int(sr * 0.05))
    cues = []
    t = 0.0
    duration = len(samples) / sr
    while t < duration:
        start = int(t * sr)
        chunk = samples[start : start + hop]
        energy = float(np.sqrt(np.mean(chunk * chunk))) if len(chunk) else 0.0
        if energy < 0.02:
            value = "X"
        elif energy < 0.05:
            value = "B"
        elif energy < 0.09:
            value = "C"
        elif energy < 0.14:
            value = "D"
        else:
            value = "E"
        cues.append({"start": round(t, 3), "end": round(min(duration, t + 0.05), 3), "value": value})
        t += 0.05
    return _merge_cues(cues)


def _merge_cues(cues: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not cues:
        return [{"start": 0.0, "end": 0.1, "value": "X"}]
    merged = [dict(cues[0])]
    for cue in cues[1:]:
        if cue["value"] == merged[-1]["value"]:
            merged[-1]["end"] = cue["end"]
        else:
            merged.append(dict(cue))
    return merged


def analyze_lipsync(wav_path: Path, dialog_text: str | None = None) -> dict[str, Any]:
    binary = rhubarb_bin()
    if binary:
        out_json = wav_path.with_suffix(".rhubarb.json")
        cmd = [str(binary), "-f", "json", "-o", str(out_json), str(wav_path)]
        dialog_file = None
        if dialog_text:
            dialog_file = wav_path.with_suffix(".dialog.txt")
            dialog_file.write_text(dialog_text, encoding="utf-8")
            cmd.extend(["-d", str(dialog_file)])
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            payload = json.loads(out_json.read_text(encoding="utf-8"))
            cues = payload.get("mouthCues") or payload.get("mouth_cues") or []
            normalized = [
                {
                    "start": float(c.get("start", 0.0)),
                    "end": float(c.get("end", 0.0)),
                    "value": str(c.get("value", "X")).upper()[:1],
                }
                for c in cues
            ]
            return {"engine": "rhubarb", "cues": normalized or _fallback_visemes(wav_path)}
        except (subprocess.CalledProcessError, json.JSONDecodeError, OSError):
            pass
        finally:
            if dialog_file:
                dialog_file.unlink(missing_ok=True)
    return {"engine": "energy-fallback", "cues": _fallback_visemes(wav_path)}


def viseme_at(cues: list[dict[str, Any]], time_s: float) -> str:
    for cue in cues:
        if cue["start"] <= time_s < cue["end"]:
            value = cue.get("value", "X")
            return value if value in RHUBARB_VISEMES else "X"
    return "X"
