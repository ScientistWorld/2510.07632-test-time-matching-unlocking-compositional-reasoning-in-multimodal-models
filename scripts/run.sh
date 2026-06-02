#!/bin/bash
# Score the existing final method artifacts on the visible train split and
# the held-out test split. The evaluators discover all saved method artifacts
# under /home/user/method_outputs and do not rerun or retrain the method.

set -e

cd /home/user

bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
