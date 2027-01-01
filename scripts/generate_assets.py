#!/usr/bin/env python3
"""Generate original layered cartoon characters and backgrounds for InkCast Studio.

All artwork is procedurally drawn for this project. No third-party or copyrighted art is used.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CHAR_DIR = ROOT / "assets" / "characters"
BG_DIR = ROOT / "assets" / "backgrounds"

W, H = 420, 720
VISEMES = ["X", "A", "B", "C", "D", "E", "F", "G", "H"]
EXPRESSIONS = ["neutral", "happy", "angry", "sad", "surprised"]
EYES = ["open", "half", "closed"]
ARMS = ["idle", "wave", "point", "think", "shrug"]

CHARACTERS = [
    {
        "id": "mira",
        "name": "Mira",
        "skin": (232, 184, 148),
        "skin_shadow": (206, 150, 116),
        "hair": (42, 28, 24),
        "hair_style": "curly",
        "shirt": (32, 148, 146),
        "shirt_dark": (22, 112, 112),
        "pants": (48, 58, 78),
        "eye": (46, 92, 78),
        "accent": (232, 96, 112),
        "blush": (232, 140, 140),
    },
    {
        "id": "jonah",
        "name": "Jonah",
        "skin": (244, 206, 176),
        "skin_shadow": (220, 172, 140),
        "hair": (92, 58, 36),
        "hair_style": "short",
        "shirt": (232, 122, 48),
        "shirt_dark": (196, 92, 28),
        "pants": (52, 62, 86),
        "eye": (70, 92, 140),
        "accent": (48, 92, 168),
        "blush": (232, 150, 140),
    },
    {
        "id": "asha",
        "name": "Asha",
        "skin": (166, 108, 74),
        "skin_shadow": (138, 84, 56),
        "hair": (22, 16, 18),
        "hair_style": "long",
        "shirt": (122, 72, 168),
        "shirt_dark": (92, 48, 132),
        "pants": (58, 42, 78),
        "eye": (62, 42, 32),
        "accent": (232, 188, 72),
        "blush": (196, 108, 108),
    },
    {
        "id": "kenji",
        "name": "Kenji",
        "skin": (236, 196, 158),
        "skin_shadow": (210, 164, 128),
        "hair": (18, 18, 22),
        "hair_style": "spiky",
        "shirt": (56, 148, 86),
        "shirt_dark": (36, 112, 64),
        "pants": (42, 48, 62),
        "eye": (48, 48, 56),
        "accent": (232, 196, 64),
        "blush": (224, 140, 128),
    },
    {
        "id": "pip",
        "name": "Pip",
        "skin": (214, 224, 232),
        "skin_shadow": (168, 184, 198),
        "hair": (72, 168, 214),
        "hair_style": "robot",
        "shirt": (64, 92, 128),
        "shirt_dark": (42, 64, 96),
        "pants": (48, 56, 72),
        "eye": (64, 220, 196),
        "accent": (255, 196, 72),
        "blush": (120, 180, 196),
        "robot": True,
    },
    {
        "id": "lila",
        "name": "Lila",
        "skin": (248, 214, 186),
        "skin_shadow": (224, 176, 146),
        "hair": (168, 72, 64),
        "hair_style": "bob",
        "shirt": (232, 92, 112),
        "shirt_dark": (188, 64, 86),
        "pants": (62, 54, 78),
        "eye": (92, 64, 120),
        "accent": (255, 214, 96),
        "blush": (236, 146, 146),
    },
]


def new_layer() -> Image.Image:
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def ellipse(draw: ImageDraw.ImageDraw, box, fill, outline=None, width=1):
    draw.ellipse(box, fill=fill, outline=outline, width=width)


def draw_body(ch: dict) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    # legs
    d.rounded_rectangle((148, 470, 196, 690), 18, fill=ch["pants"])
    d.rounded_rectangle((224, 470, 272, 690), 18, fill=ch["pants"])
    d.ellipse((140, 668, 204, 708), fill=(36, 36, 42))
    d.ellipse((216, 668, 280, 708), fill=(36, 36, 42))
    # torso
    d.rounded_rectangle((118, 292, 302, 500), 48, fill=ch["shirt"])
    d.polygon([(118, 340), (150, 292), (150, 500), (118, 470)], fill=ch["shirt_dark"])
    d.polygon([(302, 340), (270, 292), (270, 500), (302, 470)], fill=ch["shirt_dark"])
    # neck
    d.rounded_rectangle((186, 268, 234, 318), 12, fill=ch["skin"])
    # collar / accent
    d.pieslice((150, 286, 270, 360), 200, 340, fill=ch["accent"])
    if ch.get("robot"):
        d.rounded_rectangle((168, 360, 252, 430), 12, fill=(40, 52, 68))
        d.ellipse((196, 378, 224, 406), fill=ch["accent"])
        d.rectangle((176, 414, 244, 422), fill=ch["eye"])
    return img


def draw_head(ch: dict) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    style = ch["hair_style"]
    hair = ch["hair"]
    # hair back
    if style == "long":
        d.ellipse((108, 70, 312, 340), fill=hair)
        d.rounded_rectangle((112, 180, 168, 430), 28, fill=hair)
        d.rounded_rectangle((252, 180, 308, 430), 28, fill=hair)
    elif style == "curly":
        for cx, cy, r in [
            (150, 110, 48),
            (210, 78, 56),
            (270, 110, 48),
            (128, 170, 42),
            (292, 170, 42),
            (210, 96, 40),
        ]:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hair)
    elif style == "spiky":
        d.polygon(
            [
                (130, 170),
                (118, 70),
                (160, 120),
                (176, 48),
                (210, 118),
                (248, 42),
                (262, 120),
                (304, 68),
                (292, 176),
            ],
            fill=hair,
        )
    elif style == "robot":
        d.rounded_rectangle((128, 78, 292, 150), 20, fill=hair)
        d.rectangle((198, 48, 222, 86), fill=ch["accent"])
        d.ellipse((188, 28, 232, 62), fill=ch["eye"])
    elif style == "bob":
        d.ellipse((118, 78, 302, 250), fill=hair)
        d.rounded_rectangle((118, 150, 168, 280), 24, fill=hair)
        d.rounded_rectangle((252, 150, 302, 280), 24, fill=hair)
    else:
        d.ellipse((124, 78, 296, 230), fill=hair)

    # ears
    if not ch.get("robot"):
        d.ellipse((108, 168, 148, 222), fill=ch["skin"])
        d.ellipse((272, 168, 312, 222), fill=ch["skin"])
        d.ellipse((118, 180, 140, 210), fill=ch["skin_shadow"])
        d.ellipse((280, 180, 302, 210), fill=ch["skin_shadow"])

    # face
    if ch.get("robot"):
        d.rounded_rectangle((128, 108, 292, 292), 36, fill=ch["skin"], outline=ch["shirt_dark"], width=4)
        d.rounded_rectangle((148, 148, 272, 230), 18, fill=(36, 48, 62))
    else:
        d.ellipse((124, 108, 296, 300), fill=ch["skin"])
    # hair front / bangs
    if style == "short":
        d.pieslice((124, 86, 296, 230), 200, 340, fill=hair)
        d.polygon([(150, 140), (168, 108), (190, 148)], fill=hair)
    elif style == "long":
        d.pieslice((124, 86, 296, 220), 200, 340, fill=hair)
        d.polygon([(148, 150), (170, 112), (188, 156), (210, 118), (236, 156), (258, 118), (274, 150)], fill=hair)
    elif style == "curly":
        d.ellipse((140, 96, 200, 156), fill=hair)
        d.ellipse((220, 96, 280, 156), fill=hair)
        d.ellipse((176, 88, 244, 148), fill=hair)
    elif style == "spiky":
        d.polygon([(140, 150), (156, 112), (176, 150), (198, 108), (220, 150), (246, 112), (270, 150)], fill=hair)
    elif style == "robot":
        d.rectangle((148, 128, 272, 146), fill=hair)
    elif style == "bob":
        d.pieslice((124, 86, 296, 220), 200, 340, fill=hair)
        d.polygon([(150, 148), (176, 112), (198, 150), (222, 114), (248, 150), (270, 118)], fill=hair)

    # nose
    if not ch.get("robot"):
        d.polygon([(210, 196), (202, 222), (218, 222)], fill=ch["skin_shadow"])
        blush = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blush)
        bd.ellipse((150, 230, 186, 258), fill=(*ch["blush"], 160))
        bd.ellipse((234, 230, 270, 258), fill=(*ch["blush"], 160))
        img = Image.alpha_composite(img, blush)
    return img


def draw_eyes(ch: dict, state: str) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    left, right = (168, 188), (252, 188)
    if ch.get("robot"):
        left, right = (172, 188), (248, 188)
    for cx, cy in (left, right):
        if state == "closed":
            d.arc((cx - 18, cy - 8, cx + 18, cy + 12), 200, 340, fill=(40, 32, 32), width=4)
        elif state == "half":
            d.ellipse((cx - 16, cy - 8, cx + 16, cy + 12), fill=(255, 255, 255))
            d.chord((cx - 16, cy - 8, cx + 16, cy + 12), 180, 360, fill=ch["skin"] if not ch.get("robot") else (36, 48, 62))
            d.ellipse((cx - 7, cy - 2, cx + 7, cy + 12), fill=ch["eye"])
            d.ellipse((cx - 3, cy + 2, cx + 2, cy + 7), fill=(255, 255, 255))
        else:
            d.ellipse((cx - 18, cy - 16, cx + 18, cy + 16), fill=(255, 255, 255))
            d.ellipse((cx - 10, cy - 10, cx + 10, cy + 12), fill=ch["eye"])
            d.ellipse((cx - 4, cy - 6, cx + 3, cy + 1), fill=(255, 255, 255))
            if ch.get("robot"):
                d.ellipse((cx - 18, cy - 16, cx + 18, cy + 16), outline=ch["hair"], width=3)
    return img


def draw_brows(ch: dict, expression: str) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    color = (40, 28, 24) if not ch.get("robot") else ch["hair"]
    pairs = {
        "neutral": [((148, 158), (188, 154)), ((232, 154), (272, 158))],
        "happy": [((148, 162), (188, 150)), ((232, 150), (272, 162))],
        "angry": [((148, 150), (188, 164)), ((232, 164), (272, 150))],
        "sad": [((148, 164), (188, 152)), ((232, 152), (272, 164))],
        "surprised": [((148, 146), (188, 142)), ((232, 142), (272, 146))],
    }
    for (x1, y1), (x2, y2) in pairs[expression]:
        d.line((x1, y1, x2, y2), fill=color, width=6)
    return img


def draw_mouth(ch: dict, viseme: str) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    cx, cy = 210, 248
    lip = (168, 72, 84) if not ch.get("robot") else (40, 52, 68)
    inner = (92, 32, 42) if not ch.get("robot") else (20, 28, 38)
    teeth = (246, 246, 242)
    tongue = (196, 92, 104)

    if viseme == "X":  # rest
        d.arc((cx - 22, cy - 8, cx + 22, cy + 14), 20, 160, fill=lip, width=4)
    elif viseme == "A":  # closed lips PBM
        d.rounded_rectangle((cx - 20, cy - 4, cx + 20, cy + 8), 6, fill=lip)
    elif viseme == "B":  # slightly open
        d.ellipse((cx - 18, cy - 8, cx + 18, cy + 12), fill=lip)
        d.ellipse((cx - 12, cy - 3, cx + 12, cy + 8), fill=inner)
        d.rectangle((cx - 10, cy - 2, cx + 10, cy + 3), fill=teeth)
    elif viseme == "C":  # open EH
        d.ellipse((cx - 20, cy - 12, cx + 20, cy + 16), fill=lip)
        d.ellipse((cx - 14, cy - 6, cx + 14, cy + 12), fill=inner)
        d.rectangle((cx - 12, cy - 5, cx + 12, cy + 1), fill=teeth)
    elif viseme == "D":  # wide AA
        d.ellipse((cx - 22, cy - 16, cx + 22, cy + 22), fill=lip)
        d.ellipse((cx - 16, cy - 10, cx + 16, cy + 18), fill=inner)
        d.ellipse((cx - 10, cy + 4, cx + 10, cy + 16), fill=tongue)
        d.rectangle((cx - 13, cy - 9, cx + 13, cy - 3), fill=teeth)
    elif viseme == "E":  # rounded AO
        d.ellipse((cx - 16, cy - 14, cx + 16, cy + 18), fill=lip)
        d.ellipse((cx - 10, cy - 8, cx + 10, cy + 13), fill=inner)
    elif viseme == "F":  # puckered UW
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 14), fill=lip)
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 8), fill=inner)
    elif viseme == "G":  # FV teeth on lip
        d.ellipse((cx - 20, cy - 8, cx + 20, cy + 12), fill=lip)
        d.rectangle((cx - 14, cy - 6, cx + 14, cy + 2), fill=teeth)
        d.arc((cx - 16, cy + 1, cx + 16, cy + 12), 10, 170, fill=lip, width=4)
    elif viseme == "H":  # L tongue
        d.ellipse((cx - 20, cy - 10, cx + 20, cy + 16), fill=lip)
        d.ellipse((cx - 14, cy - 4, cx + 14, cy + 12), fill=inner)
        d.ellipse((cx - 8, cy - 2, cx + 8, cy + 14), fill=tongue)
        d.rectangle((cx - 12, cy - 4, cx + 12, cy + 1), fill=teeth)
    return img


def draw_arm(ch: dict, side: str, pose: str) -> Image.Image:
    img = new_layer()
    d = ImageDraw.Draw(img)
    skin = ch["skin"]
    shirt = ch["shirt"]
    if side == "left":
        shoulder = (128, 318)
        if pose == "idle":
            d.line((128, 318, 92, 430), fill=shirt, width=28)
            d.ellipse((70, 414, 114, 458), fill=skin)
        elif pose == "wave":
            d.line((128, 318, 78, 250), fill=shirt, width=28)
            d.ellipse((52, 214, 100, 262), fill=skin)
        elif pose == "point":
            d.line((128, 318, 70, 360), fill=shirt, width=28)
            d.ellipse((42, 338, 86, 382), fill=skin)
            d.rounded_rectangle((28, 350, 58, 366), 6, fill=skin)
        elif pose == "think":
            d.line((128, 318, 150, 270), fill=shirt, width=26)
            d.ellipse((136, 236, 180, 280), fill=skin)
        elif pose == "shrug":
            d.line((128, 318, 78, 300), fill=shirt, width=28)
            d.ellipse((48, 276, 92, 320), fill=skin)
    else:
        if pose == "idle":
            d.line((292, 318, 328, 430), fill=shirt, width=28)
            d.ellipse((306, 414, 350, 458), fill=skin)
        elif pose == "wave":
            d.line((292, 318, 342, 250), fill=shirt, width=28)
            d.ellipse((320, 214, 368, 262), fill=skin)
        elif pose == "point":
            d.line((292, 318, 350, 360), fill=shirt, width=28)
            d.ellipse((334, 338, 378, 382), fill=skin)
            d.rounded_rectangle((362, 350, 392, 366), 6, fill=skin)
        elif pose == "think":
            d.line((292, 318, 270, 270), fill=shirt, width=26)
            d.ellipse((240, 236, 284, 280), fill=skin)
        elif pose == "shrug":
            d.line((292, 318, 342, 300), fill=shirt, width=28)
            d.ellipse((328, 276, 372, 320), fill=skin)
    return img


def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")


def write_character(ch: dict) -> None:
    folder = CHAR_DIR / ch["id"]
    save(draw_body(ch), folder / "body.png")
    save(draw_head(ch), folder / "head.png")
    for state in EYES:
        save(draw_eyes(ch, state), folder / f"eyes_{state}.png")
    for expr in EXPRESSIONS:
        save(draw_brows(ch, expr), folder / f"brows_{expr}.png")
    for vis in VISEMES:
        save(draw_mouth(ch, vis), folder / f"mouth_{vis}.png")
    for pose in ARMS:
        save(draw_arm(ch, "left", pose), folder / f"arm_l_{pose}.png")
        save(draw_arm(ch, "right", pose), folder / f"arm_r_{pose}.png")

    # preview composite
    preview = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name in [
        "arm_l_idle",
        "arm_r_idle",
        "body",
        "head",
        "eyes_open",
        "brows_neutral",
        "mouth_X",
    ]:
        preview.alpha_composite(Image.open(folder / f"{name}.png"))
    save(preview, folder / "preview.png")

    meta = {
        "id": ch["id"],
        "name": ch["name"],
        "width": W,
        "height": H,
        "origin": "original-procedural",
        "license": "MIT",
        "layers": {
            "body": "body.png",
            "head": "head.png",
            "eyes": {s: f"eyes_{s}.png" for s in EYES},
            "brows": {e: f"brows_{e}.png" for e in EXPRESSIONS},
            "mouth": {v: f"mouth_{v}.png" for v in VISEMES},
            "arms": {
                "left": {p: f"arm_l_{p}.png" for p in ARMS},
                "right": {p: f"arm_r_{p}.png" for p in ARMS},
            },
        },
        "visemeMap": {v: v for v in VISEMES},
        "defaultVoice": {
            "mira": "af_heart",
            "jonah": "am_michael",
            "asha": "af_bella",
            "kenji": "am_adam",
            "pip": "am_echo",
            "lila": "af_sarah",
        }[ch["id"]],
        "anchor": {"x": 210, "y": 700},
    }
    (folder / "character.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def gradient(img: Image.Image, top, bottom) -> None:
    d = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(h):
        t = y / max(h - 1, 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line((0, y, w, y), fill=color)


def write_backgrounds() -> None:
    BG_DIR.mkdir(parents=True, exist_ok=True)
    specs = []

    # park
    park = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(park, (126, 196, 232), (186, 224, 168))
    d = ImageDraw.Draw(park)
    d.ellipse((1480, 80, 1680, 280), fill=(255, 226, 120))
    d.ellipse((200, 620, 1720, 1180), fill=(92, 168, 86))
    d.rectangle((0, 820, 1920, 1080), fill=(74, 140, 72))
    d.polygon([(0, 860), (420, 700), (780, 860)], fill=(64, 128, 68))
    d.rectangle((860, 640, 900, 860), fill=(110, 74, 42))
    d.ellipse((760, 500, 1000, 720), fill=(46, 122, 58))
    d.ellipse((1480, 700, 1580, 860), fill=(120, 78, 46))
    d.ellipse((1460, 640, 1600, 760), fill=(52, 130, 62))
    park.save(BG_DIR / "park.png")
    specs.append({"id": "park", "name": "Sunny Park", "file": "park.png"})

    # living room
    room = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(room, (214, 186, 154), (168, 132, 104))
    d = ImageDraw.Draw(room)
    d.rectangle((0, 760, 1920, 1080), fill=(122, 82, 58))
    d.rectangle((180, 180, 620, 520), fill=(168, 206, 222))
    d.rectangle((200, 200, 600, 500), fill=(120, 176, 204))
    d.rectangle((380, 200, 400, 500), fill=(214, 186, 154))
    d.rectangle((200, 340, 600, 360), fill=(214, 186, 154))
    d.rounded_rectangle((980, 620, 1680, 860), 24, fill=(92, 64, 86))
    d.rounded_rectangle((1020, 560, 1280, 700), 18, fill=(122, 84, 108))
    d.rounded_rectangle((1320, 560, 1640, 700), 18, fill=(122, 84, 108))
    d.rectangle((240, 560, 520, 760), fill=(86, 58, 42))
    d.ellipse((300, 500, 460, 580), fill=(232, 196, 96))
    room.save(BG_DIR / "living_room.png")
    specs.append({"id": "living_room", "name": "Living Room", "file": "living_room.png"})

    # classroom
    cls = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(cls, (232, 224, 206), (196, 186, 164))
    d = ImageDraw.Draw(cls)
    d.rectangle((0, 800, 1920, 1080), fill=(150, 112, 78))
    d.rectangle((360, 140, 1560, 620), fill=(46, 92, 72))
    d.rectangle((390, 170, 1530, 590), fill=(38, 78, 62))
    d.rectangle((200, 700, 520, 860), fill=(168, 122, 78))
    d.rectangle((1400, 700, 1720, 860), fill=(168, 122, 78))
    d.rectangle((80, 180, 260, 520), fill=(168, 206, 222))
    cls.save(BG_DIR / "classroom.png")
    specs.append({"id": "classroom", "name": "Classroom", "file": "classroom.png"})

    # night rooftop
    night = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(night, (18, 24, 56), (48, 42, 86))
    d = ImageDraw.Draw(night)
    for i, (x, y) in enumerate([(120, 80), (300, 140), (520, 60), (780, 120), (1100, 70), (1400, 150), (1680, 90)]):
        d.ellipse((x, y, x + 4, y + 4), fill=(230, 230, 255))
    d.ellipse((1560, 80, 1700, 220), fill=(236, 232, 196))
    d.rectangle((0, 760, 1920, 1080), fill=(42, 40, 52))
    for x, h, c in [
        (80, 280, (36, 42, 72)),
        (260, 360, (28, 34, 64)),
        (480, 240, (40, 46, 78)),
        (720, 400, (24, 30, 58)),
        (980, 300, (34, 40, 70)),
        (1240, 380, (30, 36, 66)),
        (1500, 260, (38, 44, 76)),
        (1720, 340, (26, 32, 60)),
    ]:
        d.rectangle((x, 760 - h, x + 160, 760), fill=c)
        for wy in range(760 - h + 20, 740, 36):
            for wx in range(x + 16, x + 140, 28):
                if (wx + wy) % 3:
                    d.rectangle((wx, wy, wx + 12, wy + 16), fill=(232, 206, 112))
    night.save(BG_DIR / "rooftop.png")
    specs.append({"id": "rooftop", "name": "Night Rooftop", "file": "rooftop.png"})

    # studio
    studio = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(studio, (48, 52, 68), (28, 30, 40))
    d = ImageDraw.Draw(studio)
    d.ellipse((560, 80, 1360, 980), fill=(62, 68, 88))
    d.rectangle((0, 860, 1920, 1080), fill=(36, 38, 50))
    studio.save(BG_DIR / "studio.png")
    specs.append({"id": "studio", "name": "Studio", "file": "studio.png"})

    beach = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(beach, (118, 196, 232), (246, 214, 150))
    d = ImageDraw.Draw(beach)
    d.ellipse((1500, 70, 1680, 250), fill=(255, 226, 120))
    d.rectangle((0, 620, 1920, 820), fill=(64, 156, 196))
    d.polygon([(0, 700), (400, 660), (900, 720), (1400, 670), (1920, 710), (1920, 820), (0, 820)], fill=(86, 176, 206))
    d.rectangle((0, 800, 1920, 1080), fill=(232, 206, 150))
    d.ellipse((240, 860, 420, 940), fill=(214, 186, 128))
    beach.save(BG_DIR / "beach.png")
    specs.append({"id": "beach", "name": "Beach", "file": "beach.png"})

    forest = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(forest, (92, 148, 112), (36, 72, 52))
    d = ImageDraw.Draw(forest)
    d.rectangle((0, 780, 1920, 1080), fill=(62, 92, 54))
    for x, h in [(80, 520), (280, 620), (520, 480), (760, 660), (1040, 540), (1320, 640), (1580, 500), (1780, 580)]:
        d.rectangle((x + 50, 780 - 80, x + 80, 820), fill=(92, 62, 38))
        d.polygon([(x, 780 - 80), (x + 65, 780 - h), (x + 130, 780 - 80)], fill=(34, 96, 58))
        d.polygon([(x + 10, 700), (x + 65, 780 - h + 80), (x + 120, 700)], fill=(46, 118, 68))
    forest.save(BG_DIR / "forest.png")
    specs.append({"id": "forest", "name": "Forest Path", "file": "forest.png"})

    cafe = Image.new("RGB", (1920, 1080), (0, 0, 0))
    gradient(cafe, (86, 58, 48), (48, 34, 30))
    d = ImageDraw.Draw(cafe)
    d.rectangle((0, 760, 1920, 1080), fill=(92, 62, 46))
    d.rectangle((120, 160, 520, 520), fill=(168, 206, 222))
    d.rectangle((140, 180, 500, 500), fill=(120, 168, 196))
    d.rounded_rectangle((700, 620, 1220, 860), 20, fill=(122, 78, 54))
    d.ellipse((820, 560, 920, 640), fill=(232, 214, 186))
    d.ellipse((980, 560, 1080, 640), fill=(232, 214, 186))
    d.rectangle((1480, 220, 1760, 520), fill=(62, 42, 36))
    d.rectangle((1500, 250, 1740, 300), fill=(232, 188, 96))
    cafe.save(BG_DIR / "cafe.png")
    specs.append({"id": "cafe", "name": "Cafe", "file": "cafe.png"})

    (BG_DIR / "backgrounds.json").write_text(
        json.dumps({"backgrounds": specs, "license": "MIT", "origin": "original-procedural"}, indent=2),
        encoding="utf-8",
    )


def write_props() -> None:
    prop_dir = ROOT / "assets" / "props"
    prop_dir.mkdir(parents=True, exist_ok=True)
    specs = []

    def save_prop(pid: str, name: str, draw_fn) -> None:
        img = Image.new("RGBA", (360, 280), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(img))
        img.save(prop_dir / f"{pid}.png")
        specs.append({"id": pid, "name": name, "file": f"{pid}.png"})

    save_prop("bench", "Park Bench", lambda d: (
        d.rounded_rectangle((30, 120, 330, 160), 10, fill=(122, 78, 46, 255)),
        d.rounded_rectangle((30, 70, 330, 120), 10, fill=(150, 96, 56, 255)),
        d.rectangle((50, 160, 74, 250), fill=(92, 58, 36, 255)),
        d.rectangle((286, 160, 310, 250), fill=(92, 58, 36, 255)),
    ))
    save_prop("boat", "Paper Boat", lambda d: (
        d.polygon([(60, 170), (180, 70), (300, 170), (180, 210)], fill=(236, 236, 242, 255)),
        d.polygon([(180, 70), (180, 200), (300, 170)], fill=(206, 214, 230, 255)),
    ))
    save_prop("book", "Story Book", lambda d: (
        d.rounded_rectangle((70, 50, 290, 230), 8, fill=(48, 92, 168, 255)),
        d.rectangle((170, 50, 190, 230), fill=(232, 214, 160, 255)),
        d.rectangle((90, 80, 160, 92), fill=(232, 214, 160, 255)),
    ))
    save_prop("lamp", "Desk Lamp", lambda d: (
        d.polygon([(120, 70), (240, 70), (270, 140), (90, 140)], fill=(232, 196, 96, 255)),
        d.rectangle((170, 140, 190, 230), fill=(80, 80, 88, 255)),
        d.ellipse((130, 220, 230, 260), fill=(60, 60, 68, 255)),
    ))
    save_prop("plant", "Potted Plant", lambda d: (
        d.polygon([(110, 170), (250, 170), (230, 250), (130, 250)], fill=(168, 92, 62, 255)),
        d.ellipse((90, 60, 180, 180), fill=(46, 140, 72, 255)),
        d.ellipse((170, 50, 270, 180), fill=(56, 158, 82, 255)),
        d.ellipse((130, 40, 220, 150), fill=(38, 122, 64, 255)),
    ))
    save_prop("cocoa", "Cocoa Mug", lambda d: (
        d.rounded_rectangle((110, 90, 240, 230), 18, fill=(122, 72, 48, 255)),
        d.arc((220, 120, 290, 200), 280, 80, fill=(122, 72, 48, 255), width=12),
        d.ellipse((120, 80, 230, 120), fill=(92, 52, 36, 255)),
    ))
    (prop_dir / "props.json").write_text(
        json.dumps({"props": specs, "license": "MIT", "origin": "original-procedural"}, indent=2),
        encoding="utf-8",
    )


def write_audio() -> None:
    import numpy as np
    import soundfile as sf

    audio_dir = ROOT / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    sr = 24000

    def tone(freq: float, dur: float, vol: float = 0.18) -> "np.ndarray":
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        env = np.minimum(1.0, np.minimum(t * 8, (dur - t) * 8))
        return (np.sin(2 * np.pi * freq * t) * env * vol).astype(np.float32)

    def write(name: str, samples: "np.ndarray") -> None:
        sf.write(str(audio_dir / f"{name}.wav"), np.clip(samples, -1, 1), sr, subtype="PCM_16")

    # original loops
    park = np.concatenate([tone(f, 0.35, 0.12) for f in (392, 494, 587, 494, 440, 392, 330, 392)] * 3)
    night = np.concatenate([tone(f, 0.45, 0.1) for f in (220, 262, 330, 294, 247, 220)] * 4)
    cafe_loop = np.concatenate([tone(f, 0.28, 0.11) for f in (349, 440, 523, 440, 392, 349)] * 4)
    write("park_theme", park)
    write("night_theme", night)
    write("cafe_theme", cafe_loop)

    t = np.linspace(0, 0.45, int(sr * 0.45), endpoint=False)
    whoosh = (np.sin(2 * np.pi * (400 + 900 * t) * t) * np.linspace(0.3, 0.0, len(t))).astype(np.float32)
    write("whoosh", whoosh)
    write("chime", tone(880, 0.5, 0.22) + tone(1320, 0.5, 0.12))
    splash_t = np.linspace(0, 0.35, int(sr * 0.35), endpoint=False)
    splash = (np.random.default_rng(3).normal(0, 0.12, len(splash_t)) * np.linspace(1, 0, len(splash_t))).astype(np.float32)
    write("splash", splash)
    step = np.concatenate([tone(90, 0.08, 0.25), np.zeros(int(sr * 0.08), dtype=np.float32)])
    write("footstep", step)

    catalog = {
        "music": [
            {"id": "park_theme", "name": "Park Theme", "file": "park_theme.wav"},
            {"id": "night_theme", "name": "Night Theme", "file": "night_theme.wav"},
            {"id": "cafe_theme", "name": "Cafe Theme", "file": "cafe_theme.wav"},
        ],
        "sfx": [
            {"id": "whoosh", "name": "Whoosh", "file": "whoosh.wav"},
            {"id": "chime", "name": "Chime", "file": "chime.wav"},
            {"id": "splash", "name": "Splash", "file": "splash.wav"},
            {"id": "footstep", "name": "Footstep", "file": "footstep.wav"},
        ],
        "license": "MIT",
        "origin": "original-procedural",
    }
    (audio_dir / "audio.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")


def write_templates() -> None:
    folder = ROOT / "assets" / "templates"
    folder.mkdir(parents=True, exist_ok=True)
    templates = {
        "park_hello": {
            "id": "park_hello",
            "name": "Park Hello",
            "script": """# Scene: Park hello
