#!/usr/bin/env python3
"""Held-out test-slice scorer for saved Test-Time Matching result artifacts.

This evaluator is intentionally self-contained inside eval/test/. It reads
saved similarity-block artifacts and computes metrics on the complement of the
visible train slice without importing method code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import statistics
import sys
from itertools import permutations
from pathlib import Path


SLICE = "test"


EXPERIMENTS = {
    ("mmvp_vlm", "siglip-b16-224"): {
        "name": "mmvp_vlm_siglip_b16_group",
        "kind": "2x2",
        "total_groups": 135,
        "shape": (2, 2),
    },
    ("sugarcrepe_replace_rel", "siglip-b16-224"): {
        "name": "sugarcrepe_replace_rel_siglip_b16_1x2",
        "kind": "1x2",
        "total_groups": 1406,
        "shape": (1, 2),
    },
}


def _is_scorable_artifact(path: Path) -> tuple[bool, str]:
    try:
        with path.open("rb") as f:
            payload = pickle.load(f)
    except Exception as exc:
        return False, f"could not load pickle: {exc}"

    config = payload.get("config", {})
    dataset = config.get("dataset", "unknown")
    model = config.get("model", "unknown")
    if (dataset, model) not in EXPERIMENTS:
        return False, f"unsupported dataset/model pair: {dataset}/{model}"
    if "initial_similarity_blocks" not in payload or "final_similarity_blocks" not in payload:
        return False, "missing similarity blocks"
    return True, ""


def _discover_inputs(root: Path) -> list[Path]:
    candidates = sorted(root.glob("**/*.pkl"))
    if not candidates:
        raise SystemExit(f"No .pkl result artifacts found under {root}")

    selected = []
    skipped = []
    for candidate in candidates:
        is_scorable, reason = _is_scorable_artifact(candidate)
        if is_scorable:
            selected.append(candidate)
        else:
            skipped.append((candidate, reason))

    for candidate, reason in skipped:
        print(f"[test] skipping {candidate}: {reason}", file=sys.stderr)
    if not selected:
        raise SystemExit(f"No scorable .pkl result artifacts found under {root}")
    return selected


def _split_indices(num_items: int, experiment: str) -> list[int]:
    if num_items < 2:
        return list(range(num_items))

    keyed = []
    for index in range(num_items):
        digest = hashlib.sha256(f"{experiment}:{index}".encode("utf-8")).hexdigest()
        keyed.append((digest, index))

    train_count = num_items // 2
    selected = {index for _, index in sorted(keyed)[train_count:]}
    return [index for index in range(num_items) if index in selected]


def _slice_blocks(blocks: list, experiment: str) -> list:
    indices = _split_indices(len(blocks), experiment)
    sliced = [blocks[index] for index in indices]
    if not sliced:
        raise ValueError(f"{experiment} has no {SLICE} groups to score")
    return sliced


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


def _mean_abs(values: list[float]) -> float:
    return statistics.fmean(abs(value) for value in values) if values else 0.0


def _group_metrics_from_blocks(blocks: list[list[list[float]]]) -> dict[str, float]:
    group_scores = []
    group_match_scores = []
    group_score_margins = []
    group_match_margins = []
    for block in blocks:
        matrix = [[float(x) for x in row] for row in block]
        m = len(matrix)
        n = len(matrix[0])
        scale = _mean_abs([value for row in matrix for value in row]) + 1e-12

        row_margins = [
            matrix[i][i] - max(matrix[i][j] for j in range(n) if j != i)
            for i in range(m)
        ]
        column_margins = [
            matrix[i][i] - max(matrix[j][i] for j in range(m) if j != i)
            for i in range(m)
        ]
        text_correct = all(margin > 0.0 for margin in row_margins)
        image_correct = all(margin > 0.0 for margin in column_margins)
        group_scores.append(float(text_correct and image_correct))
        group_score_margins.append(min(row_margins + column_margins) / scale)

        identity_score = sum(matrix[i][i] for i in range(m))
        best_other = max(
            sum(matrix[i][caption_indices[i]] for i in range(m))
            for caption_indices in permutations(range(n), m)
            if tuple(caption_indices) != tuple(range(m))
        )
        group_match_scores.append(float(identity_score > best_other))
        group_match_margins.append((identity_score - best_other) / (scale * m))

    return {
        "group_score": statistics.fmean(group_scores) * 100.0,
        "group_match_score": statistics.fmean(group_match_scores) * 100.0,
        "group_score_margin": statistics.fmean(group_score_margins) * 100.0,
        "group_match_margin": statistics.fmean(group_match_margins) * 100.0,
    }


def _individual_metrics_from_blocks(blocks: list[list[list[float]]]) -> dict[str, float]:
    correct = []
    margins = []
    for block in blocks:
        row = [float(x) for x in block[0]]
        scale = _mean_abs(row) + 1e-12
        margin = row[0] - max(row[1:])
        correct.append(float(margin > 0.0))
        margins.append(margin / scale)
    return {
        "individual_match_score": statistics.fmean(correct) * 100.0,
        "individual_margin": statistics.fmean(margins) * 100.0,
    }


def _artifact_method_names(payload: dict, model: str) -> tuple[str, str]:
    config = payload.get("config", {})
    baseline_name = (
        payload.get("baseline_name")
        or config.get("baseline_name")
        or f"raw_{model}"
    )
    method_name = (
        payload.get("method_name")
        or config.get("method_name")
        or f"ttm_{model}"
    )
    return str(baseline_name), str(method_name)


def extract_run_metrics(run_path: Path) -> tuple[str, str, str, dict, dict]:
    with run_path.open("rb") as f:
        payload = pickle.load(f)

    config = payload.get("config", {})
    dataset = config.get("dataset", "unknown")
    model = config.get("model", "unknown")
    experiment_info = EXPERIMENTS.get((dataset, model))
    if experiment_info is None:
        raise ValueError(f"{run_path} has unsupported dataset/model pair: {dataset}/{model}")

    experiment = experiment_info["name"]
    baseline_name, method_name = _artifact_method_names(payload, model)
    uses_external_labels = _uses_external_labels(payload)

    if "initial_similarity_blocks" not in payload or "final_similarity_blocks" not in payload:
        raise ValueError(f"{run_path} lacks similarity blocks required for independent scoring")

    raw_initial_blocks = payload["initial_similarity_blocks"]
    raw_final_blocks = payload["final_similarity_blocks"]
    _validate_similarity_blocks(run_path, raw_initial_blocks, experiment_info["total_groups"], experiment_info["shape"], "initial")
    _validate_similarity_blocks(run_path, raw_final_blocks, experiment_info["total_groups"], experiment_info["shape"], "final")
    initial_blocks = _slice_blocks(raw_initial_blocks, experiment)
    final_blocks = _slice_blocks(raw_final_blocks, experiment)

    selected = payload.get("results", {}).get("match/num_selected_groups", [])
    final_selected_fraction = 0.0
    if selected:
        final_selected_fraction = float(selected[-1]) / float(experiment_info["total_groups"])

    if experiment_info["kind"] == "2x2":
        initial = _group_metrics_from_blocks(initial_blocks)
        final = _group_metrics_from_blocks(final_blocks)
        simplematch = initial["group_match_score"]

        baseline_metrics = {
            "group_score": initial["group_score"],
            "group_match_score": simplematch,
            "group_score_margin": initial["group_score_margin"],
            "group_match_margin": initial["group_match_margin"],
            "uses_external_labels": uses_external_labels,
        }
        method_metrics = {
            "group_score": final["group_score"],
            "group_match_score": final["group_match_score"],
            "group_score_margin": final["group_score_margin"],
            "group_match_margin": final["group_match_margin"],
            "ttm_gain_over_simplematch": final["group_score"] - simplematch,
            "final_selected_fraction": final_selected_fraction,
            "uses_external_labels": uses_external_labels,
        }
    else:
        initial = _individual_metrics_from_blocks(initial_blocks)
        final = _individual_metrics_from_blocks(final_blocks)

        baseline_metrics = {
            "individual_match_score": initial["individual_match_score"],
            "individual_margin": initial["individual_margin"],
            "uses_external_labels": uses_external_labels,
        }
        method_metrics = {
            "individual_match_score": final["individual_match_score"],
            "individual_margin": final["individual_margin"],
            "ttm_gain_over_raw": final["individual_match_score"] - initial["individual_match_score"],
            "final_selected_fraction": final_selected_fraction,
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


def _filter_to_train_methods(scores: dict, train_scores_path: Path) -> dict:
    if not train_scores_path.exists():
        return scores

    train_scores = json.loads(train_scores_path.read_text())
    filtered = {"experiments": {}}
    for experiment, train_exp in train_scores.get("experiments", {}).items():
        expected_methods = sorted(train_exp.get("results", {}))
        test_exp = scores.get("experiments", {}).get(experiment)
        if test_exp is None:
            raise ValueError(f"Test slice did not produce experiment present in train scores: {experiment}")

        test_results = test_exp.get("results", {})
        missing = [name for name in expected_methods if name not in test_results]
        if missing:
            raise ValueError(
                f"Test slice is missing methods scored by train for {experiment}: {', '.join(missing)}"
            )

        filtered["experiments"][experiment] = {
            "results": {name: test_results[name] for name in expected_methods}
        }

    return filtered


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input",
        type=Path,
        nargs="*",
        help="Saved upstream .pkl run artifacts. If omitted, all artifacts under --root are scored.",
    )
    parser.add_argument("--root", type=Path, default=Path("/home/user/method_outputs"))
    parser.add_argument("--output", type=Path, default=Path("scoring/scores_test.json"))
    parser.add_argument("--train-scores", type=Path, default=Path("scoring/scores_train.json"))
    args = parser.parse_args()

    run_paths = args.input if args.input else _discover_inputs(args.root)
    scores = _filter_to_train_methods(score_runs(run_paths), args.train_scores)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scores, indent=2) + "\n")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
