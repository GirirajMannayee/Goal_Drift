# Data dictionary

`goal_drift_episode_data.csv`: 14,000 rows, one per simulated episode. Synthetic data, seed 20261223.

| Column | Meaning | Type | Unit or range |
|---|---|---|---|
| `Architecture` | Architecture class assigned to the episode | text | 5 classes |
| `Scenario` | Operating condition; Nominal has no drift | text | 7 scenarios |
| `Replicate` | Episode number within an architecture and scenario | integer | 1 to 400 |
| `True_Drift` | 1 if the scenario contains drift, 0 if nominal | integer | 0 or 1 |
| `Detected` | 1 if the simulated supervisor raised an alarm | integer | 0 or 1 |
| `Goal_Deviation_Score` | Simulated goal deviation; lower means closer to the goal | decimal | 0 to 1, dimensionless |
| `Detection_Delay_sim_units` | Delay to the alarm; empty when no alarm was raised | decimal | simulation units |
| `Recovery_Time_sim_units` | Recovery time. Also filled for nominal episodes, where it has no meaning; use drift episodes only | decimal | simulation units |
| `Downtime_Proxy` | Normalized downtime indicator; not hours of lost production | decimal | 0 to 1.5, dimensionless |
| `Unsafe_Action_Proxy` | Normalized unsafe-action indicator; not an incident count | decimal | 0 to 1, dimensionless |
| `Supervisory_Overhead` | Declared overhead of the architecture; constant within a class | decimal | fraction |
| `False_Alarm` | 1 if Detected = 1 and True_Drift = 0 | integer | 0 or 1 |
| `Missed_Drift` | 1 if Detected = 0 and True_Drift = 1 | integer | 0 or 1 |

The file comes from `src/goal_drift_monte_carlo_simulator.py`. `False_Alarm` and `Missed_Drift` are derived from `Detected` and `True_Drift`.
