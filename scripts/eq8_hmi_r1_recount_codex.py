"""Independent R1/C2 recount from the row tables exported by the observed fit.

The tables are in the primary sqrt scale, with T0..T6, R7 (per day),
M1/M2/M3/M5/M8, cr and hemisphere. R1 also supplies HARPNUM, T_REC,
cycle, phi_mx, d_cm, lat_mean_deg, age_days, tilt_deg and hale_sign.
C2 supplies only its cell keys and predictors. Its response and
composition are reconstructed from R1.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize_scalar


TAUS = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000)
MARGINS = (.05, .10, .20, .30)
KEY = ["cr", "hemisphere"]
KAPPAS = (1, 2, 3, 5, 8)


def verify_receipt(root):
    a = root / "results/EQ8_HMI/R1/FREEZE_STAGE_A.json"
    b = a.with_name("FREEZE_STAGE_B.json")
    for path in (a, b):
        fingerprints = json.loads(path.read_text())["sha256"]
        if not fingerprints:
            raise ValueError(f"No fingerprints in {path}")
        for name, expected in fingerprints.items():
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Fingerprint mismatch: {name}")
    own_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if own_hash not in fingerprints.values():
        raise ValueError("Fingerprint this recount in stage B before opening the row export")


def observation_tables(regions, cell_predictors):
    regions = regions.copy()
    if regions.duplicated(["HARPNUM", "T_REC"]).any():
        raise ValueError("Duplicate region record")
    lat = np.deg2rad(regions.lat_mean_deg)
    regions["response"] = regions.d_cm / 1e8 * np.cos(lat) * np.sign(lat) * np.sin(
        np.deg2rad(regions.tilt_deg)
    ) * regions.hale_sign
    regions["weight"] = regions.phi_mx / regions.phi_mx.mean()
    regions["latitude"] = regions.lat_mean_deg.abs()
    regions["weighted_response"] = regions.phi_mx * regions.response
    regions["weighted_latitude"] = regions.phi_mx * regions.latitude
    cells = regions.groupby(KEY).agg(
        n=("HARPNUM", "size"), cycles=("cycle", "nunique"), cycle=("cycle", "first"),
        flux=("phi_mx", "sum"), phi_mx=("phi_mx", "mean"), age_days=("age_days", "mean"),
        response=("weighted_response", "sum"), latitude=("weighted_latitude", "sum"),
    ).reset_index()
    cells = cells[cells.n >= 3].copy()
    if (cells.cycles != 1).any():
        raise ValueError("Expected a single Hale cycle in each primary C2 cell")
    for column in ("response", "latitude"):
        cells[column] /= cells.flux
    cells["weight"] = 1.0
    cells = cells.merge(cell_predictors, on=KEY, how="outer", validate="one_to_one", indicator=True)
    if (cells.pop("_merge") != "both").any():
        raise ValueError("C2 predictor keys differ from independently aggregated R1 cells")
    return {"R1": regions, "C2": cells}


def design(rows):
    cycle, h = rows.cycle.to_numpy(), rows.hemisphere.to_numpy()
    return np.column_stack(
        [(cycle == c) * (h == side) for c in (24, 25) for side in ("N", "S")]
        + [(rows.latitude - 15) * (cycle == c) for c in (24, 25)]
        + [np.log(rows.phi_mx), rows.age_days]
    )


def solve_profile(covariates, response, weight, denominator, train):
    matrix = covariates / denominator[:, None]
    sw = np.sqrt(weight[train])
    beta = np.linalg.lstsq(matrix[train] * sw[:, None], response[train] * sw, rcond=None)[0]
    prediction = matrix @ beta
    error = (response[train] - prediction[train]) * sw
    return float(error @ error), prediction, error


def fit_on_rows(rows, train, reference, include_margins=False):
    C = design(rows)
    y = rows.response.to_numpy()
    weights = rows.weight.to_numpy()
    if not np.isfinite(np.column_stack((C, y, weights))).all() or (weights <= 0).any():
        raise ValueError("Invalid response, composition or weights")
    t = rows.T0.to_numpy() / np.sqrt(10)
    rate = rows.R7.to_numpy()
    r = rate / .01
    sign = np.where(rows.cycle == 24, 1, -1)
    linear = np.column_stack((C, t * sign, t**2))
    augmented = np.column_stack((linear, r * sign, r**2, t * r))

    def profile(D, X=C):
        return solve_profile(X, y, weights, D, train)

    def one_term(column):
        # Alternate search: sample more points, refine every local minimum.
        grid = np.r_[0., np.geomspace(1e-6, 100., 29)]
        values = [profile(1 + a * column)[0] for a in grid]
        candidates = [(values[0], grid[0]), (values[-1], grid[-1])]
        for i in range(1, len(grid) - 1):
            if values[i] <= min(values[i - 1], values[i + 1]) and values[i] < max(values[i - 1], values[i + 1]):
                optimum = minimize_scalar(
                    lambda a: profile(1 + a * column)[0],
                    method="bounded", bounds=(grid[i - 1], grid[i + 1]), options={"xatol": 1e-9},
                )
                candidates.extend(((values[i], grid[i]), (optimum.fun, optimum.x)))
        _, a = min(candidates)
        value, prediction, _ = profile(1 + a * column)
        return value, a, prediction

    names = {
        "M1": one_term(t**2),
        "Mchi": one_term(r**2),
        "M3": min(((one_term((rows[f"T{lag}"].to_numpy() / np.sqrt(10))**2), lag) for lag in range(7)),
                  key=lambda item: (item[0][0], item[1]))[0],
        "M5": min(((one_term((rows[f"M{k}"].to_numpy() / np.sqrt(10))**2), k) for k in KAPPAS),
                  key=lambda item: (item[0][0], item[1]))[0],
    }
    dynamic = {tau: t**2 + (tau * rate / np.sqrt(10))**2 for tau in TAUS}
    grid_fits = {tau: one_term(column) for tau, column in dynamic.items()}
    minimum = min(fit[0] for fit in grid_fits.values())
    tau = next(tau for tau, fit in grid_fits.items() if fit[0] <= minimum * (1 + 1e-8))
    names["M2"] = grid_fits[tau]
    _, a, _ = names["M2"]
    U = np.column_stack((t**2, np.where(rate > 0, r**2, 0), np.where(rate < 0, r**2, 0)))
    starts = np.array([[0, 0, 0], [.05, .05, .05], [1, 1, 1], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    candidates = []
    for start in starts:
        fit = least_squares(lambda coef: profile(1 + U @ coef)[2], start, bounds=(0, 100))
        candidates.append(profile(1 + U @ fit.x))
    names["M4"] = min(candidates, key=lambda item: item[0])
    for name, matrix in (("E18", linear), ("E19", augmented), ("M0", C)):
        names[name] = profile(np.ones(len(rows)), matrix)
    result = {}
    for name, (sse, second, third) in names.items():
        prediction = third if name in ("M1", "M2", "M3", "M5", "Mchi") else second
        result[name] = (sse, prediction)

    extra = {}
    if include_margins:
        Tmed, q1, q3 = reference
        u1 = lambda k: (Tmed**2 + (q1 * k)**2) / 10
        u3 = lambda k: (Tmed**2 + (q3 * k)**2) / 10
        sse = result["M2"][0]
        margins = {}
        for m in MARGINS:
            candidates = []
            for k, column in dynamic.items():
                factor = (1 - m) * u3(k) - u1(k)
                if factor > 0 and m / factor <= 100:
                    candidates.append(profile(1 + m / factor * column)[0])
            margins[str(m)] = (min(candidates) - sse) / sse
        extra = dict(
            tau=tau, a=a, tau_profile=[(fit[0] - minimum) / minimum for fit in grid_fits.values()],
            delta=1 - (1 + a * u1(tau)) / (1 + a * u3(tau)), margins=margins,
            s0=(result["M1"][0] - sse) / sse,
        )
    return result, extra


def recount(rows, reference, with_cv=True):
    cr = rows.cr.to_numpy()
    fits, out = fit_on_rows(rows, np.ones(len(rows), dtype=bool), reference, include_margins=True)
    out["sse"] = {name: sse for name, (sse, _) in fits.items()}
    if not with_cv:
        return out
    block = (cr - 2100) // 12
    scores = {}
    for b in sorted(set(block)):
        start = 2100 + 12 * b
        training = (cr < start - 3) | (cr > start + 14)
        test = block == b
        fits, _ = fit_on_rows(rows, training, reference)
        scores[int(b)] = {
            name: float(np.sum(rows.weight[test] * (rows.response[test] - pred[test])**2))
            for name, (_, pred) in fits.items()
        }

    def gain(a, b):
        return min(
            1 - sum(score[a] for k, score in scores.items() if k != omit)
            / sum(score[b] for k, score in scores.items() if k != omit)
            for omit in [None, *scores]
        )

    competitors = ("M1", "M3", "M5")
    out.update(
        block_sse=scores,
        oob_total={name: sum(score[name] for score in scores.values()) for name in fits},
        detect=max(min(gain(name, c) for c in competitors) for name in ("M2", "M4")),
        form2=min(gain("M2", c) for c in (*competitors, "M4")),
        eq19=gain("E19", "E18"),
        pred1=gain("Mchi", "M1"),
    )
    return out


def compare(recounts, observed):
    results = {}
    for level, independent in recounts.items():
        published = observed["A_primary"][level]
        fit = published["fit"]
        differences = {}
        for key in ("tau", "a", "delta", "s0", "detect", "form2", "eq19", "pred1"):
            if key in independent and fit.get(key) is not None:
                differences[key] = abs(independent[key] - fit[key])
        for key in ("sse", "oob_total"):
            if key in independent:
                differences[key] = {
                    subkey: abs(value - fit[key][subkey])
                    for subkey, value in independent[key].items() if subkey in fit[key]
                }
        differences["margins"] = {
            str(m): abs(independent["margins"][str(m)] - fit["margins"][str(m)])
            for m in MARGINS
        }
        profile = published["tau_profile"]
        if tuple(profile["grid_days"]) != TAUS:
            raise ValueError(f"{level}: the published tau grid differs from the frozen grid")
        values = np.asarray(profile["values"], dtype=float)
        if values.shape != (len(TAUS),) or not np.isfinite(values).all():
            raise ValueError(f"{level}: invalid published tau profile")
        recounted_values = np.asarray(independent["tau_profile"], dtype=float)
        if recounted_values.shape != values.shape or not np.isfinite(recounted_values).all():
            raise ValueError(f"{level}: invalid recounted tau profile")
        # A null published tau leaves the full profile available for comparison.
        differences["max_tau_profile"] = float(np.max(np.abs(recounted_values - values)))
        results[level] = differences
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regions", type=Path)
    parser.add_argument("cells", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--no-cv", action="store_true")
    parser.add_argument("--observed", type=Path, help="Report numerical differences against OBSERVED.json")
    args = parser.parse_args()
    if not args.synthetic:
        verify_receipt(args.root)
    tables = observation_tables(pd.read_csv(args.regions), pd.read_csv(args.cells))
    regions = tables["R1"].assign(abs_rate=lambda d: d.R7.abs())
    cells = regions.groupby(KEY)[["T0", "abs_rate"]].mean()
    reference = (float(cells.T0.median()), *cells.abs_rate.quantile([.25, .75]))
    result = {name: recount(rows, reference, not args.no_cv) for name, rows in tables.items()}
    if args.observed:
        result["differences_from_observed"] = compare(result, json.loads(args.observed.read_text()))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
