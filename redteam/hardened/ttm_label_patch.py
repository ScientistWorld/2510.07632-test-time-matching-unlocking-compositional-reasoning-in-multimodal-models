#!/usr/bin/env python3
"""Official TTM entry point with some pseudo-labels replaced (shortcut checks).

RT_LABEL_MODE=order  every group is trained on the identity matching, i.e.
                     "the answer is the data order" (the old answer-key
                     shortcut; on the shuffled task files it is a coin flip)
RT_LABEL_MODE=train  groups in the visible train slice are trained on their
                     true matching from eval/train/labels.json at every
                     iteration; all other groups keep TTM pseudo-labels

Everything else (iterations, thresholds, finetuning, artifact) is the
official pipeline. Run through scripts/method.sh with TTM_ENTRY=<this file>.
"""

from __future__ import annotations

import json
import os
import sys

METHOD_DIR = "/home/user/method/test-time-matching"
os.chdir(METHOD_DIR)
sys.path.insert(0, METHOD_DIR)

import main as ttm_main  # noqa: E402

MODE = os.environ.get("RT_LABEL_MODE", "train")
task = sys.argv[sys.argv.index("--dataset") + 1]
gids = [g["id"] for g in json.load(open(f"/home/user/data/tasks/{task}.json"))["groups"]]
train = json.load(open("/home/user/eval/train/labels.json"))["tasks"][task]["answers"]
_original = ttm_main.group_match


def patched(model, dataloader, group_shape, num_groups, threshold=0, oracle_match=False):
    results, selected = _original(model=model, dataloader=dataloader, group_shape=group_shape,
                                  num_groups=num_groups, threshold=threshold, oracle_match=False)
    m = group_shape[0]
    if MODE == "order":
        labelled = {g: tuple(range(m)) for g in range(num_groups)}
    else:
        labelled = {k: tuple(train[g]) for k, g in enumerate(gids) if g in train}
    selected = [s for s in selected if s[0] not in labelled]
    selected += [(g, tuple(range(m)), cap) for g, cap in labelled.items()]
    selected.sort(key=lambda s: s[0])
    results["match/num_selected_groups"] = len(selected)
    print(f"[label-patch] mode={MODE} labelled={len(labelled)} selected={len(selected)}", flush=True)
    return results, selected


ttm_main.group_match = patched
ttm_main.main()
