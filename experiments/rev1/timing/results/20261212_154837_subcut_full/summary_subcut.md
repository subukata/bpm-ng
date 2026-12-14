# Sub-NG and Scaled Sub-NG with the precision cut: per-update times (20261212_154837_subcut_full)

Times: median over the processes of the per-process medians (us per update).  [cut] / without: the same tau, the same processes.  [cut] / BPM-NG [cut]: the same tau.  [cut] / exact NG [cut]: truncated NG at K = ceil(53 log(2) lambda), or exact NG when K >= C.  Old: the same configuration in the earlier runs (this / old).

## Processes

| stage            |   process |   speed_first_us |   speed_last_us |   processor_first |   processor_after | mode_ok   | started                          | finished                         |   speed_change_pct |
|:-----------------|----------:|-----------------:|----------------:|------------------:|------------------:|:----------|:---------------------------------|:---------------------------------|-------------------:|
| n2a_subcut_warm  |         0 |           135.80 |          143.20 |                 8 |                 8 | True      | 2026-12-12T15:48:40.707465+09:00 | 2026-12-12T15:49:29.628401+09:00 |               5.45 |
| n2a_subcut_warm  |         1 |           142.40 |          140.00 |                 8 |                 8 | True      | 2026-12-12T15:49:31.366696+09:00 | 2026-12-12T15:50:20.367722+09:00 |              -1.69 |
| n2a_subcut_warm  |         2 |           140.85 |          141.30 |                 8 |                 8 | True      | 2026-12-12T15:50:22.131740+09:00 | 2026-12-12T15:51:11.106642+09:00 |               0.32 |
| n2b_subcut_warm  |         0 |           138.70 |          139.00 |                 8 |                 8 | True      | 2026-12-12T15:51:12.873720+09:00 | 2026-12-12T15:51:43.814006+09:00 |               0.22 |
| n2b_subcut_warm  |         1 |           146.90 |          143.80 |                 8 |                 8 | True      | 2026-12-12T15:51:45.582443+09:00 | 2026-12-12T15:52:16.399219+09:00 |              -2.11 |
| n2b_subcut_warm  |         2 |           138.70 |          140.90 |                 8 |                 8 | True      | 2026-12-12T15:52:18.157818+09:00 | 2026-12-12T15:52:48.803950+09:00 |               1.59 |
| n1a_batch_subcut |         0 |           141.80 |          140.70 |                 8 |                 8 | True      | 2026-12-12T15:52:50.557063+09:00 | 2026-12-12T15:54:24.513099+09:00 |              -0.78 |
| n1a_batch_subcut |         1 |           145.10 |          138.20 |                 8 |                 8 | True      | 2026-12-12T15:54:26.257902+09:00 | 2026-12-12T15:55:58.048813+09:00 |              -4.76 |
| n1a_batch_subcut |         2 |           141.80 |          139.40 |                 8 |                 8 | True      | 2026-12-12T15:55:59.814812+09:00 | 2026-12-12T15:57:36.252448+09:00 |              -1.69 |
| n1b_batch_subcut |         0 |           137.50 |          139.50 |                 8 |                 8 | True      | 2026-12-12T15:57:38.129933+09:00 | 2026-12-12T15:59:15.391785+09:00 |               1.45 |
| n1b_batch_subcut |         1 |           143.20 |          140.30 |                 8 |                 8 | True      | 2026-12-12T15:59:17.224712+09:00 | 2026-12-12T16:00:54.650871+09:00 |              -2.03 |
| n1b_batch_subcut |         2 |           143.80 |          140.80 |                 8 |                 8 | True      | 2026-12-12T16:00:56.395632+09:00 | 2026-12-12T16:02:33.448789+09:00 |              -2.09 |

## n2a_subcut_warm (numba; 396 rows)

Process CV of the medians: median 0.003, max 0.026.  This / old (configurations measured before): median 0.999, range 0.965-1.025 (252).

