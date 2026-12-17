# Data Layout

- `data/tasks/mmvp_vlm.json` (135 groups, 2 images x 2 captions) and `data/tasks/sugarcrepe_replace_rel.json` (1406 groups, 1 image x 2 captions) are committed. They list every group of the two benchmarks: an opaque group id, image paths relative to `data/downloads/datasets/`, and caption strings. Group order, image order and caption order were shuffled with a secret, unrecorded RNG, so nothing here reveals which caption belongs to which image. The answer keys are in `eval/train/labels.json` (train slice) and in the hidden test (test slice).
- `data/downloads/` is populated by `scripts/download.sh` and gitignored:
  - `models/google_siglip-base-patch16-224/`: the fixed pretrained SigLIP-B16 model and processor files.
  - `datasets/mmvp_vlm/MLLM_VLM Images/`: MMVP-VLM images (pinned Hugging Face revision).
  - `datasets/sugarcrepe/val2017/`: COCO val2017 images used by SugarCrepe.

The benchmarks' annotation files (MMVP-VLM `Questions.csv`, SugarCrepe `replace_rel.json`) are not downloaded into `data/`, because their row order encodes the answers. Only the task builder `eval/test/build_tasks.py` reads them.
