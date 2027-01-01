from __future__ import annotations

import base64
import json
import re
import shutil
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image

from .paths import data_dir

ALLOWED_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def media_root() -> Path:
    path = data_dir() / "media"
    path.mkdir(parents=True, exist_ok=True)
    return path


def custom_background_dir() -> Path:
    path = media_root() / "backgrounds"
    path.mkdir(parents=True, exist_ok=True)
    return path


def custom_prop_dir() -> Path:
    path = media_root() / "props"
    path.mkdir(parents=True, exist_ok=True)
    return path


def project_media_dir(project_id: str) -> Path:
    path = data_dir() / "projects" / project_id / "media"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", Path(value).stem.lower()).strip("_")
    return slug or "custom"


def _decode_image(filename: str, data_base64: str) -> Image.Image:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ValueError("Use a PNG, JPG, or WebP image")
    raw = data_base64.split(",", 1)[-1]
    image = Image.open(BytesIO(base64.b64decode(raw)))
    image.load()
    return image.convert("RGBA") if image.mode in {"RGBA", "LA", "P"} else image.convert("RGB")


def _unique_id(folder: Path, stem: str) -> str:
    candidate = stem
    index = 2
    while (folder / f"{candidate}.png").exists():
        candidate = f"{stem}_{index}"
        index += 1
    return candidate


def import_image(
    kind: str,
    filename: str,
    data_base64: str,
    name: str | None = None,
    project_id: str | None = None,
) -> dict[str, Any]:
    if kind not in {"background", "prop"}:
        raise ValueError("kind must be background or prop")
    image = _decode_image(filename, data_base64)
    folder = custom_background_dir() if kind == "background" else custom_prop_dir()
    item_id = _unique_id(folder, _slug(name or filename))
    dest = folder / f"{item_id}.png"
    image.save(dest, "PNG")
    if project_id:
        project_folder = project_media_dir(project_id) / ("backgrounds" if kind == "background" else "props")
        project_folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dest, project_folder / dest.name)
    catalog_path = folder / "catalog.json"
    catalog = {"items": []}
    if catalog_path.exists():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    item = {
        "id": item_id,
        "name": name or Path(filename).stem,
        "file": dest.name,
        "custom": True,
        "kind": kind,
        "category": "custom",
        "path": str(dest),
        "folder": str(folder),
    }
    catalog.setdefault("items", []).append({k: item[k] for k in ("id", "name", "file", "custom", "kind", "category")})
    catalog_path.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    return item


def list_custom_backgrounds() -> list[dict[str, Any]]:
    items = []
    folder = custom_background_dir()
    catalog_path = folder / "catalog.json"
    named = {}
    if catalog_path.exists():
        for item in json.loads(catalog_path.read_text(encoding="utf-8")).get("items", []):
            named[item["id"]] = item
    for path in sorted(folder.glob("*.png")):
        meta = named.get(path.stem, {})
        items.append(
            {
                "id": path.stem,
                "name": meta.get("name") or path.stem,
                "file": path.name,
                "custom": True,
                "folder": str(folder),
                "path": str(path),
            }
        )
    return items


def list_custom_props() -> list[dict[str, Any]]:
    items = []
    folder = custom_prop_dir()
    catalog_path = folder / "catalog.json"
    named = {}
    if catalog_path.exists():
        for item in json.loads(catalog_path.read_text(encoding="utf-8")).get("items", []):
            named[item["id"]] = item
    for path in sorted(folder.glob("*.png")):
        meta = named.get(path.stem, {})
        items.append(
            {
                "id": path.stem,
                "name": meta.get("name") or path.stem,
                "file": path.name,
                "custom": True,
                "category": "custom",
                "path": str(path),
            }
        )
    return items


def find_custom_prop(prop_id: str) -> Path | None:
    path = custom_prop_dir() / f"{prop_id}.png"
    return path if path.exists() else None


def find_custom_background(bg_id: str) -> Path | None:
    path = custom_background_dir() / f"{bg_id}.png"
    if path.exists():
        return path
    legacy = data_dir() / "backgrounds" / f"{bg_id}.png"
    return legacy if legacy.exists() else None


def copy_project_media(project: dict[str, Any], dest_json: Path) -> None:
    project_id = str(project.get("id") or "project")
    source = data_dir() / "projects" / project_id / "media"
    sibling = dest_json.parent / f"{dest_json.stem}_media"
    # Always keep a portable copy next to the saved project file.
    if sibling.exists():
        shutil.rmtree(sibling)
    sibling.mkdir(parents=True, exist_ok=True)
    for kind, folder in (("backgrounds", custom_background_dir()), ("props", custom_prop_dir())):
        target = sibling / kind
        target.mkdir(parents=True, exist_ok=True)
        if folder.exists():
            for path in folder.glob("*.png"):
                shutil.copy2(path, target / path.name)
        if source.exists() and (source / kind).exists():
            for path in (source / kind).glob("*.png"):
                shutil.copy2(path, target / path.name)


def restore_project_media(project_path: Path) -> None:
    sibling = project_path.parent / f"{project_path.stem}_media"
    if not sibling.exists():
        return
    for kind, folder in (("backgrounds", custom_background_dir()), ("props", custom_prop_dir())):
        source = sibling / kind
        if not source.exists():
            continue
        folder.mkdir(parents=True, exist_ok=True)
        for path in source.glob("*.png"):
            shutil.copy2(path, folder / path.name)


def fit_background(image: Image.Image, size: tuple[int, int], fit: dict[str, Any] | None) -> Image.Image:
    width, height = size
    fit = fit or {}
    mode = str(fit.get("mode") or "fill")
    zoom = max(0.2, min(4.0, float(fit.get("zoom") or 1.0)))
    offset_x = float(fit.get("x") or 0.0)
    offset_y = float(fit.get("y") or 0.0)
    canvas = Image.new("RGB", (width, height), (16, 18, 24))
    src = image.convert("RGB")
    if mode == "stretch":
        fitted = src.resize((max(1, int(width * zoom)), max(1, int(height * zoom))), Image.Resampling.LANCZOS)
    else:
        scale_x = width / max(1, src.width)
        scale_y = height / max(1, src.height)
        scale = max(scale_x, scale_y) if mode == "fill" else min(scale_x, scale_y)
        scale *= zoom
        fitted = src.resize(
            (max(1, int(src.width * scale)), max(1, int(src.height * scale))),
            Image.Resampling.LANCZOS,
        )
    left = int((width - fitted.width) / 2 + offset_x)
    top = int((height - fitted.height) / 2 + offset_y)
    canvas.paste(fitted, (left, top))
    return canvas
