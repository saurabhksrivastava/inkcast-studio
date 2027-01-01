from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path

from PIL import Image

from studio.builder import builder_catalog, duplicate_character, save_built_character
from studio.characters import get_character, list_backgrounds, list_props
from studio.media import fit_background, import_image
from studio.project import load_project, new_project, save_project
from studio.render import render_frame
from studio.vector_art import BUILDER_CATALOG, default_recipe


def _png_bytes(color=(40, 120, 180), size=(320, 180)) -> str:
    image = Image.new("RGB", size, color)
    buf = BytesIO()
    image.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def test_library_has_offline_vector_catalog():
    backgrounds = list_backgrounds()
    props = list_props()
    assert len(backgrounds) >= 20
    assert len(props) >= 60
    ids = {item["id"] for item in backgrounds}
    for needed in ("bedroom", "kitchen", "office", "street", "market", "hospital", "shop", "village", "city_night", "beach"):
        assert needed in ids
    prop_ids = {item["id"] for item in props}
    for needed in ("laptop", "phone", "cricket_bat", "scooter", "blackboard", "umbrella"):
        assert needed in prop_ids
    assert any(item.get("category") == "tech" for item in props)


def test_builder_catalog_includes_indian_wear():
    catalog = builder_catalog()
    attire = set(catalog["options"]["attire"])
    for needed in ("kurta", "kurta_pajama", "saree", "salwar_kameez", "lehenga", "sherwani", "dhoti", "nehru_jacket", "dupatta"):
        assert needed in attire
    assert "kid" in BUILDER_CATALOG["age"]
    assert default_recipe()["attire"] == "kurta"


def test_save_built_character_is_rigged_and_reeditable():
    recipe = default_recipe()
    recipe["attire"] = "saree"
    recipe["hair"] = "bun"
    meta = save_built_character(recipe, "Asha Builder", "asha_builder")
    folder = Path(meta["folder"])
    assert (folder / "body.png").exists()
    assert (folder / "mouth_A.png").exists()
    assert (folder / "arm_r_wave.png").exists()
    assert (folder / "svg" / "body.svg").exists()
    loaded = get_character("asha_builder")
    assert loaded["recipe"]["attire"] == "saree"
    assert loaded["layers"]["mouth"]["H"] == "mouth_H.png"
    copy = duplicate_character("asha_builder", "asha_builder_copy", "Asha Copy")
    assert copy["id"] == "asha_builder_copy"
    assert Path(copy["folder"], "preview.png").exists()


def test_custom_background_and_prop_import_roundtrip(tmp_path: Path):
    bg = import_image("background", "studio_photo.webp", _webp_or_png(), "Studio Photo", "proj1")
    prop = import_image("prop", "badge.png", _png_bytes((200, 40, 40), (128, 128)), "Badge", "proj1")
    assert bg["custom"] is True
    assert Path(bg["path"]).exists()
    assert any(item["id"] == bg["id"] for item in list_backgrounds())
    assert any(item["id"] == prop["id"] for item in list_props())

    project = new_project("Custom media")
    project["background"] = bg["id"]
    project["backgroundFit"] = {"mode": "fit", "x": 12, "y": -8, "zoom": 1.1}
    project["cast"][0]["heldProp"] = {"id": prop["id"], "hand": "right"}
    project["props"] = [{"id": prop["id"], "position": "center"}]
    frame = render_frame(project, 0.0)
    assert frame.size == (1280, 720)

    dest = tmp_path / "custom_media.json"
    save_project(project, dest)
    assert (tmp_path / "custom_media_media" / "backgrounds" / f"{bg['id']}.png").exists()
    loaded = load_project(dest)
    assert loaded["background"] == bg["id"]
    assert loaded["backgroundFit"]["mode"] == "fit"


def test_background_fit_modes():
    image = Image.new("RGB", (400, 200), (20, 180, 90))
    filled = fit_background(image, (320, 180), {"mode": "fill", "zoom": 1})
    fitted = fit_background(image, (320, 180), {"mode": "fit", "zoom": 1})
    stretched = fit_background(image, (320, 180), {"mode": "stretch", "zoom": 1})
    assert filled.size == fitted.size == stretched.size == (320, 180)
    # Fit leaves letterbox bars for a wide image on a taller? 400x200 into 320x180 is similar ratio.
    wide = Image.new("RGB", (800, 200), (200, 40, 40))
    fitted_wide = fit_background(wide, (320, 180), {"mode": "fit", "zoom": 1})
    assert fitted_wide.getpixel((10, 10)) == (16, 18, 24)


def _webp_or_png() -> str:
    image = Image.new("RGB", (640, 360), (90, 40, 140))
    buf = BytesIO()
    try:
        image.save(buf, "WEBP")
    except OSError:
        image.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")
