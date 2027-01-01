from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .export import export_audio, export_frames, export_mp4, write_srt
from .pipeline import generate_timeline
from .project import load_project, new_project, save_project
from .script_parser import parse_scenes
from .setup_manager import check_status, run_setup
from .tools import ensure_tool_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="inkcast", description="InkCast Studio backend")
    sub = parser.add_subparsers(dest="cmd", required=True)

    serve = sub.add_parser("serve", help="Run the local API server")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)

    sub.add_parser("status", help="Print setup status")
    setup = sub.add_parser("setup", help="Download local models and tools")
    setup.add_argument("--xtts", action="store_true")

    parse = sub.add_parser("parse", help="Parse a script file")
    parse.add_argument("script")

    gen = sub.add_parser("generate", help="Generate a voiced timeline from a project or script")
    gen.add_argument("--project")
    gen.add_argument("--script")
    gen.add_argument("--out", required=True)

    export = sub.add_parser("export", help="Export a generated project")
    export.add_argument("--project", required=True)
    export.add_argument("--out", required=True)
    export.add_argument("--format", default="mp4", choices=["mp4", "wav", "mp3", "frames", "srt"])
    export.add_argument("--width", type=int)
    export.add_argument("--height", type=int)
    export.add_argument("--fps", type=int)

    demo = sub.add_parser("demo", help="Build the sample multi-scene MP4")
    demo.add_argument("--out", required=True)
    demo.add_argument("--engine", default=None)
    demo.add_argument("--template", default="three_scenes")

    args = parser.parse_args(argv)
    ensure_tool_path()

    if args.cmd == "serve":
        import uvicorn

        uvicorn.run("studio.server:app", host=args.host, port=args.port, log_level="info")
        return 0
    if args.cmd == "status":
        print(json.dumps(check_status(), indent=2))
        return 0
    if args.cmd == "setup":
        def progress(message: str, value: float) -> None:
            print(f"[{value:5.1%}] {message}", flush=True)

        print(json.dumps(run_setup(progress=progress, include_optional_xtts=args.xtts), indent=2))
        return 0
    if args.cmd == "parse":
        text = Path(args.script).read_text(encoding="utf-8")
        print(json.dumps([scene.to_dict() for scene in parse_scenes(text)], indent=2))
        return 0
    if args.cmd == "generate":
        if args.project:
            project = load_project(Path(args.project))
        else:
            project = new_project()
            if args.script:
                project["script"] = Path(args.script).read_text(encoding="utf-8")
        generate_timeline(project)
        save_project(project, Path(args.out))
        print(args.out)
        return 0
    if args.cmd == "export":
        project = load_project(Path(args.project))
        if args.width:
            project["width"] = args.width
        if args.height:
            project["height"] = args.height
        if args.fps:
            project["fps"] = args.fps
        dest = Path(args.out)
        if args.format == "mp4":
            export_mp4(project, dest)
        elif args.format in {"wav", "mp3"}:
            export_audio(project, dest, fmt=args.format)
        elif args.format == "srt":
            write_srt(project, dest)
        else:
            export_frames(project, dest)
        print(dest)
        return 0
    if args.cmd == "demo":
        from .characters import list_templates

        templates = {item["id"]: item for item in list_templates()}
        chosen = templates.get(args.template) or templates.get("three_scenes")
        project = new_project(chosen["name"] if chosen else "Park Hello")
        if chosen and chosen.get("script"):
            project["script"] = chosen["script"]
            project["cast"] = [
                {
                    "id": "mira",
                    "characterId": "mira",
                    "name": "MIRA",
                    "voice": "af_heart",
                    "engine": "kokoro",
                    "position": "left",
                    "scale": 1.0,
                },
                {
                    "id": "jonah",
                    "characterId": "jonah",
                    "name": "JONAH",
                    "voice": "am_michael",
                    "engine": "kokoro",
                    "position": "right",
                    "scale": 1.0,
                },
                {
                    "id": "lila",
                    "characterId": "lila",
                    "name": "LILA",
                    "voice": "af_sarah",
                    "engine": "kokoro",
                    "position": "center",
                    "scale": 1.0,
                },
            ]
        if args.engine:
            project["settings"]["defaultEngine"] = args.engine
            for member in project["cast"]:
                member["engine"] = args.engine
        generate_timeline(project)
        dest = Path(args.out)
        dest.parent.mkdir(parents=True, exist_ok=True)
        export_mp4(project, dest, width=1280, height=720, fps=24)
        save_project(project, dest.with_suffix(".json"))
        print(dest)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
