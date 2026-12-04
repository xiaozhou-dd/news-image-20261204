#!/usr/bin/env python3
"""Emit the competition entry image.

Reads entry.jpg from this directory — the front page summarising the
world news of Friday 4 December 2026 — and writes its bytes unchanged
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Only the standard library is used. No network access, no randomness:
running it twice produces identical output bytes. The output file is
named entry.png although the bytes are JPEG; the bounty rules tell
PNG and JPEG apart by their leading bytes, so the name does not matter.

Usage: python3 main.py
"""

import os
import sys
from pathlib import Path


def run() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.jpg"
    try:
        payload = source.read_bytes()
    except OSError as err:
        print(f"error: cannot read {source}: {err}", file=sys.stderr)
        return 1
    if not payload:
        print(f"error: {source} is empty", file=sys.stderr)
        return 1
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "entry.png").write_bytes(payload)
    return 0


if __name__ == "__main__":
    sys.exit(run())
