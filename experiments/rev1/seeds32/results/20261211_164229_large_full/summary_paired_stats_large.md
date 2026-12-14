# Paired intervals and tests: seeds32 20261211_164229_large_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8; qe: final quantization error.  rev1/paired_stats.py.

## J8 vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | BPM-NG tau=0 | Exact NG | 32 | +6.231 | [+6.135, +6.380] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.05 | Exact NG | 32 | +2.595 | [+2.556, +2.672] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG | 32 | +1.551 | [+1.502, +1.601] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.15 | Exact NG | 32 | +1.045 | [+1.008, +1.093] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.2 | Exact NG | 32 | +0.732 | [+0.689, +0.758] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG | 32 | +0.563 | [+0.526, +0.591] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.5 | Exact NG | 32 | +0.187 | [+0.157, +0.216] | 1/32 | 9.3e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.75 | Exact NG | 32 | +0.069 | [+0.041, +0.088] | 4/32 | 3.5e-07 | 1.1e-06 |
| synthetic-large | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 5/32 | 0.034 | 0.068 |
| synthetic-large | Exact NG lambda_eff | Exact NG | 32 | -3.568 | [-3.659, -3.530] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG | 32 | -3.280 | [-3.386, -3.211] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG | 32 | -4.407 | [-4.498, -4.325] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.1 | Exact NG | 32 | -2.358 | [-2.406, -2.302] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.25 | Exact NG | 32 | -3.251 | [-3.263, -3.171] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=15 | Exact NG | 32 | +4.248 | [+4.214, +4.361] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=25 | Exact NG | 32 | +1.252 | [+1.239, +1.268] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=49 | Exact NG | 32 | +0.024 | [+0.023, +0.025] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=73 | Exact NG | 32 | -0.000 | [-0.001, +0.001] | 16/32 | 0.68 | 0.68 |

## qe vs Exact NG

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | BPM-NG tau=0 | Exact NG | 32 | -1.585 | [-1.798, -1.122] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.05 | Exact NG | 32 | -2.129 | [-2.506, -1.997] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG | 32 | -1.932 | [-2.086, -1.837] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.15 | Exact NG | 32 | -1.526 | [-1.725, -1.396] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.2 | Exact NG | 32 | -1.494 | [-1.571, -1.285] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG | 32 | -1.141 | [-1.260, -1.019] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.5 | Exact NG | 32 | -0.492 | [-0.645, -0.380] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.75 | Exact NG | 32 | -0.137 | [-0.237, -0.061] | 26/32 | 2.8e-05 | 0.00011 |
| synthetic-large | BPM-NG tau=1 | Exact NG | 32 | +0.000 | [+0.000, +0.000] | 2/32 | 0.23 | 0.47 |
| synthetic-large | Exact NG lambda_eff | Exact NG | 32 | +2.629 | [+2.483, +2.814] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG | 32 | +0.649 | [+0.494, +0.854] | 1/32 | 9.3e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG | 32 | -0.135 | [-0.284, -0.011] | 22/32 | 0.1 | 0.31 |
| synthetic-large | Sub-NG tau=0.1 | Exact NG | 32 | -2.364 | [-2.581, -2.302] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.25 | Exact NG | 32 | -2.430 | [-2.589, -2.186] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=15 | Exact NG | 32 | +2.281 | [+2.116, +2.374] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=25 | Exact NG | 32 | +1.078 | [+1.059, +1.145] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=49 | Exact NG | 32 | +0.023 | [+0.017, +0.032] | 2/32 | 1.2e-07 | 5.9e-07 |
| synthetic-large | Truncated NG K=73 | Exact NG | 32 | -0.001 | [-0.005, +0.001] | 21/32 | 0.51 | 0.51 |

## J8 vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -4.726 | [-4.840, -4.697] | 32/32 | 4.7e-10 | 1.9e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -4.930 | [-5.057, -4.859] | 32/32 | 4.7e-10 | 1.9e-09 |
| synthetic-large | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -3.815 | [-3.912, -3.744] | 32/32 | 4.7e-10 | 1.9e-09 |
| synthetic-large | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -3.738 | [-3.822, -3.710] | 32/32 | 4.7e-10 | 1.9e-09 |

## qe vs BPM-NG at the same tau

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | Scaled Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | +2.630 | [+2.461, +2.864] | 0/32 | 4.7e-10 | 1.9e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | +1.108 | [+0.960, +1.154] | 0/32 | 4.7e-10 | 1.9e-09 |
| synthetic-large | Sub-NG tau=0.1 | BPM-NG tau=0.1 | 32 | -0.488 | [-0.687, -0.206] | 30/32 | 5e-07 | 5e-07 |
| synthetic-large | Sub-NG tau=0.25 | BPM-NG tau=0.25 | 32 | -1.187 | [-1.355, -1.121] | 32/32 | 4.7e-10 | 1.9e-09 |
