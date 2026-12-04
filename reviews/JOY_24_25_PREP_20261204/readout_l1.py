"""Descriptive Joy contrasts from the archived BQ L1 fits. Loads no observed tilt."""
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cho_solve

from sharpbl import bq_core
from bq_smc_stability import design

root = Path(__import__("bq_smc_stability").__file__).resolve().parents[1]
archive = root / "reviews/BQ_HMI_OBSERVED_20261130"
fits = json.loads((archive / "L1_BIC/RESULT.json").read_text())["fits"]
reference = json.loads((archive / "JOY_SLOPES_AND_RESIDUALS.json").read_text())
scale = np.sin(np.deg2rad(16))
out = {}
for name in ("M0", "MQ"):
    d = design()
    d.with_beta = name == "MQ"
    d.__post_init__()
    d.vprior[:] = np.inf
    fit = fits[name]
    system = bq_core._system(d, np.asarray(fit["x_hat"]), np.zeros(d.n))
    covariance = cho_solve(system["cs"], np.eye(d.m))
    coefficients = np.asarray(fit["coefficients"])
    contrasts = {}
    for label, weights in {
        "N": [-1, 0, 1, 0],
        "S": [0, -1, 0, 1],
        "N_and_S_equal_weight": [-0.5, -0.5, 0.5, 0.5],
    }.items():
        c = np.zeros(d.m)
        c[:4] = weights
        estimate = float(c @ coefficients)
        se = float(np.sqrt(c @ covariance @ c))
        if label in ("N", "S"):
            archived = reference[name]["c25-c24 " + label]
            np.testing.assert_allclose([estimate, se], [archived["diff"], archived["se"]], atol=1e-8)
        ci = [estimate - 1.96 * se, estimate + 1.96 * se]
        contrasts[label] = dict(estimate=estimate, se=se, nominal_ci95=ci,
                                at_16_deg=[float(scale * v) for v in [estimate, *ci]])
    out[name] = contrasts
print(json.dumps(out, indent=2))
