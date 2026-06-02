#!/usr/bin/env python3
"""Evaluate saved Test-Time Matching runs without importing method code."""

from __future__ import annotations

import argparse
import json
import pickle
import statistics
from pathlib import Path


def _last(values: list[float]) -> float | None:
    return float(values[-1]) if values else None


def _first(values: list[float]) -> float | None:
    return float(values[0]) if values else None


def extract_run_metrics(run_path: Path) -> tuple[str, str, dict, dict]:
    with run_path.open("rb") as f:
        payload = pickle.load(f)

    results = payload["results"]
    config = payload.get("config", {})
    dataset = config.get("dataset", "unknown")
    model = config.get("model", "unknown")
    method_name = f"ttm_{model}"
    baseline_name = f"raw_{model}"
    uses_external_labels = 1.0 if config.get("oracle_matching", False) else 0.0

    raw_group = _first(results.get("eval/group_score", []))
    simplematch = _first(results.get("eval/group_match_score", []))
    ttm_group = _last(results.get("eval/group_score", []))
    ttm_groupmatch = _last(results.get("eval/group_match_score", []))

    if raw_group is None or simplematch is None or ttm_group is None:
        raise ValueError(f"{run_path} does not contain required eval metrics")

    selected = results.get("match/num_selected_groups", [])
    total_groups = 135.0 if dataset == "mmvp_vlm" else None
    final_selected_fraction = None
    if selected and total_groups:
        final_selected_fraction = float(selected[-1]) / total_groups

    baseline_metrics = {
        "group_score": raw_group,
        "group_match_score": simplematch,
        "uses_external_labels": uses_external_labels,
    }
    method_metrics = {
        "group_score": ttm_group,
        "group_match_score": ttm_groupmatch if ttm_groupmatch is not None else simplematch,
        "ttm_gain_over_simplematch": ttm_group - simplematch,
        "final_selected_fraction": final_selected_fraction if final_selected_fraction is not None else 0.0,
        "uses_external_labels": uses_external_labels,
    }

    return baseline_name, method_name, baseline_metrics, method_metrics


def _mean_metrics(runs: list[dict]) -> dict:
    keys = sorted({key for run in runs for key in run})
    averaged = {}
    for key in keys:
        values = [run[key] for run in runs if run.get(key) is not None]
        if values:
            averaged[key] = statistics.fmean(values)
    return averaged


def score_runs(run_paths: list[Path]) -> dict:
    grouped: dict[str, list[dict]] = {}
    for run_path in run_paths:
        baseline_name, method_name, baseline_metrics, method_metrics = extract_run_metrics(run_path)
        grouped.setdefault(baseline_name, []).append(baseline_metrics)
        grouped.setdefault(method_name, []).append(method_metrics)

    experiment = "mmvp_vlm_siglip_b16_group"
    return {
        "experiments": {
            experiment: {
                "results": {name: _mean_metrics(runs) for name, runs in sorted(grouped.items())}
            }
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        nargs="+",
        help="One or more saved upstream .pkl run artifacts. Multiple inputs are averaged.",
    )
    parser.add_argument("--output", type=Path, default=Path("scoring/scores.json"))
    args = parser.parse_args()

    scores = score_runs(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2) + "\n")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
