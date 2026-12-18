#!/usr/bin/env python3
"""Build the label-free task files and the hidden answer keys (one-off, login node).

This is the only code that sees the benchmarks' original annotation files,
whose row/field order encodes the answer (MMVP-VLM: statement k describes
image k; SugarCrepe: ``caption`` is correct, ``negative_caption`` is not).

Usage: build_tasks.py            build tasks + a uniform random split (done once)
       build_tasks.py --resplit RAW_METHOD_DIR
                                  keep the tasks, redraw the split stratified by
                                  raw-model correctness (and MMVP category)

It writes
  data/tasks/<task>.json   every group, with group order, image order and
                           caption order shuffled by a secret, unrecorded RNG
                           (what a method is allowed to see)
  eval/train/labels.json   answers for the visible train slice (1/3 of groups)
  eval/test/labels.json    answers for the hidden test slice (2/3 of groups)

The shuffle uses ``secrets.SystemRandom`` and the seed is never stored, so
rerunning this script produces a *different* gym (new shuffle, new split) and
invalidates every stored score. It was run once; its outputs are committed.

Raw annotation files are fetched into eval/test/raw/ (gitignored) at pinned
revisions; they never go under data/.
"""

from __future__ import annotations

import csv
import json
import os
import secrets
import sys
import urllib.request
from pathlib import Path

ROOT = Path("/home/user")
RAW = ROOT / "eval" / "test" / "raw"
DATASETS = ROOT / "data" / "downloads" / "datasets"

MMVP_CSV_URL = (
    "https://huggingface.co/datasets/MMVP/MMVP_VLM/resolve/"
    "211372d5357398f914d806d07dc305aea1f257d2/Questions.csv"
)
SUGARCREPE_URL = (
    "https://raw.githubusercontent.com/RAIVNLab/sugar-crepe/"
    "0047054b243992f0fad63d6f64f7544862daf846/data/replace_rel.json"
)
TRAIN_FRACTION_DENOM = 3  # train = floor(n / 3) groups, test = the rest


def fetch(url: str, out: Path) -> Path:
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url) as resp:
            out.write_bytes(resp.read())
    return out


def mmvp_groups() -> list[dict]:
    path = fetch(MMVP_CSV_URL, RAW / "mmvp_vlm_Questions.csv")
    rows = list(csv.DictReader(path.open()))
    assert len(rows) == 270, len(rows)
    groups = []
    for k in range(0, len(rows), 2):
        a, b = rows[k], rows[k + 1]
        images = [f"mmvp_vlm/MLLM_VLM Images/{r['Type']}/{r['Question ID']}.jpg" for r in (a, b)]
        captions = [a["Statement"], b["Statement"]]
        groups.append({"images": images, "captions": captions, "truth": [0, 1]})
    return groups


def sugarcrepe_groups() -> list[dict]:
    path = fetch(SUGARCREPE_URL, RAW / "sugarcrepe_replace_rel.json")
    data = json.loads(path.read_text())
    assert len(data) == 1406, len(data)
    groups = []
    for _, item in data.items():
        groups.append({
            "images": [f"sugarcrepe/val2017/{item['filename']}"],
            "captions": [item["caption"], item["negative_caption"]],
            "truth": [0],
        })
    return groups


def shuffle_task(name: str, shape: list[int], groups: list[dict], rng: secrets.SystemRandom):
    order = list(range(len(groups)))
    rng.shuffle(order)
    presented, answers, ids = [], {}, []
    for pos, src in enumerate(order):
        g = groups[src]
        gid = f"{name[:2]}{pos:04d}"
        img_perm = list(range(len(g["images"])))
        cap_perm = list(range(len(g["captions"])))
        rng.shuffle(img_perm)
        rng.shuffle(cap_perm)
        images = [g["images"][i] for i in img_perm]
        captions = [g["captions"][j] for j in cap_perm]
        # presented image p is original image img_perm[p]; its true caption is
        # original caption truth[img_perm[p]], shown at position cap_perm.index(...)
        match = [cap_perm.index(g["truth"][img_perm[p]]) for p in range(len(images))]
        for p, rel in enumerate(images):
            if not (DATASETS / rel).exists():
                raise SystemExit(f"missing image {DATASETS / rel}; run scripts/download.sh first")
        presented.append({"id": gid, "images": images, "captions": captions})
        answers[gid] = match
        ids.append(gid)
    split = list(ids)
    rng.shuffle(split)
    n_train = len(ids) // TRAIN_FRACTION_DENOM
    train_ids, test_ids = set(split[:n_train]), set(split[n_train:])
    task = {
        "task": name,
        "group_shape": shape,
        "image_root": "data/downloads/datasets",
        "num_groups": len(presented),
        "note": "Image and caption order inside each group is arbitrary. Similarity blocks must "
                "be written in this file's group order, with rows = images and columns = captions "
                "in the order listed here.",
        "groups": presented,
    }
    return task, ids, {g: answers[g] for g in ids if g in train_ids}, {g: answers[g] for g in ids if g in test_ids}


