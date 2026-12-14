# E3 tuned again over a wider range (20261212_145551_e3tune_wide_full, 20261212_150353_e3eval_wide_full)

First tuning: eta0 in [1e-3, 2], ratio in [1e-3, 1]; wide: eta0 in [1e-4, 10], ratio in [1e-4, 1] (log-uniform, Optuna TPE, 40 trials, tuner seed 0, validation seeds 5000, 5001).  End: within a factor of 1.5 of a bound.  Validation: best mean final J8 over the validation seeds.  Final: J8 after learning, 32 evaluation seeds (median); change: median over the seeds of wide / first - 1; vs exact NG: paired median within the run.

## synthetic-large

| method | eta0 first | eta0 wide | ratio first | ratio wide | validation first | validation wide | final first | final wide | change | vs exact NG first | vs exact NG wide | adopted | vs exact NG adopted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exact NG | 0.8769 | 0.9091 | 0.03548 | 0.01305 | 47.0756 | 47.0755 | 47.0351 | 47.0232 | +0.15% | - | - | wide | - |
| BPM-NG tau=0.1 | 0.1802 | 0.1544 | 0.06483 | 0.08975 | 49.1621 | 49.1775 | 49.158 | 49.1734 | -0.04% | +4.59% | +4.40% | first | +4.47% |
| BPM-NG tau=0.25 | 0.3458 | 0.246 | 0.04728 | 0.07034 | 48.0868 | 48.1797 | 48.1057 | 48.1257 | +0.05% | +2.30% | +2.21% | first | +2.19% |
| Exact NG lambda_eff | 0.1111 | 0.08059 | 0.009225 | 0.01141 | 47.0616 | 47.0467 | 47.0563 | 47.0684 | -0.02% | +0.27% | +0.11% | wide | +0.11% |
| IPW-ODKM | 0.06481 | 0.08 | 0.1398 | 0.125 | 52.0252 | 52.076 | 51.9535 | 52.0271 | +0.12% | +10.46% | +10.50% | first | +10.38% |
| Scaled Sub-NG tau=0.1 | 0.1877 | 0.1557 | 0.001251 (low end) | 0.001696 | 47.1477 | 47.1533 | 47.2944 | 47.2773 | -0.00% | +0.62% | +0.49% | first | +0.50% |
| Scaled Sub-NG tau=0.25 | 0.8525 | 0.7143 | 0.001445 (low end) | 0.003866 | 46.6132 | 46.6171 | 46.7879 | 46.771 | -0.04% | -0.60% | -0.78% | first | -0.72% |
| Truncated NG K=15 | 0.7666 | 1.061 | 0.04475 | 0.04019 | 47.9431 | 47.9112 | 47.8943 | 47.9477 | -0.02% | +1.83% | +1.66% | wide | +1.66% |
| Truncated NG K=49 | 0.6022 | 0.9091 | 0.03701 | 0.01305 | 47.3317 | 47.1323 | 47.2979 | 47.1142 | -0.31% | +0.57% | +0.14% | wide | +0.14% |

Diverged runs (wide): 0 

## birch1

| method | eta0 first | eta0 wide | ratio first | ratio wide | validation first | validation wide | final first | final wide | change | vs exact NG first | vs exact NG wide | adopted | vs exact NG adopted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exact NG | 1.273 | 0.9445 | 0.00832 | 0.01234 | 0.0598292 | 0.0598293 | 0.0598011 | 0.0597978 | -0.00% | - | - | first | - |
| BPM-NG tau=0.1 | 0.3179 | 0.2274 | 0.01033 | 0.06321 | 0.0604718 | 0.0605116 | 0.0604761 | 0.0604029 | +0.07% | +1.10% | +1.16% | first | +1.10% |
| BPM-NG tau=0.25 | 0.4963 | 0.2057 | 0.009729 | 0.02538 | 0.0602003 | 0.0601462 | 0.0601003 | 0.0600539 | +0.01% | +0.61% | +0.54% | wide | +0.53% |
| IPW-ODKM | 0.07856 | 0.09924 | 0.07668 | 0.0328 | 0.0612296 | 0.0612387 | 0.0611212 | 0.0611046 | -0.01% | +2.32% | +2.31% | first | +2.32% |
| Scaled Sub-NG tau=0.1 | 0.001063 (low end) | 0.0002901 | 0.01214 | 0.599 | 0.0667502 | 0.0667308 | 0.0656902 | 0.0657179 | +0.01% | +10.00% | +9.97% | wide | +9.98% |
| Scaled Sub-NG tau=0.25 | 0.00202 | 0.006733 | 0.6809 (constant rate) | 0.01255 | 0.0653067 | 0.0653617 | 0.0643768 | 0.0643848 | +0.06% | +7.56% | +7.62% | first | +7.56% |
| Truncated NG K=15 | 1.614 (high end) | 1.259 | 0.00285 | 0.009351 | 0.0604973 | 0.0604864 | 0.0602925 | 0.0602532 | -0.05% | +0.92% | +0.90% | wide | +0.90% |
| Truncated NG K=49 | 1.385 (high end) | 0.9091 | 0.00992 | 0.01305 | 0.0598275 | 0.0598242 | 0.0598178 | 0.0597933 | -0.04% | +0.04% | +0.00% | wide | -0.01% |

Diverged runs (wide): 0 

## birch2

| method | eta0 first | eta0 wide | ratio first | ratio wide | validation first | validation wide | final first | final wide | change | vs exact NG first | vs exact NG wide | adopted | vs exact NG adopted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Exact NG | 1.895 (high end) | 4.103 | 0.008139 | 0.0001058 (low end) | 0.0147386 | 0.0147355 | 0.014819 | 0.0148511 | +0.05% | - | - | wide | - |
| BPM-NG tau=0.1 | 0.4665 | 0.4812 | 0.1076 | 0.1267 | 0.0151213 | 0.0151112 | 0.0152127 | 0.0152304 | +0.09% | +2.60% | +2.64% | wide | +2.64% |
| BPM-NG tau=0.25 | 1.164 | 1.261 | 0.006184 | 0.02844 | 0.0148479 | 0.0148318 | 0.0149541 | 0.0149527 | -0.07% | +0.87% | +0.76% | wide | +0.76% |
| IPW-ODKM | 0.2193 | 0.1772 | 0.2757 | 0.0978 | 0.0159758 | 0.0161762 | 0.0162587 | 0.0164183 | +1.12% | +9.49% | +10.94% | first | +9.54% |
| Scaled Sub-NG tau=0.1 | 0.001044 (low end) | 0.0001481 (low end) | 0.001396 (low end) | 0.8391 (constant rate) | 0.0211155 | 0.0210914 | 0.0216246 | 0.0216083 | -0.11% | +46.20% | +45.73% | wide | +45.73% |
| Scaled Sub-NG tau=0.25 | 0.00157 | 0.001329 | 0.03583 | 0.05605 | 0.0207172 | 0.0207193 | 0.0212068 | 0.0212089 | +0.00% | +43.24% | +42.93% | first | +42.91% |
| Truncated NG K=15 | 1.967 (high end) | 3.761 | 0.1254 | 0.03283 | 0.0168413 | 0.0164039 | 0.0168368 | 0.0165893 | -1.55% | +13.65% | +11.78% | wide | +11.78% |
| Truncated NG K=49 | 1.809 (high end) | 1.333 | 0.006395 | 0.00896 | 0.0147392 | 0.0147742 | 0.0148331 | 0.0148706 | +0.32% | +0.06% | +0.28% | first | +0.01% |

Diverged runs (wide): 0 