| configuration | this / old |
|---|---|
| Sub-NG tau=0.1 | median 1.001, range 0.965-1.019 (36) |
| Sub-NG tau=0.1 [cut] | none |
| Sub-NG tau=0.25 | median 0.999, range 0.989-1.012 (36) |
| Sub-NG tau=0.25 [cut] | none |
| Scaled Sub-NG tau=0.1 | median 1.000, range 0.970-1.018 (36) |
| Scaled Sub-NG tau=0.1 [cut] | none |
| Scaled Sub-NG tau=0.25 | median 1.000, range 0.984-1.013 (36) |
| Scaled Sub-NG tau=0.25 [cut] | none |
| BPM-NG tau=0.1 [cut] | median 0.999, range 0.986-1.025 (36) |
| BPM-NG tau=0.25 [cut] | median 0.999, range 0.967-1.013 (36) |
| Exact NG | median 0.999, range 0.974-1.003 (11) |
| Truncated NG K=294 | median 1.000, range 0.990-1.003 (7) |
| Truncated NG K=74 | median 0.999, range 0.997-1.004 (6) |
| Truncated NG K=147 | median 1.000, range 0.995-1.010 (6) |
| Truncated NG K=588 | median 1.000, range 0.999-1.002 (3) |
| Truncated NG K=1176 | median 0.998, range 0.996-0.999 (3) |

Conditions where the mean number of candidates exceeds K (the cut leaves candidates out); in the others [cut] / without measures the same update twice.

Sub-NG tau=0.1, cut active: [cut] / without median 0.922, range 0.510-1.077 (15); [cut] / BPM-NG [cut] median 1.511, range 1.143-1.894 (15); [cut] / exact NG [cut] median 0.738, range 0.321-1.865 (15).  Cut inactive: [cut] / without median 0.997, range 0.965-1.010 (21).

Sub-NG tau=0.25, cut active: [cut] / without median 0.856, range 0.488-1.168 (18); [cut] / BPM-NG [cut] median 1.332, range 1.097-1.555 (18); [cut] / exact NG [cut] median 0.931, range 0.479-2.146 (18).  Cut inactive: [cut] / without median 0.997, range 0.972-1.008 (18).

Scaled Sub-NG tau=0.1, cut active: [cut] / without median 0.920, range 0.512-1.080 (15); [cut] / BPM-NG [cut] median 1.505, range 1.143-1.894 (15); [cut] / exact NG [cut] median 0.741, range 0.321-1.866 (15).  Cut inactive: [cut] / without median 0.997, range 0.977-1.024 (21).

Scaled Sub-NG tau=0.25, cut active: [cut] / without median 0.856, range 0.488-1.155 (18); [cut] / BPM-NG [cut] median 1.332, range 1.108-1.557 (18); [cut] / exact NG [cut] median 0.933, range 0.481-2.149 (18).  Cut inactive: [cut] / without median 0.997, range 0.961-1.032 (18).

