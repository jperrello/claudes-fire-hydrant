"""Bradley-Terry fits for the J3 pairwise judge (contract C23).

Comparisons are (a, b, s): item a vs item b, s = a's score in [0, 1] (1 win, 0.5 tie, 0 loss). A tie counts as half a
win for each side (paper_mllm-as-a-judge.md req. 2; 3DCodeBench p. 6 "ties scored 0.5/0.5", paper_3dcodebench.md).
The likelihood of one comparison is p^s (1-p)^(1-s) with p = sigmoid(x_a - x_b) (natural-log logits).

Items are either ladder rungs (int k, 0..10) or free items (str, e.g. "ours", "ours@whole").

* `ladder_position`: the anchored fit. Rung k is pinned at strength beta*k (one shared slope beta > 0, fitted), free
  item x at beta*u_x, so u_x is directly its position on the rung scale: S = u_x, clipped to [0, 10]. This is
  "rung k pinned at k" (C23 J3; paper_gpteval3d.md req. 7 pins one anchor, we pin the whole ladder up to scale).
  A weak prior keeps separated data finite (ours beats every rung -> u > 10 -> clipped to 10).
* `fit_bt`: plain BT MLE with optional pinned items, for the free-fit cross-check (`free_position`: fit every rung
  freely, then affine-map the rung strengths onto their indices, S_free = map(ours)).
* `bootstrap`: resample comparisons with replacement (1000 x, paper_3dcodebench.md: 1000-resample bootstrap CIs).
* `elo`: display only, Elo = 1000 + 400/ln10 * logit (c = 400, paper_gpteval3d.md fitting math).
"""
from __future__ import annotations

import math
from typing import Callable, Hashable, Sequence

import numpy as np
from scipy.optimize import minimize

ELO_C = 400.0
N_RUNGS = 11  # L0..L10

Comp = tuple  # (a, b, s)


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500.0, 500.0)))


def elo(logit: float, base: float = 1000.0) -> float:
    """Logit strength -> Elo points (c = 400: a 400-point gap = 10:1 odds)."""
    return base + ELO_C / math.log(10.0) * logit


def _nll(d: np.ndarray, s: np.ndarray, w: np.ndarray):
    """Negative log-likelihood of BT with fractional wins, and its derivative wrt d."""
    # -[s log sig(d) + (1-s) log sig(-d)] = softplus(-d) + (1-s) d
    sp = np.logaddexp(0.0, -d)
    f = float(np.sum(w * (sp + (1.0 - s) * d)))
    g = w * (sigmoid(d) - s)
    return f, g


def ladder_position(comps: Sequence[Comp], prior_u: float = 0.002, prior_b: float = 0.1,
                    u0: float = 5.0, b0: float = 0.0, fixed_beta: float | None = None) -> dict:
    """Anchored fit. Returns {"pos": {item: u (unclipped)}, "S": {item: clipped to [0,10]}, "beta": beta, "n": n}.

    Rung k strength = beta*k, free item strength = beta*u. Priors (Gaussian, weak): u ~ N(u0, 1/sqrt(2*prior_u)),
    log beta ~ N(b0, 1/sqrt(2*prior_b)). `fixed_beta` reuses a slope from an earlier fit (per-framing positions)."""
    free = sorted({x for c in comps for x in c[:2] if isinstance(x, str)})
    idx = {x: i for i, x in enumerate(free)}
    n = len(free)
    if not comps:
        return {"pos": {x: u0 for x in free}, "S": {x: u0 for x in free}, "beta": fixed_beta or 1.0, "n": 0}
    # each comparison: d = beta * (va - vb), v = rung index or u[free]
    ra = np.array([float(a) if not isinstance(a, str) else 0.0 for a, _, _ in comps])
    rb = np.array([float(b) if not isinstance(b, str) else 0.0 for _, b, _ in comps])
    ia = np.array([idx[a] if isinstance(a, str) else -1 for a, _, _ in comps])
    ib = np.array([idx[b] if isinstance(b, str) else -1 for _, b, _ in comps])
    s = np.array([float(c[2]) for c in comps])
    w = np.ones_like(s)

    def unpack(p):
        u = p[:n]
        beta = fixed_beta if fixed_beta is not None else math.exp(p[n])
        return u, beta

    def f(p):
        u, beta = unpack(p)
        va = np.where(ia >= 0, u[np.maximum(ia, 0)] if n else 0.0, ra)
        vb = np.where(ib >= 0, u[np.maximum(ib, 0)] if n else 0.0, rb)
        diff = va - vb
        d = beta * diff
        val, g = _nll(d, s, w)
        grad = np.zeros_like(p)
        if n:
            np.add.at(grad, ia[ia >= 0], (g * beta)[ia >= 0])
            np.subtract.at(grad, ib[ib >= 0], (g * beta)[ib >= 0])
        val += prior_u * float(np.sum((u - u0) ** 2))
        grad[:n] += 2 * prior_u * (u - u0)
        if fixed_beta is None:
            grad[n] = float(np.sum(g * d))  # d(d)/d(log beta) = d
            val += prior_b * (p[n] - b0) ** 2
            grad[n] += 2 * prior_b * (p[n] - b0)
        return val, grad

    p0 = np.full(n + (0 if fixed_beta is not None else 1), u0)
    if fixed_beta is None:
        p0[n] = b0
    r = minimize(f, p0, jac=True, method="L-BFGS-B")
    u, beta = unpack(r.x)
    pos = {x: float(u[i]) for x, i in idx.items()}
    return {"pos": pos, "S": {x: float(min(10.0, max(0.0, v))) for x, v in pos.items()}, "beta": float(beta),
            "n": len(comps)}


