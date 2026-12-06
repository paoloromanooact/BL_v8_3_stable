"""Claude's check of Codex's P1 smoke: are the odd phi-hat values local optima? Same replicates (same seeds), REML from
several starts; compare the REML value and the contrast."""
import numpy as np
from scipy.linalg import cho_solve
from scipy.optimize import minimize
import stress_generators as SG
import pilot_refit as PR
from sharpbl import bq_core as core

def reml_val(p, y):
    s = core._system(PR.design, p, y)
    ldet = np.log(s["D"]).sum() + s["ldK"] + s["ldf"] + 2 * np.log(s["cb"][-1]).sum()
    fd = 2 * np.log(np.diag(s["cs"][0])).sum()
    q = y @ (s["w"] * y) - s["quad_f"] - s["bx"] @ s["Sx_b"] - s["r"] @ s["st"]
    return float(.5 * (ldet + fd + q))

for name, i in (("dispersion_floor", 0), ("ar2_negative_kappa", 1)):
    index = list(SG.SCENARIOS).index(name)
    rng = np.random.default_rng(np.random.SeedSequence([SG.SMOKE_SEED, index, i]))
    y, truth = SG.simulate(name, (0., -2., 2.)[i], rng)
    print(name, "truth", truth)
    for phi0 in (-0.6, 0.0, 0.5, 0.88, 0.97):
        x0 = np.array([np.log(28), -.15, np.log(6), np.arctanh(phi0), .3, np.log(4)])
        r = minimize(lambda p: reml_val(p, y), x0, method="L-BFGS-B", bounds=PR.bounds)
        s = core._system(PR.design, r.x, y)
        est = float(PR.contrast @ s["st"]); se = float(np.sqrt(PR.contrast @ cho_solve(s["cs"], PR.contrast)))
        print(f"  start phi {phi0:+.2f}: REML {r.fun:.3f} phi-hat {np.tanh(r.x[3]):+.3f} sx {np.exp(r.x[2]):.2f} est {est:+.2f} se {se:.2f} ok {r.success}")
