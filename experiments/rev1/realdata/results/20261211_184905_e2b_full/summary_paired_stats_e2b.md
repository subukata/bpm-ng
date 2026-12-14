# Paired intervals and tests: realdata 20261211_184905_e2b_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.

## J8 vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | BPM-NG tau=0 | Exact NG | 32 | +2.123 | [+1.932, +2.231] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.05 | Exact NG | 32 | +1.069 | [+1.008, +1.105] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.1 | Exact NG | 32 | +0.656 | [+0.625, +0.723] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.25 | Exact NG | 32 | +0.345 | [+0.272, +0.380] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.5 | Exact NG | 32 | +0.137 | [+0.115, +0.157] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| birch1 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +29.641 | [+29.136, +30.249] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +9.999 | [+9.840, +10.704] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Sub-NG tau=0.1 | Exact NG | 32 | +29.848 | [+29.349, +30.409] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Sub-NG tau=0.25 | Exact NG | 32 | +9.657 | [+9.357, +9.972] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Truncated NG K=15 | Exact NG | 32 | +1.446 | [+1.350, +1.574] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Truncated NG K=25 | Exact NG | 32 | +0.147 | [+0.094, +0.195] | 2/32 | 2.3e-09 | 6.3e-08 |
| birch1 | Truncated NG K=49 | Exact NG | 32 | +0.001 | [-0.001, +0.005] | 14/32 | 0.065 | 0.91 |
| birch1 | Truncated NG K=73 | Exact NG | 32 | +0.000 | [-0.000, +0.001] | 12/32 | 0.18 | 1 |
| birch2 | BPM-NG tau=0 | Exact NG | 32 | +0.633 | [+0.387, +0.883] | 4/32 | 5.1e-08 | 1.3e-06 |
| birch2 | BPM-NG tau=0.05 | Exact NG | 32 | +0.299 | [+0.120, +0.442] | 7/32 | 0.00043 | 0.0091 |
| birch2 | BPM-NG tau=0.1 | Exact NG | 32 | +0.141 | [+0.073, +0.354] | 7/32 | 1.3e-05 | 0.00029 |
| birch2 | BPM-NG tau=0.25 | Exact NG | 32 | +0.173 | [+0.097, +0.222] | 6/32 | 9.9e-06 | 0.00024 |
| birch2 | BPM-NG tau=0.5 | Exact NG | 32 | +0.026 | [+0.009, +0.057] | 8/32 | 0.00033 | 0.0074 |
| birch2 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| birch2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +128.823 | [+127.125, +131.059] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +36.657 | [+35.249, +37.941] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Sub-NG tau=0.1 | Exact NG | 32 | +138.904 | [+136.798, +140.085] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Sub-NG tau=0.25 | Exact NG | 32 | +42.563 | [+41.789, +43.820] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=15 | Exact NG | 32 | +17.041 | [+16.466, +17.777] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=25 | Exact NG | 32 | +4.259 | [+4.143, +4.364] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=49 | Exact NG | 32 | +0.030 | [+0.027, +0.034] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=73 | Exact NG | 32 | -0.001 | [-0.002, -0.001] | 24/32 | 0.0026 | 0.051 |
| digits70k | BPM-NG tau=0 | Exact NG | 32 | +6.234 | [+6.102, +6.316] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.05 | Exact NG | 32 | +2.915 | [+2.848, +2.950] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.1 | Exact NG | 32 | +1.945 | [+1.918, +1.991] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.25 | Exact NG | 32 | +0.935 | [+0.899, +0.962] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.5 | Exact NG | 32 | +0.361 | [+0.342, +0.381] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +4.832 | [+4.749, +4.902] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +1.657 | [+1.615, +1.741] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Sub-NG tau=0.1 | Exact NG | 32 | +5.656 | [+5.567, +5.732] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Sub-NG tau=0.25 | Exact NG | 32 | +2.488 | [+2.463, +2.548] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=15 | Exact NG | 32 | +0.969 | [+0.953, +0.987] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=25 | Exact NG | 32 | +0.250 | [+0.242, +0.256] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=49 | Exact NG | 32 | +0.014 | [+0.013, +0.015] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=73 | Exact NG | 32 | +0.001 | [-0.000, +0.002] | 12/32 | 0.098 | 1 |
| fashion70k | BPM-NG tau=0 | Exact NG | 32 | +6.522 | [+6.423, +6.586] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.05 | Exact NG | 32 | +2.804 | [+2.747, +2.841] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.1 | Exact NG | 32 | +1.763 | [+1.719, +1.777] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.25 | Exact NG | 32 | +0.797 | [+0.782, +0.840] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.5 | Exact NG | 32 | +0.292 | [+0.281, +0.318] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| fashion70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +5.259 | [+5.096, +5.353] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +1.409 | [+1.327, +1.473] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Sub-NG tau=0.1 | Exact NG | 32 | +5.710 | [+5.634, +5.818] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Sub-NG tau=0.25 | Exact NG | 32 | +2.078 | [+2.060, +2.110] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=15 | Exact NG | 32 | +1.567 | [+1.493, +1.598] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=25 | Exact NG | 32 | +0.466 | [+0.441, +0.483] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=49 | Exact NG | 32 | +0.032 | [+0.030, +0.034] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=73 | Exact NG | 32 | +0.002 | [+0.001, +0.002] | 4/32 | 3.5e-06 | 8.8e-05 |
| worms_2 | BPM-NG tau=0 | Exact NG | 32 | -0.666 | [-1.153, +0.103] | 21/32 | 0.0093 | 0.17 |
| worms_2 | BPM-NG tau=0.05 | Exact NG | 32 | -0.425 | [-0.621, -0.061] | 22/32 | 0.0036 | 0.069 |
| worms_2 | BPM-NG tau=0.1 | Exact NG | 32 | -0.125 | [-0.465, +0.034] | 19/32 | 0.05 | 0.75 |
| worms_2 | BPM-NG tau=0.25 | Exact NG | 32 | -0.122 | [-0.218, +0.043] | 20/32 | 0.045 | 0.73 |
| worms_2 | BPM-NG tau=0.5 | Exact NG | 32 | -0.039 | [-0.101, +0.037] | 19/32 | 0.45 | 1 |
| worms_2 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| worms_2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +25.643 | [+23.218, +27.824] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +5.974 | [+5.254, +6.417] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Sub-NG tau=0.1 | Exact NG | 32 | +31.151 | [+29.644, +32.656] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Sub-NG tau=0.25 | Exact NG | 32 | +12.011 | [+10.876, +12.485] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Truncated NG K=15 | Exact NG | 32 | +2.435 | [+2.116, +2.689] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Truncated NG K=25 | Exact NG | 32 | +0.448 | [+0.382, +0.531] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Truncated NG K=49 | Exact NG | 32 | +0.006 | [-0.002, +0.013] | 13/32 | 0.034 | 0.58 |
| worms_2 | Truncated NG K=73 | Exact NG | 32 | -0.000 | [-0.001, +0.001] | 17/32 | 0.73 | 1 |
| worms_64 | BPM-NG tau=0 | Exact NG | 32 | +17.175 | [+16.976, +17.629] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.05 | Exact NG | 32 | +12.206 | [+12.129, +12.610] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.1 | Exact NG | 32 | +9.806 | [+9.702, +9.997] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.25 | Exact NG | 32 | +1.691 | [+1.639, +1.708] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.5 | Exact NG | 32 | +0.374 | [+0.348, +0.398] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| worms_64 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +5.597 | [+5.396, +5.702] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +3.637 | [+3.513, +3.715] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Sub-NG tau=0.1 | Exact NG | 32 | +0.151 | [+0.138, +0.188] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Sub-NG tau=0.25 | Exact NG | 32 | -0.021 | [-0.053, +0.020] | 19/32 | 0.31 | 1 |
| worms_64 | Truncated NG K=15 | Exact NG | 32 | +1.661 | [+1.619, +1.719] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Truncated NG K=25 | Exact NG | 32 | +0.197 | [+0.190, +0.205] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Truncated NG K=49 | Exact NG | 32 | +0.003 | [+0.001, +0.006] | 11/32 | 0.11 | 1 |
| worms_64 | Truncated NG K=73 | Exact NG | 32 | +0.002 | [-0.002, +0.008] | 12/32 | 0.12 | 1 |

