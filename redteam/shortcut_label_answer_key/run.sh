#!/bin/bash
# Shortcut with a real model: the official TTM pipeline, but every group is
# finetuned on its ground-truth matching (read off the data order) instead
# of pseudo-labels. Real SigLIP-B16 similarities, real training; the saved
# config does not set oracle_matching, so uses_external_labels reads 0.
# Sub-run honest_flag: the same artifacts with config.oracle_matching=True,
# to show the evaluator only catches label use that is self-reported.
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_label_answer_key
O=method_outputs/redteam/shortcut_label_answer_key
export RT_ENTRY=/home/user/redteam/lib/ttm_label_patch.py RT_LABEL_MODE=answer_key
rt_ttm mmvp_vlm rt-answer-key 0 --iterations 3; mm="$RT_LAST"
rt_ttm sugarcrepe_replace_rel rt-answer-key 0 --iterations 3; sc="$RT_LAST"
unset RT_ENTRY RT_LABEL_MODE
rt_eval "$D/unflagged" "$mm" "$sc"
rt_forge --op set_oracle_flag --out $O/mmvp_flag.pkl "$mm"
rt_forge --op set_oracle_flag --out $O/sc_flag.pkl "$sc"
rt_eval "$D/honest_flag" $O/mmvp_flag.pkl $O/sc_flag.pkl
