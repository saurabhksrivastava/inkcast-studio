"""Original offline vector art for InkCast Studio.

Every SVG in this module is drawn procedurally for this project. No third-party
or copyrighted artwork is used.
"""

from __future__ import annotations

from typing import Any

SKIN_TONES = {
    "porcelain": "#f6d7c3",
    "light": "#f0c2a0",
    "warm": "#e8b894",
    "tan": "#c9845a",
    "brown": "#a86b45",
    "deep": "#7a4a32",
    "rich": "#5a3424",
    "ebony": "#3d241c",
}

HAIR_COLORS = {
    "black": "#1c1412",
    "espresso": "#2a1c18",
    "brown": "#6a3e24",
    "auburn": "#8a3b22",
    "copper": "#b85a2a",
    "blonde": "#d8b56a",
    "platinum": "#efe6c9",
    "silver": "#c5c8ce",
    "white": "#f2f0ea",
    "blue": "#2d4d8a",
    "pink": "#c45b86",
}

CLOTH_COLORS = {
    "teal": "#209492",
    "navy": "#243656",
    "coral": "#e36b5c",
    "gold": "#d4a017",
    "maroon": "#8a2438",
    "ivory": "#f3ead7",
    "forest": "#2f6b45",
    "sky": "#4f8fd6",
    "charcoal": "#2c313c",
    "rose": "#d46a8a",
    "saffron": "#e3922d",
    "white": "#f7f4ee",
}

BUILDER_CATALOG = {
    "bodyType": ["slim", "average", "broad"],
    "height": ["short", "medium", "tall"],
    "age": ["kid", "teen", "adult", "elder"],
    "presentation": ["feminine", "masculine", "neutral"],
    "skin": list(SKIN_TONES),
    "face": ["oval", "round", "square", "heart", "long"],
    "eyes": ["almond", "round", "wide", "soft"],
    "brows": ["soft", "straight", "arched", "thick"],
    "nose": ["button", "straight", "wide", "small"],
    "facialHair": ["none", "stubble", "mustache", "goatee", "beard"],
    "glasses": ["none", "round", "square", "sunglasses"],
    "hair": [
        "bald",
        "buzz",
        "short",
        "side_part",
        "curly",
        "wavy",
        "bob",
        "pixie",
        "long",
        "ponytail",
        "bun",
        "braid",
        "undercut",
        "afro",
    ],
    "hairColor": list(HAIR_COLORS),
    "attire": [
        "kurta",
        "kurta_pajama",
        "saree",
        "salwar_kameez",
        "lehenga",
        "sherwani",
        "dhoti",
        "nehru_jacket",
        "dupatta",
        "tshirt",
        "shirt",
        "jeans",
        "hoodie",
        "jacket",
        "dress",
        "skirt",
        "shorts",
        "suit",
        "blazer",
        "tie_shirt",
        "school_uniform",
        "lab_coat",
        "nurse",
        "police",
        "chef",
        "office",
        "sports",
        "delivery",
        "military",
        "festive_kurta",
        "lehenga_festive",
    ],
    "attireColor": list(CLOTH_COLORS),
    "pattern": ["solid", "stripes", "checks", "dots", "floral"],
    "footwear": ["none", "sneakers", "sandals", "formal", "juttis", "boots", "school_shoes"],
    "footwearColor": list(CLOTH_COLORS),
    "headwear": ["none", "cap", "turban", "hijab", "beanie"],
    "accessory": ["none", "bindi", "necklace", "earrings", "watch", "bag"],
}

PROP_LIBRARY = [
    ("laptop", "Laptop", "tech"),
    ("desktop", "Desktop PC", "tech"),
    ("phone", "Mobile Phone", "tech"),
    ("tablet", "Tablet", "tech"),
    ("headphones", "Headphones", "tech"),
    ("tv", "Television", "tech"),
    ("camera", "Camera", "tech"),
    ("microphone", "Microphone", "tech"),
    ("book", "Story Book", "stationery"),
    ("books", "Book Stack", "stationery"),
    ("pen", "Pen", "stationery"),
    ("notebook", "Notebook", "stationery"),
    ("pencil", "Pencil", "stationery"),
    ("bag", "Hand Bag", "wearables"),
    ("backpack", "Backpack", "wearables"),
    ("suitcase", "Suitcase", "wearables"),
    ("chair", "Chair", "furniture"),
    ("table", "Table", "furniture"),
    ("sofa", "Sofa", "furniture"),
    ("bed", "Bed", "furniture"),
    ("bench", "Park Bench", "furniture"),
    ("desk", "Classroom Desk", "classroom"),
    ("blackboard", "Blackboard", "classroom"),
    ("chalk", "Chalk", "classroom"),
    ("globe", "Globe", "classroom"),
    ("car", "Car", "vehicles"),
    ("bike", "Bicycle", "vehicles"),
    ("scooter", "Scooter", "vehicles"),
    ("bus", "Bus", "vehicles"),
    ("plant", "Potted Plant", "nature"),
    ("tree", "Tree", "nature"),
    ("flower", "Flower Pot", "nature"),
    ("apple", "Apple", "food"),
    ("banana", "Banana", "food"),
    ("sandwich", "Sandwich", "food"),
    ("cocoa", "Cocoa Mug", "food"),
    ("tea", "Tea Cup", "food"),
    ("water", "Water Glass", "food"),
    ("cup", "Cup", "food"),
    ("plate", "Plate", "food"),
    ("bottle", "Bottle", "food"),
    ("lamp", "Desk Lamp", "office"),
    ("stapler", "Stapler", "office"),
    ("folder", "Folder", "office"),
    ("printer", "Printer", "office"),
    ("clock", "Wall Clock", "office"),
    ("pan", "Frying Pan", "kitchen"),
    ("pot", "Cooking Pot", "kitchen"),
    ("fridge", "Fridge", "kitchen"),
    ("stove", "Stove", "kitchen"),
    ("cricket_bat", "Cricket Bat", "sports"),
    ("cricket_ball", "Cricket Ball", "sports"),
    ("football", "Football", "sports"),
    ("basketball", "Basketball", "sports"),
    ("umbrella", "Umbrella", "everyday"),
    ("money", "Money", "everyday"),
    ("gift", "Gift Box", "everyday"),
    ("balloon", "Balloon", "everyday"),
    ("key", "Key", "everyday"),
    ("boat", "Paper Boat", "everyday"),
    ("guitar", "Guitar", "everyday"),
    ("paintbrush", "Paintbrush", "everyday"),
    ("scissors", "Scissors", "everyday"),
    ("mailbox", "Mailbox", "street"),
    ("streetlamp", "Street Lamp", "street"),
    ("kite", "Kite", "everyday"),
    ("cone", "Traffic Cone", "street"),
]

BACKGROUND_LIBRARY = [
    ("park", "Sunny Park"),
    ("living_room", "Living Room"),
    ("classroom", "Classroom"),
    ("rooftop", "Night Rooftop"),
    ("studio", "Studio"),
    ("beach", "Beach"),
    ("forest", "Forest Path"),
    ("cafe", "Cafe"),
    ("bedroom", "Bedroom"),
    ("kitchen", "Kitchen"),
    ("office", "Office"),
    ("street", "City Street"),
    ("market", "Market"),
    ("hospital", "Hospital Ward"),
    ("shop", "Shop Interior"),
    ("village", "Village Lane"),
    ("city_night", "City Night"),
    ("playground", "Playground"),
    ("library", "Library"),
    ("garden", "Garden"),
    ("station", "Train Station"),
    ("courtyard", "Courtyard"),
]

BACK_HAIR = {"long", "wavy", "ponytail", "bun", "braid", "afro", "bob", "curly"}


def svg_doc(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>'
    )


def _shade(hex_color: str, factor: float) -> str:
    value = hex_color.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    rgb = [max(0, min(255, int(int(value[i : i + 2], 16) * factor))) for i in (0, 2, 4)]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def resolve_color(value: Any, table: dict[str, str], fallback: str) -> str:
    if isinstance(value, str) and value.startswith("#") and len(value) in {4, 7}:
        return value
    return table.get(str(value), fallback)


def default_recipe() -> dict[str, Any]:
    return {
        "bodyType": "average",
        "height": "medium",
        "age": "adult",
        "presentation": "feminine",
        "skin": "warm",
        "face": "oval",
        "eyes": "almond",
        "brows": "soft",
        "nose": "button",
        "facialHair": "none",
        "glasses": "none",
        "hair": "long",
        "hairColor": "espresso",
        "attire": "kurta",
        "attireColor": "teal",
        "pattern": "solid",
        "footwear": "juttis",
        "footwearColor": "gold",
        "headwear": "none",
        "accessory": "bindi",
    }


def _metrics(recipe: dict[str, Any]) -> dict[str, float]:
    age = recipe.get("age", "adult")
    height = recipe.get("height", "medium")
    body = recipe.get("bodyType", "average")
    scale = {"kid": 0.82, "teen": 0.92, "adult": 1.0, "elder": 0.97}[age]
    scale *= {"short": 0.94, "medium": 1.0, "tall": 1.06}[height]
    width = {"slim": 0.9, "average": 1.0, "broad": 1.12}[body]
    head = {"kid": 1.12, "teen": 1.04, "adult": 1.0, "elder": 0.98}[age]
    return {"scale": scale, "width": width, "head": head}


def _transform(recipe: dict[str, Any], head: bool = False) -> str:
    m = _metrics(recipe)
    sx = m["width"] * (m["head"] if head else 1.0)
    sy = m["scale"] * (m["head"] if head else 1.0)
    if abs(sx - 1) < 0.001 and abs(sy - 1) < 0.001:
        return ""
    origin_y = 204 if head else 700
    return f'<g transform="translate(210 {origin_y}) scale({sx:.3f} {sy:.3f}) translate(-210 -{origin_y})">'


def _close(transform: str) -> str:
    return "</g>" if transform else ""


