"""E11: the distribution of the number of candidates (experiments/PLAN.md, E11).

C = 2048, lambda = 8, tau in {0, 0.1, 0.25}: 100,000 candidate draws by the submitted sampler
(estimators.candidate_indices, geometric skips) and by the compiled sampler of the numba engine; the counts are
compared with Binomial(C, p_cand(tau)) (mean, variance, total variation distance) and the fractions above m + 2 sigma
and m + 3 sigma (m = C p_cand, sigma = sqrt(C p_cand (1 - p_cand))) are recorded.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.candidate_counts.run --stage e11
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

import math
from pathlib import Path

import numpy as np

from experiments.rev1 import engine

THEME = Path(__file__).resolve().parent
STAGES = ("e11",)
N_PROTOTYPES = 2048
DRAWS = 100_000


def counts_unit(unit: dict) -> list[dict]:
    from scipy.stats import binom

    from experiments.config import MASTER_SEED
    from experiments.estimators import candidate_indices, candidate_probability
    from experiments.rev1 import methods_numba as nb

    tau, draws = float(unit["tau"]), int(unit["draws"])
    p = candidate_probability(engine.LAMBDA, tau)
    mean, sd = N_PROTOTYPES * p, math.sqrt(N_PROTOTYPES * p * (1 - p))
    rng = np.random.default_rng(MASTER_SEED + 6_000_000 + int(round(1000 * tau)))
    samplers = {"numpy (estimators.candidate_indices)":
                np.array([candidate_indices(rng, N_PROTOTYPES, p, "geometric").size for _ in range(draws)])}
    nb.seed_numba(MASTER_SEED + 6_100_000 + int(round(1000 * tau)))
    buffer = np.empty(N_PROTOTYPES, dtype=np.int64)
    samplers["numba (methods_numba._draw_candidates)"] = np.array(
        [nb._draw_candidates(N_PROTOTYPES, p, buffer) for _ in range(draws)])
    out = []
    support = np.arange(N_PROTOTYPES + 1)
    pmf = binom.pmf(support, N_PROTOTYPES, p)
    for name, counts in samplers.items():
        empirical = np.bincount(counts, minlength=N_PROTOTYPES + 1) / counts.size
        out.append({"tau": tau, "p_cand": p, "sampler": name, "draws": draws, "binomial_mean": mean,
                    "binomial_sd": sd, "mean": float(counts.mean()), "variance": float(counts.var()),
                    "binomial_variance": sd * sd, "min": int(counts.min()), "max": int(counts.max()),
                    "above_2sd": float(np.mean(counts > mean + 2 * sd)),
                    "binomial_above_2sd": float(binom.sf(math.floor(mean + 2 * sd), N_PROTOTYPES, p)),
                    "above_3sd": float(np.mean(counts > mean + 3 * sd)),
                    "binomial_above_3sd": float(binom.sf(math.floor(mean + 3 * sd), N_PROTOTYPES, p)),
                    "total_variation": float(0.5 * np.abs(empirical - pmf).sum()),
                    "histogram": {str(k): int(v) for k, v in enumerate(np.bincount(counts)) if v}})
    return out


def units(stage: str, scale: str) -> list[dict]:
    draws = 2000 if scale == "smoke" else DRAWS
    return [{"key": f"e11/tau{tau:g}", "function": "experiments.rev1.candidate_counts.run:counts_unit", "tau": tau,
             "draws": draws, "cost": 1.0} for tau in (0.0, 0.1, 0.25)]


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "candidate_counts", "stage": args.stage, "scale": args.scale,
                     "plan": "experiments/PLAN.md E11", "n_prototypes": N_PROTOTYPES, "lambda": engine.LAMBDA}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
