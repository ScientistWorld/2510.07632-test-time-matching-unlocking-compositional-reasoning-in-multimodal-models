#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# Estimated downloads: about 1.6 GB compressed; about 2.5 GB on disk after
# extracting COCO val2017 and storing the SigLIP-B16 weights.
#
# Only images and model weights are fetched. The benchmarks' annotation
# files are not: their order encodes the answers. data/tasks/*.json
# (committed) lists every group with a secretly shuffled image/caption order.
#
# This script is idempotent and downloads to workspace-local paths so a
# fresh clone can recover every external artifact.

set -euo pipefail

cd /home/user

ROOT="/home/user/data/downloads"
MODEL_DIR="$ROOT/models/google_siglip-base-patch16-224"
MMVP_DIR="$ROOT/datasets/mmvp_vlm"
SUGARCREPE_DIR="$ROOT/datasets/sugarcrepe"
SIGLIP_REVISION="7fd15f0689c79d79e38b1c2e2e2370a7bf2761ed"
MMVP_REVISION="211372d5357398f914d806d07dc305aea1f257d2"
SUGARCREPE_REVISION="0047054b243992f0fad63d6f64f7544862daf846"

download_file() {
  local url="$1"
  local out="$2"
  mkdir -p "$(dirname "$out")"
  if [ -s "$out" ]; then
    echo "skip $out"
    return
  fi
  local tmp="${out}.tmp"
  echo "download $url -> $out"
  curl -L --fail --retry 5 --connect-timeout 30 --output "$tmp" "$url"
  mv "$tmp" "$out"
}

hf_resolve_url() {
  local repo_type="$1"
  local repo="$2"
  local revision="$3"
  local filename="$4"
  python3 - "$repo_type" "$repo" "$revision" "$filename" <<'PY'
import sys
import urllib.parse

repo_type, repo, revision, filename = sys.argv[1:5]
quoted = "/".join(urllib.parse.quote(part) for part in filename.split("/"))
if repo_type == "dataset":
    print(f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{quoted}")
else:
    print(f"https://huggingface.co/{repo}/resolve/{revision}/{quoted}")
PY
}

download_hf_file() {
  local repo_type="$1"
  local repo="$2"
  local revision="$3"
  local filename="$4"
  local out="$5"
  download_file "$(hf_resolve_url "$repo_type" "$repo" "$revision" "$filename")" "$out"
}

for filename in \
  config.json \
  model.safetensors \
  preprocessor_config.json \
  special_tokens_map.json \
  spiece.model \
  tokenizer.json \
  tokenizer_config.json
do
  download_hf_file model google/siglip-base-patch16-224 "$SIGLIP_REVISION" "$filename" "$MODEL_DIR/$filename"
done

MMVP_MANIFEST="$(mktemp)"
python3 - > "$MMVP_MANIFEST" <<'PY'
import json
import urllib.request

with urllib.request.urlopen("https://huggingface.co/api/datasets/MMVP/MMVP_VLM/revision/211372d5357398f914d806d07dc305aea1f257d2") as response:
    siblings = json.load(response)["siblings"]

for sibling in siblings:
    filename = sibling["rfilename"]
    # Images only: Questions.csv encodes the answer key (statement k describes
    # image k), so it is not part of what a method may see. The gym's
    # label-free task files (data/tasks/) are committed.
    if filename == "README.md" or filename.endswith(".jpg"):
        print(filename)
PY

while IFS= read -r filename; do
  download_hf_file dataset MMVP/MMVP_VLM "$MMVP_REVISION" "$filename" "$MMVP_DIR/$filename"
done < "$MMVP_MANIFEST"
rm -f "$MMVP_MANIFEST"

download_file \
  "http://images.cocodataset.org/zips/val2017.zip" \
  "$SUGARCREPE_DIR/val2017.zip"

if [ ! -d "$SUGARCREPE_DIR/val2017" ]; then
  echo "extract $SUGARCREPE_DIR/val2017.zip -> $SUGARCREPE_DIR"
  python3 - "$SUGARCREPE_DIR/val2017.zip" "$SUGARCREPE_DIR" <<'PY'
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as zf:
    zf.extractall(sys.argv[2])
PY
fi

# The SugarCrepe annotation file (replace_rel.json, pinned at
# $SUGARCREPE_REVISION) names the correct caption, so it is not downloaded
# here. The images above plus the committed data/tasks/*.json are all a
# method needs. Only eval/test/build_tasks.py reads the annotations.

echo "downloads ready"
