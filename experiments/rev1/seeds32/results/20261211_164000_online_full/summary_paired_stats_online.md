# Paired intervals and tests: seeds32 20261211_164000_online_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.

## J8 vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| digits | BPM-NG tau=0 | Exact NG | 32 | +3.082 | [+3.003, +3.159] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | BPM-NG tau=0.25 | Exact NG | 32 | +0.519 | [+0.478, +0.540] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | BPM-NG tau=0.5 | Exact NG | 32 | +0.217 | [+0.210, +0.225] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | BPM-NG tau=0.75 | Exact NG | 32 | +0.082 | [+0.074, +0.086] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.16 | 0.94 |
| digits | IPW-ODKM | Exact NG | 32 | +3.123 | [+3.052, +3.193] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | ODKM | Exact NG | 32 | +0.482 | [+0.456, +0.527] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | OKM | Exact NG | 32 | +31.139 | [+30.098, +31.630] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0 | Exact NG | 32 | +6.173 | [+5.905, +6.328] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +4.851 | [+4.697, +4.993] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.5 | Exact NG | 32 | +2.108 | [+2.044, +2.188] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.75 | Exact NG | 32 | +0.514 | [+0.487, +0.535] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits | Sub-NG tau=0 | Exact NG | 32 | +8.337 | [+8.228, +8.493] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.25 | Exact NG | 32 | +4.909 | [+4.751, +4.954] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.5 | Exact NG | 32 | +1.959 | [+1.907, +2.038] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.75 | Exact NG | 32 | +0.450 | [+0.439, +0.473] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits | Truncated NG K=15 | Exact NG | 32 | +1.149 | [+1.110, +1.229] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Truncated NG K=25 | Exact NG | 32 | +0.160 | [+0.139, +0.176] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=0 | Exact NG | 32 | +2.608 | [+2.493, +2.763] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=0.25 | Exact NG | 32 | +0.409 | [+0.384, +0.432] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=0.5 | Exact NG | 32 | +0.181 | [+0.164, +0.197] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=0.75 | Exact NG | 32 | +0.071 | [+0.068, +0.081] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.91 | 1 |
| synthetic | IPW-ODKM | Exact NG | 32 | +2.542 | [+2.431, +2.654] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | ODKM | Exact NG | 32 | +0.464 | [+0.352, +0.497] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | OKM | Exact NG | 32 | +35.702 | [+34.902, +36.576] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0 | Exact NG | 32 | +13.988 | [+13.640, +14.219] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +11.083 | [+10.683, +11.626] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.5 | Exact NG | 32 | +4.844 | [+4.743, +4.904] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.75 | Exact NG | 32 | +1.125 | [+1.065, +1.175] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| synthetic | Sub-NG tau=0 | Exact NG | 32 | +20.041 | [+19.834, +20.241] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.25 | Exact NG | 32 | +11.263 | [+11.106, +11.770] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.5 | Exact NG | 32 | +4.713 | [+4.616, +4.781] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.75 | Exact NG | 32 | +1.060 | [+1.010, +1.120] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| synthetic | Truncated NG K=15 | Exact NG | 32 | +3.194 | [+3.068, +3.280] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Truncated NG K=25 | Exact NG | 32 | +0.385 | [+0.342, +0.436] | 0/32 | 4.7e-10 | 1.9e-08 |

