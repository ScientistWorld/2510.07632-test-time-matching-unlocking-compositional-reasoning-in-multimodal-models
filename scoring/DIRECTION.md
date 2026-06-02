# Research Direction

## Research Problem

This benchmark is about improving compositional image-caption matching in grouped multimodal reasoning tasks under fixed pretrained-model and fixed-data conditions.

## Direction

Future work should improve how a system scores and ranks the provided image-caption candidates for the fixed benchmark groups. The goal is better compositional alignment under the same model, data, and evaluation interface, not better performance from additional supervision or larger external resources.

## Approach Scope

Scientists may change the scoring, calibration, or optimization strategy used to produce the submitted per-group similarity matrices. Submissions must use only the provided benchmark inputs and fixed pretrained backbone, and must be compatible with the artifact format consumed by `scripts/evaluate.sh`.

## Out of Bounds

Replacing the fixed benchmark task with a labeled training task, using hidden labels, adding external image-caption data, switching to a larger model, or using an MLLM as a separate judge is out of scope. Those changes would sidestep the paper's claim rather than improve it.
