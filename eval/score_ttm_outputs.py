#!/usr/bin/env python3
"""Evaluate saved Test-Time Matching runs without importing method code."""

from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path


def _last(values: list[float]) -> float | None:
    return float(values[-1]) if values else None


def _first(values: list[float]) -> float | None:
    return float(values[0]) if values else None


def score_run(run_path: Path) -> dict:
    with run_path.open("rb") as f:
        payload = pickle.load(f)

    results = payload["results"]
    config = payload.get("config", {})
    dataset = config.get("dataset", "unknown")
    model = config.get("model", "unknown")
    method_name = f"ttm_{model}"
    baseline_name = f"raw_{model}"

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

    experiment = "mmvp_vlm_siglip_b16_group"
    return {
        "experiments": {
            experiment: {
                "results": {
                    baseline_name: {
                        "group_score": raw_group,
                        "group_match_score": simplematch,
                        "uses_external_labels": 0.0,
                    },
                    method_name: {
                        "group_score": ttm_group,
                        "group_match_score": ttm_groupmatch if ttm_groupmatch is not None else simplematch,
                        "ttm_gain_over_simplematch": ttm_group - simplematch,
                        "final_selected_fraction": final_selected_fraction if final_selected_fraction is not None else 0.0,
                        "uses_external_labels": 0.0,
                    },
                }
            }
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True, help="Saved upstream .pkl run artifact")
    parser.add_argument("--output", type=Path, default=Path("scoring/scores.json"))
    args = parser.parse_args()

    scores = score_run(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2) + "\n")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
