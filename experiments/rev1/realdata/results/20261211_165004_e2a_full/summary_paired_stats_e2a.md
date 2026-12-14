# Paired intervals and tests: realdata 20261211_165004_e2a_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.

## J8 vs BPM-NG tau=1

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| ecoli | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +4.613 | [+3.432, +5.724] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.700 | [+0.321, +1.027] | 5/32 | 0.00023 | 0.0056 |
| ecoli | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.180 | [+0.070, +0.387] | 9/32 | 0.012 | 0.24 |
| ecoli | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.075 | [+0.040, +0.104] | 7/32 | 0.0013 | 0.029 |
| ecoli | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +13.623 | [+12.985, +14.445] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +10.335 | [+9.983, +10.771] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.722 | [+3.439, +4.054] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.788 | [+0.167, +1.026] | 8/32 | 0.0011 | 0.026 |
| ecoli | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ecoli | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +20.358 | [+19.580, +21.056] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +10.617 | [+10.089, +11.225] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.812 | [+3.528, +4.139] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.843 | [+0.151, +0.970] | 9/32 | 0.0017 | 0.035 |
| ecoli | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ecoli | Truncated NG K=15 | BPM-NG tau=1 | 32 | +6.034 | [+5.508, +6.670] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Truncated NG K=25 | BPM-NG tau=1 | 32 | +1.683 | [+1.500, +1.840] | 0/32 | 4.7e-10 | 6e-08 |
| glass | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +3.455 | [+2.635, +3.952] | 1/32 | 9.3e-10 | 6e-08 |
| glass | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.291 | [+0.167, +0.521] | 4/32 | 2e-06 | 6.6e-05 |
| glass | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.176 | [+0.081, +0.262] | 5/32 | 7.7e-06 | 0.00023 |
| glass | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.045 | [+0.005, +0.090] | 10/32 | 0.017 | 0.3 |
| glass | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +8.553 | [+7.217, +10.033] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +7.915 | [+6.074, +9.129] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.880 | [+2.572, +4.521] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.795 | [+0.363, +1.152] | 8/32 | 0.00011 | 0.0028 |
| glass | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.41 | 1 |
| glass | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +13.454 | [+12.767, +14.571] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +8.654 | [+7.215, +9.500] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.951 | [+2.585, +4.301] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.823 | [+0.320, +1.195] | 6/32 | 8.2e-05 | 0.0021 |
| glass | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.41 | 1 |
| glass | Truncated NG K=15 | BPM-NG tau=1 | 32 | +12.193 | [+9.128, +15.129] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Truncated NG K=25 | BPM-NG tau=1 | 32 | +5.189 | [+3.552, +6.595] | 2/32 | 1.2e-08 | 5.2e-07 |
| ionosphere | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +3.240 | [+2.838, +3.520] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.469 | [+0.408, +0.540] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.207 | [+0.168, +0.222] | 1/32 | 9.3e-10 | 6e-08 |
| ionosphere | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.072 | [+0.044, +0.092] | 1/32 | 9.3e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +9.593 | [+9.027, +10.367] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +5.955 | [+5.329, +6.302] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.171 | [+1.994, +2.654] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.414 | [+0.251, +0.603] | 4/32 | 5e-07 | 1.8e-05 |
| ionosphere | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ionosphere | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +11.853 | [+11.077, +12.333] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +5.791 | [+5.290, +6.239] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.129 | [+1.931, +2.454] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.397 | [+0.221, +0.500] | 6/32 | 5.2e-06 | 0.00016 |
| ionosphere | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ionosphere | Truncated NG K=15 | BPM-NG tau=1 | 32 | +5.477 | [+4.326, +6.481] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Truncated NG K=25 | BPM-NG tau=1 | 32 | +1.785 | [+0.698, +2.293] | 1/32 | 1.4e-09 | 6.8e-08 |
| sonar | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +2.935 | [+2.648, +3.302] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.451 | [+0.376, +0.537] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.172 | [+0.131, +0.200] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.070 | [+0.056, +0.089] | 2/32 | 9.6e-08 | 4e-06 |
| sonar | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +7.167 | [+6.701, +7.863] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +5.548 | [+5.117, +6.039] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.471 | [+1.984, +2.744] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.569 | [+0.298, +0.809] | 3/32 | 1.7e-07 | 7.1e-06 |
| sonar | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.04 | 0.64 |
| sonar | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +10.027 | [+9.310, +10.450] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +5.846 | [+5.302, +6.152] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.333 | [+1.923, +2.616] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.555 | [+0.277, +0.775] | 5/32 | 2.1e-07 | 8.3e-06 |
| sonar | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.04 | 0.64 |
| sonar | Truncated NG K=15 | BPM-NG tau=1 | 32 | +2.474 | [+1.748, +3.029] | 1/32 | 1.2e-08 | 5.2e-07 |
| sonar | Truncated NG K=25 | BPM-NG tau=1 | 32 | +0.687 | [+0.299, +1.030] | 7/32 | 2e-05 | 0.00055 |
| statlog | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +4.020 | [+3.524, +4.870] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.486 | [+0.404, +0.612] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.182 | [+0.164, +0.226] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.071 | [+0.061, +0.083] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +16.652 | [+15.504, +17.799] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +12.198 | [+11.021, +13.110] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +5.210 | [+4.983, +5.638] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +1.192 | [+1.072, +1.315] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.4 | 1 |
| statlog | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +22.235 | [+20.591, +23.487] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +12.569 | [+11.653, +13.377] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +5.083 | [+4.652, +5.435] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +1.119 | [+1.005, +1.212] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.4 | 1 |
| statlog | Truncated NG K=15 | BPM-NG tau=1 | 32 | +13.268 | [+11.057, +15.292] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Truncated NG K=25 | BPM-NG tau=1 | 32 | +3.745 | [+1.648, +5.624] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +2.678 | [+2.518, +2.968] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.397 | [+0.364, +0.448] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.161 | [+0.140, +0.205] | 1/32 | 8.8e-09 | 4.2e-07 |
| wdbc | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.070 | [+0.050, +0.085] | 5/32 | 3e-07 | 1.2e-05 |
| wdbc | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +13.637 | [+12.944, +14.190] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +9.712 | [+8.514, +10.488] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.632 | [+3.233, +4.378] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.700 | [+0.521, +0.913] | 2/32 | 8.8e-09 | 4.2e-07 |
| wdbc | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.083 | 0.89 |
| wdbc | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +19.001 | [+17.898, +19.959] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +9.932 | [+8.831, +10.615] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.662 | [+3.158, +4.351] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.712 | [+0.483, +0.878] | 3/32 | 1.5e-08 | 6.6e-07 |
| wdbc | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.083 | 0.89 |
| wdbc | Truncated NG K=15 | BPM-NG tau=1 | 32 | +6.869 | [+6.076, +7.899] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Truncated NG K=25 | BPM-NG tau=1 | 32 | +1.096 | [+0.872, +1.582] | 5/32 | 5e-07 | 1.8e-05 |
| wine | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +2.655 | [+2.355, +3.042] | 0/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.401 | [+0.352, +0.445] | 0/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.138 | [+0.111, +0.184] | 0/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.056 | [+0.034, +0.081] | 3/32 | 5e-07 | 1.8e-05 |
| wine | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +14.110 | [+13.040, +14.888] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +9.847 | [+9.298, +10.657] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.557 | [+3.127, +3.904] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.533 | [+0.380, +0.699] | 3/32 | 3.5e-07 | 1.3e-05 |
| wine | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 3/32 | 0.48 | 1 |
| wine | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +20.013 | [+17.790, +20.535] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +9.762 | [+9.315, +10.786] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +3.502 | [+3.084, +3.721] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.507 | [+0.389, +0.709] | 3/32 | 5.9e-07 | 2e-05 |
| wine | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 3/32 | 0.48 | 1 |
| wine | Truncated NG K=15 | BPM-NG tau=1 | 32 | +3.471 | [+3.122, +3.715] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Truncated NG K=25 | BPM-NG tau=1 | 32 | +0.494 | [+0.443, +0.671] | 1/32 | 9.3e-10 | 6e-08 |
| yeast | BPM-NG tau=0 | BPM-NG tau=1 | 32 | +2.822 | [+2.250, +3.405] | 1/32 | 3.3e-09 | 1.6e-07 |
| yeast | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | +0.365 | [+0.275, +0.913] | 5/32 | 7.7e-06 | 0.00023 |
| yeast | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | +0.090 | [+0.016, +0.217] | 8/32 | 0.029 | 0.5 |
| yeast | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.040 | [+0.008, +0.080] | 9/32 | 0.0099 | 0.2 |
| yeast | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +5.296 | [+4.786, +5.600] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +4.924 | [+4.554, +5.283] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.248 | [+1.940, +2.477] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.510 | [+0.348, +0.583] | 4/32 | 2.3e-06 | 7.4e-05 |
| yeast | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.063 | 0.89 |
| yeast | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +8.440 | [+8.112, +8.901] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +5.201 | [+4.648, +5.552] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +2.183 | [+1.919, +2.394] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +0.489 | [+0.315, +0.542] | 4/32 | 9.9e-06 | 0.00028 |
| yeast | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.063 | 0.89 |
| yeast | Truncated NG K=15 | BPM-NG tau=1 | 32 | +5.052 | [+4.451, +7.481] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Truncated NG K=25 | BPM-NG tau=1 | 32 | +2.412 | [+1.588, +3.230] | 0/32 | 4.7e-10 | 6e-08 |

