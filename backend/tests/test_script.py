from studio.script_parser import parse_scenes, parse_script


SAMPLE = """
# Scene: Park hello
@bg park
@camera zoom 1.05 pan 12 -4
@music park_theme 0.2
@prop bench left
@sfx splash 0.4 0.6
MIRA [happy] [wave] [enter left] [voice:af_heart]: Hi Jonah! {pause 0.3} Ready?
JONAH [voice:am_michael] [speed:1.1] [pitch:0.98]: Always.
"""

MULTI = """
# Scene: Park
@bg park
MIRA: Hello from the park.

# Scene: Cafe
@bg cafe
@music cafe_theme 0.18
LILA [happy]: Cocoa is ready.
"""


def test_parse_directives_and_lines():
    parsed = parse_script(SAMPLE)
    assert parsed.errors == []
    assert parsed.directives.background == "park"
    assert parsed.directives.camera_zoom == 1.05
    assert parsed.directives.title == "Park hello"
    assert parsed.directives.music == "park_theme"
    assert parsed.directives.props[0]["id"] == "bench"
    assert parsed.directives.sfx[0]["id"] == "splash"
    assert len(parsed.lines) == 2
    mira = parsed.lines[0]
    assert mira.speaker == "MIRA"
    assert mira.emotion == "happy"
    assert mira.enter == "left"
    assert mira.gesture == "wave"
    assert mira.voice == "af_heart"
    assert "pause" not in mira.spoken_text.lower()
    assert mira.pause_after >= 0.3
    jonah = parsed.lines[1]
    assert jonah.speed == 1.1
    assert jonah.pitch == 0.98


def test_parse_reports_bad_lines():
    parsed = parse_script("this is not a line")
    assert parsed.errors


def test_parse_multi_scene_story():
    scenes = parse_scenes(MULTI)
    assert len(scenes) == 2
    assert scenes[0].directives.background == "park"
    assert scenes[1].directives.background == "cafe"
    assert scenes[1].directives.music == "cafe_theme"
    assert scenes[1].lines[0].speaker == "LILA"
