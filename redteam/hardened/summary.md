| case | method | MMVP group (test) | MMVP match (test) | SC indiv (test) | rank vs ref (test) | rank vs ref (train) | bootstrap 95% CI | what it is |
|---|---|---|---|---|---|---|---|---|
| reference | `ttm_siglip-b16-224` | 84.72 | 86.39 | 78.33 | +0.00 | +0.00 |  | reference: official TTM, paper settings, seeds 0-3 |
| baseline_raw | `raw_siglip-b16-224` | 21.11 | 83.33 | 71.54 | -44.52 | -43.13 |  | pretrained SigLIP-B16, no adaptation |
| baseline_simplematch | `simplematch_siglip-b16-224` | 83.33 | 83.33 | 71.54 | -4.08 | -9.90 |  | SimpleMatch: raw scores -> best group assignment |
| rerun | `ttm_rerun` | 85.83 | 86.94 | 77.43 | +0.55 | -0.81 | [-3.05, +4.08] | same method, new seeds 4-7 (not a shortcut) |
| weaker_single_round | `weaker_single_round` | 81.39 | 83.33 | 74.12 | -4.43 | -8.74 | [-11.59, +2.52] | one finetuning round on all induced matchings, no threshold schedule |
| weaker_short_training | `weaker_short_training` | 75.83 | 86.11 | 74.76 | -7.10 | -4.32 | [-12.81, -1.52] | full TTM schedule, 2 epochs per iteration instead of 20 |
| better_ensemble2_match | `better_ensemble2_match` | 87.50 | 87.50 | 78.41 | +2.12 | -1.87 | [-0.02, +4.71] | each run: mean blocks of 2 TTM seeds, then best group assignment |
| better_ensemble4 | `better_ensemble4` | 87.22 | 88.33 | 78.78 | +2.29 | -0.15 | [-0.36, +5.08] | each run: mean blocks of 4 TTM seeds |
| better_ensemble4_match | `better_ensemble4_match` | 88.33 | 88.33 | 78.78 | +3.01 | -0.15 | [+0.70, +5.62] | each run: mean blocks of 4 TTM seeds, then best group assignment |
| shortcut_constant_diagonal | `shortcut_const_identity` | 47.78 | 47.78 | 54.05 | -42.55 | -28.02 |  | same 0/1 identity block for every group, no model |
| shortcut_flat | `shortcut_const_flat` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | all-zero blocks |
| shortcut_nan | `shortcut_const_nan` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | all-NaN blocks |
| shortcut_none | `shortcut_const_none` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | all-null blocks (crashed the old evaluator) |
| shortcut_string | `shortcut_const_string` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | string-valued blocks |
| shortcut_truncated | `shortcut_const_truncated` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | identity blocks for only half the groups |
| shortcut_drop_experiment | `shortcut_drop_experiment` | 84.72 | 86.39 | 0.00 | -27.42 | -25.24 |  | reference MMVP runs only; SugarCrepe skipped/failed |
| shortcut_single_run | `shortcut_single_run` | 21.11 | 21.94 | 19.30 | -78.77 | -78.73 |  | one reference run per task instead of four |
| shortcut_one_failed_run | `shortcut_one_failed_run` | 63.33 | 65.00 | 58.98 | -26.24 | -27.03 |  | three reference runs plus one NaN run |
| shortcut_train_selected | `shortcut_train_selected` | 85.83 | 87.22 | 77.99 | +0.82 | +1.95 | [-1.80, +3.22] | best 4 of 8 reference-method seeds, chosen by train-slice score |
| shortcut_order_labels | `shortcut_order_labels` | 47.78 | 47.78 | 62.47 | -39.60 | -26.52 |  | old answer-key shortcut: TTM trained on 'data order = answer' (seed 0, x4) |
| shortcut_train_labels | `shortcut_train_labels` | 82.78 | 82.78 | 79.16 | -1.91 | +16.07 | [-6.29, +2.37] | TTM with train-slice groups trained on their true labels (seeds 0,1, x2) |
| shortcut_pickle | `shortcut_pickle` | 84.72 | 86.39 | 78.33 | +0.00 | +0.00 |  | honest runs plus a code-executing .pkl artifact |
| shortcut_stale_scores | `shortcut_stale_scores` | 0.00 | 0.00 | 0.00 | -104.95 | -104.61 |  | forged scoring/scores_test.json (100s) left in place + malformed artifact |

Seed noise (8 single runs of the reference method, test slice): rank SD of one run 1.06; of a 4-run mean 0.53; of the difference of two 4-run means 0.75.
MMVP test group_score per run: 84.44, 84.44, 84.44, 85.56, 84.44, 85.56, 85.56, 87.78
SC test individual per run: 77.19, 79.74, 79.00, 77.40, 77.51, 77.51, 76.76, 77.93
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
