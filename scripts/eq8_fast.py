"""Fast drop-in replacements for the frozen runner's sse_for and fit_denominator (scripts/eq8_hmi_r1.py), for step B1.

The runner fits y ~ (C beta) / D by weighted least squares (numpy lstsq, SVD) at every evaluation of a denominator; one
procedure makes ~1500 evaluations per fit and ~40 fits per out-of-block verification. Here, with the same algorithm:
  - the weighted normal equations are formed from precomputed products K_i = C_i C_i' (rows of the training mask cached),
    G(D) = sum_i w_i K_i / D_i^2, b(D) = sum_i w_i C_i y_i / D_i, beta = G^-1 b, SSE = sum w y^2 - b'beta;
  - the 17-point grid of a one-parameter denominator is evaluated in one batch;
  - the refinement uses the runner's optimiser (bounded Brent, xatol 1e-6; L-BFGS-B with the same starts for k > 1);
  - ill-conditioned systems, or an SSE tiny relative to sum w y^2, fall back to the runner's sse_for.
install(E) replaces E.sse_for and E.fit_denominator in the imported runner module (the file is unchanged); every runner
function (fit_models, heldout, margin_stats, procedure) then uses them. Equivalence is checked against the runner.
"""
import numpy as np
from scipy.optimize import minimize, minimize_scalar

_orig = {}
_cache = {}
COND_MAX = 1e12
GOLD = (np.sqrt(5) - 1) / 2


def _prep(lv, mask, C, y):
    """Training-set products, cached by identity (the cache holds references, so identities are not reused)."""
    c = _cache
    if not (c.get("lv") is lv and c.get("mask") is mask and c.get("C") is C and c.get("y") is y):
        Cm, wm, ym = C[mask], lv.w[mask], y[mask]
        p = Cm.shape[1]
        iu = np.triu_indices(p)
        c.clear()
        c.update(lv=lv, mask=mask, C=C, y=y, wm=wm, Cy=Cm * ym[:, None], yy=float(np.sum(wm * ym * ym)), p=p, iu=iu,
                 K=(Cm[:, :, None] * Cm[:, None, :])[:, iu[0], iu[1]])
    return c


def batch_sse(Ds, y, lv, mask, C=None):
    """SSE and beta for several denominators at once (Ds: m x n_all)."""
    C = lv.C if C is None else C
    c = _prep(lv, mask, C, y)
    Dm = Ds[:, mask]
    Gu = (c["wm"] / Dm ** 2) @ c["K"]
    G = np.zeros((len(Ds), c["p"], c["p"]))
    G[:, c["iu"][0], c["iu"][1]] = Gu
    G = G + np.triu(G, 1).transpose(0, 2, 1)
    b = (c["wm"] / Dm) @ c["Cy"]
    d = np.sqrt(np.einsum("mii->mi", G))
    good = np.all(d > 0, axis=1)
    out = [None] * len(Ds)
    if good.any():
        dg = d[good]
        Gs = G[good] / (dg[:, :, None] * dg[:, None, :])
        ev = np.linalg.eigvalsh(Gs)
        ok = (ev[:, 0] > 0) & (ev[:, -1] < COND_MAX * ev[:, 0])     # well conditioned: solve only these
        if ok.any():
            gi = np.flatnonzero(good)[ok]
            bo, do = b[gi], dg[ok]
            beta = np.linalg.solve(Gs[ok], (bo / do)[:, :, None])[:, :, 0] / do
            sse = c["yy"] - np.einsum("mi,mi->m", bo, beta)
            for j, sj, bj in zip(gi, sse, beta):
                if sj > 1e-8 * c["yy"]:
                    out[j] = (float(sj), bj)
    for j in range(len(Ds)):
        if out[j] is None:
            out[j] = _orig["sse_for"](Ds[j], y, lv, mask, C)
    return out


def sse_for(D, y, lv, mask, C=None):
    return batch_sse(D[None, :], y, lv, mask, C)[0]


def fit_denominator(U, y, lv, mask, C=None):
    """Same algorithm and constants as the runner's fit_denominator (grid + bounded Brent; L-BFGS-B starts)."""
    E = _orig["module"]
    k = U.shape[1]
    if k == 0:
        s, b = sse_for(np.ones(len(y)), y, lv, mask, C)
        return s, np.zeros(0), b

    def f(cv):
        return sse_for(1 + U @ cv, y, lv, mask, C)[0]

    if k == 1:
        grid = np.concatenate([[0.0], np.logspace(-3, np.log10(E.A_MAX), 16)])
        vals = [s for s, _ in batch_sse(1 + grid[:, None] * U[:, 0][None, :], y, lv, mask, C)]
        i = int(np.argmin(vals))
        lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
        best = (vals[i], grid[i])
        if hi > lo:
            r = minimize_scalar(lambda a: f(np.array([a])), bounds=(lo, hi), method="bounded", options=dict(xatol=1e-6))
            if r.fun < best[0]:
                best = (float(r.fun), float(r.x))
        cv = np.array([best[1]])
    else:
        starts = [np.zeros(k), np.full(k, 0.1), np.full(k, 1.0)]
        for j in range(k):
            e = np.zeros(k)
            e[j] = 1.0
            starts.append(e)
        def fg(cv):
            h = np.where(cv + 1e-8 > E.A_MAX, -1e-8, 1e-8)
            pts = np.vstack([cv, cv + np.diag(h)])
            vals = np.array([s for s, _ in batch_sse(1 + pts @ U.T, y, lv, mask, C)])
            return vals[0], (vals[1:] - vals[0]) / h

        res = [minimize(fg, s0, jac=True, method="L-BFGS-B", bounds=[(0, E.A_MAX)] * k) for s0 in starts]
        cv = min(res, key=lambda r: r.fun).x
    s, b = sse_for(1 + U @ cv, y, lv, mask, C)
    return s, cv, b


