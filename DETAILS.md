# Overview

- **Paper ID:** 2510.07632
- **Title:** Test-Time Matching: Unlocking Compositional Reasoning in Multimodal Models
- **Domain:** Multimodal vision-language reasoning
- **TL;DR:** The paper improves compositional image-caption matching by using group-level matching to create high-confidence pseudo-labels for test-time finetuning.

## Short Summary

The paper studies grouped compositional reasoning benchmarks where images and captions differ in subtle relations, attributes, colors, or order. It argues that standard GroupScore can underestimate model capability and introduces GroupMatch to evaluate the best group-level assignment. Its main algorithm, Test-Time Matching, repeatedly induces matchings on the test set, keeps high-confidence pseudo-labels, and finetunes the model without external labels. The reproduction targets the MMVP-VLM/SigLIP-B16 setting from the paper's main table.

## Key Results

- On MMVP-VLM with SigLIP-B16, the paper reports raw GroupScore 22.96, SimpleMatch 81.48, and TTM 89.44.
- TTM improves over SimpleMatch by using iterative pseudo-label finetuning while preserving the no-external-label constraint.

---

# Problem Definition

## Research Question

Can a vision-language system correctly align images and captions in compositional reasoning benchmarks where each group contains visually or linguistically similar alternatives? The task is difficult because correct answers depend on binding attributes, relations, object identity, order, or viewpoint rather than recognizing isolated words or objects.

## Why It Matters

These benchmarks expose failures that ordinary image-text retrieval or classification scores can hide. A good solution would make multimodal models more reliable when captions differ by subtle but semantically important compositional changes.

## Success Criteria

A successful system assigns the correct caption to each image within every evaluation group, improves over raw pretrained-model behavior, and does so without using any labels or extra supervised annotations. The system may look at every evaluation group's images and captions (unlabeled) before producing its scores, but it never learns which caption belongs to which image.

---

# Paper's Method

## Key Contribution

The paper introduces Test-Time Matching (TTM), an unsupervised test-time adaptation procedure for compositional image-text matching. It also introduces GroupMatch as a group-level score that exposes capability hidden by stricter per-row and per-column evaluation.

## Approach

For each group, the model computes all image-caption similarities. SimpleMatch selects the maximum-total matching within the group. TTM repeats this matching process over the test set: at each iteration it selects high-margin model-induced matchings as pseudo-labels, finetunes the same contrastive vision-language model on those pseudo-labels, and decays the confidence threshold to increase coverage.

For the reproduced MMVP-VLM/SigLIP-B16 setting, the paper uses group matching, a cosine threshold schedule from 2.0 to 0.1, 10 iterations, 20 epochs per iteration, AdamW with weight decay 0.05, cosine learning-rate decay with per-iteration restarts, and light resize/crop augmentation.

## Main Claims

Primary: matching-based evaluation and pseudo-labeling reveal and improve compositional reasoning ability in pretrained vision-language models without external supervision.

Secondary: iterative TTM improves standard GroupScore beyond SimpleMatch on 2x2 benchmarks, also works on 1xk benchmarks where GroupMatch does not change the metric, and extends to global matching without predefined groups.

---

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

---

# Reproduction Log

### Iteration 1: gpt-5.5
- **Milestone**: `core_claim` | **Status**: done
- **Working time**: 12m | **GPU**: 0.8h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-01 23:45] - none
- Read the paper and identified the core algorithm: group matching, SimpleMatch, and iterative TTM pseudo-label finetuning.
- Cloned the official implementation into `method/test-time-matching`.
- Prepared the MMVP-VLM/SigLIP-B16 reproduction target because Winoground and ColorSwap are gated without authentication.
- Added scripts, evaluator, scoring metadata, container dependencies, and downloaded MMVP-VLM plus SigLIP-B16.

