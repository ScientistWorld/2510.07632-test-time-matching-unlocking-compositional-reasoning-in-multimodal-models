# Evaluation

## Tasks

Two fixed benchmarks, both with the fixed pretrained SigLIP-B16 backbone (`google/siglip-base-patch16-224`):

| task | groups | group shape | experiment |
|---|---|---|---|
| `mmvp_vlm` | 135 | 2 images x 2 captions | `mmvp_vlm_siglip_b16_group` |
| `sugarcrepe_replace_rel` | 1406 | 1 image x 2 captions | `sugarcrepe_replace_rel_siglip_b16_1x2` |

Every group is listed in `data/tasks/<task>.json` (image paths under `data/downloads/datasets/`, caption strings). Inside each group the order of images and captions is arbitrary: which caption belongs to which image is not given anywhere a system can read. A system sees every group's images and captions, unlabeled, and must output a similarity score for every image-caption pair of every group.

## Slices

- **Train slice**: one third of each task's groups (45 MMVP, 469 SugarCrepe). Their answers are public in `eval/train/labels.json` for development. `scripts/evaluate_train.sh` writes `scoring/scores_train.json`; `scripts/evaluate.sh` writes the same numbers to `scoring/scores.json`.
- **Test slice**: the other two thirds (90 MMVP, 937 SugarCrepe). Their answers exist only in the hidden test, `scripts/evaluate_test.sh`, which writes `scoring/scores_test.json`. This is what is ranked.
- The split is stratified: both slices hold the same share of groups that the raw backbone already gets right and, on MMVP, of each question category. So train and test numbers are directly comparable.

Both slices are scored from the same submitted outputs, which cover all groups. Using the train answers inside a system is external supervision and breaks the task's constraint (see `scoring/CONSTRAINTS.md`).

## Metrics (higher is better, in percent of the slice's groups)

- `group_score` (MMVP): every true image-caption pair scores strictly higher than every other caption in its image's row and every other image in its caption's column.
- `group_match_score` (MMVP): the true matching has strictly the largest total similarity among all one-to-one matchings of the group.
- `individual_match_score` (SugarCrepe): the correct caption scores strictly higher than the other caption.

Ties count as wrong, so constant outputs score 0.

## Submission format

One JSON file per run, anywhere under `method_outputs/`:

```json
{"format": "grouped_similarity_v2",
 "task": "mmvp_vlm",
 "method": "my_method_name",
 "run": "seed0",
 "group_ids": ["mm0000", "mm0001", "..."],
 "blocks": [[[s00, s01], [s10, s11]], "..."]}
```

`blocks[k][i][j]` is the score of image `i` and caption `j` of group `group_ids[k]`, in the order the task file lists them. `group_ids` may be omitted, in which case blocks must follow the task file's group order. Any other keys are ignored.

## Runs, failures and what gets scored

- The evaluators take no arguments. They score every method with artifacts under `method_outputs/`, on every task.
- A method's score on a task is the mean over its runs. **Four runs are required** (the source paper reports means over four runs). A missing run counts as 0, and every run found is included in the mean. A deterministic method may submit four identical runs.
- A run scores 0 on every metric of its task if any of these hold: its group count or ids do not match the task, a block has the wrong shape, or a value is non-numeric, NaN or infinite. A method that has no runs for a task scores 0 there.
- The evaluators read only the similarity blocks. Self-reported metrics, flags or other fields in an artifact are never used.
- `scoring/scores_test.json` is deleted before the hidden test runs, so a failed evaluation leaves no file.

## Ranking

Experiment weights: MMVP 0.65 (`group_score` coefficient 1.0, `group_match_score` 0.4) and SugarCrepe 0.35 (`individual_match_score` 1.0).

## Reference numbers

Test slice, mean of four runs, from `scoring/scores_test.json`:

| method | MMVP group_score | MMVP group_match_score | SugarCrepe individual_match_score |
|---|---|---|---|
| raw pretrained scores | 25.56 | 82.22 | 70.54 |
| best group assignment of the raw scores | 82.22 | 82.22 | 70.54 |
| reference system | 85.28 | 86.39 | 76.84 |

The source paper reports, on the full benchmarks (all groups): raw 22.96, group-assignment 81.48 and proposed system 89.44 on MMVP-VLM, and raw 70.48 and proposed system 76.23 on SugarCrepe Replace Relation.
