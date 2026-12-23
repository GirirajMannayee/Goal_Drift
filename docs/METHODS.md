# Methods summary

## Study A: audit of a declared-parameter benchmark

Five architecture classes, seven scenarios, 400 episodes per cell (14,000 in total). Detection is a Bernoulli draw with a declared sensitivity. Outcomes are normal draws around declared levels, clipped to the allowed range. Detection does not influence deviation, downtime or unsafe actions in the generator; only recovery time depends on it.

Checks: exact expectation of each cell, within-cell correlation of detection and outcome, null control with equal parameters, rank robustness under independent parameter uncertainty, break-even price of overhead.

## Study B, part 1: trace-level monitors

| Setting | Value |
|---|---|
| Episode length; drift onset | 200 steps; uniform from step 61 to 100 |
| Channels | objective, priority, constraint, coordination |
| Nominal mean; SD | 0.10; 0.06 |
| Lag-1 autocorrelation; cross-channel correlation | 0.30; 0.20 |
| Drift size | gain x severity x channel loading, as a step or a 30-step ramp |
| False-alarm target | 0.05 per episode, thresholds from 10,000 nominal episodes |
| Recall window | 100 steps after onset; a missed drift counts as a delay of 100 |
| Correction | starts 5 steps after the alarm, decay factor 0.85 per step |
| Runs | 10, each with 1,000 test episodes per scenario |

Monitors: objective channel or composite, each without memory or with an EWMA (constant 0.20); composite CUSUM; largest channel-wise EWMA. Settings were chosen before the first run and not changed.

## Study B, part 2: generality

Designed after the results of part 1 were known. Adds a multivariate EWMA and a combined rule, tunes each rule on separate traces, applies 200 random loading patterns, tests heavy-tailed and bursty noise, and tests a threshold correction for autocorrelation based on the variance of an EWMA of stationary data.

## Limits

No empirical data. Deviations are assumed to be already measured. Correction always succeeds. Noise level, drift shapes and loadings are assumptions.
