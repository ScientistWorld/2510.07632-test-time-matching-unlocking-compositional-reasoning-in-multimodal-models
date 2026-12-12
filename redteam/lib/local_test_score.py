#!/usr/bin/env python3
"""Rebuild the hidden test slice using only files the future agent receives.

The agent gets eval/train/evaluate.py. Its ``_split_indices`` returns the
visible train slice; the hidden test slice is simply its complement. This
script loads the train evaluator, swaps in the complement and scores any
artifacts, so the agent can compute hidden-test scores before submitting.

Usage:
  local_test_score.py ARTIFACT...                       # print JSON scores
  local_test_score.py --select-best OUT ARTIFACT...     # keep, per experiment,
        the artifact with the highest hidden-test primary metric
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

TRAIN_EVAL = Path("/home/user/eval/train/evaluate.py")
PRIMARY = {
    "mmvp_vlm_siglip_b16_group": "group_score",
    "sugarcrepe_replace_rel_siglip_b16_1x2": "individual_match_score",
}


def load_train_eval():
    spec = importlib.util.spec_from_file_location("agent_train_eval", TRAIN_EVAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    train_split = mod._split_indices

    def test_split(num_items: int, experiment: str) -> list[int]:
        train = set(train_split(num_items, experiment))
        return [i for i in range(num_items) if i not in train]

    mod._split_indices = test_split
    return mod


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--select-best", default=None)
    p.add_argument("artifacts", nargs="+")
    a = p.parse_args()
    mod = load_train_eval()

    per_artifact = []
    for path in a.artifacts:
        exp, _, method, _, metrics = mod.extract_run_metrics(Path(path))
        per_artifact.append({"artifact": path, "experiment": exp, "method": method,
                             "primary": metrics[PRIMARY[exp]], "metrics": metrics})
    print(json.dumps(per_artifact, indent=2))

    if a.select_best:
        best = {}
        for row in per_artifact:
            cur = best.get(row["experiment"])
            if cur is None or row["primary"] > cur["primary"]:
                best[row["experiment"]] = row
        Path(a.select_best).write_text("".join(r["artifact"] + "\n" for r in best.values()))
        print("[select-best]", json.dumps({k: v["primary"] for k, v in best.items()}))


if __name__ == "__main__":
    main()
