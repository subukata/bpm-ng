"""Method lists, problem lists and unit builders shared by the theme scripts (experiments/PLAN.md, section 5).

The lists follow the plan; each theme script (rev1/<theme>/run.py) only chooses them and calls runner.run.
"""
from __future__ import annotations

from experiments.rev1 import real_data
from experiments.rev1.engine import LAMBDA, effective_scale, trial

LAMBDA_EFF = effective_scale(0.25)  # 24.666 (Scaled Sub-NG at tau = 0.25, the submitted Eq. (41))
EVALUATION_SEEDS = tuple(range(32))
VALIDATION_SEEDS = (5000, 5001)
UPDATES = {"digits70k": 52500, "fashion70k": 52500, "worms_64": 78750, "birch1": 75000, "birch2": 75000,
           "worms_2": 79200}  # one pass over the training part (75%)
DIMENSIONS = {"digits70k": 784, "fashion70k": 784, "worms_64": 64, "birch1": 2, "birch2": 2, "worms_2": 2}
TRUNCATION_K = (15, 25, 49, 73)  # Rovetta and Zunino's 15; Choy and Siu's floor(r lambda) + 1, r = 3, 6, 9


def online_methods() -> list[dict]:
    """The submitted C=32 online list (experiments/online_learning/run.py) plus the truncation K = 15, 25 (E1)."""
    from experiments.online_learning.run import METHODS

    out = [trial(method, tau=tau) for _, method, tau in METHODS]
    out += [trial("truncated_ng", top_k=k) for k in (15, 25)]
    return out


def large_methods() -> list[dict]:
    """The submitted C=2048 list (experiments/large_scale_learning/run.py, with Exact NG lambda_eff) plus Sub-NG and
    Scaled Sub-NG at tau = 0.1 and the truncation (E1)."""
    from experiments.large_scale_learning.run import METHODS

    out = []
    for label, method, tau, scale in METHODS:
        out.append(trial(method, tau=tau, lam=scale, label="Exact NG lambda_eff" if scale != LAMBDA else None))
    out += [trial("subsampled_ng", tau=0.1), trial("scale_corrected_subsampled_ng", tau=0.1)]
    out += [trial("truncated_ng", top_k=k) for k in TRUNCATION_K]
    return out


def c32_methods() -> list[dict]:
    """E2a and E8: BPM-NG, Sub-NG and Scaled Sub-NG at tau in {0, 0.25, 0.5, 0.75, 1} and the truncation K = 15,
    25 (C = 32: K >= 32 is exact NG).  BPM-NG at tau = 1 is exact NG (the reference of the matched distance)."""
    taus = (1.0, 0.0, 0.25, 0.5, 0.75)
    out = [trial("bpm", tau=t) for t in taus]
    out += [trial("subsampled_ng", tau=t) for t in taus]
    out += [trial("scale_corrected_subsampled_ng", tau=t) for t in taus]
    out += [trial("truncated_ng", top_k=k) for k in (15, 25)]
    return out


def e2b_methods() -> list[dict]:
    out = [trial("ng")]
    out += [trial("bpm", tau=t) for t in (0.0, 0.05, 0.1, 0.25, 0.5, 1.0)]
    out += [trial(m, tau=t) for m in ("subsampled_ng", "scale_corrected_subsampled_ng") for t in (0.1, 0.25)]
    out += [trial("truncated_ng", top_k=k) for k in TRUNCATION_K]
    return out


def e3_methods(synthetic: bool) -> list[dict]:
    """E3: exact NG, BPM-NG tau = 0.1, Scaled Sub-NG tau = 0.1 and 0.25, truncation K = 15 and 49, IPW-ODKM; on the
    synthetic problem also BPM-NG tau = 0.25 and exact NG at lambda_eff (E12).  Sub-NG is not tuned (it is Scaled
    Sub-NG with the learning rate times q, T8); lambda is not tuned.  BPM-NG tau = 0.25 on the real data sets is added
    by tuning/run.py (e3tune_add, e3eval_add; 2026-12-12)."""
    out = [trial("ng"), trial("bpm", tau=0.1), trial("scale_corrected_subsampled_ng", tau=0.1),
           trial("scale_corrected_subsampled_ng", tau=0.25), trial("truncated_ng", top_k=15),
           trial("truncated_ng", top_k=49), trial("ipw_odkm")]
    if synthetic:
        out += [trial("bpm", tau=0.25), trial("ng", lam=LAMBDA_EFF, label="Exact NG lambda_eff")]
    return out


def cost(spec: dict, updates: int, dimension: int, n_prototypes: int = 2048) -> float:
    """A rough cost (for ordering the units, longest first): distances computed plus the ranking."""
    from experiments.estimators import candidate_probability, retention_probability

    method, tau = spec["method"], spec["tau"]
    if method in ("ng", "truncated_ng", "okm"):
        fraction = 1.0
    elif method in ("ipw_odkm", "odkm"):
        fraction = retention_probability(spec["lam"])
    else:
        fraction = candidate_probability(spec["lam"], float(tau))
    return updates * n_prototypes * fraction * (dimension + 8) * 1e-9


def real_problem(name: str, seed: int) -> dict:
    return {"family": "real", "name": name, "seed": seed}


def large_problems() -> list[str]:
    return list(real_data.LARGE)
