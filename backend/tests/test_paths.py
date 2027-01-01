from __future__ import annotations

from pathlib import Path

from studio.paths import data_dir, vendor_dir


def test_vendor_and_data_dirs_honor_env(tmp_path: Path, monkeypatch) -> None:
    data = tmp_path / "user-data"
    vendor = tmp_path / "user-vendor"
    monkeypatch.setenv("INKCAST_DATA", str(data))
    monkeypatch.setenv("INKCAST_VENDOR", str(vendor))
    assert data_dir() == data.resolve()
    assert vendor_dir() == vendor.resolve()
    assert data.is_dir()
    assert vendor.is_dir()
