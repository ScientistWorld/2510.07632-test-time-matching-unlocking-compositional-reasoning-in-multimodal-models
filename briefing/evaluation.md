# Evaluation

## Metrics

For 2x2 grouped benchmarks, the standard metric is GroupScore: a group is correct only if each correct image-caption pair is greater than the mismatched pair in both image-to-text and text-to-image directions. Higher is better.

The evaluation also reports GroupMatch score: a group is correct if the total score of the ground-truth matching is greater than the total score of the swapped matching. Higher is better. This is included because it measures whether the model identifies the correct group-level assignment.

The reproduction additionally reports the final standard GroupScore after test-time adaptation, the gain over the initial GroupMatch score, the final pseudo-label coverage fraction, and whether external labels were used.

## Baselines and Targets

The core reproduced target is MMVP-VLM with SigLIP-B16. The paper reports raw GroupScore 22.96, GroupMatch/SimpleMatch 81.48, and TTM 89.44 on this setting.

## Evaluation Protocol

Run the method on the MMVP-VLM benchmark using the fixed public image-caption groups and SigLIP-B16 pretrained weights. The method writes a saved result artifact; `scripts/evaluate.sh` reads that artifact and writes `scoring/scores.json`. Evaluation code must not import from `method/`.
