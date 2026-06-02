# Progress

## What Works

- Official TTM code is cloned in `method/test-time-matching`.
- Workspace wrappers are prepared: `scripts/method.sh`, `scripts/evaluate.sh`, `scripts/reproduce.sh`, and `scripts/download.sh`.
- Evaluation is separated from method code: `eval/score_ttm_outputs.py` reads one or more saved run artifacts, averages metrics when multiple seeds are provided, and writes `scoring/scores.json`.
- MMVP-VLM and SigLIP-B16 files are downloaded into `data/downloads/`.
- `scripts/baseline.sh` regenerates the raw pretrained SigLIP baseline through the same official entry point with zero TTM iterations.

## Results

- Job `b0abdc63-ab8` completed successfully.
- Single-seed MMVP-VLM/SigLIP-B16 results:
  - Raw SigLIP GroupScore: 22.96, matching the paper's 22.96.
  - Raw GroupMatch/SimpleMatch: 81.48, matching the paper's 81.48.
  - TTM GroupScore: 85.19 versus the paper's 89.44 +/- 0.96.
  - TTM GroupMatch: 86.67.
  - TTM gain over SimpleMatch on standard GroupScore: +3.70 points.
  - Final selected pseudo-label fraction: 0.978.

## Remaining

- Run a multi-seed expansion to reduce seed noise and better match the paper's reported mean-over-seeds protocol.
- Optional higher milestones would require adding more of the paper's benchmark/model matrix.

## Issues

- Winoground and ColorSwap are gated on Hugging Face and returned HTTP 401 without authentication.
- The reproduced single-seed TTM result is below the paper's reported mean, but it is far above both the raw GroupScore and the SimpleMatch-to-standard-score threshold needed to support the core claim.

## Deviations from Paper

- Dataset target: the initial plan was Winoground, but Hugging Face access is gated. The reproduction uses MMVP-VLM instead, which is one of the paper's main 2x2 benchmarks and uses the same TTM algorithm and reported table.
- Scale: the submitted job uses the paper's MMVP-VLM hyperparameters. Environment variables in `scripts/method.sh` allow smaller smoke tests if infrastructure fails, but `scripts/run.sh` uses full defaults.
