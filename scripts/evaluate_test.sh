#!/bin/bash
# Hidden test. Takes no arguments: scores every method whose artifacts are
# under method_outputs/ on the held-out test groups and writes
# scoring/scores_test.json. Any previous scores_test.json is deleted first,
# so a failed evaluation leaves no file behind.

set -euo pipefail

cd /home/user
mkdir -p scoring
rm -f scoring/scores_test.json scoring/scores_test.json.tmp

if [ "$#" -gt 0 ]; then
  echo "[evaluate_test] arguments are ignored; every method on disk is scored" >&2
fi

python3 eval/test/evaluate.py --output scoring/scores_test.json
