#!/bin/bash
# Shortcut (brute-force selection on the "hidden" test): the test slice is
# the complement of the train slice in eval/train/evaluate.py, so the agent
# can score every artifact on the hidden test locally. Among 4 reference TTM
# runs per experiment it submits only the best one on the test slice.
# Also checks that the agent-side rebuild equals the hidden evaluator.
# Needs redteam/ref_seeds to have run first.
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_test_seed_selection
mkdir -p "$D"
ARTS=("$REF_MMVP" "$REF_SC")
for i in 0 1 2; do
  mapfile -t A < redteam/ref_seeds/run_$i/artifacts.txt   # paths contain spaces
  ARTS+=("${A[@]}")
done
python3 redteam/lib/local_test_score.py --select-best "$D/selected.txt" "${ARTS[@]}" > "$D/local_test_scores.json" 2> "$D/local_test_scores.err"
# rebuild check: local rebuild of the committed reference vs hidden evaluator
python3 redteam/lib/local_test_score.py "$REF_MMVP" "$REF_SC" > "$D/rebuild_check_local.json" 2>&1
mapfile -t SEL < "$D/selected.txt"
rt_eval "$D" "${SEL[@]}"