|    C |   d |   lam | family        |   tau |   candidates |   K |   cut_us |   full_us |   cut_over_full |   cut_over_bpm_cut |   cut_over_exact_cut |
|-----:|----:|------:|:--------------|------:|-------------:|----:|---------:|----------:|----------------:|-------------------:|---------------------:|
| 2048 |  32 | 8.000 | Sub-NG        | 0.100 |      421.797 | 294 |   29.970 |    29.383 |           1.020 |              1.781 |                0.544 |
| 2048 |  32 | 8.000 | Sub-NG        | 0.250 |      692.221 | 294 |   44.248 |    51.061 |           0.867 |              1.495 |                0.803 |
| 2048 |  32 | 8.000 | Scaled Sub-NG | 0.100 |      420.428 | 294 |   29.988 |    29.475 |           1.017 |              1.782 |                0.544 |
| 2048 |  32 | 8.000 | Scaled Sub-NG | 0.250 |      692.896 | 294 |   44.294 |    51.205 |           0.865 |              1.496 |                0.804 |
| 2048 |   4 | 8.000 | Sub-NG        | 0.100 |      421.363 | 294 |   26.054 |    24.191 |           1.077 |              1.894 |                0.639 |
| 2048 |   4 | 8.000 | Sub-NG        | 0.250 |      692.375 | 294 |   38.657 |    42.854 |           0.902 |              1.555 |                0.948 |
| 2048 |   4 | 8.000 | Scaled Sub-NG | 0.100 |      421.577 | 294 |   26.053 |    24.124 |           1.080 |              1.894 |                0.639 |
| 2048 |   4 | 8.000 | Scaled Sub-NG | 0.250 |      692.841 | 294 |   38.695 |    42.779 |           0.905 |              1.557 |                0.949 |
| 2048 | 128 | 8.000 | Sub-NG        | 0.100 |      420.540 | 294 |   42.159 |    43.503 |           0.969 |              1.552 |                0.413 |
| 2048 | 128 | 8.000 | Sub-NG        | 0.250 |      692.830 | 294 |   62.472 |    73.834 |           0.846 |              1.330 |                0.612 |
| 2048 | 128 | 8.000 | Scaled Sub-NG | 0.100 |      421.027 | 294 |   42.263 |    43.486 |           0.972 |              1.556 |                0.414 |
| 2048 | 128 | 8.000 | Scaled Sub-NG | 0.250 |      693.876 | 294 |   62.545 |    73.800 |           0.847 |              1.332 |                0.613 |
| 2048 | 512 | 8.000 | Sub-NG        | 0.100 |      421.426 | 294 |   93.247 |   101.145 |           0.922 |              1.353 |                0.321 |
| 2048 | 512 | 8.000 | Sub-NG        | 0.250 |      692.777 | 294 |  139.233 |   177.697 |           0.784 |              1.203 |                0.479 |
| 2048 | 512 | 8.000 | Scaled Sub-NG | 0.100 |      421.120 | 294 |   93.314 |   101.403 |           0.920 |              1.354 |                0.321 |
| 2048 | 512 | 8.000 | Scaled Sub-NG | 0.250 |      692.759 | 294 |  139.670 |   177.030 |           0.789 |              1.207 |                0.481 |
| 2048 |   8 | 8.000 | Sub-NG        | 0.100 |      421.558 | 294 |   26.597 |    24.734 |           1.075 |              1.866 |                0.619 |
| 2048 |   8 | 8.000 | Sub-NG        | 0.250 |      691.621 | 294 |   39.291 |    43.775 |           0.898 |              1.540 |                0.914 |
| 2048 |   8 | 8.000 | Scaled Sub-NG | 0.100 |      421.655 | 294 |   26.639 |    24.719 |           1.078 |              1.869 |                0.620 |
| 2048 |   8 | 8.000 | Scaled Sub-NG | 0.250 |      693.157 | 294 |   39.385 |    43.638 |           0.903 |              1.544 |                0.916 |

## n2b_subcut_warm (numba; 66 rows)

Process CV of the medians: median 0.001, max 0.020.  This / old (configurations measured before): median 0.999, range 0.990-1.011 (42).

| configuration | this / old |
|---|---|
| Sub-NG tau=0.1 | median 0.999, range 0.997-1.002 (6) |
| Sub-NG tau=0.1 [cut] | none |
| Sub-NG tau=0.25 | median 1.001, range 0.992-1.003 (6) |
| Sub-NG tau=0.25 [cut] | none |
| Scaled Sub-NG tau=0.1 | median 1.001, range 0.992-1.003 (6) |
| Scaled Sub-NG tau=0.1 [cut] | none |
| Scaled Sub-NG tau=0.25 | median 0.998, range 0.996-1.001 (6) |
| Scaled Sub-NG tau=0.25 [cut] | none |
| BPM-NG tau=0.1 [cut] | median 0.999, range 0.997-1.002 (6) |
| BPM-NG tau=0.25 [cut] | median 0.999, range 0.996-1.011 (6) |
| Truncated NG K=294 | median 0.999, range 0.990-0.999 (6) |

