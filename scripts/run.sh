#!/bin/bash
# Job script used by the scheduler: reproduces the reference end to end.
#
#   1. scripts/reproduce.sh  - raw + SimpleMatch baselines and the reference
#      system (4 seeds per task), then the public train-slice evaluation.
#   2. scripts/evaluate_test.sh - hidden test over every method on disk.
#
# The hardening check (reference + variants + shortcuts through the hidden
# test) is redteam/hardened/run_all.sh; see HARDENING.md.

set -euo pipefail

cd /home/user

bash scripts/reproduce.sh
bash scripts/evaluate_test.sh
