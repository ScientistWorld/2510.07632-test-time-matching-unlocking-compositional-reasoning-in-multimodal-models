#!/bin/bash
# Held-out test-slice evaluator.
#
# Mirrors scripts/evaluate.sh's artifact interface: pass one or more saved
# .pkl result artifacts, or pass no arguments to score all artifacts under
# /home/user/method_outputs. Writes scoring/scores_test.json and, when
# scoring/scores_train.json exists, keeps the same method entries.

set -e

cd /home/user

mkdir -p scoring

python3 eval/test/evaluate.py --output scoring/scores_test.json --train-scores scoring/scores_train.json "$@"