### [2026-06-02 00:01] - core_claim
- Ran the official TTM algorithm end-to-end on MMVP-VLM with SigLIP-B16 and the paper's listed hyperparameters.
- Reproduced the raw baseline exactly at 22.96 GroupScore and 81.48 GroupMatch/SimpleMatch.
- TTM improved standard GroupScore to 85.19 without external labels, supporting the paper's central claim that test-time matching unlocks compositional group reasoning beyond raw VLM scoring.

### [2026-06-02 00:48] - core_claim
- Ran an additional three-seed reproduction using seeds 0, 1, and 2 with the same MMVP-VLM/SigLIP-B16 paper hyperparameters.
- The averaged TTM GroupScore was 84.20, with raw GroupScore still 22.96 and SimpleMatch/GroupMatch 81.48.
- This strengthens the core-claim reproduction but does not add another benchmark/model setting, so the milestone remains `core_claim`.

</details>

### Iteration 2: gpt-5.5
- **Milestone**: `core_claim` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:50] - method_runs
- Official Test-Time Matching code executed end-to-end on MMVP-VLM with SigLIP-B16.
- Saved run artifacts were produced under `method_outputs/` and evaluated by the separated evaluator.

### [2026-06-02 01:05] - core_claim
- Reproduced the paper's central claim on MMVP-VLM: test-time matching improves standard GroupScore without external labels.
- Raw SigLIP-B16 GroupScore is 22.96 and GroupMatch/SimpleMatch is 81.48, matching the paper's reported baseline values.
- Three-seed TTM average reaches 84.20 GroupScore, above SimpleMatch's standard-score transfer target and far above the raw baseline.

### [2026-06-02 01:35] - core_claim
- Continuation audit confirmed the implementation is the actual TTM algorithm rather than a surrogate.
- Fixed evaluation contract issues: default latest-result lookup no longer depends on `method/`, and oracle-label artifacts are now flagged by `uses_external_labels`.
- Generalized method support for injective group matching and rectangular global assignment, preserving the completed MMVP-VLM 2x2 reproduction.

</details>

