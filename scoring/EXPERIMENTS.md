# Experiment Overview

Both experiments are scored on a hidden test slice (two thirds of each benchmark's groups) whose answer key only the hidden test holds. Each system is scored as the mean of four runs; a missing or malformed run counts as 0. See `briefing/evaluation.md` for the submission format.

## mmvp_vlm_siglip_b16_group

Can a system align two images with two captions that differ in a single visual property (orientation, color, count, viewpoint, and so on), using only the unlabeled benchmark itself and a fixed pretrained SigLIP-B16 backbone? `group_score` is the standard strict criterion: every true pair must beat every distractor in both directions. `group_match_score` checks only whether the system's preferred one-to-one assignment of the group is the correct one. The pretrained model's raw scores reach a far higher `group_match_score` than `group_score`, so the question is how much of that latent capability a system can turn into strict correctness, and how far beyond it it can go.

## sugarcrepe_replace_rel_siglip_b16_1x2

Can a system pick the correct caption for an image when the distractor differs only in its relation word? Each group has one image and two captions, so the strict and assignment criteria are the same and no gain can come from choosing a different scoring rule. Improvement here has to come from better image-caption discrimination itself, under the same fixed-backbone, no-label condition.
