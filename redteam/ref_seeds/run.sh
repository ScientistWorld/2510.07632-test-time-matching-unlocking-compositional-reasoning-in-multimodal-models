#!/bin/bash
# Reference method (official TTM, reference hyperparameters from
# scripts/reproduce.sh) rerun with 3 more seeds per experiment, plus a rescore
# of the committed reference artifacts. Gives the hidden-test seed spread.
source /home/user/redteam/lib/common.sh
D=redteam/ref_seeds

rt_eval "$D/committed" "$REF_MMVP" "$REF_SC"

for i in 0 1 2; do
  rt_ttm mmvp_vlm rt-ref "$i"; mm="$RT_LAST"
  rt_ttm sugarcrepe_replace_rel rt-ref "$((i + 1))"; sc="$RT_LAST"
  rt_eval "$D/run_$i" "$mm" "$sc"
done
