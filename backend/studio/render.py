from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .characters import background_path, get_character, load_layer, prop_path
from .lipsync import viseme_at
from .media import fit_background
from .stage import (
    POSITION_X,
    character_transform_at,
    has_custom_layout,
    prop_transform_at,
)

def _font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ):
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _character_state(track: dict[str, Any], time_s: float) -> dict[str, Any]:
    clips = track.get("clips") or []
    position = track.get("position") or "center"
    emotion = "neutral"
    action = "idle"
    viseme = "X"
    speaking = False
    visible = track.get("visible", True)
    enter_t = None
    exit_t = None
    events: list[tuple[float, str]] = []

    for clip in clips:
        start = float(clip["start"])
        end = start + float(clip["duration"])
        if clip.get("enter"):
            events.append((start, "enter"))
        if clip.get("exit"):
            events.append((end, "exit"))
        if start <= time_s < end:
            emotion = clip.get("emotion") or emotion
            action = clip.get("action") or action
            viseme = viseme_at(clip.get("visemes") or [], time_s - start)
            speaking = True
            if clip.get("position"):
                position = clip["position"]
        elif time_s >= end:
            if clip.get("position"):
                position = clip["position"]

    events.sort(key=lambda item: item[0])
    if any(kind == "enter" for _, kind in events):
        visible = False
    for stamp, kind in events:
        if kind == "enter" and time_s >= stamp:
            visible = True
            enter_t = stamp
        elif kind == "exit" and time_s >= stamp:
            exit_t = stamp
            visible = time_s < stamp + 0.4

    blink = "open"
    cycle = (time_s + hash(track.get("id", "x")) % 7) % 3.4
    if 3.15 <= cycle <= 3.28:
        blink = "closed"
    elif 3.08 <= cycle < 3.15 or 3.28 < cycle <= 3.35:
        blink = "half"

    walk_from = None
    walk_to = None
    walk_start = None
    walk_end = None
    prev_pos = track.get("position") or "center"
    for clip in clips:
        start = float(clip["start"])
        end = start + float(clip["duration"])
        target = clip.get("position") or prev_pos
        if clip.get("action") == "walk" or (clip.get("position") and clip.get("position") != prev_pos):
            if start <= time_s <= end + 0.05:
                walk_from = prev_pos
                walk_to = target
                walk_start = start
                walk_end = end
        if time_s >= end:
            prev_pos = target

    return {
        "position": position,
        "emotion": emotion if emotion in {"neutral", "happy", "angry", "sad", "surprised"} else "neutral",
        "action": action if action in {"idle", "wave", "point", "think", "shrug", "nod", "enter", "exit", "walk"} else "idle",
        "viseme": viseme if speaking else "X",
        "eyes": blink,
        "visible": visible,
        "speaking": speaking,
        "enter_t": enter_t,
        "exit_t": exit_t,
        "walk_from": walk_from,
        "walk_to": walk_to,
        "walk_start": walk_start,
        "walk_end": walk_end,
    }


