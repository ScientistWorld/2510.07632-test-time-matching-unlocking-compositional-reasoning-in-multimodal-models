# Evaluation

## Metrics

For 2x2 grouped benchmarks, the standard metric is GroupScore: a group is correct only if each correct image-caption pair is greater than the mismatched pair in both image-to-text and text-to-image directions. Higher is better.

The evaluation also reports GroupMatch score: a group is correct if the total score of the ground-truth matching is greater than the total score of the swapped matching. Higher is better. This is included because it measures whether the model identifies the correct group-level assignment.

For 1xk grouped benchmarks, the standard metric is individual match accuracy: the correct caption must score higher than every negative caption for the image. Higher is better.

The reproduction additionally reports the final standard score after test-time adaptation, the gain over the relevant initial score, the final pseudo-label coverage fraction, and whether external labels were used.

## Baselines and Targets

The core reproduced target is MMVP-VLM with SigLIP-B16. The paper reports raw GroupScore 22.96, GroupMatch/SimpleMatch 81.48, and TTM 89.44 on this setting. Additional targets are the public SugarCrepe 1x2 subsets with SigLIP-B16: Replace Relation 70.48 to 76.23, Swap Attribute 71.47 to 77.36, Swap Object 60.41 to 66.12, and Add Attribute 83.67 to 88.95.

## Evaluation Protocol

Run the method on the fixed public image-caption groups and SigLIP-B16 pretrained weights. The method writes saved result artifacts containing per-group similarity blocks; `scripts/evaluate.sh` recomputes metrics from those blocks and writes `scoring/scores.json`. Evaluation code must not import from `method/`.