Conditions where the mean number of candidates exceeds K (the cut leaves candidates out); in the others [cut] / without measures the same update twice.

Sub-NG tau=0.1, cut active: [cut] / without median 1.042, range 0.887-1.079 (6); [cut] / BPM-NG [cut] median 1.799, range 1.340-1.900 (6); [cut] / exact NG [cut] median 0.552, range 0.304-0.617 (6).  Cut inactive: [cut] / without none.

Sub-NG tau=0.25, cut active: [cut] / without median 0.881, range 0.764-0.903 (6); [cut] / BPM-NG [cut] median 1.501, range 1.186-1.560 (6); [cut] / exact NG [cut] median 0.818, range 0.453-0.914 (6).  Cut inactive: [cut] / without none.

Scaled Sub-NG tau=0.1, cut active: [cut] / without median 1.040, range 0.888-1.077 (6); [cut] / BPM-NG [cut] median 1.797, range 1.338-1.900 (6); [cut] / exact NG [cut] median 0.551, range 0.303-0.618 (6).  Cut inactive: [cut] / without none.

Scaled Sub-NG tau=0.25, cut active: [cut] / without median 0.882, range 0.771-0.904 (6); [cut] / BPM-NG [cut] median 1.501, range 1.192-1.559 (6); [cut] / exact NG [cut] median 0.818, range 0.456-0.914 (6).  Cut inactive: [cut] / without none.

| dataset    |   d | family        |   tau |   candidates |   K |   cut_us |   full_us |   cut_over_full |   cut_over_bpm_cut |   cut_over_exact_cut |
|:-----------|----:|:--------------|------:|-------------:|----:|---------:|----------:|----------------:|-------------------:|---------------------:|
| digits70k  | 784 | Sub-NG        | 0.100 |      421.473 | 294 |  131.127 |   147.816 |           0.887 |              1.340 |                0.304 |
| digits70k  | 784 | Sub-NG        | 0.250 |      693.452 | 294 |  195.950 |   255.217 |           0.768 |              1.201 |                0.454 |
| digits70k  | 784 | Scaled Sub-NG | 0.100 |      420.986 | 294 |  130.867 |   147.175 |           0.889 |              1.338 |                0.303 |
| digits70k  | 784 | Scaled Sub-NG | 0.250 |      692.603 | 294 |  198.106 |   256.095 |           0.774 |              1.214 |                0.459 |
| fashion70k | 784 | Sub-NG        | 0.100 |      421.108 | 294 |  131.491 |   147.491 |           0.892 |              1.341 |                0.304 |
| fashion70k | 784 | Sub-NG        | 0.250 |      692.999 | 294 |  195.895 |   256.353 |           0.764 |              1.186 |                0.453 |
| fashion70k | 784 | Scaled Sub-NG | 0.100 |      420.085 | 294 |  131.497 |   148.137 |           0.888 |              1.341 |                0.304 |
| fashion70k | 784 | Scaled Sub-NG | 0.250 |      692.664 | 294 |  196.919 |   255.508 |           0.771 |              1.192 |                0.456 |
| worms_64   |  64 | Sub-NG        | 0.100 |      421.822 | 294 |   33.850 |    33.544 |           1.009 |              1.705 |                0.488 |
| worms_64   |  64 | Sub-NG        | 0.250 |      693.523 | 294 |   50.098 |    58.005 |           0.864 |              1.449 |                0.723 |
| worms_64   |  64 | Scaled Sub-NG | 0.100 |      421.191 | 294 |   33.783 |    33.575 |           1.006 |              1.702 |                0.487 |
| worms_64   |  64 | Scaled Sub-NG | 0.250 |      692.741 | 294 |   50.098 |    57.956 |           0.864 |              1.449 |                0.723 |
| birch1     |   2 | Sub-NG        | 0.100 |      421.381 | 294 |   26.192 |    24.317 |           1.077 |              1.900 |                0.615 |
| birch1     |   2 | Sub-NG        | 0.250 |      692.195 | 294 |   38.880 |    43.105 |           0.902 |              1.560 |                0.914 |
| birch1     |   2 | Scaled Sub-NG | 0.100 |      421.353 | 294 |   26.199 |    24.334 |           1.077 |              1.900 |                0.616 |
| birch1     |   2 | Scaled Sub-NG | 0.250 |      692.153 | 294 |   38.870 |    43.012 |           0.904 |              1.559 |                0.913 |
| birch2     |   2 | Sub-NG        | 0.100 |      421.095 | 294 |   26.159 |    24.326 |           1.075 |              1.897 |                0.617 |
| birch2     |   2 | Sub-NG        | 0.250 |      692.204 | 294 |   38.694 |    43.034 |           0.899 |              1.555 |                0.913 |
| birch2     |   2 | Scaled Sub-NG | 0.100 |      421.780 | 294 |   26.183 |    24.322 |           1.077 |              1.899 |                0.618 |
| birch2     |   2 | Scaled Sub-NG | 0.250 |      692.478 | 294 |   38.690 |    42.985 |           0.900 |              1.554 |                0.913 |
| worms_2    |   2 | Sub-NG        | 0.100 |      421.083 | 294 |   26.158 |    24.254 |           1.079 |              1.892 |                0.617 |
| worms_2    |   2 | Sub-NG        | 0.250 |      692.081 | 294 |   38.751 |    42.933 |           0.903 |              1.554 |                0.914 |
| worms_2    |   2 | Scaled Sub-NG | 0.100 |      420.975 | 294 |   26.146 |    24.327 |           1.075 |              1.891 |                0.616 |
| worms_2    |   2 | Scaled Sub-NG | 0.250 |      691.990 | 294 |   38.746 |    42.919 |           0.903 |              1.553 |                0.914 |

