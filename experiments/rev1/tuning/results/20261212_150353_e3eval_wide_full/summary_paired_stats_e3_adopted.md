# Paired intervals and tests: tuning 20261211_204658_e3eval_full, 20261212_133646_e3eval_add_full, 20261212_150353_e3eval_wide_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.  Adopted runs: experiments/rev1/tuning/results/20261212_150353_e3eval_wide_full/adopted.json.

## J8 vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | BPM-NG tau=0.1 | Exact NG | 32 | +1.103 | [+1.034, +1.188] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | BPM-NG tau=0.25 | Exact NG | 32 | +0.527 | [+0.502, +0.627] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | IPW-ODKM | Exact NG | 32 | +2.323 | [+2.193, +2.465] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +9.982 | [+9.516, +10.270] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +7.560 | [+7.433, +7.786] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Truncated NG K=15 | Exact NG | 32 | +0.900 | [+0.820, +0.962] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Truncated NG K=49 | Exact NG | 32 | -0.005 | [-0.018, +0.008] | 17/32 | 0.52 | 1 |
| birch2 | BPM-NG tau=0.1 | Exact NG | 32 | +2.636 | [+2.418, +2.968] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | BPM-NG tau=0.25 | Exact NG | 32 | +0.756 | [+0.560, +1.006] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | IPW-ODKM | Exact NG | 32 | +9.536 | [+9.063, +10.349] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +45.730 | [+44.211, +47.009] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +42.914 | [+41.854, +44.665] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | Truncated NG K=15 | Exact NG | 32 | +11.778 | [+11.080, +12.125] | 0/32 | 4.7e-10 | 2.3e-08 |
| birch2 | Truncated NG K=49 | Exact NG | 32 | +0.013 | [-0.064, +0.151] | 16/32 | 0.54 | 1 |
| digits70k | BPM-NG tau=0.1 | Exact NG | 32 | +3.207 | [+3.164, +3.270] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | BPM-NG tau=0.25 | Exact NG | 32 | +1.604 | [+1.574, +1.622] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | IPW-ODKM | Exact NG | 32 | +6.901 | [+6.850, +7.013] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +6.074 | [+5.998, +6.139] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +2.712 | [+2.667, +2.761] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Truncated NG K=15 | Exact NG | 32 | +0.658 | [+0.624, +0.668] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Truncated NG K=49 | Exact NG | 32 | +0.043 | [+0.001, +0.056] | 10/32 | 0.0029 | 0.018 |
| fashion70k | BPM-NG tau=0.1 | Exact NG | 32 | +3.503 | [+3.454, +3.590] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | BPM-NG tau=0.25 | Exact NG | 32 | +1.854 | [+1.796, +1.892] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | IPW-ODKM | Exact NG | 32 | +7.397 | [+7.306, +7.467] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +7.047 | [+6.946, +7.121] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +2.859 | [+2.761, +2.919] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Truncated NG K=15 | Exact NG | 32 | +1.209 | [+1.170, +1.233] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Truncated NG K=49 | Exact NG | 32 | +0.004 | [-0.002, +0.021] | 13/32 | 0.3 | 1 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG | 32 | +4.474 | [+4.367, +4.551] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG | 32 | +2.188 | [+2.137, +2.237] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Exact NG lambda_eff | Exact NG | 32 | +0.107 | [-0.003, +0.223] | 11/32 | 0.052 | 0.26 |
| synthetic-large | IPW-ODKM | Exact NG | 32 | +10.377 | [+10.206, +10.419] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +0.496 | [+0.400, +0.642] | 2/32 | 6.5e-09 | 7.8e-08 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG | 32 | -0.723 | [-0.787, -0.690] | 32/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Truncated NG K=15 | Exact NG | 32 | +1.658 | [+1.633, +1.723] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Truncated NG K=49 | Exact NG | 32 | +0.142 | [+0.103, +0.162] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | BPM-NG tau=0.1 | Exact NG | 32 | +1.115 | [+0.770, +1.399] | 4/32 | 1.1e-06 | 7.7e-06 |
| worms_2 | BPM-NG tau=0.25 | Exact NG | 32 | +0.622 | [+0.313, +0.782] | 3/32 | 4.2e-07 | 3.8e-06 |
| worms_2 | IPW-ODKM | Exact NG | 32 | +3.863 | [+3.228, +4.148] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +20.785 | [+19.935, +21.557] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +10.044 | [+8.942, +10.917] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | Truncated NG K=15 | Exact NG | 32 | +1.621 | [+0.948, +1.989] | 3/32 | 3.5e-07 | 3.5e-06 |
| worms_2 | Truncated NG K=49 | Exact NG | 32 | +0.001 | [-0.033, +0.033] | 15/32 | 0.83 | 1 |
| worms_64 | BPM-NG tau=0.1 | Exact NG | 32 | +0.275 | [+0.260, +0.289] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | BPM-NG tau=0.25 | Exact NG | 32 | +0.153 | [+0.130, +0.167] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | IPW-ODKM | Exact NG | 32 | +0.588 | [+0.573, +0.613] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +0.232 | [+0.209, +0.245] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +0.074 | [+0.054, +0.101] | 3/32 | 1.4e-07 | 1.6e-06 |
| worms_64 | Truncated NG K=15 | Exact NG | 32 | +0.742 | [+0.719, +0.772] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | Truncated NG K=49 | Exact NG | 32 | +0.014 | [+0.012, +0.021] | 4/32 | 6.9e-07 | 5.5e-06 |

