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

A successful system assigns the correct caption to each image within every evaluation group, improves over raw pretrained-model behavior, and does so without using hidden test labels or extra supervised annotations.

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

## Metrics

For 2x2 grouped benchmarks, the standard metric is GroupScore: a group is correct only if each correct image-caption pair is greater than the mismatched pair in both image-to-text and text-to-image directions. Higher is better.

The evaluation also reports GroupMatch score: a group is correct if the total score of the ground-truth matching is greater than the total score of the swapped matching. Higher is better. This is included because it measures whether the model identifies the correct group-level assignment.

For 1xk grouped benchmarks, the standard metric is individual match accuracy: the correct caption must score higher than every negative caption for the image. Higher is better.

The evaluation additionally reports the final standard score from a submitted run, the gain over the relevant initial score, any reported accepted-group coverage fraction, and whether hidden or external labels were used.

## Baselines and Targets

The core reproduced target is MMVP-VLM with SigLIP-B16. The paper reports raw `group_score` 22.96, `group_match_score` 81.48, and proposed-system `group_score` 89.44 on this setting. The additional completed target is SugarCrepe Replace Relation with SigLIP-B16, where the paper reports raw `individual_match_score` 70.48 and proposed-system `individual_match_score` 76.23.

## Evaluation Protocol

Run a candidate system on the fixed public image-caption groups and SigLIP-B16 pretrained weights. The system must write saved result artifacts containing per-group similarity blocks and metadata identifying the dataset, model, and method name; `scripts/evaluate.sh` recomputes metrics from those blocks and writes `scoring/scores.json`. Evaluation code must not import from `method/`.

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


---

# Reproduction Milestones

**Current: core_claim_plus**

## Stop Justification
- Completed at milestone `core_claim_plus`.
