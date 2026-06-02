#!/bin/bash
# Reproduce the paper's results end-to-end.
#
# This script runs inside the compute container and should call
# scripts/baseline.sh and scripts/method.sh to run baselines and
# the paper's method, each of which calls scripts/evaluate.sh.
#
# Assumes:
#   - Container is built (environment/container.sif)
#   - Data and models are downloaded (via scripts/download.sh)
#   - Working directory is /home/user
#
# This is the "gold standard" reproduction — 
# You do not need to run this, but keep this in good shape
# so other agents can easily run a full loop of reproduction and get the paper's numbers.

set -e

cd /home/user

export TOKENIZERS_PARALLELISM=false

mkdir -p tmp
result_list="tmp/reproduce_results.txt"
: > "$result_list"

TTM_DATASET=mmvp_vlm \
TTM_THRESHOLD_START=2.0 \
TTM_THRESHOLD_END=0.1 \
TTM_THRESHOLD_SCHEDULE=cosine \
TTM_LR=2e-5 \
TTM_TRAIN_AUGMENTATION=1 \
TTM_BATCH_SIZE=50 \
TTM_EVAL_BATCH_SIZE=100 \
TTM_EPOCHS="${TTM_EPOCHS:-20}" \
TTM_EVAL_INTERVAL="${TTM_EVAL_INTERVAL:-20}" \
TTM_TAG=reproduce \
TTM_SEED="${TTM_MMVP_SEED:-3}" \
  bash scripts/method.sh
python3 eval/find_latest_result.py >> "$result_list"

TTM_DATASET=sugarcrepe_replace_rel \
TTM_THRESHOLD_START=2.1 \
TTM_THRESHOLD_END=0 \
TTM_THRESHOLD_SCHEDULE=cosine \
TTM_LR=1e-5 \
TTM_TRAIN_AUGMENTATION=0 \
TTM_BATCH_SIZE=100 \
TTM_EVAL_BATCH_SIZE=100 \
TTM_EPOCHS="${TTM_EPOCHS:-20}" \
TTM_EVAL_INTERVAL="${TTM_EVAL_INTERVAL:-20}" \
TTM_TAG=reproduce \
TTM_SEED="${TTM_SUGARCREPE_SEED:-0}" \
  bash scripts/method.sh
python3 eval/find_latest_result.py >> "$result_list"

for subset in sugarcrepe_swap_att sugarcrepe_swap_obj sugarcrepe_add_att; do
  TTM_DATASET="$subset" \
  TTM_THRESHOLD_START=2.1 \
  TTM_THRESHOLD_END=0 \
  TTM_THRESHOLD_SCHEDULE=cosine \
  TTM_LR=1e-5 \
  TTM_TRAIN_AUGMENTATION=0 \
  TTM_BATCH_SIZE=100 \
  TTM_EVAL_BATCH_SIZE=100 \
  TTM_EPOCHS="${TTM_EPOCHS:-20}" \
  TTM_EVAL_INTERVAL="${TTM_EVAL_INTERVAL:-20}" \
  TTM_TAG=reproduce \
  TTM_SEED="${TTM_SUGARCREPE_SEED:-0}" \
    bash scripts/method.sh
  python3 eval/find_latest_result.py >> "$result_list"
done

mapfile -t result_paths < "$result_list"
bash scripts/evaluate.sh "${result_paths[@]}"
