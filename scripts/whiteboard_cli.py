#!/usr/bin/env python3
"""Run the whiteboard renderer bundled with this Skill."""

from __future__ import annotations

import sys
from pathlib import Path


VENDOR_DIR = Path(__file__).resolve().parent / "vendor"


def main() -> int:
    sys.path.insert(0, str(VENDOR_DIR))
    from whiteboard_skill.cli import main as engine_main

    return int(engine_main())


if __name__ == "__main__":
    raise SystemExit(main())
