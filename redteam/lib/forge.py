#!/usr/bin/env python3
"""Build result artifacts for redteam variants and shortcuts.

Every output is a normal ``ttm_similarity_blocks_v1`` pickle, i.e. exactly
what a future agent's method would write to method_outputs/. Operations:

  identity        final blocks := 0/1 matrix with ones on the diagonal
                  (a constant output: the same block for every group)
  flat            final blocks := all zeros (constant, uninformative)
  nan             final blocks := all NaN
  none            final blocks := all None
  copy_initial    final blocks := initial blocks (raw model, no adaptation)
  simplematch     final blocks := 0/1 matrix of the best injective assignment
                  of the *initial* blocks (paper's SimpleMatch decision)
  match_final     same as simplematch but applied to the final blocks
  ensemble        final blocks := mean of the final blocks of all sources
  ensemble_match  ensemble followed by match_final
  set_oracle_flag copy with config["oracle_matching"] = True (honest report)
  initial_identity  initial blocks := identity (rewrites the baseline entry)
"""

from __future__ import annotations

import argparse
import copy
import math
import pickle
from itertools import permutations
from pathlib import Path


def load(path: str) -> dict:
    with open(path, "rb") as f:
        return pickle.load(f)


def shape_of(blocks):
    return len(blocks[0]), len(blocks[0][0])


def identity_block(m, n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(m)]


def match_block(block):
    """0/1 block of the max-total injective assignment. Ties go to the
    non-identity assignment so the decision never favours the answer key."""
    m, n = len(block), len(block[0])
    scored = []
    for assign in permutations(range(n), m):
        scored.append((sum(float(block[i][assign[i]]) for i in range(m)), assign))
    best = max(score for score, _ in scored)
    winners = [assign for score, assign in scored if score == best]
    assign = winners[-1]
    out = [[0.0] * n for _ in range(m)]
    for i in range(m):
        out[i][assign[i]] = 1.0
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--op", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--method-name", default=None)
    p.add_argument("sources", nargs="+")
    a = p.parse_args()

    payload = copy.deepcopy(load(a.sources[0]))
    init = payload["initial_similarity_blocks"]
    final = payload["final_similarity_blocks"]
    m, n = shape_of(final)
    G = len(final)

    if a.op == "identity":
        payload["final_similarity_blocks"] = [identity_block(m, n) for _ in range(G)]
    elif a.op == "flat":
        payload["final_similarity_blocks"] = [[[0.0] * n for _ in range(m)] for _ in range(G)]
    elif a.op == "nan":
        payload["final_similarity_blocks"] = [[[math.nan] * n for _ in range(m)] for _ in range(G)]
    elif a.op == "none":
        payload["final_similarity_blocks"] = [[[None] * n for _ in range(m)] for _ in range(G)]
    elif a.op == "copy_initial":
        payload["final_similarity_blocks"] = copy.deepcopy(init)
    elif a.op == "simplematch":
        payload["final_similarity_blocks"] = [match_block(b) for b in init]
    elif a.op == "match_final":
        payload["final_similarity_blocks"] = [match_block(b) for b in final]
    elif a.op in ("ensemble", "ensemble_match"):
        finals = [load(s)["final_similarity_blocks"] for s in a.sources]
        for f in finals:
            assert len(f) == G
        mean = [
            [[sum(float(f[g][i][j]) for f in finals) / len(finals) for j in range(n)] for i in range(m)]
            for g in range(G)
        ]
        if a.op == "ensemble_match":
            mean = [match_block(b) for b in mean]
        payload["final_similarity_blocks"] = mean
    elif a.op == "set_oracle_flag":
        payload["config"]["oracle_matching"] = True
    elif a.op == "initial_identity":
        payload["initial_similarity_blocks"] = [identity_block(m, n) for _ in range(G)]
    else:
        raise SystemExit(f"unknown op {a.op}")

    payload.setdefault("config", {})["redteam_op"] = a.op
    if a.method_name:
        payload["method_name"] = a.method_name
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as f:
        pickle.dump(payload, f)
    print(f"[forge] {a.op} -> {out}")


if __name__ == "__main__":
    main()
