from pathlib import Path

from studio import __version__
from studio.project import load_project, new_project, save_project


def test_backend_version():
    assert __version__ == "1.1.0"


def test_save_and_load_roundtrip(tmp_path: Path):
    project = new_project("Roundtrip")
    path = tmp_path / "show.json"
    save_project(project, path)
    loaded = load_project(path)
    assert loaded["name"] == "Roundtrip"
    assert loaded["script"] == project["script"]
    assert loaded["cast"][0]["characterId"] == "mira"
