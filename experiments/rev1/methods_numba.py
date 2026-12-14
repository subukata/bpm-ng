"""Compiled (Numba) updates of every method: the "other implementation environment" of the revision
(experiments/PLAN.md, E1 and E7).

All methods share the same building blocks, written the same way, so that their times compare operation counts
rather than library paths:
  - squared distances with four partial sums over the coordinates (no fastmath: the order of the additions is fixed);
  - ranks by a stable merge sort of the candidates' distances (ties: smaller index first, as np.lexsort in NumPy);
    the methods that keep only the K nearest select them with a max-heap of (distance, index) pairs and sort the K
    by heap sort into the same stable order (a sorted buffer filled by insertion gives the same K in the same order
    but costs O(K) per insertion, which is slow for the large K of large lambda and of the precision cut);
  - weights first * ratio**r by repeated multiplication;
  - the in-place update P[i] += (lr * w) * (x - P[i]) row by row.

Methods (code: candidates; ranks; weights):
  EXACT 0      every prototype; full sort; exp(-r/lambda)
  IPW 1        candidates with p_keep; winner only; 1/p_keep
  BPM 2        candidates with p_cand(tau); full sort of the candidates; (1/p_cand)(1 - p_cond)**r (tau = 0: winner
               only, 1/p_cand)
  SUB 3        BPM's candidates; full sort; exp(-r/lambda)
  SCALED 4     BPM's candidates; full sort; exp(-r/lambda)/q
  TRUNC 5      every prototype, all distances; the K nearest (Rovetta and Zunino 1999: K nearest of all distances);
               exp(-r/lambda), r < K, not renormalized
  PDE 6        Choy and Siu 1998, Algorithm 1: the first K prototypes in index order fully computed; every other
               prototype's partial sum is abandoned once it reaches the current K-th distance (checked after each
               block of four coordinates; a later check never changes the result), otherwise it enters the K nearest;
               weights as TRUNC.  The update equals TRUNC's bitwise: the partial sums never decrease and end at the
               distance of _sqdist, so an abandoned prototype could not have entered the K nearest
               (checks/numba_equivalence.py, N3)
  BPMK 7       BPM's candidates and weights; the k nearest candidates only (TRUNC among the candidates); ranks >= k
               not updated; k >= the number of candidates takes BPM's path.  With k at the precision cut (the first
               weight left out is below 2**-53 of the first weight) it is BPM up to rounding
  Sub-NG and Scaled Sub-NG with the precision cut (subsampled_ng_topk, scale_corrected_subsampled_ng_topk; added
               2026-12-12) run BPMK's path with the weights of SUB and SCALED: the path keeps the k nearest
               candidates and weights them first * ratio**r for any first and ratio, so the compiled code is not
               changed.  Their ratio is exp(-1/lambda), as in exact NG, so the precision cut is ng_cut(lambda)

Candidates are drawn inside the compiled code by geometric skips (the same scheme as estimators.candidate_indices)
from Numba's own generator (seeded with seed_numba), so the streams differ from the NumPy ones; the kernels can also
take given candidates (update_given), which is how they are checked against the NumPy implementation.
No fastmath, one thread.
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit

EXACT, IPW, BPM, SUB, SCALED, TRUNC, PDE, BPMK = 0, 1, 2, 3, 4, 5, 6, 7
CODES = {"ng": EXACT, "ipw_odkm": IPW, "bpm": BPM, "subsampled_ng": SUB, "scale_corrected_subsampled_ng": SCALED,
         "truncated_ng": TRUNC, "pde_truncated_ng": PDE, "bpm_topk": BPMK, "subsampled_ng_topk": BPMK,
         "scale_corrected_subsampled_ng_topk": BPMK}
SUB_CUT_METHODS = ("subsampled_ng_topk", "scale_corrected_subsampled_ng_topk")


@njit(cache=True)
def seed_numba(seed):
    np.random.seed(seed)


@njit(cache=True, inline="always")
def _sqdist(P, i, x):
    d = x.shape[0]
    s0 = 0.0
    s1 = 0.0
    s2 = 0.0
    s3 = 0.0
    j = 0
    while j + 4 <= d:
        t0 = x[j] - P[i, j]
        t1 = x[j + 1] - P[i, j + 1]
        t2 = x[j + 2] - P[i, j + 2]
        t3 = x[j + 3] - P[i, j + 3]
        s0 += t0 * t0
        s1 += t1 * t1
        s2 += t2 * t2
        s3 += t3 * t3
        j += 4
    while j < d:
        t0 = x[j] - P[i, j]
        s0 += t0 * t0
        j += 1
    return (s0 + s1) + (s2 + s3)


@njit(cache=True, inline="always")
def _sqdist_abandon(P, i, x, bound):
    """Partial distance: returns (value, coordinates computed); value >= bound means abandoned."""
    d = x.shape[0]
    s0 = 0.0
    s1 = 0.0
    s2 = 0.0
    s3 = 0.0
    j = 0
    while j + 4 <= d:
        t0 = x[j] - P[i, j]
        t1 = x[j + 1] - P[i, j + 1]
        t2 = x[j + 2] - P[i, j + 2]
        t3 = x[j + 3] - P[i, j + 3]
        s0 += t0 * t0
        s1 += t1 * t1
        s2 += t2 * t2
        s3 += t3 * t3
        j += 4
        partial = (s0 + s1) + (s2 + s3)
        if partial >= bound:
            return partial, j
    while j < d:
        t0 = x[j] - P[i, j]
        s0 += t0 * t0
        j += 1
    return (s0 + s1) + (s2 + s3), d


@njit(cache=True, inline="always")
def _update_row(P, i, x, factor):
    for j in range(x.shape[0]):
        P[i, j] += factor * (x[j] - P[i, j])


@njit(cache=True)
def _draw_candidates(n, p, out):
    """Geometric skips: every index enters independently with probability p.  Returns the count."""
    if p >= 1.0:
        for i in range(n):
            out[i] = i
        return n
    log_q = math.log1p(-p)
    position = -1
    count = 0
    while True:
        u = np.random.random()
        position += int(math.floor(math.log1p(-u) / log_q)) + 1
        if position >= n:
            return count
        out[count] = position
        count += 1


@njit(cache=True, inline="always")
def _after(d1, i1, d2, i2):
    """The pair (d1, i1) comes after (d2, i2) in the stable order (distance, then index)."""
    return d1 > d2 or (d1 == d2 and i1 > i2)


@njit(cache=True, inline="always")
def _sift_down(top_d, top_i, position, size, value, index):
    """Place (value, index) at position of the max-heap top_d[:size], top_i[:size] and sift it down."""
    while True:
        child = 2 * position + 1
        if child >= size:
            break
        if child + 1 < size and _after(top_d[child + 1], top_i[child + 1], top_d[child], top_i[child]):
            child += 1
        if _after(top_d[child], top_i[child], value, index):
            top_d[position] = top_d[child]
            top_i[position] = top_i[child]
            position = child
        else:
            break
    top_d[position] = value
    top_i[position] = index


@njit(cache=True)
def _heap_add(top_d, top_i, filled, k, value, index):
    """Max-heap of the first k pairs (distance, index) of the stable order; the root top_d[0] is the current k-th
    distance once filled == k.  While filled < k the pair is added; afterwards the caller adds only a pair before
    the root (value < top_d[0], indices arriving in increasing order), which replaces the root.  Returns filled."""
    if filled < k:
        position = filled
        while position > 0:
            parent = (position - 1) >> 1
            if _after(value, index, top_d[parent], top_i[parent]):
                top_d[position] = top_d[parent]
                top_i[position] = top_i[parent]
                position = parent
            else:
                break
        top_d[position] = value
        top_i[position] = index
        return filled + 1
    _sift_down(top_d, top_i, 0, k, value, index)
    return filled


@njit(cache=True)
def _heap_sort(top_d, top_i, size):
    """Sort the max-heap top_d[:size], top_i[:size] in place into the stable order (ascending)."""
    end = size - 1
    while end > 0:
        value = top_d[end]
        index = top_i[end]
        top_d[end] = top_d[0]
        top_i[end] = top_i[0]
        _sift_down(top_d, top_i, 0, end, value, index)
        end -= 1


@njit(cache=True)
def update_given(P, x, lr, code, cand, m, first, ratio, k, dist, top_d, top_i):
    """One update with given candidates cand[:m] (ignored by EXACT, TRUNC and PDE).  Returns (distance evaluations,
    updated rows, coordinates computed)."""
    n, d = P.shape
    if code == EXACT:
        for i in range(n):
            dist[i] = _sqdist(P, i, x)
        order = np.argsort(dist[:n], kind="mergesort")
        w = first
        for r in range(n):
            _update_row(P, order[r], x, lr * w)
            w *= ratio
        return n, n, n * d
    if code == TRUNC or code == PDE:
        kk = min(k, n)
        filled = 0
        coordinates = 0
        if code == TRUNC:
            for i in range(n):
                value = _sqdist(P, i, x)
                if filled < kk or value < top_d[0]:
                    filled = _heap_add(top_d, top_i, filled, kk, value, i)
            coordinates = n * d
        else:
            for i in range(kk):
                filled = _heap_add(top_d, top_i, filled, kk, _sqdist(P, i, x), i)
            coordinates = kk * d
            for i in range(kk, n):
                value, used = _sqdist_abandon(P, i, x, top_d[0])
                coordinates += used
                if value < top_d[0]:
                    filled = _heap_add(top_d, top_i, filled, kk, value, i)
        _heap_sort(top_d, top_i, kk)
        w = first
        for r in range(kk):
            _update_row(P, top_i[r], x, lr * w)
            w *= ratio
        return n, kk, coordinates
    if m == 0:
        return 0, 0, 0
    if code == BPMK and k < m:
        filled = 0
        for c in range(m):
            value = _sqdist(P, cand[c], x)
            if filled < k or value < top_d[0]:
                filled = _heap_add(top_d, top_i, filled, k, value, cand[c])
        _heap_sort(top_d, top_i, k)
        w = first
        for r in range(k):
            _update_row(P, top_i[r], x, lr * w)
            w *= ratio
        return m, k, m * d
    for c in range(m):
        dist[c] = _sqdist(P, cand[c], x)
    if code == IPW or (code == BPM and k == 0):  # k == 0 marks BPM at tau = 0: the winner only
        best = 0
        for c in range(1, m):
            if dist[c] < dist[best]:
                best = c
        _update_row(P, cand[best], x, lr * first)
        return m, 1, m * d
    order = np.argsort(dist[:m], kind="mergesort")
    w = first
    for r in range(m):
        _update_row(P, cand[order[r]], x, lr * w)
        w *= ratio
    return m, m, m * d


@njit(cache=True)
def update_draw(P, x, lr, code, p, first, ratio, k, cand, dist, top_d, top_i):
    """One update; candidates drawn here with probability p (methods with candidates)."""
    m = 0
    if code == IPW or code == BPM or code == SUB or code == SCALED or code == BPMK:
        m = _draw_candidates(P.shape[0], p, cand)
    return update_given(P, x, lr, code, cand, m, first, ratio, k, dist, top_d, top_i)


@njit(cache=True)
def learn_segment(P, stream, rates, start, stop, code, p, first, ratio, k, cand, dist, top_d, top_i):
    """Updates start..stop-1 of a learning run.  Returns (distance evaluations, coordinates computed) summed."""
    evaluations = 0
    coordinates = 0
    for t in range(start, stop):
        e, _, c = update_draw(P, stream[t], rates[t], code, p, first, ratio, k, cand, dist, top_d, top_i)
        evaluations += e
        coordinates += c
    return evaluations, coordinates


def parameters(method: str, neighborhood_scale: float, tau: float | None, top_k: int | None) -> dict:
    """code, candidate probability p, first weight, ratio, k of one method (k = 0 marks BPM at tau = 0)."""
    from experiments.estimators import candidate_probability, retention_probability

    keep = retention_probability(neighborhood_scale)
    drop = math.exp(-1.0 / neighborhood_scale)
    code = CODES[method]
    if code == EXACT:
        return dict(code=code, p=1.0, first=1.0, ratio=drop, k=1)
    if code in (TRUNC, PDE):
        return dict(code=code, p=1.0, first=1.0, ratio=drop, k=int(top_k))
    if code == IPW:
        return dict(code=code, p=keep, first=1.0 / keep, ratio=0.0, k=1)
    cand = candidate_probability(neighborhood_scale, float(tau))
    if method in SUB_CUT_METHODS:  # BPMK's path with the weights of SUB (first 1) and SCALED (first 1/q)
        return dict(code=BPMK, p=cand, first=1.0 if method == "subsampled_ng_topk" else 1.0 / cand, ratio=drop,
                    k=int(top_k))
    if code in (BPM, BPMK):
        if tau == 0.0:
            return dict(code=BPM, p=cand, first=1.0 / cand, ratio=0.0, k=0)
        return dict(code=code, p=cand, first=1.0 / cand, ratio=1.0 - keep / cand,
                    k=1 if code == BPM else int(top_k))
    if code == SUB:
        return dict(code=code, p=cand, first=1.0, ratio=drop, k=1)
    return dict(code=code, p=cand, first=1.0 / cand, ratio=drop, k=1)  # SCALED


UNIT_ROUNDOFF_LOG = 53.0 * math.log(2.0)  # -log(2**-53)


def precision_ranks(ratio: float) -> int:
    """Ranks kept by the precision cut of geometric weights ratio**r (r = 0, 1, ...): the first rank left out has a
    weight below 2**-53 (the unit roundoff of double precision) times the first weight."""
    if ratio <= 0.0:
        return 1
    return int(math.ceil(UNIT_ROUNDOFF_LOG / -math.log(ratio)))


def ng_cut(neighborhood_scale: float) -> int:
    """K of the precision cut of the NG weights exp(-r/lambda): ceil(53 log(2) lambda) (Choy and Siu's rule
    K = floor(r lambda) + 1 with r = 53 log 2 = 36.7, up to the rounding of K).  Also the K of Sub-NG and Scaled
    Sub-NG, whose weights have the same ratio (Scaled Sub-NG's are divided by q; the cut is relative to the first
    weight, as bpm_cut)."""
    return precision_ranks(math.exp(-1.0 / neighborhood_scale))


def bpm_cut(neighborhood_scale: float, tau: float) -> int:
    """K' of the precision cut of BPM-NG's weights (1 - p_cond)**r."""
    from experiments.estimators import candidate_probability, retention_probability

    keep = retention_probability(neighborhood_scale)
    return precision_ranks(1.0 - keep / candidate_probability(neighborhood_scale, tau))


def buffers(n_prototypes: int, top_k: int | None) -> tuple[np.ndarray, ...]:
    k = max(int(top_k or 1), 1)
    return (np.empty(n_prototypes, dtype=np.int64), np.empty(n_prototypes), np.empty(k), np.empty(k, dtype=np.int64))


def compile_all() -> None:
    """Compile every kernel on a tiny problem (outside any timing)."""
    rng = np.random.default_rng(0)
    P = rng.normal(size=(16, 8))
    stream = rng.normal(size=(4, 8))
    rates = np.full(4, 0.01)
    seed_numba(0)
    for method, tau, k in (("ng", None, None), ("ipw_odkm", None, None), ("bpm", 0.0, None), ("bpm", 0.25, None),
                           ("subsampled_ng", 0.25, None), ("scale_corrected_subsampled_ng", 0.25, None),
                           ("truncated_ng", None, 5), ("pde_truncated_ng", None, 5), ("bpm_topk", 0.25, 3)):
        q = parameters(method, 8.0, tau, k)
        cand, dist, top_d, top_i = buffers(16, k)
        learn_segment(P, stream, rates, 0, 4, q["code"], q["p"], q["first"], q["ratio"], q["k"], cand, dist, top_d,
                      top_i)
        update_draw(P, stream[0], 0.01, q["code"], q["p"], q["first"], q["ratio"], q["k"], cand, dist, top_d, top_i)
