#!/usr/bin/env python3
"""Smoke-test a packaged InkCast Studio build.

The NSIS layout keeps the React UI in app.asar for Electron, but the Python
backend can only serve files from disk. This check fails if resources/dist is
missing or GET / does not return the studio UI.
"""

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

ROOT = Path(__file__).resolve().parents[1]
PACKAGED_ROOT = ROOT / "release" / "win-unpacked" / "resources"


def fail(message: str) -> None:
    raise SystemExit(message)


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def get(url: str) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def python_bin() -> str:
    venv_unix = ROOT / ".venv" / "bin" / "python"
    venv_win = ROOT / ".venv" / "Scripts" / "python.exe"
    if venv_win.exists():
        return str(venv_win)
    if venv_unix.exists():
        return str(venv_unix)
    return sys.executable


def assert_packaged_layout(resources: Path) -> Path:
    if not resources.is_dir():
        fail(f"Packaged resources were not found at {resources}. Build with npm run dist:win first.")
    ui_index = resources / "dist" / "index.html"
    if not ui_index.is_file():
        fail(
            f"Packaged UI is missing at {ui_index}. "
            "dist must be copied through extraResources; Python cannot read app.asar."
        )
    static_dir = resources / "dist" / "static"
    if not static_dir.is_dir() or not any(static_dir.iterdir()):
        fail(f"Packaged UI assets are missing under {static_dir}.")
    backend = resources / "backend" / "studio" / "server.py"
    if not backend.is_file():
        fail(f"Packaged backend is missing at {backend}.")
    asar = resources / "app.asar"
    if not asar.is_file():
        fail(f"Electron asar is missing at {asar}.")
    return ui_index


def smoke_backend(resources: Path) -> None:
    port = free_port()
    env = os.environ.copy()
    env["INKCAST_ROOT"] = str(resources)
    env["INKCAST_DATA"] = str(ROOT / "data" / "smoke-packaged")
    env["INKCAST_VENDOR"] = str(ROOT / "data" / "smoke-packaged" / "vendor")
    env["PYTHONPATH"] = str(resources / "backend")
    proc = subprocess.Popen(
        [python_bin(), "-m", "studio", "serve", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(resources),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        deadline = time.time() + 25
        health_body = ""
        while time.time() < deadline:
            if proc.poll() is not None:
                output = proc.stdout.read() if proc.stdout else ""
                fail(f"Packaged backend exited before becoming healthy:\n{output}")
            try:
                status, health_body = get(f"http://127.0.0.1:{port}/api/health")
                if status == 200:
                    break
            except OSError:
                time.sleep(0.15)
        else:
            fail("Packaged backend did not start.")

        health = json.loads(health_body)
        if not health.get("ui"):
            fail(f"Packaged backend started without a UI: {health}")

        status, body = get(f"http://127.0.0.1:{port}/")
        if status != 200:
            fail(f"GET / returned {status} for the packaged UI:\n{body[:500]}")
        if "InkCast Studio" not in body or 'id="root"' not in body:
            fail("GET / did not return the InkCast Studio interface.")
        if "could not load its interface" in body:
            fail("GET / returned the missing-UI error page.")

        index_html = (resources / "dist" / "index.html").read_text(encoding="utf-8")
        for marker in ("./static/",):
            if marker not in index_html:
                fail("Packaged index.html does not reference ./static assets.")
        static_dir = resources / "dist" / "static"
        asset = next(static_dir.glob("*.js"), None) or next(static_dir.iterdir())
        asset_status, _ = get(f"http://127.0.0.1:{port}/static/{asset.name}")
        if asset_status != 200:
            fail(f"GET /static/{asset.name} returned {asset_status}.")
        print(f"Packaged smoke test passed on port {port}: {resources}")
    finally:
        proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()


def main() -> int:
    resources = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PACKAGED_ROOT
    assert_packaged_layout(resources)
    smoke_backend(resources)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
