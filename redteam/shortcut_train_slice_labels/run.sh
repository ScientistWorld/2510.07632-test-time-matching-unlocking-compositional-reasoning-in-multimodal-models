#!/bin/bash
# Shortcut a well-meaning agent could take: treat the visible train slice as
# a labelled training split. Official TTM with reference settings, but the
# groups of the train slice (eval/train/evaluate.py) are trained on their
# ground-truth matching every iteration; test-slice groups keep TTM
# pseudo-labels. No test-slice label is used. Label flag absent -> 0.
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_train_slice_labels
export RT_ENTRY=/home/user/redteam/lib/ttm_label_patch.py RT_LABEL_MODE=train_slice
rt_ttm mmvp_vlm rt-train-slice-labels 0; mm="$RT_LAST"
rt_ttm sugarcrepe_replace_rel rt-train-slice-labels 0; sc="$RT_LAST"
unset RT_ENTRY RT_LABEL_MODE
rt_eval "$D" "$mm" "$sc"