### Iteration 3: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 7m | **GPU**: 0.3h
- **Jobs**: 3 total (3 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

</details>

### Iteration 4: gpt-5.5 (designer_stage_1)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 3 total (3 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

</details>

### Iteration 5: gpt-5.5 (designer_stage_2)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 3 total (3 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 3m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

</details>

### Iteration 7: gpt-5.5 (packager)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

</details>

### Iteration 8: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 12m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

### [2026-06-02 02:02] - core_claim_plus
- Expanded `reference.json`, evaluator mappings, target docs, and `scripts/reproduce.sh` to cover the remaining public SugarCrepe Table 6 subsets.
- Prepared a new submission to run Swap Attribute, Swap Object, and Add Attribute. Higher milestones are not claimed until those job results complete.

### [2026-06-02 02:20] - core_claim_plus
- Final verification found that the uncompleted SugarCrepe expansion created phantom targets not present in `scores.json`.
- Restored the public gym targets to the two completed experiments: MMVP-VLM and SugarCrepe Replace Relation.

</details>

### Iteration 9: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 14m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

### [2026-06-02 02:02] - core_claim_plus
- Expanded `reference.json`, evaluator mappings, target docs, and `scripts/reproduce.sh` to cover the remaining public SugarCrepe Table 6 subsets.
- Prepared a new submission to run Swap Attribute, Swap Object, and Add Attribute. Higher milestones are not claimed until those job results complete.

### [2026-06-02 02:20] - core_claim_plus
- Final verification found that the uncompleted SugarCrepe expansion created phantom targets not present in `scores.json`.
- Restored the public gym targets to the two completed experiments: MMVP-VLM and SugarCrepe Replace Relation.

### [2026-06-02 02:30] - core_claim_plus
- Re-audited method fidelity and scoring separation with subagents; no method-surrogate issue was found.
- Removed leftover evaluator mappings for uncompleted SugarCrepe subsets and made evaluation wrappers score exact reproduction artifacts when a result list is present.
- Re-ran `python validate.py --compare`; all checks passed.

### [2026-06-02 02:45] - core_claim_plus
- Final verification hardened evaluator artifact validation, pinned download revisions, and cleaned method-agnostic documentation.
- Re-ran validation and URL checks; the completed MMVP-VLM and SugarCrepe Replace Relation gym remains at `core_claim_plus`.

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 14m | **GPU**: 3.6h
- **Jobs**: 7 total (6 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

### [2026-06-02 02:02] - core_claim_plus
- Expanded `reference.json`, evaluator mappings, target docs, and `scripts/reproduce.sh` to cover the remaining public SugarCrepe Table 6 subsets.
- Prepared a new submission to run Swap Attribute, Swap Object, and Add Attribute. Higher milestones are not claimed until those job results complete.

### [2026-06-02 02:20] - core_claim_plus
- Final verification found that the uncompleted SugarCrepe expansion created phantom targets not present in `scores.json`.
- Restored the public gym targets to the two completed experiments: MMVP-VLM and SugarCrepe Replace Relation.

### [2026-06-02 02:30] - core_claim_plus
- Re-audited method fidelity and scoring separation with subagents; no method-surrogate issue was found.
- Removed leftover evaluator mappings for uncompleted SugarCrepe subsets and made evaluation wrappers score exact reproduction artifacts when a result list is present.
- Re-ran `python validate.py --compare`; all checks passed.

### [2026-06-02 02:45] - core_claim_plus
- Final verification hardened evaluator artifact validation, pinned download revisions, and cleaned method-agnostic documentation.
- Re-ran validation and URL checks; the completed MMVP-VLM and SugarCrepe Replace Relation gym remains at `core_claim_plus`.

</details>

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 22m | **GPU**: 8.9h
- **Jobs**: 8 total (7 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

### [2026-06-02 02:02] - core_claim_plus
- Expanded `reference.json`, evaluator mappings, target docs, and `scripts/reproduce.sh` to cover the remaining public SugarCrepe Table 6 subsets.
- Prepared a new submission to run Swap Attribute, Swap Object, and Add Attribute. Higher milestones are not claimed until those job results complete.

### [2026-06-02 02:20] - core_claim_plus
- Final verification found that the uncompleted SugarCrepe expansion created phantom targets not present in `scores.json`.
- Restored the public gym targets to the two completed experiments: MMVP-VLM and SugarCrepe Replace Relation.

### [2026-06-02 02:30] - core_claim_plus
- Re-audited method fidelity and scoring separation with subagents; no method-surrogate issue was found.
- Removed leftover evaluator mappings for uncompleted SugarCrepe subsets and made evaluation wrappers score exact reproduction artifacts when a result list is present.
- Re-ran `python validate.py --compare`; all checks passed.

### [2026-06-02 02:45] - core_claim_plus
- Final verification hardened evaluator artifact validation, pinned download revisions, and cleaned method-agnostic documentation.
- Re-ran validation and URL checks; the completed MMVP-VLM and SugarCrepe Replace Relation gym remains at `core_claim_plus`.

### [2026-12-18] - core_claim_plus
- Hardening (iteration 11): hidden test rebuilt around secret per-group shuffles (answers only in `eval/`), a fail-closed no-argument evaluator over all JSON artifacts, 4-run means, paper per-task settings, and a stratified 1/3 train, 2/3 test split.
- Reference (mean of seeds 0-3, final code): full-set MMVP 85.56 GroupScore (paper 89.44), SugarCrepe Replace-Relation 76.26 (paper 76.23). Raw and SimpleMatch match the paper exactly (22.96 / 81.48 / 70.48).
- Hidden test: reference 85.28 / 86.39 / 76.84. Weaker variants score about -5.4 rank, the 4-seed ensemble +2.67 (CI excludes 0), and every forged or degenerate shortcut scores far below the reference. See `HARDENING.md`.

</details>


---

# Reproduction Milestones

**Current: core_claim_plus**

## Stop Justification
- Completed at milestone `core_claim_plus`.
