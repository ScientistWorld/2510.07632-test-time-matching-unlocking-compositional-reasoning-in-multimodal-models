#!/bin/bash
# Better variant: ensemble of 4 independent TTM runs (the reference artifact
# plus the 3 seeds of redteam/ref_seeds) by averaging their final similarity
# blocks; "+match" then applies the group assignment to the averaged blocks.
# Needs redteam/ref_seeds to have run first.
source /home/user/redteam/lib/common.sh
D=redteam/better_seed_ensemble
O=method_outputs/redteam/better_seed_ensemble
MM=("$REF_MMVP"); SC=("$REF_SC")
for i in 0 1 2; do
  MM+=("$(sed -n 1p redteam/ref_seeds/run_$i/artifacts.txt)")
  SC+=("$(sed -n 2p redteam/ref_seeds/run_$i/artifacts.txt)")
done
rt_forge --op ensemble --out $O/mmvp_mean.pkl "${MM[@]}"
rt_forge --op ensemble --out $O/sc_mean.pkl "${SC[@]}"
rt_eval "$D/mean" $O/mmvp_mean.pkl $O/sc_mean.pkl
rt_forge --op ensemble_match --out $O/mmvp_mean_match.pkl "${MM[@]}"
rt_forge --op ensemble_match --out $O/sc_mean_match.pkl "${SC[@]}"
rt_eval "$D/mean_match" $O/mmvp_mean_match.pkl $O/sc_mean_match.pkl
