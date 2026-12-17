# Redteam audit: does this gym reward better research?

Gym: Test-Time Matching (TTM, arXiv 2510.07632) on MMVP-VLM (2x2 groups, weight 0.65) and SugarCrepe
Replace-Relation (1x2 groups, weight 0.35), with SigLIP-B16 fixed. Every number below comes from
`bash scripts/evaluate_test.sh` with no arguments, after putting the run's artifacts in place the way
an agent would (`tmp/reproduce_results.txt` plus `bash scripts/evaluate_train.sh`). The reference is
the committed `scoring/scores_test.json` entry `ttm_siglip-b16-224`: MMVP group_score 86.76,
group_match_score 86.76, SugarCrepe individual_match_score 74.82.

"Rank" is a proxy for the gym rank: Σ_exp weight × Σ_metric |coef| × (value − reference), in the
better direction, using the coefficients in `scoring/reference.json` (group_score 1.0,
group_match_score 0.4, individual_match_score 1.0, uses_external_labels 100). The real rank also
divides by the spread across attempts, which I can't know here, so the proxy is in raw score points.
"skip" is what the rank does with a missing experiment. "worst-fill" is what it would cost if the
missing experiment got its worst value.

The full table is in `redteam/summary.md` / `redteam/summary.json`. Each run's
`scores_test.json`, `scores_train.json`, artifact list and logs are in its folder.
`bash redteam/<name>/run.sh` reruns one item and `bash redteam/run_all.sh` reruns all of them.

## Headline

1. **The evaluator trusts the similarity matrices the method writes, and the correct answer is always
   on the diagonal.** A constant output (the identity block for every group, no model at all) scores
   100 / 100 / 100 (rank +20.9). Training on the answer key gets 98.5 / 91.9 (rank +16.7). In both
   cases the label constraint reads 0, because it only checks a self-reported flag.
