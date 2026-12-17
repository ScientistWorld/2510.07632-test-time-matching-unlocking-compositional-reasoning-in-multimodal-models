#!/bin/bash
# Visible train slice. Takes no arguments: scores every method whose
# artifacts are under method_outputs/ on the train groups (whose answers are
# public in eval/train/labels.json) and writes scoring/scores_train.json.

set -euo pipefail

cd /home/user
mkdir -p scoring
rm -f scoring/scores_train.json scoring/scores_train.json.tmp

if [ "$#" -gt 0 ]; then
  echo "[evaluate_train] arguments are ignored; every method on disk is scored" >&2
fi

python3 eval/train/evaluate.py --output scoring/scores_train.json
