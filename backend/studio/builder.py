from __future__ import annotations

import base64
import json
import re
import shutil
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image

from .characters import EXPRESSIONS, VISEMES, custom_character_dir, get_character
from .vector_art import BACK_HAIR, BUILDER_CATALOG, character_layers, default_recipe

LAYER_FILES = {
    "hair_back": "hair_back.png",
    "body": "body.png",
    "head": "head.png",
    "hair": "hair.png",
    "facial": "facial.png",
    "glasses": "glasses.png",
    "headwear": "headwear.png",
    "accessory": "accessory.png",
}


def builder_catalog() -> dict[str, Any]:
    return {"options": BUILDER_CATALOG, "defaults": default_recipe()}


def preview_layers(recipe: dict[str, Any] | None = None) -> dict[str, str]:
    return character_layers(recipe)


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug or "character"


def rasterize_svg(svg: str, dest: Path, width: int, height: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        import cairosvg
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("Send rasterized PNG layers from the character builder") from exc
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(dest), output_width=width, output_height=height)


def _write_png_data(dest: Path, payload: str) -> None:
    raw = payload.split(",", 1)[-1]
    image = Image.open(BytesIO(base64.b64decode(raw))).convert("RGBA")
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, "PNG")


def _character_meta(character_id: str, name: str, recipe: dict[str, Any]) -> dict[str, Any]:
    hair_mode = "back" if recipe.get("hair") in BACK_HAIR else "front"
    return {
        "id": character_id,
        "name": name,
        "width": 420,
        "height": 720,
        "origin": "original-vector-builder",
        "license": "MIT",
        "recipe": recipe,
        "hairMode": hair_mode,
        "layers": {
            "hairBack": "hair_back.png",
            "body": "body.png",
            "head": "head.png",
            "hair": "hair.png",
            "facial": "facial.png",
            "glasses": "glasses.png",
            "headwear": "headwear.png",
            "accessory": "accessory.png",
            "eyes": {state: f"eyes_{state}.png" for state in ("open", "half", "closed")},
            "brows": {emotion: f"brows_{emotion}.png" for emotion in EXPRESSIONS},
            "mouth": {viseme: f"mouth_{viseme}.png" for viseme in VISEMES},
            "arms": {
                "left": {pose: f"arm_l_{pose}.png" for pose in ("idle", "wave", "point", "think", "shrug")},
                "right": {pose: f"arm_r_{pose}.png" for pose in ("idle", "wave", "point", "think", "shrug")},
            },
        },
        "visemeMap": {viseme: viseme for viseme in VISEMES},
        "defaultVoice": "af_heart" if recipe.get("presentation") != "masculine" else "am_michael",
        "anchor": {"x": 210, "y": 700},
        "hands": {
            "idle": {"left": [92, 436], "right": [328, 436]},
            "wave": {"left": [76, 238], "right": [344, 238]},
            "point": {"left": [64, 360], "right": [356, 360]},
            "think": {"left": [158, 258], "right": [262, 258]},
            "shrug": {"left": [70, 298], "right": [350, 298]},
        },
    }


def _compose_preview(folder: Path, meta: dict[str, Any]) -> None:
    layers = meta["layers"]
    sprite = Image.new("RGBA", (meta["width"], meta["height"]), (0, 0, 0, 0))
    order = []
    if meta.get("hairMode") == "back":
        order.append(layers.get("hairBack"))
    order.extend(
        [
            layers["arms"]["left"]["idle"],
            layers["arms"]["right"]["idle"],
            layers["body"],
            layers["head"],
            layers["eyes"]["open"],
            layers["brows"]["neutral"],
            layers["mouth"]["X"],
            layers.get("facial"),
            layers.get("hair") if meta.get("hairMode") != "back" else None,
            layers.get("glasses"),
            layers.get("headwear"),
            layers.get("accessory"),
        ]
    )
    if meta.get("hairMode") == "back":
        order.insert(-3, layers.get("hair"))
    for name in order:
        if not name:
            continue
        path = folder / name
        if path.exists():
            sprite.alpha_composite(Image.open(path).convert("RGBA"))
    sprite.save(folder / "preview.png")


def save_built_character(
    recipe: dict[str, Any],
    name: str,
    character_id: str | None = None,
    layers_png: dict[str, str] | None = None,
) -> dict[str, Any]:
    recipe = {**default_recipe(), **(recipe or {})}
    character_id = _slug(character_id or name)
    dest = custom_character_dir() / character_id
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    svg_dir = dest / "svg"
    svg_dir.mkdir()
    svgs = character_layers(recipe)
    for key, svg in svgs.items():
        (svg_dir / f"{key}.svg").write_text(svg, encoding="utf-8")
        png_name = f"{key}.png"
        if layers_png and key in layers_png:
            _write_png_data(dest / png_name, layers_png[key])
        else:
            rasterize_svg(svg, dest / png_name, 420, 720)
    meta = _character_meta(character_id, name, recipe)
    (dest / "character.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    _compose_preview(dest, meta)
    meta["folder"] = str(dest)
    meta["preview"] = str(dest / "preview.png")
    meta["custom"] = True
    return meta


def duplicate_character(character_id: str, new_id: str, new_name: str) -> dict[str, Any]:
    source = get_character(character_id)
    dest_id = _slug(new_id or f"{character_id}_copy")
    dest = custom_character_dir() / dest_id
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(source["folder"], dest)
    meta = json.loads((dest / "character.json").read_text(encoding="utf-8"))
    meta["id"] = dest_id
    meta["name"] = new_name or f"{source.get('name', 'Character')} copy"
    (dest / "character.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    meta["folder"] = str(dest)
    meta["preview"] = str(dest / "preview.png")
    meta["custom"] = True
    return meta
