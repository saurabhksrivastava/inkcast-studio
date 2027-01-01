from studio.pipeline import generate_timeline
from studio.project import new_project
from studio.render import render_frame
from studio.stage import character_transform_at, prop_transform_at


def _project_with_layout() -> dict:
    project = new_project("Stage")
    project["width"] = 640
    project["height"] = 360
    project["stageLayouts"] = [
        {
            "characters": {
                "mira": {"x": 0.14, "y": 0.92, "scale": 1.1, "flip": True, "z": 20},
                "jonah": {"x": 0.82, "y": 0.96, "scale": 1.0, "flip": False, "z": 12},
            },
            "props": {"bench": {"x": 0.4, "y": 0.7, "scale": 0.5, "flip": False, "z": 2}},
        }
    ]
    return project


def test_character_and_prop_transforms_use_scene_layout():
    project = _project_with_layout()
    mira = character_transform_at(project, project["cast"][0], 0.0)
    jonah = character_transform_at(project, project["cast"][1], 0.0)
    bench = prop_transform_at(project, {"id": "bench", "position": "left"}, 0.0)
    assert mira["x"] == 0.14
    assert mira["flip"] is True
    assert mira["z"] == 20
    assert jonah["x"] == 0.82
    assert bench["x"] == 0.4
    assert bench["scale"] == 0.5


def test_line_keyframes_interpolate_between_positions():
    project = _project_with_layout()
    project["timeline"] = {
        "duration": 4.0,
        "scenes": [{"id": "scene-1", "start": 0.0, "end": 4.0, "background": "park", "camera": {}, "props": []}],
        "tracks": [
            {
                "id": "mira",
                "characterId": "mira",
                "name": "MIRA",
                "position": "left",
                "clips": [
                    {
                        "id": "line-a",
                        "lineId": "line-001",
                        "start": 2.0,
                        "duration": 1.0,
                        "stage": {"x": 0.74, "y": 0.9, "scale": 1.0, "flip": False, "z": 20},
                    }
                ],
            }
        ],
    }
    start = character_transform_at(project, project["cast"][0], 0.0)
    mid = character_transform_at(project, project["cast"][0], 1.0)
    end = character_transform_at(project, project["cast"][0], 2.0)
    assert start["x"] == 0.14
    assert end["x"] == 0.74
    assert start["x"] < mid["x"] < end["x"]


def test_render_frame_honors_custom_character_x():
    left = _project_with_layout()
    right = _project_with_layout()
    right["stageLayouts"][0]["characters"]["mira"]["x"] = 0.86
    right["stageLayouts"][0]["characters"]["jonah"]["x"] = 0.9
    left_frame = render_frame(left, 0.0)
    right_frame = render_frame(right, 0.0)
    assert left_frame.size == (640, 360)
    left_pixels = left_frame.crop((20, 80, 160, 320)).tobytes()
    right_pixels = right_frame.crop((20, 80, 160, 320)).tobytes()
    assert left_pixels != right_pixels


def test_generate_timeline_preserves_stage_layout_and_keyframes():
    project = _project_with_layout()
    project["settings"]["defaultEngine"] = "espeak"
    for member in project["cast"]:
        member["engine"] = "espeak"
        member["voice"] = "en-us"
    project["script"] = "MIRA [happy]: Hello there.\nJONAH: Hi.\n"
    first = generate_timeline(project)
    line_id = first["timeline"]["tracks"][0]["clips"][0]["lineId"]
    first["timeline"]["tracks"][0]["clips"][0]["stage"] = {
        "x": 0.61,
        "y": 0.93,
        "scale": 1.0,
        "flip": False,
        "z": 18,
    }
    first["stageLayouts"][0]["characters"]["mira"]["x"] = 0.33
    second = generate_timeline(first)
    assert second["stageLayouts"][0]["characters"]["mira"]["x"] == 0.33
    restored = next(
        clip for track in second["timeline"]["tracks"] for clip in track["clips"] if clip["lineId"] == line_id
    )
    assert restored["stage"]["x"] == 0.61
