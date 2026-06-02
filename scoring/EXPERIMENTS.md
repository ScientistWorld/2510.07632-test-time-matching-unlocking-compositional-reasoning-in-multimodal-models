# Experiment Overview

## mmvp_vlm_siglip_b16_group

This experiment tests whether a multimodal system can correctly align paired images and captions in a challenging 2x2 compositional benchmark. It measures both strict grouped correctness and group-level assignment quality, while also recording whether the run respected the no-external-label evaluation condition.

The committed reproduction score is the mean over three independent seeds from saved run artifacts. Future submissions may provide one or more compatible artifacts to `scripts/evaluate.sh`; when multiple artifacts are supplied, the evaluator averages metrics per method.
