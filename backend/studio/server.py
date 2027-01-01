from __future__ import annotations

import threading
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request
from pydantic import BaseModel

from .builder import builder_catalog, duplicate_character, preview_layers, save_built_character
from .characters import (
    import_character,
    list_audio,
    list_backgrounds,
    list_characters,
    list_props,
    list_templates,
    save_character_meta,
)
from .media import import_image
from .export import default_export_path, export_audio, export_frames, export_mp4, write_srt
from .paths import app_root, assets_dir, cache_dir, data_dir, ui_dist_dir
from .pipeline import generate_timeline, retime_clip
from .project import (
    load_app_settings,
    load_project,
    load_session,
    new_project,
    recovery_status,
    save_app_settings,
    save_project,
    write_session,
)
from .render import render_frame
from .script_parser import parse_scenes, parse_script
from .setup_manager import check_status, run_setup
from .tools import ensure_tool_path
from .tts import list_engine_status

ensure_tool_path()

app = FastAPI(title="InkCast Studio", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOBS: dict[str, dict[str, Any]] = {}
_session = load_session()
STATE: dict[str, Any] = {
    "project": (_session or {}).get("project") or new_project(),
    "dirty": bool((_session or {}).get("dirty")),
}


class ScriptBody(BaseModel):
    script: str


class ProjectBody(BaseModel):
    project: dict[str, Any]
    path: str | None = None


class GenerateBody(BaseModel):
    project: dict[str, Any] | None = None


class RetimeBody(BaseModel):
    clipId: str
    start: float
    project: dict[str, Any] | None = None


class ExportBody(BaseModel):
    project: dict[str, Any] | None = None
    format: str = "mp4"
    width: int | None = None
    height: int | None = None
    fps: int | None = None
    path: str | None = None


class ImportBody(BaseModel):
    sourceDir: str
    characterId: str
    name: str


class CharacterUpdate(BaseModel):
    name: str | None = None
    defaultVoice: str | None = None
    visemeMap: dict[str, str] | None = None


class BuilderPreviewBody(BaseModel):
    recipe: dict[str, Any] | None = None


class BuilderSaveBody(BaseModel):
    recipe: dict[str, Any]
    name: str
    characterId: str | None = None
    layers: dict[str, str] | None = None


class DuplicateBody(BaseModel):
    characterId: str
    newId: str
    name: str


class MediaImportBody(BaseModel):
    kind: str
    filename: str
    dataBase64: str
    name: str | None = None
    projectId: str | None = None


class SetupBody(BaseModel):
    includeXtts: bool = False


class SettingsBody(BaseModel):
    defaultEngine: str | None = None
    sampleRate: int | None = None
    burnSubtitles: bool | None = None
    exportSrt: bool | None = None
    autosaveSeconds: int | None = None
    githubToken: str | None = None


class TemplateBody(BaseModel):
    templateId: str


def _project(payload: dict[str, Any] | None) -> dict[str, Any]:
    if payload:
        STATE["project"] = payload
        STATE["dirty"] = True
        write_session(payload, dirty=True)
    return STATE["project"]


MISSING_UI_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>InkCast Studio UI missing</title>
  <style>
    body { margin: 0; font-family: Segoe UI, sans-serif; background: #12141a; color: #e8ecf4; }
    main { max-width: 720px; padding: 48px 32px; }
    h1 { margin-top: 0; }
    p, li { color: #c5d0e6; line-height: 1.5; }
    code { color: #3dd6c6; }
  </style>
</head>
<body>
  <main>
    <h1>InkCast Studio could not load its interface</h1>
    <p>The desktop UI files are missing from this install. Python cannot read the copy inside <code>app.asar</code>, so the packaged app must ship <code>resources/dist/index.html</code>.</p>
    <p>Reinstall InkCast Studio from a complete installer, or rebuild with <code>npm run dist:win</code> so <code>dist</code> is copied through extraResources.</p>
  </main>
</body>
</html>
"""


@app.get("/api/health")
def health() -> dict[str, Any]:
    ui = ui_dist_dir()
    return {"ok": True, "name": "InkCast Studio", "ui": ui is not None, "uiPath": str(ui) if ui else None}


@app.get("/api/setup/status")
def setup_status() -> dict[str, Any]:
    return check_status()


@app.post("/api/setup/run")
def setup_run(body: SetupBody) -> dict[str, Any]:
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"id": job_id, "status": "running", "message": "Starting setup", "progress": 0.0}

    def worker() -> None:
        def progress(message: str, value: float) -> None:
            JOBS[job_id].update({"message": message, "progress": value})

        try:
            status = run_setup(progress=progress, include_optional_xtts=body.includeXtts)
            JOBS[job_id].update({"status": "done", "progress": 1.0, "result": status, "message": "Setup complete"})
        except Exception as exc:  # noqa: BLE001
            JOBS[job_id].update({"status": "error", "message": str(exc)})

    threading.Thread(target=worker, daemon=True).start()
    return {"jobId": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str) -> dict[str, Any]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Unknown job")
    return job


@app.get("/api/library")
def library() -> dict[str, Any]:
    return {
        "characters": list_characters(),
        "backgrounds": list_backgrounds(),
        "props": list_props(),
        "audio": list_audio(),
        "templates": list_templates(),
        "engines": list_engine_status(),
    }


@app.get("/api/project")
def get_project() -> dict[str, Any]:
    return STATE["project"]


@app.get("/api/recovery")
def get_recovery() -> dict[str, Any]:
    status = recovery_status()
    session = load_session()
    if session and session.get("dirty"):
        status["project"] = session.get("project")
    return status


@app.post("/api/recovery/restore")
def restore_recovery() -> dict[str, Any]:
    session = load_session()
    if not session or not session.get("project"):
        raise HTTPException(404, "No recovery snapshot")
    STATE["project"] = session["project"]
    STATE["dirty"] = True
    return STATE["project"]


@app.post("/api/recovery/discard")
def discard_recovery() -> dict[str, Any]:
    STATE["dirty"] = False
    write_session(STATE["project"], dirty=False)
    return {"ok": True}


@app.post("/api/project/new")
def project_new() -> dict[str, Any]:
    STATE["project"] = new_project()
    STATE["dirty"] = False
    write_session(STATE["project"], dirty=False)
    return STATE["project"]


@app.post("/api/project/autosave")
def project_autosave(body: ProjectBody) -> dict[str, Any]:
    STATE["project"] = body.project
    STATE["dirty"] = True
    path = write_session(body.project, dirty=True)
    return {"path": str(path), "project": body.project}


@app.post("/api/project/save")
def project_save(body: ProjectBody) -> dict[str, Any]:
    STATE["project"] = body.project
    STATE["dirty"] = False
    path = save_project(body.project, Path(body.path) if body.path else None)
    return {"path": str(path), "project": body.project}


@app.post("/api/project/load")
def project_load(body: ProjectBody) -> dict[str, Any]:
    if not body.path:
        raise HTTPException(400, "path required")
    STATE["project"] = load_project(Path(body.path))
    STATE["dirty"] = False
    write_session(STATE["project"], dirty=False)
    return STATE["project"]


@app.post("/api/project/template")
def project_template(body: TemplateBody) -> dict[str, Any]:
    templates = {item["id"]: item for item in list_templates()}
    item = templates.get(body.templateId)
    if not item:
        raise HTTPException(404, "Unknown template")
    project = new_project(item.get("name") or "Template")
    project["script"] = item.get("script") or project["script"]
    STATE["project"] = project
    write_session(project, dirty=True)
    return project


@app.get("/api/settings")
def settings_get() -> dict[str, Any]:
    return load_app_settings()


@app.post("/api/settings")
def settings_set(body: SettingsBody) -> dict[str, Any]:
    saved = save_app_settings(body.model_dump(exclude_none=True))
    project = STATE["project"]
    project.setdefault("settings", {}).update(
        {
            "defaultEngine": saved.get("defaultEngine", "kokoro"),
            "sampleRate": saved.get("sampleRate", 24000),
            "burnSubtitles": saved.get("burnSubtitles", True),
            "exportSrt": saved.get("exportSrt", True),
        }
    )
    STATE["project"] = project
    return saved


@app.post("/api/script/parse")
def script_parse(body: ScriptBody) -> dict[str, Any]:
    scenes = parse_scenes(body.script)
    return {
        "scenes": [scene.to_dict() for scene in scenes],
        "errors": [err for scene in scenes for err in scene.errors],
        **parse_script(body.script).to_dict(),
    }


@app.post("/api/generate")
def generate(body: GenerateBody) -> dict[str, Any]:
    project = _project(body.project)
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"id": job_id, "status": "running", "message": "Generating", "progress": 0.0}

    def worker() -> None:
        def progress(message: str, value: float) -> None:
            JOBS[job_id].update({"message": message, "progress": value})

        try:
            updated = generate_timeline(project, progress=progress)
            STATE["project"] = updated
            write_session(updated, dirty=True)
            JOBS[job_id].update({"status": "done", "progress": 1.0, "result": updated, "message": "Voices ready"})
        except Exception as exc:  # noqa: BLE001
            JOBS[job_id].update({"status": "error", "message": str(exc)})

    threading.Thread(target=worker, daemon=True).start()
    return {"jobId": job_id}


@app.post("/api/timeline/retime")
def timeline_retime(body: RetimeBody) -> dict[str, Any]:
    project = _project(body.project)
    STATE["project"] = retime_clip(project, body.clipId, body.start)
    write_session(STATE["project"], dirty=True)
    return STATE["project"]


@app.post("/api/export")
def export_media(body: ExportBody) -> dict[str, Any]:
    project = _project(body.project)
    if body.width:
        project["width"] = body.width
    if body.height:
        project["height"] = body.height
    if body.fps:
        project["fps"] = body.fps
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"id": job_id, "status": "running", "message": "Exporting", "progress": 0.0}

    def worker() -> None:
        def progress(message: str, value: float) -> None:
            JOBS[job_id].update({"message": message, "progress": value})

        try:
            fmt = body.format.lower()
            extra: dict[str, Any] = {}
            if fmt == "mp4":
                dest = Path(body.path) if body.path else default_export_path(project, ".mp4")
                export_mp4(project, dest, progress=progress)
                extra["srt"] = str(dest.with_suffix(".srt")) if dest.with_suffix(".srt").exists() else None
            elif fmt in {"wav", "mp3"}:
                dest = Path(body.path) if body.path else default_export_path(project, f".{fmt}")
                progress("Mixing audio", 0.3)
                export_audio(project, dest, fmt=fmt)
                progress("Done", 1.0)
            elif fmt in {"png", "frames"}:
                dest = Path(body.path) if body.path else default_export_path(project, "_frames")
                export_frames(project, dest, progress=progress)
            elif fmt == "srt":
                dest = Path(body.path) if body.path else default_export_path(project, ".srt")
                write_srt(project, dest)
            else:
                raise ValueError(f"Unknown format {fmt}")
            JOBS[job_id].update(
                {"status": "done", "progress": 1.0, "result": {"path": str(dest), **extra}, "message": "Export complete"}
            )
        except Exception as exc:  # noqa: BLE001
            JOBS[job_id].update({"status": "error", "message": str(exc)})

    threading.Thread(target=worker, daemon=True).start()
    return {"jobId": job_id}


@app.get("/api/preview")
def preview_frame(t: float = 0.0) -> FileResponse:
    image = render_frame(STATE["project"], t)
    path = cache_dir() / "preview.jpg"
    image.save(path, "JPEG", quality=86)
    return FileResponse(path, media_type="image/jpeg")


@app.post("/api/characters/import")
def characters_import(body: ImportBody) -> dict[str, Any]:
    meta = import_character(Path(body.sourceDir), body.characterId, body.name)
    return meta


@app.post("/api/characters/duplicate")
def characters_duplicate(body: DuplicateBody) -> dict[str, Any]:
    try:
        return duplicate_character(body.characterId, body.newId, body.name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@app.post("/api/characters/{character_id}")
def characters_update(character_id: str, body: CharacterUpdate) -> dict[str, Any]:
    return save_character_meta(character_id, body.model_dump(exclude_none=True))


@app.get("/api/builder/catalog")
def builder_options() -> dict[str, Any]:
    return builder_catalog()


@app.post("/api/builder/preview")
def builder_preview(body: BuilderPreviewBody) -> dict[str, Any]:
    return {"layers": preview_layers(body.recipe), "recipe": body.recipe or {}}


@app.post("/api/builder/save")
def builder_save(body: BuilderSaveBody) -> dict[str, Any]:
    try:
        return save_built_character(body.recipe, body.name, body.characterId, body.layers)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/media/import")
def media_import(body: MediaImportBody) -> dict[str, Any]:
    try:
        return import_image(body.kind, body.filename, body.dataBase64, body.name, body.projectId)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/file")
def get_file(path: str) -> FileResponse:
    target = Path(path).resolve()
    allowed = [assets_dir().resolve(), data_dir().resolve(), cache_dir().resolve(), app_root().resolve()]
    if not any(str(target).startswith(str(root)) for root in allowed):
        raise HTTPException(403, "Path not allowed")
    if not target.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(target)


assets = assets_dir()
if assets.exists():
    app.mount("/library", StaticFiles(directory=str(assets)), name="library")

ui_dist = ui_dist_dir()
if ui_dist is not None:
    app.mount("/", StaticFiles(directory=str(ui_dist), html=True), name="ui")
else:

    @app.get("/")
    def missing_ui() -> HTMLResponse:
        return HTMLResponse(MISSING_UI_HTML, status_code=503)

    @app.exception_handler(404)
    async def missing_ui_or_api(request: Request, exc: HTTPException) -> HTMLResponse | JSONResponse:
        path = request.url.path
        if path.startswith("/api") or path.startswith("/library"):
            detail = exc.detail if isinstance(exc, HTTPException) else "Not Found"
            return JSONResponse({"detail": detail}, status_code=404)
        return HTMLResponse(MISSING_UI_HTML, status_code=503)
