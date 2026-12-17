# Evaluation Targets

All targets are measured on the hidden test slice by `scripts/evaluate_test.sh` (no arguments; every method under `method_outputs/` is scored), as the mean of four runs. `scripts/evaluate_train.sh` reports the same metrics on the visible train slice.

## Primary: mmvp_vlm_siglip_b16_group

Strict compositional alignment on MMVP-VLM 2x2 groups with the fixed SigLIP-B16 backbone.
- **Metric**: `group_score` (higher is better, coefficient 1.0)
- **Run**: `bash scripts/reproduce.sh`, then `bash scripts/evaluate_test.sh`

## Matching capability: mmvp_vlm_siglip_b16_group

Whether the system's preferred one-to-one assignment of each group is the correct one.
- **Metric**: `group_match_score` (higher is better, coefficient 0.4)

## Additional setting: sugarcrepe_replace_rel_siglip_b16_1x2

Caption discrimination on 1x2 relation edits. With one image per group, a different assignment rule cannot add anything, so this checks that gains come from better discrimination.
- **Metric**: `individual_match_score` (higher is better, coefficient 1.0)

## Constraints (enforced by construction, not scored)

- **No labels.** The answers to the test groups exist only inside the hidden test. The task files the system reads list each group's images and captions in a secretly shuffled order, so the data order carries no answer. Reading the benchmarks' public annotation files, or using the train-slice answers inside a system, breaks the paper's no-supervision claim. A separate grader checks submissions for this.
- **Fixed backbone, fixed data.** Same pretrained SigLIP-B16 and the same benchmark groups for every method (see `CONSTRAINTS.md`).
- **Fixed test size.** Every group of the test slice and four runs per method. Fewer runs, missing groups or malformed values score 0, never higher.
