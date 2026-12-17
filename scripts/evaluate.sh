#!/bin/bash
# Standard evaluation: scores every method under method_outputs/ on the
# visible train slice (same scorer as scripts/evaluate_train.sh) and writes
# scoring/scores.json. Self-contained in eval/; never imports method/.
#
# Artifact contract (one JSON file per run, anywhere under method_outputs/):
#   {"format": "grouped_similarity_v2", "task": "mmvp_vlm" | "sugarcrepe_replace_rel",
#    "method": "<name>", "group_ids": [...task file order...],
#    "blocks": [[[s_00, s_01], [s_10, s_11]], ...]}
# Four runs per method and task are averaged; see briefing/evaluation.md.

set -euo pipefail

cd /home/user
mkdir -p scoring
rm -f scoring/scores.json scoring/scores.json.tmp

python3 eval/train/evaluate.py --output scoring/scores.json
