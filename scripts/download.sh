#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# This script is idempotent and downloads to workspace-local paths so a
# fresh clone can recover every external artifact.

set -euo pipefail

cd /home/user

ROOT="/home/user/data/downloads"
MODEL_DIR="$ROOT/models/google_siglip-base-patch16-224"
MMVP_DIR="$ROOT/datasets/mmvp_vlm"
SUGARCREPE_DIR="$ROOT/datasets/sugarcrepe"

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
  local filename="$3"
  python3 - "$repo_type" "$repo" "$filename" <<'PY'
import sys
import urllib.parse

repo_type, repo, filename = sys.argv[1:4]
quoted = "/".join(urllib.parse.quote(part) for part in filename.split("/"))
if repo_type == "dataset":
    print(f"https://huggingface.co/datasets/{repo}/resolve/main/{quoted}")
else:
    print(f"https://huggingface.co/{repo}/resolve/main/{quoted}")
PY
}

download_hf_file() {
  local repo_type="$1"
  local repo="$2"
  local filename="$3"
  local out="$4"
  download_file "$(hf_resolve_url "$repo_type" "$repo" "$filename")" "$out"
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
  download_hf_file model google/siglip-base-patch16-224 "$filename" "$MODEL_DIR/$filename"
done

MMVP_MANIFEST="$(mktemp)"
python3 - > "$MMVP_MANIFEST" <<'PY'
import json
import urllib.request

with urllib.request.urlopen("https://huggingface.co/api/datasets/MMVP/MMVP_VLM") as response:
    siblings = json.load(response)["siblings"]

for sibling in siblings:
    filename = sibling["rfilename"]
    if filename in {"README.md", "Questions.csv"} or filename.endswith(".jpg"):
        print(filename)
PY

while IFS= read -r filename; do
  download_hf_file dataset MMVP/MMVP_VLM "$filename" "$MMVP_DIR/$filename"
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

for subset in replace_rel swap_att swap_obj add_att; do
  download_file \
    "https://raw.githubusercontent.com/RAIVNLab/sugar-crepe/refs/heads/main/data/${subset}.json" \
    "$SUGARCREPE_DIR/${subset}.json"
done

echo "downloads ready"
