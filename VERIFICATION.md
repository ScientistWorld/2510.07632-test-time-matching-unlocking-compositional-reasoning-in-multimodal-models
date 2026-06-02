# Verification Report

## Initial Assessment

The workspace started at claimed milestone `core_claim_plus`. The implementation uses the paper's actual Test-Time Matching computation, and the saved reproduction artifacts show the core MMVP-VLM improvement plus an additional SugarCrepe Replace Relation setting. The evaluator is separated from `method/`, reads saved result artifacts, and `python3 validate.py` passes.

## Issues Found

- Minor: uncompleted SugarCrepe expansion targets were present in `reference.json`, `TARGETS.md`, `EXPERIMENTS.md`, and reproduction scripts even though no corresponding entries existed in `scores.json`.
- Minor: from-scratch-facing experiment documentation contained adaptation-specific wording.
- Minor: several diagnostic method-internal metrics had nonzero scoring coefficients even though the gym should rank submitted systems on scientific outcomes and the no-external-label constraint.
- Minor: `PROGRESS.md` mixed historical MMVP-only run summaries with the current scored artifacts, making the current status harder to read.

## Fixes Applied

- Restored scored public targets to the two completed experiments: `mmvp_vlm_siglip_b16_group` and `sugarcrepe_replace_rel_siglip_b16_1x2`.
- Updated `scripts/reproduce.sh` and `scripts/run.sh` so the final end-to-end flow reproduces the completed experiments only.
- Cleaned method-agnostic files (`briefing/evaluation.md`, `scoring/EXPERIMENTS.md`, and `scoring/TARGETS.md`) to avoid leaking implementation details.
- Set diagnostic coefficients for method-specific gain, selected-fraction, and margin metrics to `0.0`; retained positive scoring weight on outcome metrics and negative weight on `uses_external_labels`.
- Added `data/README.md` describing the portable data layout.
- Verified download URLs return HTTP 200 and confirmed there are no committed `shared/` references.
- Ran `python3 validate.py` successfully after the fixes.

## Final Judgment

This workspace is ready to serve as a research gym. Improve-mode agents can start from the reproduced Test-Time Matching implementation and saved artifacts. From-scratch agents can use the problem definition, data layout, and evaluator without importing the paper method. The main limitation is coverage: the gym validates the core claim plus one additional public benchmark setting, while gated benchmarks and remaining public SugarCrepe subsets are left for future expansion.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: limited to MMVP-VLM and SugarCrepe Replace Relation public settings
