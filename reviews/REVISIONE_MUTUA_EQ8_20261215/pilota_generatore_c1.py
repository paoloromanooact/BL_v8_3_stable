# Pilot: T1 (kappa of the double count) and generator-only reproduction stats under M1 null, C vs corrected C1.
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_hmi_protocolC as PC
E = PC.E
E.set_scale("sqrt")
design = E.setup()
g = PC.EmpiricalGenerator(design, PC.observed_response(design["regions"]))
lv = g.levels["R1"]
w = lv.w
idx = 2 * g.cr + pd.Categorical(lv.hemisphere, categories=["N", "S"]).codes
n = 2 * (g.cr.max() + 1)
W = np.bincount(idx, weights=w, minlength=n)
occ = W > 0
# T1: S_c = sum_f (sum_{i in f,c} w_i eps_i)^2 / W_c^2
key = idx * (g.family_count + 1) + g.family
fam_sum = pd.Series(w * g.within_residual).groupby(key).sum()
fam_cell = fam_sum.index.to_numpy() // (g.family_count + 1)
S = np.bincount(fam_cell, weights=fam_sum.to_numpy() ** 2, minlength=n)[occ] / W[occ] ** 2
u2 = g.cell_residual.reshape(-1)[occ] ** 2
print("T1 kappa (R1 cells) =", S.mean() / u2.mean(), " cells", occ.sum())
fam_per_cell = pd.Series(g.family).groupby(idx).nunique()
print("families per cell: mean", fam_per_cell.mean(), "share >1:", (fam_per_cell > 1).mean())

def m1_stats(y, lvl, P):
    fits = {"M1": (*E.fit_denominator(E.u_columns(P)[0][0][:, None], y, lvl, np.ones(len(y), bool)), {})}
    return E.adequacy_stats(y, lvl, P, fits, "M1")

obs = json.loads(PC.FIT.read_text())["A_primary"]
print("observed", {L: obs[L]["fit"]["adequacy"]["M1"] for L in ("R1", "C2")})

def draw(seed, L, recenter):
    rng = np.random.default_rng(seed)
    nn = len(g.cell_residual)
    kern = np.ones(L) / np.sqrt(L)
    white = rng.normal(size=(nn + L - 1, 2))
    Wd = np.column_stack([np.convolve(white[:, h], kern, "valid") for h in range(2)])
    cell = g.cell_residual * Wd
    sgn = rng.choice([-1, 1], size=g.family_count)
    eps = g.within_residual * sgn[g.family]
    if recenter:
        m = np.bincount(idx, weights=w * eps, minlength=n)
        eps = eps - (m / np.where(W > 0, W, 1))[idx]
    return g.means[tuple({"kind": "M1"}.items())] + cell[g.cell] + eps

for L in (6, 12, 24):
    for rec in (False, True):
        res = {"R1": [], "C2": []}
        for r in range(200):
            y = draw(90_000_000 + r, L, rec)
            for name, lvl in g.levels.items():
                res[name].append(m1_stats(lvl.aggregate(y), lvl, g.predictors[name]))
        out = []
        for name in ("R1", "C2"):
            sd = np.array([x["sd_cell"] for x in res[name]]); ar = np.array([x["ar1_cell"] for x in res[name]])
            out.append(f"{name}: sd mean {sd.mean():.2f} [{np.quantile(sd,.025,method='lower'):.2f},{np.quantile(sd,.975,method='higher'):.2f}] "
                       f"rms {np.sqrt((sd**2).mean()):.2f}; ar1 mean {ar.mean():.3f} [{np.quantile(ar,.025,method='lower'):.3f},{np.quantile(ar,.975,method='higher'):.3f}]")
        print(f"L={L} recenter={rec} | " + " | ".join(out), flush=True)
