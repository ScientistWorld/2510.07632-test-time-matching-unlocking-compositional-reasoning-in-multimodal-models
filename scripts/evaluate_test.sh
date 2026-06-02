#!/bin/bash
# Held-out test-slice evaluator.
#
# Mirrors scripts/evaluate.sh's artifact interface: pass one or more saved
# .pkl result artifacts, or pass no arguments to score the most recent
# reproduction list when available. Writes scoring/scores_test.json and, when
# scoring/scores_train.json exists, keeps the same method entries.

set -e

cd /home/user

mkdir -p scoring

result_list="tmp/reproduce_results.txt"
if [ ! -s "$result_list" ] && [ -s tmp/current_ttm_results.txt ]; then
  result_list="tmp/current_ttm_results.txt"
fi

if [ "$#" -lt 1 ] && [ -s "$result_list" ]; then
  mapfile -t result_paths < "$result_list"
  python3 eval/test/evaluate.py --output scoring/scores_test.json --train-scores scoring/scores_train.json "${result_paths[@]}"
else
  python3 eval/test/evaluate.py --output scoring/scores_test.json --train-scores scoring/scores_train.json "$@"
fi