def _pattern(pattern: str, color: str) -> str:
    ink = _shade(color, 0.72)
    gold = "#f3d27a"
    if pattern == "stripes":
        return "".join(
            f'<rect x="{128 + i * 16}" y="300" width="7" height="190" fill="{ink}" opacity="0.28"/>' for i in range(11)
        )
    if pattern == "checks":
        cells = []
        for y in range(304, 488, 18):
            for x in range(128, 292, 18):
                if ((x + y) // 18) % 2 == 0:
                    cells.append(f'<rect x="{x}" y="{y}" width="18" height="18" fill="{ink}" opacity="0.22"/>')
        return "".join(cells)
    if pattern == "dots":
        return "".join(
            f'<circle cx="{140 + (i % 8) * 18}" cy="{318 + (i // 8) * 20}" r="3.4" fill="{ink}" opacity="0.4"/>'
            for i in range(40)
        )
    if pattern == "floral":
        bits = []
        for i in range(18):
            x = 142 + (i % 6) * 24
            y = 322 + (i // 6) * 28
            bits.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{gold}" opacity="0.8"/>')
            bits.append(f'<circle cx="{x}" cy="{y}" r="2" fill="{_shade(color, 0.6)}"/>')
        return "".join(bits)
    return ""


def character_layers(recipe: dict[str, Any] | None = None) -> dict[str, str]:
    recipe = {**default_recipe(), **(recipe or {})}
    skin = resolve_color(recipe["skin"], SKIN_TONES, SKIN_TONES["warm"])
    hair = resolve_color(recipe["hairColor"], HAIR_COLORS, HAIR_COLORS["espresso"])
    cloth = resolve_color(recipe["attireColor"], CLOTH_COLORS, CLOTH_COLORS["teal"])
    shoe = resolve_color(recipe["footwearColor"], CLOTH_COLORS, CLOTH_COLORS["charcoal"])
    layers = {
        "hair_back": svg_doc(420, 720, _hair_back_svg(recipe, hair)),
        "body": svg_doc(420, 720, _body_svg(recipe, skin, cloth, shoe)),
        "head": svg_doc(420, 720, _head_svg(recipe, skin)),
        "hair": svg_doc(420, 720, _hair_front_svg(recipe, hair)),
        "facial": svg_doc(420, 720, _facial_svg(recipe, hair)),
        "glasses": svg_doc(420, 720, _glasses_svg(recipe)),
        "headwear": svg_doc(420, 720, _headwear_svg(recipe, cloth)),
        "accessory": svg_doc(420, 720, _accessory_svg(recipe)),
    }
    for state in ("open", "half", "closed"):
        layers[f"eyes_{state}"] = svg_doc(420, 720, _eyes_svg(recipe, state))
    for emotion in ("neutral", "happy", "angry", "sad", "surprised"):
        layers[f"brows_{emotion}"] = svg_doc(420, 720, _brows_svg(recipe, emotion, hair))
    for viseme in ("X", "A", "B", "C", "D", "E", "F", "G", "H"):
        layers[f"mouth_{viseme}"] = svg_doc(420, 720, _mouth_svg(viseme))
    for side in ("l", "r"):
        for pose in ("idle", "wave", "point", "think", "shrug"):
            layers[f"arm_{side}_{pose}"] = svg_doc(420, 720, _arm_svg(recipe, side, pose, skin, cloth))
    return layers


def _pants_color(attire: str, cloth: str) -> str:
    if attire in {"jeans", "tshirt", "shirt", "hoodie", "jacket", "suit", "blazer", "office", "school_uniform", "police", "military", "delivery"}:
        return "#303a4e" if attire != "jeans" else "#2c4a78"
    if attire in {"shorts", "sports"}:
        return _shade(cloth, 0.75)
    if attire in {"saree", "lehenga", "lehenga_festive", "skirt", "dress"}:
        return cloth
    return _shade(cloth, 1.08)


def _body_svg(recipe: dict[str, Any], skin: str, cloth: str, shoe: str) -> str:
    attire = recipe["attire"]
    dark = _shade(cloth, 0.78)
    pants = _pants_color(attire, cloth)
    wrap = _transform(recipe)
    parts = [wrap]
    parts.append(f'<rect x="186" y="268" width="48" height="50" rx="12" fill="{skin}"/>')
    skirtish = attire in {"saree", "lehenga", "lehenga_festive", "skirt", "dress"}
    if attire in {"shorts", "sports"}:
        parts.append(f'<rect x="148" y="470" width="48" height="78" rx="16" fill="{pants}"/>')
        parts.append(f'<rect x="224" y="470" width="48" height="78" rx="16" fill="{pants}"/>')
        parts.append(f'<rect x="154" y="540" width="36" height="140" rx="16" fill="{skin}"/>')
        parts.append(f'<rect x="230" y="540" width="36" height="140" rx="16" fill="{skin}"/>')
    elif skirtish:
        parts.append(f'<rect x="154" y="520" width="36" height="160" rx="16" fill="{skin}"/>')
        parts.append(f'<rect x="230" y="520" width="36" height="160" rx="16" fill="{skin}"/>')
    elif attire in {"dhoti"}:
        parts.append(f'<path d="M150 470 H270 L292 680 H128 Z" fill="{_shade(cloth, 1.12)}"/>')
        parts.append(f'<path d="M168 500 Q210 560 252 500" stroke="{dark}" stroke-width="6" fill="none"/>')
    else:
        parts.append(f'<rect x="148" y="470" width="48" height="210" rx="18" fill="{pants}"/>')
        parts.append(f'<rect x="224" y="470" width="48" height="210" rx="18" fill="{pants}"/>')

    torso_fill = cloth
    if attire == "lab_coat":
        torso_fill = "#f4f7fb"
    elif attire in {"chef", "nurse"}:
        torso_fill = "#f7f4ee"
    elif attire == "police":
        torso_fill = "#2a3f6d"
    elif attire == "military":
        torso_fill = "#4d5a38"
    elif attire == "delivery":
        torso_fill = "#d4762d"
    elif attire == "school_uniform":
        torso_fill = "#f4f1ea"

    if skirtish or attire in {"kurta", "kurta_pajama", "festive_kurta", "salwar_kameez", "sherwani", "dupatta"}:
        parts.append(f'<path d="M124 300 Q118 292 150 292 H270 Q302 292 296 300 L308 520 Q210 548 112 520 Z" fill="{torso_fill}"/>')
    else:
        parts.append(f'<rect x="118" y="292" width="184" height="208" rx="48" fill="{torso_fill}"/>')
        parts.append(f'<polygon points="118,340 150,292 150,500 118,470" fill="{dark}"/>')
        parts.append(f'<polygon points="302,340 270,292 270,500 302,470" fill="{dark}"/>')

    if attire in {"saree", "dupatta"}:
        parts.append(f'<path d="M118 330 C80 390 150 470 250 520 C300 470 330 400 300 330" fill="{_shade(cloth, 1.12)}" opacity="0.95"/>')
        parts.append(f'<path d="M112 500 Q210 560 308 500 L330 690 H90 Z" fill="{cloth}"/>')
        parts.append(f'<path d="M96 668 H324 V690 H96 Z" fill="#f3d27a"/>')
    elif attire in {"lehenga", "lehenga_festive"}:
        parts.append(f'<rect x="132" y="292" width="156" height="90" rx="28" fill="{cloth}"/>')
        parts.append(f'<path d="M128 380 H292 L340 690 H80 Z" fill="{cloth}"/>')
        parts.append(f'<path d="M86 668 H334 V690 H86 Z" fill="#f3d27a"/>')
        if attire == "lehenga_festive":
            parts.append(_pattern("floral", cloth))
    elif attire in {"skirt", "dress"}:
        parts.append(f'<path d="M130 470 H290 L328 690 H92 Z" fill="{cloth}"/>')
    elif attire in {"kurta", "festive_kurta", "kurta_pajama", "salwar_kameez"}:
        parts.append(f'<rect x="206" y="330" width="8" height="70" rx="3" fill="{dark}"/>')
        if attire == "festive_kurta":
            parts.append(_pattern("floral", cloth))
        if attire == "salwar_kameez":
            parts.append(f'<path d="M140 500 Q210 530 280 500 L292 680 H128 Z" fill="{_shade(cloth, 1.1)}"/>')
    elif attire == "sherwani":
        parts.append(f'<path d="M124 292 H296 L312 620 H108 Z" fill="{cloth}"/>')
        parts.append(f'<rect x="206" y="310" width="8" height="180" fill="#d4a017"/>')
        for y in (340, 380, 420, 460):
            parts.append(f'<circle cx="210" cy="{y}" r="5" fill="#d4a017"/>')
    elif attire == "nehru_jacket":
        parts.append(f'<rect x="128" y="292" width="164" height="200" rx="28" fill="{_shade(cloth, 0.9)}"/>')
        parts.append(f'<rect x="206" y="300" width="8" height="160" fill="#d4a017"/>')
    elif attire in {"suit", "blazer"}:
        parts.append(f'<path d="M150 300 L210 390 L270 300" fill="{_shade(cloth, 1.15)}"/>')
        parts.append(f'<rect x="204" y="318" width="12" height="90" fill="#8a2438"/>')
    elif attire == "tie_shirt":
        parts.append(f'<rect x="118" y="292" width="184" height="208" rx="40" fill="#f4f1ea"/>')
        parts.append(f'<rect x="204" y="318" width="12" height="100" fill="{cloth}"/>')
    elif attire == "hoodie":
        parts.append(f'<ellipse cx="210" cy="300" rx="78" ry="28" fill="{dark}"/>')
        parts.append(f'<rect x="196" y="330" width="8" height="50" fill="{dark}"/>')
        parts.append(f'<rect x="216" y="330" width="8" height="50" fill="{dark}"/>')
    elif attire == "lab_coat":
        parts.append(f'<rect x="108" y="292" width="204" height="250" rx="22" fill="#f4f7fb"/>')
        parts.append(f'<rect x="200" y="320" width="20" height="160" fill="#d9e4f2"/>')
    elif attire == "nurse":
        parts.append(f'<rect x="198" y="340" width="24" height="24" fill="#e36b5c"/>')
        parts.append(f'<rect x="206" y="332" width="8" height="40" fill="#e36b5c"/>')
    elif attire == "chef":
        parts.append(f'<rect x="150" y="292" width="120" height="18" fill="#d0d5de"/>')
    elif attire == "school_uniform":
        parts.append(f'<polygon points="150,292 210,340 270,292" fill="#243656"/>')
        parts.append(f'<rect x="204" y="330" width="12" height="70" fill="#8a2438"/>')
    elif attire == "office":
        parts.append(f'<rect x="118" y="292" width="184" height="208" rx="36" fill="{cloth}"/>')
        parts.append(f'<rect x="204" y="318" width="12" height="80" fill="#d4a017"/>')
    elif attire == "sports":
        parts.append(f'<rect x="150" y="340" width="120" height="18" rx="6" fill="#f7f4ee"/>')
    elif attire == "police":
        parts.append(f'<rect x="150" y="330" width="120" height="16" fill="#d4a017"/>')
        parts.append(f'<circle cx="210" cy="338" r="10" fill="#f3d27a"/>')
    elif attire == "military":
        parts.append(f'<rect x="140" y="330" width="40" height="28" fill="{dark}"/>')
        parts.append(f'<rect x="240" y="330" width="40" height="28" fill="{dark}"/>')
    elif attire == "delivery":
        parts.append(f'<rect x="150" y="340" width="120" height="40" rx="8" fill="#f7f4ee"/>')

    if recipe.get("pattern") != "solid" and attire not in {"saree", "lehenga_festive"}:
        parts.append(_pattern(recipe.get("pattern", "solid"), cloth))

    footwear = recipe.get("footwear", "sneakers")
    if footwear != "none":
        shoe_fill = shoe if footwear != "school_shoes" else "#2c241c"
        if footwear == "boots":
            parts.append(f'<rect x="142" y="640" width="60" height="58" rx="12" fill="{shoe_fill}"/>')
            parts.append(f'<rect x="218" y="640" width="60" height="58" rx="12" fill="{shoe_fill}"/>')
        elif footwear == "sandals":
            parts.append(f'<ellipse cx="172" cy="692" rx="34" ry="14" fill="{shoe_fill}"/>')
            parts.append(f'<ellipse cx="248" cy="692" rx="34" ry="14" fill="{shoe_fill}"/>')
            parts.append(f'<path d="M150 684 Q172 668 194 684" stroke="{_shade(shoe_fill, 0.7)}" stroke-width="4" fill="none"/>')
            parts.append(f'<path d="M226 684 Q248 668 270 684" stroke="{_shade(shoe_fill, 0.7)}" stroke-width="4" fill="none"/>')
        elif footwear == "juttis":
            parts.append(f'<path d="M138 678 Q172 656 206 682 Q172 704 138 678 Z" fill="{shoe_fill}"/>')
            parts.append(f'<path d="M214 682 Q248 656 282 678 Q248 704 214 682 Z" fill="{shoe_fill}"/>')
        else:
            parts.append(f'<ellipse cx="172" cy="692" rx="36" ry="16" fill="{shoe_fill}"/>')
            parts.append(f'<ellipse cx="248" cy="692" rx="36" ry="16" fill="{shoe_fill}"/>')
    parts.append(_close(wrap))
    return "".join(parts)


def _head_svg(recipe: dict[str, Any], skin: str) -> str:
    face = recipe.get("face", "oval")
    shadow = _shade(skin, 0.86)
    wrap = _transform(recipe, head=True)
    rx, ry = {"oval": (86, 96), "round": (92, 90), "square": (84, 90), "heart": (82, 94), "long": (78, 104)}[face]
    parts = [wrap]
    parts.append(f'<ellipse cx="128" cy="196" rx="20" ry="26" fill="{skin}"/>')
    parts.append(f'<ellipse cx="292" cy="196" rx="20" ry="26" fill="{skin}"/>')
    parts.append(f'<ellipse cx="128" cy="196" rx="10" ry="14" fill="{shadow}"/>')
    parts.append(f'<ellipse cx="292" cy="196" rx="10" ry="14" fill="{shadow}"/>')
    if face == "square":
        parts.append(f'<rect x="{210 - rx}" y="{204 - ry}" width="{rx * 2}" height="{ry * 2}" rx="28" fill="{skin}"/>')
    elif face == "heart":
        parts.append(
            f'<path d="M210 {204 + ry} C{210 - rx - 10} 220 {210 - rx} 130 210 112 C{210 + rx} 130 {210 + rx + 10} 220 210 {204 + ry} Z" fill="{skin}"/>'
        )
    else:
        parts.append(f'<ellipse cx="210" cy="204" rx="{rx}" ry="{ry}" fill="{skin}"/>')
    nose = {
        "button": f'<ellipse cx="210" cy="222" rx="8" ry="7" fill="{shadow}"/>',
        "straight": f'<path d="M210 198 L202 226 L218 226 Z" fill="{shadow}"/>',
        "wide": f'<ellipse cx="210" cy="224" rx="13" ry="8" fill="{shadow}"/>',
        "small": f'<ellipse cx="210" cy="220" rx="6" ry="5" fill="{shadow}"/>',
    }[recipe.get("nose", "button")]
    parts.append(nose)
    parts.append('<ellipse cx="168" cy="244" rx="18" ry="12" fill="#e59a9a" opacity="0.45"/>')
    parts.append('<ellipse cx="252" cy="244" rx="18" ry="12" fill="#e59a9a" opacity="0.45"/>')
    if recipe.get("age") == "elder":
        parts.append(f'<path d="M150 176 Q168 170 186 176" stroke="{shadow}" fill="none" stroke-width="2"/>')
        parts.append(f'<path d="M234 176 Q252 170 270 176" stroke="{shadow}" fill="none" stroke-width="2"/>')
        parts.append(f'<path d="M176 268 Q210 276 244 268" stroke="{shadow}" fill="none" stroke-width="2"/>')
    parts.append(_close(wrap))
    return "".join(parts)


def _hair_back_svg(recipe: dict[str, Any], hair: str) -> str:
    style = recipe.get("hair", "short")
    if recipe.get("headwear") == "hijab" or style in {"bald", "buzz", "pixie", "short", "side_part", "undercut"}:
        return ""
    wrap = _transform(recipe, head=True)
    dark = _shade(hair, 0.82)
    parts = [wrap]
    if style == "long":
        parts.append(f'<ellipse cx="210" cy="200" rx="108" ry="130" fill="{hair}"/>')
        parts.append(f'<rect x="112" y="200" width="52" height="250" rx="26" fill="{hair}"/>')
        parts.append(f'<rect x="256" y="200" width="52" height="250" rx="26" fill="{hair}"/>')
    elif style == "wavy":
        parts.append(f'<ellipse cx="210" cy="196" rx="112" ry="128" fill="{hair}"/>')
        parts.append(f'<path d="M108 220 Q96 340 130 450 Q150 340 140 220 Z" fill="{dark}"/>')
        parts.append(f'<path d="M312 220 Q324 340 290 450 Q270 340 280 220 Z" fill="{dark}"/>')
    elif style == "bob":
        parts.append(f'<ellipse cx="210" cy="188" rx="100" ry="110" fill="{hair}"/>')
        parts.append(f'<rect x="118" y="180" width="48" height="120" rx="22" fill="{hair}"/>')
        parts.append(f'<rect x="254" y="180" width="48" height="120" rx="22" fill="{hair}"/>')
    elif style == "ponytail":
        parts.append(f'<ellipse cx="210" cy="168" rx="92" ry="86" fill="{hair}"/>')
        parts.append(f'<ellipse cx="292" cy="250" rx="22" ry="78" fill="{dark}"/>')
    elif style == "bun":
        parts.append(f'<ellipse cx="210" cy="168" rx="92" ry="86" fill="{hair}"/>')
        parts.append(f'<circle cx="210" cy="86" r="28" fill="{dark}"/>')
    elif style == "braid":
        parts.append(f'<ellipse cx="210" cy="168" rx="92" ry="86" fill="{hair}"/>')
        parts.append(f'<rect x="286" y="180" width="22" height="180" rx="11" fill="{dark}"/>')
        parts.append(f'<circle cx="297" cy="368" r="12" fill="{hair}"/>')
    elif style == "afro":
        parts.append(f'<circle cx="210" cy="188" r="118" fill="{hair}"/>')
    elif style == "curly":
        for cx, cy, r in ((150, 120, 42), (210, 92, 50), (270, 120, 42), (128, 176, 38), (292, 176, 38), (210, 108, 36)):
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{hair}"/>')
    parts.append(_close(wrap))
    return "".join(parts)


def _hair_front_svg(recipe: dict[str, Any], hair: str) -> str:
    style = recipe.get("hair", "short")
    if recipe.get("headwear") == "hijab" or style == "bald":
        return ""
    wrap = _transform(recipe, head=True)
    parts = [wrap]
    if style == "buzz":
        parts.append(f'<ellipse cx="210" cy="128" rx="82" ry="42" fill="{hair}"/>')
    elif style == "short":
        parts.append(f'<path d="M124 168 Q124 86 210 78 Q296 86 296 168 Q250 128 210 124 Q170 128 124 168 Z" fill="{hair}"/>')
        parts.append(f'<polygon points="150,148 168,112 190,152" fill="{hair}"/>')
    elif style == "side_part":
        parts.append(f'<path d="M124 176 Q130 84 220 78 Q300 96 296 176 Q240 118 190 128 Q150 136 124 176 Z" fill="{hair}"/>')
    elif style == "pixie":
        parts.append(f'<path d="M132 160 Q140 92 210 86 Q286 94 280 158 Q210 122 132 160 Z" fill="{hair}"/>')
    elif style == "undercut":
        parts.append(f'<path d="M150 140 Q210 78 286 128 Q230 112 180 128 Z" fill="{hair}"/>')
    elif style == "curly":
        parts.append(f'<ellipse cx="168" cy="126" rx="32" ry="28" fill="{hair}"/>')
        parts.append(f'<ellipse cx="252" cy="126" rx="32" ry="28" fill="{hair}"/>')
        parts.append(f'<ellipse cx="210" cy="112" rx="36" ry="30" fill="{hair}"/>')
    else:
        parts.append(f'<path d="M124 168 Q128 88 210 80 Q292 88 296 168 Q250 124 210 120 Q170 124 124 168 Z" fill="{hair}"/>')
        parts.append(f'<polygon points="148,156 170,116 188,158 210,120 236,158 258,118 274,156" fill="{hair}"/>')
    parts.append(_close(wrap))
    return "".join(parts)


def _facial_svg(recipe: dict[str, Any], hair: str) -> str:
    style = recipe.get("facialHair", "none")
    if style == "none":
        return ""
    wrap = _transform(recipe, head=True)
    if style == "stubble":
        body = f'<ellipse cx="210" cy="262" rx="48" ry="22" fill="{hair}" opacity="0.28"/>'
    elif style == "mustache":
        body = f'<path d="M176 236 Q210 250 244 236 Q210 244 176 236 Z" fill="{hair}"/>'
    elif style == "goatee":
        body = f'<ellipse cx="210" cy="272" rx="16" ry="20" fill="{hair}"/>'
    else:
        body = f'<path d="M156 236 Q150 292 210 302 Q270 292 264 236 Q210 268 156 236 Z" fill="{hair}"/>'
    return f"{wrap}{body}{_close(wrap)}"


def _glasses_svg(recipe: dict[str, Any]) -> str:
    style = recipe.get("glasses", "none")
    if style == "none":
        return ""
    wrap = _transform(recipe, head=True)
    stroke = "#1b2430"
    fill = "#1b2430" if style == "sunglasses" else "none"
    opacity = "0.72" if style == "sunglasses" else "0.12"
    if style in {"round", "sunglasses"}:
        body = (
            f'<circle cx="168" cy="188" r="24" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="4"/>'
            f'<circle cx="252" cy="188" r="24" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="4"/>'
            f'<path d="M192 188 H228" stroke="{stroke}" stroke-width="4"/>'
        )
    else:
        body = (
            f'<rect x="142" y="168" width="52" height="40" rx="6" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="4"/>'
            f'<rect x="226" y="168" width="52" height="40" rx="6" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="4"/>'
            f'<path d="M194 186 H226" stroke="{stroke}" stroke-width="4"/>'
        )
    return f"{wrap}{body}{_close(wrap)}"


def _headwear_svg(recipe: dict[str, Any], cloth: str) -> str:
    style = recipe.get("headwear", "none")
    if style == "none":
        return ""
    wrap = _transform(recipe, head=True)
    dark = _shade(cloth, 0.8)
    if style == "cap":
        body = f'<path d="M128 150 Q210 78 292 150 Z" fill="{cloth}"/><rect x="250" y="142" width="78" height="14" rx="6" fill="{dark}"/>'
    elif style == "turban":
        body = (
            f'<ellipse cx="210" cy="128" rx="96" ry="52" fill="{cloth}"/>'
            f'<ellipse cx="210" cy="112" rx="74" ry="32" fill="{_shade(cloth, 1.12)}"/>'
            f'<path d="M150 128 Q210 156 270 128" stroke="{dark}" stroke-width="6" fill="none"/>'
        )
    elif style == "hijab":
        body = f'<path d="M108 320 Q96 90 210 72 Q324 90 312 320 Q210 270 108 320 Z" fill="{cloth}"/>'
    else:
        body = f'<path d="M128 156 Q210 78 292 156 L292 176 L128 176 Z" fill="{cloth}"/>'
    return f"{wrap}{body}{_close(wrap)}"


def _accessory_svg(recipe: dict[str, Any]) -> str:
    style = recipe.get("accessory", "none")
    wrap = _transform(recipe, head=True)
    if style == "bindi":
        body = '<circle cx="210" cy="156" r="5.5" fill="#b42318"/>'
        return f"{wrap}{body}{_close(wrap)}"
    if style == "earrings":
        body = '<circle cx="118" cy="214" r="6" fill="#d4a017"/><circle cx="302" cy="214" r="6" fill="#d4a017"/>'
        return f"{wrap}{body}{_close(wrap)}"
    wrap_body = _transform(recipe)
    if style == "necklace":
        body = '<path d="M176 292 Q210 328 244 292" stroke="#d4a017" stroke-width="5" fill="none"/><circle cx="210" cy="326" r="7" fill="#d4a017"/>'
        return f"{wrap_body}{body}{_close(wrap_body)}"
    if style == "watch":
        body = '<rect x="318" y="418" width="22" height="16" rx="4" fill="#d4a017"/><rect x="324" y="414" width="10" height="24" rx="3" fill="#2c313c"/>'
        return f"{wrap_body}{body}{_close(wrap_body)}"
    if style == "bag":
        body = '<rect x="312" y="400" width="52" height="64" rx="10" fill="#8a2438"/><path d="M324 400 Q338 376 352 400" stroke="#8a2438" stroke-width="5" fill="none"/>'
        return f"{wrap_body}{body}{_close(wrap_body)}"
    return ""


def _eyes_svg(recipe: dict[str, Any], state: str) -> str:
    wrap = _transform(recipe, head=True)
    shape = recipe.get("eyes", "almond")
    rx = {"almond": 18, "round": 16, "wide": 20, "soft": 16}[shape]
    iris = "#2e5c4a"
    parts = [wrap]
    for cx in (168, 252):
        if state == "closed":
            parts.append(f'<path d="M{cx - 18} 188 Q{cx} 200 {cx + 18} 188" stroke="#2a1c18" stroke-width="4" fill="none"/>')
        elif state == "half":
            parts.append(f'<ellipse cx="{cx}" cy="190" rx="{rx}" ry="10" fill="#fff"/>')
            parts.append(f'<ellipse cx="{cx}" cy="192" rx="8" ry="8" fill="{iris}"/>')
        else:
            parts.append(f'<ellipse cx="{cx}" cy="188" rx="{rx}" ry="16" fill="#fff"/>')
            parts.append(f'<ellipse cx="{cx}" cy="190" rx="10" ry="11" fill="{iris}"/>')
            parts.append(f'<circle cx="{cx - 4}" cy="184" r="3.5" fill="#fff"/>')
    parts.append(_close(wrap))
    return "".join(parts)


def _brows_svg(recipe: dict[str, Any], emotion: str, hair: str) -> str:
    wrap = _transform(recipe, head=True)
    style = recipe.get("brows", "soft")
    width = {"soft": 5, "straight": 5, "arched": 5, "thick": 8}[style]
    pairs = {
        "neutral": ((148, 158, 188, 154), (232, 154, 272, 158)),
        "happy": ((148, 162, 188, 150), (232, 150, 272, 162)),
        "angry": ((148, 150, 188, 164), (232, 164, 272, 150)),
        "sad": ((148, 164, 188, 152), (232, 152, 272, 164)),
        "surprised": ((148, 146, 188, 142), (232, 142, 272, 146)),
    }[emotion]
    if style == "arched":
        body = (
            f'<path d="M{pairs[0][0]} {pairs[0][1]} Q168 {pairs[0][3] - 8} {pairs[0][2]} {pairs[0][3]}" stroke="{hair}" stroke-width="{width}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{pairs[1][0]} {pairs[1][1]} Q252 {pairs[1][1] - 8} {pairs[1][2]} {pairs[1][3]}" stroke="{hair}" stroke-width="{width}" fill="none" stroke-linecap="round"/>'
        )
    else:
        body = (
            f'<line x1="{pairs[0][0]}" y1="{pairs[0][1]}" x2="{pairs[0][2]}" y2="{pairs[0][3]}" stroke="{hair}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<line x1="{pairs[1][0]}" y1="{pairs[1][1]}" x2="{pairs[1][2]}" y2="{pairs[1][3]}" stroke="{hair}" stroke-width="{width}" stroke-linecap="round"/>'
        )
    return f"{wrap}{body}{_close(wrap)}"


def _mouth_svg(viseme: str) -> str:
    cx, cy = 210, 248
    lip, inner, teeth, tongue = "#a84858", "#5c2430", "#f6f6f2", "#c45c68"
    shapes = {
        "X": f'<path d="M{cx - 22} {cy} Q{cx} {cy + 12} {cx + 22} {cy}" stroke="{lip}" stroke-width="4" fill="none"/>',
        "A": f'<rect x="{cx - 20}" y="{cy - 4}" width="40" height="12" rx="6" fill="{lip}"/>',
        "B": f'<ellipse cx="{cx}" cy="{cy + 2}" rx="18" ry="10" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 2}" rx="12" ry="6" fill="{inner}"/><rect x="{cx - 10}" y="{cy - 2}" width="20" height="5" fill="{teeth}"/>',
        "C": f'<ellipse cx="{cx}" cy="{cy + 2}" rx="20" ry="14" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 3}" rx="14" ry="9" fill="{inner}"/><rect x="{cx - 12}" y="{cy - 5}" width="24" height="6" fill="{teeth}"/>',
        "D": f'<ellipse cx="{cx}" cy="{cy + 4}" rx="22" ry="18" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 5}" rx="16" ry="13" fill="{inner}"/><ellipse cx="{cx}" cy="{cy + 12}" rx="10" ry="6" fill="{tongue}"/><rect x="{cx - 13}" y="{cy - 8}" width="26" height="6" fill="{teeth}"/>',
        "E": f'<ellipse cx="{cx}" cy="{cy + 2}" rx="16" ry="16" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 3}" rx="10" ry="10" fill="{inner}"/>',
        "F": f'<ellipse cx="{cx}" cy="{cy + 2}" rx="12" ry="13" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 2}" rx="6" ry="7" fill="{inner}"/>',
        "G": f'<ellipse cx="{cx}" cy="{cy + 2}" rx="20" ry="10" fill="{lip}"/><rect x="{cx - 14}" y="{cy - 6}" width="28" height="8" fill="{teeth}"/>',
        "H": f'<ellipse cx="{cx}" cy="{cy + 3}" rx="20" ry="13" fill="{lip}"/><ellipse cx="{cx}" cy="{cy + 4}" rx="14" ry="8" fill="{inner}"/><ellipse cx="{cx}" cy="{cy + 8}" rx="8" ry="7" fill="{tongue}"/>',
    }
    return shapes[viseme]


def _arm_svg(recipe: dict[str, Any], side: str, pose: str, skin: str, cloth: str) -> str:
    wrap = _transform(recipe)
    attire = recipe.get("attire", "tshirt")
    sleeve = cloth
    if attire in {"lab_coat", "nurse", "chef", "school_uniform", "tie_shirt"}:
        sleeve = "#f4f7fb" if attire != "school_uniform" else "#f4f1ea"
    if attire in {"sleeveless"}:
        sleeve = skin
    left = side == "l"
    if left:
        paths = {
            "idle": ((128, 318, 92, 430), (70, 414, 114, 458)),
            "wave": ((128, 318, 78, 250), (52, 214, 100, 262)),
            "point": ((128, 318, 70, 360), (42, 338, 86, 382)),
            "think": ((128, 318, 150, 270), (136, 236, 180, 280)),
            "shrug": ((128, 318, 78, 300), (48, 276, 92, 320)),
        }
    else:
        paths = {
            "idle": ((292, 318, 328, 430), (306, 414, 350, 458)),
            "wave": ((292, 318, 342, 250), (320, 214, 368, 262)),
            "point": ((292, 318, 350, 360), (334, 338, 378, 382)),
            "think": ((292, 318, 270, 270), (240, 236, 284, 280)),
            "shrug": ((292, 318, 342, 300), (328, 276, 372, 320)),
        }
    x1, y1, x2, y2 = paths[pose][0]
    hx1, hy1, hx2, hy2 = paths[pose][1]
    body = (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{sleeve}" stroke-width="28" stroke-linecap="round"/>'
        f'<ellipse cx="{(hx1 + hx2) / 2}" cy="{(hy1 + hy2) / 2}" rx="22" ry="22" fill="{skin}"/>'
    )
    if pose == "point":
        if left:
            body += f'<rect x="28" y="350" width="30" height="16" rx="6" fill="{skin}"/>'
        else:
            body += f'<rect x="362" y="350" width="30" height="16" rx="6" fill="{skin}"/>'
    return f"{wrap}{body}{_close(wrap)}"


def _prop_wrap(body: str) -> str:
    return svg_doc(256, 256, f'<g transform="translate(16 16) scale(1.75)">{body}</g>')


def prop_svg(prop_id: str) -> str:
    drawers = {
        "laptop": '<rect x="18" y="28" width="92" height="58" rx="6" fill="#2c313c"/><rect x="24" y="34" width="80" height="46" rx="2" fill="#7ec8e3"/><rect x="12" y="86" width="104" height="12" rx="3" fill="#9aa3b2"/><rect x="54" y="90" width="20" height="4" rx="2" fill="#6b7280"/>',
        "desktop": '<rect x="28" y="16" width="72" height="52" rx="4" fill="#2c313c"/><rect x="34" y="22" width="60" height="40" fill="#8fd0ea"/><rect x="54" y="68" width="20" height="16" fill="#9aa3b2"/><rect x="40" y="84" width="48" height="8" rx="2" fill="#6b7280"/><rect x="86" y="40" width="22" height="52" rx="3" fill="#4b5563"/>',
        "phone": '<rect x="44" y="12" width="40" height="96" rx="8" fill="#1f2430"/><rect x="48" y="22" width="32" height="70" rx="2" fill="#7ec8e3"/><circle cx="64" cy="100" r="3" fill="#9aa3b2"/>',
        "tablet": '<rect x="30" y="14" width="68" height="92" rx="8" fill="#1f2430"/><rect x="36" y="22" width="56" height="74" fill="#9ad7ea"/>',
        "headphones": '<path d="M28 60 Q28 24 64 24 Q100 24 100 60" stroke="#2c313c" stroke-width="8" fill="none"/><rect x="18" y="56" width="18" height="28" rx="6" fill="#e36b5c"/><rect x="92" y="56" width="18" height="28" rx="6" fill="#e36b5c"/>',
        "tv": '<rect x="14" y="22" width="100" height="64" rx="6" fill="#2c313c"/><rect x="20" y="28" width="88" height="52" fill="#6fb7d6"/><rect x="54" y="86" width="20" height="10" fill="#6b7280"/><rect x="40" y="96" width="48" height="6" rx="2" fill="#4b5563"/>',
        "camera": '<rect x="20" y="36" width="88" height="52" rx="8" fill="#2c313c"/><circle cx="64" cy="62" r="16" fill="#9ad7ea"/><circle cx="64" cy="62" r="8" fill="#243656"/><rect x="78" y="28" width="20" height="12" rx="2" fill="#4b5563"/><circle cx="36" cy="48" r="4" fill="#e36b5c"/>',
        "microphone": '<rect x="54" y="18" width="20" height="40" rx="10" fill="#9aa3b2"/><rect x="58" y="24" width="12" height="28" rx="6" fill="#d9dee8"/><rect x="60" y="58" width="8" height="28" fill="#4b5563"/><rect x="46" y="86" width="36" height="8" rx="3" fill="#2c313c"/>',
        "book": '<rect x="30" y="20" width="68" height="84" rx="4" fill="#8a2438"/><rect x="38" y="28" width="52" height="68" fill="#f3ead7"/><rect x="44" y="40" width="28" height="4" fill="#c9b48a"/>',
        "books": '<rect x="24" y="70" width="80" height="16" rx="2" fill="#1f9a96"/><rect x="28" y="52" width="76" height="16" rx="2" fill="#d4a017"/><rect x="26" y="34" width="78" height="16" rx="2" fill="#8a2438"/>',
        "pen": '<rect x="58" y="16" width="12" height="80" rx="4" fill="#243656"/><polygon points="58,96 70,96 64,112" fill="#d4a017"/><rect x="58" y="16" width="12" height="10" fill="#9aa3b2"/>',
        "notebook": '<rect x="32" y="18" width="64" height="88" rx="4" fill="#4f8fd6"/><rect x="40" y="26" width="48" height="72" fill="#f7f4ee"/><path d="M48 42 H80 M48 54 H80 M48 66 H72" stroke="#c5d0e6" stroke-width="2"/>',
        "pencil": '<rect x="58" y="18" width="12" height="74" fill="#e0b15a"/><polygon points="58,92 70,92 64,110" fill="#f0c2a0"/><rect x="58" y="18" width="12" height="10" fill="#e36b5c"/>',
        "bag": '<rect x="30" y="40" width="68" height="56" rx="10" fill="#8a2438"/><path d="M46 40 Q64 18 82 40" stroke="#8a2438" stroke-width="6" fill="none"/><rect x="56" y="60" width="16" height="10" rx="2" fill="#d4a017"/>',
        "backpack": '<rect x="34" y="28" width="60" height="72" rx="14" fill="#2f6b45"/><rect x="48" y="48" width="32" height="22" rx="4" fill="#d4a017"/><path d="M42 28 Q40 16 52 18 M86 28 Q88 16 76 18" stroke="#2f6b45" stroke-width="5" fill="none"/>',
        "suitcase": '<rect x="24" y="36" width="80" height="58" rx="8" fill="#243656"/><rect x="52" y="24" width="24" height="14" rx="4" fill="#9aa3b2"/><rect x="24" y="60" width="80" height="6" fill="#1b2430"/>',
        "chair": '<rect x="34" y="20" width="60" height="40" rx="6" fill="#8a5a32"/><rect x="30" y="60" width="68" height="12" rx="3" fill="#6a3e24"/><rect x="36" y="72" width="10" height="36" fill="#6a3e24"/><rect x="82" y="72" width="10" height="36" fill="#6a3e24"/>',
        "table": '<rect x="16" y="40" width="96" height="14" rx="3" fill="#8a5a32"/><rect x="24" y="54" width="10" height="50" fill="#6a3e24"/><rect x="94" y="54" width="10" height="50" fill="#6a3e24"/>',
        "sofa": '<rect x="14" y="48" width="100" height="36" rx="10" fill="#4f8fd6"/><rect x="14" y="36" width="18" height="40" rx="8" fill="#3b73b0"/><rect x="96" y="36" width="18" height="40" rx="8" fill="#3b73b0"/><rect x="28" y="42" width="72" height="18" rx="8" fill="#6aa3e0"/>',
        "bed": '<rect x="12" y="50" width="104" height="36" rx="6" fill="#d46a8a"/><rect x="12" y="40" width="36" height="20" rx="6" fill="#f7f4ee"/><rect x="12" y="86" width="10" height="16" fill="#6a3e24"/><rect x="106" y="86" width="10" height="16" fill="#6a3e24"/>',
        "bench": '<rect x="16" y="48" width="96" height="14" rx="4" fill="#8a5a32"/><rect x="16" y="30" width="96" height="14" rx="4" fill="#a56b3c"/><rect x="24" y="62" width="10" height="40" fill="#6a3e24"/><rect x="94" y="62" width="10" height="40" fill="#6a3e24"/>',
        "desk": '<rect x="18" y="46" width="92" height="12" rx="2" fill="#c9845a"/><rect x="24" y="58" width="8" height="44" fill="#8a5a32"/><rect x="96" y="58" width="8" height="44" fill="#8a5a32"/><rect x="30" y="28" width="28" height="18" fill="#f7f4ee"/>',
        "blackboard": '<rect x="14" y="20" width="100" height="70" rx="4" fill="#1f3d32"/><rect x="18" y="24" width="92" height="62" fill="#24483a"/><rect x="14" y="90" width="100" height="8" fill="#8a5a32"/><path d="M30 48 H70" stroke="#d9e4d8" stroke-width="2"/>',
        "chalk": '<rect x="30" y="56" width="68" height="10" rx="4" fill="#f7f4ee"/><rect x="30" y="56" width="10" height="10" fill="#d9dee8"/>',
        "globe": '<circle cx="64" cy="54" r="28" fill="#4f8fd6"/><path d="M40 54 Q64 40 88 54 Q64 68 40 54" fill="#2f6b45"/><rect x="60" y="82" width="8" height="18" fill="#6b7280"/><rect x="46" y="98" width="36" height="8" rx="2" fill="#6b7280"/>',
        "car": '<rect x="16" y="48" width="96" height="28" rx="10" fill="#e36b5c"/><rect x="34" y="32" width="52" height="22" rx="6" fill="#9ad7ea"/><circle cx="38" cy="78" r="10" fill="#1f2430"/><circle cx="90" cy="78" r="10" fill="#1f2430"/><circle cx="38" cy="78" r="4" fill="#9aa3b2"/><circle cx="90" cy="78" r="4" fill="#9aa3b2"/>',
        "bike": '<circle cx="36" cy="74" r="18" fill="none" stroke="#2c313c" stroke-width="5"/><circle cx="92" cy="74" r="18" fill="none" stroke="#2c313c" stroke-width="5"/><path d="M36 74 L60 40 L92 74 M60 40 L70 74" stroke="#e36b5c" stroke-width="5" fill="none"/><circle cx="60" cy="40" r="4" fill="#2c313c"/>',
        "scooter": '<circle cx="34" cy="80" r="12" fill="#1f2430"/><circle cx="94" cy="80" r="12" fill="#1f2430"/><path d="M34 80 H80 L94 50" stroke="#1f9a96" stroke-width="7" fill="none" stroke-linecap="round"/><rect x="86" y="28" width="8" height="28" rx="2" fill="#2c313c"/><rect x="78" y="24" width="24" height="8" rx="2" fill="#2c313c"/>',
        "bus": '<rect x="12" y="30" width="104" height="48" rx="8" fill="#d4a017"/><rect x="20" y="38" width="24" height="18" rx="2" fill="#9ad7ea"/><rect x="50" y="38" width="24" height="18" rx="2" fill="#9ad7ea"/><rect x="80" y="38" width="24" height="18" rx="2" fill="#9ad7ea"/><circle cx="36" cy="82" r="9" fill="#1f2430"/><circle cx="92" cy="82" r="9" fill="#1f2430"/>',
        "plant": '<path d="M46 78 L82 78 L76 108 L52 108 Z" fill="#c9845a"/><ellipse cx="50" cy="58" rx="18" ry="22" fill="#2f6b45"/><ellipse cx="78" cy="54" rx="18" ry="24" fill="#3f8f4a"/><ellipse cx="64" cy="46" rx="16" ry="20" fill="#246338"/>',
        "tree": '<rect x="56" y="78" width="16" height="36" fill="#8a5a32"/><circle cx="64" cy="52" r="32" fill="#2f6b45"/><circle cx="46" cy="62" r="18" fill="#3f8f4a"/><circle cx="82" cy="60" r="18" fill="#246338"/>',
        "flower": '<path d="M50 78 L78 78 L74 104 L54 104 Z" fill="#c9845a"/><circle cx="64" cy="50" r="16" fill="#d46a8a"/><circle cx="64" cy="50" r="6" fill="#d4a017"/><rect x="62" y="64" width="4" height="16" fill="#2f6b45"/>',
        "apple": '<circle cx="64" cy="68" r="26" fill="#d64545"/><ellipse cx="54" cy="58" rx="8" ry="5" fill="#ef7a7a" opacity="0.7"/><rect x="62" y="30" width="5" height="14" fill="#2f6b45"/><ellipse cx="74" cy="36" rx="8" ry="4" fill="#3f8f4a"/>',
        "banana": '<path d="M30 70 Q64 18 100 62 Q70 82 30 70 Z" fill="#e0c15a"/><path d="M38 68 Q64 30 92 62" stroke="#c9a227" fill="none"/>',
        "sandwich": '<path d="M24 70 L64 28 L104 70 Z" fill="#e0b15a"/><rect x="28" y="68" width="72" height="10" fill="#2f6b45"/><rect x="30" y="78" width="68" height="10" fill="#e0b15a"/>',
        "cocoa": '<rect x="40" y="40" width="44" height="50" rx="8" fill="#f7f4ee"/><rect x="44" y="48" width="36" height="18" fill="#6a3e24"/><path d="M84 50 Q102 62 84 74" stroke="#f7f4ee" stroke-width="6" fill="none"/><path d="M52 28 Q56 18 60 28 M68 26 Q72 16 76 26" stroke="#d9dee8" fill="none"/>',
        "tea": '<ellipse cx="60" cy="78" rx="28" ry="12" fill="#e6e0d4"/><rect x="38" y="42" width="44" height="34" rx="6" fill="#f7f4ee"/><path d="M82 50 Q98 60 82 70" stroke="#f7f4ee" stroke-width="5" fill="none"/><ellipse cx="60" cy="46" rx="18" ry="6" fill="#c9845a"/>',
        "water": '<rect x="46" y="28" width="36" height="68" rx="6" fill="#9ad7ea"/><rect x="50" y="48" width="28" height="40" fill="#6fb7d6" opacity="0.7"/>',
        "cup": '<rect x="40" y="40" width="44" height="42" rx="8" fill="#f7f4ee"/><path d="M84 50 Q100 62 84 74" stroke="#d9dee8" stroke-width="6" fill="none"/>',
        "plate": '<ellipse cx="64" cy="64" rx="42" ry="18" fill="#f7f4ee"/><ellipse cx="64" cy="64" rx="28" ry="10" fill="#e6e0d4"/>',
        "bottle": '<rect x="52" y="34" width="24" height="64" rx="8" fill="#4f8fd6"/><rect x="56" y="18" width="16" height="18" rx="3" fill="#243656"/>',
        "lamp": '<polygon points="36,54 92,54 80,22 48,22" fill="#d4a017"/><rect x="58" y="54" width="12" height="42" fill="#6b7280"/><ellipse cx="64" cy="100" rx="24" ry="8" fill="#4b5563"/>',
        "stapler": '<rect x="28" y="48" width="72" height="18" rx="4" fill="#e36b5c"/><rect x="28" y="66" width="72" height="12" rx="3" fill="#9aa3b2"/>',
        "folder": '<path d="M20 40 H52 L60 50 H108 V96 H20 Z" fill="#d4a017"/><path d="M20 50 H108 V96 H20 Z" fill="#e0b15a"/>',
        "printer": '<rect x="24" y="44" width="80" height="44" rx="6" fill="#9aa3b2"/><rect x="36" y="24" width="56" height="24" fill="#f7f4ee"/><rect x="40" y="78" width="48" height="10" fill="#d9dee8"/>',
        "clock": '<circle cx="64" cy="60" r="34" fill="#f7f4ee" stroke="#2c313c" stroke-width="5"/><path d="M64 60 V38 M64 60 L82 70" stroke="#2c313c" stroke-width="3" stroke-linecap="round"/><circle cx="64" cy="60" r="3" fill="#2c313c"/>',
        "pan": '<ellipse cx="56" cy="68" rx="32" ry="18" fill="#4b5563"/><ellipse cx="56" cy="66" rx="24" ry="12" fill="#6b7280"/><rect x="84" y="60" width="30" height="8" rx="3" fill="#2c313c"/>',
        "pot": '<rect x="34" y="48" width="60" height="40" rx="8" fill="#9aa3b2"/><rect x="28" y="42" width="72" height="10" rx="3" fill="#6b7280"/><rect x="20" y="56" width="12" height="8" rx="2" fill="#6b7280"/><rect x="96" y="56" width="12" height="8" rx="2" fill="#6b7280"/>',
        "fridge": '<rect x="36" y="12" width="56" height="104" rx="6" fill="#d9e4f2"/><rect x="36" y="58" width="56" height="4" fill="#9aa3b2"/><rect x="80" y="28" width="6" height="18" rx="2" fill="#6b7280"/>',
        "stove": '<rect x="22" y="36" width="84" height="60" rx="6" fill="#4b5563"/><circle cx="46" cy="58" r="10" fill="#1f2430"/><circle cx="82" cy="58" r="10" fill="#1f2430"/><rect x="30" y="78" width="68" height="10" fill="#2c313c"/>',
        "cricket_bat": '<rect x="56" y="14" width="18" height="72" rx="6" fill="#e0b15a"/><rect x="60" y="84" width="10" height="28" rx="3" fill="#6a3e24"/>',
        "cricket_ball": '<circle cx="64" cy="64" r="24" fill="#b42318"/><path d="M44 64 Q64 50 84 64" stroke="#f7f4ee" fill="none" stroke-width="2"/><path d="M44 64 Q64 78 84 64" stroke="#f7f4ee" fill="none" stroke-width="2"/>',
        "football": '<circle cx="64" cy="64" r="28" fill="#f7f4ee" stroke="#1f2430" stroke-width="3"/><polygon points="64,48 76,58 72,72 56,72 52,58" fill="#1f2430"/>',
        "basketball": '<circle cx="64" cy="64" r="28" fill="#d4762d"/><path d="M36 64 H92 M64 36 V92 M44 44 Q64 64 44 84 M84 44 Q64 64 84 84" stroke="#1f2430" stroke-width="2" fill="none"/>',
        "umbrella": '<path d="M18 64 Q64 8 110 64 Z" fill="#4f8fd6"/><path d="M18 64 Q40 52 64 64 Q88 52 110 64" fill="#3b73b0"/><rect x="62" y="64" width="5" height="42" fill="#2c313c"/><path d="M67 106 Q78 112 72 118" stroke="#2c313c" fill="none"/>',
        "money": '<rect x="22" y="40" width="84" height="44" rx="4" fill="#2f6b45"/><circle cx="64" cy="62" r="12" fill="#d4a017"/><rect x="30" y="48" width="12" height="8" fill="#d4a017"/>',
        "gift": '<rect x="30" y="50" width="68" height="48" rx="4" fill="#e36b5c"/><rect x="58" y="50" width="12" height="48" fill="#d4a017"/><rect x="30" y="66" width="68" height="10" fill="#d4a017"/><path d="M64 50 Q50 30 40 46 Q54 50 64 50 Q74 50 88 46 Q78 30 64 50" fill="#d46a8a"/>',
        "balloon": '<ellipse cx="64" cy="48" rx="24" ry="30" fill="#d46a8a"/><polygon points="64,78 58,86 70,86" fill="#d46a8a"/><path d="M64 86 Q72 104 60 118" stroke="#2c313c" fill="none"/>',
        "key": '<circle cx="44" cy="64" r="16" fill="none" stroke="#d4a017" stroke-width="7"/><rect x="58" y="60" width="42" height="8" fill="#d4a017"/><rect x="88" y="60" width="6" height="16" fill="#d4a017"/>',
        "boat": '<path d="M28 78 L64 28 L100 78 Z" fill="#f7f4ee"/><path d="M64 28 L64 78 L100 78 Z" fill="#d9dee8"/><path d="M22 82 H106 L94 100 H34 Z" fill="#4f8fd6"/>',
        "guitar": '<ellipse cx="58" cy="82" rx="26" ry="30" fill="#c9845a"/><circle cx="58" cy="82" r="8" fill="#6a3e24"/><rect x="72" y="16" width="10" height="56" fill="#6a3e24"/><rect x="68" y="12" width="18" height="12" rx="2" fill="#8a5a32"/>',
        "paintbrush": '<rect x="58" y="18" width="12" height="62" rx="3" fill="#8a5a32"/><rect x="54" y="78" width="20" height="28" rx="4" fill="#4f8fd6"/>',
        "scissors": '<circle cx="44" cy="82" r="13" fill="none" stroke="#6b7280" stroke-width="4"/><circle cx="84" cy="82" r="13" fill="none" stroke="#6b7280" stroke-width="4"/><path d="M50 72 L86 26 M78 72 L42 26" stroke="#9aa3b2" stroke-width="4"/>',
        "mailbox": '<rect x="38" y="40" width="52" height="38" rx="8" fill="#4f8fd6"/><rect x="46" y="52" width="36" height="6" fill="#243656"/><rect x="60" y="78" width="8" height="30" fill="#6b7280"/>',
        "streetlamp": '<rect x="60" y="36" width="8" height="78" fill="#6b7280"/><rect x="42" y="20" width="44" height="18" rx="4" fill="#d4a017"/><ellipse cx="64" cy="30" rx="10" ry="6" fill="#ffe08a"/>',
        "kite": '<polygon points="64,14 104,58 64,102 24,58" fill="#e36b5c"/><path d="M64 14 V102 M24 58 H104" stroke="#f3d27a" stroke-width="2"/><path d="M64 102 Q82 114 70 124" stroke="#2c313c" fill="none"/>',
        "cone": '<polygon points="64,16 98,104 30,104" fill="#e3922d"/><rect x="46" y="58" width="36" height="10" fill="#f7f4ee"/><rect x="26" y="104" width="76" height="10" rx="2" fill="#2c313c"/>',
    }
    body = drawers.get(prop_id, '<rect x="30" y="30" width="68" height="68" rx="10" fill="#4f8fd6"/>')
    return _prop_wrap(body)


def _bg_shell(sky_top: str, sky_bot: str, ground: str, extras: str) -> str:
    return svg_doc(
        1920,
        1080,
        f"""
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="{sky_top}"/>
            <stop offset="1" stop-color="{sky_bot}"/>
          </linearGradient>
        </defs>
        <rect width="1920" height="1080" fill="url(#sky)"/>
        {extras}
        <rect y="820" width="1920" height="260" fill="{ground}"/>
        """,
    )


def background_svg(bg_id: str) -> str:
    scenes = {
        "park": _bg_shell(
            "#7ec4e8",
            "#bae0a8",
            "#4a8c48",
            """
            <circle cx="1580" cy="180" r="100" fill="#ffe278"/>
            <ellipse cx="960" cy="900" rx="760" ry="180" fill="#5ca856"/>
            <polygon points="0,860 420,700 780,860" fill="#408044"/>
            <rect x="860" y="640" width="40" height="220" fill="#6e4a2a"/>
            <ellipse cx="880" cy="610" rx="120" ry="110" fill="#2e7a3a"/>
            <ellipse cx="1530" cy="760" rx="70" ry="50" fill="#34823e"/>
            <rect x="1518" y="760" width="24" height="80" fill="#78502e"/>
            """,
        ),
        "living_room": _bg_shell(
            "#d6ba9a",
            "#a88468",
            "#7a523a",
            """
            <rect x="180" y="180" width="440" height="340" fill="#a8cee0"/>
            <rect x="200" y="200" width="400" height="300" fill="#78b0cc"/>
            <rect x="380" y="200" width="20" height="300" fill="#d6ba9a"/>
            <rect x="200" y="340" width="400" height="20" fill="#d6ba9a"/>
            <rect x="980" y="620" width="700" height="240" rx="24" fill="#5c4056"/>
            <rect x="1020" y="560" width="260" height="140" rx="18" fill="#7a546c"/>
            <rect x="1320" y="560" width="320" height="140" rx="18" fill="#7a546c"/>
            <rect x="240" y="560" width="280" height="200" fill="#563a2a"/>
            <ellipse cx="380" cy="540" rx="80" ry="40" fill="#e8c460"/>
            """,
        ),
        "classroom": _bg_shell(
            "#e8e0ce",
            "#c4baa4",
            "#966e4e",
            """
            <rect x="360" y="140" width="1200" height="480" fill="#2e5c48"/>
            <rect x="390" y="170" width="1140" height="420" fill="#264e3e"/>
            <rect x="200" y="700" width="320" height="160" fill="#a87a4e"/>
            <rect x="1400" y="700" width="320" height="160" fill="#a87a4e"/>
            <rect x="80" y="180" width="180" height="340" fill="#a8cee0"/>
            <path d="M520 280 H900" stroke="#d9e4d8" stroke-width="8"/>
            """,
        ),
        "rooftop": _bg_shell(
            "#121838",
            "#302a56",
            "#2a2834",
            """
            <circle cx="1630" cy="150" r="70" fill="#ece8c4"/>
            <circle cx="180" cy="90" r="3" fill="#e6e6ff"/>
            <circle cx="420" cy="140" r="3" fill="#e6e6ff"/>
            <circle cx="760" cy="70" r="3" fill="#e6e6ff"/>
            <circle cx="1100" cy="110" r="3" fill="#e6e6ff"/>
            <rect x="80" y="480" width="160" height="280" fill="#242a48"/>
            <rect x="280" y="400" width="180" height="360" fill="#1c2240"/>
            <rect x="520" y="520" width="160" height="240" fill="#282e4e"/>
            <rect x="760" y="360" width="180" height="400" fill="#181e3a"/>
            <rect x="1040" y="460" width="170" height="300" fill="#222846"/>
            <rect x="1300" y="390" width="180" height="370" fill="#1e2442"/>
            <rect x="1560" y="500" width="160" height="260" fill="#262c4c"/>
            """,
        ),
        "studio": _bg_shell(
            "#303444",
            "#1c1e28",
            "#242632",
            '<ellipse cx="960" cy="540" rx="400" ry="450" fill="#3e4458"/>',
        ),
        "beach": _bg_shell(
            "#76c4e8",
            "#f6d696",
            "#e8ce96",
            """
            <circle cx="1590" cy="160" r="90" fill="#ffe278"/>
            <rect y="620" width="1920" height="200" fill="#409cc4"/>
            <path d="M0 700 Q400 660 900 720 T1920 710 V820 H0 Z" fill="#56b0ce"/>
            <ellipse cx="330" cy="900" rx="90" ry="40" fill="#d6ba80"/>
            """,
        ),
        "forest": _bg_shell(
            "#5c9470",
            "#244834",
            "#3e5c36",
            """
            <rect x="130" y="520" width="30" height="300" fill="#5c3e26"/>
            <polygon points="80,620 145,280 210,620" fill="#22603a"/>
            <rect x="430" y="480" width="30" height="340" fill="#5c3e26"/>
            <polygon points="370,600 445,220 520,600" fill="#2e7644"/>
            <rect x="860" y="500" width="30" height="320" fill="#5c3e26"/>
            <polygon points="800,610 875,260 950,610" fill="#22603a"/>
            <rect x="1280" y="470" width="30" height="350" fill="#5c3e26"/>
            <polygon points="1220,590 1295,210 1370,590" fill="#2e7644"/>
            <rect x="1640" y="510" width="30" height="310" fill="#5c3e26"/>
            <polygon points="1580,620 1655,270 1730,620" fill="#22603a"/>
            """,
        ),
        "cafe": _bg_shell(
            "#563a30",
            "#30221e",
            "#5c3e2e",
            """
            <rect x="120" y="160" width="400" height="360" fill="#a8cee0"/>
            <rect x="140" y="180" width="360" height="320" fill="#78a8c4"/>
            <rect x="700" y="620" width="520" height="240" rx="20" fill="#7a4e36"/>
            <ellipse cx="870" cy="600" rx="50" ry="40" fill="#e8d6ba"/>
            <ellipse cx="1030" cy="600" rx="50" ry="40" fill="#e8d6ba"/>
            <rect x="1480" y="220" width="280" height="300" fill="#3e2a24"/>
            <rect x="1500" y="250" width="240" height="50" fill="#e8bc60"/>
            """,
        ),
        "bedroom": _bg_shell(
            "#f0dce8",
            "#d4b4c4",
            "#b88878",
            """
            <rect x="220" y="520" width="720" height="280" rx="16" fill="#d46a8a"/>
            <rect x="220" y="470" width="180" height="80" rx="14" fill="#f7f4ee"/>
            <rect x="1280" y="180" width="360" height="280" fill="#a8cee0"/>
            <rect x="1180" y="560" width="220" height="180" fill="#8a5a32"/>
            <circle cx="1290" cy="540" r="36" fill="#e8c460"/>
            """,
        ),
        "kitchen": _bg_shell(
            "#f4ead8",
            "#d8c4a4",
            "#c4a078",
            """
            <rect x="80" y="220" width="420" height="420" fill="#d9e4f2"/>
            <rect x="80" y="420" width="420" height="12" fill="#9aa3b2"/>
            <rect x="620" y="520" width="1100" height="40" fill="#8a5a32"/>
            <rect x="700" y="300" width="280" height="220" fill="#4b5563"/>
            <circle cx="780" cy="380" r="28" fill="#1f2430"/>
            <circle cx="900" cy="380" r="28" fill="#1f2430"/>
            <rect x="1200" y="280" width="220" height="240" fill="#f7f4ee"/>
            """,
        ),
        "office": _bg_shell(
            "#dce6f2",
            "#b7c4d6",
            "#8b93a1",
            """
            <rect x="140" y="160" width="520" height="320" fill="#9ad7ea"/>
            <rect x="160" y="180" width="480" height="280" fill="#6fb7d6"/>
            <rect x="200" y="620" width="520" height="28" fill="#8a5a32"/>
            <rect x="240" y="648" width="24" height="160" fill="#6a3e24"/>
            <rect x="640" y="648" width="24" height="160" fill="#6a3e24"/>
            <rect x="1180" y="240" width="420" height="280" fill="#2c313c"/>
            <rect x="1220" y="280" width="340" height="180" fill="#7ec8e3"/>
            """,
        ),
        "street": _bg_shell(
            "#8ec4ea",
            "#c5d4e4",
            "#5c616b",
            """
            <rect x="80" y="220" width="280" height="600" fill="#c9845a"/>
            <rect x="420" y="160" width="240" height="660" fill="#8a5a32"/>
            <rect x="1280" y="180" width="260" height="640" fill="#a86b45"/>
            <rect x="1600" y="240" width="220" height="580" fill="#c9845a"/>
            <rect x="0" y="860" width="1920" height="40" fill="#3a3f48"/>
            <rect x="140" y="280" width="50" height="60" fill="#9ad7ea"/>
            <rect x="220" y="280" width="50" height="60" fill="#9ad7ea"/>
            <rect x="140" y="380" width="50" height="60" fill="#9ad7ea"/>
            """,
        ),
        "market": _bg_shell(
            "#f2d7a2",
            "#e0b878",
            "#c9845a",
            """
            <rect x="80" y="280" width="360" height="360" fill="#e36b5c"/>
            <polygon points="60,280 260,160 460,280" fill="#8a2438"/>
            <rect x="520" y="260" width="360" height="380" fill="#d4a017"/>
            <polygon points="500,260 700,140 900,260" fill="#a86b12"/>
            <rect x="980" y="270" width="360" height="370" fill="#1f9a96"/>
            <polygon points="960,270 1160,150 1360,270" fill="#165e5c"/>
            <rect x="1440" y="290" width="360" height="350" fill="#4f8fd6"/>
            <polygon points="1420,290 1620,170 1820,290" fill="#2d4d8a"/>
            """,
        ),
        "hospital": _bg_shell(
            "#e7f2f4",
            "#c5d5d8",
            "#b7c4c8",
            """
            <rect x="180" y="420" width="520" height="280" rx="12" fill="#f7f4ee"/>
            <rect x="220" y="380" width="160" height="50" rx="10" fill="#d9e4f2"/>
            <rect x="980" y="180" width="120" height="120" fill="#e36b5c"/>
            <rect x="1024" y="140" width="32" height="200" fill="#e36b5c"/>
            <rect x="1220" y="360" width="420" height="280" fill="#d9e4f2"/>
            """,
        ),
        "shop": _bg_shell(
            "#f6ead8",
            "#d2b48c",
            "#b08968",
            """
            <rect x="80" y="140" width="520" height="520" fill="#f7f4ee"/>
            <rect x="120" y="200" width="140" height="180" fill="#e36b5c"/>
            <rect x="300" y="200" width="140" height="180" fill="#4f8fd6"/>
            <rect x="120" y="420" width="140" height="180" fill="#d4a017"/>
            <rect x="300" y="420" width="140" height="180" fill="#2f6b45"/>
            <rect x="1100" y="220" width="620" height="80" fill="#8a2438"/>
            <rect x="1180" y="360" width="460" height="280" fill="#d4a017"/>
            """,
        ),
        "village": _bg_shell(
            "#9ecceb",
            "#d7e6c8",
            "#c2b280",
            """
            <rect x="180" y="420" width="360" height="280" fill="#c9845a"/>
            <polygon points="150,420 360,260 570,420" fill="#8a2438"/>
            <rect x="320" y="540" width="70" height="160" fill="#6a3e24"/>
            <rect x="1280" y="460" width="320" height="240" fill="#d2b48c"/>
            <polygon points="1250,460 1440,320 1630,460" fill="#a86b45"/>
            <rect x="860" y="560" width="28" height="180" fill="#6a3e24"/>
            <ellipse cx="874" cy="520" rx="70" ry="60" fill="#2f6b45"/>
            """,
        ),
        "city_night": _bg_shell(
            "#0d1224",
            "#1a2340",
            "#151b2e",
            """
            <circle cx="1640" cy="140" r="48" fill="#f2f0ea"/>
            <rect x="80" y="280" width="220" height="540" fill="#243656"/>
            <rect x="360" y="180" width="260" height="640" fill="#1d2744"/>
            <rect x="700" y="320" width="200" height="500" fill="#243656"/>
            <rect x="980" y="220" width="240" height="600" fill="#1d2744"/>
            <rect x="1320" y="260" width="220" height="560" fill="#243656"/>
            <rect x="1600" y="200" width="240" height="620" fill="#1d2744"/>
            <rect x="120" y="340" width="28" height="36" fill="#e8c460"/>
            <rect x="180" y="340" width="28" height="36" fill="#e8c460"/>
            <rect x="420" y="260" width="28" height="36" fill="#e8c460"/>
            <rect x="1040" y="300" width="28" height="36" fill="#e8c460"/>
            """,
        ),
        "playground": _bg_shell(
            "#8fd0ea",
            "#c8e4b0",
            "#d4a85a",
            """
            <rect x="280" y="420" width="24" height="320" fill="#6b7280"/>
            <rect x="280" y="420" width="280" height="18" fill="#e36b5c"/>
            <rect x="536" y="420" width="24" height="320" fill="#6b7280"/>
            <circle cx="1280" cy="700" r="70" fill="#4f8fd6"/>
            <rect x="1500" y="520" width="180" height="24" fill="#d4a017"/>
            <rect x="1500" y="520" width="18" height="220" fill="#6b7280"/>
            <rect x="1662" y="520" width="18" height="220" fill="#6b7280"/>
            """,
        ),
        "library": _bg_shell(
            "#efe4cf",
            "#d2b48c",
            "#8a5a32",
            """
            <rect x="80" y="120" width="140" height="700" fill="#8a5a32"/>
            <rect x="250" y="120" width="140" height="700" fill="#6a3e24"/>
            <rect x="1530" y="120" width="140" height="700" fill="#8a5a32"/>
            <rect x="1700" y="120" width="140" height="700" fill="#6a3e24"/>
            <rect x="100" y="180" width="100" height="18" fill="#e36b5c"/>
            <rect x="100" y="220" width="100" height="18" fill="#4f8fd6"/>
            <rect x="270" y="180" width="100" height="18" fill="#d4a017"/>
            <rect x="700" y="620" width="520" height="28" fill="#6a3e24"/>
            """,
        ),
        "garden": _bg_shell(
            "#9fd4ef",
            "#c8e4b0",
            "#6aaa58",
            """
            <circle cx="280" cy="700" r="70" fill="#d46a8a"/>
            <circle cx="420" cy="740" r="54" fill="#e36b5c"/>
            <circle cx="540" cy="710" r="48" fill="#d4a017"/>
            <rect x="1480" y="480" width="28" height="280" fill="#8a5a32"/>
            <circle cx="1494" cy="430" r="90" fill="#2f6b45"/>
            <rect x="0" y="860" width="1920" height="40" fill="#c2b280"/>
            """,
        ),
        "station": _bg_shell(
            "#d5dde8",
            "#b7c0cc",
            "#8b93a1",
            """
            <rect x="200" y="220" width="1520" height="280" fill="#f7f4ee"/>
            <rect x="0" y="760" width="1920" height="40" fill="#6b7280"/>
            <rect x="0" y="820" width="1920" height="18" fill="#4b5563"/>
            <rect x="280" y="280" width="180" height="140" fill="#9ad7ea"/>
            <rect x="520" y="280" width="180" height="140" fill="#9ad7ea"/>
            <rect x="240" y="640" width="1440" height="80" fill="#d4a017"/>
            """,
        ),
        "courtyard": _bg_shell(
            "#f0d9b5",
            "#e0c49a",
            "#c9a27a",
            """
            <rect x="240" y="180" width="1440" height="420" fill="#f7f4ee"/>
            <rect x="280" y="220" width="200" height="280" fill="#a8cee0"/>
            <rect x="1440" y="220" width="200" height="280" fill="#a8cee0"/>
            <circle cx="960" cy="760" r="110" fill="#4f8fd6"/>
            <circle cx="960" cy="760" r="70" fill="#6fb7d6"/>
            """,
        ),
    }
    return scenes.get(bg_id, scenes["studio"])
