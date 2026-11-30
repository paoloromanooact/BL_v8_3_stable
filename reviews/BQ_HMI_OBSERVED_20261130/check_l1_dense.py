"""Independent check of the observed L1 result (Claude, 30 Nov): at the saved optimum of each model, the Gaussian
log-likelihood recomputed with the DENSE covariance (bq_core_selftest.dense_cov, Cholesky, GLS by least squares on the
whitened system), the Delta BIC recomputed from it, and the gradient of the profile log-likelihood by central
differences (step 1e-4 in the sampling coordinates) to confirm an interior maximum. Reads the observed response only
through the frozen path (freeze gate and job authorization of bq_bic_l1)."""
import dataclasses, json, math, sys
from pathlib import Path
import numpy as np
from scipy.linalg import cholesky, solve_triangular
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python")); sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1, bq_l1_profile as PR
from bq_core_selftest import dense_cov
from sharpbl import bq_core as B
from types import SimpleNamespace
O = ROOT / "reviews/BQ_HMI_OBSERVED_20261130"
res = json.loads((O / "L1_BIC/RESULT.json").read_text())
d0 = L1.design(False)
y = np.asarray(L1.response(SimpleNamespace(response="observed", observed_manifest=str(ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json"), response_rep=0), d0), float)
out = {}
for m in ("M0", "MQ"):
    d = dataclasses.replace(d0, with_beta=(m == "MQ"), with_v=False)
    x = np.array(res["fits"][m]["x_hat"])
    C = cholesky(dense_cov(d, B.unpack(d, x)), lower=True)
    wy, wX = solve_triangular(C, y, lower=True), solve_triangular(C, d.X, lower=True)
    coef = np.linalg.lstsq(wX, wy, rcond=None)[0]
    r = wy - wX @ coef
    ll = -0.5 * (d.n * B.LOG2PI + 2 * np.log(np.diag(C)).sum() + r @ r)
    ev = PR.profile_l1(d, y)
    g = []
    for i in range(len(x)):
        e = np.zeros(len(x)); e[i] = 1e-4
        g.append((ev(x + e)[0] - ev(x - e)[0]) / 2e-4)
    out[m] = dict(loglik_saved=res["fits"][m]["loglik"], loglik_dense=float(ll), diff=float(ll - res["fits"][m]["loglik"]),
                  beta_dense=float(coef[-1]) if m == "MQ" else None, gradient=[float(v) for v in g], max_abs_gradient=float(np.max(np.abs(g))))
dl = out["MQ"]["loglik_dense"] - out["M0"]["loglik_dense"]
out["two_delta_loglik_dense"] = 2 * dl
out["delta_bic_dense"] = {k: -2 * dl + math.log(n) for k, n in L1.N_PENALTY.items()}
(O / "L1_BIC/CHECK_DENSE.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: (v if not isinstance(v, dict) or "gradient" not in v else {kk: v[kk] for kk in ("loglik_saved", "loglik_dense", "diff", "beta_dense", "max_abs_gradient")}) for k, v in out.items()}, indent=1))

# refinement: from the saved optimum, L-BFGS-B with tight tolerances inside the same bounds; the change of l shows
# whether the residual gradient matters for 2 dl
from scipy.optimize import minimize
ref = {}
for m in ("M0", "MQ"):
    d = dataclasses.replace(d0, with_beta=(m == "MQ"), with_v=False)
    ev = PR.profile_l1(d, y)
    x = np.array(res["fits"][m]["x_hat"])
    r2 = minimize(lambda z: -ev(z)[0], x, method="L-BFGS-B", bounds=L1.BOUNDS, options=dict(ftol=1e-15, gtol=1e-9, maxiter=5000))
    ref[m] = dict(loglik_refined=float(-r2.fun), gain=float(-r2.fun - res["fits"][m]["loglik"]), x_refined=[float(v) for v in r2.x],
                  kappa_refined=float(np.tanh(r2.x[4])), names_largest_gradient=d.names()[int(np.argmax(np.abs(out[m]["gradient"])))])
ref["two_delta_loglik_refined"] = 2 * (ref["MQ"]["loglik_refined"] - ref["M0"]["loglik_refined"])
ref["delta_bic_refined"] = {k: -ref["two_delta_loglik_refined"] + math.log(n) for k, n in L1.N_PENALTY.items()}
(O / "L1_BIC/CHECK_REFINED.json").write_text(json.dumps(ref, indent=2) + "\n")
print(json.dumps({m: {k: ref[m][k] for k in ("gain", "kappa_refined", "names_largest_gradient")} for m in ("M0", "MQ")}),
      round(ref["two_delta_loglik_refined"], 4), {k: round(v, 3) for k, v in ref["delta_bic_refined"].items()})
