from pathlib import Path

from studio.lipsync import analyze_lipsync, rhubarb_bin, viseme_at
from studio.tts.base import SynthRequest
from studio.tts.espeak import EspeakEngine


def test_lipsync_returns_cues(tmp_path: Path):
    wav = tmp_path / "talk.wav"
    EspeakEngine().synthesize(SynthRequest(text="Look at the paper boat.", voice="en-us"), wav)
    result = analyze_lipsync(wav, "Look at the paper boat.")
    assert result["cues"]
    assert result["engine"] in {"rhubarb", "energy-fallback"}
    first = result["cues"][0]
    assert viseme_at(result["cues"], first["start"] + 0.001) in list("XABCDEFGH")
    if rhubarb_bin():
        assert result["engine"] == "rhubarb"
