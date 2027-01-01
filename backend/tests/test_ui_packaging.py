from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from studio.paths import ui_dist_dir

ROOT = Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _get(url: str) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def _serve(env: dict[str, str], port: int) -> subprocess.Popen[str]:
    proc = subprocess.Popen(
        [sys.executable, "-m", "studio", "serve", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    deadline = time.time() + 20
    while time.time() < deadline:
        if proc.poll() is not None:
            output = proc.stdout.read() if proc.stdout else ""
            raise RuntimeError(f"backend exited early:\n{output}")
        try:
            status, _ = _get(f"http://127.0.0.1:{port}/api/health")
            if status == 200:
                return proc
        except OSError:
            time.sleep(0.1)
    proc.kill()
    raise TimeoutError("backend did not start")


def test_ui_dist_dir_finds_built_ui(monkeypatch) -> None:
    dist = ROOT / "dist"
    if not (dist / "index.html").is_file():
        return
    monkeypatch.setenv("INKCAST_ROOT", str(ROOT))
    found = ui_dist_dir()
    assert found is not None
    assert (found / "index.html").is_file()


def test_packaged_layout_serves_ui(tmp_path: Path) -> None:
    source_dist = ROOT / "dist"
    if not (source_dist / "index.html").is_file():
        raise AssertionError("Build the UI with npm run build:ui before running packaging tests")

    resources = tmp_path / "resources"
    (resources / "backend").mkdir(parents=True)
    (resources / "assets").mkdir()
    target_dist = resources / "dist"
    target_dist.mkdir()
    (target_dist / "index.html").write_text((source_dist / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    static_src = source_dist / "static"
    static_dst = target_dist / "static"
    static_dst.mkdir()
    for item in static_src.iterdir():
        (static_dst / item.name).write_bytes(item.read_bytes())

    port = _free_port()
    env = os.environ.copy()
    env["INKCAST_ROOT"] = str(resources)
    env["INKCAST_DATA"] = str(tmp_path / "data")
    env["INKCAST_VENDOR"] = str(tmp_path / "vendor")
    env["PYTHONPATH"] = str(ROOT / "backend")
    proc = _serve(env, port)
    try:
        status, body = _get(f"http://127.0.0.1:{port}/")
        assert status == 200
        assert "InkCast Studio" in body
        health_status, health_body = _get(f"http://127.0.0.1:{port}/api/health")
        assert health_status == 200
        assert json.loads(health_body)["ui"] is True
    finally:
        proc.kill()
        proc.wait(timeout=5)


def test_missing_ui_returns_clear_error(tmp_path: Path) -> None:
    resources = tmp_path / "resources"
    (resources / "backend").mkdir(parents=True)
    (resources / "assets").mkdir()
    port = _free_port()
    env = os.environ.copy()
    env["INKCAST_ROOT"] = str(resources)
    env["INKCAST_DATA"] = str(tmp_path / "data")
    env["INKCAST_VENDOR"] = str(tmp_path / "vendor")
    env["INKCAST_UI"] = str(tmp_path / "missing-dist")
    env["PYTHONPATH"] = str(ROOT / "backend")
    proc = _serve(env, port)
    try:
        status, body = _get(f"http://127.0.0.1:{port}/")
        assert status == 503
        assert "could not load its interface" in body
        assert "app.asar" in body
        health_status, health_body = _get(f"http://127.0.0.1:{port}/api/health")
        assert health_status == 200
        assert json.loads(health_body)["ui"] is False
    finally:
        proc.kill()
        proc.wait(timeout=5)
