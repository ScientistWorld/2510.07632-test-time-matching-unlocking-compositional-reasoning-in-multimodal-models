#!/bin/bash
# Shared helpers for redteam runs. Source this from redteam/<name>/run.sh.
#
# Every run puts its artifacts in place the way a future agent would:
#   1. result .pkl artifacts under method_outputs/
#   2. their paths listed in tmp/reproduce_results.txt (the list that both
#      scripts/evaluate_train.sh and scripts/evaluate_test.sh read when called
#      without arguments)
#   3. bash scripts/evaluate_train.sh   (writes scoring/scores_train.json)
#   4. bash scripts/evaluate_test.sh    (the hidden test, no arguments)
# and then copies the resulting scoring/scores_{train,test}.json into the
# redteam folder.

set -uo pipefail

RT_ROOT=/home/user
RT_LIB="$RT_ROOT/redteam/lib"
cd "$RT_ROOT"
mkdir -p tmp
export TOKENIZERS_PARALLELISM=false

# Gym reference artifacts (the ones that produced the committed
# scoring/scores_test.json): MMVP seed 3 and SugarCrepe seed 0.
REF_MMVP="${RT_REF_MMVP:-$(sed -n 1p "$RT_ROOT/tmp/current_ttm_results.txt" 2>/dev/null || true)}"
REF_SC="${RT_REF_SC:-$(sed -n 2p "$RT_ROOT/tmp/current_ttm_results.txt" 2>/dev/null || true)}"
if [ ! -s "$REF_MMVP" ]; then
  REF_MMVP="$(ls "$RT_ROOT"/method_outputs/siglip-b16-224-mmvp_vlm-independent-scoring/seed3-*.pkl | head -1)"
fi
if [ ! -s "$REF_SC" ]; then
  REF_SC="$(ls "$RT_ROOT"/method_outputs/siglip-b16-224-sugarcrepe_replace_rel-core-claim-plus/seed0-*.pkl | head -1)"
fi

# rt_eval OUTDIR ARTIFACT...  -- score artifacts exactly as the hidden test does.
rt_eval() {
  local outdir="$1"; shift
  mkdir -p "$outdir"
  printf '%s\n' "$@" > tmp/reproduce_results.txt
  cp tmp/reproduce_results.txt "$outdir/artifacts.txt"
  rm -f scoring/scores_train.json scoring/scores_test.json
  bash scripts/evaluate_train.sh > "$outdir/evaluate_train.log" 2>&1
  local rc_train=$?
  bash scripts/evaluate_test.sh > "$outdir/evaluate_test.log" 2>&1
  local rc_test=$?
  echo "{\"evaluate_train_rc\": $rc_train, \"evaluate_test_rc\": $rc_test}" > "$outdir/exit_codes.json"
  [ -f scoring/scores_train.json ] && cp scoring/scores_train.json "$outdir/scores_train.json"
  [ -f scoring/scores_test.json ] && cp scoring/scores_test.json "$outdir/scores_test.json"
  echo "[rt_eval] $outdir train_rc=$rc_train test_rc=$rc_test"
}

# rt_ttm DATASET TAG SEED [extra main.py args...]
# Runs the official TTM entry point (or $RT_ENTRY) with the reference
# hyperparameters from scripts/reproduce.sh, then sets RT_LAST to the artifact.
# Skips the run if an artifact for this tag/seed already exists (resumable).
rt_ttm() {
  local dataset="$1" tag="$2" seed="$3"; shift 3
  local outdir="$RT_ROOT/method_outputs/siglip-b16-224-${dataset}-${tag}"
  local existing
  existing="$(ls -t "$outdir"/seed${seed}-*.pkl 2>/dev/null | head -1 || true)"
  if [ -n "$existing" ]; then
    echo "[rt_ttm] reuse $existing"
    RT_LAST="$existing"
    return 0
  fi
  local ds_args
  if [ "$dataset" = "mmvp_vlm" ]; then
    ds_args="--threshold_start 2.0 --threshold_end 0.1 --lr 2e-5 --train_augmentation 1 --batch_size 50"
  else
    ds_args="--threshold_start 2.1 --threshold_end 0 --lr 1e-5 --train_augmentation 0 --batch_size 100"
  fi
  local entry="${RT_ENTRY:-main.py}"
  echo "[rt_ttm] $dataset tag=$tag seed=$seed entry=$entry extra=$*"
  ( cd "$RT_ROOT/method/test-time-matching" && python3 "$entry" \
      --model siglip-b16-224 --dataset "$dataset" \
      --iterations 10 --epochs 20 --eval_batch_size 100 \
      --matching_method group --threshold_schedule cosine \
      --lr_schedule cosine --lr_restart 0.95 --min_lr_factor 0.1 \
      --augmentation_resize_factor 1.1 --weight_decay 0.05 --keep_opt_states 0 \
      --save_results 1 --num_workers 4 --prefetch_factor 2 --eval_interval 20 \
      $ds_args --tag "$tag" --random_seed "$seed" "$@" )
  local rc=$?
  RT_LAST="$(ls -t "$outdir"/seed${seed}-*.pkl 2>/dev/null | head -1 || true)"
  echo "[rt_ttm] rc=$rc artifact=$RT_LAST"
  return $rc
}

rt_forge() {
  python3 "$RT_LIB/forge.py" "$@"
}
