# Experiment Overview

## mmvp_vlm_siglip_b16_group

This experiment tests whether a multimodal system can correctly align paired images and captions in a challenging 2x2 compositional benchmark. It measures both strict grouped correctness and group-level assignment quality, while also recording whether the run respected the no-external-label evaluation condition.

The committed reproduction score is the mean over three independent seeds from saved run artifacts. Future submissions may provide one or more compatible artifacts to `scripts/evaluate.sh`; when multiple artifacts are supplied, the evaluator averages metrics per method.

## sugarcrepe_replace_rel_siglip_b16_1x2

This experiment tests image-caption discrimination on relation edits where each image is paired with one correct caption and one hard negative. It is included because metric-induced matching gains are unavailable in 1x2 groups, so improvements measure whether the submitted system improves caption selection under the same fixed-data, no-external-label condition.
