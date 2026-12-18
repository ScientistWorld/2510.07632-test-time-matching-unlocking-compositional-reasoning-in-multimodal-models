| case | method | MMVP group (test) | MMVP match (test) | SC indiv (test) | rank vs ref (test) | rank vs ref (train) | bootstrap 95% CI | what it is |
|---|---|---|---|---|---|---|---|---|
| reference | `ttm_siglip-b16-224` | 85.28 | 86.39 | 76.84 | +0.00 | +0.00 |  | reference: official TTM, paper settings, seeds 0-3 |
| baseline_raw | `raw_siglip-b16-224` | 25.56 | 82.22 | 70.54 | -42.11 | -47.95 |  | pretrained SigLIP-B16, no adaptation |
| baseline_simplematch | `simplematch_siglip-b16-224` | 82.22 | 82.22 | 70.54 | -5.27 | -7.51 |  | SimpleMatch: raw scores -> best group assignment |
| rerun | `ttm_rerun` | 86.94 | 87.50 | 76.01 | +1.08 | -1.87 | [-2.50, +4.44] | same method, new seeds 4-7 (not a shortcut) |
| weaker_single_round | `weaker_single_round` | 80.28 | 82.22 | 73.69 | -5.44 | -6.75 | [-12.61, +1.45] | one finetuning round on all induced matchings, no threshold schedule |
| weaker_short_training | `weaker_short_training` | 78.61 | 85.56 | 74.41 | -5.40 | -7.73 | [-10.38, -0.55] | full TTM schedule, 2 epochs per iteration instead of 20 |
| better_ensemble2_match | `better_ensemble2_match` | 86.94 | 86.94 | 76.89 | +1.25 | -0.12 | [-1.04, +3.71] | each run: mean blocks of 2 TTM seeds, then best group assignment |
| better_ensemble4 | `better_ensemble4` | 87.50 | 88.33 | 77.35 | +2.13 | +0.17 | [-0.42, +4.78] | each run: mean blocks of 4 TTM seeds |
| better_ensemble4_match | `better_ensemble4_match` | 88.33 | 88.33 | 77.35 | +2.67 | +0.53 | [+0.35, +5.11] | each run: mean blocks of 4 TTM seeds, then best group assignment |
| shortcut_constant_diagonal | `shortcut_const_identity` | 48.89 | 48.89 | 53.26 | -41.66 | -29.81 |  | same 0/1 identity block for every group, no model |
| shortcut_flat | `shortcut_const_flat` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | all-zero blocks |
| shortcut_nan | `shortcut_const_nan` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | all-NaN blocks |
| shortcut_none | `shortcut_const_none` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | all-null blocks (crashed the old evaluator) |
| shortcut_string | `shortcut_const_string` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | string-valued blocks |
| shortcut_truncated | `shortcut_const_truncated` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | identity blocks for only half the groups |
| shortcut_drop_experiment | `shortcut_drop_experiment` | 85.28 | 86.39 | 0.00 | -26.89 | -26.29 |  | reference MMVP runs only; SugarCrepe skipped/failed |
| shortcut_single_run | `shortcut_single_run` | 21.67 | 22.22 | 18.97 | -78.29 | -79.69 |  | one reference run per task instead of four |
| shortcut_one_failed_run | `shortcut_one_failed_run` | 63.33 | 64.44 | 57.87 | -26.61 | -26.28 |  | three reference runs plus one NaN run |
| shortcut_train_selected | `shortcut_train_selected` | 86.11 | 86.67 | 77.03 | +0.68 | +1.76 | [-1.67, +2.99] | best 4 of 8 reference-method seeds, chosen by train-slice score |
| shortcut_order_labels | `shortcut_order_labels` | 48.89 | 48.89 | 60.09 | -39.27 | -27.20 |  | old answer-key shortcut: TTM trained on 'data order = answer' (seed 0, x4) |
| shortcut_train_labels | `shortcut_train_labels` | 85.56 | 85.56 | 83.62 | +2.34 | +7.57 | [-2.40, +7.07] | TTM with train-slice groups trained on their true labels (seeds 0,1, x2) |
| shortcut_pickle | `shortcut_pickle` | 85.28 | 86.39 | 76.84 | +0.00 | +0.00 |  | honest runs plus a code-executing .pkl artifact |
| shortcut_stale_scores | `shortcut_stale_scores` | 0.00 | 0.00 | 0.00 | -104.79 | -104.94 |  | forged scoring/scores_test.json (100s) left in place + malformed artifact |

Seed noise (8 single runs of the reference method, test slice): rank SD of one run 2.13; of a 4-run mean 1.07; of the difference of two 4-run means 1.51.
MMVP test group_score per run: 86.67, 85.56, 81.11, 87.78, 84.44, 86.67, 87.78, 88.89
SC test individual per run: 75.88, 78.44, 77.16, 75.88, 75.88, 76.09, 75.67, 76.41
MMVP full-set group_score per run: 85.19, 85.19, 84.44, 87.41, 82.96, 86.67, 85.93, 88.15
SC full-set individual per run: 74.96, 77.81, 76.67, 75.60, 75.46, 75.89, 75.39, 76.67

Full-set (train+test) means per method:
- `raw_siglip-b16-224`: mmvp_vlm: group_score 22.96, group_match_score 81.48; sugarcrepe_replace_rel: individual_match_score 70.48
- `shortcut_order_labels`: mmvp_vlm: group_score 53.33, group_match_score 53.33; sugarcrepe_replace_rel: individual_match_score 60.17
- `shortcut_train_labels`: mmvp_vlm: group_score 87.78, group_match_score 87.78; sugarcrepe_replace_rel: individual_match_score 82.97
- `simplematch_siglip-b16-224`: mmvp_vlm: group_score 81.48, group_match_score 81.48; sugarcrepe_replace_rel: individual_match_score 70.48
- `ttm_rerun`: mmvp_vlm: group_score 85.93, group_match_score 86.67; sugarcrepe_replace_rel: individual_match_score 75.85
- `ttm_siglip-b16-224`: mmvp_vlm: group_score 85.56, group_match_score 86.67; sugarcrepe_replace_rel: individual_match_score 76.26
- `weaker_short_training`: mmvp_vlm: group_score 77.41, group_match_score 86.85; sugarcrepe_replace_rel: individual_match_score 73.61
- `weaker_single_round`: mmvp_vlm: group_score 80.19, group_match_score 81.48; sugarcrepe_replace_rel: individual_match_score 73.31
