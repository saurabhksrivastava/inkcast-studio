from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("INKCAST_ROOT", str(ROOT))
os.environ.setdefault("INKCAST_DATA", str(ROOT / "data" / "test-data"))
