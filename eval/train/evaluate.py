#!/usr/bin/env python3
"""Visible train-slice scorer for grouped image-caption similarity artifacts.

Self-contained: imports nothing from method/ or eval/test/, and reads
nothing a method wrote except the similarity blocks themselves.

What it does
  * Discovers EVERY ``*.json`` under the outputs root (default
    /home/user/method_outputs) whose ``format`` is ``grouped_similarity_v2``.
    No agent-written list, no filtering by other score files.
  * Groups artifacts by (task, method). Each artifact is one run.
  * Scores each run on the train-slice groups against the answer key in
    eval/train/labels.json (the presented image/caption order in
    data/tasks/ is a secret shuffle, so the key is the only place the
    answers live).
  * Fails closed: a run with a missing/extra/misshapen group, a
    non-numeric, NaN or infinite value scores 0 on every metric. Every
    method gets every experiment; a missing experiment scores 0. Each
    (method, experiment) needs REQUIRED_RUNS runs; missing runs count as
    0 in the mean.
  * Ties are wrong (strict inequalities), so constant blocks score 0.

Usage: python3 eval/train/evaluate.py [--root DIR] [--output FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
from itertools import permutations
from pathlib import Path

SLICE = "train"
HERE = Path(__file__).resolve().parent
LABELS_PATH = HERE / "labels.json"
ARTIFACT_FORMAT = "grouped_similarity_v2"
REQUIRED_RUNS = 4
MAX_ARTIFACT_BYTES = 64 * 1024 * 1024
MAX_METHOD_NAME = 120

TASKS = {
    "mmvp_vlm": {
        "experiment": "mmvp_vlm_siglip_b16_group",
        "shape": (2, 2),
        "metrics": ("group_score", "group_match_score"),
    },
    "sugarcrepe_replace_rel": {
        "experiment": "sugarcrepe_replace_rel_siglip_b16_1x2",
        "shape": (1, 2),
        "metrics": ("individual_match_score",),
    },
}


def log(msg: str) -> None:
    print(f"[{SLICE}] {msg}", file=sys.stderr)


def load_labels() -> dict:
    data = json.loads(LABELS_PATH.read_text())
    out = {}
    for task, info in data["tasks"].items():
        ids = list(info["group_ids"])
        answers = {gid: tuple(int(x) for x in m) for gid, m in info["answers"].items()}
        out[task] = {"group_ids": ids, "index": {gid: k for k, gid in enumerate(ids)}, "answers": answers}
    return out


def worst_metrics(task: str) -> dict:
    return {m: 0.0 for m in TASKS[task]["metrics"]}


# ---------------------------------------------------------------- validation

def _as_matrix(block, shape) -> list[list[float]] | None:
    rows, cols = shape
    if not isinstance(block, list) or len(block) != rows:
        return None
    out = []
    for row in block:
        if not isinstance(row, list) or len(row) != cols:
            return None
        vals = []
        for x in row:
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                return None
            x = float(x)
            if not math.isfinite(x):
                return None
            vals.append(x)
        out.append(vals)
    return out


def ordered_blocks(payload: dict, task: str, labels: dict) -> tuple[list | None, str]:
    """Return blocks in canonical group order, or (None, reason)."""
    shape = TASKS[task]["shape"]
    expected = labels[task]["group_ids"]
    blocks = payload.get("blocks")
    if not isinstance(blocks, list):
        return None, "blocks missing or not a list"
    if len(blocks) != len(expected):
        return None, f"{len(blocks)} blocks, expected {len(expected)}"
    gids = payload.get("group_ids")
    if gids is None:
        order = list(range(len(expected)))
    else:
        if not isinstance(gids, list) or len(gids) != len(expected):
            return None, "group_ids has the wrong length"
        index = labels[task]["index"]
        if any(not isinstance(g, str) or g not in index for g in gids) or len(set(gids)) != len(gids):
            return None, "group_ids do not cover the task's groups exactly once"
        pos = {g: k for k, g in enumerate(gids)}
        order = [pos[g] for g in expected]
    out = []
    for k in order:
        m = _as_matrix(blocks[k], shape)
        if m is None:
            return None, f"block {k} is not a finite {shape[0]}x{shape[1]} numeric matrix"
        out.append(m)
    return out, ""


# ------------------------------------------------------------------- metrics

def _group_correct(s: list[list[float]], match: tuple[int, ...]) -> tuple[bool, bool]:
    """GroupScore and GroupMatch of one block under the true matching."""
    m, n = len(s), len(s[0])
    text_ok = all(s[i][match[i]] > s[i][j] for i in range(m) for j in range(n) if j != match[i])
    image_ok = all(s[i][match[i]] > s[k][match[i]] for i in range(m) for k in range(m) if k != i)
    true_total = sum(s[i][match[i]] for i in range(m))
    match_ok = all(
        true_total > sum(s[i][p[i]] for i in range(m))
        for p in permutations(range(n), m)
        if tuple(p) != tuple(match)
    )
    return text_ok and image_ok, match_ok


def run_metrics(task: str, blocks: list, labels: dict) -> dict:
    answers = labels[task]["answers"]
    ids = labels[task]["group_ids"]
    gs, gm = [], []
    for gid, block in zip(ids, blocks):
        if gid not in answers:
            continue
        a, b = _group_correct(block, answers[gid])
        gs.append(float(a))
        gm.append(float(b))
    if task == "sugarcrepe_replace_rel":
        return {"individual_match_score": 100.0 * statistics.fmean(gs)}
    return {"group_score": 100.0 * statistics.fmean(gs), "group_match_score": 100.0 * statistics.fmean(gm)}


# ----------------------------------------------------------------- discovery

def discover(root: Path, labels: dict) -> dict:
    """{(task, method): [metrics per run]}; invalid runs carry worst metrics."""
    runs: dict[tuple[str, str], list[dict]] = {}
    if not root.is_dir():
        log(f"outputs root {root} does not exist")
        return runs
    for path in sorted(root.rglob("*.json")):
        try:
            if not path.is_file() or path.stat().st_size > MAX_ARTIFACT_BYTES:
                continue
            payload = json.loads(path.read_text())
        except Exception:
            continue
        if not isinstance(payload, dict) or payload.get("format") != ARTIFACT_FORMAT:
            continue
        task, method = payload.get("task"), payload.get("method")
        if task not in TASKS or task not in labels:
            log(f"skip {path}: unknown task {task!r}")
            continue
        if not isinstance(method, str) or not method.strip() or len(method) > MAX_METHOD_NAME:
            log(f"skip {path}: invalid method name")
            continue
        method = method.strip()
        blocks, reason = ordered_blocks(payload, task, labels)
        if blocks is None:
            log(f"FAILED run {path} ({method}/{task}): {reason}; scored as worst")
            metrics = worst_metrics(task)
        else:
            metrics = run_metrics(task, blocks, labels)
        log(f"run {method}/{task} {path.name}: {json.dumps({k: round(v, 3) for k, v in metrics.items()})}")
        runs.setdefault((task, method), []).append(metrics)
    return runs


def aggregate(runs: dict) -> dict:
    methods = sorted({method for _, method in runs})
    experiments = {}
    for task, spec in TASKS.items():
        results = {}
        for method in methods:
            got = list(runs.get((task, method), []))
            if len(got) < REQUIRED_RUNS:
                log(f"{method}/{task}: {len(got)} run(s), {REQUIRED_RUNS} required; "
                    f"{REQUIRED_RUNS - len(got)} missing run(s) scored as worst")
                got += [worst_metrics(task) for _ in range(REQUIRED_RUNS - len(got))]
            results[method] = {m: statistics.fmean(r[m] for r in got) for m in spec["metrics"]}
        experiments[spec["experiment"]] = {"results": results}
    return {"experiments": experiments}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path,
                        default=Path(os.environ.get("GYM_OUTPUTS_ROOT", "/home/user/method_outputs")))
    parser.add_argument("--output", type=Path, default=Path("/home/user/scoring/scores_train.json"))
    args = parser.parse_args()

    labels = load_labels()
    scores = aggregate(discover(args.root, labels))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")
    tmp.replace(args.output)
    print(json.dumps(scores, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
