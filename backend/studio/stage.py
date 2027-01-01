from __future__ import annotations

from typing import Any

POSITION_X = {
    "offleft": -0.18,
    "left": 0.22,
    "center": 0.50,
    "right": 0.78,
    "offright": 1.18,
}


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def named_x(position: str | None) -> float:
    return POSITION_X.get(position or "center", 0.5)


def clamp_transform(raw: dict[str, Any] | None, fallback: dict[str, Any]) -> dict[str, Any]:
    data = dict(fallback)
    if isinstance(raw, dict):
        data.update({key: raw[key] for key in ("x", "y", "scale", "flip", "z") if key in raw})
    data["x"] = float(data.get("x", fallback["x"]))
    data["y"] = float(data.get("y", fallback["y"]))
    data["scale"] = max(0.15, min(2.5, float(data.get("scale", fallback["scale"]))))
    data["flip"] = bool(data.get("flip", fallback.get("flip", False)))
    data["z"] = int(data.get("z", fallback.get("z", 0)))
    return data


def default_character_transform(member: dict[str, Any], index: int = 0) -> dict[str, Any]:
    return {
        "x": named_x(member.get("position")),
        "y": 0.96,
        "scale": float(member.get("scale") or 1.0),
        "flip": bool(member.get("flip", False)),
        "z": 10 + index,
    }


def default_prop_transform(prop: dict[str, Any], index: int = 0) -> dict[str, Any]:
    return {
        "x": named_x(prop.get("position")),
        "y": 0.78,
        "scale": 0.42,
        "flip": False,
        "z": index,
    }


def timeline_scenes(project: dict[str, Any]) -> list[dict[str, Any]]:
    return list((project.get("timeline") or {}).get("scenes") or project.get("scenes") or [])


def scene_index_at(project: dict[str, Any], time_s: float) -> int:
    scenes = timeline_scenes(project)
    if not scenes:
        return 0
    for index, scene in enumerate(scenes):
        if float(scene.get("start", 0)) <= time_s < float(scene.get("end", 10**9)):
            return index
    if time_s < float(scenes[0].get("start", 0)):
        return 0
    return len(scenes) - 1


def layout_for_scene(project: dict[str, Any], scene_index: int) -> dict[str, Any]:
    layouts = project.get("stageLayouts") or []
    if 0 <= scene_index < len(layouts) and isinstance(layouts[scene_index], dict):
        layout = layouts[scene_index]
        return {
            "characters": dict(layout.get("characters") or {}),
            "props": dict(layout.get("props") or {}),
        }
    scenes = timeline_scenes(project)
    if 0 <= scene_index < len(scenes) and isinstance(scenes[scene_index].get("layout"), dict):
        layout = scenes[scene_index]["layout"]
        return {
            "characters": dict(layout.get("characters") or {}),
            "props": dict(layout.get("props") or {}),
        }
    return {"characters": {}, "props": {}}


def _lerp_transform(start: dict[str, Any], end: dict[str, Any], t: float) -> dict[str, Any]:
    amount = ease(t)
    return {
        "x": float(start["x"]) + (float(end["x"]) - float(start["x"])) * amount,
        "y": float(start["y"]) + (float(end["y"]) - float(start["y"])) * amount,
        "scale": float(start["scale"]) + (float(end["scale"]) - float(start["scale"])) * amount,
        "flip": bool(end["flip"] if t >= 1 else start["flip"]),
        "z": int(end["z"] if t >= 0.5 else start["z"]),
    }


def _track_for(project: dict[str, Any], member: dict[str, Any]) -> dict[str, Any] | None:
    for track in (project.get("timeline") or {}).get("tracks") or []:
        if track.get("characterId") == member.get("characterId") or track.get("id") == member.get("id"):
            return track
    return None


def character_transform_at(project: dict[str, Any], member: dict[str, Any], time_s: float) -> dict[str, Any]:
    index = next((i for i, item in enumerate(project.get("cast") or []) if item.get("id") == member.get("id")), 0)
    scene_index = scene_index_at(project, time_s)
    layout = layout_for_scene(project, scene_index)
    stored = (layout.get("characters") or {}).get(member.get("id")) or (layout.get("characters") or {}).get(
        member.get("characterId")
    )
    base = clamp_transform(stored, default_character_transform(member, index))
    scenes = timeline_scenes(project)
    scene = scenes[scene_index] if scenes else None
    scene_start = float(scene.get("start", 0.0)) if scene else 0.0
    scene_end = float(scene.get("end", 10**9)) if scene else 10**9
    keys: list[tuple[float, dict[str, Any]]] = [(scene_start, base)]
    track = _track_for(project, member)
    for clip in (track or {}).get("clips") or []:
        start = float(clip.get("start", 0.0))
        if start < scene_start - 0.001 or start >= scene_end:
            continue
        if clip.get("stage"):
            keys.append((start, clamp_transform(clip.get("stage"), base)))
    keys.sort(key=lambda item: item[0])
    if len(keys) == 1 or time_s <= keys[0][0]:
        return keys[0][1]
    if time_s >= keys[-1][0]:
        return keys[-1][1]
    for left, right in zip(keys, keys[1:]):
        if left[0] <= time_s <= right[0]:
            span = max(0.001, right[0] - left[0])
            return _lerp_transform(left[1], right[1], (time_s - left[0]) / span)
    return base


def prop_transform_at(project: dict[str, Any], prop: dict[str, Any], time_s: float, index: int = 0) -> dict[str, Any]:
    layout = layout_for_scene(project, scene_index_at(project, time_s))
    stored = (layout.get("props") or {}).get(prop.get("id"))
    return clamp_transform(stored, default_prop_transform(prop, index))


def has_custom_layout(project: dict[str, Any], member: dict[str, Any] | None = None) -> bool:
    layouts = project.get("stageLayouts") or []
    if any(isinstance(item, dict) and (item.get("characters") or item.get("props")) for item in layouts):
        if member is None:
            return True
        member_id = member.get("id")
        character_id = member.get("characterId")
        if any(
            member_id in (item.get("characters") or {}) or character_id in (item.get("characters") or {})
            for item in layouts
            if isinstance(item, dict)
        ):
            return True
    if member is None:
        return False
    track = _track_for(project, member)
    return any(clip.get("stage") for clip in (track or {}).get("clips") or [])


def ensure_scene_layout(project: dict[str, Any], scene_index: int) -> dict[str, Any]:
    layouts = project.setdefault("stageLayouts", [])
    while len(layouts) <= scene_index:
        layouts.append({"characters": {}, "props": {}})
    layout = layouts[scene_index]
    if not isinstance(layout, dict):
        layout = {"characters": {}, "props": {}}
        layouts[scene_index] = layout
    layout.setdefault("characters", {})
    layout.setdefault("props", {})
    return layout


def preserve_stage_data(project: dict[str, Any]) -> tuple[list[Any], dict[str, Any]]:
    layouts = list(project.get("stageLayouts") or [])
    stages: dict[str, Any] = {}
    for track in (project.get("timeline") or {}).get("tracks") or []:
        for clip in track.get("clips") or []:
            if clip.get("stage") and clip.get("lineId"):
                stages[str(clip["lineId"])] = clip["stage"]
    return layouts, stages
