# Checks before the revision experiments

run-id: 20261212_151438_checks

| check | passed | detail |
|---|---|---|
| A large seed0 Exact NG | True | {'relative_differences': {'initial_ng_objective': 0.0, 'final_ng_objective': 0.0, 'mean_distance_evaluations': 0.0}} |
| A large seed0 BPM-NG tau=0.1 | True | {'relative_differences': {'initial_ng_objective': 0.0, 'final_ng_objective': 0.0, 'mean_distance_evaluations': 0.0}} |
| A large seed0 Scale-corrected Subsampled NG tau=0.25 | True | {'relative_differences': {'initial_ng_objective': 0.0, 'final_ng_objective': 0.0, 'mean_distance_evaluations': 0.0}} |
| A large seed0 Exact NG lambda_eff | True | {'relative_differences': {'initial_ng_objective': 0.0, 'final_ng_objective': 0.0, 'mean_distance_evaluations': 0.0}} |
| B online synthetic seed0 IPW-ODKM | True | {'relative_differences': {'final_ng_objective': 1.3594566349141212e-16, 'final_quantization_error': 0.0}} |
| B online synthetic seed0 BPM-NG tau=0.25 | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 0.0}} |
| B online synthetic seed0 Exact NG | True | {'relative_differences': {'final_ng_objective': 1.3936702741898308e-16, 'final_quantization_error': 0.0}} |
| B online digits seed0 IPW-ODKM | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 0.0}} |
| B online digits seed0 BPM-NG tau=0.25 | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 1.4711823229276583e-16}} |
| B online digits seed0 Exact NG | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 1.4369512374327024e-16}} |
| C1 truncated K=C equals exact NG (bitwise) | True | {'max_abs_difference': 0.0} |
| C2 truncated K=15 equals the direct reference | True | {'max_abs_difference': 0.0, 'differs_from_exact': 0.18792277503925647} |
| C2 truncated K=25 equals the direct reference | True | {'max_abs_difference': 0.0, 'differs_from_exact': 0.05558651652496538} |
| C2 truncated K=49 equals the direct reference | True | {'max_abs_difference': 0.0, 'differs_from_exact': 0.015442194046483282} |
| C2 truncated K=73 equals the direct reference | True | {'max_abs_difference': 0.0, 'differs_from_exact': 0.008587236008515908} |
| C3 BPM-NG tau=1 equals exact NG (rounding) | True | {'max_abs_difference': 1.3322676295501878e-15} |
| C4 timed update equals learning update: Exact NG tau=0.5 K=None C=2048 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: IPW-ODKM tau=0.5 K=None C=2048 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.0 K=None C=2048 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.1 K=None C=2048 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=1.0 K=None C=2048 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Sub-NG tau=0.25 K=None C=2048 lambda=8 | True | {'max_abs_difference': 1.1102230246251565e-16} |
| C4 timed update equals learning update: Scaled Sub-NG tau=0.25 K=None C=2048 lambda=8 | True | {'max_abs_difference': 4.440892098500626e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=15 C=2048 lambda=8 | True | {'max_abs_difference': 1.1102230246251565e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=49 C=2048 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=2048 C=2048 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: Exact NG tau=0.5 K=None C=128 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: IPW-ODKM tau=0.5 K=None C=128 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.0 K=None C=128 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.1 K=None C=128 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=1.0 K=None C=128 lambda=8 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Sub-NG tau=0.25 K=None C=128 lambda=8 | True | {'max_abs_difference': 4.440892098500626e-16} |
| C4 timed update equals learning update: Scaled Sub-NG tau=0.25 K=None C=128 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=15 C=128 lambda=8 | True | {'max_abs_difference': 1.1102230246251565e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=49 C=128 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=128 C=128 lambda=8 | True | {'max_abs_difference': 2.220446049250313e-16} |
| C4 timed update equals learning update: Exact NG tau=0.5 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: IPW-ODKM tau=0.5 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.0 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=0.1 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: BPM-NG tau=1.0 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Sub-NG tau=0.25 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Scaled Sub-NG tau=0.25 K=None C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=15 C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=49 C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| C4 timed update equals learning update: Truncated NG tau=0.5 K=2048 C=2048 lambda=2 | True | {'max_abs_difference': 0.0} |
| D1 large seed0 Exact NG: flushed equals default | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 0.0}} |
| D1 large seed0 BPM-NG tau=0.1: flushed equals default | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 0.0}} |
| D1 large seed0 Truncated NG K=15: flushed equals default | True | {'relative_differences': {'final_ng_objective': 0.0, 'final_quantization_error': 0.0}} |
| D2 exact NG fixed state C=8192 lambda=8: modes agree | True | {'subnormal_weight_ranks': 294, 'max_abs_difference': 0.0, 'rough_median_us_default': 13525.85, 'rough_median_us_flushed': 13862.75} |
| D2 exact NG fixed state C=2048 lambda=2: modes agree | True | {'subnormal_weight_ranks': 74, 'max_abs_difference': 0.0, 'rough_median_us_default': 1497.4, 'rough_median_us_flushed': 2304.4} |
| D2 exact NG fixed state C=2048 lambda=8: modes agree | True | {'subnormal_weight_ranks': 0, 'max_abs_difference': 0.0, 'rough_median_us_default': 480.1, 'rough_median_us_flushed': 435.5} |

failures: none
elapsed: 107.6 s
