#!/usr/bin/env python3
"""SimpleMatch baseline (paper Section 3.1), applied to saved raw-model blocks.

For each group, take the injective image->caption assignment with the largest
total raw similarity and output a 0/1 block with ones on that assignment.
This is the score a model gets after being overfit to its own induced group
matching (GroupScore = 1 exactly when the induced matching is correct), with
the finetuning step replaced by its idealised outcome. No labels are used.

Usage: python3 baseline/simplematch.py SRC_METHOD_DIR DST_ROOT DST_METHOD_NAME
  SRC_METHOD_DIR  e.g. method_outputs/raw_siglip-b16-224 (holds <task>/<run>.json)
"""

from __future__ import annotations

import json
import sys
from itertools import permutations
from pathlib import Path


def match_block(block):
    m, n = len(block), len(block[0])
    best = max(permutations(range(n), m), key=lambda p: sum(block[i][p[i]] for i in range(m)))
    return [[1.0 if j == best[i] else 0.0 for j in range(n)] for i in range(m)]


def main() -> None:
    src, dst_root, name = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    for path in sorted(src.glob("*/*.json")):
        payload = json.loads(path.read_text())
        payload["blocks"] = [match_block(b) for b in payload["blocks"]]
        payload["method"] = name
        payload.setdefault("config", {})["postprocess"] = "simplematch"
        out = dst_root / name / payload["task"] / path.name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload))
        print(f"[simplematch] {path} -> {out}")


if __name__ == "__main__":
    main()