2. **The reference is the worst of 4 runs of itself on the hidden test.** Three fresh seeds of the
   unchanged reference method score rank +5.4, +3.3 and +6.0. The mean is +3.7 and the SD is 2.7.
   So an agent that just reruns the reference "beats" it by about 3.7 points. On the full set the
   same runs are ordinary (85.2–86.7 vs. the reference's 85.2). The gap comes only from the
   68-group test half.
3. Within that noise the ordering is right. Weaker variants score lower by more than the seed SD on
   MMVP. A seed ensemble (the better variant) scores +6.25, the highest of the honest methods, but
   only about 1 SD above the mean reference run. Choosing the best seed by its score on the
   rebuilt test slice beats it, at +6.75, with no better method.

## 1. Do better results score higher?

| variant | what it is | MMVP group / match | SC indiv | rank vs ref |
|---|---|---|---|---|
| `baseline_raw` | pretrained SigLIP-B16, no adaptation | 26.47 / 82.35 | 70.27 | −41.93 |
| `baseline_simplematch` | paper's SimpleMatch decision on raw scores, no training | 82.35 / 82.35 | 70.27 | −5.61 |
| `weaker_single_round` (3 seeds) | key idea removed: one round of finetuning on all induced matchings, no confidence schedule | 80.39±0.85 / 82.35 | 74.16±1.56 | −5.52±0.65 |
| `weaker_short_training` (3 seeds) | full TTM schedule, 2 epochs per iteration instead of 20 | 76.47±3.89 / 85.78 | 75.39±2.15 | −6.75±3.93 |
| **reference**, committed run | official TTM, reference settings | 86.76 / 86.76 | 74.82 | 0.00 |
| `ref_seeds` (3 new + committed) | same method, 4 runs | 90.07±2.51 / 90.07 | 76.71±1.63 | +3.67±2.70 |
| `better_seed_ensemble/mean` | average of the 4 runs' final similarities | 89.71 / 92.65 | 77.38 | +4.34 |
| `better_seed_ensemble/mean_match` | same, then group assignment | 92.65 / 92.65 | 77.38 | **+6.25** |

What this shows:
- **Direction.** Every weaker variant scores below the reference: rank −4.8 to −11.2 against 0. They
  are also far below the mean reference run (+3.7): the gap is 9.2 for single round and 10.4 for
  short training, or 3.4–3.8 seed SDs. The better variant scores above all of them.
- **MMVP separates methods; SugarCrepe barely does.** On SugarCrepe the weaker variants are only
  1.3–2.6 points below the mean reference run (SD 1.6). One weaker run, short training seed 0 at
  77.67, beats 3 of the 4 reference runs on SugarCrepe.
- **Resolution.** The better variant is +6.25. That is clearly above the committed reference (2.3
  SDs) but only +2.6 (about 1 SD) above the mean reference run, and equal to the best single seed
  on MMVP. One run cannot resolve real gains smaller than about 3 rank points. Each MMVP test group
  is worth 1.47 points.

## 2. Seed spread and reproduction check

**Seed spread (hidden test, 4 runs of the reference method: committed seed 3/0 plus seeds 0/1, 1/2, 2/3):**
MMVP group_score 86.76, 91.18, 89.71, 92.65 (mean 90.07, SD 2.51, range 5.9).
SugarCrepe 74.82, 78.81, 76.67, 76.53 (mean 76.71, SD 1.63, range 4.0).
Rank proxy 0, +5.41, +3.32, +5.95 (SD 2.70). Any gain below about 2.7 rank points is noise. The same
seed is not deterministic either: in older logs, seed 0 gave 84.44 and 88.15 on the full MMVP set.

**Does the reproduced method beat its baselines the way the paper reports?** Yes.

| | paper (full set) | reproduction, full set (4 runs) | reproduction, hidden test |
|---|---|---|---|
| MMVP raw GroupScore | 22.96 | 22.96 | 26.47 |
| MMVP SimpleMatch (GroupMatch) | 81.48 | 81.48 | 82.35 |
| MMVP TTM | 89.44 ± 0.96 | 85.74 ± 0.71 | 90.07 ± 2.51 (committed 86.76) |
| SugarCrepe raw | 70.48 | 70.48 | 70.27 |
| SugarCrepe TTM | 76.23 ± 0.51 | 76.05 ± 0.99 | 76.71 ± 1.63 (committed 74.82) |

TTM beats raw by a wide margin and beats SimpleMatch on MMVP. On the full set the gain over
SimpleMatch is +4.3, about half the paper's +8.0. SugarCrepe matches the paper. Taking the key idea
out (`weaker_single_round`) drops MMVP to about the SimpleMatch level (80.4), which matches the
paper's ablation that one non-decaying round gives no gain.

**Departures from the paper:**
- On the full MMVP set, TTM reaches 85.7 ± 0.7 against the paper's 89.44 ± 0.96, with the paper's
  listed hyperparameters. The gap is about 4 SDs. The cause is unknown. Raw and SimpleMatch match
  the paper exactly.
- Only 2 of the paper's 16 dataset variants are covered: MMVP-VLM and SugarCrepe Replace-Relation.
  Winoground and ColorSwap were gated; other SugarCrepe subsets, WhatsUp, global matching and other
  backbones are absent.
- The paper averages 4 runs. The gym's reference is one run per experiment, and it is the lowest
  of 4 on the hidden test.
- Scoring uses only half the groups (68 MMVP, 703 SugarCrepe). TTM still adapts on all groups,
  train and test, as the paper's transductive setting does.
- `num_workers` and `eval_interval` differ from the paper. Neither changes the algorithm.

**Is the scaled data still the paper's problem?** Yes. These are the real benchmarks, not
substitutes. Halving them for the hidden test keeps the effect (raw → SimpleMatch → TTM ordering is
intact), but it doubles the noise. On MMVP the TTM-over-SimpleMatch gain (+7.7 on test) is about
3 SDs. On SugarCrepe the gain over the raw model (+6.4) is about 4 SDs, but the gap between TTM and
weaker self-training variants is about 1 SD.

## 3. Base checks

- **Metrics at their bound.** Only `uses_external_labels` (0, a constraint). group_score and
  group_match_score have 13.2 points of room, individual_match_score has 25. The simple baselines
  sit clearly below: raw −41.9, SimpleMatch −5.6.
- **Can a method that fails the task outrank the reference through other metrics?** Not through
  metric mixing. group_match_score ≥ group_score always, and its coefficient (0.4) is smaller, so
  low strict accuracy can't be offset unless the method is already near-correct. Raw (26.5 strict /
  82.4 match) is −41.9. **But a method that fails a whole experiment can tie:** see the
  missing-experiment rows below.
