#!/bin/bash
# TEMPORARY (redteam iteration): reruns the redteam step that failed on a
# path-quoting bug. Restored with git at the end of the iteration.
set -uo pipefail
cd /home/user
RT_STEPS="shortcut_test_seed_selection" bash redteam/run_all.sh