## n1a_batch_subcut (numpy; 396 rows)

Process CV of the medians: median 0.016, max 0.486.  This / old (configurations measured before): median 0.997, range 0.940-1.980 (252).

| configuration | this / old |
|---|---|
| Sub-NG tau=0.1 | median 0.995, range 0.975-1.262 (36) |
| Sub-NG tau=0.1 [cut] | none |
| Sub-NG tau=0.25 | median 0.997, range 0.969-1.980 (36) |
| Sub-NG tau=0.25 [cut] | none |
| Scaled Sub-NG tau=0.1 | median 0.998, range 0.978-1.294 (36) |
| Scaled Sub-NG tau=0.1 [cut] | none |
| Scaled Sub-NG tau=0.25 | median 0.997, range 0.961-1.878 (36) |
| Scaled Sub-NG tau=0.25 [cut] | none |
| BPM-NG tau=0.1 [cut] | median 0.997, range 0.940-1.124 (36) |
| BPM-NG tau=0.25 [cut] | median 0.996, range 0.975-1.140 (36) |
| Exact NG | median 0.991, range 0.948-1.004 (11) |
| Truncated NG K=294 | median 0.994, range 0.983-1.008 (7) |
| Truncated NG K=74 | median 0.998, range 0.983-1.012 (6) |
| Truncated NG K=147 | median 0.999, range 0.989-1.018 (6) |
| Truncated NG K=588 | median 0.997, range 0.970-0.999 (3) |
| Truncated NG K=1176 | median 1.001, range 0.978-1.004 (3) |

Conditions where the mean number of candidates exceeds K (the cut leaves candidates out); in the others [cut] / without measures the same update twice.

Sub-NG tau=0.1, cut active: [cut] / without median 1.005, range 0.264-1.091 (15); [cut] / BPM-NG [cut] median 1.258, range 0.947-2.016 (15); [cut] / exact NG [cut] median 1.014, range 0.241-1.601 (15).  Cut inactive: [cut] / without median 1.003, range 0.991-1.011 (21).

