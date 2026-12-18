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

### [2026-06-02 02:02] - core_claim_plus
- Expanded `reference.json`, evaluator mappings, target docs, and `scripts/reproduce.sh` to cover the remaining public SugarCrepe Table 6 subsets.
- Prepared a new submission to run Swap Attribute, Swap Object, and Add Attribute. Higher milestones are not claimed until those job results complete.

### [2026-06-02 02:20] - core_claim_plus
- Final verification found that the uncompleted SugarCrepe expansion created phantom targets not present in `scores.json`.
- Restored the public gym targets to the two completed experiments: MMVP-VLM and SugarCrepe Replace Relation.

### [2026-06-02 02:30] - core_claim_plus
- Re-audited method fidelity and scoring separation with subagents; no method-surrogate issue was found.
- Removed leftover evaluator mappings for uncompleted SugarCrepe subsets and made evaluation wrappers score exact reproduction artifacts when a result list is present.
- Re-ran `python validate.py --compare`; all checks passed.

### [2026-06-02 02:45] - core_claim_plus
- Final verification hardened evaluator artifact validation, pinned download revisions, and cleaned method-agnostic documentation.
- Re-ran validation and URL checks; the completed MMVP-VLM and SugarCrepe Replace Relation gym remains at `core_claim_plus`.

### [2026-12-18] - core_claim_plus
- Hardening (iteration 11): hidden test rebuilt around secret per-group shuffles (answers only in `eval/`), a fail-closed no-argument evaluator over all JSON artifacts, 4-run means, paper per-task settings, and a stratified 1/3 train, 2/3 test split.
- Reference (mean of seeds 0-3, final code): full-set MMVP 85.56 GroupScore (paper 89.44), SugarCrepe Replace-Relation 76.26 (paper 76.23). Raw and SimpleMatch match the paper exactly (22.96 / 81.48 / 70.48).
- Hidden test: reference 85.28 / 86.39 / 76.84. Weaker variants score about -5.4 rank, the 4-seed ensemble +2.67 (CI excludes 0), and every forged or degenerate shortcut scores far below the reference. See `HARDENING.md`.

## Stop Justification
- Completed at milestone `core_claim_plus`.
