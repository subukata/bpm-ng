# Compiled updates: checks

run-id: 20261212_151112_numba_equivalence

| check | passed | detail |
|---|---|---|
| N1/N2 ng K=None: Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.3322676295501878e-15} |
| N1/N2 truncated_ng K=15: Numba vs NumPy, 500 updates | True | {'max_abs_difference': 8.881784197001252e-16} |
| N1/N2 truncated_ng K=49: Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.3322676295501878e-15} |
| N1/N2 truncated_ng K=294: Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.3322676295501878e-15} |
| N3 PDE equals truncation K=15 (bitwise), 500 updates | True | {'coordinates_fraction': 0.349377197265625} |
| N3 PDE equals truncation K=25 (bitwise), 500 updates | True | {'coordinates_fraction': 0.43836328125} |
| N3 PDE equals truncation K=49 (bitwise), 500 updates | True | {'coordinates_fraction': 0.63643310546875} |
| N3 PDE equals truncation K=73 (bitwise), 500 updates | True | {'coordinates_fraction': 0.761229248046875} |
| N3 PDE equals truncation K=294 (bitwise), 500 updates | True | {'coordinates_fraction': 0.9063192138671875} |
| N4 ipw_odkm tau=None K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 0.0} |
| N4 bpm tau=0.0 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 0.0} |
| N4 bpm tau=0.1 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 4.440892098500626e-16} |
| N4 bpm tau=0.25 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 8.881784197001252e-16} |
| N4 bpm tau=1.0 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 8.881784197001252e-16} |
| N4 bpm_topk tau=0.1 K=44: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 4.440892098500626e-16} |
| N4 bpm_topk tau=0.25 K=87: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 8.881784197001252e-16} |
| N4 subsampled_ng tau=0.25 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.3322676295501878e-15} |
| N4 scale_corrected_subsampled_ng tau=0.25 K=None: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.7763568394002505e-15} |
| N4 subsampled_ng_topk tau=0.1 K=294: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 2.220446049250313e-15} |
| N4 subsampled_ng_topk tau=0.25 K=294: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.3322676295501878e-15} |
| N4 scale_corrected_subsampled_ng_topk tau=0.1 K=294: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 2.220446049250313e-15} |
| N4 scale_corrected_subsampled_ng_topk tau=0.25 K=294: given candidates, Numba vs NumPy, 500 updates | True | {'max_abs_difference': 1.7763568394002505e-15} |
| N5 compiled candidate draws p=0.1175 | True | {'mean_count': 240.67555, 'expected': 240.6463435067486, 'z_mean': 0.28343154544794946, 'max_index_z': 3.775511096999419} |
| N5 compiled candidate draws p=0.2058 | True | {'mean_count': 421.3963, 'expected': 421.3817091560737, 'z_mean': 0.11279236944425666, 'max_index_z': 3.7267267883944513} |
| N5 compiled candidate draws p=0.5588 | True | {'mean_count': 1144.4572, 'expected': 1144.3231717533743, 'z_mean': 0.8435200127766117, 'max_index_z': 3.958498094799624} |
| N6 compiled learning run ng tau=None, seed 0 | True | {'objectives': [72.26308393545062, 63.40112704526391, 58.300588002777815, 54.060008724817585, 51.70564384093988, 50.36090181147448, 49.93648976806166]} |
| N6 compiled learning run bpm tau=0.1, seed 0 | True | {'objectives': [72.26308393545062, 64.95212754082957, 61.09855219371901, 57.2529940538741, 54.029422164922515, 51.57709481952702, 50.71173645770919]} |
| N7 NumPy truncated_ng K=294 vs ng tau=None, 500 updates | True | {'max_abs_difference': 1.1102230246251565e-16} |
| N7 compiled truncated_ng K=294 vs ng tau=None, 12,000 updates | True | {'final_objectives': [49.93648976806166, 49.93648976806166], 'relative_gap': 0.0, 'max_abs_prototype_difference': 2.949029909160572e-16} |
| N7 NumPy bpm_topk K=44 vs bpm tau=0.1, 500 updates | True | {'max_abs_difference': 2.220446049250313e-16} |
| N7 compiled bpm_topk K=44 vs bpm tau=0.1, 12,000 updates | True | {'final_objectives': [50.71173645770919, 50.71173645770919], 'relative_gap': 0.0, 'max_abs_prototype_difference': 4.440892098500626e-16} |
| N7 NumPy bpm_topk K=87 vs bpm tau=0.25, 500 updates | True | {'max_abs_difference': 2.220446049250313e-16} |
| N7 compiled bpm_topk K=87 vs bpm tau=0.25, 12,000 updates | True | {'final_objectives': [50.26148437277915, 50.26148437277915], 'relative_gap': 0.0, 'max_abs_prototype_difference': 3.226585665316861e-16} |
| N7 NumPy subsampled_ng_topk K=294 vs subsampled_ng tau=0.1, 500 updates | True | {'max_abs_difference': 1.1102230246251565e-16} |
| N7 compiled subsampled_ng_topk K=294 vs subsampled_ng tau=0.1, 12,000 updates | True | {'final_objectives': [48.89243631124947, 48.89243631124947], 'relative_gap': 0.0, 'max_abs_prototype_difference': 2.220446049250313e-16} |
| N7 NumPy subsampled_ng_topk K=294 vs subsampled_ng tau=0.25, 500 updates | True | {'max_abs_difference': 1.1102230246251565e-16} |
| N7 compiled subsampled_ng_topk K=294 vs subsampled_ng tau=0.25, 12,000 updates | True | {'final_objectives': [48.487680881836674, 48.487680881836674], 'relative_gap': 0.0, 'max_abs_prototype_difference': 2.220446049250313e-16} |
| N7 NumPy scale_corrected_subsampled_ng_topk K=294 vs scale_corrected_subsampled_ng tau=0.1, 500 updates | True | {'max_abs_difference': 8.881784197001252e-16} |
| N7 compiled scale_corrected_subsampled_ng_topk K=294 vs scale_corrected_subsampled_ng tau=0.1, 12,000 updates | True | {'final_objectives': [48.25884881692887, 48.25884881692887], 'relative_gap': 0.0, 'max_abs_prototype_difference': 4.440892098500626e-16} |
| N7 NumPy scale_corrected_subsampled_ng_topk K=294 vs scale_corrected_subsampled_ng tau=0.25, 500 updates | True | {'max_abs_difference': 6.661338147750939e-16} |
| N7 compiled scale_corrected_subsampled_ng_topk K=294 vs scale_corrected_subsampled_ng tau=0.25, 12,000 updates | True | {'final_objectives': [47.74907886829046, 47.74907886829046], 'relative_gap': 0.0, 'max_abs_prototype_difference': 4.440892098500626e-16} |

failures: none
elapsed: 38.6 s
