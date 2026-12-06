"""Measure P1 contrast recovery after estimating covariance on synthetic data only."""
import argparse
import json
from time import perf_counter

import numpy as np
from scipy.linalg import cho_solve
from scipy.optimize import minimize
from scipy.stats import norm

from sharpbl import bq_core as core
from sharpbl.bq_design import design_frame

frame = design_frame()
cycle_cell = 2 * (frame.cyc.to_numpy() == 25) + (frame.hemisphere.to_numpy() == "S")
time = (frame.CR - frame.CR.min()).to_numpy()
hemi = (frame.hemisphere == "S").to_numpy().astype(int)
latitude = frame.sinlat.to_numpy()
activity = frame.A_monthly.to_numpy()
flux = np.log(frame.phi.to_numpy() / np.median(frame.phi))
_, family = np.unique(frame.family_id, return_inverse=True)
cell_indicator = np.eye(4)[cycle_cell]
quartiles = np.array([np.quantile(activity[cycle_cell == k], [.25, .75]) for k in range(4)])
design = core.Design(time, hemi, latitude, activity, flux, cycle_cell, family,
                     int(time.max()) + 1, 4, with_beta=False)
design.X = np.column_stack((cell_indicator, cell_indicator * latitude[:, None],
                            cell_indicator * (activity - quartiles.mean(axis=1)[cycle_cell])[:, None]))
design.m = design.X.shape[1]
design.vprior = np.full(design.m, np.inf)
contrast = np.r_[np.zeros(8), np.diff(quartiles).ravel() / 4]
base = np.r_[np.linspace(2, 8, 8), np.zeros(4)]
starts = [np.array([np.log(28), -.15, np.log(6), np.arctanh(phi), .3, np.log(4)]) for phi in (.5, .88)]
bounds = [(0, 6), (-2, 2), (-5, 5), (-3.5, 3.5), (-3.5, 3.5), (-5, 5)]


def fit(y, return_covariance=False, start=None):
    def reml(p):
        s = core._system(design, p, y)
        ldet = np.log(s["D"]).sum() + s["ldK"] + s["ldf"] + 2 * np.log(s["cb"][-1]).sum()
        fixed_det = 2 * np.log(np.diag(s["cs"][0])).sum()
        quadratic = y @ (s["w"] * y) - s["quad_f"] - s["bx"] @ s["Sx_b"] - s["r"] @ s["st"]
        return float(.5 * (ldet + fixed_det + quadratic))

    first = minimize(reml, starts[0] if start is None else start, method="L-BFGS-B", bounds=bounds)
    result = first if first.success else minimize(reml, starts[1], method="L-BFGS-B", bounds=bounds)
    if not result.success or not np.isfinite(result.fun):
        return None
    s = core._system(design, result.x, y)
    se = float(np.sqrt(contrast @ cho_solve(s["cs"], contrast)))
    summary = float(contrast @ s["st"]), se, float(np.tanh(result.x[3]))
    return (*summary, s["st"], result.x) if return_covariance else summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reps", type=int, default=60)
    args = parser.parse_args()
    rng = np.random.default_rng(2026120402)
    start_time = perf_counter()
    for phi, heavy, effect in ((0, False, 0), (.9, True, 0), (.9, True, 4)):
        coefficients = base.copy()
        coefficients[8:] = effect / (contrast[8:].sum())
        fixed = design.X @ coefficients
        completed = []
        for _ in range(args.reps):
            innovations = rng.standard_normal((design.n_t, 2))
            innovations[:, 1] = .5 * innovations[:, 0] + np.sqrt(.75) * innovations[:, 1]
            ar = innovations.copy()
            for t in range(1, design.n_t):
                ar[t] = phi * ar[t-1] + np.sqrt(1 - phi**2) * innovations[t]
            f = rng.standard_normal(family.max() + 1)
            if heavy:
                noise = rng.standard_t(4, design.n) * np.exp(-.25 * flux) / np.sqrt(2)
            else:
                noise = rng.standard_normal(design.n)
            result = fit(fixed + 6 * ar[time, hemi] + 4 * f[family] + 28 * noise)
            if result is not None:
                completed.append(result)
        out = np.asarray(completed).reshape(-1, 3)
        z = norm.ppf(.975)
        rec = dict(phi=phi, heavy=heavy, effect_per_thousand=effect, total=args.reps, valid=len(out),
                   cover=int((abs(out[:, 0] - effect) <= z * out[:, 1]).sum()),
                   reject_zero=int((abs(out[:, 0]) > z * out[:, 1]).sum()),
                   median_se=float(np.median(out[:, 1])), median_phi=float(np.median(out[:, 2])),
                   seconds=round(perf_counter() - start_time, 2))
        print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
