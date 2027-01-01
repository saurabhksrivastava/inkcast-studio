from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Callable

from .audio import load_audio, wav_duration, waveform_peaks
from .characters import get_character
from .lipsync import analyze_lipsync
from .paths import assets_dir, cache_dir
from .script_parser import parse_scenes
from .stage import preserve_stage_data
from .tts import default_engine_id, synthesize_to_file

Progress = Callable[[str, float], None]


def _cast_lookup(project: dict[str, Any]) -> dict[str, dict[str, Any]]:
    lookup = {}
    for member in project.get("cast") or []:
        lookup[member["name"].upper()] = member
        lookup[member["id"].upper()] = member
        lookup[member["characterId"].upper()] = member
        try:
            character = get_character(member["characterId"])
            lookup[character["name"].upper()] = member
        except KeyError:
            pass
    return lookup


def _audio_path(kind: str, asset_id: str) -> str | None:
    path = assets_dir() / "audio" / f"{asset_id}.wav"
    return str(path) if path.exists() else None


def generate_timeline(project: dict[str, Any], progress: Progress | None = None) -> dict[str, Any]:
    scenes = parse_scenes(project.get("script") or "")
    errors: list[str] = []
    saved_layouts, saved_stages = preserve_stage_data(project)
    work = cache_dir() / project.get("id", str(uuid.uuid4()))
    work.mkdir(parents=True, exist_ok=True)

    tracks: dict[str, dict[str, Any]] = {}
    for member in project.get("cast") or []:
        tracks[member["characterId"]] = {
            "id": member["id"],
            "characterId": member["characterId"],
            "name": member["name"],
            "position": member.get("position", "center"),
            "clips": [],
        }

    cursor = 0.2
    scene_records: list[dict[str, Any]] = []
    audio_clips: list[dict[str, Any]] = []
    default_engine = project.get("settings", {}).get("defaultEngine") or default_engine_id()
    total_lines = max(1, sum(len(scene.lines) for scene in scenes))
    voiced = 0

    for scene_index, parsed in enumerate(scenes):
        errors.extend(parsed.errors)
        scene_start = cursor
        lookup = _cast_lookup(project)
        if parsed.directives.fps:
            project["fps"] = parsed.directives.fps

        for line in parsed.lines:
            if progress:
                progress(f"Voicing {line.speaker}", voiced / total_lines)
            voiced += 1
            member = lookup.get(line.speaker.upper())
            if member is None:
                speaker_id = line.speaker.lower()
                try:
                    character = get_character(speaker_id)
                    member = {
                        "id": speaker_id,
                        "characterId": speaker_id,
                        "name": line.speaker.upper(),
                        "voice": character.get("defaultVoice", "af_heart"),
                        "engine": default_engine,
                        "position": "left" if len(project.get("cast") or []) % 2 == 0 else "right",
                        "scale": 1.0,
                    }
                    project.setdefault("cast", []).append(member)
                    tracks[speaker_id] = {
                        "id": speaker_id,
                        "characterId": speaker_id,
                        "name": member["name"],
                        "position": member["position"],
                        "clips": [],
                    }
                    lookup = _cast_lookup(project)
                except KeyError:
                    member = (project.get("cast") or [None])[0]
                    if member is None:
                        continue

            cursor += line.pause_before
            wav_path = work / f"s{scene_index + 1}_{line.id}.wav"
            engine_id = line.engine or member.get("engine") or default_engine
            voice = line.voice or member.get("voice")
            synthesize_to_file(
                line.spoken_text or " ",
                wav_path,
                engine_id=engine_id,
                voice=voice,
                speed=line.speed,
                pitch=line.pitch,
                emotion=line.emotion,
            )
            duration = max(0.2, wav_duration(wav_path))
            lips = analyze_lipsync(wav_path, line.spoken_text)
            samples, _sr = load_audio(wav_path)
            clip = {
                "id": f"s{scene_index + 1}-{line.id}",
                "lineId": line.id,
                "sceneId": f"scene-{scene_index + 1}",
                "start": round(cursor, 3),
                "duration": round(duration, 3),
                "audio": str(wav_path),
                "text": line.spoken_text,
                "emotion": line.emotion,
                "action": line.gesture if line.gesture != "idle" else line.action,
                "enter": line.enter,
                "exit": line.exit,
                "position": line.position or member.get("position"),
                "stage": saved_stages.get(line.id),
                "speed": line.speed,
                "pitch": line.pitch,
                "visemes": lips["cues"],
                "lipsyncEngine": lips["engine"],
                "waveform": waveform_peaks(samples),
                "engine": engine_id,
                "voice": voice,
            }
            tracks[member["characterId"]]["clips"].append(clip)
            if line.position:
                tracks[member["characterId"]]["position"] = line.position
                member["position"] = line.position
            cursor += duration + line.pause_after

        scene_end = cursor + 0.35
        music_id = parsed.directives.music
        music_path = _audio_path("music", music_id) if music_id else None
        if music_path:
            audio_clips.append(
                {
                    "id": f"music-{scene_index + 1}",
                    "kind": "music",
                    "assetId": music_id,
                    "audio": music_path,
                    "start": round(scene_start, 3),
                    "duration": round(scene_end - scene_start, 3),
                    "volume": parsed.directives.music_volume,
                    "loop": True,
                }
            )
        for sfx_index, sfx in enumerate(parsed.directives.sfx):
            sfx_path = _audio_path("sfx", sfx["id"])
            if not sfx_path:
                continue
            audio_clips.append(
                {
                    "id": f"sfx-{scene_index + 1}-{sfx_index + 1}",
                    "kind": "sfx",
                    "assetId": sfx["id"],
                    "audio": sfx_path,
                    "start": round(scene_start + float(sfx.get("start", 0.0)), 3),
                    "duration": round(wav_duration(Path(sfx_path)), 3),
                    "volume": float(sfx.get("volume", 0.7)),
                    "loop": False,
                }
            )
        layout = saved_layouts[scene_index] if scene_index < len(saved_layouts) else {"characters": {}, "props": {}}
        previous_scenes = project.get("scenes") or []
        previous_fit = None
        if scene_index < len(previous_scenes):
            previous_fit = previous_scenes[scene_index].get("backgroundFit")
        scene_records.append(
            {
                "id": f"scene-{scene_index + 1}",
                "title": parsed.directives.title or f"Scene {scene_index + 1}",
                "background": parsed.directives.background or project.get("background") or "studio",
                "backgroundFit": previous_fit or project.get("backgroundFit") or {"mode": "fill", "x": 0, "y": 0, "zoom": 1},
                "camera": {
                    "zoom": parsed.directives.camera_zoom,
                    "panX": parsed.directives.camera_pan_x,
                    "panY": parsed.directives.camera_pan_y,
                },
                "props": parsed.directives.props,
                "music": music_id,
                "layout": layout,
                "start": round(scene_start, 3),
                "end": round(scene_end, 3),
            }
        )
        cursor = scene_end

    if scene_records:
        project["background"] = scene_records[0]["background"]
        project["camera"] = scene_records[0]["camera"]
    project["scenes"] = scene_records
    project["stageLayouts"] = [scene.get("layout") or {"characters": {}, "props": {}} for scene in scene_records]
    project["lines"] = [line.to_dict() for scene in scenes for line in scene.lines]
    project["parseErrors"] = errors
    project["timeline"] = {
        "duration": round(cursor + 0.2, 3),
        "tracks": list(tracks.values()),
        "audio": audio_clips,
        "scenes": scene_records,
    }
    if progress:
        progress("Timeline ready", 1.0)
    return project


def retime_clip(project: dict[str, Any], clip_id: str, new_start: float) -> dict[str, Any]:
    new_start = max(0.0, float(new_start))
    for track in (project.get("timeline") or {}).get("tracks") or []:
        for clip in track.get("clips") or []:
            if clip["id"] == clip_id:
                clip["start"] = round(new_start, 3)
    for clip in (project.get("timeline") or {}).get("audio") or []:
        if clip["id"] == clip_id:
            clip["start"] = round(new_start, 3)
    duration = 0.0
    for track in (project.get("timeline") or {}).get("tracks") or []:
        for clip in track.get("clips") or []:
            duration = max(duration, float(clip["start"]) + float(clip["duration"]))
    for clip in (project.get("timeline") or {}).get("audio") or []:
        duration = max(duration, float(clip["start"]) + float(clip.get("duration") or 0))
    project["timeline"]["duration"] = round(duration + 0.4, 3)
    return project
