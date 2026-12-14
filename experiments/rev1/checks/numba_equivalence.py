"""Check the compiled updates (rev1/methods_numba.py) against the NumPy updates (learning.online_step_lean).

N1  exact NG: 500 learning updates (large synthetic data, seed 0), Numba against NumPy (rounding only)
N2  truncated NG (K = 15, 49, 294): the same comparison
N3  PDE + truncation (Choy and Siu, Algorithm 1) against truncation, both compiled: bitwise equal; coordinates
    computed by PDE recorded
N4  IPW-ODKM, BPM-NG (tau = 0, 0.1, 0.25, 1), BPM-NG cut at K' (tau = 0.1, 0.25), Sub-NG and Scaled Sub-NG, and
    Sub-NG and Scaled Sub-NG cut at K = ceil(53 log(2) lambda) (tau = 0.1, 0.25; added 2026-12-12) with the
    candidates of the NumPy run given to the compiled update (the same generator seed draws them): rounding only
N5  compiled candidate draws: mean count and per-index inclusion frequency against C p (20,000 draws)
N6  a full compiled learning run (exact NG and BPM-NG tau=0.1, seed 0, 12,000 updates): final objective next to the
    NumPy one (different candidate streams for BPM-NG: close, not equal)
N7  the precision cut (weights below 2**-53 of the first left out) against the uncut method, the same candidates:
    NumPy, 500 updates (truncated NG K=294 against exact NG; BPM-NG cut at K' against BPM-NG, tau = 0.1, 0.25; Sub-NG
    and Scaled Sub-NG cut at K = 294 against the uncut ones, tau = 0.1, 0.25, added 2026-12-12) and compiled, 12,000
    updates (final objective and prototypes)

Run from the repository root:  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.checks.numba_equivalence
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment

single_thread_environment()

import time  # noqa: E402

import numpy as np  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

from experiments.estimators import candidate_indices, candidate_probability, retention_probability  # noqa: E402
from experiments.large_scale_learning.run import CHECKPOINTS, N_PROTOTYPES, N_UPDATES, NEIGHBORHOOD_SCALE  # noqa: E402
from experiments.learning import evaluate, geometric_schedule, online_step_lean  # noqa: E402
from experiments.rev1 import methods_numba as nb  # noqa: E402
from experiments.rev1.checks.reproduce import large_setup  # noqa: E402
from experiments.rev1.common import EXPERIMENTS, JsonlWriter, environment, new_run_id, write_json  # noqa: E402

RESULTS = EXPERIMENTS / "rev1" / "checks" / "results"
LAM = NEIGHBORHOOD_SCALE


def numpy_run(initial, stream, rates, method, tau=None, top_k=None, seed=5):
    current = initial.copy()
    rng = np.random.default_rng(seed)
    for t in range(stream.shape[0]):
        online_step_lean(current, stream[t], float(rates[t]), LAM, method, rng, tau=tau, top_k=top_k)
    return current


def numba_run_given(initial, stream, rates, method, tau=None, top_k=None, seed=5):
    """The compiled update with the candidates the NumPy run draws (same generator, same calls)."""
    current = initial.copy()
    q = nb.parameters(method, LAM, tau, top_k)
    cand_buf, dist, top_d, top_i = nb.buffers(current.shape[0], top_k)
    rng = np.random.default_rng(seed)
    keep = retention_probability(LAM)
    for t in range(stream.shape[0]):
        if q["code"] in (nb.IPW, nb.BPM, nb.SUB, nb.SCALED, nb.BPMK):
            p = keep if q["code"] == nb.IPW else candidate_probability(LAM, float(tau))
            cand = candidate_indices(rng, current.shape[0], p, "geometric").astype(np.int64)
            m = cand.size
        else:
            cand, m = cand_buf, 0
        nb.update_given(current, stream[t], float(rates[t]), q["code"], cand, m, q["first"], q["ratio"], q["k"], dist,
                        top_d, top_i)
    return current


def numba_run(initial, stream, rates, method, tau=None, top_k=None, seed=5):
    current = initial.copy()
    q = nb.parameters(method, LAM, tau, top_k)
    cand, dist, top_d, top_i = nb.buffers(current.shape[0], top_k)
    nb.seed_numba(seed)
    evaluations, coordinates = nb.learn_segment(current, stream, rates, 0, stream.shape[0], q["code"], q["p"],
                                                q["first"], q["ratio"], q["k"], cand, dist, top_d, top_i)
    return current, evaluations, coordinates


def main() -> None:
    run_id = new_run_id("numba_equivalence")
    output = RESULTS / run_id
    write_json(environment({"script": "rev1/checks/numba_equivalence.py", "run_id": run_id}), output / "env.json")
    started = time.perf_counter()
    lines: list[dict] = []
    with threadpool_limits(limits=1), JsonlWriter(output / "checks.jsonl") as writer:
        def record(row: dict) -> None:
            row["elapsed_seconds"] = round(time.perf_counter() - started, 2)
            writer.write(row)
            lines.append(row)
            print(row["check"], "passed" if row["passed"] else "FAILED", flush=True)

        nb.compile_all()
        _, dataset, initial = large_setup(0)
        rates = geometric_schedule(0.08, 0.01, N_UPDATES)
        stream = np.ascontiguousarray(dataset.stream[:500])
        scale = float(np.max(np.abs(initial)))
        for method, top_k in (("ng", None), ("truncated_ng", 15), ("truncated_ng", 49), ("truncated_ng", 294)):
            ours, _, _ = numba_run(initial, stream, rates, method, top_k=top_k)
            reference = numpy_run(initial, stream, rates, method, top_k=top_k)
            difference = float(np.max(np.abs(ours - reference)))
            record({"check": f"N1/N2 {method} K={top_k}: Numba vs NumPy, 500 updates", "max_abs_difference": difference,
                    "passed": difference <= 1e-10 * scale})
        for k in (15, 25, 49, 73, 294):
            trunc, _, trunc_coordinates = numba_run(initial, stream, rates, "truncated_ng", top_k=k)
            pde, _, pde_coordinates = numba_run(initial, stream, rates, "pde_truncated_ng", top_k=k)
            record({"check": f"N3 PDE equals truncation K={k} (bitwise), 500 updates",
                    "coordinates_fraction": pde_coordinates / trunc_coordinates,
                    "passed": bool(np.array_equal(trunc, pde))})
        for method, tau, top_k in (("ipw_odkm", None, None), ("bpm", 0.0, None), ("bpm", 0.1, None),
                                   ("bpm", 0.25, None), ("bpm", 1.0, None), ("bpm_topk", 0.1, nb.bpm_cut(LAM, 0.1)),
                                   ("bpm_topk", 0.25, nb.bpm_cut(LAM, 0.25)), ("subsampled_ng", 0.25, None),
                                   ("scale_corrected_subsampled_ng", 0.25, None),
                                   *[(f"{name}_topk", t, nb.ng_cut(LAM))
                                     for name in ("subsampled_ng", "scale_corrected_subsampled_ng")
                                     for t in (0.1, 0.25)]):
            ours = numba_run_given(initial, stream, rates, method, tau=tau, top_k=top_k)
            reference = numpy_run(initial, stream, rates, method, tau=tau, top_k=top_k)
            difference = float(np.max(np.abs(ours - reference)))
            record({"check": f"N4 {method} tau={tau} K={top_k}: given candidates, Numba vs NumPy, 500 updates",
                    "max_abs_difference": difference, "passed": difference <= 1e-10 * scale})
        cand = np.empty(N_PROTOTYPES, dtype=np.int64)
        nb.seed_numba(123)
        for p in (retention_probability(LAM), candidate_probability(LAM, 0.1), candidate_probability(LAM, 0.5)):
            counts = np.zeros(N_PROTOTYPES)
            sizes = []
            for _ in range(20000):
                m = nb._draw_candidates(N_PROTOTYPES, p, cand)
                counts[cand[:m]] += 1
                sizes.append(m)
            mean = float(np.mean(sizes))
            se = float(np.sqrt(N_PROTOTYPES * p * (1 - p) / 20000))
            frequency = counts / 20000
            z = np.abs(frequency - p) / np.sqrt(p * (1 - p) / 20000)
            record({"check": f"N5 compiled candidate draws p={p:.4f}", "mean_count": mean,
                    "expected": N_PROTOTYPES * p, "z_mean": (mean - N_PROTOTYPES * p) / se,
                    "max_index_z": float(z.max()),
                    "passed": abs(mean - N_PROTOTYPES * p) <= 4 * se and float(z.max()) < 5.5})
        full_stream = np.ascontiguousarray(dataset.stream)
        for method, tau in (("ng", None), ("bpm", 0.1)):
            current = initial.copy()
            q = nb.parameters(method, LAM, tau, None)
            cand, dist, top_d, top_i = nb.buffers(N_PROTOTYPES, None)
            nb.seed_numba(2026)
            objectives = []
            previous = 0
            for checkpoint in CHECKPOINTS:
                nb.learn_segment(current, full_stream, rates, previous, int(checkpoint), q["code"], q["p"], q["first"],
                                 q["ratio"], q["k"], cand, dist, top_d, top_i)
                previous = int(checkpoint)
                objectives.append(evaluate(dataset.evaluation, dataset.labels, current, LAM)["ng_objective"])
            record({"check": f"N6 compiled learning run {method} tau={tau}, seed 0", "objectives": objectives,
                    "passed": bool(np.all(np.isfinite(objectives)))})
        k_ng = nb.ng_cut(LAM)
        for (method, tau, top_k), (base_method, base_tau) in (
                (("truncated_ng", None, k_ng), ("ng", None)),
                (("bpm_topk", 0.1, nb.bpm_cut(LAM, 0.1)), ("bpm", 0.1)),
                (("bpm_topk", 0.25, nb.bpm_cut(LAM, 0.25)), ("bpm", 0.25)),
                *[((f"{name}_topk", t, k_ng), (name, t))
                  for name in ("subsampled_ng", "scale_corrected_subsampled_ng") for t in (0.1, 0.25)]):
            cut = numpy_run(initial, stream, rates, method, tau=tau, top_k=top_k)
            uncut = numpy_run(initial, stream, rates, base_method, tau=base_tau)
            difference = float(np.max(np.abs(cut - uncut)))
            record({"check": f"N7 NumPy {method} K={top_k} vs {base_method} tau={tau}, 500 updates",
                    "max_abs_difference": difference, "passed": difference <= 1e-12 * scale})
            finals = []
            for name, t, k in ((method, tau, top_k), (base_method, base_tau, None)):
                current = initial.copy()
                q = nb.parameters(name, LAM, t, k)
                cand, dist, top_d, top_i = nb.buffers(N_PROTOTYPES, k)
                nb.seed_numba(2026)
                nb.learn_segment(current, full_stream, rates, 0, N_UPDATES, q["code"], q["p"], q["first"],
                                 q["ratio"], q["k"], cand, dist, top_d, top_i)
                finals.append((current, evaluate(dataset.evaluation, dataset.labels, current, LAM)["ng_objective"]))
            gap = abs(finals[0][1] - finals[1][1]) / finals[1][1]
            record({"check": f"N7 compiled {method} K={top_k} vs {base_method} tau={tau}, 12,000 updates",
                    "final_objectives": [finals[0][1], finals[1][1]], "relative_gap": gap,
                    "max_abs_prototype_difference": float(np.max(np.abs(finals[0][0] - finals[1][0]))),
                    "passed": gap <= 1e-9})

    failed = [row["check"] for row in lines if not row["passed"]]
    summary = ["# Compiled updates: checks", "", f"run-id: {run_id}", "", "| check | passed | detail |", "|---|---|---|"]
    for row in lines:
        detail = {key: value for key, value in row.items() if key not in ("check", "passed", "elapsed_seconds")}
        summary.append(f"| {row['check']} | {row['passed']} | {detail} |")
    summary += ["", f"failures: {failed if failed else 'none'}", f"elapsed: {time.perf_counter() - started:.1f} s"]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary[-2:]))
    print("results:", output)


if __name__ == "__main__":
    main()