def fit_bt(comps: Sequence[Comp], pinned: dict | None = None, l2: float = 1e-3) -> dict:
    """Plain BT MLE (logit strengths) over all items in comps; `pinned` {item: value} are held fixed. With nothing
    pinned the mean strength is held near 0 by the small ridge `l2`."""
    pinned = dict(pinned or {})
    items = sorted({x for c in comps for x in c[:2]}, key=lambda v: (isinstance(v, str), str(v)))
    free = [x for x in items if x not in pinned]
    idx = {x: i for i, x in enumerate(free)}
    a_free = np.array([idx.get(a, -1) for a, _, _ in comps])
    b_free = np.array([idx.get(b, -1) for _, b, _ in comps])
    a_pin = np.array([float(pinned.get(a, 0.0)) for a, _, _ in comps])
    b_pin = np.array([float(pinned.get(b, 0.0)) for _, b, _ in comps])
    s = np.array([float(c[2]) for c in comps])
    w = np.ones_like(s)
    n = len(free)

    def f(x):
        xa = np.where(a_free >= 0, x[np.maximum(a_free, 0)] if n else 0.0, a_pin)
        xb = np.where(b_free >= 0, x[np.maximum(b_free, 0)] if n else 0.0, b_pin)
        val, g = _nll(xa - xb, s, w)
        grad = np.zeros(n)
        np.add.at(grad, a_free[a_free >= 0], g[a_free >= 0])
        np.subtract.at(grad, b_free[b_free >= 0], g[b_free >= 0])
        return val + l2 * float(x @ x), grad + 2 * l2 * x

    r = minimize(f, np.zeros(n), jac=True, method="L-BFGS-B") if n else None
    out = dict(pinned)
    for x, i in idx.items():
        out[x] = float(r.x[i])
    return out


def free_position(comps: Sequence[Comp], item: str = "ours") -> dict:
    """Cross-check: free BT over every item, then least-squares affine map of rung strengths onto rung indices.
    Returns {"S": map(item) clipped, "raw": unclipped, "a": a, "b": b, "rung_strength": {k: logit}, "tau": Kendall
    tau of fitted rung order vs true order}."""
    st = fit_bt(comps)
    rungs = sorted(k for k in st if not isinstance(k, str))
    if len(rungs) < 2 or item not in st:
        return {"S": None, "raw": None, "a": None, "b": None, "rung_strength": {}, "tau": None}
    x = np.array([st[k] for k in rungs])
    y = np.array(rungs, dtype=float)
    A = np.vstack([np.ones_like(x), x]).T
    (a, b), *_ = np.linalg.lstsq(A, y, rcond=None)
    raw = float(a + b * st[item])
    return {"S": float(min(10.0, max(0.0, raw))), "raw": raw, "a": float(a), "b": float(b),
            "rung_strength": {int(k): float(st[k]) for k in rungs}, "tau": kendall_tau(y, x)}


def kendall_tau(x: Sequence[float], y: Sequence[float]) -> float | None:
    x, y = list(x), list(y)
    n = len(x)
    if n < 2:
        return None
    c = d = 0
    for i in range(n):
        for j in range(i + 1, n):
            p = (x[i] - x[j]) * (y[i] - y[j])
            c += p > 0
            d += p < 0
    tot = n * (n - 1) / 2
    return (c - d) / tot


def bootstrap(comps: Sequence[Comp], stat: Callable[[list], float], n: int = 1000, seed: int = 0,
              groups: Sequence[Hashable] | None = None) -> dict:
    """Resample comparisons (or whole groups, if `groups` gives a group id per comparison) with replacement and
    recompute `stat`. Returns {"lo": P2.5, "hi": P97.5, "median": P50, "n": n}."""
    rng = np.random.default_rng(seed)
    comps = list(comps)
    if not comps:
        return {"lo": None, "hi": None, "median": None, "n": 0}
    if groups is None:
        units = [[c] for c in comps]
    else:
        by: dict = {}
        for c, g in zip(comps, groups):
            by.setdefault(g, []).append(c)
        units = list(by.values())
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(units), len(units))
        sample = [c for i in pick for c in units[i]]
        vals.append(stat(sample))
    v = np.array(vals, dtype=float)
    return {"lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5)),
            "median": float(np.percentile(v, 50)), "n": n}


# ------------------------------------------------------------------ ladder validation helpers (lane ladder-validate)

def pav_blocks(y: Sequence[float], w: Sequence[float] | None = None) -> tuple[list[list[int]], list[float]]:
    """Pool-adjacent-violators (isotonic, non-decreasing) over y in index order. Ties are pooled too (a rung no
    better than the one below cannot be told apart from it). Returns (blocks = lists of indices, block means)."""
    w = [1.0] * len(y) if w is None else [max(1e-9, float(v)) for v in w]
    bl: list[list] = []  # [sum w*y, sum w, idx]
    for i, v in enumerate(y):
        bl.append([w[i] * float(v), w[i], [i]])
        while len(bl) > 1 and bl[-2][0] / bl[-2][1] >= bl[-1][0] / bl[-1][1]:
            b = bl.pop()
            bl[-1][0] += b[0]
            bl[-1][1] += b[1]
            bl[-1][2] += b[2]
    return [b[2] for b in bl], [b[0] / b[1] for b in bl]


def centered_strengths(comps: Sequence[Comp], items: Sequence, l2: float = 1e-3) -> np.ndarray:
    """Free BT strengths of `items` (in that order) shifted to mean 0 (BT is shift-invariant; centring makes
    bootstrap CIs of individual items comparable). Items absent from comps get 0."""
    st = fit_bt(comps, l2=l2) if comps else {}
    x = np.array([float(st.get(i, 0.0)) for i in items])
    return x - x.mean()
