# Evaluation Targets

## Primary: mmvp_vlm_siglip_b16_group

Tests whether a system improves grouped image-caption compositional matching on the MMVP-VLM benchmark with a fixed SigLIP-B16 backbone.
- **Metric**: `group_score` (higher is better)
- **Run**: `bash scripts/reproduce.sh`, then inspect `scoring/scores.json`

## Constraint: mmvp_vlm_siglip_b16_group

Tests that improvement is not obtained by using hidden labels or supervised annotations from outside the test-time matching setup.
- **Metric**: `uses_external_labels` (lower is better)
- **Run**: `bash scripts/evaluate.sh <result.pkl>`

## Matching Capability: mmvp_vlm_siglip_b16_group

Tests whether the candidate system preserves or improves the group-level assignment signal on the same benchmark.
- **Metric**: `group_match_score` (higher is better)
- **Run**: `bash scripts/evaluate.sh <result.pkl>`

## Additional Setting: sugarcrepe_replace_rel_siglip_b16_1x2

Tests whether test-time adaptation improves a 1x2 compositional benchmark where GroupMatch and GroupScore are the same, so gains cannot come from changing the matching metric.
- **Metric**: `individual_match_score` (higher is better)
- **Constraint**: `uses_external_labels` must remain 0.0
- **Run**: `bash scripts/reproduce.sh`, or provide a compatible result artifact to `bash scripts/evaluate.sh`

## SugarCrepe Table 6 Expansion

Tests the same no-metric-boost claim across the remaining public SugarCrepe subsets reported in the paper.
- **Experiments**: `sugarcrepe_swap_att_siglip_b16_1x2`, `sugarcrepe_swap_obj_siglip_b16_1x2`, `sugarcrepe_add_att_siglip_b16_1x2`
- **Metric**: `individual_match_score` (higher is better)
- **Constraint**: `uses_external_labels` must remain 0.0
- **Run**: `bash scripts/reproduce.sh`, or provide compatible result artifacts to `bash scripts/evaluate.sh`
