# E3: time to reach every target (20261212_160300_time_to_target)

f: fraction of the reduction of the NG objective (lambda = 8) achieved by exact NG on the same seed.  f reached: median over the seeds of the largest f reached.  Faster than exact NG: the intervals of f (grid 0.001) where the median time (Numba) is below that of exact NG, with the range of the ratio t(exact NG) / t(method) there.  us/update: Numba, NumPy (microseconds per update).

Per-update times: exact NG and BPM-NG with the precision cut; Scaled Sub-NG with the precision cut (timing run 20261212_154837_subcut_full); the other methods as run in E3.

## birch1

Runs: 20261211_204658_e3eval_full, 20261212_150353_e3eval_wide_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.001 | - | - | 42.6, 49.7 |
| BPM-NG tau=0.1 | 0.899 | 0.001-0.899 | 1.66-26.20 | 13.8, 33.8 |
| BPM-NG tau=0.25 | 0.951 | 0.001-0.951 | 1.10-32.42 | 25.0, 49.5 |
| IPW-ODKM | 0.789 | 0.001-0.788 | 3.28-142.57 | 5.4, 16.9 |
| Scaled Sub-NG tau=0.1 | 0.119 | 0.001-0.037 | 1.02-27.63 | 26.2, 54.7 |
| Scaled Sub-NG tau=0.25 | 0.325 | 0.001-0.135 | 1.02-18.62 | 38.9, 67.4 |
| Truncated NG K=15 | 0.921 | 0.001-0.920 | 3.63-6.06 | 6.7, 26.0 |
| Truncated NG K=49 | 1.002 | 0.001-1.001 | 3.59-9.47 | 11.8, 28.2 |

## birch2

Runs: 20261211_204658_e3eval_full, 20261212_150353_e3eval_wide_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.000 | - | - | 42.4, 49.6 |
| BPM-NG tau=0.1 | 0.945 | 0.001-0.918 | 1.00-9.22 | 13.8, 33.7 |
| BPM-NG tau=0.25 | 0.984 | 0.001-0.846 | 1.00-5.10 | 24.9, 49.4 |
| IPW-ODKM | 0.800 | 0.001-0.002, 0.208-0.218, 0.296-0.321, 0.334-0.798 | 1.00-1.55 | 5.4, 16.9 |
| Scaled Sub-NG tau=0.1 | 0.048 | 0.001-0.003 | 1.22-2.43 | 26.2, 54.6 |
| Scaled Sub-NG tau=0.25 | 0.100 | 0.001-0.014 | 1.10-3.29 | 38.7, 67.1 |
| Truncated NG K=15 | 0.761 | 0.001-0.003, 0.205-0.272, 0.289-0.753 | 1.00-1.43 | 6.7, 25.7 |
| Truncated NG K=49 | 1.000 | 0.001-1.000 | 2.40-10.76 | 11.8, 27.9 |

## digits70k

Runs: 20261211_204658_e3eval_full, 20261212_133646_e3eval_add_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.000 | - | - | 435.1, 4082.0 |
| BPM-NG tau=0.1 | 0.938 | 0.001-0.507, 0.530-0.937 | 1.11-4.44 | 98.0, 1100.4 |
| BPM-NG tau=0.25 | 0.969 | 0.001-0.500, 0.530-0.969 | 1.06-2.66 | 163.7, 1815.6 |
| IPW-ODKM | 0.866 | 0.001-0.434, 0.531-0.552, 0.598-0.866 | 1.01-8.39 | 51.9, 624.1 |
| Scaled Sub-NG tau=0.1 | 0.883 | 0.001-0.882 | 1.24-3.32 | 130.9, 2209.7 |
| Scaled Sub-NG tau=0.25 | 0.948 | 0.001-0.516, 0.530-0.565, 0.598-0.603, 0.632-0.638, 0.656-0.944 | 1.01-2.20 | 198.1, 2901.3 |
| Truncated NG K=15 | 0.987 | 0.001-0.519, 0.531-0.951, 0.953-0.953, 0.955-0.955, 0.957-0.957 | 1.00-2.31 | 376.1, 2891.8 |
| Truncated NG K=49 | 0.999 | 0.001-0.999 | 1.08-3.41 | 382.3, 2972.6 |

## fashion70k

