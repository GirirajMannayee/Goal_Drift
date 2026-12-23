# Goal-drift monitoring for multi-agent industrial maintenance

Data, code, results and figures for the manuscript *Sequential memory drives goal-drift detection in simulated supervision of multi-agent industrial maintenance* (in preparation for Frontiers in Artificial Intelligence).

> **All data are synthetic.** Nothing here was measured in a plant or produced by a running LLM agent. The results do not estimate performance in a factory.

## Main results

| Question | Result | Source table |
|---|---|---|
| Does the Study A benchmark show that the goal-aware architecture is better? | No. Performance levels are inputs, and the ranking disappears with equal parameters | `a_closed_form_parity.csv`, `a_null_control.csv` |
| Does memory help? | Recall at small drift is 0.83 with an EWMA and 0.31 without memory, at the same false-alarm rate | `b_summary.csv` |
| Which rule is best? | The originally specified average is not. A combined channel-wise and CUSUM rule reaches 0.97, against 0.82 for the average in the same runs | `c_summary.csv` |
| When does monitoring fail? | False alarms rise under autocorrelated, heavy-tailed or bursty noise. A threshold correction handles autocorrelation only | `b_robustness_per_run.csv`, `c_summary.csv` |

![Monitor comparison](results/figures/Figure_5.png)

![Generality and correction](results/figures/Figure_7.png)

## Contents

| Path | Content |
|---|---|
| `data/` | 14,000 benchmark episodes (CSV) and data dictionary |
| `src/goal_drift_monte_carlo_simulator.py` | Original benchmark generator, unchanged |
| `src/study_a_benchmark_audit.py` | Study A: summaries, closed form, null control, rank robustness |
| `src/study_b_trace_monitor.py` | Study B, part 1: trace generator, six monitors, sweeps |
| `src/study_c_generality.py` | Study B, part 2: added monitors, tuning, random drift patterns, noise families, correction |
| `src/make_figures.py` | All figures (PNG and TIFF, 400 dpi) |
| `src/build_workbook.py` | Excel workbook |
| `results/goal_drift_results.xlsx` | Data, live formulas, results, design calculator and Excel charts |
| `results/tables/` | Program output, one CSV per table |
| `results/figures/` | Figures 1 to 8 and S1 |
| `tests/` | Automatic checks, also run by GitHub Actions |
| `docs/` | Methods summary, result-table columns, upload guide |

## Reproduce

Python 3.13 was used.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                # quick checks
python run_all.py                  # full rerun, then comparison with the committed tables
python run_all.py --figures        # redraw figures only
```

New output goes to `reproduced/` and never overwrites the committed results. The random seed is 20261223. Other library versions may change the last digits or, if a random generator changes, the individual draws.

## License and citation

Code: MIT (`LICENSE`). Data, tables, workbook and figures: CC BY 4.0 (`LICENSE-DATA.md`). Citation details are in `CITATION.cff`.

## Use of AI tools

Claude (Anthropic) was used to write the analysis code, run the simulations and draw the figures. The original generator was also prepared with AI assistance. Responsibility for the content rests with the authors.
