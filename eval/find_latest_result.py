#!/usr/bin/env python3
"""Locate the newest saved result artifact without depending on method code."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("/home/user/method_outputs"))
    args = parser.parse_args()

    candidates = sorted(args.root.glob("**/*.pkl"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not candidates:
        raise SystemExit(f"No .pkl results found under {args.root}")
    print(candidates[0])


if __name__ == "__main__":
    main()
