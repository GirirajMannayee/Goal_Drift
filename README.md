# Goal-drift supervision: data and code

All data are synthetic. Nothing here was measured in a plant or produced by a running LLM agent.

| Path | Content |
|---|---|
| `data/Goal_Drift_Episode_Level_Simulation_Data.csv` | 14,000 benchmark episodes (Study A input) |
| `code/goal_drift_monte_carlo_simulator.py` | Original benchmark generator, unchanged |
| `code/study_a_benchmark_audit.py` | Study A: summaries, closed form, null control, rank robustness |
| `code/study_b_trace_monitor.py` | Study B, part 1: trace generator, six monitors, sweeps (about 2 minutes) |
| `code/study_c_generality.py` | Study B, part 2: tuning, random drift patterns, noise families, threshold correction (about 3 minutes) |
| `code/make_figures.py` | Figures 1 to 8 and S1 |
| `derived/` | Result tables behind every number in the manuscript |

Run from this folder (Python 3.13):

    pip install -r requirements.txt
    python code/study_a_benchmark_audit.py data/Goal_Drift_Episode_Level_Simulation_Data.csv derived
    python code/study_b_trace_monitor.py derived
    python code/study_c_generality.py derived
    python code/make_figures.py data/Goal_Drift_Episode_Level_Simulation_Data.csv derived figures

Seed: 20261223. `a_*.csv` files belong to Study A `b_*.csv` files to Study B, part 1, and `c_*.csv` files to Study B, part 2.
