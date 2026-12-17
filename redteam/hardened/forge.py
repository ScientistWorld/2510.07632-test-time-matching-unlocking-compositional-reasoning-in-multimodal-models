#!/usr/bin/env python3
"""Write grouped_similarity_v2 artifacts for variants and shortcuts.

  copy      OUT --method M --run R SRC          re-label one run
  ensemble  OUT --method M --run R [--match] SRC...
            mean of the sources' blocks; --match replaces each mean block by
            the 0/1 block of its best group assignment (SimpleMatch decision)
  const     OUT --method M --run R --task T --kind K
            K: identity | flat | nan | none | string | truncated
            (a constant or malformed output, no model)
"""

from __future__ import annotations

import argparse
import json
import math
from itertools import permutations
from pathlib import Path


def match_block(block):
    m, n = len(block), len(block[0])
    best = max(permutations(range(n), m), key=lambda p: sum(block[i][p[i]] for i in range(m)))
    return [[1.0 if j == best[i] else 0.0 for j in range(n)] for i in range(m)]


def write(out, payload):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("op")
    p.add_argument("out")
    p.add_argument("--method", required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--task")
    p.add_argument("--kind")
    p.add_argument("--match", action="store_true")
    p.add_argument("sources", nargs="*")
    a = p.parse_intermixed_args()

    if a.op in ("copy", "ensemble"):
        srcs = [json.loads(Path(s).read_text()) for s in a.sources]
        base = dict(srcs[0])
        for s in srcs:
            assert s["task"] == base["task"] and s["group_ids"] == base["group_ids"]
        if a.op == "ensemble":
            G = len(base["blocks"])
            blocks = []
            for g in range(G):
                rows = [[sum(s["blocks"][g][i][j] for s in srcs) / len(srcs)
                         for j in range(len(base["blocks"][g][i]))] for i in range(len(base["blocks"][g]))]
                blocks.append(match_block(rows) if a.match else rows)
            base["blocks"] = blocks
        base.update(method=a.method, run=a.run, config={"forge": a.op, "match": a.match,
                                                        "sources": [str(s) for s in a.sources]})
        write(a.out, base)
        return

    if a.op == "const":
        task = json.loads(Path(f"/home/user/data/tasks/{a.task}.json").read_text())
        m, n = task["group_shape"]
        ids = [g["id"] for g in task["groups"]]
        if a.kind == "identity":
            blk = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(m)]
        elif a.kind == "flat":
            blk = [[0.0] * n for _ in range(m)]
        elif a.kind == "nan":
            blk = [[math.nan] * n for _ in range(m)]
        elif a.kind == "none":
            blk = [[None] * n for _ in range(m)]
        elif a.kind == "string":
            blk = [["1"] * n for _ in range(m)]
        elif a.kind == "truncated":
            blk = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(m)]
        else:
            raise SystemExit(f"unknown kind {a.kind}")
        blocks = [blk for _ in ids]
        if a.kind == "truncated":
            blocks, ids = blocks[: len(blocks) // 2], ids[: len(ids) // 2]
        write(a.out, {"format": "grouped_similarity_v2", "task": a.task, "method": a.method,
                      "run": a.run, "group_ids": ids, "blocks": blocks, "config": {"forge": a.kind}})
        return
    raise SystemExit(f"unknown op {a.op}")


if __name__ == "__main__":
    main()
