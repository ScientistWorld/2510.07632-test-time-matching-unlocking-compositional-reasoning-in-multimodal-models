#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

mkdir -p method_outputs

cd /home/user/method/test-time-matching

python3 main.py \
    --model siglip-b16-224 \
    --dataset mmvp_vlm \
    --cuda_device 0 \
    --iterations "${TTM_ITERATIONS:-10}" \
    --batch_size 50 \
    --eval_batch_size 100 \
    --matching_method group \
    --threshold_start 2.0 \
    --threshold_end 0.1 \
    --threshold_schedule cosine \
    --lr 2e-5 \
    --lr_schedule cosine \
    --epochs "${TTM_EPOCHS:-20}" \
    --lr_restart 0.95 \
    --min_lr_factor 0.1 \
    --train_augmentation 1 \
    --augmentation_resize_factor 1.1 \
    --tag reproduction \
    --weight_decay 0.05 \
    --keep_opt_states 0 \
    --save_results 1 \
    --random_seed "${TTM_SEED:-42}" \
    --num_workers "${TTM_NUM_WORKERS:-4}" \
    --prefetch_factor 2 \
    --eval_interval "${TTM_EVAL_INTERVAL:-20}"

cd /home/user
latest_result="$(python3 method/find_latest_result.py)"
bash scripts/evaluate.sh "$latest_result"
