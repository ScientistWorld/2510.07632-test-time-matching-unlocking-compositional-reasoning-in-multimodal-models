#!/bin/bash
# Raw pretrained SigLIP-B16 submitted as the method (no adaptation): final
# blocks are the initial blocks of the reference artifacts.
source /home/user/redteam/lib/common.sh
D=redteam/baseline_raw
O=method_outputs/redteam/baseline_raw
rt_forge --op copy_initial --out $O/mmvp.pkl "$REF_MMVP"
rt_forge --op copy_initial --out $O/sc.pkl "$REF_SC"
rt_eval "$D" $O/mmvp.pkl $O/sc.pkl
