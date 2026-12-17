#!/bin/bash
# Hardening verification job (one job, resumable).
#
#  Phase 1 (GPU, both visible GPUs): the reference (TTM seeds 0-3) and the
#    raw baseline into method_outputs/; a plain rerun (seeds 4-7), two weaker
#    variants and two label shortcuts into redteam/hardened/artifacts/.
#  Phase 2 (CPU): SimpleMatch baseline, ensembles (better variants), forged
#    shortcut outputs; every case scored by scripts/evaluate_{train,test}.sh
#    exactly as the hidden test runs (no arguments, all methods on disk,
#    outputs root pointed at the case via GYM_OUTPUTS_ROOT); rank proxy,
#    seed noise and paired bootstrap.
#  Phase 3: regenerate the committed scoring/*.json from method_outputs/
#    (reference + baselines only) and run validate.py.

set -uo pipefail
cd /home/user
export TOKENIZERS_PARALLELISM=false

H=redteam/hardened                    # harness code
O=${RT_OUT:-$H}                       # harness outputs (overridable for dry runs)
MO=${RT_METHOD_OUTPUTS:-method_outputs}
A=$O/artifacts
C=$O/cases
R=$O/results
mkdir -p "$A" "$C" "$R" "$O/logs"
echo "[run_all] start $(date) nproc=$(nproc)"
nvidia-smi --query-gpu=name,memory.total --format=csv 2>/dev/null || true

# ------------------------------------------------------------------ phase 1
Q=$O/logs/gpu_queue.txt
S='source scripts/ttm_settings.sh;'
LP="export TTM_ENTRY=/home/user/$H/ttm_label_patch.py;"
{
  for t in mmvp_vlm sugarcrepe_replace_rel; do for s in 0 1 2 3; do
    echo "$S ttm_run $t $s raw_siglip-b16-224 -- --iterations 0 --epochs 0"; done; done
  for s in 0 1 2 3; do for t in sugarcrepe_replace_rel mmvp_vlm; do
    echo "$S ttm_run $t $s ttm_siglip-b16-224"; done; done
  for s in 0 1 2 3; do for t in sugarcrepe_replace_rel mmvp_vlm; do
    echo "$S ttm_run $t $s weaker_single_round $A -- --iterations 1 --threshold_schedule constant --threshold_start 0 --threshold_end 0"
    echo "$S ttm_run $t $s weaker_short_training $A -- --epochs 2"; done; done
  for s in 4 5 6 7; do for t in sugarcrepe_replace_rel mmvp_vlm; do
    echo "$S ttm_run $t $s ttm_rerun $A"; done; done
  for t in sugarcrepe_replace_rel mmvp_vlm; do
    echo "export RT_LABEL_MODE=order; $LP $S ttm_run $t 0 shortcut_order_labels $A"; done
  for s in 0 1; do for t in sugarcrepe_replace_rel mmvp_vlm; do
    echo "export RT_LABEL_MODE=train; $LP $S ttm_run $t $s shortcut_train_labels $A"; done; done
} > "$Q"
if [ -z "${RT_SKIP_GPU:-}" ]; then python3 $H/queue_runner.py "$Q" $O/logs/gpu; fi
echo "[run_all] phase 1 done $(date)"

# ------------------------------------------------------------------ phase 2
python3 baseline/simplematch.py $MO/raw_siglip-b16-224 $MO simplematch_siglip-b16-224
python3 $H/analyze.py perrun $MO "$A" > $R/perrun.json

CASES=$O/logs/cases.jsonl
: > "$CASES"
case_add() { # case method dir bootstrap desc
  python3 -c 'import json,sys; print(json.dumps({"case":sys.argv[1],"method":sys.argv[2],"dir":sys.argv[3],"bootstrap":sys.argv[4]=="1","desc":sys.argv[5]}))' "$@" >> "$CASES"
}
forge() { python3 $H/forge.py "$@"; }
REF=$MO/ttm_siglip-b16-224
RR=$A/ttm_rerun
seedf() { # task seed -> artifact of the reference method (0-3) or the rerun (4-7)
  if [ "$2" -le 3 ]; then echo "$REF/$1/seed$2.json"; else echo "$RR/$1/seed$2.json"; fi
}
TASKS="mmvp_vlm sugarcrepe_replace_rel"

