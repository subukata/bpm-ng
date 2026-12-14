# Paired intervals and tests: long_horizon 20261211_182854_e10_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.

## J8 vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| long-C2048-d32 [box, constant] | BPM-NG tau=0 | Exact NG | 8 | +4.907 | [+2.936, +6.219] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, constant] | BPM-NG tau=0.1 | Exact NG | 8 | +2.480 | [+0.290, +4.314] | 1/8 | 0.023 | 0.49 |
| long-C2048-d32 [box, constant] | BPM-NG tau=0.25 | Exact NG | 8 | +1.452 | [-0.073, +2.257] | 2/8 | 0.11 | 0.55 |
| long-C2048-d32 [box, constant] | Exact NG lambda_eff | Exact NG | 8 | -20.227 | [-21.802, -17.342] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -20.554 | [-22.085, -19.027] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, constant] | Sub-NG tau=0.25 | Exact NG | 8 | -11.808 | [-14.543, -9.133] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, constant] | Truncated NG K=49 | Exact NG | 8 | +1.703 | [+0.790, +2.073] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0 | Exact NG | 8 | +8.023 | [+7.369, +10.691] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | +2.542 | [+1.593, +3.910] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | +2.718 | [+1.394, +3.472] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | Exact NG lambda_eff | Exact NG | 8 | -22.558 | [-23.996, -21.558] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -23.469 | [-24.699, -22.425] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | -15.092 | [-15.778, -13.101] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | Truncated NG K=49 | Exact NG | 8 | +3.247 | [+2.094, +3.876] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0 | Exact NG | 8 | +10.199 | [+9.335, +13.342] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | +3.471 | [+1.013, +4.581] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | +2.668 | [+2.026, +3.211] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Exact NG lambda_eff | Exact NG | 8 | -21.999 | [-23.297, -20.665] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -21.829 | [-22.361, -20.386] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | -14.009 | [-15.727, -12.766] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Truncated NG K=49 | Exact NG | 8 | +2.822 | [+2.044, +4.105] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0 | Exact NG | 8 | +1.646 | [+1.493, +1.750] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0.1 | Exact NG | 8 | +0.336 | [+0.265, +0.412] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0.25 | Exact NG | 8 | +0.040 | [+0.010, +0.130] | 1/8 | 0.055 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Exact NG lambda_eff | Exact NG | 8 | -1.073 | [-1.151, -0.993] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -1.834 | [-1.945, -1.698] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Sub-NG tau=0.25 | Exact NG | 8 | -1.709 | [-1.801, -1.597] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Truncated NG K=49 | Exact NG | 8 | +0.064 | [+0.060, +0.072] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0 | Exact NG | 8 | +1.965 | [+1.865, +2.148] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | +0.347 | [+0.294, +0.437] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | +0.025 | [-0.001, +0.089] | 2/8 | 0.15 | 0.59 |
| long-C2048-d32 [kmeans++, geometric] | Exact NG lambda_eff | Exact NG | 8 | +0.985 | [+0.865, +1.040] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +0.073 | [+0.018, +0.128] | 1/8 | 0.2 | 0.59 |
| long-C2048-d32 [kmeans++, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | +0.310 | [+0.262, +0.368] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Truncated NG K=49 | Exact NG | 8 | +0.290 | [+0.233, +0.313] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0 | Exact NG | 8 | +1.758 | [+1.614, +1.940] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | +0.314 | [+0.237, +0.366] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | +0.102 | [-0.044, +0.199] | 3/8 | 0.2 | 0.59 |
| long-C2048-d32 [kmeans++, inverse] | Exact NG lambda_eff | Exact NG | 8 | +0.473 | [+0.447, +0.590] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -0.356 | [-0.414, -0.282] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | -0.085 | [-0.177, +0.036] | 6/8 | 0.078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Truncated NG K=49 | Exact NG | 8 | +0.199 | [+0.188, +0.226] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0 | Exact NG | 8 | +1.685 | [+1.493, +1.828] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0.1 | Exact NG | 8 | +0.323 | [+0.236, +0.411] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0.25 | Exact NG | 8 | +0.069 | [+0.008, +0.145] | 1/8 | 0.023 | 0.49 |
| long-C2048-d32 [pool, constant] | Exact NG lambda_eff | Exact NG | 8 | -0.625 | [-0.679, -0.524] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -1.357 | [-1.473, -1.311] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Sub-NG tau=0.25 | Exact NG | 8 | -1.212 | [-1.343, -1.147] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Truncated NG K=49 | Exact NG | 8 | +0.079 | [+0.064, +0.083] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0 | Exact NG | 8 | +2.002 | [+1.868, +2.094] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | +0.266 | [+0.149, +0.342] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | +0.068 | [+0.005, +0.146] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Exact NG lambda_eff | Exact NG | 8 | +1.125 | [+1.096, +1.210] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +0.229 | [+0.194, +0.287] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | +0.482 | [+0.416, +0.587] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Truncated NG K=49 | Exact NG | 8 | +0.263 | [+0.200, +0.326] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0 | Exact NG | 8 | +1.781 | [+1.688, +1.899] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | +0.269 | [+0.184, +0.361] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | +0.010 | [-0.027, +0.072] | 4/8 | 0.55 | 0.59 |
| long-C2048-d32 [pool, inverse] | Exact NG lambda_eff | Exact NG | 8 | +0.773 | [+0.643, +0.861] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | -0.103 | [-0.176, -0.090] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | +0.146 | [+0.073, +0.223] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Truncated NG K=49 | Exact NG | 8 | +0.189 | [+0.167, +0.211] | 0/8 | 0.0078 | 0.49 |

## qe vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| long-C2048-d32 [box, constant] | BPM-NG tau=0 | Exact NG | 8 | +9.207 | [-1.392, +14.577] | 2/8 | 0.15 | 1 |
| long-C2048-d32 [box, constant] | BPM-NG tau=0.1 | Exact NG | 8 | +5.421 | [-5.497, +18.628] | 3/8 | 0.31 | 1 |
| long-C2048-d32 [box, constant] | BPM-NG tau=0.25 | Exact NG | 8 | +3.906 | [-4.287, +9.031] | 3/8 | 0.55 | 1 |
| long-C2048-d32 [box, constant] | Exact NG lambda_eff | Exact NG | 8 | +12.077 | [-4.881, +22.782] | 2/8 | 0.15 | 1 |
| long-C2048-d32 [box, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +7.584 | [-8.217, +11.358] | 3/8 | 0.38 | 1 |
| long-C2048-d32 [box, constant] | Sub-NG tau=0.25 | Exact NG | 8 | +24.732 | [+4.144, +46.940] | 1/8 | 0.023 | 0.49 |
| long-C2048-d32 [box, constant] | Truncated NG K=49 | Exact NG | 8 | +5.309 | [+1.371, +11.552] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0 | Exact NG | 8 | +12.601 | [-0.146, +22.930] | 2/8 | 0.039 | 0.49 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | +0.663 | [-5.573, +7.499] | 4/8 | 0.95 | 1 |
| long-C2048-d32 [box, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | +1.853 | [+0.958, +11.722] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, geometric] | Exact NG lambda_eff | Exact NG | 8 | +11.256 | [+8.819, +14.478] | 1/8 | 0.016 | 0.49 |
| long-C2048-d32 [box, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +7.808 | [+7.216, +12.510] | 1/8 | 0.016 | 0.49 |
| long-C2048-d32 [box, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | +29.273 | [+16.127, +38.451] | 1/8 | 0.016 | 0.49 |
| long-C2048-d32 [box, geometric] | Truncated NG K=49 | Exact NG | 8 | +6.895 | [+2.493, +16.615] | 1/8 | 0.016 | 0.49 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0 | Exact NG | 8 | +25.302 | [+15.991, +25.820] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | +4.322 | [-4.513, +10.916] | 3/8 | 0.2 | 1 |
| long-C2048-d32 [box, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | +4.614 | [-6.823, +14.097] | 3/8 | 0.31 | 1 |
| long-C2048-d32 [box, inverse] | Exact NG lambda_eff | Exact NG | 8 | +8.178 | [+0.821, +12.488] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +10.907 | [-2.787, +17.531] | 3/8 | 0.11 | 0.98 |
| long-C2048-d32 [box, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | +27.995 | [+14.295, +41.102] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [box, inverse] | Truncated NG K=49 | Exact NG | 8 | +10.456 | [+5.938, +15.051] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0 | Exact NG | 8 | -3.076 | [-3.227, -2.779] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0.1 | Exact NG | 8 | -1.632 | [-2.093, -1.367] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | BPM-NG tau=0.25 | Exact NG | 8 | -1.098 | [-1.229, -0.997] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Exact NG lambda_eff | Exact NG | 8 | +4.634 | [+4.462, +5.130] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +1.942 | [+1.536, +2.035] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Sub-NG tau=0.25 | Exact NG | 8 | +1.960 | [+1.378, +2.061] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, constant] | Truncated NG K=49 | Exact NG | 8 | +0.084 | [+0.067, +0.126] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0 | Exact NG | 8 | -3.517 | [-3.922, -3.112] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | -2.204 | [-2.508, -1.908] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | -1.391 | [-1.467, -1.332] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Exact NG lambda_eff | Exact NG | 8 | +6.475 | [+6.080, +6.916] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +3.124 | [+3.037, +3.305] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | +4.314 | [+4.168, +4.589] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, geometric] | Truncated NG K=49 | Exact NG | 8 | +0.360 | [+0.130, +0.848] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0 | Exact NG | 8 | -3.256 | [-3.758, -2.976] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | -2.050 | [-2.397, -1.741] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | -1.155 | [-1.419, -0.964] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Exact NG lambda_eff | Exact NG | 8 | +6.053 | [+5.850, +6.261] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +2.900 | [+2.641, +2.991] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | +4.026 | [+3.764, +4.352] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [kmeans++, inverse] | Truncated NG K=49 | Exact NG | 8 | +0.330 | [+0.159, +0.458] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0 | Exact NG | 8 | -2.770 | [-3.478, -2.487] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0.1 | Exact NG | 8 | -1.588 | [-1.900, -1.272] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | BPM-NG tau=0.25 | Exact NG | 8 | -0.818 | [-1.150, -0.529] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Exact NG lambda_eff | Exact NG | 8 | +5.267 | [+4.956, +5.553] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +2.414 | [+2.103, +2.694] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Sub-NG tau=0.25 | Exact NG | 8 | +2.657 | [+2.469, +2.792] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, constant] | Truncated NG K=49 | Exact NG | 8 | +0.125 | [+0.065, +0.175] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0 | Exact NG | 8 | -3.492 | [-3.969, -3.080] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0.1 | Exact NG | 8 | -2.310 | [-2.653, -2.056] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | BPM-NG tau=0.25 | Exact NG | 8 | -1.252 | [-1.565, -0.915] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Exact NG lambda_eff | Exact NG | 8 | +6.514 | [+6.307, +6.580] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +3.185 | [+3.033, +3.436] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Sub-NG tau=0.25 | Exact NG | 8 | +4.352 | [+4.271, +4.540] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, geometric] | Truncated NG K=49 | Exact NG | 8 | +0.316 | [+0.166, +0.494] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0 | Exact NG | 8 | -3.309 | [-3.660, -3.079] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0.1 | Exact NG | 8 | -1.838 | [-2.057, -1.586] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | BPM-NG tau=0.25 | Exact NG | 8 | -1.144 | [-1.495, -0.776] | 8/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Exact NG lambda_eff | Exact NG | 8 | +6.386 | [+5.909, +6.569] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Scaled Sub-NG tau=0.25 | Exact NG | 8 | +3.082 | [+2.977, +3.330] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Sub-NG tau=0.25 | Exact NG | 8 | +4.306 | [+3.944, +4.813] | 0/8 | 0.0078 | 0.49 |
| long-C2048-d32 [pool, inverse] | Truncated NG K=49 | Exact NG | 8 | +0.372 | [+0.247, +0.403] | 0/8 | 0.0078 | 0.49 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| long-C2048-d32 [box, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -21.357 | [-23.400, -19.628] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [box, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -12.510 | [-15.792, -10.381] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [box, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -25.519 | [-26.634, -24.188] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [box, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -16.790 | [-18.604, -15.921] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [box, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -23.842 | [-24.195, -22.993] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [box, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -16.355 | [-18.133, -14.663] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -1.835 | [-1.980, -1.771] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -1.768 | [-1.928, -1.634] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +0.045 | [-0.038, +0.107] | 2/8 | 0.38 | 0.38 |
| long-C2048-d32 [kmeans++, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +0.293 | [+0.244, +0.352] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -0.379 | [-0.613, -0.329] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -0.123 | [-0.210, -0.055] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -1.475 | [-1.494, -1.408] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -1.319 | [-1.415, -1.198] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +0.193 | [+0.108, +0.216] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +0.405 | [+0.346, +0.576] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | -0.146 | [-0.226, -0.040] | 8/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +0.157 | [+0.045, +0.238] | 1/8 | 0.016 | 0.14 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| long-C2048-d32 [box, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +1.442 | [-4.105, +7.575] | 3/8 | 0.64 | 0.64 |
| long-C2048-d32 [box, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +29.339 | [+2.108, +39.375] | 1/8 | 0.039 | 0.16 |
| long-C2048-d32 [box, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +5.528 | [-4.585, +11.443] | 3/8 | 0.25 | 0.5 |
| long-C2048-d32 [box, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +21.877 | [+3.943, +38.295] | 1/8 | 0.023 | 0.14 |
| long-C2048-d32 [box, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +2.858 | [+1.217, +8.388] | 1/8 | 0.055 | 0.16 |
| long-C2048-d32 [box, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +21.335 | [+13.422, +32.199] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +3.070 | [+2.528, +3.323] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +2.947 | [+2.640, +3.379] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +4.603 | [+4.464, +4.830] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +5.787 | [+5.609, +6.001] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +4.038 | [+3.852, +4.357] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [kmeans++, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +5.242 | [+5.027, +5.567] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, constant] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +3.153 | [+3.009, +3.563] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, constant] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +3.537 | [+3.292, +3.704] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, geometric] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +4.683 | [+4.260, +4.892] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, geometric] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +5.822 | [+5.323, +6.328] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, inverse] | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +4.303 | [+3.971, +4.742] | 0/8 | 0.0078 | 0.14 |
| long-C2048-d32 [pool, inverse] | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 8 | +5.635 | [+5.149, +5.955] | 0/8 | 0.0078 | 0.14 |