@bg park
@music park_theme 0.22
@prop bench left
@camera zoom 1.0 pan 0 0

MIRA [happy] [enter left] [voice:af_heart]: Hi Jonah! {pause 0.3} Want to hear a story?
JONAH [wave] [enter right] [voice:am_michael]: Sure. I have a minute before class.
MIRA [surprised] [point]: Look, a paper boat in the fountain.
JONAH [happy] [think]: We could race them to the far edge.
MIRA [happy]: Deal. Loser buys cocoa.
""",
        },
        "three_scenes": {
            "id": "three_scenes",
            "name": "Boat, Class, and Cocoa",
            "script": """# Scene: The paper boat
@bg park
@music park_theme 0.2
@sfx splash 0.2 0.5
@prop boat center
@camera zoom 1.05 pan 0 0

MIRA [happy] [enter left] [voice:af_heart]: Jonah, the fountain made a paper boat!
JONAH [wave] [enter right] [voice:am_michael]: Then we should give it a proper race.
MIRA [surprised] [point]: Ready, set, go!

# Scene: After class
@bg classroom
@music cafe_theme 0.16
@prop book right
@camera zoom 1.0 pan -20 0

LILA [happy] [enter left] [voice:af_sarah]: You two look like you ran a marathon.
JONAH [think] [voice:am_michael]: We did. The boat won.
MIRA [sad] [voice:af_heart]: I owe him cocoa. A deal is a deal.

