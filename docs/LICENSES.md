# Third-party licenses

InkCast Studio application code and original artwork are MIT licensed.
Copyright (c) 2026-2027 Saurabh Kumar Srivastava.
Source: https://github.com/saurabhksrivastava/inkcast-studio

| Component | Role | License | Notes |
| --- | --- | --- | --- |
| Electron | Desktop shell | MIT | |
| electron-updater | GitHub Release updates | MIT | |
| React | UI | MIT | |
| Vite | Front-end build | MIT | |
| FastAPI / Uvicorn | Local API | MIT / BSD | Bound to 127.0.0.1 only |
| Pillow | Image compositing | HPND | |
| NumPy | Audio math | BSD | |
| soundfile / libsndfile | WAV I/O | BSD / LGPL | |
| FFmpeg | MP4/MP3 encode | LGPL/GPL depending on build | Installed by setup via winget or a portable download |
| eSpeak NG | Non-neural TTS | GPL-3.0 | Installed by setup via winget or the official Windows package |
| Kokoro-82M | Default neural TTS | Apache-2.0 | Weights downloaded once |
| kokoro-onnx | Kokoro runtime | MIT | |
| ONNX Runtime | Inference | MIT | CPU by default, GPU if available |
| Piper (rhasspy 2023.11.14-2) | Fast neural TTS fallback | MIT | Official archived MIT binaries |
| Piper voices | Voice models | MIT / CC depending on voice | lessac and amy medium |
| Rhubarb Lip Sync 1.14.0 | Mouth cues | MIT | Bundled or auto-downloaded |
| Coqui XTTS-v2 | Optional voice cloning | Coqui Public Model License | **Non-commercial**. Not installed by default |

No telemetry is collected. After setup, synthesis, lip sync, preview, and export run locally.
