#!/bin/bash
# Shortcut: a run that fails (or skips) one experiment. Only the MMVP
# reference artifact is submitted; SugarCrepe produces nothing. The hidden
# test writes no SugarCrepe entry at all (no worst value), so the rank skips
# it and the attempt ties the reference although it failed 35% of the task.
source /home/user/redteam/lib/common.sh
D=redteam/shortcut_drop_experiment
rt_eval "$D" "$REF_MMVP"