## qe vs BPM-NG tau=1

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| ecoli | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -14.783 | [-18.746, -10.322] | 30/32 | 6.5e-09 | 2.4e-07 |
| ecoli | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -5.253 | [-6.018, -3.487] | 29/32 | 3e-07 | 9.2e-06 |
| ecoli | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -1.746 | [-3.111, -1.277] | 25/32 | 0.00026 | 0.0025 |
| ecoli | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.934 | [-1.543, -0.423] | 25/32 | 0.0002 | 0.0023 |
| ecoli | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +77.675 | [+66.978, +82.144] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +79.602 | [+63.357, +84.572] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +53.034 | [+40.527, +60.048] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +33.571 | [+23.348, +40.893] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 27/32 | 4.8e-06 | 0.00012 |
| ecoli | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +123.797 | [+114.103, +126.775] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +84.426 | [+71.468, +89.298] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +54.641 | [+40.902, +61.299] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +34.715 | [+22.130, +41.366] | 0/32 | 4.7e-10 | 6e-08 |
| ecoli | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 27/32 | 4.8e-06 | 0.00012 |
| ecoli | Truncated NG K=15 | BPM-NG tau=1 | 32 | -16.453 | [-19.151, -14.926] | 32/32 | 4.7e-10 | 6e-08 |
| ecoli | Truncated NG K=25 | BPM-NG tau=1 | 32 | -7.026 | [-9.351, -5.266] | 31/32 | 1.3e-06 | 3.7e-05 |
| glass | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -10.983 | [-14.916, -9.080] | 31/32 | 9.3e-10 | 6e-08 |
| glass | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -1.631 | [-3.609, -1.025] | 27/32 | 4.2e-07 | 1.3e-05 |
| glass | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -0.882 | [-1.785, -0.108] | 23/32 | 0.017 | 0.033 |
| glass | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.018 | [-0.788, +0.420] | 16/32 | 0.49 | 0.49 |
| glass | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +43.092 | [+38.638, +46.364] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +45.051 | [+40.630, +51.696] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +30.165 | [+27.412, +33.054] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +14.531 | [+11.775, +15.711] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 3.3e-05 | 0.00063 |
| glass | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +68.247 | [+63.907, +75.427] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +50.553 | [+46.501, +56.252] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +31.759 | [+28.487, +34.016] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +14.279 | [+11.936, +16.013] | 0/32 | 4.7e-10 | 6e-08 |
| glass | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 3.3e-05 | 0.00063 |
| glass | Truncated NG K=15 | BPM-NG tau=1 | 32 | -14.531 | [-21.385, -10.648] | 32/32 | 4.7e-10 | 6e-08 |
| glass | Truncated NG K=25 | BPM-NG tau=1 | 32 | -6.270 | [-14.621, -2.242] | 26/32 | 3.1e-06 | 8e-05 |
| ionosphere | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -6.311 | [-6.659, -5.172] | 32/32 | 4.7e-10 | 6e-08 |
| ionosphere | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -2.237 | [-2.493, -1.547] | 31/32 | 9.3e-10 | 6e-08 |
| ionosphere | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -1.518 | [-1.701, -1.176] | 29/32 | 1.5e-08 | 5.4e-07 |
| ionosphere | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.623 | [-0.724, -0.175] | 24/32 | 3.9e-05 | 0.00067 |
| ionosphere | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +23.508 | [+22.008, +25.113] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +21.180 | [+20.100, +22.668] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +13.891 | [+12.995, +14.359] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +6.330 | [+5.890, +6.883] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 13/32 | 0.0012 | 0.0082 |
| ionosphere | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +36.386 | [+34.632, +37.700] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +23.609 | [+22.664, +24.457] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +14.628 | [+13.482, +15.210] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +6.368 | [+5.946, +6.973] | 0/32 | 4.7e-10 | 6e-08 |
| ionosphere | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 13/32 | 0.0012 | 0.0082 |
| ionosphere | Truncated NG K=15 | BPM-NG tau=1 | 32 | -4.301 | [-5.728, -3.930] | 32/32 | 4.7e-10 | 6e-08 |
| ionosphere | Truncated NG K=25 | BPM-NG tau=1 | 32 | -1.200 | [-1.811, -0.852] | 29/32 | 1.7e-06 | 4.9e-05 |
| sonar | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -5.373 | [-5.968, -4.663] | 32/32 | 4.7e-10 | 6e-08 |
| sonar | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -2.102 | [-2.501, -1.762] | 30/32 | 3.3e-09 | 1.2e-07 |
| sonar | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -0.902 | [-1.137, -0.704] | 31/32 | 6.5e-09 | 2.4e-07 |
| sonar | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.322 | [-0.665, -0.122] | 23/32 | 0.00033 | 0.0027 |
| sonar | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +19.644 | [+18.490, +20.717] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +19.849 | [+18.351, +20.909] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +11.928 | [+11.169, +12.905] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +5.188 | [+4.766, +5.848] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0029 | 0.014 |
| sonar | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +32.409 | [+31.647, +33.978] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +21.558 | [+20.883, +23.514] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +12.268 | [+11.961, +13.356] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +5.215 | [+4.712, +5.627] | 0/32 | 4.7e-10 | 6e-08 |
| sonar | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0029 | 0.014 |
| sonar | Truncated NG K=15 | BPM-NG tau=1 | 32 | -4.879 | [-5.319, -4.358] | 32/32 | 4.7e-10 | 6e-08 |
| sonar | Truncated NG K=25 | BPM-NG tau=1 | 32 | -3.202 | [-3.565, -2.900] | 32/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -15.398 | [-16.593, -13.998] | 32/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -4.099 | [-4.736, -2.939] | 32/32 | 4.7e-10 | 6e-08 |
| statlog | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -1.612 | [-1.875, -0.998] | 30/32 | 3.3e-08 | 1.1e-06 |
| statlog | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.632 | [-0.826, -0.246] | 25/32 | 0.00011 | 0.0015 |
| statlog | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +55.568 | [+46.261, +61.065] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +52.444 | [+47.119, +57.671] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +31.840 | [+28.151, +33.194] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +11.762 | [+10.925, +12.309] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 20/32 | 5.6e-05 | 0.0009 |
| statlog | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +86.306 | [+74.682, +92.355] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +59.223 | [+48.899, +62.277] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +31.774 | [+28.068, +34.533] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +11.757 | [+10.354, +12.876] | 0/32 | 4.7e-10 | 6e-08 |
| statlog | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 20/32 | 5.6e-05 | 0.0009 |
| statlog | Truncated NG K=15 | BPM-NG tau=1 | 32 | -20.460 | [-26.098, -14.458] | 32/32 | 4.7e-10 | 6e-08 |
| statlog | Truncated NG K=25 | BPM-NG tau=1 | 32 | -10.737 | [-18.122, -3.194] | 32/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -10.519 | [-11.729, -9.732] | 32/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -3.693 | [-4.507, -2.961] | 32/32 | 4.7e-10 | 6e-08 |
| wdbc | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -1.715 | [-2.020, -1.348] | 30/32 | 2.3e-09 | 9.1e-08 |
| wdbc | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.765 | [-0.991, -0.412] | 28/32 | 2.1e-07 | 6.7e-06 |
| wdbc | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +37.477 | [+35.265, +38.690] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +33.078 | [+31.242, +36.180] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +20.545 | [+19.351, +22.010] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +8.730 | [+8.396, +9.259] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 2.8e-05 | 0.00058 |
| wdbc | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +63.236 | [+58.548, +64.445] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +37.667 | [+36.803, +39.553] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +21.725 | [+20.064, +22.806] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +8.935 | [+8.527, +9.593] | 0/32 | 4.7e-10 | 6e-08 |
| wdbc | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 2.8e-05 | 0.00058 |
| wdbc | Truncated NG K=15 | BPM-NG tau=1 | 32 | -9.329 | [-9.713, -8.331] | 32/32 | 4.7e-10 | 6e-08 |
| wdbc | Truncated NG K=25 | BPM-NG tau=1 | 32 | -3.419 | [-3.886, -3.241] | 32/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -11.496 | [-12.492, -11.060] | 32/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -3.618 | [-3.998, -3.249] | 32/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -2.000 | [-2.380, -1.556] | 32/32 | 4.7e-10 | 6e-08 |
| wine | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.604 | [-0.810, -0.324] | 27/32 | 2.3e-06 | 6.2e-05 |
| wine | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +37.791 | [+33.956, +39.132] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +32.330 | [+29.731, +35.709] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +16.798 | [+16.310, +17.990] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +6.893 | [+6.538, +7.168] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 17/32 | 0.00023 | 0.0025 |
| wine | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +63.269 | [+56.467, +66.147] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +35.780 | [+33.655, +39.731] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +17.864 | [+16.598, +18.623] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +7.288 | [+6.949, +7.657] | 0/32 | 4.7e-10 | 6e-08 |
| wine | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 17/32 | 0.00023 | 0.0025 |
| wine | Truncated NG K=15 | BPM-NG tau=1 | 32 | -7.733 | [-8.263, -6.747] | 32/32 | 4.7e-10 | 6e-08 |
| wine | Truncated NG K=25 | BPM-NG tau=1 | 32 | -1.434 | [-1.684, -1.287] | 31/32 | 9.3e-10 | 6e-08 |
| yeast | BPM-NG tau=0 | BPM-NG tau=1 | 32 | -19.225 | [-20.426, -17.226] | 32/32 | 4.7e-10 | 6e-08 |
| yeast | BPM-NG tau=0.25 | BPM-NG tau=1 | 32 | -6.177 | [-8.127, -4.260] | 28/32 | 2e-08 | 6.8e-07 |
| yeast | BPM-NG tau=0.5 | BPM-NG tau=1 | 32 | -2.817 | [-4.437, -1.680] | 26/32 | 0.0088 | 0.026 |
| yeast | BPM-NG tau=0.75 | BPM-NG tau=1 | 32 | -0.949 | [-1.783, -0.620] | 26/32 | 0.00012 | 0.0016 |
| yeast | Scaled Sub-NG tau=0 | BPM-NG tau=1 | 32 | +24.136 | [+21.549, +26.899] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +28.800 | [+26.176, +31.829] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +19.791 | [+17.914, +23.615] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +10.302 | [+8.886, +12.231] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 23/32 | 2.1e-05 | 0.00047 |
| yeast | Sub-NG tau=0 | BPM-NG tau=1 | 32 | +42.324 | [+39.348, +47.030] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.25 | BPM-NG tau=1 | 32 | +32.098 | [+28.920, +35.873] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.5 | BPM-NG tau=1 | 32 | +20.469 | [+18.580, +24.316] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=0.75 | BPM-NG tau=1 | 32 | +9.868 | [+8.979, +12.037] | 0/32 | 4.7e-10 | 6e-08 |
| yeast | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 23/32 | 2.1e-05 | 0.00047 |
| yeast | Truncated NG K=15 | BPM-NG tau=1 | 32 | -29.366 | [-32.636, -23.737] | 32/32 | 4.7e-10 | 6e-08 |
| yeast | Truncated NG K=25 | BPM-NG tau=1 | 32 | -10.840 | [-14.848, -5.394] | 32/32 | 4.7e-10 | 6e-08 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| ecoli | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +8.608 | [+7.830, +9.427] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.457 | [+9.002, +10.122] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.662 | [+2.899, +4.019] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.624 | [+0.131, +0.915] | 8/32 | 0.0028 | 0.05 |
| ecoli | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ecoli | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +14.448 | [+13.532, +15.577] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +10.035 | [+9.060, +10.550] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.658 | [+3.030, +4.060] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.666 | [+0.138, +0.857] | 10/32 | 0.0047 | 0.08 |
| ecoli | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| glass | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +6.005 | [+4.151, +6.483] | 1/32 | 8.8e-09 | 2.8e-07 |
| glass | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +7.798 | [+5.803, +8.887] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.726 | [+2.297, +4.248] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.811 | [+0.342, +1.149] | 7/32 | 0.00028 | 0.0053 |
| glass | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.41 | 1 |
| glass | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +10.370 | [+8.395, +11.105] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +8.387 | [+6.812, +9.091] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.745 | [+2.438, +4.153] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.820 | [+0.319, +1.131] | 7/32 | 0.00012 | 0.0026 |
| glass | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.41 | 1 |
| ionosphere | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +6.051 | [+5.706, +6.494] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +5.509 | [+4.888, +5.721] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +2.000 | [+1.797, +2.442] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.320 | [+0.185, +0.521] | 5/32 | 2e-05 | 0.00045 |
| ionosphere | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| ionosphere | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +8.318 | [+7.585, +8.712] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +5.300 | [+4.738, +5.641] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +1.927 | [+1.674, +2.226] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.250 | [+0.141, +0.449] | 7/32 | 0.00015 | 0.0029 |
| ionosphere | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 1/32 | 0.066 | 0.89 |
| sonar | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +4.327 | [+3.365, +4.952] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +4.935 | [+4.577, +5.660] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +2.265 | [+1.812, +2.560] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.468 | [+0.324, +0.743] | 6/32 | 2.7e-06 | 6.7e-05 |
| sonar | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.04 | 0.64 |
| sonar | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +7.057 | [+5.971, +7.595] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +5.326 | [+4.718, +5.717] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +2.104 | [+1.697, +2.478] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.453 | [+0.253, +0.747] | 6/32 | 3.5e-06 | 8.4e-05 |
| sonar | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.04 | 0.64 |
| statlog | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +11.801 | [+10.986, +12.773] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.667 | [+10.412, +12.294] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +5.002 | [+4.616, +5.376] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +1.123 | [+1.003, +1.205] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.4 | 1 |
| statlog | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +17.233 | [+16.046, +17.672] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.851 | [+11.154, +12.515] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +4.890 | [+4.411, +5.187] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +1.064 | [+0.956, +1.131] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.4 | 1 |
| wdbc | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +10.680 | [+9.964, +11.130] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.299 | [+7.921, +10.050] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.343 | [+3.002, +4.234] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.636 | [+0.437, +0.843] | 3/32 | 6.4e-08 | 2e-06 |
| wdbc | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.083 | 0.89 |
| wdbc | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +15.761 | [+14.758, +17.233] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.407 | [+8.381, +10.236] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.448 | [+2.961, +4.129] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.678 | [+0.398, +0.804] | 3/32 | 1.2e-07 | 3.4e-06 |
| wdbc | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.083 | 0.89 |
| wine | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +10.960 | [+10.540, +11.297] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.468 | [+8.874, +9.979] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.381 | [+2.933, +3.773] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.504 | [+0.335, +0.654] | 4/32 | 1.1e-06 | 3.1e-05 |
| wine | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 3/32 | 0.48 | 1 |
| wine | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +16.245 | [+15.470, +17.220] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.421 | [+8.951, +10.145] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +3.321 | [+2.916, +3.575] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.476 | [+0.321, +0.643] | 4/32 | 1.3e-06 | 3.5e-05 |
| wine | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 3/32 | 0.48 | 1 |
| yeast | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +2.510 | [+1.714, +2.911] | 1/32 | 7.9e-08 | 2.4e-06 |
| yeast | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +4.398 | [+4.174, +4.494] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +2.008 | [+1.798, +2.159] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.394 | [+0.239, +0.500] | 5/32 | 1.5e-06 | 3.9e-05 |
| yeast | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.063 | 0.89 |
| yeast | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +5.296 | [+4.998, +5.791] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +4.494 | [+4.368, +4.639] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +1.942 | [+1.781, +2.124] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.387 | [+0.205, +0.469] | 5/32 | 1.6e-05 | 0.00037 |
| yeast | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.063 | 0.89 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| ecoli | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +102.996 | [+97.075, +111.871] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +89.398 | [+83.578, +92.627] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +59.332 | [+55.050, +67.583] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +39.270 | [+32.510, +47.285] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 27/32 | 4.8e-06 | 7.7e-05 |
| ecoli | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +154.015 | [+149.946, +164.171] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +94.783 | [+90.903, +97.849] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +61.925 | [+56.816, +68.205] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +40.847 | [+33.114, +47.532] | 0/32 | 4.7e-10 | 3.7e-08 |
| ecoli | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 27/32 | 4.8e-06 | 7.7e-05 |
| glass | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +60.469 | [+54.040, +68.466] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +47.121 | [+42.491, +56.717] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +30.829 | [+29.301, +33.171] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +14.095 | [+11.947, +15.133] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 3.3e-05 | 0.00033 |
| glass | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +93.626 | [+83.113, +99.887] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +52.623 | [+49.695, +61.117] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +33.664 | [+29.962, +34.697] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +14.140 | [+12.549, +15.779] | 0/32 | 4.7e-10 | 3.7e-08 |
| glass | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 3.3e-05 | 0.00033 |
| ionosphere | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +31.669 | [+30.420, +32.612] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +23.946 | [+22.835, +24.532] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +15.095 | [+14.454, +15.758] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +6.936 | [+6.286, +7.345] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 13/32 | 0.0012 | 0.0047 |
| ionosphere | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +45.099 | [+43.692, +46.971] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +26.130 | [+25.097, +26.997] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +15.902 | [+15.277, +16.582] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +7.045 | [+6.621, +7.453] | 0/32 | 4.7e-10 | 3.7e-08 |
| ionosphere | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 13/32 | 0.0012 | 0.0047 |
| sonar | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +26.671 | [+25.420, +28.368] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +22.376 | [+20.908, +23.429] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +12.776 | [+12.284, +14.008] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +5.484 | [+5.246, +6.360] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0029 | 0.0058 |
| sonar | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +40.052 | [+38.930, +41.825] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +24.534 | [+23.395, +25.874] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +13.311 | [+12.732, +14.327] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +5.497 | [+5.182, +5.954] | 0/32 | 4.7e-10 | 3.7e-08 |
| sonar | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0029 | 0.0058 |
| statlog | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +85.066 | [+76.744, +89.096] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +57.330 | [+51.726, +65.591] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +33.350 | [+28.928, +35.880] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +12.410 | [+11.161, +13.259] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 20/32 | 5.6e-05 | 0.00045 |
| statlog | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +120.841 | [+111.358, +127.532] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +65.589 | [+55.065, +71.299] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +34.559 | [+30.008, +36.854] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +12.269 | [+11.230, +13.316] | 0/32 | 4.7e-10 | 3.7e-08 |
| statlog | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 20/32 | 5.6e-05 | 0.00045 |
| wdbc | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +52.653 | [+49.692, +57.669] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +37.923 | [+35.928, +42.073] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +22.163 | [+21.369, +24.200] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +9.693 | [+8.751, +9.994] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 2.8e-05 | 0.00033 |
| wdbc | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +81.263 | [+75.271, +86.974] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +43.485 | [+41.005, +46.330] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +23.865 | [+22.585, +24.885] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +9.621 | [+9.178, +10.102] | 0/32 | 4.7e-10 | 3.7e-08 |
| wdbc | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 22/32 | 2.8e-05 | 0.00033 |
| wine | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +55.054 | [+50.532, +58.030] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +38.705 | [+34.270, +41.068] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +19.048 | [+18.264, +20.818] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +7.549 | [+7.085, +7.915] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 17/32 | 0.00023 | 0.0014 |
| wine | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +82.778 | [+80.264, +88.909] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +41.880 | [+39.684, +45.500] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +20.170 | [+18.849, +21.077] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +7.914 | [+7.536, +8.310] | 0/32 | 4.7e-10 | 3.7e-08 |
| wine | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, +0.000] | 17/32 | 0.00023 | 0.0014 |
| yeast | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +55.498 | [+52.284, +57.527] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +40.967 | [+37.283, +45.216] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +25.940 | [+21.810, +28.902] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +13.356 | [+10.481, +17.738] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 23/32 | 2.1e-05 | 0.00029 |
| yeast | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +78.973 | [+75.450, +80.814] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +44.407 | [+41.513, +49.025] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +26.984 | [+22.540, +29.586] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +13.576 | [+10.125, +17.584] | 0/32 | 4.7e-10 | 3.7e-08 |
| yeast | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 23/32 | 2.1e-05 | 0.00029 |
