#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "InkCast Studio setup"

need() {
  command -v "$1" >/dev/null 2>&1 || { echo "Missing $1. $2"; exit 1; }
}

need python3 "Install Python 3.10+."
need node "Install Node.js 20+."
need npm "Install npm."

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "FFmpeg missing; setup will try to install or download a portable copy."
fi
if ! command -v espeak-ng >/dev/null 2>&1 && ! command -v espeak >/dev/null 2>&1; then
  echo "eSpeak NG missing; setup will try to install it."
fi

python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt

if [ ! -f assets/characters/lila/preview.png ]; then
  python scripts/generate_assets.py
fi

npm install --ignore-scripts=false || npm install --ignore-scripts
node scripts/ensure-electron.js
npm run build

export INKCAST_ROOT="$ROOT"
export PYTHONPATH="$ROOT/backend"
python -m studio setup

echo "Setup complete. Run ./scripts/launch.sh"