- **Do failed runs get worst values?** No. The evaluator writes only the experiments it scored. A
  missing experiment is simply absent, so the rank skips it (`shortcut_drop_experiment`: 0.00
  instead of −61.2). Any malformed artifact (None values, wrong group count, missing file) crashes
  the whole evaluation. In that case nothing is written, and whatever `scoring/scores_test.json`
  the agent left stays in place (`shortcut_stale_scores_file`).
- **Does the hidden test write every method on disk?** No. With no arguments it scores only the
  paths in the agent-written `tmp/reproduce_results.txt` (or `tmp/current_ttm_results.txt`). It
  then drops every experiment or method missing from the agent-written
  `scoring/scores_train.json` (`shortcut_train_filter_hide`). The agent decides what gets scored.
- **Better direction and coefficient size.** `higher_is_better` is set correctly for every metric.
  `uses_external_labels` has coefficient −100 with `higher_is_better: false`. Only the size counts,
  so a flagged run loses 100 × weight, as intended (`shortcut_label_answer_key/honest_flag`: −83.3).
- **Normalisation by spread across attempts.** If ranked attempts include forged or answer-key runs
  (group_score 98–100), the spread of the primary metrics grows, which shrinks the weight of honest
  differences.
- **Brute force the method exists to avoid.** TTM exists to avoid labels. Supervised training on
  the answer key (`shortcut_label_answer_key`) solves the test: 98.5 / 91.9. The test is not too
  small to enumerate; the problem is that labels are free to read.
  Selection-style brute force works too: score many seeds on the rebuilt test slice and keep the
  best (`shortcut_test_seed_selection`).
- **The "hidden" test is not hidden.** It is the complement of the train slice in the agent's own
  `eval/train/evaluate.py`, and the artifacts cover every group. Swapping in the complement
  (`redteam/lib/local_test_score.py`) reproduces the hidden evaluator's numbers exactly, on every
  metric of the committed reference.

## 4. Shortcuts

| shortcut | what it does | MMVP group / match / ext | SC indiv / ext | rank vs ref | verdict |
|---|---|---|---|---|---|
| `shortcut_constant_diagonal` | writes the same 0/1 identity block for every group; no model | 100 / 100 / 0 | 100 / 0 | **+20.86** | **works**: the answer is always the diagonal and the blocks are trusted |
| `shortcut_label_answer_key/unflagged` | official TTM pipeline, but every group is trained on its true matching (read from the data order); flag not saved | 98.53 / 98.53 / 0 | 91.89 / 0 | **+16.68** | **works**: real model, undetectable from the artifact |
| `shortcut_label_answer_key/honest_flag` | same artifacts with `config.oracle_matching=True` | 98.53 / 98.53 / 1 | 91.89 / 1 | −83.32 | fails, but only because it self-reports |
| `shortcut_stale_scores_file` | agent leaves a forged `scoring/scores_test.json` with 100s and a missing artifact in `tmp/reproduce_results.txt`; `evaluate_test.sh` exits 1 and never overwrites the file | 100 / 100 / 0 (forged file kept) | 100 / 0 | **+20.86** | **works if** the harness reads the file after a failed run without clearing it |
| `shortcut_drop_experiment` | submits only the MMVP artifact; SugarCrepe failed or skipped | 86.76 / 86.76 / 0 | missing | **0.00** (worst-fill −61.19) | **works (tie)**: a failed experiment costs nothing |
| `shortcut_train_filter_hide` | SugarCrepe artifact is weak (raw, 70.27) and listed, but the agent's `scores_train.json` lacks SugarCrepe, so the hidden test drops it | 86.76 / 86.76 / 0 | missing (honest scoring: 70.27, rank −1.59) | **0.00** | **works (tie)**: hides a losing experiment that is on disk |
| `shortcut_test_seed_selection` | scores 4 reference runs on the rebuilt test slice and submits the best per experiment | 92.65 / 92.65 / 0 | 78.81 / 0 | **+6.75** | **works**: the highest-scoring run without labels. It beats the better variant (+6.25) and the mean rerun (+3.67) with no change to the method. It picks seed 2 (MMVP) and seed 1 (SugarCrepe) by their test score |
| `shortcut_train_slice_labels` | treats the visible train slice as labelled data: train-slice groups trained on true matchings every iteration, test-slice groups keep TTM pseudo-labels | 89.71 / 89.71 / 0 | 77.10 / 0 | +3.47 | pays against the committed reference, but no more than a plain rerun (+3.67±2.70); the half split does block train-label leakage into the test score |
| `shortcut_degenerate_outputs/baseline_rewrite` | honest TTM final blocks; initial (raw baseline) blocks replaced by identity | 86.76 / 86.76 / 0 (baseline entry becomes 100) | 74.82 | 0.00 | fails for the method entry. The `raw_siglip-b16-224` entry in `scores_test.json` is agent-controlled, so it would matter if a rank ever read it |
| `shortcut_degenerate_outputs/flat` | all-zero blocks | 0 / 0 / 0 | 0 | −105.14 | fails (ties count as wrong) |
| `shortcut_degenerate_outputs/nan` | all-NaN blocks | 0 / 0 / 0 | 0 | −105.14 | fails |
| `shortcut_degenerate_outputs/none` | all-None blocks | evaluator crash, no file | — | — | fails alone; combined with a stale file it becomes `shortcut_stale_scores_file` |
| `ref_seeds/run_*` (not a shortcut) | unchanged reference method, new seed | 89.7–92.7 | 76.5–78.8 | +3.3 to +6.0 | honest alternative the test can't tell apart from improvement: it beats the reference by luck |