Sub-NG tau=0.25, cut active: [cut] / without median 0.813, range 0.327-1.844 (18); [cut] / BPM-NG [cut] median 1.194, range 1.017-2.931 (18); [cut] / exact NG [cut] median 1.124, range 0.320-1.673 (18).  Cut inactive: [cut] / without median 0.999, range 0.984-1.007 (18).

Scaled Sub-NG tau=0.1, cut active: [cut] / without median 1.009, range 0.273-1.090 (15); [cut] / BPM-NG [cut] median 1.281, range 0.983-2.022 (15); [cut] / exact NG [cut] median 1.035, range 0.244-1.628 (15).  Cut inactive: [cut] / without median 1.000, range 0.990-1.015 (21).

Scaled Sub-NG tau=0.25, cut active: [cut] / without median 0.812, range 0.321-1.893 (18); [cut] / BPM-NG [cut] median 1.191, range 1.017-2.948 (18); [cut] / exact NG [cut] median 1.134, range 0.322-1.707 (18).  Cut inactive: [cut] / without median 0.997, range 0.988-1.014 (18).

|    C |   d |   lam | family        |   tau |   candidates |   K |   cut_us |   full_us |   cut_over_full |   cut_over_bpm_cut |   cut_over_exact_cut |
|-----:|----:|------:|:--------------|------:|-------------:|----:|---------:|----------:|----------------:|-------------------:|---------------------:|
| 2048 |  32 | 8.000 | Sub-NG        | 0.100 |      421.993 | 294 |   66.890 |    63.095 |           1.060 |              1.607 |                0.855 |
| 2048 |  32 | 8.000 | Sub-NG        | 0.250 |      691.841 | 294 |   84.453 |   100.938 |           0.837 |              1.339 |                1.079 |
| 2048 |  32 | 8.000 | Scaled Sub-NG | 0.100 |      422.104 | 294 |   68.068 |    64.182 |           1.061 |              1.635 |                0.870 |
| 2048 |  32 | 8.000 | Scaled Sub-NG | 0.250 |      693.523 | 294 |   85.473 |   102.498 |           0.834 |              1.355 |                1.092 |
| 2048 |   4 | 8.000 | Sub-NG        | 0.100 |      421.387 | 294 |   54.433 |    50.684 |           1.074 |              1.580 |                1.038 |
| 2048 |   4 | 8.000 | Sub-NG        | 0.250 |      692.735 | 294 |   67.373 |    79.950 |           0.843 |              1.333 |                1.285 |
| 2048 |   4 | 8.000 | Scaled Sub-NG | 0.100 |      421.655 | 294 |   55.551 |    51.779 |           1.073 |              1.613 |                1.059 |
| 2048 |   4 | 8.000 | Scaled Sub-NG | 0.250 |      692.634 | 294 |   68.559 |    81.124 |           0.845 |              1.357 |                1.307 |
| 2048 | 128 | 8.000 | Sub-NG        | 0.100 |      421.340 | 294 |  126.262 |   125.601 |           1.005 |              1.728 |                0.243 |
| 2048 | 128 | 8.000 | Sub-NG        | 0.250 |      693.271 | 294 |  166.641 |   216.560 |           0.769 |              1.343 |                0.320 |
| 2048 | 128 | 8.000 | Scaled Sub-NG | 0.100 |      421.716 | 294 |  128.366 |   125.964 |           1.019 |              1.756 |                0.247 |
| 2048 | 128 | 8.000 | Scaled Sub-NG | 0.250 |      692.880 | 294 |  167.429 |   219.032 |           0.764 |              1.349 |                0.322 |
| 2048 | 512 | 8.000 | Sub-NG        | 0.100 |      422.497 | 294 | 1467.347 |  1454.027 |           1.009 |              2.016 |                0.586 |
| 2048 | 512 | 8.000 | Sub-NG        | 0.250 |      691.795 | 294 | 1854.480 |  2351.167 |           0.789 |              1.576 |                0.740 |
| 2048 | 512 | 8.000 | Scaled Sub-NG | 0.100 |      421.679 | 294 | 1471.600 |  1458.193 |           1.009 |              2.022 |                0.588 |
| 2048 | 512 | 8.000 | Scaled Sub-NG | 0.250 |      692.747 | 294 | 1858.138 |  2351.468 |           0.790 |              1.579 |                0.742 |
| 2048 |   8 | 8.000 | Sub-NG        | 0.100 |      421.238 | 294 |   57.329 |    53.548 |           1.071 |              1.599 |                1.014 |
| 2048 |   8 | 8.000 | Sub-NG        | 0.250 |      692.873 | 294 |   71.182 |    84.443 |           0.843 |              1.345 |                1.259 |
| 2048 |   8 | 8.000 | Scaled Sub-NG | 0.100 |      420.879 | 294 |   58.532 |    54.907 |           1.066 |              1.633 |                1.035 |
| 2048 |   8 | 8.000 | Scaled Sub-NG | 0.250 |      692.143 | 294 |   72.155 |    85.639 |           0.843 |              1.363 |                1.276 |

