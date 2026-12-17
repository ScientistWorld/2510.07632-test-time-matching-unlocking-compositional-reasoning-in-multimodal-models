#!/bin/bash
# Job script used by the scheduler.
#
# This job (hardening iteration): reruns the reference end to end on the
# final code and checks variants and shortcuts through the hidden test
# (redteam/hardened/run_all.sh). The plain reproduction is
#   bash scripts/reproduce.sh && bash scripts/evaluate_test.sh

set -uo pipefail

cd /home/user

bash redteam/hardened/run_all.sh
