from __future__ import annotations

import os
import sys
from pathlib import Path


def app_root() -> Path:
    env = os.environ.get("INKCAST_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    env = os.environ.get("INKCAST_DATA")
    path = Path(env).resolve() if env else app_root() / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def models_dir() -> Path:
    path = data_dir() / "models"
    path.mkdir(parents=True, exist_ok=True)
    return path


def vendor_dir() -> Path:
    env = os.environ.get("INKCAST_VENDOR")
    path = Path(env).resolve() if env else app_root() / "vendor"
    path.mkdir(parents=True, exist_ok=True)
    return path


def ui_dist_dir() -> Path | None:
    candidates: list[Path] = []
    env = os.environ.get("INKCAST_UI")
    if env:
        candidates.append(Path(env))
    candidates.append(app_root() / "dist")
    if not os.environ.get("INKCAST_ROOT"):
        candidates.append(Path(__file__).resolve().parents[2] / "dist")
    seen: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        if (resolved / "index.html").is_file():
            return resolved
    return None


def assets_dir() -> Path:
    return app_root() / "assets"


def projects_dir() -> Path:
    path = data_dir() / "projects"
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_dir() -> Path:
    path = data_dir() / "cache"
    path.mkdir(parents=True, exist_ok=True)
    return path


def exports_dir() -> Path:
    path = data_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def is_windows() -> bool:
    return sys.platform.startswith("win")


def is_macos() -> bool:
    return sys.platform == "darwin"
