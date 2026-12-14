# Lean update: equivalence with the submitted update

run-id: 20261212_151635_lean_equivalence

| check | passed |
|---|---|
| E1 one update, every method, 8 states x 3 draws | True |
| E2 600 updates ng tau=None K=None | True |
| E2 600 updates bpm tau=0.0 K=None | True |
| E2 600 updates bpm tau=0.1 K=None | True |
| E2 600 updates scale_corrected_subsampled_ng tau=0.25 K=None | True |
| E2 600 updates truncated_ng tau=None K=49 | True |
| E2 600 updates ipw_odkm tau=None K=None | True |
| E3 large seed0 Exact NG: lean run equals submitted run | True |
| E3 large seed0 BPM-NG tau=0.1: lean run equals submitted run | True |
| E3 large seed0 Truncated NG K=49: lean run equals submitted run | True |
| E3 online synthetic seed0 IPW-ODKM: lean run equals submitted run | True |
| E3 online synthetic seed0 BPM-NG tau=0.25: lean run equals submitted run | True |
| E3 online synthetic seed0 Exact NG: lean run equals submitted run | True |
| E3 online digits seed0 IPW-ODKM: lean run equals submitted run | True |
| E3 online digits seed0 BPM-NG tau=0.25: lean run equals submitted run | True |
| E3 online digits seed0 Exact NG: lean run equals submitted run | True |

failures: none
elapsed: 49.4 s