# Scene: Rooftop cocoa
@bg rooftop
@music night_theme 0.24
@prop cocoa center
@camera zoom 1.12 pan 10 -8

MIRA [happy] [enter left] [voice:af_heart]: One cocoa, as promised.
JONAH [happy] [enter right] [voice:am_michael]: Best race I have ever lost.
LILA [wave] [enter center] [voice:af_sarah]: Next time I am racing too.
""",
        },
        "cafe_notes": {
            "id": "cafe_notes",
            "name": "Cafe Notes",
            "script": """# Scene: Cafe table
@bg cafe
@music cafe_theme 0.2
@prop plant left
@camera zoom 1.0 pan 0 0

ASHA [happy] [enter left] [voice:af_bella]: I saved you the window seat.
KENJI [wave] [enter right] [voice:am_adam]: Perfect. I brought the new comic.
PIP [surprised] [enter center] [voice:am_echo]: Did someone say comic?
""",
        },
    }
    catalog = []
    for item in templates.values():
        (folder / f"{item['id']}.json").write_text(json.dumps(item, indent=2), encoding="utf-8")
        catalog.append({"id": item["id"], "name": item["name"], "file": f"{item['id']}.json"})
    (folder / "templates.json").write_text(json.dumps({"templates": catalog}, indent=2), encoding="utf-8")


def main() -> None:
    CHAR_DIR.mkdir(parents=True, exist_ok=True)
    catalog = []
    for ch in CHARACTERS:
        write_character(ch)
        catalog.append({"id": ch["id"], "name": ch["name"], "folder": ch["id"]})
        print(f"wrote character {ch['id']}")
    (CHAR_DIR / "catalog.json").write_text(json.dumps({"characters": catalog}, indent=2), encoding="utf-8")
    write_backgrounds()
    print("wrote backgrounds")
    write_props()
    print("wrote props")
    write_audio()
    print("wrote audio")
    write_templates()
    print("wrote templates")


if __name__ == "__main__":
    main()
