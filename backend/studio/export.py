from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable

from .audio import load_audio, mix_clips, save_wav
from .paths import cache_dir, exports_dir
from .render import render_png_sequence


Progress = Callable[[str, float], None]


def ffmpeg_bin() -> str:
    from .tools import find_ffmpeg

    path = find_ffmpeg()
    if not path:
        raise RuntimeError("FFmpeg is not installed or not on PATH")
    return path


def mix_project_audio(project: dict[str, Any], dest: Path, sample_rate: int = 24000) -> Path:
    clips = []
    for track in (project.get("timeline") or {}).get("tracks") or []:
        for clip in track.get("clips") or []:
            audio_path = clip.get("audio")
            if not audio_path or not Path(audio_path).exists():
                continue
            samples, sr = load_audio(Path(audio_path))
            clips.append((samples, sr, float(clip["start"]), 1.0, False, float(clip.get("duration") or 0) or None))
    for clip in (project.get("timeline") or {}).get("audio") or []:
        audio_path = clip.get("audio")
        if not audio_path or not Path(audio_path).exists():
            continue
        samples, sr = load_audio(Path(audio_path))
        clips.append(
            (
                samples,
                sr,
                float(clip.get("start") or 0),
                float(clip.get("volume", 1.0)),
                bool(clip.get("loop")),
                float(clip.get("duration") or 0) or None,
            )
        )
    duration = float((project.get("timeline") or {}).get("duration") or 0.5)
    mixed = mix_clips(clips, sample_rate, duration=duration)
    save_wav(dest, mixed, sample_rate)
    return dest


def _srt_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_srt(project: dict[str, Any], dest: Path) -> Path:
    cues: list[tuple[float, float, str]] = []
    for track in (project.get("timeline") or {}).get("tracks") or []:
        speaker = track.get("name") or ""
        for clip in track.get("clips") or []:
            text = (clip.get("text") or "").strip()
            if not text:
                continue
            start = float(clip["start"])
            end = start + float(clip["duration"])
            label = f"{speaker}: {text}" if speaker else text
            cues.append((start, end, label))
    cues.sort(key=lambda item: item[0])
    lines = []
    for index, (start, end, text) in enumerate(cues, start=1):
        lines.append(str(index))
        lines.append(f"{_srt_timestamp(start)} --> {_srt_timestamp(end)}")
        lines.append(text)
        lines.append("")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines), encoding="utf-8")
    return dest


def export_audio(project: dict[str, Any], dest: Path, fmt: str = "wav") -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    wav_path = dest if fmt == "wav" else dest.with_suffix(".wav")
    mix_project_audio(project, wav_path, sample_rate=int(project.get("settings", {}).get("sampleRate", 24000)))
    if fmt == "wav":
        return wav_path
    if fmt == "mp3":
        subprocess.run(
            [ffmpeg_bin(), "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "4", str(dest)],
            check=True,
            capture_output=True,
        )
        if wav_path != dest:
            wav_path.unlink(missing_ok=True)
        return dest
    raise ValueError(f"Unsupported audio format: {fmt}")


def export_frames(project: dict[str, Any], dest_dir: Path, progress: Progress | None = None) -> Path:
    def _prog(done: int, total: int) -> None:
        if progress:
            progress("Rendering frames", done / max(total, 1))

    render_png_sequence(project, dest_dir, progress=_prog)
    return dest_dir


def export_mp4(
    project: dict[str, Any],
    dest: Path,
    width: int | None = None,
    height: int | None = None,
    fps: int | None = None,
    progress: Progress | None = None,
) -> Path:
    work = cache_dir() / f"export_{project.get('id', 'job')}"
    if work.exists():
        shutil.rmtree(work)
    frames_dir = work / "frames"
    frames_dir.mkdir(parents=True)
    audio_path = work / "mix.wav"

    render_project = dict(project)
    if width:
        render_project["width"] = width
    if height:
        render_project["height"] = height
    if fps:
        render_project["fps"] = fps

    if progress:
        progress("Mixing audio", 0.05)
    mix_project_audio(render_project, audio_path)

    def _prog(done: int, total: int) -> None:
        if progress:
            progress("Rendering frames", 0.1 + 0.7 * done / max(total, 1))

    render_png_sequence(render_project, frames_dir, progress=_prog)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if progress:
        progress("Encoding MP4", 0.85)
    fps_val = int(render_project.get("fps", 24))
    cmd = [
        ffmpeg_bin(),
        "-y",
        "-framerate",
        str(fps_val),
        "-i",
        str(frames_dir / "frame_%05d.png"),
        "-i",
        str(audio_path),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-shortest",
        "-movflags",
        "+faststart",
        str(dest),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    settings = render_project.get("settings") or {}
    if settings.get("exportSrt", True):
        write_srt(render_project, dest.with_suffix(".srt"))
    if progress:
        progress("Done", 1.0)
    return dest


def default_export_path(project: dict[str, Any], suffix: str) -> Path:
    safe = "".join(ch if ch.isalnum() or ch in "-_ " else "_" for ch in project.get("name", "cartoon")).strip()
    return exports_dir() / f"{safe or 'cartoon'}{suffix}"
