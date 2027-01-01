"""Parse InkCast scenario scripts into structured lines.

Markup:
  # comment or scene title after '# Scene:'
  @bg park
  @camera zoom 1.1 pan 40 -10
  @fps 24
  MAYA [happy] [wave] [enter left]: Hello there! {pause 0.4}
  JONAH [voice:am_michael] [speed:1.1] [pitch:0.95]: Hi Maya.
  NARRATOR: They sat on the bench.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any


LINE_RE = re.compile(
    r"^(?P<speaker>[A-Za-z][A-Za-z0-9_\- ]{0,40})\s*(?P<tags>(?:\[[^\]]+\]\s*)*)\s*:\s*(?P<text>.+)$"
)
TAG_RE = re.compile(r"\[([^\]]+)\]")
PAUSE_RE = re.compile(r"\{pause\s+([0-9]*\.?[0-9]+)\}", re.IGNORECASE)
INLINE_ACTION_RE = re.compile(r"\{(wave|point|think|shrug|nod|enter|exit)(?::([^}]+))?\}", re.IGNORECASE)

EMOTIONS = {"neutral", "happy", "angry", "sad", "surprised"}
ACTIONS = {"idle", "wave", "point", "think", "shrug", "nod", "enter", "exit", "walk"}
POSITIONS = {"left", "center", "right", "offleft", "offright"}


@dataclass
class ScriptLine:
    id: str
    speaker: str
    text: str
    spoken_text: str
    emotion: str = "neutral"
    action: str = "idle"
    gesture: str = "idle"
    action_arg: str | None = None
    voice: str | None = None
    engine: str | None = None
    speed: float = 1.0
    pitch: float = 1.0
    pause_before: float = 0.0
    pause_after: float = 0.18
    enter: str | None = None
    exit: str | None = None
    position: str | None = None
    raw: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SceneDirective:
    background: str | None = None
    camera_zoom: float = 1.0
    camera_pan_x: float = 0.0
    camera_pan_y: float = 0.0
    fps: int | None = None
    title: str | None = None
    music: str | None = None
    music_volume: float = 0.22
    sfx: list[dict[str, Any]] = field(default_factory=list)
    props: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ParsedScript:
    directives: SceneDirective = field(default_factory=SceneDirective)
    lines: list[ScriptLine] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "directives": asdict(self.directives),
            "lines": [line.to_dict() for line in self.lines],
            "errors": self.errors,
        }


def _strip_pauses(text: str) -> tuple[str, float]:
    extra = 0.0

    def repl(match: re.Match[str]) -> str:
        nonlocal extra
        extra += float(match.group(1))
        return " "

    cleaned = PAUSE_RE.sub(repl, text)
    cleaned = INLINE_ACTION_RE.sub(" ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned, extra


def _apply_tag(line: ScriptLine, tag: str) -> None:
    raw = tag.strip()
    lower = raw.lower()
    if lower in EMOTIONS:
        line.emotion = lower
        return
    if lower in {"wave", "point", "think", "shrug", "nod", "idle"}:
        line.gesture = lower
        line.action = lower
        return
    if lower.startswith("walk"):
        parts = lower.split()
        line.action = "walk"
        if len(parts) > 1 and parts[1] in POSITIONS:
            line.position = parts[1]
        return
    if lower in ACTIONS:
        line.action = lower
        return
    if lower.startswith("enter"):
        parts = lower.split()
        line.enter = parts[1] if len(parts) > 1 and parts[1] in POSITIONS else "left"
        if line.action == "idle":
            line.action = "enter"
        return
    if lower.startswith("exit"):
        parts = lower.split()
        line.exit = parts[1] if len(parts) > 1 and parts[1] in POSITIONS else "right"
        if line.action == "idle":
            line.action = "exit"
        return
    if lower in POSITIONS or lower.startswith("pos:"):
        line.position = lower.split(":", 1)[-1]
        return
    if ":" in raw:
        key, value = raw.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        if key == "voice":
            line.voice = value
        elif key == "engine":
            line.engine = value.lower()
        elif key == "speed":
            line.speed = max(0.5, min(2.0, float(value)))
        elif key == "pitch":
            line.pitch = max(0.5, min(2.0, float(value)))
        elif key == "pause":
            line.pause_after = max(0.0, float(value))
        elif key == "pause_before":
            line.pause_before = max(0.0, float(value))
        elif key == "emotion" and value.lower() in EMOTIONS:
            line.emotion = value.lower()
        elif key == "action":
            line.action = value.lower()
        elif key == "pos":
            line.position = value.lower()
        return
    if lower.startswith("pause"):
        bits = lower.split()
        if len(bits) == 2:
            line.pause_after = max(0.0, float(bits[1]))


def parse_script(source: str) -> ParsedScript:
    parsed = ParsedScript()
    line_no = 0
    for raw in source.splitlines():
        line_no += 1
        text = raw.strip()
        if not text:
            continue
        if text.startswith("#"):
            title = text.lstrip("#").strip()
            if title.lower().startswith("scene:"):
                parsed.directives.title = title.split(":", 1)[1].strip()
            elif not parsed.directives.title:
                parsed.directives.title = title
            continue
        if text.startswith("@"):
            parts = text[1:].split()
            if not parts:
                continue
            cmd = parts[0].lower()
            try:
                if cmd == "bg" and len(parts) >= 2:
                    parsed.directives.background = parts[1]
                elif cmd == "camera":
                    i = 1
                    while i < len(parts):
                        if parts[i] == "zoom" and i + 1 < len(parts):
                            parsed.directives.camera_zoom = float(parts[i + 1])
                            i += 2
                        elif parts[i] == "pan" and i + 2 < len(parts):
                            parsed.directives.camera_pan_x = float(parts[i + 1])
                            parsed.directives.camera_pan_y = float(parts[i + 2])
                            i += 3
                        else:
                            i += 1
                elif cmd == "fps" and len(parts) >= 2:
                    parsed.directives.fps = int(parts[1])
                elif cmd == "music" and len(parts) >= 2:
                    parsed.directives.music = parts[1]
                    if len(parts) >= 3:
                        parsed.directives.music_volume = max(0.0, min(1.0, float(parts[2])))
                elif cmd == "sfx" and len(parts) >= 2:
                    item = {"id": parts[1], "start": 0.0, "volume": 0.7}
                    if len(parts) >= 3:
                        item["start"] = float(parts[2])
                    if len(parts) >= 4:
                        item["volume"] = max(0.0, min(1.0, float(parts[3])))
                    parsed.directives.sfx.append(item)
                elif cmd == "prop" and len(parts) >= 2:
                    parsed.directives.props.append(
                        {"id": parts[1], "position": parts[2] if len(parts) >= 3 else "center"}
                    )
                else:
                    parsed.errors.append(f"Line {line_no}: unknown directive {text}")
            except ValueError:
                parsed.errors.append(f"Line {line_no}: invalid directive values")
            continue

        match = LINE_RE.match(text)
        if not match:
            parsed.errors.append(f"Line {line_no}: expected SPEAKER: dialogue")
            continue

        spoken, inline_pause = _strip_pauses(match.group("text"))
        item = ScriptLine(
            id=f"line-{len(parsed.lines) + 1:03d}",
            speaker=match.group("speaker").strip(),
            text=match.group("text").strip(),
            spoken_text=spoken,
            pause_after=0.18 + inline_pause,
            raw=raw,
        )
        for tag in TAG_RE.findall(match.group("tags") or ""):
            try:
                _apply_tag(item, tag)
            except ValueError:
                parsed.errors.append(f"Line {line_no}: invalid tag [{tag}]")
        if not item.spoken_text and item.action not in {"enter", "exit"}:
            parsed.errors.append(f"Line {line_no}: empty dialogue")
        parsed.lines.append(item)
    return parsed


def split_scene_scripts(source: str) -> list[str]:
    chunks: list[list[str]] = []
    current: list[str] = []
    for raw in source.splitlines():
        if raw.strip().lower().startswith("# scene:") and current:
            chunks.append(current)
            current = [raw]
        else:
            current.append(raw)
    if current:
        chunks.append(current)
    texts = ["\n".join(chunk).strip() for chunk in chunks if "\n".join(chunk).strip()]
    return texts or [source]


def parse_scenes(source: str) -> list[ParsedScript]:
    return [parse_script(chunk) for chunk in split_scene_scripts(source)]
