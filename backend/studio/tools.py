from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

from .paths import vendor_dir

ESPEAK_NAMES = ["espeak-ng", "espeak-ng.exe", "espeak", "espeak.exe"]
ESPEAK_MSI_PRODUCT = "{3DA6DF03-E5CD-4A93-B06F-707484742BAB}"


def _candidates(names: list[str], folders: list[Path]) -> Path | None:
    for folder in folders:
        if not folder.exists():
            continue
        for name in names:
            direct = folder / name
            if direct.exists():
                return direct
        for path in folder.rglob("*"):
            if path.is_file() and path.name.lower() in {n.lower() for n in names}:
                return path
    return None


def find_ffmpeg() -> str | None:
    found = shutil.which("ffmpeg") or shutil.which("ffmpeg.exe")
    if found:
        return found
    path = _candidates(["ffmpeg", "ffmpeg.exe"], [vendor_dir() / "ffmpeg"])
    return str(path) if path else None


def _windows_espeak_dirs() -> list[Path]:
    dirs: list[Path] = []
    for env_name in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"):
        base = os.environ.get(env_name)
        if base:
            dirs.append(Path(base) / "eSpeak NG")
    dirs.extend(
        [
            Path(r"C:\Program Files\eSpeak NG"),
            Path(r"C:\Program Files (x86)\eSpeak NG"),
        ]
    )
    dirs.extend(_espeak_registry_dirs())
    unique: list[Path] = []
    seen: set[str] = set()
    for folder in dirs:
        key = str(folder).rstrip("\\/").lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(folder)
    return unique


def _espeak_registry_dirs() -> list[Path]:
    if not sys.platform.startswith("win"):
        return []
    try:
        import winreg
    except ImportError:
        return []

    dirs: list[Path] = []
    path_keys = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\eSpeak NG"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\eSpeak NG"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\eSpeak NG"),
    ]
    for hive, subkey in path_keys:
        value = _reg_query(winreg, hive, subkey, "Path")
        if value:
            dirs.append(Path(value))

    uninstall_keys = [
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{ESPEAK_MSI_PRODUCT}"),
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\{ESPEAK_MSI_PRODUCT}"),
        (winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{ESPEAK_MSI_PRODUCT}"),
    ]
    for hive, subkey in uninstall_keys:
        value = _reg_query(winreg, hive, subkey, "InstallLocation")
        if value:
            dirs.append(Path(value))
    return dirs


def _reg_query(winreg: object, hive: int, subkey: str, name: str) -> str | None:
    try:
        with winreg.OpenKey(hive, subkey) as key:  # type: ignore[attr-defined]
            value, _ = winreg.QueryValueEx(key, name)  # type: ignore[attr-defined]
    except OSError:
        return None
    text = str(value).strip().strip('"')
    return text or None


def find_espeak() -> str | None:
    found = shutil.which("espeak-ng") or shutil.which("espeak-ng.exe") or shutil.which("espeak")
    if found:
        return found
    folders = [vendor_dir() / "espeak", vendor_dir() / "espeak-ng"]
    if sys.platform.startswith("win"):
        folders.extend(_windows_espeak_dirs())
    path = _candidates(ESPEAK_NAMES, folders)
    return str(path) if path else None


def ensure_tool_path() -> None:
    extras = []
    folders = [
        vendor_dir() / "ffmpeg",
        vendor_dir() / "espeak",
        vendor_dir() / "espeak-ng",
        vendor_dir() / "rhubarb",
        vendor_dir() / "piper",
    ]
    if sys.platform.startswith("win"):
        folders.extend(_windows_espeak_dirs())
    for folder in folders:
        if folder.exists():
            extras.append(str(folder))
            for child in folder.iterdir():
                if child.is_dir():
                    extras.append(str(child))
    if extras:
        os.environ["PATH"] = os.pathsep.join(extras + [os.environ.get("PATH", "")])
