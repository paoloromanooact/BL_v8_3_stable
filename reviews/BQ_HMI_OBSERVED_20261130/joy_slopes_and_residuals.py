"""Descriptive analyses on the frozen observed L1 fits (Claude, 30 Nov 2026, after the first result; NOT predefined in
the protocol, reported as such):
1. Joy slopes per cycle x hemisphere at the ML optimum: GLS coefficients and their covariance (X' Sigma^-1 X)^-1
   conditional on the ML covariance parameters (the uncertainty of those parameters is not propagated), with the
   differences cycle 25 - cycle 24 per hemisphere and South - North per cycle.
2. Residual diagnosis for the L1 M0 fit: shared part (coefficients, AR(1) states, families) averaged over 200 joint draws
   of the latents given the ML parameters (numpy default_rng(36_470_000)); standardized residuals
   r = (y - mean) / sigma_i; lag 1-6 correlation of the (CR, hemisphere) mean residuals within each hemisphere; tail
   fraction |r| > 3 by terciles of region flux and |latitude|, and by family type (singleton / replicated).
Reads the observed response only through the frozen gate and job authorization of bq_bic_l1."""
import dataclasses, json, sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy.linalg import cho_solve
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python")); sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1
from sharpbl import bq_core as B
O = ROOT / "reviews/BQ_HMI_OBSERVED_20261130"
res = json.loads((O / "L1_BIC/RESULT.json").read_text())
d0 = L1.design(False)
y = np.asarray(L1.response(SimpleNamespace(response="observed", observed_manifest=str(ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json"), response_rep=0), d0), float)
out = {}
cells = ["c24N", "c24S", "c25N", "c25S"]
for m in ("M0", "MQ"):
    d = dataclasses.replace(d0, with_beta=(m == "MQ"), with_v=False)
    x = np.array(res["fits"][m]["x_hat"])
    fx = dataclasses.replace(d); fx.vprior = np.full(d.m, np.inf)
    sy = B._system(fx, x, y)
    coef = np.asarray(sy["st"], float); cov = cho_solve(sy["cs"], np.eye(d.m))
    se = np.sqrt(np.diag(cov))
    r = {c: dict(k=float(coef[i]), se=float(se[i])) for i, c in enumerate(cells)}
    if m == "MQ":
        r["beta"] = dict(k=float(coef[4]), se=float(se[4]))
    def diff(i, j):
        v = np.zeros(d.m); v[i] = 1; v[j] = -1
        return dict(diff=float(v @ coef), se=float(np.sqrt(v @ cov @ v)))
    r["c25-c24 N"] = diff(2, 0); r["c25-c24 S"] = diff(3, 1); r["S-N c24"] = diff(1, 0); r["S-N c25"] = diff(3, 2)
    out[m] = r
# residual diagnosis, M0
d = dataclasses.replace(d0, with_beta=False, with_v=False)
x = np.array(res["fits"]["M0"]["x_hat"])
rng = np.random.default_rng(36_470_000)
mean = np.mean([B.draw_latents(d, x, y, rng)[4] for _ in range(200)], axis=0)
p = B.unpack(d, x)
rr = (y - mean) / (p["sigma0"] * np.exp(p["q"] * d.lphi))
key = d.t * 2 + d.h
s_ = np.bincount(key, weights=rr, minlength=2 * d.n_t); c_ = np.bincount(key, minlength=2 * d.n_t)
M = np.where(c_ > 0, s_ / np.maximum(c_, 1), np.nan).reshape(d.n_t, 2)
lag = {}
for h, hn in ((0, "N"), (1, "S")):
    for L in range(1, 7):
        a, b = M[:-L, h], M[L:, h]; ok = np.isfinite(a) & np.isfinite(b)
        lag[f"{hn} lag{L}"] = dict(r=float(np.corrcoef(a[ok], b[ok])[0, 1]), pairs=int(ok.sum()))
for L in range(1, 4):
    a, b = M[:-L], M[L:]; ok = np.isfinite(a) & np.isfinite(b)
    lag[f"N-S same CR"] = dict(r=float(np.corrcoef(M[np.isfinite(M).all(1), 0], M[np.isfinite(M).all(1), 1])[0, 1]), pairs=int(np.isfinite(M).all(1).sum()))
tails = {"all": float(np.mean(np.abs(rr) > 3))}
for name, v in (("flux", d.lphi), ("abs_lat", np.abs(np.degrees(np.arcsin(d.s))))):
    q1, q2 = np.quantile(v, [1 / 3, 2 / 3])
    for lab, msk in (("low", v <= q1), ("mid", (v > q1) & (v <= q2)), ("high", v > q2)):
        tails[f"{name} {lab}"] = dict(frac=float(np.mean(np.abs(rr[msk]) > 3)), n=int(msk.sum()))
fs = np.bincount(d.fam)[d.fam]
tails["singleton"] = dict(frac=float(np.mean(np.abs(rr[fs == 1]) > 3)), n=int((fs == 1).sum()))
tails["replicated"] = dict(frac=float(np.mean(np.abs(rr[fs > 1]) > 3)), n=int((fs > 1).sum()))
out["residuals_M0"] = dict(lag_correlation=lag, tails=tails, note="expected tail fraction under Gaussian residuals 0.0027; under t4 with variance 1 about 0.013")
(O / "JOY_SLOPES_AND_RESIDUALS.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=1))
