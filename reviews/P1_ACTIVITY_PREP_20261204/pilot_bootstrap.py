"""Small P1 bootstrap-t development run; the only responses are synthetic."""
from concurrent.futures import ProcessPoolExecutor
import json
from time import perf_counter

import numpy as np
from scipy.stats import norm

from pilot_refit import base, design, family, fit, flux, hemi, time
from sharpbl import bq_core as core

B = 39
OUTER = 12
WORKERS = 4


def simulate(rng, mean, *, phi, kappa, ar_sd, family_sd, residual_sd, heavy=False):
    innovation = rng.standard_normal((design.n_t, 2))
    innovation[:, 1] = kappa * innovation[:, 0] + np.sqrt(1 - kappa**2) * innovation[:, 1]
    ar = innovation.copy()
    for t in range(1, design.n_t):
        ar[t] = phi * ar[t-1] + np.sqrt(1 - phi**2) * innovation[t]
    fam = rng.standard_normal(family.max() + 1)
    eps = rng.standard_t(4, design.n) / np.sqrt(2) if heavy else rng.standard_normal(design.n)
    return mean + ar_sd * ar[time, hemi] + family_sd * fam[family] + residual_sd * eps


def case(index):
    started = perf_counter()
    outer_rng = np.random.default_rng(np.random.SeedSequence([2026120404, index, 0]))
    boot_rng = np.random.default_rng(np.random.SeedSequence([2026120404, index, 1]))
    y = simulate(outer_rng, design.X @ base, phi=.9, kappa=.5, ar_sd=6, family_sd=4,
                 residual_sd=28 * np.exp(-.25 * flux), heavy=True)
    observed = fit(y, return_covariance=True)
    if observed is None or not np.isfinite(observed[1]) or observed[1] <= 0:
        return dict(case=index, outer_valid=False)
    estimate, se, phi, theta, params = observed
    p = core.unpack(design, params)
    mean = design.X @ theta
    fail = 0
    statistics = []
    while len(statistics) < B and fail <= 2:
        y_star = simulate(boot_rng, mean, phi=p["phi"], kappa=p["kappa"], ar_sd=p["sigma_x"],
                          family_sd=p["sigma_f"], residual_sd=p["sigma0"] * np.exp(p["q"] * flux))
        fit_star = fit(y_star, start=params)
        if fit_star is None or not np.isfinite(fit_star[1]) or fit_star[1] <= 0:
            fail += 1
        else:
            statistics.append((fit_star[0] - estimate) / fit_star[1])
    q = norm.ppf(.975)
    direct = [estimate - q * se, estimate + q * se]
    bootstrap = ([estimate - max(statistics) * se, estimate - min(statistics) * se]
                 if len(statistics) == B else None)
    return dict(case=index, outer_valid=True, phi_est=phi, failures=fail, direct=direct,
                bootstrap=bootstrap, worker_seconds=round(perf_counter() - started, 2))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for record in pool.map(case, range(OUTER)):
            print(json.dumps(record), flush=True)
