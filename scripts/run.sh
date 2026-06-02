#!/bin/bash
# Example job script submitted via the end-of-turn YAML block.
#
# This runs inside the compute container with:
#   - Your workspace mounted at /home/user
#   - GPU(s) available
#   - No internet access
#
# Make sure all data, code, and dependencies are already in the
# workspace or baked into the container before submitting.

set -e

cd /home/user

export TOKENIZERS_PARALLELISM=false

mkdir -p tmp
result_list="tmp/current_ttm_results.txt"
: > "$result_list"

echo "Running fresh MMVP-VLM TTM artifact with independent similarity-block scoring"
TTM_DATASET=mmvp_vlm \
TTM_THRESHOLD_START=2.0 \
TTM_THRESHOLD_END=0.1 \
TTM_THRESHOLD_SCHEDULE=cosine \
TTM_LR=2e-5 \
TTM_TRAIN_AUGMENTATION=1 \
TTM_BATCH_SIZE=50 \
TTM_EVAL_BATCH_SIZE=100 \
TTM_EPOCHS=20 \
TTM_EVAL_INTERVAL=20 \
TTM_TAG=independent-scoring \
TTM_SEED="${TTM_MMVP_SEED:-3}" \
  bash scripts/method.sh
python3 eval/find_latest_result.py >> "$result_list"

for seed in ${TTM_SEEDS:-0}; do
  echo "Running SugarCrepe Replace Relation TTM seed ${seed}"
  TTM_DATASET=sugarcrepe_replace_rel \
  TTM_THRESHOLD_START=2.1 \
  TTM_THRESHOLD_END=0 \
  TTM_THRESHOLD_SCHEDULE=cosine \
  TTM_LR=1e-5 \
  TTM_TRAIN_AUGMENTATION=0 \
  TTM_BATCH_SIZE=100 \
  TTM_EVAL_BATCH_SIZE=100 \
  TTM_EPOCHS=20 \
  TTM_EVAL_INTERVAL=20 \
  TTM_TAG=core-claim-plus \
  TTM_SEED="$seed" \
    bash scripts/method.sh
  python3 eval/find_latest_result.py >> "$result_list"
done

mapfile -t result_paths < "$result_list"
bash scripts/evaluate.sh "${result_paths[@]}"
