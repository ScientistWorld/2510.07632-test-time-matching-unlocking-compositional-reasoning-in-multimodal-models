# Progress

## What Works

- Official TTM code is cloned in `method/test-time-matching`.
- Workspace wrappers are prepared: `scripts/method.sh`, `scripts/evaluate.sh`, `scripts/reproduce.sh`, and `scripts/download.sh`.
- Evaluation is separated from method code: `eval/score_ttm_outputs.py` reads one or more saved run artifacts, averages metrics when multiple seeds are provided, and writes `scoring/scores.json`. Default latest-artifact discovery now lives in `eval/find_latest_result.py` rather than `method/`.
- MMVP-VLM and SigLIP-B16 files are downloaded into `data/downloads/`.
- `scripts/baseline.sh` regenerates the raw pretrained SigLIP baseline through the same official entry point with zero TTM iterations.
- Audit fixes completed after continuation: group matching/evaluation now support general injective `M <= N` groups, global matching accepts rectangular assignment matrices, and saved artifacts with `oracle_matching=True` are scored with `uses_external_labels = 1.0`.
- Final packaging pass removes uncompleted SugarCrepe subset mappings from evaluators and makes evaluation wrappers prefer the exact reproduction artifact list (`tmp/reproduce_results.txt`, falling back to `tmp/current_ttm_results.txt`) instead of broad stale-artifact discovery.

## Results

- Current `scoring/scores.json` comes from job `b9455e5d-4c0`, which wrote fresh independently scorable artifacts:
  - `method_outputs/siglip-b16-224-mmvp_vlm-independent-scoring/seed3-th2.00-0.10-cosine-lr2e-05-cosine-lr_restart0.95-min_lr_factor0.1-wd0.05-betas(0.9, 0.999)-bs50-train_aug1-aug_resize1.1-10x20ep-shuffle-20260601-1805.pkl`
  - `method_outputs/siglip-b16-224-sugarcrepe_replace_rel-core-claim-plus/seed0-th2.10-0.00-cosine-lr1e-05-cosine-lr_restart0.95-min_lr_factor0.1-wd0.05-betas(0.9, 0.999)-bs100-train_aug0-10x20ep-shuffle-20260601-1818.pkl`
- Current scored results:
  - MMVP-VLM raw SigLIP: GroupScore 22.96, GroupMatch 81.48.
  - MMVP-VLM TTM: GroupScore 85.19, GroupMatch 85.19, gain over SimpleMatch +3.70, selected fraction 0.993, external-label use 0.0.
  - SugarCrepe Replace Relation raw SigLIP: individual match 70.48.
  - SugarCrepe Replace Relation TTM: individual match 75.11, gain +4.62, selected fraction 1.0, external-label use 0.0.
- This reaches `core_claim_plus`: the core MMVP claim is reproduced and the same algorithm improves a second public 1x2 setting where matching-metric gains cannot explain the improvement.
- Earlier MMVP-only jobs `b0abdc63-ab8` and `dc43f918-3fe` were useful for debugging and multi-seed comparison, but the final scored artifacts are the ones above because they include the required independently scorable similarity-block payload.
- The stricter evaluator scores saved per-group similarity blocks rather than trusting method-reported aggregate metrics.

## Remaining

- Optional higher milestones would require adding more of the paper's benchmark/model matrix, such as the remaining SugarCrepe subsets, another VLM backbone, or the WhatsUp variants.

## Issues

- Winoground and ColorSwap are gated on Hugging Face and returned HTTP 401 without authentication.
- The reproduced multi-seed TTM result is below the paper's reported mean, but it is far above raw GroupScore and above the SimpleMatch-to-standard-score threshold needed to support the core claim.
- The login shell lacks `numpy`, so unpickling saved run artifacts with `scripts/evaluate.sh` fails outside the container. The reproducible container setup installs `numpy`, and previous compute jobs successfully ran the evaluator there.
- `README.md` appears as a harness-mounted character device and cannot be removed or hashed from the workspace (`Device or resource busy`). It is not used by the reproduction deliverables.
- Older MMVP artifacts do not include similarity blocks, so the stricter evaluator intentionally cannot score them. Fresh artifacts from job `b9455e5d-4c0` include the required `ttm_similarity_blocks_v1` payload.

## Deviations from Paper

- Dataset target: the initial plan was Winoground, but Hugging Face access is gated. The reproduction uses MMVP-VLM instead, which is one of the paper's main 2x2 benchmarks and uses the same TTM algorithm and reported table.
- Scale: the submitted job uses the paper's MMVP-VLM hyperparameters. Environment variables in `scripts/method.sh` allow smaller smoke tests if infrastructure fails, but `scripts/run.sh` uses full defaults.
- Reporting: `scoring/scores.json` reports the fresh MMVP seed 3 and SugarCrepe seed 0 artifacts from job `b9455e5d-4c0`, because these include similarity blocks for independent scoring.
- Added SugarCrepe Replace Relation as a second public setting from the paper because it is accessible and tests the claim that TTM improves performance even when GroupMatch and GroupScore coincide.
- The remaining public SugarCrepe Table 6 subsets were scoped but not completed before final verification, so they are not listed as scored targets.
