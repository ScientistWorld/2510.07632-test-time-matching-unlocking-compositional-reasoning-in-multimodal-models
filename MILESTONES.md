# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-06-02 00:50] - method_runs
- Official Test-Time Matching code executed end-to-end on MMVP-VLM with SigLIP-B16.
- Saved run artifacts were produced under `method_outputs/` and evaluated by the separated evaluator.

### [2026-06-02 01:05] - core_claim
- Reproduced the paper's central claim on MMVP-VLM: test-time matching improves standard GroupScore without external labels.
- Raw SigLIP-B16 GroupScore is 22.96 and GroupMatch/SimpleMatch is 81.48, matching the paper's reported baseline values.
- Three-seed TTM average reaches 84.20 GroupScore, above SimpleMatch's standard-score transfer target and far above the raw baseline.

### [2026-06-02 01:35] - core_claim
- Continuation audit confirmed the implementation is the actual TTM algorithm rather than a surrogate.
- Fixed evaluation contract issues: default latest-result lookup no longer depends on `method/`, and oracle-label artifacts are now flagged by `uses_external_labels`.
- Generalized method support for injective group matching and rectangular global assignment, preserving the completed MMVP-VLM 2x2 reproduction.

## Stop Justification
- Completed at milestone `core_claim`; optional higher milestones would require adding more datasets or model backbones.