Runs: 20261211_204658_e3eval_full, 20261212_133646_e3eval_add_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.000 | - | - | 436.5, 4110.9 |
| BPM-NG tau=0.1 | 0.929 | 0.001-0.482, 0.492-0.929 | 1.12-4.46 | 97.9, 1105.7 |
| BPM-NG tau=0.25 | 0.963 | 0.001-0.470, 0.492-0.962 | 1.34-2.67 | 163.3, 1814.1 |
| IPW-ODKM | 0.851 | 0.001-0.426, 0.492-0.546, 0.554-0.851 | 1.03-8.47 | 51.6, 620.3 |
| Scaled Sub-NG tau=0.1 | 0.859 | 0.001-0.857 | 1.49-6.64 | 131.5, 2205.0 |
| Scaled Sub-NG tau=0.25 | 0.942 | 0.001-0.941 | 1.02-5.54 | 196.9, 2886.0 |
| Truncated NG K=15 | 0.976 | 0.001-0.475, 0.492-0.837, 0.839-0.842, 0.845-0.851, 0.853-0.856, 0.860-0.861 | 1.00-1.96 | 370.4, 2922.9 |
| Truncated NG K=49 | 1.000 | 0.001-0.999 | 1.05-2.31 | 377.5, 2972.4 |

## synthetic-large

Runs: 20261211_204658_e3eval_full, 20261212_150353_e3eval_wide_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.000 | - | - | 54.9, 79.6 |
| BPM-NG tau=0.1 | 0.913 | 0.001-0.483, 0.590-0.648, 0.690-0.749, 0.756-0.905, 0.907-0.913 | 1.02-3.27 | 16.8, 41.5 |
| BPM-NG tau=0.25 | 0.957 | 0.001-0.382, 0.757-0.762, 0.813-0.817, 0.852-0.859, 0.884-0.891 | 1.00-1.86 | 29.6, 63.2 |
| Exact NG lambda_eff | 0.998 | - | - | not measured, not measured |
| IPW-ODKM | 0.799 | 0.001-0.536, 0.589-0.798 | 1.06-7.42 | 7.4, 21.1 |
| Scaled Sub-NG tau=0.1 | 0.990 | 0.001-0.989 | 1.83-3.66 | 30.0, 68.1 |
| Scaled Sub-NG tau=0.25 | 1.014 | 0.813-1.014 | 1.03-2.38 | 44.3, 85.5 |
| Truncated NG K=15 | 0.968 | 0.001-0.512, 0.589-0.967 | 1.04-3.11 | 17.7, 49.9 |
| Truncated NG K=49 | 0.997 | 0.001-0.997 | 1.20-2.40 | 22.9, 52.4 |

## worms_2

Runs: 20261211_204658_e3eval_full, 20261212_133646_e3eval_add_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.001 | - | - | 42.5, 49.7 |
| BPM-NG tau=0.1 | 0.972 | 0.001-0.970 | 1.54-4.61 | 13.8, 33.6 |
| BPM-NG tau=0.25 | 0.987 | 0.001-0.986 | 1.12-1.70 | 25.0, 49.4 |
| IPW-ODKM | 0.902 | 0.001-0.901 | 2.15-7.91 | 5.4, 16.9 |
| Scaled Sub-NG tau=0.1 | 0.615 | 0.001-0.086, 0.153-0.439, 0.441-0.444 | 1.00-2.44 | 26.1, 54.6 |
| Scaled Sub-NG tau=0.25 | 0.781 | 0.001-0.101, 0.155-0.192, 0.253-0.313, 0.355-0.421 | 1.10-1.10 | 38.7, 67.1 |
| Truncated NG K=15 | 0.963 | 0.001-0.960 | 3.19-6.38 | 6.7, 26.1 |
| Truncated NG K=49 | 1.001 | 0.001-1.000 | 3.11-5.44 | 11.7, 28.4 |

## worms_64

Runs: 20261211_204658_e3eval_full, 20261212_133646_e3eval_add_full.

| method | f reached | faster than exact NG (f) | ratio there | us/update |
|---|---|---|---|---|
| Exact NG | 1.000 | - | - | 69.4, 290.7 |
| BPM-NG tau=0.1 | 0.898 | 0.001-0.222, 0.248-0.359, 0.409-0.471, 0.509-0.530 | 1.02-3.48 | 19.9, 50.0 |
| BPM-NG tau=0.25 | 0.944 | 0.001-0.498, 0.509-0.556, 0.584-0.599, 0.635-0.637 | 1.01-2.01 | 34.5, 79.4 |
| IPW-ODKM | 0.779 | 0.001-0.148, 0.249-0.275 | 1.02-7.69 | 9.0, 24.8 |
| Scaled Sub-NG tau=0.1 | 0.914 | 0.001-0.177, 0.249-0.261 | 1.03-2.05 | 33.8, 82.5 |
| Scaled Sub-NG tau=0.25 | 0.972 | 0.001-0.798, 0.802-0.807, 0.811-0.817, 0.819-0.822, 0.904-0.906, 0.910-0.910, 0.920-0.968 | 1.00-2.77 | 50.1, 109.5 |
| Truncated NG K=15 | 0.722 | 0.001-0.118 | 1.11-2.21 | 31.3, 250.7 |
| Truncated NG K=49 | 0.995 | 0.001-0.994 | 1.50-3.79 | 36.6, 254.6 |

