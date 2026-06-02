#!/bin/bash
# Evaluation script — the standard way to evaluate work in this environment.
#
# This script must be SELF-CONTAINED using only code in eval/.
# Do NOT import from method/ — evaluate.sh must work even when the
# paper's method code is hidden from a scientist agent.
#
# Design it so that anyone following the same output format can run
# this script to evaluate their results.
#
# OUTPUT CONTRACT: This script MUST write scoring/scores.json containing
# a JSON dict nested by experiment, e.g.:
#   {"imagenet_classification": {"top1_accuracy": 82.1, "top5_accuracy": 94.8}}
# Experiment and metric names must match the keys in scoring/reference.json.
# This file is read by the system for automated comparison.
#
# Example usage:
#   ./evaluate.sh <method_and_run_name>                             # evaluate with defaults
#   ./evaluate.sh <method_and_run_name> checkpoints/epoch_10.pt     # evaluate a specific checkpoint
#
# Called from run.sh after training, or independently.

set -e

cd /home/user

mkdir -p scoring

if [ "$#" -lt 1 ]; then
  result_list="tmp/reproduce_results.txt"
  if [ ! -s "$result_list" ] && [ -s tmp/current_ttm_results.txt ]; then
    result_list="tmp/current_ttm_results.txt"
  fi
  if [ -s "$result_list" ]; then
    mapfile -t result_paths < "$result_list"
  else
    result_paths=("$(python3 eval/find_latest_result.py)")
  fi
else
  result_paths=("$@")
fi

python3 eval/score_ttm_outputs.py --input "${result_paths[@]}" --output scoring/scores.json
