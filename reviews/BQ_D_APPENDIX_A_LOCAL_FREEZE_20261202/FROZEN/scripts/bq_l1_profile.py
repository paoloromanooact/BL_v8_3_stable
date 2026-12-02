"""Prototype for BQ-HMI section 6bis. The executable selftest uses synthetic data only."""

from copy import copy
import sys

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import minimize

from sharpbl import bq_core as core


def profile_l1(design, response):
    """Return the Gaussian ML objective and the GLS coefficients for given covariance parameters."""
    y = np.asarray(response, dtype=float)
    if y.shape != (design.n,) or not np.isfinite(y).all():
        raise ValueError("Expected one finite response per record")
    if np.linalg.matrix_rank(design.X) != design.m:
        raise ValueError("Fixed effects are not identified")
    fixed = copy(design)
    fixed.vprior = np.full(design.m, np.inf)

    def evaluate(x):
        system = core._system(fixed, x, y)
        logdet = (
            np.log(system["D"]).sum()
            + system["ldK"]
            + system["ldf"]
            + 2 * np.log(system["cb"][-1]).sum()
        )
        quadratic = (
            y @ (system["w"] * y)
            - system["quad_f"]
            - system["bx"] @ system["Sx_b"]
            - system["r"] @ system["st"]
        )
        return float(-0.5 * (fixed.n * core.LOG2PI + logdet + quadratic)), system["st"]

    return evaluate


def fit_l1(design, response, starts, bounds):
    """Return all optimizer results, leaving agreement and boundary checks to the caller."""
    evaluate = profile_l1(design, response)
    return [
        minimize(lambda x: -evaluate(x)[0], start, method="L-BFGS-B", bounds=bounds)
        for start in starts
    ]


def selftest():
    from bq_core_selftest import dense_cov, synth_design

    rng = np.random.default_rng(4148)
    worst_ll = 0.0
    worst_coeff = 0.0
    for with_v in (False, True):
        for with_beta in (False, True):
            design = synth_design(rng, n_t=14, n=100, with_v=with_v, with_beta=with_beta)
            x = np.array([2.5, -0.15, 1.5, 0.5, 0.2, 1.3] + ([2.0, 0.3, -0.2] if with_v else []))
            cov = dense_cov(design, core.unpack(design, x))
            chol = cholesky(cov, lower=True)
            y = design.X @ rng.normal(0, 5, design.m) + chol @ rng.standard_normal(design.n)
            ll, coef = profile_l1(design, y)(x)
            whitened_y = solve_triangular(chol, y, lower=True)
            whitened_x = solve_triangular(chol, design.X, lower=True)
            expected_coef = np.linalg.lstsq(whitened_x, whitened_y, rcond=None)[0]
            resid = whitened_y - whitened_x @ expected_coef
            expected_ll = -0.5 * (
                design.n * core.LOG2PI + 2 * np.log(chol.diagonal()).sum() + resid @ resid
            )
            worst_ll = max(worst_ll, abs(ll - expected_ll))
            worst_coeff = max(worst_coeff, np.max(np.abs(coef - expected_coef)))
    assert worst_ll < 1e-9 and worst_coeff < 1e-9
    print(f"GLS/dense: 4/4; max |delta logL|={worst_ll:.2g}; max |delta coefficients|={worst_coeff:.2g}")

    design = synth_design(rng, n_t=18, n=130, with_beta=True)
    x = np.array([2.5, -0.15, 1.5, 0.5, 0.2, 1.3])
    y = rng.multivariate_normal(design.X @ np.array([10., 15., 12., 14., -8.]),
                                dense_cov(design, core.unpack(design, x)))
    bounds = [(0.0, 4.0), (-1.0, 1.0), (-2.0, 4.0), (-2.0, 2.0), (-2.0, 2.0), (-2.0, 4.0)]
    fits = fit_l1(design, y, [x, x + 0.3], bounds)
    assert all(result.success for result in fits)
    assert abs(fits[0].fun - fits[1].fun) < 1e-4
    print(f"Optimisation: two synthetic starts; |delta logL|={abs(fits[0].fun - fits[1].fun):.2g}")


if __name__ == "__main__" and sys.argv[1:] == ["--selftest"]:
    selftest()
