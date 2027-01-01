from __future__ import annotations

import json
import time
import uuid
from copy import deepcopy
from pathlib import Path
from typing import Any

from .paths import data_dir, projects_dir

DEFAULT_SCRIPT = """# Scene: Park hello
@bg park
@music park_theme 0.22
@prop bench left
@camera zoom 1.0 pan 0 0

MIRA [happy] [enter left] [voice:af_heart]: Hi Jonah! {pause 0.3} Want to hear a story?
JONAH [wave] [enter right] [voice:am_michael]: Sure. I have a minute before class.
MIRA [surprised] [point]: Look, a paper boat in the fountain.
JONAH [happy] [think]: We could race them to the far edge.
MIRA [happy]: Deal. Loser buys cocoa.
"""

DEFAULT_SETTINGS = {
    "defaultEngine": "kokoro",
    "sampleRate": 24000,
    "burnSubtitles": True,
    "exportSrt": True,
    "autosaveSeconds": 4,
    "githubToken": "",
}


def settings_path() -> Path:
    return data_dir() / "settings.json"


def session_path() -> Path:
    return data_dir() / "session.json"


def autosave_path() -> Path:
    return data_dir() / "autosave.json"


def load_app_settings() -> dict[str, Any]:
    path = settings_path()
    data = dict(DEFAULT_SETTINGS)
    if path.exists():
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(stored, dict):
                data.update(stored)
        except json.JSONDecodeError:
            pass
    return data


def save_app_settings(updates: dict[str, Any]) -> dict[str, Any]:
    data = load_app_settings()
    data.update({k: v for k, v in updates.items() if v is not None})
    settings_path().write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def new_project(name: str = "Untitled Cartoon") -> dict[str, Any]:
    settings = load_app_settings()
    return {
        "version": 2,
        "id": str(uuid.uuid4()),
        "name": name,
        "width": 1280,
        "height": 720,
        "fps": 24,
        "script": DEFAULT_SCRIPT,
        "background": "park",
        "backgroundFit": {"mode": "fill", "x": 0.0, "y": 0.0, "zoom": 1.0},
        "camera": {"zoom": 1.0, "panX": 0.0, "panY": 0.0},
        "cast": [
            {
                "id": "mira",
                "characterId": "mira",
                "name": "MIRA",
                "voice": "af_heart",
                "engine": settings.get("defaultEngine", "kokoro"),
                "position": "left",
                "scale": 1.0,
            },
            {
                "id": "jonah",
                "characterId": "jonah",
                "name": "JONAH",
                "voice": "am_michael",
                "engine": settings.get("defaultEngine", "kokoro"),
                "position": "right",
                "scale": 1.0,
            },
        ],
        "lines": [],
        "scenes": [],
        "props": [],
        "stageLayouts": [],
        "timeline": {"duration": 0.0, "tracks": [], "audio": [], "scenes": []},
        "settings": {
            "defaultEngine": settings.get("defaultEngine", "kokoro"),
            "sampleRate": int(settings.get("sampleRate", 24000)),
            "burnSubtitles": bool(settings.get("burnSubtitles", True)),
            "exportSrt": bool(settings.get("exportSrt", True)),
        },
    }


def save_project(project: dict[str, Any], path: Path | None = None) -> Path:
    dest = Path(path) if path else projects_dir() / f"{project.get('id', 'project')}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(project, indent=2), encoding="utf-8")
    from .media import copy_project_media

    copy_project_media(project, dest)
    write_session(project, dirty=False)
    return dest


def load_project(path: Path) -> dict[str, Any]:
    from .media import restore_project_media

    restore_project_media(Path(path))
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if "script" not in data:
        raise ValueError("Not an InkCast project file")
    data.setdefault("backgroundFit", {"mode": "fill", "x": 0.0, "y": 0.0, "zoom": 1.0})
    data.setdefault("settings", {})
    for key, value in DEFAULT_SETTINGS.items():
        if key in {"autosaveSeconds"}:
            continue
        data["settings"].setdefault(key, value)
    data.setdefault("timeline", {"duration": 0.0, "tracks": [], "audio": [], "scenes": []})
    data["timeline"].setdefault("audio", [])
    data["timeline"].setdefault("scenes", [])
    data.setdefault("scenes", [])
    data.setdefault("stageLayouts", [])
    return data


def write_session(project: dict[str, Any], dirty: bool = True) -> Path:
    payload = {
        "savedAt": time.time(),
        "dirty": dirty,
        "project": project,
    }
    session_path().write_text(json.dumps(payload), encoding="utf-8")
    autosave_path().write_text(json.dumps(project, indent=2), encoding="utf-8")
    return session_path()


def load_session() -> dict[str, Any] | None:
    path = session_path()
    if not path.exists():
        if autosave_path().exists():
            try:
                project = json.loads(autosave_path().read_text(encoding="utf-8"))
                return {"savedAt": autosave_path().stat().st_mtime, "dirty": True, "project": project}
            except json.JSONDecodeError:
                return None
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    if "project" not in data:
        return None
    return data


def recovery_status() -> dict[str, Any]:
    session = load_session()
    if not session:
        return {"available": False}
    project = session.get("project") or {}
    return {
        "available": bool(session.get("dirty")),
        "savedAt": session.get("savedAt"),
        "name": project.get("name"),
        "id": project.get("id"),
    }


def clone_project(project: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(project)
