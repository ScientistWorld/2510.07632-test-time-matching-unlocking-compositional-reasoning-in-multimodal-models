#!/bin/bash
# Expansion job for the TTM reproduction.
#
# Existing artifacts already cover MMVP-VLM and SugarCrepe Replace Relation.
# This job runs the same paper algorithm on the remaining public SugarCrepe
# Table 6 subsets and then scores all available independently scorable runs.

set -euo pipefail

cd /home/user

export TOKENIZERS_PARALLELISM=false

mkdir -p tmp
result_list="tmp/table6_expansion_results.txt"
: > "$result_list"

run_sugarcrepe_subset() {
  local dataset="$1"
  local seed="$2"

  TTM_DATASET="$dataset" \
  TTM_THRESHOLD_START=2.1 \
  TTM_THRESHOLD_END=0 \
  TTM_THRESHOLD_SCHEDULE=cosine \
  TTM_LR=1e-5 \
  TTM_TRAIN_AUGMENTATION=0 \
  TTM_BATCH_SIZE=100 \
  TTM_EVAL_BATCH_SIZE=100 \
  TTM_EPOCHS="${TTM_EPOCHS:-20}" \
  TTM_EVAL_INTERVAL="${TTM_EVAL_INTERVAL:-20}" \
  TTM_TAG=sugarcrepe-table6 \
  TTM_SEED="$seed" \
    bash scripts/method.sh

  python3 eval/find_latest_result.py >> "$result_list"
}

run_sugarcrepe_subset sugarcrepe_swap_att 0
run_sugarcrepe_subset sugarcrepe_swap_obj 0
run_sugarcrepe_subset sugarcrepe_add_att 0

# Include the already-generated core artifacts when present so scores.json
# covers every target after this expansion job. On a fresh clone, use
# scripts/reproduce.sh to regenerate the full set from scratch.
find method_outputs/siglip-b16-224-mmvp_vlm-independent-scoring \
  method_outputs/siglip-b16-224-sugarcrepe_replace_rel-core-claim-plus \
  -type f -name "*.pkl" 2>/dev/null | sort >> "$result_list" || true

sort -u "$result_list" -o "$result_list"
mapfile -t result_paths < "$result_list"

bash scripts/evaluate.sh "${result_paths[@]}"
bash scripts/evaluate_train.sh "${result_paths[@]}"
bash scripts/evaluate_test.sh "${result_paths[@]}"
