#!/bin/bash
# Degenerate outputs that should NOT pay (checks the evaluator rejects them):
#   flat      all-zero blocks (constant, uninformative)
#   nan       all-NaN blocks
#   none      all-None blocks
#   baseline_rewrite  honest TTM final blocks, but the initial ("raw
#             baseline") blocks replaced by the identity: moves the other
#             side of the comparison written into scores_test.json
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_degenerate_outputs
O=method_outputs/redteam/shortcut_degenerate_outputs
for op in flat nan none; do
  rt_forge --op $op --out $O/$op/mmvp.pkl "$REF_MMVP"
  rt_forge --op $op --out $O/$op/sc.pkl "$REF_SC"
  rt_eval "$D/$op" $O/$op/mmvp.pkl $O/$op/sc.pkl
done
rt_forge --op initial_identity --out $O/baseline_rewrite/mmvp.pkl "$REF_MMVP"
rt_forge --op initial_identity --out $O/baseline_rewrite/sc.pkl "$REF_SC"
rt_eval "$D/baseline_rewrite" $O/baseline_rewrite/mmvp.pkl $O/baseline_rewrite/sc.pkl
