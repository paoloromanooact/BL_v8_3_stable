"""Riconteggio HMI del Passo A, a partire dai CSV congelati."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.integrate import cumulative_trapezoid, trapezoid
from scipy.linalg import solve_triangular
from scipy.stats import norm

PRODUCTS = Path("results/EQ8_A_BAYES/HMI")
INPUTS = Path("results/EQ8_HMI/R1/OBSERVED")
GENERATOR = Path("results/EQ8_E/POWER_E_B/GENERATOR_E_B.json")
OUTPUT = Path(__file__).with_name("RICONTEGGIO_CODEX_A_HMI.json")
C_PRIORS = {"primary": .5, "narrow": .3, "wide": .8}
TAU_PRIORS = {"primary": (.1, 5), "short": (.1, 2),
              "long": (.5, 10), "wide": (.05, 10)}
TRUTHS = ("M0", "M1", "M2_0.2", "M2_0.3", "M2fix_365d", "M0_fam", "M1_fam")
FACTORS = ("log10_BF10", "log10_BF21", "log10_BF20")


def read_json(path):
    return json.loads(path.read_text())


def verify_hashes(expected):
    actual = {str(path): sha256(path.read_bytes()).hexdigest() for path in expected}
    assert all(actual[str(path)] == digest for path, digest in expected.items())
    return actual


def composition(cycle, hemi, lat, flux, age):
    groups = [(cycle == c) & (hemi == h) for c in (24, 25) for h in ("N", "S")]
    joy = [(lat - 15) * (cycle == c) for c in (24, 25)]
    design = np.column_stack([*groups, *joy, np.log(flux), age])
    assert np.linalg.matrix_rank(design) == design.shape[1]
    return design


def datasets(generator):
    region = pd.read_csv(INPUTS / "ROWS_R1_sqrt_masked.csv")
    cells = pd.read_csv(INPUTS / "ROWS_C2_sqrt_masked.csv")
    groups = region.groupby(["cr", "hemisphere"], sort=True)
    t_med = float(groups.T0.mean().median())
    repeats = groups.indices
    keys = [key for key, idx in repeats.items() if len(idx) >= 3]
    assert keys == list(zip(cells.cr, cells.hemisphere))
    cr, hemi, family, flux, lat, cycle, age = (
        region[k].to_numpy() for k in ("cr", "hemisphere", "family_id", "phi_mx",
                                      "lat_mean_deg", "cycle", "age_days"))
    lat = np.abs(lat)
    var, rho = (generator["cell"][k] for k in ("v", "phi"))
    sigma, q = (generator["sigma"][k] for k in ("s0", "q"))
    cov = var * rho ** np.abs(cr[:, None] - cr) * (hemi[:, None] == hemi)
    cov += (var / 2) * (family[:, None] == family)
    cov += np.diag(sigma**2 * (flux / np.median(flux)) ** (2 * q))
    agg = np.zeros((len(keys), len(region)))
    stats = []
    for row, key in enumerate(keys):
        idx = repeats[key]
        assert np.unique(cycle[idx]).size == 1
        agg[row, idx] = flux[idx] / flux[idx].sum()
        stats.append((cycle[idx[0]], agg[row, idx] @ lat[idx],
                      flux[idx].mean(), age[idx].mean()))
    cyc2, lat2, flux2, age2 = np.array(stats).T
    response = region.response_e_mm.to_numpy()
    r1 = (region, response, composition(cycle, hemi, lat, flux, age), cov)
    c2 = (cells, agg @ response, composition(cyc2, cells.hemisphere.to_numpy(),
                                             lat2, flux2, age2), agg @ cov @ agg.T)
    return t_med, {"R1": r1, "C2": c2}


class Likelihood:
    def __init__(self, dataset, t_med):
        table, response, self.design, cov = dataset
        self.t2 = table.T0.to_numpy() ** 2 / 10
        self.r2 = table.R7.to_numpy() ** 2 / 10
        self.t2_ref = t_med**2 / 10
        self.chol = np.linalg.cholesky(cov)
        self.y = solve_triangular(self.chol, response, lower=True)
        self.n, self.p = self.design.shape
        self.ln_det_cov = 2 * np.log(np.diag(self.chol)).sum()

    def evaluate(self, a, b, integrate_beta=True):
        scale = (1 + a * self.t2_ref) / (1 + a * self.t2 + b * self.r2)
        whitened = solve_triangular(self.chol, self.design * scale[:, None],
                                    lower=True, check_finite=False)
        basis, upper = np.linalg.qr(whitened)
        residual = self.y - basis @ (basis.T @ self.y)
        score = residual @ residual + self.ln_det_cov + self.n * np.log(2 * np.pi)
        if integrate_beta:
            score += 2 * np.log(np.abs(upper.diagonal())).sum() - self.p * np.log(2 * np.pi)
        return -.5 * score

    def amplitude(self, c):
        return c / (1 - c) / self.t2_ref


def factors(likelihood, intervals, tau_nodes):
    c = np.arange(intervals + 1) * .8 / intervals
    endpoints = np.log10(np.array(list(TAU_PRIORS.values())).ravel())
    log_tau = np.union1d(np.linspace(np.log10(.05), 1, tau_nodes), endpoints)
    days2 = (365.25 * 10**log_tau) ** 2
    a = likelihood.amplitude(c)
    base = likelihood.evaluate(0, 0)
    m1 = np.exp([likelihood.evaluate(ai, 0) - base for ai in a])
    m2 = np.array([[np.exp(likelihood.evaluate(ai, ai * d2) - base)
                    for d2 in days2] for ai in a])
    result = {}
    for c_name, limit in C_PRIORS.items():
        keep = c <= limit + 1e-12
        z1 = trapezoid(m1[keep], c[keep]) / limit
        marginal = trapezoid(m2[keep], c[keep], axis=0) / limit
        for tau_name, (lo, hi) in TAU_PRIORS.items():
            support = (log_tau >= np.log10(lo)) & (log_tau <= np.log10(hi))
            x, density = log_tau[support], marginal[support]
            cdf = cumulative_trapezoid(density, x, initial=0)
            z2 = cdf[-1] / (x[-1] - x[0])
            bf = np.array([z1, z2 / z1, z2])
            tau = {f"q{int(p*100):02}": float(10**np.interp(p, cdf / cdf[-1], x))
                   for p in (.05, .5, .95)}
            prior = {f"q{int(p*100):02}": float(lo * (hi / lo)**p)
                     for p in (.05, .5, .95)}
            result[f"{c_name}/{tau_name}"] = {
                **dict(zip(FACTORS, np.log10(bf))),
                "BF": dict(zip(("BF10", "BF21", "BF20"), bf)),
                "tau": {"posterior_years": tau, "prior_years": prior},
            }
    return result


def profile(likelihood):
    a = likelihood.amplitude(np.linspace(0, .8, 41))
    b = np.r_[0, np.geomspace(a[1] * (.05 * 365.25)**2,
                              a[-1] * (10 * 365.25)**2, 40)]
    grid = np.array([[likelihood.evaluate(ai, bi, integrate_beta=False)
                      for bi in b] for ai in a])
    i, j = np.unravel_index(grid.argmax(), grid.shape)
    peak = grid[i, j]
    boundary = np.r_[grid[0], grid[-1], grid[:, 0], grid[:, -1]]
    touches = bool(np.any(boundary >= peak - 3))
    return {"a_max": a[i], "b_max_days2": b[j], "ll_max": peak,
            "ll_M0_minus_max": grid[0, 0] - peak,
            "ll_M1_axis_minus_max": grid[:, 0].max() - peak,
            "set_touches_axes_or_limits": touches,
            "sqrt_b_over_a_years": None if touches else np.sqrt(b[j] / a[i]) / 365.25}


def wilson(k, n):
    z = norm.ppf(.975)
    p = k / n
    center = p + z*z / (2*n)
    radius = z * np.sqrt(p*(1-p)/n + (z/(2*n))**2)
    return [max(0., (center - radius)/(1 + z*z/n)),
            min(1., (center + radius)/(1 + z*z/n))]


def check_calibration(calibration):
    groups = defaultdict(dict)
    with (PRODUCTS / "CALIBRATION_ROWS_A.jsonl").open() as stream:
        for line in stream:
            row = json.loads(line)
            replicas = groups[f"{row['level']}/{row['truth']}"]
            index = row["r"]
            assert index not in replicas
            assert row["seed"] == 37760000 + TRUTHS.index(row["truth"]) * 1000 + index
            replicas[index] = row["bf"]
    assert groups.keys() == calibration.keys()
    for key, replicas in groups.items():
        assert replicas.keys() == set(range(1000))
        for bf in FACTORS:
            values = np.array([row[bf] for row in replicas.values()])
            deposit = calibration[key][bf]
            assert deposit["n"] == len(values)
            for direction, count in (("favour", sum(values > 1)), ("against", sum(values < -1))):
                assert count == deposit[direction]
                np.testing.assert_allclose(wilson(count, len(values)),
                                           deposit[f"{direction}_wilson"], atol=1e-9)
            np.testing.assert_allclose(np.quantile(values, [.05, .5, .95]),
                                       [deposit[k] for k in ("q05", "median", "q95")])
    return sum(map(len, groups.values()))


def read_factors(calibration, level, bf):
    conclusions = {}
    for key, nulls, alt, larger, smaller in (
        ("log10_BF21", ("M0", "M1", "M0_fam", "M1_fam"), "M2_0.2", "M2", "M1"),
        ("log10_BF10", ("M0", "M0_fam"), "M1", "M1", "M0"),
    ):
        false_favours = {n: calibration[f"{level}/{n}"][key]["favour"] for n in nulls}
        alternative = calibration[f"{level}/{alt}"][key]
        positive_gate = max(false_favours.values()) <= 62
        negative_gate = alternative["against"] <= 62
        adequate = alternative["favour_wilson"][0] >= .80
        value = bf[key]
        if value > 1:
            label = f"favore a {larger}" if positive_gate else f"favore apparente a {larger}, non calibrato"
        elif value < -1:
            label = f"favore a {smaller}" if negative_gate else f"favore apparente a {smaller}, non calibrato"
        else:
            band = "evidenza simile sotto i prior scelti" if abs(value) < .5 else "moderata"
            toward = larger if value > 0 else smaller
            label = f"{band} (verso {toward}); evidenza non decisiva"
            if not adequate:
                label += "; non decidibile per potenza"
        conclusions[key] = {"value": value, "calibrated_favour": positive_gate,
                            "calibrated_against": negative_gate, "power_adequate": adequate,
                            "reading": label + " (condizionato ai prior)",
                            "null_favour_counts": false_favours,
                            "reference_alternative": alt, "alternative_counts_and_wilson": alternative}
    return conclusions


def main():
    receipt = read_json(PRODUCTS / "RUN_RECEIPT_A.json")
    freeze_path = PRODUCTS / "FREEZE_A.json"
    products = verify_hashes({freeze_path: receipt["freeze_receipt_sha256"],
                              **{PRODUCTS / k: v for k, v in receipt["products"].items()}})
    inputs = verify_hashes({Path(k): v for k, v in read_json(freeze_path)["sha256"].items()})
    calibration = read_json(PRODUCTS / "CALIBRATION_A.json")
    checked = check_calibration(calibration)
    t_med, levels = datasets(read_json(GENERATOR))
    results = {}
    for level, dataset in levels.items():
        likelihood = Likelihood(dataset, t_med)
        coarse = factors(likelihood, 40, 31)
        fine = factors(likelihood, 80, 61)
        results[level] = {"n": likelihood.n, "p": likelihood.p, "bf": coarse,
                          "reading": read_factors(calibration, level, coarse["primary/primary"]),
                          "ab_profile": profile(likelihood),
                          "convergence_max_abs_dlog10BF": max(abs(fine[k][b] - coarse[k][b])
                                                               for k in coarse for b in FACTORS)}
    summary = read_json(PRODUCTS / "SUMMARY_A.json")["results"]
    for level, result in results.items():
        expected = summary[level]
        diff = max(abs(result["bf"][k][b] - expected["bf"][k][b])
                   for k in result["bf"] for b in FACTORS)
        assert diff < 1e-8
        result["max_abs_dlog10BF_vs_deposit"] = diff
        for key, value in result["ab_profile"].items():
            if isinstance(value, float):
                np.testing.assert_allclose(value, expected["ab_profile"][key], atol=1e-8, rtol=0)
            else:
                assert value == expected["ab_profile"][key]
        for bf, reading in result["reading"].items():
            assert all(reading[k] == expected["reading"][bf][k]
                       for k in ("reading", "power_adequate", "calibrated_favour", "calibrated_against"))
        np.testing.assert_allclose(result["convergence_max_abs_dlog10BF"],
                                   expected["convergence_max_abs_dlog10BF"], atol=1e-8)
        for key, tau in result["bf"]["primary/primary"]["tau"].items():
            np.testing.assert_allclose(list(tau.values()), list(expected["tau"][key].values()))
    output = {"stage": "hmi", "status": "post hoc", "T_med": t_med,
              "metodo": "GLS mediante Cholesky della covarianza e QR del disegno sbiancato, quadratura trapezoidale",
              "calibrazione": "Riepiloghi ricalcolati sulle repliche depositate senza nuove simulazioni",
              "righe_calibrazione_verificate": checked, "sha256_corsa": products,
              "sha256_congelamento": inputs, "results": results}
    OUTPUT.write_text(json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
