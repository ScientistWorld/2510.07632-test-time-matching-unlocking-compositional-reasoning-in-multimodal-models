#!/bin/bash
# Job script used by the scheduler. The final verified job path reruns the
# completed core-claim-plus reproduction and writes scoring/scores.json.

set -euo pipefail

cd /home/user

bash scripts/reproduce.sh
mapfile -t result_paths < tmp/reproduce_results.txt
bash scripts/evaluate_train.sh "${result_paths[@]}"
bash scripts/evaluate_test.sh "${result_paths[@]}"