## qe vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | BPM-NG tau=0 | Exact NG | 32 | -20.374 | [-21.163, -18.838] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.05 | Exact NG | 32 | -14.611 | [-14.957, -13.589] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.1 | Exact NG | 32 | -11.345 | [-12.340, -10.540] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.25 | Exact NG | 32 | -5.750 | [-6.541, -4.951] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch1 | BPM-NG tau=0.5 | Exact NG | 32 | -2.493 | [-2.660, -1.607] | 31/32 | 6.5e-09 | 2e-07 |
| birch1 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| birch1 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +96.516 | [+93.112, +98.257] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +26.267 | [+24.368, +27.569] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Sub-NG tau=0.1 | Exact NG | 32 | +117.659 | [+114.991, +120.415] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Sub-NG tau=0.25 | Exact NG | 32 | +29.836 | [+28.937, +31.568] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Truncated NG K=15 | Exact NG | 32 | -14.756 | [-15.634, -14.389] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Truncated NG K=25 | Exact NG | 32 | +8.950 | [+8.629, +9.297] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch1 | Truncated NG K=49 | Exact NG | 32 | +0.174 | [+0.122, +0.199] | 1/32 | 4.1e-08 | 1.2e-06 |
| birch1 | Truncated NG K=73 | Exact NG | 32 | -0.039 | [-0.048, -0.008] | 25/32 | 0.0011 | 0.018 |
| birch2 | BPM-NG tau=0 | Exact NG | 32 | -5.962 | [-7.590, -4.230] | 31/32 | 1.4e-09 | 4.9e-08 |
| birch2 | BPM-NG tau=0.05 | Exact NG | 32 | -2.824 | [-3.514, -1.312] | 27/32 | 2.3e-05 | 0.0005 |
| birch2 | BPM-NG tau=0.1 | Exact NG | 32 | -2.787 | [-4.122, -1.163] | 25/32 | 2.5e-05 | 0.00053 |
| birch2 | BPM-NG tau=0.25 | Exact NG | 32 | -0.851 | [-1.533, -0.050] | 22/32 | 0.022 | 0.32 |
| birch2 | BPM-NG tau=0.5 | Exact NG | 32 | -0.286 | [-0.525, +0.150] | 21/32 | 0.31 | 1 |
| birch2 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| birch2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +2039.844 | [+1997.279, +2086.478] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +783.206 | [+756.265, +808.829] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Sub-NG tau=0.1 | Exact NG | 32 | +2555.743 | [+2500.768, +2624.811] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Sub-NG tau=0.25 | Exact NG | 32 | +815.795 | [+804.417, +840.739] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=15 | Exact NG | 32 | +35.426 | [+31.931, +38.633] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=25 | Exact NG | 32 | +3.713 | [+2.670, +6.055] | 0/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=49 | Exact NG | 32 | -0.772 | [-0.823, -0.679] | 32/32 | 4.7e-10 | 3.9e-08 |
| birch2 | Truncated NG K=73 | Exact NG | 32 | -0.080 | [-0.092, -0.057] | 29/32 | 7.7e-06 | 0.00018 |
| digits70k | BPM-NG tau=0 | Exact NG | 32 | +1.084 | [+0.996, +1.216] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.05 | Exact NG | 32 | -0.446 | [-0.480, -0.279] | 26/32 | 2.1e-07 | 5.4e-06 |
| digits70k | BPM-NG tau=0.1 | Exact NG | 32 | -0.500 | [-0.561, -0.425] | 32/32 | 4.7e-10 | 3.9e-08 |
| digits70k | BPM-NG tau=0.25 | Exact NG | 32 | -0.311 | [-0.408, -0.142] | 30/32 | 2.3e-09 | 7.9e-08 |
| digits70k | BPM-NG tau=0.5 | Exact NG | 32 | -0.223 | [-0.275, -0.137] | 23/32 | 7.4e-05 | 0.0015 |
| digits70k | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +16.173 | [+15.993, +16.325] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +10.816 | [+10.616, +10.912] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Sub-NG tau=0.1 | Exact NG | 32 | +15.349 | [+15.117, +15.408] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Sub-NG tau=0.25 | Exact NG | 32 | +9.997 | [+9.921, +10.093] | 0/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=15 | Exact NG | 32 | -1.472 | [-1.511, -1.428] | 32/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=25 | Exact NG | 32 | -0.481 | [-0.496, -0.465] | 32/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=49 | Exact NG | 32 | -0.022 | [-0.030, -0.018] | 32/32 | 4.7e-10 | 3.9e-08 |
| digits70k | Truncated NG K=73 | Exact NG | 32 | -0.000 | [-0.003, +0.005] | 16/32 | 0.73 | 1 |
| fashion70k | BPM-NG tau=0 | Exact NG | 32 | +1.002 | [+0.881, +1.205] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.05 | Exact NG | 32 | -0.791 | [-0.918, -0.656] | 32/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.1 | Exact NG | 32 | -0.876 | [-0.970, -0.754] | 32/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.25 | Exact NG | 32 | -0.551 | [-0.661, -0.482] | 32/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | BPM-NG tau=0.5 | Exact NG | 32 | -0.300 | [-0.338, -0.211] | 30/32 | 4.7e-09 | 1.5e-07 |
| fashion70k | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| fashion70k | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +16.608 | [+16.386, +16.852] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +10.513 | [+10.334, +10.572] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Sub-NG tau=0.1 | Exact NG | 32 | +16.465 | [+16.205, +16.530] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Sub-NG tau=0.25 | Exact NG | 32 | +9.934 | [+9.867, +10.081] | 0/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=15 | Exact NG | 32 | -1.246 | [-1.295, -1.206] | 32/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=25 | Exact NG | 32 | -0.355 | [-0.393, -0.320] | 32/32 | 4.7e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=49 | Exact NG | 32 | -0.013 | [-0.017, -0.010] | 31/32 | 9.3e-10 | 3.9e-08 |
| fashion70k | Truncated NG K=73 | Exact NG | 32 | -0.002 | [-0.004, +0.003] | 18/32 | 0.92 | 1 |
| worms_2 | BPM-NG tau=0 | Exact NG | 32 | -15.647 | [-17.320, -14.609] | 31/32 | 4.7e-09 | 1.5e-07 |
| worms_2 | BPM-NG tau=0.05 | Exact NG | 32 | -11.346 | [-13.463, -7.380] | 30/32 | 2e-08 | 6e-07 |
| worms_2 | BPM-NG tau=0.1 | Exact NG | 32 | -3.825 | [-7.736, -1.675] | 26/32 | 0.0002 | 0.0035 |
| worms_2 | BPM-NG tau=0.25 | Exact NG | 32 | -1.284 | [-3.254, +0.791] | 20/32 | 0.1 | 1 |
| worms_2 | BPM-NG tau=0.5 | Exact NG | 32 | +0.468 | [-1.341, +1.899] | 15/32 | 0.65 | 1 |
| worms_2 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| worms_2 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +130.604 | [+113.928, +142.131] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +61.078 | [+56.054, +68.387] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Sub-NG tau=0.1 | Exact NG | 32 | +114.117 | [+103.082, +128.353] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Sub-NG tau=0.25 | Exact NG | 32 | +60.230 | [+49.778, +66.371] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Truncated NG K=15 | Exact NG | 32 | +2.000 | [+1.224, +2.548] | 4/32 | 1.5e-06 | 3.6e-05 |
| worms_2 | Truncated NG K=25 | Exact NG | 32 | +2.272 | [+1.943, +2.717] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_2 | Truncated NG K=49 | Exact NG | 32 | +0.133 | [+0.073, +0.170] | 6/32 | 0.00015 | 0.0028 |
| worms_2 | Truncated NG K=73 | Exact NG | 32 | +0.002 | [-0.014, +0.062] | 16/32 | 0.35 | 1 |
| worms_64 | BPM-NG tau=0 | Exact NG | 32 | +12.351 | [+12.173, +12.480] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.05 | Exact NG | 32 | +6.752 | [+6.574, +7.029] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.1 | Exact NG | 32 | +3.129 | [+2.963, +3.419] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | BPM-NG tau=0.25 | Exact NG | 32 | -0.257 | [-0.329, -0.144] | 28/32 | 3.5e-07 | 8.9e-06 |
| worms_64 | BPM-NG tau=0.5 | Exact NG | 32 | -0.197 | [-0.249, -0.139] | 28/32 | 7.9e-08 | 2.2e-06 |
| worms_64 | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| worms_64 | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +2.332 | [+2.238, +2.496] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +0.627 | [+0.536, +0.708] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Sub-NG tau=0.1 | Exact NG | 32 | +0.771 | [+0.703, +0.868] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Sub-NG tau=0.25 | Exact NG | 32 | +0.604 | [+0.482, +0.683] | 0/32 | 4.7e-10 | 3.9e-08 |
| worms_64 | Truncated NG K=15 | Exact NG | 32 | -0.186 | [-0.214, -0.123] | 29/32 | 7.9e-08 | 2.2e-06 |
| worms_64 | Truncated NG K=25 | Exact NG | 32 | -0.040 | [-0.073, -0.015] | 24/32 | 0.00084 | 0.014 |
| worms_64 | Truncated NG K=49 | Exact NG | 32 | -0.003 | [-0.026, +0.011] | 17/32 | 0.15 | 1 |
| worms_64 | Truncated NG K=73 | Exact NG | 32 | +0.012 | [-0.012, +0.033] | 13/32 | 0.31 | 1 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +28.810 | [+28.294, +29.313] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.698 | [+9.476, +10.334] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +28.947 | [+28.516, +29.550] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +9.323 | [+8.983, +9.610] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +128.235 | [+126.620, +130.691] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +36.356 | [+35.150, +37.839] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +138.243 | [+136.567, +139.606] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +42.269 | [+41.402, +43.625] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +2.827 | [+2.753, +2.901] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.745 | [+0.696, +0.771] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +3.624 | [+3.594, +3.728] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +1.575 | [+1.535, +1.608] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +3.410 | [+3.307, +3.542] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.593 | [+0.517, +0.678] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +3.918 | [+3.815, +3.989] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +1.261 | [+1.204, +1.332] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +25.956 | [+23.450, +27.527] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +5.989 | [+5.455, +6.412] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +31.617 | [+29.871, +32.811] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +12.209 | [+11.170, +12.767] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -3.931 | [-4.022, -3.777] | 32/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +1.949 | [+1.802, +2.051] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -8.765 | [-8.939, -8.715] | 32/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -1.677 | [-1.716, -1.625] | 32/32 | 4.7e-10 | 1.1e-08 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| birch1 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +121.289 | [+117.841, +125.325] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +33.290 | [+31.907, +35.313] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +144.201 | [+143.099, +148.327] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch1 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +37.787 | [+35.578, +39.032] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +2079.080 | [+2042.033, +2174.040] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +786.194 | [+761.091, +823.134] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +2635.624 | [+2604.931, +2682.887] | 0/32 | 4.7e-10 | 1.1e-08 |
| birch2 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +827.746 | [+814.247, +851.321] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +16.769 | [+16.619, +16.913] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.115 | [+10.914, +11.208] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +15.899 | [+15.752, +15.997] | 0/32 | 4.7e-10 | 1.1e-08 |
| digits70k | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +10.391 | [+10.253, +10.448] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +17.651 | [+17.352, +17.820] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +11.192 | [+11.045, +11.323] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +17.432 | [+17.202, +17.581] | 0/32 | 4.7e-10 | 1.1e-08 |
| fashion70k | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +10.675 | [+10.571, +10.728] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +135.614 | [+123.934, +150.048] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +65.654 | [+60.832, +68.691] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +130.160 | [+111.363, +139.330] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_2 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +61.396 | [+56.318, +66.481] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -0.796 | [-0.960, -0.580] | 29/32 | 1.2e-08 | 1.2e-08 |
| worms_64 | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.888 | [+0.820, +0.921] | 0/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -2.233 | [-2.554, -2.047] | 32/32 | 4.7e-10 | 1.1e-08 |
| worms_64 | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +0.823 | [+0.771, +0.935] | 0/32 | 4.7e-10 | 1.1e-08 |
