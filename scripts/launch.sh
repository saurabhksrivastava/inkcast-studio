#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export INKCAST_ROOT="$ROOT"
export PYTHONPATH="$ROOT/backend"
if [ ! -f dist/index.html ]; then
  npm run build
fi
npx electron .
