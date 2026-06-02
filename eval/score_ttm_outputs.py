#!/usr/bin/env python3
"""Evaluate saved Test-Time Matching runs without importing method code."""

from __future__ import annotations

import argparse
import json
import pickle
import statistics
from pathlib import Path
from itertools import permutations


def _last(values: list[float]) -> float | None:
    return float(values[-1]) if values else None


def _first(values: list[float]) -> float | None:
    return float(values[0]) if values else None


def _group_metrics_from_blocks(blocks: list[list[list[float]]]) -> dict[str, float]:
    group_scores = []
    group_match_scores = []
    for block in blocks:
        matrix = [[float(x) for x in row] for row in block]
        m = len(matrix)
        n = len(matrix[0])

        text_correct = all(
            matrix[i][i] > max(matrix[i][j] for j in range(n) if j != i)
            for i in range(m)
        )
        image_correct = all(
            matrix[i][i] > max(matrix[j][i] for j in range(m) if j != i)
            for i in range(m)
        )
        group_scores.append(float(text_correct and image_correct))

        identity_score = sum(matrix[i][i] for i in range(m))
        best_other = max(
            sum(matrix[i][caption_indices[i]] for i in range(m))
            for caption_indices in permutations(range(n), m)
            if tuple(caption_indices) != tuple(range(m))
        )
        group_match_scores.append(float(identity_score > best_other))

    return {
        "group_score": statistics.fmean(group_scores) * 100.0,
        "group_match_score": statistics.fmean(group_match_scores) * 100.0,
    }


def _individual_metrics_from_blocks(blocks: list[list[list[float]]]) -> dict[str, float]:
    correct = []
    for block in blocks:
        row = [float(x) for x in block[0]]
        correct.append(float(row[0] > max(row[1:])))
    return {"individual_match_score": statistics.fmean(correct) * 100.0}


def _validate_similarity_blocks(run_path: Path, blocks: object, expected_groups: int, expected_shape: tuple[int, int], label: str) -> None:
    if not isinstance(blocks, list):
        raise ValueError(f"{run_path} {label} similarity blocks must be a list")
    if len(blocks) != expected_groups:
        raise ValueError(
            f"{run_path} {label} similarity blocks contain {len(blocks)} groups; expected {expected_groups}"
        )

    expected_rows, expected_cols = expected_shape
    for group_index, block in enumerate(blocks):
        if len(block) != expected_rows:
            raise ValueError(
                f"{run_path} {label} group {group_index} has {len(block)} rows; expected {expected_rows}"
            )
        for row_index, row in enumerate(block):
            if len(row) != expected_cols:
                raise ValueError(
                    f"{run_path} {label} group {group_index} row {row_index} has {len(row)} columns; expected {expected_cols}"
                )


def _uses_external_labels(payload: dict) -> float:
    config = payload.get("config", {})
    if payload.get("uses_external_labels") or config.get("uses_external_labels") or config.get("oracle_matching"):
        return 1.0

    suspicious_keys = ("external_label", "hidden_label", "oracle_label", "answer_key", "ground_truth")
    for container in (payload, config):
        if isinstance(container, dict):
            for key in container:
                lowered = str(key).lower()
                if any(token in lowered for token in suspicious_keys):
                    return 1.0
    return 0.0


EXPERIMENTS = {
    ("mmvp_vlm", "siglip-b16-224"): {
        "name": "mmvp_vlm_siglip_b16_group",
        "total_groups": 135,
        "kind": "2x2",
        "shape": (2, 2),
    },
    ("sugarcrepe_replace_rel", "siglip-b16-224"): {
        "name": "sugarcrepe_replace_rel_siglip_b16_1x2",
        "total_groups": 1406,
        "kind": "1x2",
        "shape": (1, 2),
    },
}


def extract_run_metrics(run_path: Path) -> tuple[str, str, str, dict, dict]:
    with run_path.open("rb") as f:
        payload = pickle.load(f)

    results = payload["results"]
    config = payload.get("config", {})
    dataset = config.get("dataset", "unknown")
    model = config.get("model", "unknown")
    experiment_info = EXPERIMENTS.get((dataset, model))
    if experiment_info is None:
        raise ValueError(f"{run_path} has unsupported dataset/model pair: {dataset}/{model}")

    experiment = experiment_info["name"]
    method_name = f"ttm_{model}"
    baseline_name = f"raw_{model}"
    uses_external_labels = _uses_external_labels(payload)

    selected = results.get("match/num_selected_groups", [])
    total_groups = experiment_info["total_groups"]
    final_selected_fraction = None
    if selected:
        final_selected_fraction = float(selected[-1]) / total_groups

    if experiment_info["kind"] == "2x2":
        if "initial_similarity_blocks" not in payload or "final_similarity_blocks" not in payload:
            raise ValueError(f"{run_path} lacks similarity blocks required for independent scoring")
        initial_blocks = payload["initial_similarity_blocks"]
        final_blocks = payload["final_similarity_blocks"]
        _validate_similarity_blocks(run_path, initial_blocks, total_groups, experiment_info["shape"], "initial")
        _validate_similarity_blocks(run_path, final_blocks, total_groups, experiment_info["shape"], "final")
        initial = _group_metrics_from_blocks(initial_blocks)
        final = _group_metrics_from_blocks(final_blocks)
        raw_group = initial["group_score"]
        simplematch = initial["group_match_score"]
        ttm_group = final["group_score"]
        ttm_groupmatch = final["group_match_score"]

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
    else:
        if "initial_similarity_blocks" not in payload or "final_similarity_blocks" not in payload:
            raise ValueError(f"{run_path} lacks similarity blocks required for independent scoring")
        initial_blocks = payload["initial_similarity_blocks"]
        final_blocks = payload["final_similarity_blocks"]
        _validate_similarity_blocks(run_path, initial_blocks, total_groups, experiment_info["shape"], "initial")
        _validate_similarity_blocks(run_path, final_blocks, total_groups, experiment_info["shape"], "final")
        initial = _individual_metrics_from_blocks(initial_blocks)
        final = _individual_metrics_from_blocks(final_blocks)
        raw_individual = initial["individual_match_score"]
        ttm_individual = final["individual_match_score"]

        baseline_metrics = {
            "individual_match_score": raw_individual,
            "uses_external_labels": uses_external_labels,
        }
        method_metrics = {
            "individual_match_score": ttm_individual,
            "ttm_gain_over_raw": ttm_individual - raw_individual,
            "final_selected_fraction": final_selected_fraction if final_selected_fraction is not None else 0.0,
            "uses_external_labels": uses_external_labels,
        }

    return experiment, baseline_name, method_name, baseline_metrics, method_metrics


def _mean_metrics(runs: list[dict]) -> dict:
    keys = sorted({key for run in runs for key in run})
    averaged = {}
    for key in keys:
        values = [run[key] for run in runs if run.get(key) is not None]
        if values:
            averaged[key] = statistics.fmean(values)
    return averaged


def score_runs(run_paths: list[Path]) -> dict:
    grouped: dict[str, dict[str, list[dict]]] = {}
    for run_path in run_paths:
        experiment, baseline_name, method_name, baseline_metrics, method_metrics = extract_run_metrics(run_path)
        grouped.setdefault(experiment, {}).setdefault(baseline_name, []).append(baseline_metrics)
        grouped.setdefault(experiment, {}).setdefault(method_name, []).append(method_metrics)

    return {
        "experiments": {
            experiment: {
                "results": {name: _mean_metrics(runs) for name, runs in sorted(methods.items())}
            }
            for experiment, methods in sorted(grouped.items())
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