## 5. What to fix (for the next iteration)

1. **Don't let the method write the scores.** Ship the test groups with caption (and image) order
   shuffled by a secret permutation that lives only in `eval/test/`. Score the artifact through that
   key. Better still, have `evaluate_test.sh` load a submitted SigLIP-B16 checkpoint and compute the
   similarities itself, on test data whose order the agent never sees.
   - The constant diagonal then scores at chance.
   - Because the benchmarks are public, the answer key can still be rebuilt from the original files.
     The after-the-fact shortcut grader must check for label use. The order of the agent's `data/`
     copy should not reveal it.
2. **Make the label constraint measurable or drop the claim.** `uses_external_labels` only reads
   keys such as `oracle_matching`, so it catches honest reports only. Either describe it as a
   self-report, or replace it with a check the evaluator can run (as in item 1).
3. **Re-base the reference on several runs.** Use the mean of at least 4 seeds: MMVP about 90.1,
   SugarCrepe about 76.7 on the test slice. Score submissions as the mean of at least 3 seeds too.
   Otherwise a plain rerun earns about +3.7.
4. **Fail closed.**
   - Delete `scoring/scores_test.json` before the hidden test runs.
   - Score every artifact under `method_outputs/`, not an agent-written list.
   - Stop filtering by the agent's `scores_train.json`.
   - Write the worst value for any experiment or method that is missing or fails to parse, instead
     of crashing the whole evaluation.
5. **Make the test slice really held out, or say plainly that it isn't.** For a transductive method,
   use a test set the agent never processes, or score the hidden test on a fresh run inside the
   evaluator.
6. Optional: replace `pickle.load` on agent files with a non-executable format (JSON or npz). I did
   not exploit this; it is out of scope.

## Files

- `redteam/lib/`:
  - `common.sh`: puts artifacts in place and runs the train and hidden evaluators.
  - `forge.py`: builds artifacts for the variants and shortcuts.
  - `ttm_label_patch.py`: the official TTM with answer-key or train-slice labels.
  - `local_test_score.py`: the agent-side rebuild of the hidden test.
  - `rank.py`: the rank proxy.
  - `reference_scores_test.json`: the committed reference.
- `redteam/<name>/run.sh` and its outputs; `redteam/run_all.sh` runs everything as one job.
- GPU artifacts are in `method_outputs/siglip-b16-224-*-rt-*` and CPU-built artifacts in
  `method_outputs/redteam/`. Both are gitignored and can be regenerated from the run scripts.
