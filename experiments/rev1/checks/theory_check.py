"""Numerical audit of the theory of the submitted manuscript (revision 1; revision01/THEORY_AUDIT_JA.md).

The statements are checked in three independent ways.

Exact expectations (every mask enumerated; ranks computed from the distances by the paper's definition, equal
distances resolved by prototype index; a generic state and a state with tied distances):
  X1  Theorem 1: the IPW-ODKM conditional mean is exp(-r/lambda) for every prototype, and the conditional MSE is
      Eq. (ipw-odkm-conditional-mse).
  X2  Corollary 1: for every input, E_S[DKM loss] = p_keep * sum_c exp(-r_c/lambda) ||x - v_c||^2.
  X3  Appendix A.2: the two-stage mask (candidates with p_cand, then retention with p_cond) has the distribution of the
      Bernoulli(p_keep) mask; BPM-NG is the conditional expectation of the two-stage IPW-ODKM given the candidates
      (Eq. conditional-mc-estimator); E_IPW = E_BPM + R (Eq. conditional-mse-decomposition).
  X4  Theorem 2: the BPM-NG conditional mean is exp(-r/lambda) and the MSE is Eq. (total-direction-mse) for every tau;
      the MSE decreases strictly over the tau grid; the largest coefficient is 1/p_cand (Eq.
      maximum-effective-learning-rate).
  X5  Theorem 2 endpoints (Eq. marginalization-endpoints): at tau = 0 the BPM-NG coefficient vector equals the
      IPW-ODKM vector mask by mask; at tau = 1 it equals the NG coefficients with probability one.
  X6  Proposition (Sub-NG): moments q a^r and q b^r, squared bias and variance (Eqs. subsampled-squared-bias,
      subsampled-variance), mean q exp(-r/lambda_eff) (Eq. subsampled-effective-scale), Scaled Sub-NG mean
      exp(-r/lambda_eff).
Closed forms on grids:
  F1  Theorems 2 and 3: the MSE decreases strictly in tau (401 points); d/dq log(beta^r/q) = -1/q - r k^2/(q^2 beta)
      (central differences); beta - p_drop^2 = k^2 (1 - q)/q >= 0.
  F2  lambda_eff > lambda for q < 1, and lambda_eff > -1/log(1 - q) (the planned remark T6).
  F3  Eqs. (requested-budget), (realized-budget): m(tau(m_target)) = min(max(m_target, C p_keep), C).
  F4  Eq. (large-lambda-candidate-probabilities): |lambda^2 (p_keep - 1/lambda) + 1/2| <= 1/lambda and
      |lambda^2 (p_cand - tau - (1 - tau)/lambda) + (1 - tau)/2| <= 1/lambda.
  F5  Proposition (expected cost): E[M log(1+M)] = m E[log(2+Y)] <= m log(2+m), by exact binomial sums.
Monte Carlo on the implementations (one fixed state, C = 40, d = 3, learning rate 1; the coefficient of each row is
recovered from the update; z-scores of the per-prototype first and second moments against the closed forms, with the
fourth moment for the spread, and of the MSE; a moment is tested where its effective number of draws (m1^2/m2, m2^2/m4 times the draws) is >= 1000;
|z| <= 5 required):
  M1  learning.online_step_lean (the update of the learning runs; bitwise online_step, checks/lean_equivalence.py)
  M2  rev1/methods_numba.update_draw (the compiled update)
  methods: IPW-ODKM, BPM-NG tau in {0, 0.1, 0.25, 0.5}, Sub-NG and Scaled Sub-NG at tau = 0.25, for lambda = 8 (and
  lambda = 2 for M2); BPM-NG at lambda = 2, tau = 0.1 with and without the precision cut (K' = 19 < C).
Planned additions (revision01/PLAN.md, section 4; pre-checks before the proofs are written):
  P1  T2: thinning A(tau') with probability p_cand(tau)/p_cand(tau') gives the law of A(tau), and
      E[BPM(tau) | A(tau')] = BPM(tau') (exact enumeration).
  P2  T6: lambda_eff/lambda -> 1 as q -> 1 and lambda_eff/(-1/log(1-q)) -> 1 as lambda -> 0.
  P3  T4: the candidate-count tail quoted in the plan (C = 2048, lambda = 8, tau = 0.1).
  P4  uniqueness: the only coefficient 1{c in A} g(r^A_c) that is unbiased for every rank is BPM-NG's; it is
      nonnegative iff q >= p_keep (exact rationals).
  P5  equivalence: Scaled Sub-NG(lambda', q) = BPM-NG(lambda_eff(lambda', q), tau') coefficient by coefficient, and on
      the learning update (the same draws give the same prototypes); Sub-NG = Scaled Sub-NG with the rate times q.
  P6  T1: with eta = c p_cand no BPM-NG step expands the distance to the input for c <= 2, the iterates stay in the
      ball of radius max(M0, R max(1, c/(2-c))) for c < 2, and steps expand for c = 4.
  P7  T4: the bias of redrawing at a cap is at most pi/(q(1-pi)); thinning updates with probability rho keeps the
      mean and gives MSE_rho = (MSE + |G|^2)/rho - |G|^2.

Run from the repository root:  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.checks.theory_check
Writes experiments/rev1/checks/results/<run-id>/: env.json, checks.jsonl, summary.md.
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment

single_thread_environment()

import argparse  # noqa: E402
import cmath  # noqa: E402
import itertools  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from fractions import Fraction  # noqa: E402

import numpy as np  # noqa: E402
from numba import njit  # noqa: E402
from scipy.stats import binom  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

from experiments.config import MASTER_SEED  # noqa: E402
from experiments.estimators import candidate_probability, retention_probability  # noqa: E402
from experiments.learning import online_step_lean  # noqa: E402
from experiments.rev1.common import EXPERIMENTS, JsonlWriter, environment, new_run_id, write_json  # noqa: E402
from experiments.rev1.methods_numba import bpm_cut, buffers, parameters, seed_numba, update_draw  # noqa: E402

RESULTS = EXPERIMENTS / "rev1" / "checks" / "results"
EXACT_TOLERANCE = 1e-12
Z_LIMIT = 5.0
MIN_EFFECTIVE_DRAWS = 1000.0
EXACT_PROTOTYPES = 10
TWO_STAGE_PROTOTYPES = 8
EXACT_LAMBDAS = (0.5, 2.0, 8.0, 32.0)
EXACT_TAUS = (0.0, 0.1, 0.25, 0.5, 0.9, 1.0)
MC_PROTOTYPES = 40
MC_DIMENSION = 3


# ----------------------------------------------------------------------------------------------------------------
# Exact expectations
# ----------------------------------------------------------------------------------------------------------------

def probabilities(neighborhood_scale: float, tau: float = 0.0) -> tuple[float, float, float]:
    """p_keep and p_drop (Eq. base-survival) and p_cand(tau) (Eq. candidate-probability; exactly 1 at tau = 1)."""
    keep = -math.expm1(-1.0 / neighborhood_scale)
    drop = math.exp(-1.0 / neighborhood_scale)
    cand = 1.0 if tau == 1.0 else keep + tau * drop
    return keep, drop, cand


def exact_states(n: int) -> list[tuple[str, np.ndarray]]:
    """Squared distances from one input to n prototypes: a generic state, and one where two pairs coincide."""
    rng = np.random.default_rng(MASTER_SEED + 7300 + n)
    x = rng.normal(size=3)
    prototypes = rng.normal(size=(n, 3))
    tied = prototypes.copy()
    tied[n - 1] = tied[0]
    tied[n - 2] = tied[3]
    states = []
    for name, matrix in (("generic", prototypes), ("tied", tied)):
        difference = x - matrix
        states.append((name, np.einsum("ij,ij->i", difference, difference)))
    return states


def precedence(squared: np.ndarray) -> np.ndarray:
    """before[a, c] = 1 if prototype a precedes c: smaller distance, or the same distance and a smaller index."""
    index = np.arange(squared.size)
    before = (squared[:, None] < squared[None, :]) | (
        (squared[:, None] == squared[None, :]) & (index[:, None] < index[None, :])
    )
    return before.astype(np.int64)


def subsets(n: int) -> np.ndarray:
    """Every subset of n prototypes as rows of a boolean matrix; row index = sum of 2**c over members c."""
    codes = np.arange(2**n)[:, None]
    return ((codes >> np.arange(n)[None, :]) & 1).astype(bool)


def bernoulli_probabilities(masks: np.ndarray, p: float) -> np.ndarray:
    return np.prod(np.where(masks, p, 1.0 - p), axis=1)


def ranks_within(masks: np.ndarray, before: np.ndarray) -> np.ndarray:
    """Number of members of each set that precede each prototype (Eq. candidate-rank for members)."""
    return masks.astype(np.int64) @ before


def ipw_coefficients(masks: np.ndarray, ranks: np.ndarray, keep: float) -> np.ndarray:
    return np.where(masks & (ranks == 0), 1.0 / keep, 0.0)


def bpm_coefficients(masks: np.ndarray, ranks: np.ndarray, keep: float, cand: float) -> np.ndarray:
    return np.where(masks, (1.0 / cand) * (1.0 - keep / cand) ** ranks, 0.0)


def sub_coefficients(masks: np.ndarray, ranks: np.ndarray, drop: float) -> np.ndarray:
    return np.where(masks, drop**ranks, 0.0)


def gap(value, reference, scale=None) -> float:
    """Largest |value - reference| / scale (scale: max(|value|, |reference|) by default)."""
    value = np.asarray(value, float)
    reference = np.asarray(reference, float)
    if scale is None:
        scale = np.maximum(np.abs(value), np.abs(reference))
    scale = np.maximum(np.asarray(scale, float), np.finfo(float).tiny)
    return float(np.max(np.abs(value - reference) / scale))


def exact_checks(record) -> None:
    n = EXACT_PROTOTYPES
    masks = subsets(n)
    for state_name, squared in exact_states(n):
        before = precedence(squared)
        ranks = before.sum(axis=0)
        within = ranks_within(masks, before)
        empty = ~masks.any(axis=1)
        for lam in EXACT_LAMBDAS:
            keep, drop, _ = probabilities(lam)
            ng = np.exp(-ranks / lam)
            label = f"{state_name}, lambda={lam}"

            # X1: Theorem 1
            prob = bernoulli_probabilities(masks, keep)
            coefficients = ipw_coefficients(masks, within, keep)
            mean = prob @ coefficients
            second = prob @ coefficients**2
            mse = prob @ ((coefficients - ng) ** 2 @ squared)
            second_formula = drop**ranks / keep
            mse_formula = squared @ (drop**ranks / keep - drop ** (2 * ranks))
            gaps = {"mean": gap(mean, ng), "second_moment": gap(second, second_formula),
                    "mse": gap(mse, mse_formula, squared @ second_formula)}
            record({"check": f"X1 Theorem 1 IPW-ODKM mean and MSE ({label})", "gaps": gaps,
                    "mse": mse, "mse_formula": mse_formula,
                    "passed": max(gaps.values()) <= EXACT_TOLERANCE})

            # X2: Corollary 1 (the factor 1/2 and the expectation over x are common to both sides)
            losses = np.where(masks, squared[None, :], np.inf).min(axis=1)
            losses[empty] = 0.0
            dkm = prob @ losses
            ng_energy = keep * (np.exp(-ranks / lam) @ squared)
            record({"check": f"X2 Corollary 1 DKM loss = p_keep x NG energy ({label})",
                    "dkm": dkm, "p_keep_ng": ng_energy, "gap": gap(dkm, ng_energy),
                    "passed": gap(dkm, ng_energy) <= EXACT_TOLERANCE})

            # X4, X5: Theorem 2 and its endpoints; X6: Sub-NG
            bpm_mse = []
            for tau in EXACT_TAUS:
                _, _, cand = probabilities(lam, tau)
                prob = bernoulli_probabilities(masks, cand)
                coefficients = bpm_coefficients(masks, within, keep, cand)
                mean = prob @ coefficients
                second = prob @ coefficients**2
                mse = prob @ ((coefficients - ng) ** 2 @ squared)
                beta = 1.0 - cand + (cand - keep) ** 2 / cand
                second_formula = beta**ranks / cand
                mse_formula = squared @ (second_formula - drop ** (2 * ranks))
                largest = coefficients[prob > 0].max()
                gaps = {"mean": gap(mean, ng), "second_moment": gap(second, second_formula),
                        "mse": gap(mse, mse_formula, squared @ second_formula),
                        "largest_coefficient": gap(largest, 1.0 / cand)}
                bpm_mse.append(mse)
                record({"check": f"X4 Theorem 2 BPM-NG mean and MSE ({label}, tau={tau})", "gaps": gaps,
                        "mse": mse, "mse_formula": mse_formula,
                        "passed": max(gaps.values()) <= EXACT_TOLERANCE})
                if tau == 0.0:
                    difference = float(np.max(np.abs(coefficients - ipw_coefficients(masks, within, keep))))
                    record({"check": f"X5 tau=0: BPM-NG = IPW-ODKM mask by mask ({label})",
                            "max_abs_difference": difference, "passed": difference == 0.0})
                if tau == 1.0:
                    full = int(np.flatnonzero(prob > 0)[0]) if np.count_nonzero(prob > 0) == 1 else -1
                    coefficient_gap = gap(coefficients[full], ng) if full >= 0 else float("inf")
                    record({"check": f"X5 tau=1: BPM-NG = NG coefficients with probability one ({label})",
                            "single_mask": full == 2**n - 1, "gap": coefficient_gap,
                            "passed": full == 2**n - 1 and coefficient_gap <= EXACT_TOLERANCE})

                q = cand
                sub = sub_coefficients(masks, within, drop)
                sub_mean = prob @ sub
                sub_second = prob @ sub**2
                a = 1.0 - q + q * drop
                b = 1.0 - q + q * drop**2
                effective = -1.0 / math.log(a)
                bias_formula = squared @ (q * a**ranks - drop**ranks) ** 2
                variance_formula = squared @ (q * b**ranks - q**2 * a ** (2 * ranks))
                scale = squared @ np.maximum(q * b**ranks, ng**2)
                variance = prob @ ((sub - sub_mean) ** 2 @ squared)
                sub_mse = prob @ ((sub - ng) ** 2 @ squared)
                gaps = {"mean": gap(sub_mean, q * a**ranks), "second_moment": gap(sub_second, q * b**ranks),
                        "squared_bias": gap(squared @ (sub_mean - ng) ** 2, bias_formula, scale),
                        "variance": gap(variance, variance_formula, scale),
                        "mse": gap(sub_mse, bias_formula + variance_formula, scale),
                        "mean_is_q_ng_lambda_eff": gap(sub_mean, q * np.exp(-ranks / effective)),
                        "scaled_mean_is_ng_lambda_eff": gap(sub_mean / q, np.exp(-ranks / effective))}
                record({"check": f"X6 Sub-NG moments, bias, variance, lambda_eff ({label}, q=p_cand({tau}))",
                        "gaps": gaps, "lambda_eff": effective,
                        "passed": max(gaps.values()) <= EXACT_TOLERANCE})
            decreasing = bool(np.all(np.diff(bpm_mse) < 0))
            record({"check": f"X4 BPM-NG MSE decreases strictly over tau={list(EXACT_TAUS)} ({label})",
                    "mse": bpm_mse, "passed": decreasing})

    # X3: the two-stage construction of Appendix B
    n = TWO_STAGE_PROTOTYPES
    stages = np.array(list(itertools.product((0, 1, 2), repeat=n)))  # 0 not a candidate, 1 dropped, 2 retained
    candidates = stages >= 1
    retained = stages == 2
    weights = 1 << np.arange(n)
    candidate_codes = candidates.astype(np.int64) @ weights
    retained_codes = retained.astype(np.int64) @ weights
    for state_name, squared in exact_states(n):
        before = precedence(squared)
        ranks = before.sum(axis=0)
        within_candidates = ranks_within(candidates, before)
        within_retained = ranks_within(retained, before)
        for lam in EXACT_LAMBDAS:
            keep, drop, _ = probabilities(lam)
            ng = np.exp(-ranks / lam)
            for tau in EXACT_TAUS:
                _, _, cand = probabilities(lam, tau)
                cond = keep / cand
                prob = np.prod(np.select([stages == 0, stages == 1, stages == 2],
                                         [1.0 - cand, cand * (1.0 - cond), cand * cond]), axis=1)
                retained_law = np.bincount(retained_codes, weights=prob, minlength=2**n)
                bernoulli_law = bernoulli_probabilities(subsets(n), keep)
                ipw = ipw_coefficients(retained, within_retained, keep)
                bpm = bpm_coefficients(candidates, within_candidates, keep, cand)
                candidate_law = np.bincount(candidate_codes, weights=prob, minlength=2**n)
                conditional = np.stack([np.bincount(candidate_codes, weights=prob * ipw[:, c], minlength=2**n)
                                        for c in range(n)], axis=1)
                possible = candidate_law > 0
                conditional = conditional[possible] / candidate_law[possible, None]
                bpm_by_candidates = np.zeros((2**n, n))
                bpm_by_candidates[candidate_codes] = bpm
                error_ipw = prob @ ((ipw - ng) ** 2 @ squared)
                error_bpm = prob @ ((bpm - ng) ** 2 @ squared)
                removed = prob @ ((ipw - bpm) ** 2 @ squared)
                gaps = {"retained_law": gap(retained_law, bernoulli_law, 1.0),
                        "bpm_is_conditional_mean": gap(conditional, bpm_by_candidates[possible], 1.0 / keep),
                        "decomposition": gap(error_ipw, error_bpm + removed),
                        "ipw_mse_theorem1": gap(error_ipw, squared @ (drop**ranks / keep - drop ** (2 * ranks)))}
                record({"check": f"X3 two-stage mask, BPM-NG = E[IPW | A], E_IPW = E_BPM + R "
                                 f"({state_name}, lambda={lam}, tau={tau})",
                        "gaps": gaps, "e_ipw": error_ipw, "e_bpm": error_bpm, "removed": removed,
                        "passed": max(gaps.values()) <= EXACT_TOLERANCE})


# ----------------------------------------------------------------------------------------------------------------
# Closed forms on grids
# ----------------------------------------------------------------------------------------------------------------

def grid_checks(record) -> None:
    rng = np.random.default_rng(MASTER_SEED + 7400)
    n = 64
    squared = np.sort(rng.chisquare(3, size=n))
    ranks = np.arange(n)

    # F1
    taus = np.linspace(0.0, 1.0, 401)
    worst = {"decreasing": True, "tau0_gap": 0.0, "tau1_relative": 0.0, "derivative_gap": 0.0, "beta_gap": 0.0}
    for lam in np.geomspace(0.25, 200.0, 25):
        keep, drop, _ = probabilities(float(lam))
        cand = keep + taus * drop
        cand[-1] = 1.0
        beta = 1.0 - cand + (cand - keep) ** 2 / cand
        mse = (beta[:, None] ** ranks[None, :] / cand[:, None] - drop ** (2 * ranks)[None, :]) @ squared
        worst["decreasing"] &= bool(np.all(np.diff(mse) < 0))
        ipw = squared @ (drop**ranks / keep - drop ** (2 * ranks))
        worst["tau0_gap"] = max(worst["tau0_gap"], gap(mse[0], ipw))
        worst["tau1_relative"] = max(worst["tau1_relative"], abs(mse[-1]) / mse[0])
        worst["beta_gap"] = max(worst["beta_gap"],
                                gap(beta - drop**2, keep**2 * (1.0 - cand) / cand, beta))
        for r in (0, 1, 5, 20, 63):
            for q in np.linspace(keep + 0.01 * drop, 1.0 - 0.01 * drop, 50):
                # complex-step derivative of log(beta(q)^r / q): no subtractive cancellation
                z = complex(q, 1e-30)
                numeric = (r * cmath.log(1.0 - 2.0 * keep + keep * keep / z) - cmath.log(z)).imag / 1e-30
                b = 1.0 - 2.0 * keep + keep * keep / q
                formula = -1.0 / q - r * keep * keep / (q * q * b)
                worst["derivative_gap"] = max(worst["derivative_gap"], gap(numeric, formula))
    record({"check": "F1 Theorems 2-3: MSE strictly decreasing in tau (25 lambdas x 401 taus), endpoints, "
                     "derivative of log second moment, beta - p_drop^2 = k^2(1-q)/q",
            "worst": worst,
            "passed": worst["decreasing"] and worst["tau0_gap"] <= 1e-12 and worst["tau1_relative"] <= 1e-12
            and worst["derivative_gap"] <= 1e-12 and worst["beta_gap"] <= 1e-12})

    # F2
    lambdas = np.geomspace(0.05, 1000.0, 41)[:, None]
    qs = np.linspace(0.001, 0.999, 999)[None, :]
    keep = -np.expm1(-1.0 / lambdas)
    effective = -1.0 / np.log1p(-qs * keep)
    floor = -1.0 / np.log1p(-qs)
    record({"check": "F2 lambda_eff > lambda and lambda_eff > -1/log(1-q) (41 lambdas x 999 q)",
            "min_ratio_to_lambda": float(np.min(effective / lambdas)),
            "min_ratio_to_floor": float(np.min(effective / floor)),
            "passed": bool(np.all(effective > lambdas) and np.all(effective > floor))})

    # F3
    count = 1000
    worst_budget = 0.0
    for lam in EXACT_LAMBDAS:
        keep, drop, _ = probabilities(lam)
        for target in np.linspace(0.0, 1.5 * count, 301):
            tau = min(max((target / count - keep) / drop, 0.0), 1.0)
            realized = count * (keep + tau * drop)
            expected = min(max(target, count * keep), count)
            worst_budget = max(worst_budget, gap(realized, expected))
    record({"check": "F3 requested budget gives the clipped budget (4 lambdas x 301 targets)",
            "worst_gap": worst_budget, "passed": worst_budget <= 1e-12})

    # F4
    rows = []
    passed = True
    for lam in (1e1, 1e2, 1e3, 1e4, 1e5):
        keep = -math.expm1(-1.0 / lam)
        keep_term = lam**2 * (keep - 1.0 / lam)
        row = {"lambda": lam, "keep_term": keep_term}
        passed &= abs(keep_term + 0.5) <= 1.0 / lam
        for tau in (0.1, 0.25, 0.5):
            cand = keep + tau * (1.0 - keep)
            cand_term = lam**2 * (cand - tau - (1.0 - tau) / lam)
            row[f"cand_term_tau{tau}"] = cand_term
            passed &= abs(cand_term + (1.0 - tau) / 2.0) <= 1.0 / lam
        rows.append(row)
    record({"check": "F4 large-lambda expansions of p_keep and p_cand (remainders O(lambda^-2))",
            "rows": rows, "passed": bool(passed)})

    # F5
    worst_identity = 0.0
    bound_holds = True
    for size in (8, 64, 512, 4096):
        for p in (0.01, 0.1, 0.5, 0.9):
            k = np.arange(size + 1)
            lhs = float(binom.pmf(k, size, p) @ (k * np.log1p(k)))
            mean = size * p
            rhs = mean * float(binom.pmf(np.arange(size), size - 1, p) @ np.log(2.0 + np.arange(size)))
            worst_identity = max(worst_identity, gap(lhs, rhs))
            bound_holds &= lhs <= mean * math.log(2.0 + mean) * (1.0 + 1e-12)
    record({"check": "F5 size-bias identity and the ranking-cost bound (4 C x 4 p, exact sums)",
            "worst_identity_gap": worst_identity, "bound_holds": bool(bound_holds),
            "passed": worst_identity <= 1e-12 and bool(bound_holds)})


# ----------------------------------------------------------------------------------------------------------------
# Monte Carlo on the implementations
# ----------------------------------------------------------------------------------------------------------------

def monte_carlo_state() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(MASTER_SEED + 7000)
    x = rng.normal(size=MC_DIMENSION)
    prototypes = rng.normal(size=(MC_PROTOTYPES, MC_DIMENSION))
    displacement = x - prototypes
    squared = np.einsum("ij,ij->i", displacement, displacement)
    if np.min(np.diff(np.sort(squared))) < 1e-9:
        raise RuntimeError("near-tied distances in the Monte Carlo state")
    ranks = precedence(squared).sum(axis=0)
    return x, prototypes, displacement, squared, ranks


def closed_moments(method: str, lam: float, tau: float | None, ranks: np.ndarray) -> list[np.ndarray]:
    """E[h^j] for j = 1, 2, 4 of the coefficient of each prototype."""
    keep, drop, cand = probabilities(lam, 0.0 if tau is None else tau)
    r = ranks.astype(float)
    if method == "ipw_odkm":
        return [drop**r, drop**r / keep, drop**r / keep**3]
    if method in ("bpm", "bpm_topk"):
        rho = 1.0 - keep / cand
        return [(1.0 - cand + cand * rho**j) ** r / cand ** (j - 1) for j in (1, 2, 4)]
    if method == "subsampled_ng":
        return [cand * (1.0 - cand + cand * drop**j) ** r for j in (1, 2, 4)]
    if method == "scale_corrected_subsampled_ng":
        return [cand ** (1 - j) * (1.0 - cand + cand * drop**j) ** r for j in (1, 2, 4)]
    raise ValueError(method)


@njit(cache=False)
def _numba_accumulate(start, x, code, p, first, ratio, k, cand, distances, top_d, top_i, draws, displacement,
                      squared, target, sums, errors):
    n, d = start.shape
    prototypes = np.empty_like(start)
    for _ in range(draws):
        for c in range(n):
            for j in range(d):
                prototypes[c, j] = start[c, j]
        update_draw(prototypes, x, 1.0, code, p, first, ratio, k, cand, distances, top_d, top_i)
        error = 0.0
        for c in range(n):
            projection = 0.0
            for j in range(d):
                projection += (prototypes[c, j] - start[c, j]) * displacement[c, j]
            h = projection / squared[c]
            h2 = h * h
            sums[0, c] += h
            sums[1, c] += h2
            sums[2, c] += h2 * h2
            deviation = h - target[c]
            error += squared[c] * deviation * deviation
        errors[0] += error
        errors[1] += error * error


def numpy_sums(start, x, displacement, squared, target, method, lam, tau, top_k, draws, seed):
    rng = np.random.default_rng(seed)
    coefficients = np.empty((draws, start.shape[0]))
    prototypes = np.empty_like(start)
    for s in range(draws):
        prototypes[...] = start
        online_step_lean(prototypes, x, 1.0, lam, method, rng, tau=tau, top_k=top_k)
        coefficients[s] = np.einsum("ij,ij->i", prototypes - start, displacement)
    coefficients /= squared
    errors = ((coefficients - target) ** 2) @ squared
    sums = np.stack([coefficients.sum(axis=0), (coefficients**2).sum(axis=0), (coefficients**4).sum(axis=0)])
    return sums, np.array([errors.sum(), (errors**2).sum()])


def numba_sums(start, x, displacement, squared, target, method, lam, tau, top_k, draws, seed):
    setting = parameters(method, lam, tau, top_k)
    cand, distances, top_d, top_i = buffers(start.shape[0], top_k)
    seed_numba(seed)
    sums = np.zeros((3, start.shape[0]))
    errors = np.zeros(2)
    _numba_accumulate(start, x, setting["code"], setting["p"], setting["first"], setting["ratio"], setting["k"],
                      cand, distances, top_d, top_i, draws, displacement, squared, target, sums, errors)
    return sums, errors


def z_scores(sums, errors, moments, squared, target, draws) -> dict:
    m1, m2, m4 = moments
    mean, second = sums[0] / draws, sums[1] / draws
    spread1 = m2 - m1**2
    spread2 = m4 - m2**2
    use1 = (draws * m1**2 / m2 >= MIN_EFFECTIVE_DRAWS) & (spread1 > 0)
    use2 = (draws * m2**2 / m4 >= MIN_EFFECTIVE_DRAWS) & (spread2 > 0)
    z1 = (mean[use1] - m1[use1]) / np.sqrt(spread1[use1] / draws)
    z2 = (second[use2] - m2[use2]) / np.sqrt(spread2[use2] / draws)
    mse_theory = float(squared @ (m2 - 2.0 * target * m1 + target**2))
    mse_mean = errors[0] / draws
    mse_spread = errors[1] / draws - mse_mean**2
    z_mse = (mse_mean - mse_theory) / math.sqrt(mse_spread / draws)
    if z1.size == 0 or z2.size == 0:
        raise RuntimeError("no moment has enough effective draws: increase the draws")
    largest = max(np.max(np.abs(z1)), np.max(np.abs(z2)), abs(z_mse))
    return {"mean_tests": int(use1.sum()), "max_abs_z_mean": float(np.max(np.abs(z1))),
            "rms_z_mean": float(np.sqrt(np.mean(z1**2))),
            "second_tests": int(use2.sum()), "max_abs_z_second": float(np.max(np.abs(z2))),
            "rms_z_second": float(np.sqrt(np.mean(z2**2))),
            "mse_theory": mse_theory, "mse_empirical": float(mse_mean), "z_mse": float(z_mse),
            "passed": bool(largest <= Z_LIMIT)}


def monte_carlo_configurations(lambdas: tuple[float, ...]) -> list[tuple[str, float, float | None, int | None]]:
    configurations = []
    for lam in lambdas:
        configurations.append(("ipw_odkm", lam, None, None))
        for tau in (0.0, 0.1, 0.25, 0.5):
            configurations.append(("bpm", lam, tau, None))
        configurations.append(("subsampled_ng", lam, 0.25, None))
        configurations.append(("scale_corrected_subsampled_ng", lam, 0.25, None))
    configurations.append(("bpm", 2.0, 0.1, None))
    configurations.append(("bpm_topk", 2.0, 0.1, bpm_cut(2.0, 0.1)))
    return list(dict.fromkeys(configurations))


def monte_carlo_checks(record, numpy_draws: int, numba_draws: int) -> None:
    x, start, displacement, squared, ranks = monte_carlo_state()
    for label, function, draws, lambdas, offset in (
        ("M1 online_step_lean", numpy_sums, numpy_draws, (8.0,), 7100),
        ("M2 methods_numba.update_draw", numba_sums, numba_draws, (2.0, 8.0), 7200),
    ):
        for index, (method, lam, tau, top_k) in enumerate(monte_carlo_configurations(lambdas)):
            if top_k is not None and top_k >= start.shape[0]:
                raise RuntimeError("the precision cut must be below C to exercise the cut")
            target = np.exp(-ranks / lam)
            moments = closed_moments(method, lam, tau, ranks)
            sums, errors = function(start, x, displacement, squared, target, method, lam, tau, top_k, draws,
                                    MASTER_SEED + offset + index)
            result = z_scores(sums, errors, moments, squared, target, draws)
            record({"check": f"{label}: {method} lambda={lam} tau={tau} top_k={top_k}", "draws": draws, **result})


# ----------------------------------------------------------------------------------------------------------------
# Planned additions of revision 1 (revision01/PLAN.md, section 4): numerical pre-checks before the proofs are written
# ----------------------------------------------------------------------------------------------------------------

def planned_checks(record) -> None:
    # P1 (T2): thinning A(tau') with probability p_cand(tau)/p_cand(tau') gives A(tau), and
    # E[BPM(tau) | A(tau')] = BPM(tau'), so the MSE is monotone by conditional Jensen (Rao-Blackwell).
    n = TWO_STAGE_PROTOTYPES
    stages = np.array(list(itertools.product((0, 1, 2), repeat=n)))  # 0 outside A', 1 in A' only, 2 in A
    outer = stages >= 1
    inner = stages == 2
    weights = 1 << np.arange(n)
    outer_codes = outer.astype(np.int64) @ weights
    inner_codes = inner.astype(np.int64) @ weights
    for state_name, squared in exact_states(n):
        before = precedence(squared)
        within_outer = ranks_within(outer, before)
        within_inner = ranks_within(inner, before)
        for lam in EXACT_LAMBDAS:
            keep, _, _ = probabilities(lam)
            for tau, tau_outer in ((0.0, 0.25), (0.1, 0.5), (0.25, 1.0), (0.5, 0.9)):
                _, _, q = probabilities(lam, tau)
                _, _, q_outer = probabilities(lam, tau_outer)
                keep_inner = q / q_outer
                prob = np.prod(np.select([stages == 0, stages == 1, stages == 2],
                                         [1.0 - q_outer, q_outer * (1.0 - keep_inner), q_outer * keep_inner]), axis=1)
                inner_law = np.bincount(inner_codes, weights=prob, minlength=2**n)
                bpm_inner = bpm_coefficients(inner, within_inner, keep, q)
                bpm_outer = bpm_coefficients(outer, within_outer, keep, q_outer)
                outer_law = np.bincount(outer_codes, weights=prob, minlength=2**n)
                possible = outer_law > 0
                conditional = np.stack([np.bincount(outer_codes, weights=prob * bpm_inner[:, c], minlength=2**n)
                                        for c in range(n)], axis=1)[possible] / outer_law[possible, None]
                by_outer = np.zeros((2**n, n))
                by_outer[outer_codes] = bpm_outer
                gaps = {"thinned_law": gap(inner_law, bernoulli_probabilities(subsets(n), q), 1.0),
                        "conditional_mean": gap(conditional, by_outer[possible], 1.0 / keep)}
                record({"check": f"P1 (T2) thinning coupling: E[BPM(tau) | A(tau')] = BPM(tau') "
                                 f"({state_name}, lambda={lam}, tau={tau}, tau'={tau_outer})",
                        "gaps": gaps, "passed": max(gaps.values()) <= EXACT_TOLERANCE})

    # P2 (T6): lambda_eff -> lambda as q -> 1, and lambda_eff -> -1/log(1-q) as lambda -> 0
    to_lambda = {}
    for lam in EXACT_LAMBDAS:
        keep = -math.expm1(-1.0 / lam)
        to_lambda[lam] = [-1.0 / math.log1p(-(1.0 - eps) * keep) / lam - 1.0 for eps in (1e-3, 1e-6, 1e-9)]
    to_floor = {}
    for q in (0.1, 0.25, 0.5, 0.9):
        to_floor[q] = [(-1.0 / math.log1p(-q * -math.expm1(-1.0 / lam))) / (-1.0 / math.log1p(-q)) - 1.0
                       for lam in (0.5, 0.2, 0.1, 0.05)]
    converges = all(v[0] > v[1] > v[2] > 0 and v[2] < 1e-6 for v in to_lambda.values()) and all(
        v[0] > v[1] > v[2] > v[3] > 0 and v[3] < 1e-6 for v in to_floor.values())
    record({"check": "P2 (T6) both lower bounds of lambda_eff are approached (q -> 1; lambda -> 0)",
            "ratio_minus_one_q_to_1": to_lambda, "ratio_minus_one_lambda_to_0": to_floor, "passed": converges})

    # P3 (T4): the candidate-count tail quoted in the plan (C = 2048, lambda = 8, tau = 0.1)
    count = 2048
    _, _, q = probabilities(8.0, 0.1)
    mean = count * q
    spread = math.sqrt(count * q * (1.0 - q))
    cap = math.ceil(mean + 3.0 * spread)
    tail = float(binom.sf(cap, count, q))
    record({"check": "P3 (T4) candidate-count tail: C=2048, lambda=8, tau=0.1, cap = ceil(m + 3 sd)",
            "mean": mean, "sd": spread, "cap": cap, "p_exceed": tail,
            "passed": abs(mean - 421.4) < 0.05 and abs(spread - 18.3) < 0.05 and cap == 477
            and abs(tail - 1.2e-3) < 0.05e-3})

    # P4 (uniqueness): with A ~ Bernoulli(q) and a coefficient 1{c in A} g(r^A_c), unbiasedness for every rank
    # r = 0..C-1 is a triangular system in g(0..C-1) with diagonal q^(r+1) > 0; its unique solution is BPM-NG's
    # g(j) = (1/q)(1 - k/q)^j, nonnegative exactly when q >= p_keep.  Exact rational arithmetic.
    n = 40
    rows = []
    unique_ok = True
    for drop in (Fraction(1, 2), Fraction(7, 8), Fraction(31, 32), Fraction(99, 100)):
        keep = 1 - drop
        for q in [keep + tau * drop for tau in (Fraction(1, 10), Fraction(1, 4), Fraction(1, 2), Fraction(9, 10), 1)] + [
                keep, keep / 2, keep / 3]:
            g: list[Fraction] = []
            for r in range(n):
                known = sum(math.comb(r, j) * q**j * (1 - q) ** (r - j) * q * g[j] for j in range(r))
                g.append((drop**r - known) / q ** (r + 1))
            bpm = [(1 / q) * (1 - keep / q) ** j for j in range(n)]
            nonnegative = all(value >= 0 for value in g)
            unique_ok &= g == bpm and nonnegative == (q >= keep)
            rows.append({"p_drop": str(drop), "q": float(q), "q_over_keep": float(q / keep),
                         "solution_is_bpm": g == bpm, "nonnegative": nonnegative})
    record({"check": "P4 uniqueness: the unbiased candidate-rank coefficient is BPM-NG's, nonnegative iff q >= p_keep "
                     "(exact rationals, C=40)", "rows": rows, "passed": bool(unique_ok)})

    # P5 (equivalence): Scaled Sub-NG(lambda', q) has the coefficients of BPM-NG(lambda_eff(lambda', q), tau') with
    # the same q, and BPM-NG(lambda, tau) those of Scaled Sub-NG(-1/log(1 - p_cond), p_cand); Sub-NG = q x Scaled.
    worst = 0.0
    ranks = np.arange(64)
    for lam_inner in EXACT_LAMBDAS:
        keep_inner = -math.expm1(-1.0 / lam_inner)
        for q in (0.05, 0.2, 0.338, 0.6, 0.9):
            effective = -1.0 / math.log1p(-q * keep_inner)
            keep_eff = -math.expm1(-1.0 / effective)
            scaled = np.exp(-ranks / lam_inner) / q
            bpm = (1.0 / q) * (1.0 - keep_eff / q) ** ranks
            worst = max(worst, gap(bpm, scaled))
        for tau in (0.1, 0.25, 0.5, 0.9):
            keep, _, cand = probabilities(lam_inner, tau)
            inner = -1.0 / math.log1p(-keep / cand)
            worst = max(worst, gap((1.0 / cand) * (1.0 - keep / cand) ** ranks, np.exp(-ranks / inner) / cand))
    record({"check": "P5 equivalence of coefficients: Scaled Sub-NG(lambda', q) = BPM-NG(lambda_eff, tau') and "
                     "BPM-NG(lambda, tau) = Scaled Sub-NG(-1/log(1-p_cond), p_cand) (4 x 9 cases, ranks < 64)",
            "worst_gap": worst, "passed": worst <= 1e-12})

    # P5 on the learning update: the same draws give the same trajectory (E12 of experiments/PLAN.md)
    rng = np.random.default_rng(MASTER_SEED + 7500)
    stream = rng.normal(size=(3000, 8))
    start = rng.normal(size=(256, 8))
    rates = 0.08 * (0.01 / 0.08) ** (np.arange(3000) / 2999)
    lam, tau = 8.0, 0.25
    q = candidate_probability(lam, tau)
    effective = -1.0 / math.log1p(-q * retention_probability(lam))
    keep_eff = retention_probability(effective)
    tau_eff = (q - keep_eff) / (1.0 - keep_eff)
    for _ in range(64):  # the same candidate probability bit for bit, hence the same candidate draws
        got = candidate_probability(effective, tau_eff)
        if got == q:
            break
        tau_eff = float(np.nextafter(tau_eff, np.inf if got < q else -np.inf))
    arms = {"scaled_sub_ng(8, 0.25)": ("scale_corrected_subsampled_ng", lam, tau, 1.0),
            "bpm(lambda_eff, tau')": ("bpm", effective, tau_eff, 1.0),
            "sub_ng(8, 0.25), rate / q": ("subsampled_ng", lam, tau, 1.0 / q)}
    finals = {}
    for name, (method, scale, budget, factor) in arms.items():
        prototypes = start.copy()
        draws = np.random.default_rng(MASTER_SEED + 7501)
        for t in range(stream.shape[0]):
            online_step_lean(prototypes, stream[t], rates[t] * factor, scale, method, draws, tau=budget)
        finals[name] = prototypes
    reference = finals["scaled_sub_ng(8, 0.25)"]
    differences = {name: float(np.max(np.abs(value - reference))) for name, value in finals.items()}
    record({"check": "P5 equivalence on online_step_lean: Scaled Sub-NG(8, 0.25), BPM-NG(lambda_eff, tau') and "
                     "Sub-NG with rate/q give the same prototypes after 3000 updates (C=256, d=8)",
            "lambda_eff": effective, "tau_eff": tau_eff, "same_candidate_probability":
                candidate_probability(effective, tau_eff) == q,
            "max_abs_difference": differences, "passed": max(differences.values()) <= 1e-9})

    # P6 (T1): with eta = c p_cand every BPM-NG step multiplies the distance of an updated row to the input by
    # |1 - gamma| with 0 <= gamma <= c; for c <= 2 no step expands, and for c < 2 with inputs in the ball of radius R
    # every prototype stays in the ball of radius max(M0, R max(1, c/(2-c))).  For c > 2 single steps can expand.
    rng = np.random.default_rng(MASTER_SEED + 7600)
    count, dimension, updates = 64, 4, 20000
    directions = rng.normal(size=(updates, dimension))
    radii = rng.random(updates) ** (1.0 / dimension)
    inputs = directions / np.linalg.norm(directions, axis=1, keepdims=True) * radii[:, None]  # uniform in the ball
    start = rng.normal(size=(count, dimension))
    start /= np.max(np.linalg.norm(start, axis=1))
    lam, tau = 8.0, 0.25
    cand = candidate_probability(lam, tau)
    rows = []
    passed = True
    for factor in (0.5, 1.0, 1.5, 1.9, 2.0, 4.0):
        prototypes = start.copy()
        draws = np.random.default_rng(MASTER_SEED + 7601)
        largest_norm = 0.0
        largest_ratio = 0.0
        for t in range(updates):
            before = np.linalg.norm(prototypes - inputs[t], axis=1)
            online_step_lean(prototypes, inputs[t], factor * cand, lam, "bpm", draws, tau=tau)
            after = np.linalg.norm(prototypes - inputs[t], axis=1)
            moved = before > 0
            largest_ratio = max(largest_ratio, float(np.max(after[moved] / before[moved])))
            largest_norm = max(largest_norm, float(np.max(np.linalg.norm(prototypes, axis=1))))
        bound = max(1.0, factor / (2.0 - factor)) if factor < 2.0 else float("inf")
        expands = largest_ratio > 1.0 + 1e-12
        rows.append({"c": factor, "largest_distance_ratio": largest_ratio, "largest_norm": largest_norm,
                     "norm_bound": bound, "expanding_step": expands})
        if factor <= 2.0:
            passed &= not expands and largest_norm <= bound * (1.0 + 1e-12)
        else:
            passed &= expands and largest_ratio <= factor - 1.0 + 1e-9
    record({"check": "P6 (T1) BPM-NG with eta = c p_cand: no expanding step for c <= 2, bounded iterates for c < 2, "
                     "expanding steps for c = 4 (C=64, d=4, 20000 updates, inputs in the unit ball)",
            "rows": rows, "passed": bool(passed)})

    # P7 (T4): (a) redrawing the candidates while M > m_max biases each coefficient by at most pi / (q (1 - pi)),
    # pi = P(M > m_max); (b) updating with probability rho and weight 1/rho keeps the mean, multiplies the second
    # moment by 1/rho (MSE_rho = (MSE + |G|^2) / rho - |G|^2) and lowers the largest coefficient to 1/(rho p_cand).
    n = EXACT_PROTOTYPES
    masks = subsets(n)
    counts = masks.sum(axis=1)
    worst_ratio = 0.0
    worst_thinning = 0.0
    for state_name, squared in exact_states(n):
        before = precedence(squared)
        ranks = before.sum(axis=0)
        within = ranks_within(masks, before)
        for lam in EXACT_LAMBDAS:
            keep, drop, _ = probabilities(lam)
            ng = np.exp(-ranks / lam)
            for tau in (0.1, 0.25, 0.5):
                _, _, cand = probabilities(lam, tau)
                prob = bernoulli_probabilities(masks, cand)
                coefficients = bpm_coefficients(masks, within, keep, cand)
                for cap in (2, 3, 5):
                    exceed = float(prob[counts > cap].sum())
                    kept = counts <= cap
                    capped_mean = prob[kept] @ coefficients[kept] / (1.0 - exceed)
                    bound = exceed / (cand * (1.0 - exceed))
                    worst_ratio = max(worst_ratio, float(np.max(np.abs(capped_mean - ng))) / bound)
                mse = prob @ ((coefficients - ng) ** 2 @ squared)
                norm = squared @ ng**2
                for rho in (0.25, 0.5, 0.9):
                    # thinned estimator: B * coefficients / rho with B ~ Bernoulli(rho), enumerated exactly
                    thinned_mean = rho * (prob @ (coefficients / rho))
                    thinned_mse = rho * (prob @ ((coefficients / rho - ng) ** 2 @ squared)) + (1.0 - rho) * norm
                    worst_thinning = max(worst_thinning, gap(thinned_mean, ng),
                                         gap(thinned_mse, (mse + norm) / rho - norm))
    record({"check": "P7 (T4) capped redraw: bias <= pi/(q(1-pi)); thinning with rho: unbiased, "
                     "MSE_rho = (MSE + |G|^2)/rho - |G|^2 (exact enumeration, C=10)",
            "largest_bias_over_bound": worst_ratio, "worst_thinning_gap": worst_thinning,
            "passed": worst_ratio <= 1.0 + 1e-12 and worst_thinning <= EXACT_TOLERANCE})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--numpy-draws", type=int, default=100_000)
    parser.add_argument("--numba-draws", type=int, default=1_000_000)
    args = parser.parse_args()
    run_id = new_run_id("theory_check")
    output = RESULTS / run_id
    write_json(environment({"script": "rev1/checks/theory_check.py", "run_id": run_id,
                            "numpy_draws": args.numpy_draws, "numba_draws": args.numba_draws}), output / "env.json")
    started = time.perf_counter()
    lines: list[dict] = []

    with threadpool_limits(limits=1), JsonlWriter(output / "checks.jsonl") as writer:
        def record(row: dict) -> None:
            row["elapsed_seconds"] = round(time.perf_counter() - started, 2)
            writer.write(row)
            lines.append(row)
            if not row["passed"] or row["check"][0] in "FM":
                print(row["check"], "passed" if row["passed"] else "FAILED", flush=True)

        exact_checks(record)
        print(f"exact checks: {sum(r['passed'] for r in lines)}/{len(lines)} passed", flush=True)
        grid_checks(record)
        planned_checks(record)
        monte_carlo_checks(record, args.numpy_draws, args.numba_draws)

    failed = [row["check"] for row in lines if not row["passed"]]
    summary = ["# Theory audit: exact, closed-form and Monte Carlo checks", "", f"run-id: {run_id}", "",
               "| check | passed |", "|---|---|"]
    summary += [f"| {row['check']} | {row['passed']} |" for row in lines]
    monte_carlo = [row for row in lines if row["check"].startswith("M")]
    if monte_carlo:
        summary += ["", "| Monte Carlo | draws | mean tests | max abs z | second tests | max abs z | z MSE |",
                    "|---|---|---|---|---|---|---|"]
        summary += [f"| {row['check']} | {row['draws']} | {row['mean_tests']} | {row['max_abs_z_mean']:.2f} | "
                    f"{row['second_tests']} | {row['max_abs_z_second']:.2f} | {row['z_mse']:.2f} |"
                    for row in monte_carlo]
    summary += ["", f"checks: {len(lines)}, failures: {failed if failed else 'none'}",
                f"elapsed: {time.perf_counter() - started:.1f} s"]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary[-2:]))
    print("results:", output)


if __name__ == "__main__":
    main()
