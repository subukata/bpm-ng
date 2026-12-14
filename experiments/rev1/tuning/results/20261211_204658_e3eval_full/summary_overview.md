# Overview: tuning 20261211_204658_e3eval_full

| problem | method | runs | diverged | median J(lambda=8) | q1 | q3 |
|---|---|---|---|---|---|---|
| birch1 | BPM-NG tau=0.1 | 32 | 0 | 0.0604761 | 0.0600632 | 0.0606967 |
| birch1 | Exact NG | 32 | 0 | 0.0598011 | 0.0593726 | 0.0600244 |
| birch1 | IPW-ODKM | 32 | 0 | 0.0611212 | 0.0607594 | 0.0615212 |
| birch1 | Scaled Sub-NG tau=0.1 | 32 | 0 | 0.0656902 | 0.0651142 | 0.0661226 |
| birch1 | Scaled Sub-NG tau=0.25 | 32 | 0 | 0.0643768 | 0.0636839 | 0.0646925 |
| birch1 | Truncated NG K=15 | 32 | 0 | 0.0602925 | 0.0599585 | 0.0606143 |
| birch1 | Truncated NG K=49 | 32 | 0 | 0.0598178 | 0.0594034 | 0.060049 |
| birch2 | BPM-NG tau=0.1 | 32 | 0 | 0.0152127 | 0.0151385 | 0.0152964 |
| birch2 | Exact NG | 32 | 0 | 0.014819 | 0.0147696 | 0.0148954 |
| birch2 | IPW-ODKM | 32 | 0 | 0.0162587 | 0.0161299 | 0.0164192 |
| birch2 | Scaled Sub-NG tau=0.1 | 32 | 0 | 0.0216246 | 0.0212243 | 0.022206 |
| birch2 | Scaled Sub-NG tau=0.25 | 32 | 0 | 0.0212068 | 0.0208045 | 0.0217314 |
| birch2 | Truncated NG K=15 | 32 | 0 | 0.0168368 | 0.0166287 | 0.0170324 |
| birch2 | Truncated NG K=49 | 32 | 0 | 0.0148331 | 0.0147776 | 0.0149013 |
| digits70k | BPM-NG tau=0.1 | 32 | 0 | 118.851 | 118.207 | 119.633 |
| digits70k | Exact NG | 32 | 0 | 115.265 | 114.496 | 115.88 |
| digits70k | IPW-ODKM | 32 | 0 | 122.97 | 122.534 | 123.828 |
| digits70k | Scaled Sub-NG tau=0.1 | 32 | 0 | 122.08 | 121.403 | 122.923 |
| digits70k | Scaled Sub-NG tau=0.25 | 32 | 0 | 118.246 | 117.592 | 119.076 |
| digits70k | Truncated NG K=15 | 32 | 0 | 116.009 | 115.237 | 116.6 |
| digits70k | Truncated NG K=49 | 32 | 0 | 115.284 | 114.503 | 115.894 |
| fashion70k | BPM-NG tau=0.1 | 32 | 0 | 87.1651 | 86.7074 | 87.9191 |
| fashion70k | Exact NG | 32 | 0 | 84.2246 | 83.7822 | 85.06 |
| fashion70k | IPW-ODKM | 32 | 0 | 90.4555 | 89.864 | 91.2855 |
| fashion70k | Scaled Sub-NG tau=0.1 | 32 | 0 | 90.189 | 89.632 | 90.7251 |
| fashion70k | Scaled Sub-NG tau=0.25 | 32 | 0 | 86.6896 | 86.1458 | 87.2903 |
| fashion70k | Truncated NG K=15 | 32 | 0 | 85.2055 | 84.7422 | 86.0795 |
| fashion70k | Truncated NG K=49 | 32 | 0 | 84.1896 | 83.7823 | 85.0614 |
| synthetic-large | BPM-NG tau=0.1 | 32 | 0 | 49.158 | 48.885 | 49.7955 |
| synthetic-large | BPM-NG tau=0.25 | 32 | 0 | 48.1057 | 47.7252 | 48.6969 |
| synthetic-large | Exact NG | 32 | 0 | 47.0351 | 46.6802 | 47.6904 |
| synthetic-large | Exact NG lambda_eff | 32 | 0 | 47.0563 | 46.6922 | 47.6711 |
| synthetic-large | IPW-ODKM | 32 | 0 | 51.9535 | 51.5741 | 52.5592 |
| synthetic-large | Scaled Sub-NG tau=0.1 | 32 | 0 | 47.2944 | 46.8523 | 47.8721 |
| synthetic-large | Scaled Sub-NG tau=0.25 | 32 | 0 | 46.7879 | 46.3215 | 47.284 |
| synthetic-large | Truncated NG K=15 | 32 | 0 | 47.8943 | 47.534 | 48.5873 |
| synthetic-large | Truncated NG K=49 | 32 | 0 | 47.2979 | 46.9257 | 47.9401 |
| worms_2 | BPM-NG tau=0.1 | 32 | 0 | 0.0914812 | 0.0887983 | 0.0940209 |
| worms_2 | Exact NG | 32 | 0 | 0.0903361 | 0.0876973 | 0.0931139 |
| worms_2 | IPW-ODKM | 32 | 0 | 0.0938718 | 0.0909191 | 0.0968161 |
| worms_2 | Scaled Sub-NG tau=0.1 | 32 | 0 | 0.109157 | 0.105165 | 0.112813 |
| worms_2 | Scaled Sub-NG tau=0.25 | 32 | 0 | 0.0990456 | 0.0954538 | 0.103202 |
| worms_2 | Truncated NG K=15 | 32 | 0 | 0.0919009 | 0.0891358 | 0.0936068 |
| worms_2 | Truncated NG K=49 | 32 | 0 | 0.090336 | 0.0877439 | 0.0931615 |
| worms_64 | BPM-NG tau=0.1 | 32 | 0 | 228.978 | 221.211 | 232.937 |
| worms_64 | Exact NG | 32 | 0 | 228.389 | 220.592 | 232.41 |
| worms_64 | IPW-ODKM | 32 | 0 | 229.709 | 221.925 | 233.703 |
| worms_64 | Scaled Sub-NG tau=0.1 | 32 | 0 | 228.901 | 221.123 | 232.911 |
| worms_64 | Scaled Sub-NG tau=0.25 | 32 | 0 | 228.523 | 220.762 | 232.742 |
| worms_64 | Truncated NG K=15 | 32 | 0 | 230.086 | 222.322 | 234.081 |
| worms_64 | Truncated NG K=49 | 32 | 0 | 228.424 | 220.624 | 232.476 |
