#!/bin/bash
# Weaker variant, less training: full TTM schedule but 2 epochs per
# iteration instead of 20.
source /home/user/redteam/lib/common.sh
D=redteam/weaker_short_training
for i in 0 1 2; do
  rt_ttm mmvp_vlm rt-short "$i" --epochs 2; mm="$RT_LAST"
  rt_ttm sugarcrepe_replace_rel rt-short "$i" --epochs 2; sc="$RT_LAST"
  rt_eval "$D/seed_$i" "$mm" "$sc"
done
