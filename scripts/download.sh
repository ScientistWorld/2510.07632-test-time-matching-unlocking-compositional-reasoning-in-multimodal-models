#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# This script should be idempotent — safe to run multiple times.
# It should skip files that already exist.
#
# Update the storage estimate below as you add downloads.
#
# Estimated total download size: ~1.9 GB
# Estimated disk usage after extraction: ~1.9 GB
#
# This script downloads to workspace-local paths so a future user with
# just this repository can recover every external artifact.

set -euo pipefail

cd /home/user

python3 - <<'PY'
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path("/home/user/data/downloads")


def download(url: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 0:
        print(f"skip {out}")
        return
    tmp = out.with_suffix(out.suffix + ".tmp")
    print(f"download {url} -> {out}")
    with urllib.request.urlopen(url) as response, tmp.open("wb") as f:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    tmp.replace(out)


def hf_api(path: str) -> dict:
    with urllib.request.urlopen(f"https://huggingface.co/api/{path}") as response:
        return json.load(response)


def hf_resolve(repo: str, filename: str, repo_type: str | None = None) -> str:
    quoted = "/".join(urllib.parse.quote(part) for part in filename.split("/"))
    if repo_type == "dataset":
        return f"https://huggingface.co/datasets/{repo}/resolve/main/{quoted}"
    return f"https://huggingface.co/{repo}/resolve/main/{quoted}"


model_repo = "google/siglip-base-patch16-224"
model_dir = ROOT / "models" / model_repo.replace("/", "_")
model_files = [
    "config.json",
    "model.safetensors",
    "preprocessor_config.json",
    "special_tokens_map.json",
    "spiece.model",
    "tokenizer.json",
    "tokenizer_config.json",
]
for filename in model_files:
    download(hf_resolve(model_repo, filename), model_dir / filename)

dataset_repo = "MMVP/MMVP_VLM"
dataset_dir = ROOT / "datasets" / "mmvp_vlm"
siblings = hf_api(f"datasets/{dataset_repo}")["siblings"]
for sibling in siblings:
    filename = sibling["rfilename"]
    if filename == ".gitattributes":
        continue
    if filename == "README.md" or filename == "Questions.csv" or filename.endswith(".jpg"):
        download(hf_resolve(dataset_repo, filename, repo_type="dataset"), dataset_dir / filename)

sugarcrepe_dir = ROOT / "datasets" / "sugarcrepe"
coco_zip = sugarcrepe_dir / "val2017.zip"
download("http://images.cocodataset.org/zips/val2017.zip", coco_zip)
if not (sugarcrepe_dir / "val2017").exists():
    print(f"extract {coco_zip} -> {sugarcrepe_dir}")
    with zipfile.ZipFile(coco_zip) as zf:
        zf.extractall(sugarcrepe_dir)

for subset in ["replace_rel", "swap_att", "swap_obj", "add_att"]:
    download(
        f"https://raw.githubusercontent.com/RAIVNLab/sugar-crepe/refs/heads/main/data/{subset}.json",
        sugarcrepe_dir / f"{subset}.json",
    )

print("downloads ready")
PY
