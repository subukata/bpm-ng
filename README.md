# bpm-ng

Code and saved results of the paper

> S. Ubukata, S. Nakagawa, A. Notsu, K. Honda, "Dropout *k*-means Meets Neural Gas: Conditionally Unbiased Updates
> with a Controllable Number of Distance Evaluations" (submitted for publication).

Neural Gas (NG) updates every prototype by its distance rank and therefore computes all prototype distances for
each input. The paper shows that an online, inverse-probability-weighted Dropout *k*-means (IPW-ODKM) has the exact
NG direction as its conditional mean, and proposes **Budgeted Partial Marginalization for Neural Gas (BPM-NG)**:
sample a candidate set, evaluate the distances to its members only, and average the remaining dropout randomness in
closed form. The conditional mean stays the exact NG direction for every candidate budget `tau` in `[0, 1]`
(`tau = 0`: IPW-ODKM, `tau = 1`: exact NG), and the mean-squared error of one update decreases with the budget.

This repository holds the code of all experiments of the paper and the saved results from which its figures and
tables were generated.

## Contents

| Path | Content |
|---|---|
| `example.py` | A short run of exact NG, IPW-ODKM, and BPM-NG with the code of the experiments |
| `experiments/estimators.py`, `experiments/learning.py` | NumPy implementations: one-step estimators at fixed states and online learning of all methods |
| `experiments/rev1/methods_numba.py` | Compiled (Numba) updates of all methods, including rank truncation and partial distance elimination; used for the reported times |
| `experiments/rev1/engine.py`, `runner.py`, `suite.py`, `real_data.py` | Problems, seeds, schedules, resumable runs, and loading of the benchmark datasets |
| `experiments/rev1/<theme>/run.py` | The experiments (see the table below); each run saves `config.json`, `env.json`, and one record per trial in `results/<run id>/` |
| `experiments/rev1/checks/` | Checks: exhaustive enumeration of the dropout masks against the closed forms, agreement of the NumPy and compiled implementations, reproduction of earlier runs |
| `experiments/rev1/figures/`, `tables/`, `supplement/` | Scripts that draw the figures and write the tables from the saved results; `figures/data/*.csv` holds the plotted values |
| `experiments/<theme>/` (outside `rev1/`) | Experiments of the first submission, kept unchanged: fixed-state validation, trajectories, prototype layouts |
| `tools/` | Process pinning and floating-point mode for the time measurements on Windows |

Results that the figures and tables of the paper use (run ids under `experiments/rev1/<theme>/results/`):

| Paper | Script | Saved results |
|---|---|---|
| Section 5.2, Figure 1 | `rev1/figures/fig_submitted_rerender.py` | `conditional_mean/results`, `conditional_mse/results`, `ablation_sensitivity/results` |
| Figures 2 and 3 | `rev1/figures/fig_submitted_rerender.py` | `online_learning/results`, `prototype_layout/results` |
| Figure 4 | `rev1/figures/fig_subng_comparison.py` | `efficiency/results/subsampled_target_distortion.csv`, `seeds32/20261211_164000_online_full` |
| Figure 5 | `rev1/figures/fig_runtime_scaling.py` | `timing/20261212_115745_night2_full` |
| Figure 6, Tables 2 and 3 | `rev1/figures/fig_speed_accuracy.py`, `rev1/tables/make_tables.py` | `seeds32/20261211_164229_large_full`, `realdata/20261211_184905_e2b_full`, `timing/20261212_115745_night2_full` |
| Table 4, Figure 7 | `rev1/tables/make_tables.py`, `rev1/figures/fig_time_to_target.py` | `tuning/20261211_163113_e3tune_full`, `20261212_131417_e3tune_add_full`, `20261212_145551_e3tune_wide_full` (searches), `20261212_150353_e3eval_wide_full` (evaluation), `20261212_160300_time_to_target` |
| Figure 8, Supplementary Section S5 | `rev1/figures/fig_lr_boundary.py` | `lr_stability/20261211_170711_e5_full` |
| Supplementary Sections S1 to S10 | `rev1/supplement/make_supplement.py` (its docstring lists the sources of each section) | `checks`, `tuning`, `realdata`, `lambda_tau`, `long_horizon`, `distributions`, `timing`, `candidate_counts` |

`experiments/rev1/tables/cited_values.json` and `experiments/rev1/supplement/supp_values.json` hold the values
that the text of the paper and of the supplementary material cites.

## Requirements

Python 3.11 or 3.12 with the packages of `experiments/rev1/requirements.txt` (NumPy 2.3.5, SciPy 1.17.0,
pandas 3.0.1, scikit-learn 1.8.0, Matplotlib 3.10.8, Numba 0.63.1, Optuna 4.7.0, and helpers). All commands run
from the repository root.

```
python -m venv .venv
.venv/Scripts/python -m pip install -r experiments/rev1/requirements.txt    # Linux, macOS: .venv/bin/python
python example.py
```

## Regenerating the figures and tables from the saved results

```
python -X utf8 -m experiments.rev1.tables.make_tables
python -X utf8 -m experiments.rev1.figures.fig_submitted_rerender
python -X utf8 -m experiments.rev1.figures.fig_subng_comparison
python -X utf8 -m experiments.rev1.figures.fig_runtime_scaling
python -X utf8 -m experiments.rev1.figures.fig_speed_accuracy
python -X utf8 -m experiments.rev1.figures.fig_time_to_target
python -X utf8 -m experiments.rev1.figures.fig_lr_boundary
python -X utf8 -m experiments.rev1.supplement.make_supplement
```

The outputs are written to `manuscript/` (tables as LaTeX `tabular` bodies, figures as PDF). The table of the
datasets in `make_supplement` reads the benchmark collection (next section).

## Running the experiments

The real datasets are not redistributed here. They are version 1.2.0 of the clustering benchmark collection of
M. Gagolewski (https://github.com/gagolews/clustering-data-v1): extract
`https://github.com/gagolews/clustering-data-v1/archive/refs/tags/v1.2.0.tar.gz` to `dataset/clustering-data-v1/`.
The synthetic data are generated by the code from recorded seeds, and the scikit-learn digits come with
scikit-learn.

Every experiment has the stages and scales given in the docstring of its `run.py`, for example

```
python -X utf8 -m experiments.rev1.seeds32.run --stage online --scale smoke
python -X utf8 -m experiments.rev1.checks.theory_check
```

A run writes a new folder `results/<date>_<time>_<stage>_<scale>/`; an interrupted run continues with
`--run-id`. The time measurements (`experiments/rev1/timing/`) pin each process to one logical processor and
are specific to the computer; the times in the paper were measured on an Intel Core i7-14700 under Windows 11.
The saved records store the paths of the commands relative to the repository root. Docstrings refer in places
to planning notes (`PLAN.md`, `revision01/...`) that are not part of this repository.

## License

MIT License (see `LICENSE`).
