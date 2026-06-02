# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-06-01 23:45] - none
- Read the paper and identified the core algorithm: group matching, SimpleMatch, and iterative TTM pseudo-label finetuning.
- Cloned the official implementation into `method/test-time-matching`.
- Prepared the MMVP-VLM/SigLIP-B16 reproduction target because Winoground and ColorSwap are gated without authentication.
- Added scripts, evaluator, scoring metadata, container dependencies, and downloaded MMVP-VLM plus SigLIP-B16.

### [2026-06-02 00:01] - core_claim
- Ran the official TTM algorithm end-to-end on MMVP-VLM with SigLIP-B16 and the paper's listed hyperparameters.
- Reproduced the raw baseline exactly at 22.96 GroupScore and 81.48 GroupMatch/SimpleMatch.
- TTM improved standard GroupScore to 85.19 without external labels, supporting the paper's central claim that test-time matching unlocks compositional group reasoning beyond raw VLM scoring.

## Stop Justification
- Not stopped.
