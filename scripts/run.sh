#!/bin/bash
# Job script used by the scheduler. The final verified job path reruns the
# completed core-claim-plus reproduction and writes scoring/scores.json.

set -euo pipefail

cd /home/user

bash scripts/reproduce.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
