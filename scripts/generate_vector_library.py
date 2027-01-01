#!/usr/bin/env python3
"""Write original SVG libraries and rasterize them to PNG for the studio runtime."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from studio.vector_art import BACKGROUND_LIBRARY, PROP_LIBRARY, background_svg, prop_svg  # noqa: E402

try:
    import cairosvg
except ImportError as exc:  # pragma: no cover
    raise SystemExit("cairosvg is required to rasterize the vector library") from exc


def write_svg_png(svg: str, svg_path: Path, png_path: Path, width: int, height: int) -> None:
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(png_path), output_width=width, output_height=height)


def main() -> None:
    props_dir = ROOT / "assets" / "props"
    bg_dir = ROOT / "assets" / "backgrounds"
    svg_props = ROOT / "assets" / "svg" / "props"
    svg_bgs = ROOT / "assets" / "svg" / "backgrounds"
    props = []
    for prop_id, name, category in PROP_LIBRARY:
        write_svg_png(prop_svg(prop_id), svg_props / f"{prop_id}.svg", props_dir / f"{prop_id}.png", 256, 256)
        props.append({"id": prop_id, "name": name, "file": f"{prop_id}.png", "category": category})
    (props_dir / "props.json").write_text(
        json.dumps({"props": props, "license": "MIT", "origin": "original-vector"}, indent=2),
        encoding="utf-8",
    )
    backgrounds = []
    for bg_id, name in BACKGROUND_LIBRARY:
        write_svg_png(background_svg(bg_id), svg_bgs / f"{bg_id}.svg", bg_dir / f"{bg_id}.png", 1920, 1080)
        backgrounds.append({"id": bg_id, "name": name, "file": f"{bg_id}.png"})
    (bg_dir / "backgrounds.json").write_text(
        json.dumps({"backgrounds": backgrounds, "license": "MIT", "origin": "original-vector"}, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {len(props)} props and {len(backgrounds)} backgrounds")


if __name__ == "__main__":
    main()