def golden_batch(fun_batch, lo, hi, xatol=1e-6):
    """Vectorised golden-section minimisation on brackets [lo_j, hi_j]; fun_batch(x: array) -> array of SSE."""
    lo, hi = np.asarray(lo, float).copy(), np.asarray(hi, float).copy()
    x1 = hi - GOLD * (hi - lo)
    x2 = lo + GOLD * (hi - lo)
    f1, f2 = fun_batch(x1), fun_batch(x2)
    while np.any(hi - lo > xatol):
        left = f1 < f2
        hi = np.where(left, x2, hi)
        lo = np.where(left, lo, x1)
        nx1 = np.where(left, hi - GOLD * (hi - lo), x2)
        nx2 = np.where(left, x1, lo + GOLD * (hi - lo))
        nf = fun_batch(np.where(left, nx1, nx2))
        f1, f2 = np.where(left, nf, f2), np.where(left, f1, nf)
        x1, x2 = nx1, nx2
    xb = np.where(f1 < f2, x1, x2)
    return xb, np.minimum(f1, f2)


def fit_models(y, lv, P, mask, C=None):
    """The runner's fit_models with all one-parameter profiles fitted together: one batch for the 17-point grids, one
    batch per golden-section step for the refinement (xatol 1e-6, inside the same grid bracket as the runner)."""
    E = _orig["module"]
    t2, rate = E.u_columns(P)
    rs = (rate / E.RATE_SCALE) ** 2
    cols = {("M1",): t2[0], ("Mchi",): rs}
    for tau in E.TAU_GRID:
        cols[("M2", tau)] = E.tau_u(t2[0], rate, tau)
    for lag in E.LAGS:
        cols[("M3", lag)] = t2[lag]
    for k in E.KAPPAS:
        cols[("M5", k)] = (P[f"M{k}"].to_numpy() / E.T_SCALE) ** 2
    keys = list(cols)
    U = np.array([cols[k] for k in keys])                                  # families x n
    grid = np.concatenate([[0.0], np.logspace(-3, np.log10(E.A_MAX), 16)])
    vals = np.array([s for s, _ in batch_sse((1 + grid[None, :, None] * U[:, None, :]).reshape(-1, U.shape[1]),
                                                y, lv, mask, C)]).reshape(len(keys), len(grid))
    i = vals.argmin(axis=1)
    lo, hi = grid[np.maximum(i - 1, 0)], grid[np.minimum(i + 1, len(grid) - 1)]
    best_a, best_s = grid[i], vals[np.arange(len(keys)), i]
    ref = hi > lo
    if ref.any():
        idx = np.flatnonzero(ref)

        def fb(x):
            return np.array([s for s, _ in batch_sse(1 + x[:, None] * U[idx], y, lv, mask, C)])

        xa, fa = golden_batch(fb, lo[idx], hi[idx])
        better = fa < best_s[idx]
        best_a[idx[better]], best_s[idx[better]] = xa[better], fa[better]
    final = batch_sse(1 + best_a[:, None] * U, y, lv, mask, C)
    fit = {k: (s, np.array([a]), b) for k, a, (s, b) in zip(keys, best_a, final)}
    m = {}
    m["M0"] = (*fit_denominator(np.zeros((len(y), 0)), y, lv, mask, C), {})
    m["M1"] = (*fit[("M1",)], {})
    prof = [(tau, *fit[("M2", tau)]) for tau in E.TAU_GRID]
    best = min(prof, key=lambda p: (p[1] * (1 - E.TIE), p[0]))
    best = min([p for p in prof if p[1] <= best[1] * (1 + E.TIE)], key=lambda p: p[0])
    m["M2"] = (best[1], best[2], best[3], {"tau": best[0], "profile": [(p[0], p[1], float(p[2][0])) for p in prof]})
    m["M2b"] = (*fit_denominator(np.column_stack([t2[0], rs]), y, lv, mask, C), {})
    m["Mchi"] = (*fit[("Mchi",)], {})
    lb = min([(lag, *fit[("M3", lag)]) for lag in E.LAGS], key=lambda p: (p[1], p[0]))
    m["M3"] = (lb[1], lb[2], lb[3], {"lag": lb[0]})
    up, dn = np.where(rate > 0, rs, 0.0), np.where(rate < 0, rs, 0.0)
    m["M4"] = (*fit_denominator(np.column_stack([t2[0], up, dn]), y, lv, mask, C), {})
    mb = min([(k, *fit[("M5", k)]) for k in E.KAPPAS], key=lambda p: (p[1], p[0]))
    m["M5"] = (mb[1], mb[2], mb[3], {"kappa": mb[0]})
    return m


def install(E):
    if not _orig:
        _orig.update(module=E, sse_for=E.sse_for, fit_denominator=E.fit_denominator, fit_models=E.fit_models)
    E.sse_for = sse_for
    E.fit_denominator = fit_denominator
    E.fit_models = fit_models


def uninstall(E):
    if _orig:
        E.sse_for = _orig["sse_for"]
        E.fit_denominator = _orig["fit_denominator"]
        E.fit_models = _orig["fit_models"]
