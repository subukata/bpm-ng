# D6 tuner pre-comparison (20261211_162531_d6_full)

Best validation value (mean final NG objective, lambda = 8) per tuner seed; median over seeds.

| method | tuner | seeds | best values | median | best after 20 trials (median) |
|---|---|---|---|---|---|
| BPM-NG tau=0.1 | optuna | 5 | 49.1621, 49.1733, 49.1800, 49.1542, 49.3178 | 49.1733 | 49.3205 |
| BPM-NG tau=0.1 | ubukit | 5 | 49.1832, 49.1260, 49.1443, 49.2115, 49.1896 | 49.1832 | 49.3330 |
| Exact NG | optuna | 5 | 47.0756, 47.0393, 47.0398, 47.0537, 47.0469 | 47.0469 | 47.0614 |
| Exact NG | ubukit | 5 | 47.0343, 47.0082, 47.0168, 47.0105, 46.9996 | 47.0105 | 47.0560 |

Rule (fixed before the run): a tuner is adopted if its median is lower for every method (2); otherwise Optuna.  Lower medians: optuna 1, ubukit 1. Adopted: **optuna**.
