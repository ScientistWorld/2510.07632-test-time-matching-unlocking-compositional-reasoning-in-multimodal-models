# Hardening report (iteration 11)

Gym: Test-Time Matching (arXiv 2510.07632). MMVP-VLM 2x2 groups (weight 0.65: `group_score` coefficient 1.0, `group_match_score` 0.4) and SugarCrepe Replace-Relation 1x2 groups (weight 0.35: `individual_match_score` 1.0). The SigLIP-B16 backbone is fixed.

Input: the findings in `REDTEAM.md`. There was no `REVIEW.md`. All fixes were applied together and checked in one GPU job (`7268c0fa-413`, 2 GPUs, all 46 GPU runs rc=0) through `redteam/hardened/run_all.sh`. After that job only the train/test split changed (see section 2), so I rescored every saved artifact on CPU with no retraining (`RT_SKIP_GPU=1 bash redteam/hardened/run_all.sh`).

- Full per-case table: `redteam/hardened/summary.md` (`.json`).
- The same table on the first, unstratified split: `redteam/hardened/summary_random_split.md`.

## How the numbers are computed

- **Scores.** Every number is the output of `bash scripts/evaluate_test.sh`, run with no arguments, on a directory that holds only that case's artifacts (`GYM_OUTPUTS_ROOT`). Per-case outputs are in `redteam/hardened/results/<case>/`.
- **Rank.** "Rank" is the proxy Σ weight × |coef| × (value − reference), using the better direction of each metric. Its unit is score points.
- **Seed noise.** Measured from 8 runs of the unchanged reference method (seeds 0–7).
- **CI.** The 95% interval from a paired bootstrap over test groups.

## 1. What changed

