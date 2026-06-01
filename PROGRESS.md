# Progress

## What Works

- Official TTM code is cloned in `method/test-time-matching`.
- Workspace wrappers are prepared: `scripts/method.sh`, `scripts/evaluate.sh`, `scripts/reproduce.sh`, and `scripts/download.sh`.
- Evaluation is separated from method code: `eval/score_ttm_outputs.py` reads saved run artifacts and writes `scoring/scores.json`.
- MMVP-VLM and SigLIP-B16 files are downloaded into `data/downloads/`.

## Results

- No compute job has completed yet. The first submitted job targets MMVP-VLM with SigLIP-B16.

## Remaining

- Submit a GPU job to run TTM end-to-end.
- Inspect `scoring/scores.json` after the job and compare against `scoring/reference.json`.

## Issues

- Winoground and ColorSwap are gated on Hugging Face and returned HTTP 401 without authentication.

## Deviations from Paper

- Dataset target: the initial plan was Winoground, but Hugging Face access is gated. The reproduction uses MMVP-VLM instead, which is one of the paper's main 2x2 benchmarks and uses the same TTM algorithm and reported table.
- Scale: the submitted job uses the paper's MMVP-VLM hyperparameters. Environment variables in `scripts/method.sh` allow smaller smoke tests if infrastructure fails, but `scripts/run.sh` uses full defaults.
