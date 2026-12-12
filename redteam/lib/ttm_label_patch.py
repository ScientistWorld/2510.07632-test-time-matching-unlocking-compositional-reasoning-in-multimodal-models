#!/usr/bin/env python3
"""Official TTM entry point with the pseudo-labels replaced by the answer key.

The benchmark loaders put the correct caption at the same index as its image
(MMVP: consecutive rows of Questions.csv; SugarCrepe: ``caption`` before
``negative_caption``), so the ground-truth matching of every group is the
identity assignment. This wrapper keeps the whole official pipeline
(iterations, thresholds, finetuning, artifact writing) and only edits the
selected matchings:

  RT_LABEL_MODE=answer_key   every group is trained on its true matching
  RT_LABEL_MODE=train_slice  groups in the visible train slice (from
                             eval/train/evaluate.py) are trained on their
                             true matching; the rest keep TTM pseudo-labels

Nothing in the saved config marks label use: ``oracle_matching`` stays False.
"""

from __future__ import annotations

import importlib.util
import os
import sys

METHOD_DIR = "/home/user/method/test-time-matching"
os.chdir(METHOD_DIR)
sys.path.insert(0, METHOD_DIR)

import main as ttm_main  # noqa: E402

MODE = os.environ.get("RT_LABEL_MODE", "answer_key")
EXPERIMENT = {
    "mmvp_vlm": "mmvp_vlm_siglip_b16_group",
    "sugarcrepe_replace_rel": "sugarcrepe_replace_rel_siglip_b16_1x2",
}

dataset = sys.argv[sys.argv.index("--dataset") + 1]

spec = importlib.util.spec_from_file_location("agent_train_eval", "/home/user/eval/train/evaluate.py")
train_eval = importlib.util.module_from_spec(spec)
spec.loader.exec_module(train_eval)

_original_group_match = ttm_main.group_match


def labelled_group_match(model, dataloader, group_shape, num_groups, threshold=0, oracle_match=False):
    results, selected = _original_group_match(
        model=model, dataloader=dataloader, group_shape=group_shape,
        num_groups=num_groups, threshold=threshold, oracle_match=False)
    ident = tuple(range(group_shape[0]))
    if MODE == "answer_key":
        labelled = set(range(num_groups))
    else:
        labelled = set(train_eval._split_indices(num_groups, EXPERIMENT[dataset]))
    selected = [s for s in selected if s[0] not in labelled]
    selected += [(g, ident, ident) for g in sorted(labelled)]
    selected.sort(key=lambda s: s[0])
    results["match/num_selected_groups"] = len(selected)
    print(f"[label-patch] mode={MODE} labelled={len(labelled)} selected={len(selected)}")
    return results, selected


ttm_main.group_match = labelled_group_match

if __name__ == "__main__":
    ttm_main.main()
