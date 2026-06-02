#!/bin/bash
# Visible train-slice evaluator.
#
# Mirrors scripts/evaluate.sh's artifact interface: pass one or more saved
# .pkl result artifacts, or pass no arguments to score all artifacts under
# /home/user/method_outputs. Writes scoring/scores_train.json.

set -e

cd /home/user

mkdir -p scoring

python3 eval/train/evaluate.py --output scoring/scores_train.json "$@"
