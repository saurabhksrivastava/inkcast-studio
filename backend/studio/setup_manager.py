from __future__ import annotations

import os
import platform
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path
from typing import Any, Callable
from urllib.request import urlretrieve

from .lipsync import rhubarb_bin
from .paths import models_dir, vendor_dir
from .tools import ensure_tool_path, find_espeak, find_ffmpeg
from .tts.piper import _piper_bin, _voice_dir

Progress = Callable[[str, float], None]

RHUBARB = {
    "Windows": "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Windows.zip",
    "Linux": "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip",
    "Darwin": "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-macOS.zip",
}
PIPER = {
    "Windows": "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip",
    "Linux": "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_x86_64.tar.gz",
    "Darwin": "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_macos_x64.tar.gz",
}
FFMPEG = {
    "Windows": "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip",
    "Linux": "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz",
    "Darwin": "https://evermeet.cx/ffmpeg/getrelease/zip",
}
ESPEAK_WINDOWS_MSI = "https://github.com/espeak-ng/espeak-ng/releases/download/1.51/espeak-ng-X64.msi"
KOKORO_MODEL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx"
KOKORO_VOICES = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin"
PIPER_VOICES = [
    (
        "en_US-lessac-medium.onnx",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
    ),
    (
        "en_US-amy-medium.onnx",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx.json",
    ),
]


def _download(url: str, dest: Path, progress: Progress | None, label: str, base: float, span: float) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        if progress:
            progress(f"{label} already present", base + span)
        return

    def hook(block: int, block_size: int, total: int) -> None:
        if progress and total > 0:
            frac = min(1.0, (block * block_size) / total)
            progress(f"Downloading {label}", base + span * frac)

    tmp = dest.with_suffix(dest.suffix + ".part")
    urlretrieve(url, tmp, reporthook=hook)
    tmp.replace(dest)


def _extract_archive(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    name = archive.name.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(dest)
    elif name.endswith(".tar.xz") or name.endswith(".tar.gz") or name.endswith(".tgz"):
        with tarfile.open(archive) as tf:
            tf.extractall(dest)
    else:
        with tarfile.open(archive) as tf:
            tf.extractall(dest)


def _chmod_bins(root: Path, prefixes: tuple[str, ...]) -> None:
    for path in root.rglob("*"):
        if path.is_file() and path.name.lower().startswith(prefixes) and path.suffix.lower() in {"", ".exe"}:
            try:
                path.chmod(path.stat().st_mode | 0o111)
            except OSError:
                pass


def _try_winget(package_id: str) -> bool:
    winget = shutil.which("winget")
    if not winget:
        return False
    try:
        subprocess.run(
            [
                winget,
                "install",
                "-e",
                "--id",
                package_id,
                "--accept-package-agreements",
                "--accept-source-agreements",
                "--disable-interactivity",
            ],
            check=False,
            capture_output=True,
            timeout=300,
        )
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False


def _try_apt(packages: list[str]) -> bool:
    apt = shutil.which("apt-get")
    if not apt:
        return False
    cmd = [apt, "install", "-y", *packages]
    if os.geteuid() != 0:
        sudo = shutil.which("sudo")
        if not sudo:
            return False
        cmd = [sudo, "-n", *cmd]
    try:
        subprocess.run(cmd, check=False, capture_output=True, timeout=180)
        return True
    except (OSError, subprocess.TimeoutExpired, AttributeError):
        return False


def ensure_ffmpeg(progress: Progress | None = None) -> bool:
    ensure_tool_path()
    if find_ffmpeg():
        return True
    system = platform.system()
    if progress:
        progress("Installing FFmpeg", 0.03)
    if system == "Windows":
        _try_winget("Gyan.FFmpeg")
        _try_winget("FFmpeg.FFmpeg")
        ensure_tool_path()
        if find_ffmpeg():
            return True
    elif system == "Linux":
        _try_apt(["ffmpeg"])
        if find_ffmpeg():
            return True
    elif system == "Darwin" and shutil.which("brew"):
        subprocess.run(["brew", "install", "ffmpeg"], check=False, capture_output=True)
        if find_ffmpeg():
            return True

    url = FFMPEG.get(system)
    if not url:
        return find_ffmpeg() is not None
    cache = models_dir() / "downloads"
    archive = cache / Path(url.split("?")[0]).name
    if not archive.suffix:
        archive = cache / "ffmpeg-download.zip"
    try:
        _download(url, archive, progress, "FFmpeg", 0.03, 0.04)
        target = vendor_dir() / "ffmpeg"
        if target.exists():
            shutil.rmtree(target)
        _extract_archive(archive, target)
        _chmod_bins(target, ("ffmpeg", "ffprobe"))
    except Exception:
        return find_ffmpeg() is not None
    ensure_tool_path()
    return find_ffmpeg() is not None


def ensure_espeak(progress: Progress | None = None) -> bool:
    ensure_tool_path()
    if find_espeak():
        return True
    system = platform.system()
    if progress:
        progress("Installing eSpeak NG", 0.07)
    if system == "Windows":
        _try_winget("eSpeak-NG.eSpeak-NG")
        ensure_tool_path()
        if find_espeak():
            return True
        cache = models_dir() / "downloads"
        msi = cache / "espeak-ng-X64.msi"
        try:
            _download(ESPEAK_WINDOWS_MSI, msi, progress, "eSpeak NG", 0.07, 0.03)
            target = vendor_dir() / "espeak"
            target.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                ["msiexec", "/a", str(msi), "/qn", f"TARGETDIR={target}"],
                check=False,
                capture_output=True,
                timeout=180,
            )
        except Exception:
            pass
    elif system == "Linux":
        _try_apt(["espeak-ng"])
    elif system == "Darwin" and shutil.which("brew"):
        subprocess.run(["brew", "install", "espeak-ng"], check=False, capture_output=True)
    ensure_tool_path()
    return find_espeak() is not None


