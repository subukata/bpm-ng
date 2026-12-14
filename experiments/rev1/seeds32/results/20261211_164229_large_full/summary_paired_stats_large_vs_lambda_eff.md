# Paired intervals and tests: seeds32 20261211_164229_large_full

d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile bootstrap of the median (10000 resamples, generator seed 0); lower: seeds below the reference; p: two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective at lambda = 8 (J<lambda>: at that lambda); qe: final quantization error.  rev1/paired_stats.py.

## J8 vs Exact NG lambda_eff

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | BPM-NG tau=0 | Exact NG lambda_eff | 32 | +10.259 | [+10.063, +10.365] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.05 | Exact NG lambda_eff | 32 | +6.408 | [+6.335, +6.580] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG lambda_eff | 32 | +5.310 | [+5.229, +5.446] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.15 | Exact NG lambda_eff | 32 | +4.812 | [+4.756, +4.903] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.2 | Exact NG lambda_eff | 32 | +4.489 | [+4.406, +4.606] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG lambda_eff | 32 | +4.320 | [+4.199, +4.390] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.5 | Exact NG lambda_eff | 32 | +3.917 | [+3.860, +3.994] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.75 | Exact NG lambda_eff | 32 | +3.792 | [+3.717, +3.877] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=1 | Exact NG lambda_eff | 32 | +3.700 | [+3.659, +3.798] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Exact NG | Exact NG lambda_eff | 32 | +3.700 | [+3.660, +3.798] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | +0.294 | [+0.271, +0.370] | 1/32 | 1.4e-09 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | -0.833 | [-0.855, -0.811] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | +1.307 | [+1.239, +1.370] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | +0.427 | [+0.313, +0.477] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=15 | Exact NG lambda_eff | 32 | +8.169 | [+8.090, +8.326] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=25 | Exact NG lambda_eff | 32 | +4.995 | [+4.955, +5.101] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=49 | Exact NG lambda_eff | 32 | +3.728 | [+3.685, +3.825] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=73 | Exact NG lambda_eff | 32 | +3.699 | [+3.660, +3.798] | 0/32 | 4.7e-10 | 8.4e-09 |

## J24.6659 vs Exact NG lambda_eff

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | BPM-NG tau=0 | Exact NG lambda_eff | 32 | +29.339 | [+29.060, +29.566] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.05 | Exact NG lambda_eff | 32 | +25.275 | [+25.008, +25.792] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG lambda_eff | 32 | +24.316 | [+24.067, +24.696] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.15 | Exact NG lambda_eff | 32 | +23.707 | [+23.539, +24.260] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.2 | Exact NG lambda_eff | 32 | +23.516 | [+23.280, +23.975] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG lambda_eff | 32 | +23.249 | [+23.040, +23.655] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.5 | Exact NG lambda_eff | 32 | +22.716 | [+22.593, +23.177] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.75 | Exact NG lambda_eff | 32 | +22.544 | [+22.353, +22.964] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=1 | Exact NG lambda_eff | 32 | +22.397 | [+22.208, +22.857] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Exact NG | Exact NG lambda_eff | 32 | +22.397 | [+22.208, +22.861] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | +1.058 | [+0.926, +1.174] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | +0.376 | [+0.335, +0.415] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | +4.090 | [+4.028, +4.184] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | +5.791 | [+5.669, +5.959] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=15 | Exact NG lambda_eff | 32 | +30.238 | [+29.967, +30.718] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=25 | Exact NG lambda_eff | 32 | +25.648 | [+25.396, +26.087] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=49 | Exact NG lambda_eff | 32 | +22.639 | [+22.444, +23.104] | 0/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=73 | Exact NG lambda_eff | 32 | +22.406 | [+22.217, +22.870] | 0/32 | 4.7e-10 | 8.4e-09 |

## qe vs Exact NG lambda_eff

| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| synthetic-large | BPM-NG tau=0 | Exact NG lambda_eff | 32 | -3.954 | [-4.212, -3.744] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.05 | Exact NG lambda_eff | 32 | -4.759 | [-4.994, -4.456] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.1 | Exact NG lambda_eff | 32 | -4.497 | [-4.655, -4.308] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.15 | Exact NG lambda_eff | 32 | -4.059 | [-4.204, -3.952] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.2 | Exact NG lambda_eff | 32 | -4.055 | [-4.184, -3.809] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.25 | Exact NG lambda_eff | 32 | -3.635 | [-3.805, -3.568] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.5 | Exact NG lambda_eff | 32 | -2.961 | [-3.194, -2.798] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=0.75 | Exact NG lambda_eff | 32 | -2.712 | [-2.953, -2.501] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | BPM-NG tau=1 | Exact NG lambda_eff | 32 | -2.561 | [-2.737, -2.424] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Exact NG | Exact NG lambda_eff | 32 | -2.561 | [-2.737, -2.423] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | -1.877 | [-2.040, -1.785] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Scaled Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | -2.669 | [-2.747, -2.553] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.1 | Exact NG lambda_eff | 32 | -4.962 | [-5.124, -4.824] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Sub-NG tau=0.25 | Exact NG lambda_eff | 32 | -4.788 | [-4.974, -4.705] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=15 | Exact NG lambda_eff | 32 | -0.370 | [-0.561, -0.147] | 25/32 | 0.0001 | 0.0001 |
| synthetic-large | Truncated NG K=25 | Exact NG lambda_eff | 32 | -1.529 | [-1.661, -1.292] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=49 | Exact NG lambda_eff | 32 | -2.529 | [-2.731, -2.368] | 32/32 | 4.7e-10 | 8.4e-09 |
| synthetic-large | Truncated NG K=73 | Exact NG lambda_eff | 32 | -2.559 | [-2.733, -2.430] | 32/32 | 4.7e-10 | 8.4e-09 |