## qe vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | BPM-NG tau=0.1 | Exact NG | 32 | -22.208 | [-23.355, -21.850] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | BPM-NG tau=0.25 | Exact NG | 32 | -14.959 | [-15.753, -14.090] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | IPW-ODKM | Exact NG | 32 | -27.269 | [-28.148, -26.406] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | -27.336 | [-27.911, -26.479] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | -20.159 | [-21.691, -19.426] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Truncated NG K=15 | Exact NG | 32 | -17.665 | [-18.204, -16.803] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch1 | Truncated NG K=49 | Exact NG | 32 | +0.202 | [-0.084, +0.486] | 12/32 | 0.084 | 0.75 |
| birch2 | BPM-NG tau=0.1 | Exact NG | 32 | -20.720 | [-22.286, -19.259] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch2 | BPM-NG tau=0.25 | Exact NG | 32 | -8.633 | [-10.498, -6.735] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch2 | IPW-ODKM | Exact NG | 32 | -33.194 | [-34.534, -31.217] | 32/32 | 4.7e-10 | 2.3e-08 |
| birch2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | -3.288 | [-5.125, +0.360] | 20/32 | 0.19 | 0.79 |
| birch2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +8.424 | [+5.257, +13.150] | 4/32 | 2.3e-06 | 3.2e-05 |
| birch2 | Truncated NG K=15 | Exact NG | 32 | +1.779 | [-1.405, +3.154] | 15/32 | 0.41 | 0.82 |
| birch2 | Truncated NG K=49 | Exact NG | 32 | -0.475 | [-1.809, +0.233] | 20/32 | 0.098 | 0.79 |
| digits70k | BPM-NG tau=0.1 | Exact NG | 32 | -1.133 | [-1.230, -1.034] | 32/32 | 4.7e-10 | 2.3e-08 |
| digits70k | BPM-NG tau=0.25 | Exact NG | 32 | -1.259 | [-1.351, -1.202] | 32/32 | 4.7e-10 | 2.3e-08 |
| digits70k | IPW-ODKM | Exact NG | 32 | +0.814 | [+0.749, +0.999] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +16.798 | [+16.682, +16.955] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +10.352 | [+10.232, +10.438] | 0/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Truncated NG K=15 | Exact NG | 32 | -1.821 | [-1.922, -1.772] | 32/32 | 4.7e-10 | 2.3e-08 |
| digits70k | Truncated NG K=49 | Exact NG | 32 | -0.038 | [-0.089, +0.009] | 20/32 | 0.041 | 0.41 |
| fashion70k | BPM-NG tau=0.1 | Exact NG | 32 | -0.749 | [-0.898, -0.676] | 32/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | BPM-NG tau=0.25 | Exact NG | 32 | -1.046 | [-1.124, -0.965] | 32/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | IPW-ODKM | Exact NG | 32 | +1.009 | [+0.883, +1.183] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +17.710 | [+17.575, +17.991] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +10.729 | [+10.575, +10.843] | 0/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Truncated NG K=15 | Exact NG | 32 | -1.537 | [-1.592, -1.500] | 32/32 | 4.7e-10 | 2.3e-08 |
| fashion70k | Truncated NG K=49 | Exact NG | 32 | +0.026 | [-0.031, +0.095] | 14/32 | 0.14 | 0.79 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG | 32 | -1.707 | [-1.876, -1.504] | 32/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG | 32 | -1.959 | [-2.090, -1.650] | 32/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Exact NG lambda_eff | Exact NG | 32 | +1.300 | [+1.117, +1.514] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | IPW-ODKM | Exact NG | 32 | +0.208 | [+0.154, +0.447] | 8/32 | 0.005 | 0.055 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +1.723 | [+1.485, +1.883] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +0.803 | [+0.563, +0.986] | 0/32 | 4.7e-10 | 2.3e-08 |
| synthetic-large | Truncated NG K=15 | Exact NG | 32 | -0.152 | [-0.393, -0.042] | 22/32 | 0.0029 | 0.035 |
| synthetic-large | Truncated NG K=49 | Exact NG | 32 | +0.136 | [+0.079, +0.232] | 7/32 | 4.9e-05 | 0.00064 |
| worms_2 | BPM-NG tau=0.1 | Exact NG | 32 | -19.772 | [-23.093, -16.755] | 32/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | BPM-NG tau=0.25 | Exact NG | 32 | -13.948 | [-16.729, -12.188] | 32/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | IPW-ODKM | Exact NG | 32 | -17.078 | [-22.584, -14.341] | 32/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +34.406 | [+26.849, +38.021] | 1/32 | 2.3e-09 | 4e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +52.109 | [+46.711, +56.699] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_2 | Truncated NG K=15 | Exact NG | 32 | +1.535 | [-2.092, +5.149] | 13/32 | 0.22 | 0.79 |
| worms_2 | Truncated NG K=49 | Exact NG | 32 | +0.043 | [-0.643, +1.020] | 15/32 | 0.85 | 0.85 |
| worms_64 | BPM-NG tau=0.1 | Exact NG | 32 | -0.197 | [-0.240, -0.160] | 30/32 | 2.3e-09 | 4e-08 |
| worms_64 | BPM-NG tau=0.25 | Exact NG | 32 | -0.230 | [-0.272, -0.127] | 30/32 | 4.7e-09 | 7e-08 |
| worms_64 | IPW-ODKM | Exact NG | 32 | -0.246 | [-0.272, -0.178] | 31/32 | 9.3e-10 | 2.3e-08 |
| worms_64 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +0.649 | [+0.540, +0.706] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +0.547 | [+0.481, +0.684] | 0/32 | 4.7e-10 | 2.3e-08 |
| worms_64 | Truncated NG K=15 | Exact NG | 32 | -0.040 | [-0.080, +0.016] | 19/32 | 0.11 | 0.79 |
| worms_64 | Truncated NG K=49 | Exact NG | 32 | -0.010 | [-0.030, +0.010] | 18/32 | 0.13 | 0.79 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +8.654 | [+8.429, +9.074] | 0/32 | 4.7e-10 | 6.5e-09 |
| birch1 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +6.973 | [+6.813, +7.130] | 0/32 | 4.7e-10 | 6.5e-09 |
| birch2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +41.830 | [+40.193, +43.407] | 0/32 | 4.7e-10 | 6.5e-09 |
| birch2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +42.143 | [+40.584, +43.308] | 0/32 | 4.7e-10 | 6.5e-09 |
| digits70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +2.759 | [+2.681, +2.832] | 0/32 | 4.7e-10 | 6.5e-09 |
| digits70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +1.105 | [+1.039, +1.170] | 0/32 | 4.7e-10 | 6.5e-09 |
| fashion70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +3.392 | [+3.317, +3.492] | 0/32 | 4.7e-10 | 6.5e-09 |
| fashion70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.948 | [+0.915, +1.078] | 0/32 | 4.7e-10 | 6.5e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -3.901 | [-3.960, -3.672] | 32/32 | 4.7e-10 | 6.5e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -2.865 | [-2.931, -2.787] | 32/32 | 4.7e-10 | 6.5e-09 |
| worms_2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +19.244 | [+17.777, +20.421] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.634 | [+8.005, +10.737] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_64 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -0.045 | [-0.068, -0.022] | 25/32 | 0.00071 | 0.00071 |
| worms_64 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -0.072 | [-0.090, -0.044] | 25/32 | 1.3e-05 | 2.5e-05 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -6.487 | [-7.249, -5.603] | 30/32 | 1.2e-08 | 1.2e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -7.272 | [-7.992, -5.898] | 31/32 | 9.3e-10 | 6.5e-09 |
| birch2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +22.260 | [+20.128, +26.593] | 0/32 | 4.7e-10 | 6.5e-09 |
| birch2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +18.109 | [+15.801, +22.572] | 0/32 | 4.7e-10 | 6.5e-09 |
| digits70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +18.181 | [+17.960, +18.278] | 0/32 | 4.7e-10 | 6.5e-09 |
| digits70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.733 | [+11.567, +11.833] | 0/32 | 4.7e-10 | 6.5e-09 |
| fashion70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +18.519 | [+18.395, +19.026] | 0/32 | 4.7e-10 | 6.5e-09 |
| fashion70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.922 | [+11.759, +11.991] | 0/32 | 4.7e-10 | 6.5e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +3.474 | [+3.212, +3.717] | 0/32 | 4.7e-10 | 6.5e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +2.806 | [+2.566, +2.973] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +65.681 | [+55.699, +75.698] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +77.830 | [+73.408, +84.484] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_64 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +0.836 | [+0.768, +0.915] | 0/32 | 4.7e-10 | 6.5e-09 |
| worms_64 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.773 | [+0.723, +0.863] | 0/32 | 4.7e-10 | 6.5e-09 |