def check_status() -> dict[str, Any]:
    ensure_tool_path()
    kokoro_dir = models_dir() / "kokoro"
    kokoro_ok = (kokoro_dir / "voices-v1.0.bin").exists() and any(
        (kokoro_dir / name).exists()
        for name in ("kokoro-v1.0.int8.onnx", "kokoro-v1.0.onnx", "kokoro-v1.0.fp16.onnx")
    )
    piper_voices = list(_voice_dir().glob("*.onnx"))
    ffmpeg_ok = find_ffmpeg() is not None
    espeak_ok = find_espeak() is not None
    return {
        "ffmpeg": ffmpeg_ok,
        "espeak": espeak_ok,
        "rhubarb": rhubarb_bin() is not None,
        "kokoro": kokoro_ok,
        "piper": _piper_bin() is not None and len(piper_voices) > 0,
        "python": True,
        "platform": platform.system(),
        "offlineReady": ffmpeg_ok and (rhubarb_bin() is not None) and (kokoro_ok or len(piper_voices) > 0 or espeak_ok),
    }


def run_setup(progress: Progress | None = None, include_optional_xtts: bool = False) -> dict[str, Any]:
    system = platform.system()
    cache = models_dir() / "downloads"
    cache.mkdir(parents=True, exist_ok=True)

    if progress:
        progress("Checking FFmpeg and eSpeak NG", 0.02)
    ensure_ffmpeg(progress)
    ensure_espeak(progress)

    if rhubarb_bin() is None:
        url = RHUBARB.get(system, RHUBARB["Linux"])
        archive = cache / Path(url).name
        _download(url, archive, progress, "Rhubarb Lip Sync", 0.10, 0.12)
        target = vendor_dir() / "rhubarb"
        if target.exists():
            shutil.rmtree(target)
        _extract_archive(archive, target)
        _chmod_bins(target, ("rhubarb",))

    if _piper_bin() is None:
        url = PIPER.get(system, PIPER["Linux"])
        archive = cache / Path(url).name
        _download(url, archive, progress, "Piper TTS", 0.24, 0.10)
        target = vendor_dir() / "piper"
        if target.exists():
            shutil.rmtree(target)
        _extract_archive(archive, target)
        _chmod_bins(target, ("piper",))

    for i, (filename, model_url, json_url) in enumerate(PIPER_VOICES):
        dest = _voice_dir() / filename
        _download(model_url, dest, progress, filename, 0.36 + i * 0.06, 0.05)
        _download(json_url, Path(str(dest) + ".json"), progress, filename + ".json", 0.41 + i * 0.06, 0.02)

    kokoro_dir = models_dir() / "kokoro"
    kokoro_dir.mkdir(parents=True, exist_ok=True)
    _download(KOKORO_MODEL, kokoro_dir / "kokoro-v1.0.int8.onnx", progress, "Kokoro-82M", 0.52, 0.32)
    _download(KOKORO_VOICES, kokoro_dir / "voices-v1.0.bin", progress, "Kokoro voices", 0.86, 0.1)

    if include_optional_xtts and progress:
        progress("XTTS is optional and not downloaded automatically", 0.98)

    if progress:
        progress("Setup complete", 1.0)
    return check_status()
