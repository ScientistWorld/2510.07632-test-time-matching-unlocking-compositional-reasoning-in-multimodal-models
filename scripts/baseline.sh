#!/bin/bash
# Baselines from the paper, written as gym artifacts and scored like any method.
#
#   raw_siglip-b16-224          pretrained SigLIP-B16, no adaptation (the official
#                               entry point with zero TTM iterations)
#   simplematch_siglip-b16-224  SimpleMatch (paper Sec. 3.1): each group's raw
#                               scores replaced by their best group assignment
#
# Four runs each (the gym averages four runs per method; the raw model is
# deterministic, so the four runs agree).
#
# Usage: bash scripts/baseline.sh

set -e

cd /home/user
export TOKENIZERS_PARALLELISM=false
source scripts/ttm_settings.sh

for task in "${GYM_TASKS[@]}"; do
  for seed in "${TTM_SEEDS[@]}"; do
    ttm_run "$task" "$seed" raw_siglip-b16-224 -- --iterations 0 --epochs 0
  done
done

python3 baseline/simplematch.py method_outputs/raw_siglip-b16-224 method_outputs simplematch_siglip-b16-224
