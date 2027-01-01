from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

from .media import find_custom_background, find_custom_prop, list_custom_backgrounds, list_custom_props
from .paths import assets_dir, data_dir

VISEMES = ["X", "A", "B", "C", "D", "E", "F", "G", "H"]
EXPRESSIONS = ["neutral", "happy", "angry", "sad", "surprised"]


def builtin_character_dir() -> Path:
    return assets_dir() / "characters"


def custom_character_dir() -> Path:
    path = data_dir() / "characters"
    path.mkdir(parents=True, exist_ok=True)
    return path


def background_dir() -> Path:
    return assets_dir() / "backgrounds"


def list_characters() -> list[dict[str, Any]]:
    items = []
    for root in (builtin_character_dir(), custom_character_dir()):
        if not root.exists():
            continue
        for folder in sorted(p for p in root.iterdir() if p.is_dir()):
            meta_path = folder / "character.json"
            if not meta_path.exists():
                continue
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            meta["folder"] = str(folder)
            meta["preview"] = str(folder / "preview.png")
            meta["custom"] = root == custom_character_dir()
            items.append(meta)
    return items


def get_character(character_id: str) -> dict[str, Any]:
    for item in list_characters():
        if item["id"] == character_id:
            return item
    raise KeyError(f"Unknown character: {character_id}")


def list_backgrounds() -> list[dict[str, Any]]:
    catalog = background_dir() / "backgrounds.json"
    if catalog.exists():
        data = json.loads(catalog.read_text(encoding="utf-8"))
        items = data.get("backgrounds", [])
    else:
        items = [{"id": p.stem, "name": p.stem, "file": p.name} for p in background_dir().glob("*.png")]
    custom = data_dir() / "backgrounds"
    if custom.exists():
        for path in sorted(custom.glob("*.png")):
            items.append({"id": path.stem, "name": path.stem, "file": path.name, "custom": True, "folder": str(custom)})
    seen = {item["id"] for item in items}
    for item in list_custom_backgrounds():
        if item["id"] not in seen:
            items.append(item)
            seen.add(item["id"])
    for item in items:
        folder = Path(item.get("folder") or background_dir())
        item["path"] = str(folder / item["file"])
    return items


def list_props() -> list[dict[str, Any]]:
    catalog = assets_dir() / "props" / "props.json"
    items = []
    if catalog.exists():
        items = json.loads(catalog.read_text(encoding="utf-8")).get("props", [])
    for item in items:
        item["path"] = str(assets_dir() / "props" / item["file"])
        item.setdefault("category", "everyday")
    seen = {item["id"] for item in items}
    for item in list_custom_props():
        if item["id"] not in seen:
            items.append(item)
    return items


def prop_path(prop_id: str) -> Path:
    custom = find_custom_prop(prop_id)
    if custom:
        return custom
    return assets_dir() / "props" / f"{prop_id}.png"


def list_audio() -> dict[str, Any]:
    catalog = assets_dir() / "audio" / "audio.json"
    data = json.loads(catalog.read_text(encoding="utf-8")) if catalog.exists() else {"music": [], "sfx": []}
    for group in ("music", "sfx"):
        for item in data.get(group, []):
            item["path"] = str(assets_dir() / "audio" / item["file"])
    return data


def list_templates() -> list[dict[str, Any]]:
    catalog = assets_dir() / "templates" / "templates.json"
    if not catalog.exists():
        return []
    items = json.loads(catalog.read_text(encoding="utf-8")).get("templates", [])
    for item in items:
        path = assets_dir() / "templates" / item["file"]
        if path.exists():
            payload = json.loads(path.read_text(encoding="utf-8"))
            item["script"] = payload.get("script", "")
    return items


def background_path(bg_id: str) -> Path:
    for item in list_backgrounds():
        if item["id"] == bg_id:
            return Path(item["path"])
    custom = find_custom_background(bg_id)
    if custom:
        return custom
    fallback = background_dir() / "studio.png"
    return fallback


def load_layer(character: dict[str, Any], relative: str) -> Image.Image:
    path = Path(character["folder"]) / relative
    return Image.open(path).convert("RGBA")


def import_character(source_dir: Path, character_id: str, name: str) -> dict[str, Any]:
    dest = custom_character_dir() / character_id
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    source_dir = Path(source_dir)
    # Accept either a ready character.json pack or a flat layer folder.
    if (source_dir / "character.json").exists():
        for item in source_dir.iterdir():
            target = dest / item.name
            if item.is_dir():
                shutil.copytree(item, target)
            else:
                shutil.copy2(item, target)
        meta = json.loads((dest / "character.json").read_text(encoding="utf-8"))
        meta["id"] = character_id
        meta["name"] = name
    else:
        required = ["body.png", "head.png"]
        for filename in required:
            if not (source_dir / filename).exists():
                raise FileNotFoundError(f"Missing {filename} in imported art")
        for item in source_dir.iterdir():
            if item.suffix.lower() in {".png", ".svg", ".json"}:
                shutil.copy2(item, dest / item.name)
        meta = {
            "id": character_id,
            "name": name,
            "width": 420,
            "height": 720,
            "origin": "imported",
            "license": "user-supplied",
            "layers": {
                "body": "body.png",
                "head": "head.png",
                "eyes": {
                    "open": "eyes_open.png" if (dest / "eyes_open.png").exists() else "head.png",
                    "half": "eyes_half.png" if (dest / "eyes_half.png").exists() else "eyes_open.png",
                    "closed": "eyes_closed.png" if (dest / "eyes_closed.png").exists() else "eyes_open.png",
                },
                "brows": {e: f"brows_{e}.png" if (dest / f"brows_{e}.png").exists() else "head.png" for e in EXPRESSIONS},
                "mouth": {v: f"mouth_{v}.png" if (dest / f"mouth_{v}.png").exists() else "mouth_X.png" for v in VISEMES},
                "arms": {
                    "left": {p: f"arm_l_{p}.png" if (dest / f"arm_l_{p}.png").exists() else "body.png" for p in ["idle", "wave", "point", "think", "shrug"]},
                    "right": {p: f"arm_r_{p}.png" if (dest / f"arm_r_{p}.png").exists() else "body.png" for p in ["idle", "wave", "point", "think", "shrug"]},
                },
            },
            "visemeMap": {v: v for v in VISEMES},
            "defaultVoice": "af_heart",
            "anchor": {"x": 210, "y": 700},
        }
    (dest / "character.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    if not (dest / "preview.png").exists():
        body = Image.open(dest / meta["layers"]["body"]).convert("RGBA")
        preview = Image.new("RGBA", body.size, (0, 0, 0, 0))
        preview.alpha_composite(body)
        head_name = meta["layers"]["head"]
        if (dest / head_name).exists():
            preview.alpha_composite(Image.open(dest / head_name).convert("RGBA"))
        preview.save(dest / "preview.png")
    meta["folder"] = str(dest)
    meta["custom"] = True
    return meta


def save_character_meta(character_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    character = get_character(character_id)
    folder = Path(character["folder"])
    meta = json.loads((folder / "character.json").read_text(encoding="utf-8"))
    for key in ("name", "defaultVoice", "visemeMap"):
        if key in updates:
            meta[key] = updates[key]
    (folder / "character.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