def _paste_character(
    canvas: Image.Image,
    character: dict[str, Any],
    state: dict[str, Any],
    time_s: float,
    scale: float,
    camera: dict[str, float],
    transform: dict[str, Any] | None = None,
    held_prop: dict[str, Any] | None = None,
) -> None:
    if not state["visible"]:
        return
    layers = character["layers"]
    pose = state["action"] if state["action"] in {"idle", "wave", "point", "think", "shrug"} else "idle"
    parts: list[str] = []
    if character.get("hairMode") == "back" and layers.get("hairBack"):
        parts.append(layers["hairBack"])
    parts.extend(
        [
            layers["arms"]["left"].get(pose, layers["arms"]["left"]["idle"]),
            layers["arms"]["right"].get(pose, layers["arms"]["right"]["idle"]),
            layers["body"],
            layers["head"],
            layers["eyes"].get(state["eyes"], layers["eyes"]["open"]),
            layers["brows"].get(state["emotion"], layers["brows"]["neutral"]),
            layers["mouth"].get(character.get("visemeMap", {}).get(state["viseme"], state["viseme"]), layers["mouth"]["X"]),
        ]
    )
    for extra in ("facial", "hair", "glasses", "headwear", "accessory"):
        if layers.get(extra):
            parts.append(layers[extra])
    sprite = Image.new("RGBA", (character.get("width", 420), character.get("height", 720)), (0, 0, 0, 0))
    for rel in parts:
        try:
            sprite.alpha_composite(load_layer(character, rel))
        except (FileNotFoundError, OSError):
            continue
    if held_prop and held_prop.get("id"):
        try:
            prop = Image.open(prop_path(str(held_prop["id"]))).convert("RGBA")
            hand = str(held_prop.get("hand") or "right")
            anchors = (character.get("hands") or {}).get(pose) or {"left": [92, 436], "right": [328, 436]}
            hx, hy = anchors.get(hand) or anchors.get("right") or [328, 436]
            prop = prop.resize((120, 120), Image.Resampling.LANCZOS)
            sprite.alpha_composite(prop, (int(hx - 60), int(hy - 70)))
        except (FileNotFoundError, OSError):
            pass

    bob = math.sin(time_s * 2.2) * 4.0
    if state["speaking"]:
        bob += math.sin(time_s * 10.0) * 1.5
    if state.get("action") == "nod":
        bob += math.sin(time_s * 8.0) * 6.0
    if state.get("action") == "walk":
        bob += abs(math.sin(time_s * 9.0)) * 5.0
    target_h = int(canvas.height * 0.78 * scale)
    ratio = target_h / sprite.height
    target_w = max(1, int(sprite.width * ratio))
    sprite = sprite.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if transform and transform.get("flip"):
        sprite = ImageOps.mirror(sprite)

    if transform:
        x_norm = float(transform["x"])
        y_norm = float(transform["y"])
    else:
        x_norm = POSITION_X.get(state["position"], 0.5)
        y_norm = 0.96
        if state.get("walk_from") and state.get("walk_to") and state.get("walk_start") is not None:
            span = max(0.05, float(state["walk_end"]) - float(state["walk_start"]))
            t = _ease((time_s - float(state["walk_start"])) / span)
            x0 = POSITION_X.get(state["walk_from"], 0.5)
            x1 = POSITION_X.get(state["walk_to"], 0.5)
            x_norm = x0 + (x1 - x0) * t
    # entrance / exit slide
    if state.get("enter_t") is not None:
        dt = time_s - float(state["enter_t"])
        if 0 <= dt < 0.45:
            start_x = -0.2 if x_norm < 0.5 else 1.2
            x_norm = start_x + (x_norm - start_x) * _ease(dt / 0.45)
    if state.get("exit_t") is not None:
        dt = time_s - float(state["exit_t"])
        if 0 <= dt < 0.4:
            end_x = -0.25 if x_norm < 0.5 else 1.25
            x_norm = x_norm + (end_x - x_norm) * _ease(dt / 0.4)

    cx = int(canvas.width * x_norm)
    feet = int(canvas.height * y_norm + bob)
    canvas.alpha_composite(sprite, (cx - target_w // 2, feet - target_h))


def apply_camera(image: Image.Image, camera: dict[str, Any]) -> Image.Image:
    zoom = max(0.6, min(2.0, float(camera.get("zoom", 1.0) or 1.0)))
    pan_x = float(camera.get("panX", 0.0) or 0.0)
    pan_y = float(camera.get("panY", 0.0) or 0.0)
    if abs(zoom - 1.0) < 0.001 and abs(pan_x) < 0.01 and abs(pan_y) < 0.01:
        return image
    width, height = image.size
    crop_w = max(2, int(round(width / zoom)))
    crop_h = max(2, int(round(height / zoom)))
    cx = width / 2 - pan_x
    cy = height / 2 - pan_y
    left = int(round(cx - crop_w / 2))
    top = int(round(cy - crop_h / 2))
    left = max(0, min(width - crop_w, left))
    top = max(0, min(height - crop_h, top))
    cropped = image.crop((left, top, left + crop_w, top + crop_h))
    return cropped.resize((width, height), Image.Resampling.LANCZOS)


def scene_at(project: dict[str, Any], time_s: float) -> dict[str, Any]:
    scenes = (project.get("timeline") or {}).get("scenes") or project.get("scenes") or []
    for scene in scenes:
        if float(scene.get("start", 0)) <= time_s < float(scene.get("end", 10**9)):
            return scene
    if scenes:
        if time_s < float(scenes[0].get("start", 0)):
            return scenes[0]
        return scenes[-1]
    return {
        "background": project.get("background") or "studio",
        "camera": project.get("camera") or {},
        "props": project.get("props") or [],
    }


def render_frame(project: dict[str, Any], time_s: float) -> Image.Image:
    width = int(project.get("width", 1280))
    height = int(project.get("height", 720))
    scene = scene_at(project, time_s)
    bg = Image.open(background_path(scene.get("background") or project.get("background") or "studio"))
    fit = scene.get("backgroundFit") or project.get("backgroundFit") or {"mode": "fill"}
    canvas = fit_background(bg, (width, height), fit).convert("RGBA")
    camera = scene.get("camera") or project.get("camera") or {}
    draw_items: list[tuple[int, str, Any]] = []
    for index, prop in enumerate(scene.get("props") or project.get("props") or []):
        transform = prop_transform_at(project, prop, time_s, index)
        draw_items.append((int(transform["z"]), "prop", (prop, transform)))
    tracks = {t.get("characterId") or t.get("id"): t for t in (project.get("timeline") or {}).get("tracks") or []}
    cast = project.get("cast") or []
    for member in cast:
        character = get_character(member["characterId"])
        track = tracks.get(member["characterId"]) or tracks.get(member["id"]) or {
            "id": member["id"],
            "characterId": member["characterId"],
            "position": member.get("position", "center"),
            "clips": [],
            "visible": True,
        }
        if "position" not in track:
            track = {**track, "position": member.get("position", "center")}
        state = _character_state(track, time_s)
        transform = character_transform_at(project, member, time_s) if has_custom_layout(project, member) else None
        scale = float((transform or {}).get("scale", member.get("scale", 1.0)))
        z = int((transform or {}).get("z", 10))
        draw_items.append((z, "character", (character, state, scale, transform, member.get("heldProp"))))
    draw_items.sort(key=lambda item: item[0])
    for _z, kind, payload in draw_items:
        if kind == "prop":
            prop, transform = payload
            try:
                sprite = Image.open(prop_path(prop.get("id", ""))).convert("RGBA")
            except (FileNotFoundError, OSError):
                continue
            scale = float(transform.get("scale", 0.42))
            sprite = sprite.resize(
                (max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))),
                Image.Resampling.LANCZOS,
            )
            if transform.get("flip"):
                sprite = ImageOps.mirror(sprite)
            x_norm = float(transform["x"])
            y_norm = float(transform["y"])
            canvas.alpha_composite(sprite, (int(width * x_norm - sprite.width / 2), int(height * y_norm)))
        else:
            character, state, scale, transform, held_prop = payload
            _paste_character(canvas, character, state, time_s, scale, camera, transform, held_prop)

    framed = apply_camera(canvas.convert("RGB"), camera).convert("RGBA")
    canvas = framed

    # subtitle of current line
    draw = ImageDraw.Draw(canvas)
    current = None
    for track in (project.get("timeline") or {}).get("tracks") or []:
        for clip in track.get("clips") or []:
            if clip["start"] <= time_s < clip["start"] + clip["duration"]:
                current = clip
                break
    burn = project.get("settings", {}).get("burnSubtitles", True)
    if burn and current and current.get("text"):
        font = _font(max(18, width // 42))
        text = current["text"]
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = (width - tw) // 2
        y = height - th - 36
        draw.rounded_rectangle((x - 16, y - 10, x + tw + 16, y + th + 12), 10, fill=(0, 0, 0, 150))
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
    return canvas.convert("RGB")


def render_png_sequence(project: dict[str, Any], dest_dir: Path, progress=None) -> list[Path]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    fps = int(project.get("fps", 24))
    duration = float((project.get("timeline") or {}).get("duration") or 1.0)
    frames = max(1, int(math.ceil(duration * fps)))
    paths = []
    for i in range(frames):
        image = render_frame(project, i / fps)
        path = dest_dir / f"frame_{i:05d}.png"
        image.save(path, "PNG")
        paths.append(path)
        if progress:
            progress(i + 1, frames)
    return paths
