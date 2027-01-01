from pathlib import Path

from studio.export import export_audio, export_mp4
from studio.pipeline import generate_timeline
from studio.project import new_project
from studio.render import render_frame


def _tiny_project() -> dict:
    project = new_project("Tiny")
    project["width"] = 640
    project["height"] = 360
    project["fps"] = 8
    project["settings"]["defaultEngine"] = "espeak"
    project["script"] = """
# Scene: Park
@bg park
@music park_theme 0.15
@prop bench left
MIRA [happy] [enter left]: Hello Jonah.
JONAH [wave] [enter right]: Hello Mira.

# Scene: Cafe
@bg cafe
LILA [happy] [enter center]: Cocoa is ready.
"""
    project["cast"].append(
        {
            "id": "lila",
            "characterId": "lila",
            "name": "LILA",
            "voice": "en-us",
            "engine": "espeak",
            "position": "center",
            "scale": 1.0,
        }
    )
    for member in project["cast"]:
        member["engine"] = "espeak"
        member["voice"] = "en-us"
    return project


def test_render_frame_after_generate():
    project = generate_timeline(_tiny_project())
    assert project["timeline"]["duration"] > 0.5
    assert len(project["timeline"]["tracks"]) >= 2
    assert len(project["timeline"]["scenes"]) == 2
    assert project["timeline"]["audio"]
    frame = render_frame(project, 0.6)
    assert frame.size == (640, 360)
    from studio.render import _character_state

    tracks = {track["name"]: track for track in project["timeline"]["tracks"]}
    later = project["timeline"]["scenes"][1]["start"] + 0.4
    assert _character_state(tracks["MIRA"], 0.6)["visible"] is True
    assert _character_state(tracks["MIRA"], later)["visible"] is True
    assert _character_state(tracks["LILA"], later)["visible"] is True


def test_export_wav_and_mp4(tmp_path: Path):
    project = generate_timeline(_tiny_project())
    wav = tmp_path / "mix.wav"
    mp4 = tmp_path / "clip.mp4"
    export_audio(project, wav, fmt="wav")
    assert wav.exists() and wav.stat().st_size > 1000
    export_mp4(project, mp4, width=640, height=360, fps=8)
    assert mp4.exists() and mp4.stat().st_size > 5000
