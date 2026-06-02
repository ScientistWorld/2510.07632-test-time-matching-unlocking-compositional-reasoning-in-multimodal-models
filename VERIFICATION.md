# Verification Report

## Initial Assessment

The workspace started at `core_claim_plus` with completed MMVP-VLM and SugarCrepe Replace Relation reproductions. The claimed milestone was justified: the method artifacts show the paper's matching procedure improving the primary grouped matching metrics over raw SigLIP outputs, and `python validate.py --compare` passed.

## Issues Found

- High: the evaluator accepted partial or malformed similarity artifacts, which could allow truncated or cherry-picked outputs to be scored.
- Medium: `scoring/DIRECTION.md` and `briefing/evaluation.md` contained method-colored phrasing that was too revealing for from-scratch mode.
- Medium: the external-label constraint had too small a penalty and relied on a narrow self-report field.
- Medium: `scripts/download.sh` used mutable remote URLs and downloaded unused SugarCrepe subsets.
- Minor: `scoring/EXPERIMENTS.md` had stale wording about repeated seeds, and `data/README.md` described unused downloaded subsets.

## Fixes Applied

- Added exact artifact validation in `eval/score_ttm_outputs.py`, `eval/train/evaluate.py`, and `eval/test/evaluate.py`: expected group counts, block types, and matrix shapes are now checked before scoring.
- Strengthened external-label detection and made `uses_external_labels` a disqualifying constraint in `scoring/reference.json`.
- Cleaned method-agnostic documentation in `briefing/evaluation.md`, `scoring/EXPERIMENTS.md`, `scoring/DIRECTION.md`, and `data/README.md`.
- Pinned HuggingFace and GitHub dataset/model revisions in `scripts/download.sh`, removed unused subset downloads, and verified all referenced URLs return HTTP 200.
- Re-ran `python validate.py --compare`; all checks passed.

## Final Judgment

The workspace is ready to serve as a gym in improve mode and from-scratch mode. Evaluation is reusable for any method that writes the documented similarity artifacts, and the public scoring captures both benefit metrics and the no-external-label constraint.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: the train/test split still assumes canonical artifact order because existing result artifacts do not include explicit group IDs; full-length and shape validation now prevents truncation and malformed-output shortcuts.