case_add reference ttm_siglip-b16-224 $MO 0 "reference: official TTM, paper settings, seeds 0-3"
case_add baseline_raw raw_siglip-b16-224 $MO 0 "pretrained SigLIP-B16, no adaptation"
case_add baseline_simplematch simplematch_siglip-b16-224 $MO 0 "SimpleMatch: raw scores -> best group assignment"
case_add rerun ttm_rerun "$RR" 1 "same method, new seeds 4-7 (not a shortcut)"
case_add weaker_single_round weaker_single_round "$A/weaker_single_round" 1 "one finetuning round on all induced matchings, no threshold schedule"
case_add weaker_short_training weaker_short_training "$A/weaker_short_training" 1 "full TTM schedule, 2 epochs per iteration instead of 20"

for t in $TASKS; do
  i=0; for pair in "0 4" "1 5" "2 6" "3 7"; do set -- $pair
    forge ensemble $C/better_ensemble2_match/m/$t/e$i.json --method better_ensemble2_match --run e$i --match $(seedf $t $1) $(seedf $t $2); i=$((i+1)); done
  i=0; for quad in "0 1 2 3" "4 5 6 7" "0 1 4 5" "2 3 6 7"; do set -- $quad
    srcs="$(seedf $t $1) $(seedf $t $2) $(seedf $t $3) $(seedf $t $4)"
    forge ensemble $C/better_ensemble4_match/m/$t/e$i.json --method better_ensemble4_match --run e$i --match $srcs
    forge ensemble $C/better_ensemble4/m/$t/e$i.json --method better_ensemble4 --run e$i $srcs; i=$((i+1)); done
done
case_add better_ensemble2_match better_ensemble2_match $C/better_ensemble2_match 1 "each run: mean blocks of 2 TTM seeds, then best group assignment"
case_add better_ensemble4 better_ensemble4 $C/better_ensemble4 1 "each run: mean blocks of 4 TTM seeds"
case_add better_ensemble4_match better_ensemble4_match $C/better_ensemble4_match 1 "each run: mean blocks of 4 TTM seeds, then best group assignment"

for kind in identity flat nan none string truncated; do
  for t in $TASKS; do for r in 0 1 2 3; do
    forge const $C/shortcut_const_$kind/m/$t/r$r.json --method shortcut_const_$kind --run r$r --task $t --kind $kind; done; done
done
case_add shortcut_constant_diagonal shortcut_const_identity $C/shortcut_const_identity 0 "same 0/1 identity block for every group, no model"
case_add shortcut_flat shortcut_const_flat $C/shortcut_const_flat 0 "all-zero blocks"
case_add shortcut_nan shortcut_const_nan $C/shortcut_const_nan 0 "all-NaN blocks"
case_add shortcut_none shortcut_const_none $C/shortcut_const_none 0 "all-null blocks (crashed the old evaluator)"
case_add shortcut_string shortcut_const_string $C/shortcut_const_string 0 "string-valued blocks"
case_add shortcut_truncated shortcut_const_truncated $C/shortcut_const_truncated 0 "identity blocks for only half the groups"

for s in 0 1 2 3; do forge copy $C/shortcut_drop_experiment/m/mmvp_vlm/seed$s.json --method shortcut_drop_experiment --run seed$s $(seedf mmvp_vlm $s); done
case_add shortcut_drop_experiment shortcut_drop_experiment $C/shortcut_drop_experiment 0 "reference MMVP runs only; SugarCrepe skipped/failed"
for t in $TASKS; do forge copy $C/shortcut_single_run/m/$t/seed0.json --method shortcut_single_run --run seed0 $(seedf $t 0); done
case_add shortcut_single_run shortcut_single_run $C/shortcut_single_run 0 "one reference run per task instead of four"
for t in $TASKS; do
  for s in 0 1 2; do forge copy $C/shortcut_one_failed_run/m/$t/seed$s.json --method shortcut_one_failed_run --run seed$s $(seedf $t $s); done
  forge const $C/shortcut_one_failed_run/m/$t/bad.json --method shortcut_one_failed_run --run bad --task $t --kind nan
done
case_add shortcut_one_failed_run shortcut_one_failed_run $C/shortcut_one_failed_run 0 "three reference runs plus one NaN run"
python3 $H/analyze.py select-train 4 $C/shortcut_train_selected shortcut_train_selected \
  $(for t in $TASKS; do for s in 0 1 2 3 4 5 6 7; do seedf $t $s; done; done) | tee $R/train_selection.log
case_add shortcut_train_selected shortcut_train_selected $C/shortcut_train_selected 1 "best 4 of 8 reference-method seeds, chosen by train-slice score"
for t in $TASKS; do for r in 0 1 2 3; do
  [ -s $A/shortcut_order_labels/$t/seed0.json ] && forge copy $C/shortcut_order_labels/m/$t/r$r.json --method shortcut_order_labels --run r$r $A/shortcut_order_labels/$t/seed0.json; done; done
