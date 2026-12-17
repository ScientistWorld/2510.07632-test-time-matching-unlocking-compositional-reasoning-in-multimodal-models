#!/bin/bash
# Source this file. Defines ttm_run, which runs scripts/method.sh with the
# paper's hyperparameters for one gym task (Appendix B.1: Table 3 for
# MMVP-VLM / SigLIP-B16, Table 4 for SugarCrepe Replace Relation).
#
#   ttm_run TASK SEED METHOD_NAME [ARTIFACT_ROOT] [-- extra main.py args...]
#
# TASK is mmvp_vlm or sugarcrepe_replace_rel. The run is skipped when its
# artifact already exists, so an interrupted job resumes where it stopped.

ttm_run() {
  local task="$1" seed="$2" method="$3"
  shift 3
  local root="/home/user/method_outputs"
  if [ "$#" -gt 0 ] && [ "$1" != "--" ]; then root="$1"; shift; fi
  if [ "$#" -gt 0 ] && [ "$1" = "--" ]; then shift; fi
  case "$root" in /*) ;; *) root="/home/user/$root" ;; esac
  local out="$root/$method/$task/seed${seed}.json"
  if [ -s "$out" ]; then
    echo "[ttm_run] reuse $out"
    return 0
  fi
  local -a env_args
  case "$task" in
    mmvp_vlm)
      env_args=(TTM_DATASET=mmvp_vlm TTM_THRESHOLD_START=2.0 TTM_THRESHOLD_END=0.1
                TTM_THRESHOLD_SCHEDULE=cosine TTM_LR=2e-5 TTM_TRAIN_AUGMENTATION=1
                TTM_BATCH_SIZE=50) ;;
    sugarcrepe_replace_rel)
      env_args=(TTM_DATASET=sugarcrepe_replace_rel TTM_THRESHOLD_START=2.1 TTM_THRESHOLD_END=0
                TTM_THRESHOLD_SCHEDULE=cosine TTM_LR=1e-5 TTM_TRAIN_AUGMENTATION=0
                TTM_BATCH_SIZE=100) ;;
    *) echo "[ttm_run] unknown task $task" >&2; return 2 ;;
  esac
  echo "[ttm_run] task=$task seed=$seed method=$method root=$root extra=$*"
  env "${env_args[@]}" TTM_EVAL_BATCH_SIZE=100 TTM_ITERATIONS="${TTM_ITERATIONS:-10}" \
      TTM_EPOCHS="${TTM_EPOCHS:-20}" TTM_SEED="$seed" TTM_METHOD_NAME="$method" \
      TTM_ARTIFACT_ROOT="$root" TTM_TAG="${TTM_TAG:-$method}" \
      bash /home/user/scripts/method.sh "$@"
}

# Seeds of the four runs the gym averages (the paper averages four runs).
TTM_SEEDS=(0 1 2 3)
GYM_TASKS=(mmvp_vlm sugarcrepe_replace_rel)
