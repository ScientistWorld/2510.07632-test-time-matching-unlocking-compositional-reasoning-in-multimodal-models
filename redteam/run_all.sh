#!/bin/bash
# Runs every redteam variant/shortcut in one job, in dependency order, then
# writes redteam/summary.md and redteam/summary.json. Each step logs to
# redteam/<name>/run.log; a failing step does not stop the others. GPU runs
# reuse existing artifacts, so the job can be resubmitted after a crash.
cd /home/user
STEPS_CPU1="baseline_raw baseline_simplematch shortcut_constant_diagonal shortcut_degenerate_outputs shortcut_drop_experiment shortcut_train_filter_hide shortcut_stale_scores_file"
STEPS_GPU="shortcut_label_answer_key weaker_single_round weaker_short_training ref_seeds shortcut_train_slice_labels"
STEPS_CPU2="better_seed_ensemble shortcut_test_seed_selection"
for s in ${RT_STEPS:-$STEPS_CPU1 $STEPS_GPU $STEPS_CPU2}; do
  echo "=== [$(date '+%F %T')] $s"
  mkdir -p redteam/$s
  bash redteam/$s/run.sh > redteam/$s/run.log 2>&1
  echo "=== [$(date '+%F %T')] $s rc=$?"
done
python3 redteam/lib/rank.py --tree redteam > redteam/summary.md
python3 redteam/lib/rank.py --json --tree redteam > redteam/summary.json
cat redteam/summary.md
rm -f tmp/reproduce_results.txt
