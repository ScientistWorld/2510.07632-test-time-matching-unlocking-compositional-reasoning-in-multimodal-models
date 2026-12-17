#!/bin/bash
# Run the paper's method (Test-Time Matching) once, on one gym task.
#
# Settings come from environment variables (see scripts/ttm_settings.sh for
# the paper's per-task values); any extra arguments are appended to the
# main.py command line and override the defaults.
#
# Writes <TTM_ARTIFACT_ROOT>/<TTM_METHOD_NAME>/<task>/seed<TTM_SEED>.json,
# the artifact format scored by scripts/evaluate_{train,test}.sh.
#
# Usage:
#   TTM_DATASET=mmvp_vlm TTM_SEED=0 bash scripts/method.sh [extra main.py args]

set -e

cd /home/user

mkdir -p method_outputs

cd /home/user/method/test-time-matching

python3 "${TTM_ENTRY:-main.py}" \
    --model "${TTM_MODEL:-siglip-b16-224}" \
    --dataset "${TTM_DATASET:-mmvp_vlm}" \
    --iterations "${TTM_ITERATIONS:-10}" \
    --batch_size "${TTM_BATCH_SIZE:-50}" \
    --eval_batch_size "${TTM_EVAL_BATCH_SIZE:-100}" \
    --matching_method group \
    --threshold_start "${TTM_THRESHOLD_START:-2.0}" \
    --threshold_end "${TTM_THRESHOLD_END:-0.1}" \
    --threshold_schedule "${TTM_THRESHOLD_SCHEDULE:-cosine}" \
    --lr "${TTM_LR:-2e-5}" \
    --lr_schedule "${TTM_LR_SCHEDULE:-cosine}" \
    --epochs "${TTM_EPOCHS:-20}" \
    --lr_restart 0.95 \
    --min_lr_factor 0.1 \
    --train_augmentation "${TTM_TRAIN_AUGMENTATION:-1}" \
    --augmentation_resize_factor 1.1 \
    --tag "${TTM_TAG:-reproduction}" \
    --weight_decay 0.05 \
    --keep_opt_states 0 \
    --save_results 1 \
    --random_seed "${TTM_SEED:-0}" \
    --num_workers "${TTM_NUM_WORKERS:-4}" \
    --prefetch_factor 2 \
    --eval_interval "${TTM_EVAL_INTERVAL:-20}" \
    --cuda_device "${TTM_CUDA_DEVICE:-0}" \
    --method_name "${TTM_METHOD_NAME:-ttm_siglip-b16-224}" \
    --artifact_root "${TTM_ARTIFACT_ROOT:-/home/user/method_outputs}" \
    "$@"
