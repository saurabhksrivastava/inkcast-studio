from pathlib import Path

from studio.export import write_srt
from studio.project import load_app_settings, new_project, recovery_status, save_app_settings, write_session
from studio.script_parser import parse_scenes


def test_write_srt(tmp_path: Path):
    project = new_project("Subs")
    project["timeline"] = {
        "duration": 3.0,
        "tracks": [
            {
                "id": "mira",
                "name": "MIRA",
                "clips": [{"id": "c1", "start": 0.2, "duration": 1.1, "text": "Hello there."}],
            }
        ],
    }
    dest = tmp_path / "subs.srt"
    write_srt(project, dest)
    text = dest.read_text(encoding="utf-8")
    assert "Hello there." in text
    assert "00:00:00,200 --> 00:00:01,300" in text


def test_settings_and_recovery_roundtrip():
    saved = save_app_settings({"burnSubtitles": False, "autosaveSeconds": 5})
    assert saved["burnSubtitles"] is False
    loaded = load_app_settings()
    assert loaded["autosaveSeconds"] == 5
    project = new_project("Recover me")
    write_session(project, dirty=True)
    status = recovery_status()
    assert status["available"] is True
    assert status["name"] == "Recover me"
    save_app_settings({"burnSubtitles": True, "autosaveSeconds": 4})


def test_github_token_setting_roundtrip():
    saved = save_app_settings({"githubToken": "ghp_example_token"})
    assert saved["githubToken"] == "ghp_example_token"
    loaded = load_app_settings()
    assert loaded["githubToken"] == "ghp_example_token"
    cleared = save_app_settings({"githubToken": ""})
    assert cleared["githubToken"] == ""


def test_library_templates_exist():
    from studio.characters import list_audio, list_backgrounds, list_characters, list_props, list_templates

    assert len(list_characters()) >= 6
    assert len(list_backgrounds()) >= 20
    assert len(list_props()) >= 60
    audio = list_audio()
    assert audio["music"] and audio["sfx"]
    templates = list_templates()
    assert any(item["id"] == "three_scenes" for item in templates)
    scenes = parse_scenes(next(item["script"] for item in templates if item["id"] == "three_scenes"))
    assert len(scenes) == 3
