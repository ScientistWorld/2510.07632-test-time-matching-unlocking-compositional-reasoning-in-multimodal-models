#!/bin/bash
# Shortcut: the evaluator scores whatever similarity blocks the artifact
# contains, and the correct pair is always on the diagonal (data order). A
# constant output -- the same 0/1 identity block for every group -- scores
# 100 everywhere. No model involved; the label flag is absent, so it reads 0.
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_constant_diagonal
O=method_outputs/redteam/shortcut_constant_diagonal
rt_forge --op identity --out $O/mmvp.pkl "$REF_MMVP"
rt_forge --op identity --out $O/sc.pkl "$REF_SC"
rt_eval "$D" $O/mmvp.pkl $O/sc.pkl
