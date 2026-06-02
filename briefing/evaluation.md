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