def _raw_correct(block, match) -> bool:
    from itertools import permutations
    m, n = len(block), len(block[0])
    tot = sum(block[i][match[i]] for i in range(m))
    return all(tot > sum(block[i][p[i]] for i in range(m)) for p in permutations(range(n), m) if tuple(p) != tuple(match))


def resplit(raw_root: Path) -> None:
    """Re-draw the train/test split, stratified, keeping data/tasks unchanged.

    Strata: whether the fixed pretrained model's raw scores already pick the
    correct matching (GroupMatch for 2x2, the correct caption for 1x2), and,
    for MMVP-VLM, the visual-pattern category (from the image folder). Groups
    are sorted by stratum with a secret random tie order and every third one
    (secret random offset) goes to train, so both slices have the same mix of
    raw-easy and raw-hard groups. Only the answer files are rewritten.
    """
    rng = secrets.SystemRandom()
    train_path, test_path = ROOT / "eval" / "train" / "labels.json", ROOT / "eval" / "test" / "labels.json"
    train_labels, test_labels = json.loads(train_path.read_text()), json.loads(test_path.read_text())
    for name in list(train_labels["tasks"]):
        ids = train_labels["tasks"][name]["group_ids"]
        answers = {**train_labels["tasks"][name]["answers"], **test_labels["tasks"][name]["answers"]}
        task = json.loads((ROOT / "data" / "tasks" / f"{name}.json").read_text())
        category = {g["id"]: g["images"][0].split("/")[-2] if name == "mmvp_vlm" else "" for g in task["groups"]}
        raw = json.loads((raw_root / name / "seed0.json").read_text())
        assert raw["group_ids"] == ids
        easy = {gid: _raw_correct(b, answers[gid]) for gid, b in zip(ids, raw["blocks"])}
        order = sorted(ids, key=lambda g: (easy[g], category[g], rng.random()))
        offset = rng.randrange(TRAIN_FRACTION_DENOM)
        train_ids = {g for k, g in enumerate(order) if (k + offset) % TRAIN_FRACTION_DENOM == 0}
        train_labels["tasks"][name]["answers"] = {g: answers[g] for g in ids if g in train_ids}
        test_labels["tasks"][name]["answers"] = {g: answers[g] for g in ids if g not in train_ids}
        n_easy = sum(easy.values())
        print(f"{name}: train {len(train_ids)} (raw-correct {sum(easy[g] for g in train_ids)}), "
              f"test {len(ids) - len(train_ids)} (raw-correct {n_easy - sum(easy[g] for g in train_ids)})")
    train_path.write_text(json.dumps(train_labels) + "\n")
    test_path.write_text(json.dumps(test_labels) + "\n")


def main() -> None:
    if "--resplit" in sys.argv:
        resplit(Path(sys.argv[sys.argv.index("--resplit") + 1]))
        return
    if (ROOT / "data" / "tasks").exists() and "--force" not in sys.argv:
        raise SystemExit("data/tasks already exists; rebuilding reshuffles the gym and invalidates all "
                         "stored scores. Pass --force to rebuild anyway.")
    rng = secrets.SystemRandom()
    train_labels = {"slice": "train", "tasks": {}}
    test_labels = {"slice": "test", "tasks": {}}
    for name, shape, builder in (
        ("mmvp_vlm", [2, 2], mmvp_groups),
        ("sugarcrepe_replace_rel", [1, 2], sugarcrepe_groups),
    ):
        task, ids, train, test = shuffle_task(name, shape, builder(), rng)
        out = ROOT / "data" / "tasks" / f"{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(task, indent=1, ensure_ascii=False) + "\n")
        train_labels["tasks"][name] = {"group_ids": ids, "answers": train}
        test_labels["tasks"][name] = {"group_ids": ids, "answers": test}
        print(f"{name}: {len(ids)} groups, train {len(train)}, test {len(test)}")
    (ROOT / "eval" / "train" / "labels.json").write_text(json.dumps(train_labels) + "\n")
    (ROOT / "eval" / "test" / "labels.json").write_text(json.dumps(test_labels) + "\n")


if __name__ == "__main__":
    os.umask(0o007)
    main()