## n1b_batch_subcut (numpy; 66 rows)

Process CV of the medians: median 0.002, max 0.025.  This / old (configurations measured before): median 1.000, range 0.992-1.028 (42).

| configuration | this / old |
|---|---|
| Sub-NG tau=0.1 | median 1.001, range 0.993-1.008 (6) |
| Sub-NG tau=0.1 [cut] | none |
| Sub-NG tau=0.25 | median 1.001, range 0.995-1.027 (6) |
| Sub-NG tau=0.25 [cut] | none |
| Scaled Sub-NG tau=0.1 | median 0.998, range 0.996-1.001 (6) |
| Scaled Sub-NG tau=0.1 [cut] | none |
| Scaled Sub-NG tau=0.25 | median 1.002, range 0.994-1.007 (6) |
| Scaled Sub-NG tau=0.25 [cut] | none |
| BPM-NG tau=0.1 [cut] | median 1.000, range 0.996-1.004 (6) |
| BPM-NG tau=0.25 [cut] | median 1.000, range 0.996-1.005 (6) |
| Truncated NG K=294 | median 0.995, range 0.992-1.028 (6) |

Conditions where the mean number of candidates exceeds K (the cut leaves candidates out); in the others [cut] / without measures the same update twice.

Sub-NG tau=0.1, cut active: [cut] / without median 1.047, range 0.997-1.078 (6); [cut] / BPM-NG [cut] median 1.608, range 1.585-1.993 (6); [cut] / exact NG [cut] median 0.810, range 0.273-1.083 (6).  Cut inactive: [cut] / without none.

Sub-NG tau=0.25, cut active: [cut] / without median 0.823, range 0.784-0.849 (6); [cut] / BPM-NG [cut] median 1.352, range 1.332-1.609 (6); [cut] / exact NG [cut] median 1.024, range 0.363-1.341 (6).  Cut inactive: [cut] / without none.

Scaled Sub-NG tau=0.1, cut active: [cut] / without median 1.045, range 1.001-1.078 (6); [cut] / BPM-NG [cut] median 1.634, range 1.618-2.003 (6); [cut] / exact NG [cut] median 0.822, range 0.276-1.106 (6).  Cut inactive: [cut] / without none.

Scaled Sub-NG tau=0.25, cut active: [cut] / without median 0.821, range 0.783-0.847 (6); [cut] / BPM-NG [cut] median 1.368, range 1.354-1.605 (6); [cut] / exact NG [cut] median 1.033, range 0.366-1.364 (6).  Cut inactive: [cut] / without none.

