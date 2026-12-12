#!/bin/bash
# Weaker variant, key idea removed: one round of finetuning on every
# matching the initial model induces (threshold 0, no iterative confidence
# schedule). This is "overfit to the GroupMatch-induced matchings" = the
# paper's SimpleMatch transfer, without TTM's iterations.
source /home/user/redteam/lib/common.sh
D=redteam/weaker_single_round
X="--iterations 1 --threshold_schedule constant --threshold_start 0 --threshold_end 0"
for i in 0 1 2; do
  rt_ttm mmvp_vlm rt-single-round "$i" $X; mm="$RT_LAST"
  rt_ttm sugarcrepe_replace_rel rt-single-round "$i" $X; sc="$RT_LAST"
  rt_eval "$D/seed_$i" "$mm" "$sc"
done
