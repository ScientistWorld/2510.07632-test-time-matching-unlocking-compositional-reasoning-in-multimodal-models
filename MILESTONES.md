# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-02 00:56] - core_claim
- Existing MMVP-VLM SigLIP-B16 jobs reproduce the core behavior: raw GroupScore and SimpleMatch match the paper, and iterative TTM improves standard GroupScore without external labels.
- Prepared a follow-up SugarCrepe Replace Relation job to test the no-metric-boost 1x2 setting before claiming `core_claim_plus`.

### [2026-06-02 01:20] - core_claim_plus
- Job `b9455e5d-4c0` completed successfully and generated fresh MMVP-VLM and SugarCrepe Replace Relation artifacts with saved per-group similarity blocks.
- Independent scoring confirms MMVP-VLM improves from raw GroupScore 22.96 / GroupMatch 81.48 to TTM GroupScore 85.19, with `uses_external_labels = 0.0`.
- SugarCrepe Replace Relation improves from raw 70.48 to TTM 75.11, close to the paper's 76.23 result and with `uses_external_labels = 0.0`.

## Stop Justification
- Stopping at `core_claim_plus`: the core claim is reproduced on MMVP-VLM and extended to a second public benchmark setting. Higher milestones would require adding more benchmark/model combinations from the paper.