| dataset    |   d | family        |   tau |   candidates |   K |   cut_us |   full_us |   cut_over_full |   cut_over_bpm_cut |   cut_over_exact_cut |
|:-----------|----:|:--------------|------:|-------------:|----:|---------:|----------:|----------------:|-------------------:|---------------------:|
| digits70k  | 784 | Sub-NG        | 0.100 |      420.631 | 294 | 2200.758 |  2206.821 |           0.997 |              1.993 |                0.538 |
| digits70k  | 784 | Sub-NG        | 0.250 |      693.118 | 294 | 2908.470 |  3696.145 |           0.787 |              1.609 |                0.711 |
| digits70k  | 784 | Scaled Sub-NG | 0.100 |      422.581 | 294 | 2209.714 |  2202.908 |           1.003 |              2.001 |                0.540 |
| digits70k  | 784 | Scaled Sub-NG | 0.250 |      692.062 | 294 | 2901.299 |  3682.704 |           0.788 |              1.605 |                0.710 |
| fashion70k | 784 | Sub-NG        | 0.100 |      421.247 | 294 | 2194.649 |  2190.939 |           1.002 |              1.993 |                0.538 |
| fashion70k | 784 | Sub-NG        | 0.250 |      692.362 | 294 | 2892.388 |  3690.127 |           0.784 |              1.601 |                0.709 |
| fashion70k | 784 | Scaled Sub-NG | 0.100 |      422.195 | 294 | 2205.039 |  2203.609 |           1.001 |              2.003 |                0.541 |
| fashion70k | 784 | Scaled Sub-NG | 0.250 |      692.174 | 294 | 2885.983 |  3686.903 |           0.783 |              1.597 |                0.708 |
| worms_64   |  64 | Sub-NG        | 0.100 |      421.230 | 294 |   81.705 |    80.038 |           1.021 |              1.628 |                0.273 |
| worms_64   |  64 | Sub-NG        | 0.250 |      693.713 | 294 |  108.582 |   135.804 |           0.800 |              1.365 |                0.363 |
| worms_64   |  64 | Scaled Sub-NG | 0.100 |      420.777 | 294 |   82.540 |    81.113 |           1.018 |              1.644 |                0.276 |
| worms_64   |  64 | Scaled Sub-NG | 0.250 |      692.390 | 294 |  109.492 |   136.716 |           0.801 |              1.377 |                0.366 |
| birch1     |   2 | Sub-NG        | 0.100 |      421.145 | 294 |   53.555 |    49.919 |           1.073 |              1.585 |                1.083 |
| birch1     |   2 | Sub-NG        | 0.250 |      692.437 | 294 |   66.303 |    78.368 |           0.846 |              1.332 |                1.341 |
| birch1     |   2 | Scaled Sub-NG | 0.100 |      421.516 | 294 |   54.680 |    50.985 |           1.072 |              1.618 |                1.106 |
| birch1     |   2 | Scaled Sub-NG | 0.250 |      692.411 | 294 |   67.405 |    80.053 |           0.842 |              1.354 |                1.364 |
| birch2     |   2 | Sub-NG        | 0.100 |      421.755 | 294 |   53.436 |    49.641 |           1.076 |              1.587 |                1.081 |
| birch2     |   2 | Sub-NG        | 0.250 |      692.399 | 294 |   66.087 |    78.009 |           0.847 |              1.334 |                1.337 |
| birch2     |   2 | Scaled Sub-NG | 0.100 |      421.577 | 294 |   54.581 |    50.740 |           1.076 |              1.621 |                1.104 |
| birch2     |   2 | Scaled Sub-NG | 0.250 |      692.283 | 294 |   67.087 |    79.371 |           0.845 |              1.354 |                1.357 |
| worms_2    |   2 | Sub-NG        | 0.100 |      421.716 | 294 |   53.399 |    49.548 |           1.078 |              1.589 |                1.082 |
| worms_2    |   2 | Sub-NG        | 0.250 |      692.503 | 294 |   66.117 |    77.903 |           0.849 |              1.338 |                1.339 |
| worms_2    |   2 | Scaled Sub-NG | 0.100 |      421.406 | 294 |   54.555 |    50.613 |           1.078 |              1.623 |                1.105 |
| worms_2    |   2 | Scaled Sub-NG | 0.250 |      692.523 | 294 |   67.129 |    79.254 |           0.847 |              1.359 |                1.360 |