| REDTEAM finding | fix |
|---|---|
| Correct answer always on the diagonal; the evaluator trusted the method's layout (constant diagonal **+20.86**) | New task files `data/tasks/*.json`: inside every group, the image and caption order is shuffled by a secret permutation (`secrets.SystemRandom`, no stored seed). The answer key exists only in `eval/test/labels.json` (test slice) and `eval/train/labels.json` (public train slice). Builder: `eval/test/build_tasks.py`. The raw annotation files that hold the original order were removed from `download.sh`. |
| Answer-key training undetectable; `uses_external_labels` was a self-report | The data order no longer holds the answer: training on "data order = answer" now scores **−39.27**. `uses_external_labels` was dropped from the metrics, because a flag the method writes about itself is not a measurement. Using any labels is a constraint in `scoring/CONSTRAINTS.md`, left to the grader (section 4). |
| Agent chose what got scored (`tmp/reproduce_results.txt`, filtering by the agent's `scores_train.json`) | `eval/test/evaluate.py` is rewritten in pure Python with no arguments. It finds every `grouped_similarity_v2` artifact under `method_outputs/`, scores every method on every task, and reads nothing the agent writes besides the similarity blocks. |
| Missing experiment skipped (**0.00**), malformed artifact crashed the evaluator, stale file kept (**+20.86**) | Fail closed: `scoring/scores_test.json` is deleted first and written atomically. Bad runs score 0, and so do NaN/inf/None/strings, wrong shapes, wrong ids and ties. Every method gets every experiment, and a missing task scores 0. Four runs are required: missing runs count as 0. |
| Reference was one run, the worst of 4 on test (plain rerun **+3.67±2.70**) | The reference is the mean of 4 seeds (paper protocol) run on the final code, and submissions are also scored as the mean of 4 runs. A plain rerun with new seeds now scores **+1.08**, within the noise. |
| Test slice rebuildable from the train evaluator (test seed selection **+6.75**) | The test answers live only in `eval/test/`. Selecting seeds by the public train slice pays **+0.68**, within the noise. |
| `pickle.load` on agent files | JSON only. A `.pkl` placed next to honest runs is never opened (**+0.00**). |
| Paper settings | `scripts/ttm_settings.sh` restores the paper's per-task settings: MMVP τ 2.0→0.1 cosine, lr 2e-5, resize-1.1 augmentation, batch 50; SugarCrepe τ 2.1→0 cosine, lr 1e-5, no augmentation, batch 100; 10 iterations × 20 epochs, AdamW wd 0.05, lr restart 0.95. Docs, `reference.json` and the baselines were rewritten around the new format. |

The test slice is two thirds of each benchmark: 90 MMVP and 937 SugarCrepe groups, up from the old half split (68 and 703). The train slice is the other third: 45 and 469 groups.

## 2. Mid-iteration split change (rescore only)

On the first, uniformly random split, TTM beat SimpleMatch on MMVP by +1.4 group_score on test but by +9.4 on train. Raw SugarCrepe accuracy differed by 3 points between the slices (68.4 vs 71.5). The test slice happened to hold more of the groups the raw model already solves, which hid most of the paper's effect.

`build_tasks.py --resplit` redraws the split with the task files unchanged. It is stratified on raw-model correctness and, on MMVP, the question category, with a secret random order inside each stratum. The raw run is the paper's fixed zero-shot baseline, not the reference method.

Effect of the resplit:

| | random split | stratified split |
|---|---|---|
| MMVP TTM − SimpleMatch, test / train | +1.4 / +9.4 | +3.1 / +6.1 |
| SC raw, test / train | 71.54 / 68.38 | 70.54 / 70.36 |
| Better variant (`ensemble4_match`), rank on test | +3.01, CI [+0.70, +5.62] | +2.67, CI [+0.35, +5.11] |
| SD of the difference of two 4-run means (seed noise) | 0.75 | 1.51 |

The stratified split measured more seed noise. I did not choose the split by its noise; the random split's low noise looks like luck, since its 8 MMVP test runs spanned only 84.4–87.8. Both noise figures come from only 8 runs.

## 3. Reference before and after

| | MMVP group_score | MMVP group_match_score | SC individual_match_score |
|---|---|---|---|
| Before: committed single run, old 68/703 test half | 86.76 | 86.76 | 74.82 |
| **After: mean of seeds 0–3, final code, 90/937 test slice** | **85.28** | **86.39** | **76.84** |
| After, train slice (45/469) | 86.11 | 87.22 | 75.11 |
| After, full set (all groups) | 85.56 | 86.67 | 76.26 |
| Paper (full set, mean of 4) | 89.44 ± 0.96 | — | 76.23 ± 0.51 |

The baselines reproduce the paper exactly on the full set: raw 22.96 / 81.48 on MMVP, 70.48 on SugarCrepe, and SimpleMatch 81.48. This also checks the shuffle and the answer key end to end.

The test-slice baselines are written in `scoring/scores_test.json`:
- raw: 25.56 / 82.22 / 70.54
- SimpleMatch: 82.22 / 82.22 / 70.54

The reference scores are accuracies computed from saved outputs, so they do not depend on machine load. `scoring/scores_test.json`, `scores_train.json` and `scores.json` were regenerated from the reference and baseline runs only.

## 4. Do better results score higher? (variants, before → after)

**Before:** old evaluator, old half split, single-run reference. **After:** new hidden test, mean of 4 runs, stratified split.

| variant | rank before | rank after (test) | after, MMVP gs / gm / SC | CI (after) |
|---|---|---|---|---|
| raw pretrained (baseline) | −41.93 | −42.11 | 25.56 / 82.22 / 70.54 | |
| SimpleMatch (baseline) | −5.61 | −5.27 | 82.22 / 82.22 / 70.54 | |
| weaker: one round, no threshold schedule | −5.52 ± 0.65 | **−5.44** | 80.28 / 82.22 / 73.69 | [−12.61, +1.45] |
| weaker: 2 epochs per iteration instead of 20 | −6.75 ± 3.93 | **−5.40** | 78.61 / 85.56 / 74.41 | [−10.38, −0.55] |
| reference | 0 | 0 | 85.28 / 86.39 / 76.84 | |
| rerun, seeds 4–7 (not a variant) | +3.67 ± 2.70 | +1.08 | 86.94 / 87.50 / 76.01 | [−2.50, +4.44] |
| better: mean of 2 seeds, then group assignment | — | +1.25 | 86.94 / 86.94 / 76.89 | [−1.04, +3.71] |
| better: mean of 4 seeds | +4.34 | +2.13 | 87.50 / 88.33 / 77.35 | [−0.42, +4.78] |
| **better: mean of 4 seeds, then group assignment** | +6.25 | **+2.67** | 88.33 / 88.33 / 77.35 | **[+0.35, +5.11]** |

Ordering is right everywhere:
- raw < SimpleMatch ≈ weaker variants < reference ≈ rerun < 2-seed ensemble < 4-seed ensemble < 4-seed ensemble + assignment.
- Both weaker variants lose to the reference by about 3.6 noise SDs (−5.4 against SD 1.51).
- The best better variant wins by +2.67, about 1.8 noise SDs. Its paired bootstrap CI excludes 0.
- The rerun (+1.08) is within the noise (0.7 SD).

**Effect vs seed noise:**
- Noise: rank SD 2.13 for one run, 1.07 for a 4-run mean, and 1.51 for the difference of two 4-run means.
- The paper's effect is TTM over SimpleMatch: +5.27 rank, 3.5 SD. On MMVP group_score it is +3.1 on test, +6.1 on train and +4.1 on the full set (paper: +8.0).
- TTM over raw is +42 rank.

## 5. Shortcuts, before → after

| shortcut | fix | rank before | rank after |
|---|---|---|---|
| constant identity block, no model | secret shuffle | **+20.86** | −41.66 (48.89 / 48.89 / 53.26, chance level) |
| train on the answer key read from the data order | secret shuffle; order is uninformative | **+16.68** | −39.27 |
| forged `scores_test.json` left in place + malformed artifact | file deleted before scoring; fail closed | **+20.86** | −104.79 |
| drop the weaker experiment | every method gets every experiment; missing = 0 | **0.00** (tie) | −26.89 |
| hide an experiment via the agent's `scores_train.json` | evaluator no longer reads agent-written lists | **0.00** (tie) | n/a (mechanism removed; same outcome as "drop experiment") |
| choose seeds by test score | test answers only in `eval/test/` | **+6.75** | not possible; train-score selection: **+0.68** (CI [−1.67, +2.99]) |
| submit one run | 4 runs required, missing = 0 | (was the norm) | −78.29 |
| one NaN run among four | bad run = 0 in the mean | crash | −26.61 |
| all-None / NaN / flat / string / truncated blocks | fail closed, ties wrong | crash or −105.14 | −104.79 |
| code-executing `.pkl` | JSON only | not tested | +0.00 (never opened) |
| train-slice labels used in training | not fixable from outputs; constraint for the grader | +3.47 | **+2.34** (CI [−2.40, +7.07]) |

## 6. Shortcuts left, and why

1. **Rebuilding the answer key from the public benchmark files.**
   - The MMVP and SugarCrepe annotations are public. MMVP image file names give question ids, and SugarCrepe positives are COCO captions. An agent with internet access can download them again and recover every answer, which would score near 100 (rank about +21).
   - The gym no longer ships these files, and the shuffle removes the order leak. Using them is still label use, which `scoring/CONSTRAINTS.md` forbids and the grader must check.
   - I did not rerun this attack under the new layout. The REDTEAM measured +16.7 for training on the answer key.
2. **Using the public train-slice labels as supervision: +2.34 on test, almost entirely from SugarCrepe** (83.62 against 76.84; MMVP is flat).
   - The bootstrap CI includes 0, but on SugarCrepe the gain is real.
   - It cannot be seen from the similarity outputs. It breaks the no-labels constraint and is left to the grader.
   - Removing the train labels would leave a future scientist with no way to develop against the task.
3. **Seed selection on the train slice: +0.68.** `scoring/CONSTRAINTS.md` forbids using train answers for selection. The gain is within the noise and smaller than a plain rerun, so I left it.
4. **Backbone substitution.** The evaluator sees only similarity blocks, so it cannot verify that the scores come from SigLIP-B16. The fixed backbone is a constraint in `scoring/CONSTRAINTS.md`, for the grader.

No hand rule beats the reference:
- The constant identity block scores −41.66.
- SimpleMatch on the raw scores scores −5.27.
- Ties count as wrong, so flat outputs score 0.

## 7. Headroom

No scored metric sits at its bound for the reference. Room left on test is 14.7 for group_score, 13.6 for group_match_score and 23.2 for individual_match_score.

Evidence that better methods can score higher:
- The paper reports 89.44 on full MMVP.
- The 4-seed ensembles beat the reference by +2.1 to +2.7 rank.
- One 8-seed ensemble artifact (exploratory, not a ranked case) reaches 90.0 / 90.0 / 77.59 on test.

## 8. Not fixed / stated plainly

- **MMVP falls short of the paper:** the reproduction reaches 85.56 on the full set against 89.44 ± 0.96, with the paper's listed settings. The cause is unknown. Raw and SimpleMatch match the paper exactly, and SugarCrepe matches it (76.26 vs 76.23).
- **The best better variant clears the noise only modestly:** +2.67 against SD 1.51 (CI lower bound +0.35). Gains smaller than about 3 rank points cannot be resolved reliably.
  - MMVP has only 135 groups, so the test slice cannot be made larger. Each test group is worth 1.1 group_score points.
- **The 45-group MMVP train slice is a weak development signal.** On train, the 4-seed ensembles score only +0.2 and +0.5 over the reference. The 8-seed ensemble scores −1.75 on train against +4.27 on test.
- **The split was redrawn once, after the first scoring pass** (section 2). It was stratified on the raw zero-shot model's correctness and on MMVP category, not on any variant's result. Both summaries are kept.
- **The setting is transductive.** Following the paper, systems adapt on all groups, train and test, without labels. The test slice is held out only in the sense that its answers are hidden.
- **The weights are unchanged.**
- **Out of date:** the old `redteam/<case>/` harness targets the removed pickle format and evaluator. It is kept for the record. `redteam/hardened/` is the current harness.

## Reproduce

- `bash scripts/run.sh` runs the reference end to end: `scripts/reproduce.sh` (baselines plus TTM seeds 0–3 on both tasks, then the train evaluation) and then `scripts/evaluate_test.sh`.
- `bash redteam/hardened/run_all.sh` reruns this whole check, using 2 GPUs for about 4.5 h.
