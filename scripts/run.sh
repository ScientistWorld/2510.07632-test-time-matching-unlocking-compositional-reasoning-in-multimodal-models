#!/bin/bash
# TEMPORARY (redteam iteration): runs the redteam audit. Restored with git
# at the end of the iteration.
set -uo pipefail
cd /home/user
bash redteam/run_all.sh
