from __future__ import annotations

from pathlib import Path

from studio.tools import find_espeak


def test_find_espeak_uses_windows_program_files(tmp_path: Path, monkeypatch) -> None:
    install = tmp_path / "Program Files" / "eSpeak NG"
    install.mkdir(parents=True)
    binary = install / "espeak-ng.exe"
    binary.write_bytes(b"fake-espeak")

    monkeypatch.setattr("studio.tools.shutil.which", lambda _name: None)
    monkeypatch.setattr("studio.tools.vendor_dir", lambda: tmp_path / "vendor")
    monkeypatch.setattr("studio.tools.sys.platform", "win32")
    monkeypatch.setattr("studio.tools._windows_espeak_dirs", lambda: [install])

    found = find_espeak()
    assert found == str(binary)


def test_windows_espeak_dirs_include_standard_install_paths(monkeypatch) -> None:
    from studio.tools import _windows_espeak_dirs

    monkeypatch.setenv("ProgramFiles", r"C:\Program Files")
    monkeypatch.setenv("ProgramFiles(x86)", r"C:\Program Files (x86)")
    monkeypatch.setattr("studio.tools._espeak_registry_dirs", lambda: [Path(r"D:\Apps\eSpeak NG")])

    dirs = [str(path) for path in _windows_espeak_dirs()]
    assert r"C:\Program Files\eSpeak NG" in dirs
    assert r"C:\Program Files (x86)\eSpeak NG" in dirs
    assert r"D:\Apps\eSpeak NG" in dirs