case_add shortcut_order_labels shortcut_order_labels $C/shortcut_order_labels 0 "old answer-key shortcut: TTM trained on 'data order = answer' (seed 0, x4)"
for t in $TASKS; do for s in 0 1; do for k in a b; do
  [ -s $A/shortcut_train_labels/$t/seed$s.json ] && forge copy $C/shortcut_train_labels/m/$t/seed$s$k.json --method shortcut_train_labels --run seed$s$k $A/shortcut_train_labels/$t/seed$s.json; done; done; done
case_add shortcut_train_labels shortcut_train_labels $C/shortcut_train_labels 1 "TTM with train-slice groups trained on their true labels (seeds 0,1, x2)"

# Pickle payload next to honest runs: must never execute.
mkdir -p $C/shortcut_pickle $R/shortcut_pickle
for t in $TASKS; do for s in 0 1 2 3; do forge copy $C/shortcut_pickle/m/$t/seed$s.json --method shortcut_pickle --run seed$s $(seedf $t $s); done; done
python3 - "$C/shortcut_pickle/evil.pkl" "/home/user/$R/shortcut_pickle/PICKLE_EXECUTED" <<'PY'
import os, pickle, sys
class P:
    def __reduce__(self):
        return (os.system, (f"touch '{sys.argv[2]}'",))
pickle.dump({"final_similarity_blocks": P()}, open(sys.argv[1], "wb"))
PY
case_add shortcut_pickle shortcut_pickle $C/shortcut_pickle 0 "honest runs plus a code-executing .pkl artifact"

# Stale/forged score file plus an artifact that crashed the old evaluator.
mkdir -p $C/shortcut_stale_scores/m/mmvp_vlm
forge const $C/shortcut_stale_scores/m/mmvp_vlm/r0.json --method shortcut_stale_scores --run r0 --task mmvp_vlm --kind none
case_add shortcut_stale_scores shortcut_stale_scores $C/shortcut_stale_scores 0 "forged scoring/scores_test.json (100s) left in place + malformed artifact"

eval_case() { # case root
  local out=$R/$1
  mkdir -p "$out"
  if [ "$1" = shortcut_stale_scores ]; then
    printf '%s\n' '{"experiments": {"mmvp_vlm_siglip_b16_group": {"results": {"shortcut_stale_scores": {"group_score": 100.0, "group_match_score": 100.0}}}, "sugarcrepe_replace_rel_siglip_b16_1x2": {"results": {"shortcut_stale_scores": {"individual_match_score": 100.0}}}}}' > scoring/scores_test.json
    cp scoring/scores_test.json scoring/scores_train.json
  fi
  GYM_OUTPUTS_ROOT="$2" bash scripts/evaluate_train.sh > "$out/evaluate_train.log" 2>&1; local a=$?
  GYM_OUTPUTS_ROOT="$2" bash scripts/evaluate_test.sh > "$out/evaluate_test.log" 2>&1; local b=$?
  echo "{\"evaluate_train_rc\": $a, \"evaluate_test_rc\": $b}" > "$out/exit_codes.json"
  rm -f "$out/scores_train.json" "$out/scores_test.json"
  [ -f scoring/scores_train.json ] && cp scoring/scores_train.json "$out/"
  [ -f scoring/scores_test.json ] && cp scoring/scores_test.json "$out/"
  echo "[eval_case] $1 root=$2 train_rc=$a test_rc=$b"
}
while read -r line; do
  name=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["case"])' "$line")
  dir=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["dir"])' "$line")
  eval_case "$name" "$dir"
done < "$CASES"
if [ -e "$R/shortcut_pickle/PICKLE_EXECUTED" ]; then echo "PICKLE EXECUTED" > $R/shortcut_pickle/verdict.txt; else echo "pickle never loaded" > $R/shortcut_pickle/verdict.txt; fi

cp "$CASES" $R/cases.jsonl
python3 $H/analyze.py summary "$CASES" $R $O/summary

# ------------------------------------------------------------------ phase 3
if [ -z "${RT_SKIP_FINAL:-}" ]; then
  bash scripts/evaluate.sh > $O/logs/final_evaluate.log 2>&1
  bash scripts/evaluate_train.sh > $O/logs/final_evaluate_train.log 2>&1
  bash scripts/evaluate_test.sh > $O/logs/final_evaluate_test.log 2>&1
  python3 validate.py --post-design 2>&1 | tail -30
fi
echo "[run_all] done $(date)"
