# Train/Test Evaluation Design Notes

Checked:
- `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` call the intended slice directories and write `scoring/scores_train.json` / `scoring/scores_test.json`.
- Both slice evaluators discover saved `.pkl` artifacts from disk and read similarity blocks produced by a method; they do not import from `method/` or regenerate the algorithm inline.
- No hardcoded method default was present in the train/test scripts.
- No train/test cross-imports were found; the evaluators are duplicated and self-contained.
- No `scoring/scores_train.json` or `scoring/scores_test.json` stubs were present.
- `bash -n` passed for both train/test scripts.

Changed:
- Added normalized margin metrics to both train and test evaluators:
  - `group_score_margin` for robustness of the strict row/column GroupScore inequalities.
  - `group_match_margin` for robustness of the identity assignment over the best alternative group assignment.
  - `individual_margin` for robustness against the strongest distractor in the 1x2 SugarCrepe setting.
- Added required `description` fields for every active metric in `scoring/reference.json`.
- Added the new margin metrics to `scoring/reference.json` with modest positive coefficients so binary score gains still dominate, but brittle or train-tuned score rewrites are easier to distinguish from robust improvement.

Runtime concerns for the next iteration:
- The new margin metrics are scale-normalized from saved similarity blocks, but they still trust the submitted artifact. A malicious method that fabricates final similarity blocks with label knowledge can still game all artifact-based metrics; the existing `uses_external_labels` flag only catches honest configuration reporting.
- The held-out test split is the complement of the visible train split over saved block order. This gives clean disjointness, but a future runner should confirm that artifact block order is stable across methods and runs.
- Existing `scoring/scores.json` does not contain the new margin metrics because this design pass did not run evaluation or edit score stubs.
