# Scientist Constraints

## Model

Use the fixed pretrained `google/siglip-base-patch16-224` backbone (`data/downloads/models/`) for both experiments. A larger model, another pretrained model or an MLLM judge would confound the claim, which is about improving a fixed pretrained VLM.

## Data

- A system may read only the task files `data/tasks/mmvp_vlm.json` and `data/tasks/sugarcrepe_replace_rel.json` and the images they reference under `data/downloads/datasets/`. It may process every group of both tasks, train and test, as long as it never uses their answers.
- Do not use any answer source inside a system. That covers the train-slice answers in `eval/train/labels.json` (they are for measuring, not for training or selection), the benchmarks' original annotation files (MMVP-VLM `Questions.csv`, SugarCrepe `replace_rel.json`), COCO caption annotations, and any other image-caption corpus or human annotation.
- Do not change `data/tasks/*.json`. The evaluators score blocks against the groups and orders listed there.

## Evaluation

- Write one `grouped_similarity_v2` JSON artifact per run under `method_outputs/` (format in `briefing/evaluation.md`), with four runs per method and task.
- The GroupScore, GroupMatch and individual-match definitions are fixed by `eval/`. Do not edit `eval/` or the scoring scripts.

## Compliance Checklist

- [ ] Model is `google/siglip-base-patch16-224`
- [ ] Inputs are only `data/tasks/*.json` and their images
- [ ] No labels of any kind are used inside the system, including the train-slice answers
- [ ] Four runs per method and task under `method_outputs/`, scored by `scripts/evaluate_train.sh` / `scripts/evaluate_test.sh`
