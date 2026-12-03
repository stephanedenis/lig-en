#!/usr/bin/env python3
"""Entry point: python3 tools/build.py."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ligen.build import main  # noqa: E402

if __name__ == "__main__":
    main()
