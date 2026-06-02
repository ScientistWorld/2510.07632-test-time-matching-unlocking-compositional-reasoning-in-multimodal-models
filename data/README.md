# Data Layout

This workspace uses public image-caption matching benchmarks populated by `scripts/download.sh`.

Expected downloaded assets:

- `data/downloads/models/google_siglip-base-patch16-224/`: fixed pretrained SigLIP-B16 model and processor files.
- `data/downloads/datasets/mmvp_vlm/`: MMVP-VLM metadata and linked COCO validation images needed for the 2x2 grouped benchmark.
- `data/downloads/datasets/sugarcrepe/`: SugarCrepe Replace Relation JSON file and COCO validation images for the 1x2 hard-negative caption benchmark.

The evaluation expects submitted systems to produce compatible result artifacts containing per-group similarity matrices and metadata. The evaluator reads those artifacts and computes the scores; it does not import or run any implementation from `method/`.