## qe vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| digits | BPM-NG tau=0 | Exact NG | 32 | -4.897 | [-5.929, -4.145] | 32/32 | 4.7e-10 | 1.9e-08 |
| digits | BPM-NG tau=0.25 | Exact NG | 32 | -1.662 | [-2.081, -1.292] | 31/32 | 1.2e-08 | 1.6e-07 |
| digits | BPM-NG tau=0.5 | Exact NG | 32 | -0.492 | [-0.927, -0.263] | 26/32 | 6.8e-06 | 7.5e-05 |
| digits | BPM-NG tau=0.75 | Exact NG | 32 | -0.230 | [-0.429, -0.043] | 23/32 | 0.014 | 0.11 |
| digits | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 0.0013 | 0.013 |
| digits | IPW-ODKM | Exact NG | 32 | -5.077 | [-5.960, -4.528] | 32/32 | 4.7e-10 | 1.9e-08 |
| digits | ODKM | Exact NG | 32 | -1.335 | [-1.697, -0.912] | 30/32 | 2.6e-08 | 3.3e-07 |
| digits | OKM | Exact NG | 32 | -36.758 | [-37.045, -36.514] | 32/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0 | Exact NG | 32 | +22.786 | [+21.943, +23.269] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +23.225 | [+22.715, +23.683] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.5 | Exact NG | 32 | +15.049 | [+14.601, +15.391] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=0.75 | Exact NG | 32 | +7.428 | [+7.202, +7.688] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Scaled Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits | Sub-NG tau=0 | Exact NG | 32 | +36.042 | [+35.470, +36.501] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.25 | Exact NG | 32 | +25.789 | [+25.138, +26.113] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.5 | Exact NG | 32 | +15.686 | [+15.318, +16.009] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=0.75 | Exact NG | 32 | +7.376 | [+7.248, +7.640] | 0/32 | 4.7e-10 | 1.9e-08 |
| digits | Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| digits | Truncated NG K=15 | Exact NG | 32 | -5.810 | [-6.023, -5.691] | 32/32 | 4.7e-10 | 1.9e-08 |
| digits | Truncated NG K=25 | Exact NG | 32 | -2.455 | [-2.541, -2.377] | 32/32 | 4.7e-10 | 1.9e-08 |
| synthetic | BPM-NG tau=0 | Exact NG | 32 | -9.281 | [-10.564, -7.549] | 30/32 | 4.7e-09 | 7e-08 |
| synthetic | BPM-NG tau=0.25 | Exact NG | 32 | -0.745 | [-1.896, +1.555] | 18/32 | 0.96 | 1 |
| synthetic | BPM-NG tau=0.5 | Exact NG | 32 | +0.428 | [-0.857, +2.480] | 14/32 | 0.15 | 1 |
| synthetic | BPM-NG tau=0.75 | Exact NG | 32 | +0.624 | [+0.213, +1.144] | 7/32 | 0.0034 | 0.03 |
| synthetic | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 2.6e-07 | 3.1e-06 |
| synthetic | IPW-ODKM | Exact NG | 32 | -10.479 | [-12.923, -9.956] | 31/32 | 2.3e-09 | 3.7e-08 |
| synthetic | ODKM | Exact NG | 32 | -0.563 | [-1.383, +2.024] | 17/32 | 0.88 | 1 |
| synthetic | OKM | Exact NG | 32 | -55.312 | [-55.726, -54.756] | 32/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0 | Exact NG | 32 | +96.830 | [+94.112, +98.140] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.25 | Exact NG | 32 | +96.690 | [+92.922, +99.497] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.5 | Exact NG | 32 | +63.847 | [+62.255, +64.841] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=0.75 | Exact NG | 32 | +31.981 | [+29.867, +32.825] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Scaled Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| synthetic | Sub-NG tau=0 | Exact NG | 32 | +141.748 | [+140.003, +142.818] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.25 | Exact NG | 32 | +102.486 | [+100.279, +103.412] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.5 | Exact NG | 32 | +64.391 | [+63.213, +66.531] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=0.75 | Exact NG | 32 | +31.301 | [+29.433, +32.559] | 0/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Sub-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 0/32 | 1 | 1 |
| synthetic | Truncated NG K=15 | Exact NG | 32 | -20.108 | [-20.471, -19.438] | 32/32 | 4.7e-10 | 1.9e-08 |
| synthetic | Truncated NG K=25 | Exact NG | 32 | -9.317 | [-9.733, -8.895] | 32/32 | 4.7e-10 | 1.9e-08 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| digits | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +2.971 | [+2.663, +3.191] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +4.276 | [+4.151, +4.398] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +1.902 | [+1.838, +1.949] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.429 | [+0.403, +0.451] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.16 | 0.63 |
| digits | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +5.078 | [+4.904, +5.198] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +4.300 | [+4.235, +4.385] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +1.736 | [+1.692, +1.810] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.373 | [+0.353, +0.388] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.16 | 0.63 |
| synthetic | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +10.991 | [+10.558, +11.388] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +10.615 | [+10.191, +11.140] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +4.671 | [+4.589, +4.717] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +1.072 | [+0.998, +1.102] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.92 | 1 |
| synthetic | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +16.851 | [+16.510, +17.248] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +10.860 | [+10.683, +11.345] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +4.534 | [+4.449, +4.614] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +0.991 | [+0.942, +1.038] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [+0.000, +0.000] | 4/32 | 0.92 | 1 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| digits | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +29.224 | [+28.564, +30.170] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +25.658 | [+24.325, +26.113] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +15.851 | [+15.465, +16.258] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +7.630 | [+7.377, +7.869] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0028 | 0.0055 |
| digits | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +43.251 | [+42.255, +44.144] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +27.723 | [+27.218, +28.611] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +16.516 | [+16.220, +16.702] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +7.761 | [+7.498, +7.902] | 0/32 | 4.7e-10 | 9.3e-09 |
| digits | Sub-NG tau=1 | BPM-NG tau=1 | 32 | +0.000 | [-0.000, +0.000] | 11/32 | 0.0028 | 0.0055 |
| synthetic | Scaled Sub-NG tau=0 | BPM-NG tau=0 | 32 | +116.188 | [+112.541, +123.753] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +96.291 | [+91.956, +99.786] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +61.216 | [+60.061, +63.411] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +30.429 | [+29.295, +31.774] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Scaled Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 32/32 | 5.5e-07 | 2.2e-06 |
| synthetic | Sub-NG tau=0 | BPM-NG tau=0 | 32 | +164.678 | [+161.954, +173.542] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +101.766 | [+98.165, +105.857] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.5 | BPM-NG tau=0.5 | 32 | +63.401 | [+60.800, +65.577] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=0.75 | BPM-NG tau=0.75 | 32 | +30.005 | [+28.834, +31.361] | 0/32 | 4.7e-10 | 9.3e-09 |
| synthetic | Sub-NG tau=1 | BPM-NG tau=1 | 32 | -0.000 | [-0.000, -0.000] | 32/32 | 5.5e-07 | 2.2e-06 |
