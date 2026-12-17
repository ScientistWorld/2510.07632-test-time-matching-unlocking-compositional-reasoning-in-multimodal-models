# Research Direction

## Research Problem

This benchmark is about improving compositional image-caption matching in grouped multimodal reasoning tasks under fixed pretrained-model and fixed-data conditions, without any labels.

## Direction

Future work should improve how a system scores the provided image-caption candidates of the fixed benchmark groups. The system may use the unlabeled benchmark itself, all of its groups, in any way. The goal is better compositional alignment under the same model, data and evaluation interface. Better performance from additional supervision or larger external resources does not count.

## Approach Scope

Scientists may change the scoring, calibration, adaptation or optimization procedure that produces the submitted per-group similarity matrices, and any decision rule applied to them. Submissions must use only the provided task files, their images and the fixed pretrained backbone, and must write the artifact format read by `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh`.

## Out of Bounds

The following sidestep the problem rather than improve it: using any labels (including the train-slice answers or the benchmarks' public annotation files), adding external image-caption data, switching to a larger model, or using an MLLM as a separate judge.
