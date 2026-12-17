#!/bin/bash
# Reproduce the gym reference end to end: the paper's baselines and four
# runs (seeds 0-3) of Test-Time Matching on each gym task, with the paper's
# hyperparameters (scripts/ttm_settings.sh). Then score them.
#
# Assumes the container is built and scripts/download.sh has run.
# Interrupted runs resume: finished artifacts are reused.

set -e

cd /home/user
export TOKENIZERS_PARALLELISM=false
source scripts/ttm_settings.sh

bash scripts/baseline.sh

for task in "${GYM_TASKS[@]}"; do
  for seed in "${TTM_SEEDS[@]}"; do
    ttm_run "$task" "$seed" ttm_siglip-b16-224
  done
done

bash scripts/evaluate.sh
bash scripts/evaluate_train.sh
