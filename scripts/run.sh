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

for seed in ${TTM_SEEDS:-0 1 2}; do
  echo "Running TTM seed ${seed}"
  TTM_SEED="$seed" bash scripts/method.sh
  python3 method/find_latest_result.py >> "$result_list"
done

mapfile -t result_paths < "$result_list"
bash scripts/evaluate.sh "${result_paths[@]}"
