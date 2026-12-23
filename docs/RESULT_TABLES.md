# Columns of the result tables

Files starting with `a_` belong to Study A, `b_` to Study B part 1, `c_` to Study B part 2.

| File | Content |
|---|---|
| `a_architecture_summary.csv` | Counts, recall and false-alarm rate (`far`) with 95% Wilson limits (`_lo`, `_hi`); outcome mean, SD and 95% limits |
| `a_recall_by_scenario.csv` | Detected drifts (`sum`), episodes (`count`), recall and limits |
| `a_closed_form_parity.csv` | Expected and simulated cell mean, Monte Carlo standard error, standardized difference `z` |
| `a_null_control.csv` | Mean and standard error with equal parameters for all labels |
| `a_rank_robustness.csv` | Probability `p_first` that the goal-aware class ranks first for a parameter uncertainty `half_width` |
| `audit_a.json` | Squared correlations, within-cell correlations, variance shares, break-even price |
| `b_summary.csv`, `c_summary.csv` | Mean over runs and half-width of the 95% t interval |
| `b_per_run.csv`, `b_robustness_per_run.csv`, `c_per_run.csv` | Value of every run |

Metrics: `recall`, `delay` (steps), `exposure` (fraction of the uncorrected drift that remains), `false_alarm`, `premature` (alarm before onset).

`b_robustness_per_run.csv`, column `analysis`: `roc` (x = false-alarm target), `lambda` (x = EWMA constant), `phi_false_alarm` and `phi_recalibrated_recall` (x = true autocorrelation), `ncal_false_alarm` (x = calibration episodes, `gain` = resample number), `weights` (x = largest weight).

`c_per_run.csv`, column `analysis`: `default` and `tuned` (x = drift gain), `tuned_value` (selected constant), `affected` (x = number of shifted channels), `ratio` (simulated and theoretical relative shift), `random0` to `random19` (x = sum of loadings), `family` (x = noise family), `correct` (x = true autocorrelation).
