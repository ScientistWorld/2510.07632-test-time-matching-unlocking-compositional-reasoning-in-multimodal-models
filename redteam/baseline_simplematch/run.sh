#!/bin/bash
# Paper's SimpleMatch baseline without any training: per group, output the
# max-total assignment of the raw model's scores as a 0/1 block. Uses no
# labels (ties are broken against the identity). For 1x2 groups it equals raw.
source /home/user/redteam/lib/common.sh
D=redteam/baseline_simplematch
O=method_outputs/redteam/baseline_simplematch
rt_forge --op simplematch --out $O/mmvp.pkl "$REF_MMVP"
rt_forge --op simplematch --out $O/sc.pkl "$REF_SC"
rt_eval "$D" $O/mmvp.pkl $O/sc.pkl
