# InkCast Studio

Offline desktop studio that turns written scenario scripts into voiced, animated 2D cartoon videos.

Author: Saurabh Kumar Srivastava  
Repository: https://github.com/saurabhksrivastava/inkcast-studio

Everything runs on your computer. There are no cloud APIs and no telemetry. A one-time setup downloads open-source model weights; after that the app works without internet.

## Hardware

- Windows 10/11 (primary), plus macOS and Linux
- 8 GB RAM, CPU only
- GPU optional (ONNX Runtime uses CUDA when a compatible GPU is present)
- About 1.5 GB free disk for models and tools
- Python 3.10+ and Node.js 20+. Setup installs FFmpeg and eSpeak NG when they are missing.

## Windows install

1. Install [Python 3.10+](https://www.python.org/downloads/) and [Node.js 20+](https://nodejs.org/). Node.js is only needed when running from source.
2. Double-click `setup.bat` (or run `powershell -ExecutionPolicy Bypass -File scripts\setup.ps1`).
3. Double-click `launch.bat`.

Setup creates a local virtualenv, installs Python and Node packages, repairs Electron if npm blocked install scripts, installs FFmpeg and eSpeak NG through winget or a portable copy, builds the UI, and downloads Kokoro, Piper, and Rhubarb.

### Windows installer

After setup:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build-windows.ps1
```

The NSIS installer is written to `release\`. It adds a Start Menu entry and a desktop shortcut. The target PC still needs Python 3.10+. On first launch the app creates a virtual environment in user data, installs Python packages, downloads models, and shows a progress window. Startup errors appear in a dialog.

Projects, the Python virtual environment, and downloaded models live in the Electron user-data folder (`%APPDATA%\InkCast Studio` on Windows). Installing a newer version replaces the application files and keeps that user data.

## Updates

The installed app checks the latest GitHub Release on startup. You can also use **Help → Check for updates** or the **Check for updates** button in Settings.

If a newer version is published, the app shows **Update available vX.Y.Z** with the release notes, a **Download** button, a progress bar, and **Install/Restart** after the download finishes.

This repository is private, so GitHub Releases need a token:

1. Create a GitHub personal access token with `repo` scope (or fine-grained access to `saurabhksrivastava/inkcast-studio` with Contents: Read).
2. Open **Settings** in InkCast Studio and paste the token into **GH_TOKEN**.
3. Save settings. The token stays in local `settings.json` and is used only to read private releases.

If you later make https://github.com/saurabhksrivastava/inkcast-studio public, users can leave **GH_TOKEN** empty. Public releases do not need a token.

## Release process

1. Bump the version in `package.json` and `backend/studio/__init__.py` (for example `1.1.0` → `1.1.1`).
2. Commit the version bump.
3. Tag the commit `vX.Y.Z` to match that version, for example `v1.1.1`.
4. Push the commit and the tag:

```bash
git push origin main
git push origin v1.1.1
```

The `Release` GitHub Action builds the NSIS installer on Windows and publishes a GitHub Release that includes `latest.yml`, `InkCast-Studio-Setup-X.Y.Z.exe`, and the `.exe.blockmap`. Installed copies then see the update prompt.

## macOS / Linux

```bash
chmod +x scripts/setup.sh scripts/launch.sh
./scripts/setup.sh
./scripts/launch.sh
```

Debian/Ubuntu packages: `python3 python3-venv ffmpeg espeak-ng nodejs npm`.

## Using the studio

1. Complete the first-run wizard if models or tools are missing.
2. Pick a template or write a multi-scene script in the right panel.
3. Build original characters from layered vector parts, or add bundled characters, backgrounds, props, music, and sound effects from the left library. You can also import your own PNG, JPG, or WebP backgrounds and props. Everything stays on disk and works offline.
4. Click **Generate voices** to synthesize speech, run lip sync, and build the timeline.
5. Preview with Play / Space. Drag clips to retime. Edit per-line voice, speed, pitch, and emotion.
6. Export MP4, WAV, MP3, PNG frames, or SRT. Subtitles can be burned in or written as SRT.

Autosave keeps a recovery snapshot. If the app closes unexpectedly, the next launch offers to restore the last session.

### Script markup

```
# Scene: Park hello
@bg park
@music park_theme 0.22
@prop bench left
@sfx splash 0.4 0.6
@camera zoom 1.0 pan 0 0

MIRA [happy] [enter left] [voice:af_heart]: Hi Jonah! {pause 0.3} Want to hear a story?
JONAH [wave] [enter right] [speed:1.05] [pitch:0.98]: Sure.

# Scene: Cafe
@bg cafe
LILA [happy]: Cocoa is ready.
```

Tags: `happy angry sad surprised neutral`, `wave point think shrug nod walk`, `enter left`, `exit right`, `voice:`, `engine:`, `speed:`, `pitch:`, `pause:`.

Projects save as local JSON.

## Voices

| Engine | Default | Notes |
| --- | --- | --- |
| Kokoro-82M | Yes | CPU-friendly neural TTS |
| Piper | Fallback | Fast neural TTS (MIT 2023 binaries) |
| eSpeak NG | Non-neural | Formant synthesizer, no neural model |
| Coqui XTTS-v2 | Optional | Voice cloning; **non-commercial** CPML license |

## Keyboard

- Space: play / pause
- Ctrl+S: save
- Ctrl+Z / Ctrl+Y: undo / redo
- Ctrl+Enter: generate voices
- Ctrl+E: export
- Ctrl+, : settings

## Tests

```bash
.venv/bin/python -m pytest backend/tests
.venv/bin/python scripts/smoke_packaged.py
```

## Command line

```bash
.venv/bin/python -m studio demo --out data/exports/demo.mp4
```

## Licenses

See [docs/LICENSES.md](docs/LICENSES.md). Application code and original character/background art are MIT.
Copyright (c) 2026-2027 Saurabh Kumar Srivastava.
