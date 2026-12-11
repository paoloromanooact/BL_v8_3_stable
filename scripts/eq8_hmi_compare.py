"""Frozen Equation (8) comparison using HMI activity and the SHARP P1 catalogue."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI.md"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
ACTIVITY = ROOT / "results/EQ8_HMI/HMI_MAGNETIC_ACTIVITY_BY_CR.csv"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_FREEZE.json"
METADATA = "HARPNUM CR role phi_mx cycle cycle_state valid_bl npos nneg hemisphere lat_mean_deg family_rank".split()
KEYS = ["cr", "hemisphere"]
CELLS = [(24, "N"), (24, "S"), (25, "N"), (25, "S")]
SEED = 37_130_000
REPS = 1000
SCENARIOS = ("white", "ar", "ar_t", "jumps", "cubic", "hetero", "drift")
POWER = (0.25, 0.5, 1.0)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    return {str(p.relative_to(ROOT)): sha(p) for p in (PROTOCOL, Path(__file__).resolve(), CATALOG, ACTIVITY)}


def selection(observed=False, first_family=False):
    usecols = METADATA + (["s_bl"] if observed else [])
    p = pd.read_csv(CATALOG, usecols=usecols).rename(columns={"CR": "cr"})
    p = p.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25]").copy()
    if first_family:
        p = p[p.family_rank == 0].copy()
    if p.HARPNUM.duplicated().any() or not p.hemisphere.isin(["N", "S"]).all():
        raise ValueError("Invalid P1 identities")
    if not np.all(np.where(p.lat_mean_deg >= 0, "N", "S") == p.hemisphere):
        raise ValueError("P1 hemisphere disagrees with latitude")
    counts = p.groupby(KEYS, as_index=False).agg(
        n=("HARPNUM", "size"), ncycle=("cycle", "nunique"), cycle=("cycle", "first"),
        flux=("phi_mx", "sum"), max_flux=("phi_mx", "max")
    )
    activity = pd.read_csv(ACTIVITY)
    frame = activity.merge(counts, on=KEYS, validate="one_to_one")
    frame = frame.query("n >= 3 and ncycle == 1 and status == 'ok'").dropna(
        subset=["activity_smoothed_g", "activity_rate_g_per_day"]
    ).sort_values(KEYS).reset_index(drop=True)
    if observed:
        used = p.merge(frame[KEYS], on=KEYS, validate="many_to_one")
        if not np.isfinite(used[["s_bl", "phi_mx", "lat_mean_deg"]]).all().all():
            raise ValueError("Non-finite source measurement in a frozen cell")
        used["s_star"] = np.sign(used.lat_mean_deg) * used.s_bl
        summed = used.groupby(KEYS, as_index=False).s_star.sum()
        frame = frame.merge(summed, on=KEYS, validate="one_to_one", sort=False)
        frame["efficiency_mm"] = frame.s_star / frame.flux / 1e8
        if not np.isfinite(frame.efficiency_mm).all():
            raise ValueError("Invalid efficiency")
    return frame


def scale(values):
    q25, q75 = np.quantile(values, [0.25, 0.75])
    if not q75 > q25:
        raise ValueError("Predictor has zero interquartile range")
    return (values - q25) / (q75 - q25)


def inverse(x):
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError("Rank-deficient model")
    return np.linalg.pinv(x)


class Models:
    def __init__(self, frame, degree=2, block=12):
        self.cr = frame.cr.to_numpy()
        self.start = self.cr.min()
        self.time = self.cr - self.start
        self.n_time = int(self.time.max()) + 1
        self.hemisphere = (frame.hemisphere == "S").to_numpy(int)
        self.amplitude = scale(frame.activity_smoothed_g.to_numpy())
        self.rate = scale(frame.activity_rate_g_per_day.to_numpy() ** 2)
        cells = np.stack([(frame.cycle == c) & (frame.hemisphere == h) for c, h in CELLS], axis=1)
        self.base = np.column_stack([cells] + [self.amplitude ** j for j in range(1, degree + 1)])
        self.dynamic = np.column_stack((self.base, self.rate))
        fit = inverse(self.dynamic)
        self.slope = fit[-1]
        self.residual = np.eye(len(frame)) - self.dynamic @ fit
        cv = [np.zeros((len(frame), len(frame))) for _ in range(2)]
        blocks = self.time // block
        self.block_count = len(np.unique(blocks))
        for b in np.unique(blocks):
            test = blocks == b
            lo, hi = self.start + b * block, self.start + (b + 1) * block - 1
            train = (self.cr < lo - 3) | (self.cr > hi + 3)
            for x, matrix in zip([self.base, self.dynamic], cv):
                matrix[np.ix_(test, train)] = x[test] @ inverse(x[train])
        self.cv_base, self.cv_dynamic = cv
        self.by_cr = np.eye(self.n_time)[self.time]

    def metrics(self, y):
        y = np.atleast_2d(y)
        residual = y @ self.residual.T
        scores = (residual * self.slope) @ self.by_cr
        variance = (scores * scores).sum(axis=1)
        for lag in range(1, 13):
            variance += 2 * (1 - lag / 13) * (scores[:, lag:] * scores[:, :-lag]).sum(axis=1)
        se = np.sqrt(np.maximum(variance, 0.0))
        beta = y @ self.slope
        mse_a = np.mean((y - y @ self.cv_base.T) ** 2, axis=1)
        mse_b = np.mean((y - y @ self.cv_dynamic.T) ** 2, axis=1)
        if np.any(~np.isfinite(se)) or np.any(se <= 0):
            raise ValueError("Invalid HAC uncertainty")
        return beta, se, mse_a, mse_b


def ar(rng, n, rho, tail):
    noise = rng.standard_t(4, size=n + 100) / np.sqrt(2) if tail else rng.normal(size=n + 100)
    for t in range(1, len(noise)):
        noise[t] = rho * noise[t - 1] + np.sqrt(1 - rho ** 2) * noise[t]
    return noise[100:]


def simulate(model, scenario, rng, effect):
    n = model.n_time
    h, t, a = model.hemisphere, model.time, model.amplitude
    mean = 0.3 * h + 0.4 * a - 0.1 * a ** 2 + effect * model.rate
    if scenario == "white":
        return mean + rng.normal(size=len(a))
    rho = 0.9 if scenario in ("ar_t", "drift") else 0.65
    tail = scenario == "ar_t"
    common = ar(rng, n, rho, tail)
    own = np.array([ar(rng, n, rho, tail) for _ in range(2)])
    local_scale = np.sqrt(0.35 + 0.65 * np.clip(a, 0, 3)) if scenario == "hetero" else 1.0
    noise = local_scale * (0.45 * common[t] + 0.65 * own[h, t] + 0.6 * rng.normal(size=len(a)))
    if scenario == "jumps":
        segments = (t + rng.integers(20)) // 20
        size = int(segments.max()) + 1
        noise += 0.9 * rng.choice([-1, 1], size=(2, size))[h, segments]
        noise += 0.5 * rng.choice([-1, 1], size=size)[segments]
    if scenario == "cubic":
        mean += 0.12 * rng.choice([-1, 1]) * a ** 3
    if scenario == "drift":
        phase = (t / n) * 2 - 1
        noise += 0.8 * rng.normal(size=2)[h] * phase
    return mean + noise


def batch(model, scenario, index, phase, effect=0):
    responses = np.stack([
        simulate(model, scenario, np.random.default_rng(SEED + phase * 10_000 + index * REPS + i), effect)
        for i in range(REPS)
    ])
    return model.metrics(responses)


def write_json(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def calibrate(model, receipt_hash):
    critical = {}
    for i, scenario in enumerate(SCENARIOS):
        beta, se, _, _ = batch(model, scenario, i, 0)
        critical[scenario] = float(np.quantile(np.abs(beta / se), 0.95, method="higher"))
    bound = max(critical.values())
    verification = {}
    for i, scenario in enumerate(SCENARIOS):
        beta, se, a, b = batch(model, scenario, i, 1)
        verification[scenario] = {
            "misses": int(np.count_nonzero(np.abs(beta / se) > bound)),
            "false_dynamic": int(np.count_nonzero((beta / se < -bound) & (b < a))),
        }
    power = {}
    for j, effect in enumerate(POWER):
        power[str(effect)] = {}
        for i, scenario in enumerate(("ar", "ar_t", "jumps")):
            beta, se, a, b = batch(model, scenario, i, 2 + j, -effect)
            power[str(effect)][scenario] = int(np.count_nonzero((beta / se < -bound) & (b < a)))
    return {
        "receipt_sha256": receipt_hash,
        "replicates_per_scenario": REPS,
        "critical_by_null": critical,
        "critical": bound,
        "verification": verification,
        "power": power,
        "passed": all(item["misses"] <= 75 and item["false_dynamic"] <= 45 for item in verification.values()),
    }


def observed_estimate(frame, degree, block, bound):
    model = Models(frame, degree, block)
    beta, se, a, b = [v.item() for v in model.metrics(frame.efficiency_mm.to_numpy())]
    return dict(n=len(frame), n_cr=int(frame.cr.nunique()), blocks=model.block_count,
                contrast_mm=beta, hac_se_mm=se, interval_mm=[beta - bound * se, beta + bound * se],
                rmse_amplitude_mm=np.sqrt(a), rmse_dynamic_mm=np.sqrt(b),
                relative_mse_gain=(a - b) / a)


def selftest():
    fixture = pd.DataFrame([
        dict(cr=t, hemisphere=h, cycle=24 + (t >= 60),
             activity_smoothed_g=3 + np.sin(t * 0.3 + j), activity_rate_g_per_day=np.cos(t * 0.2 + j))
        for t in range(120) for j, h in enumerate(("N", "S"))
    ])
    model = Models(fixture)
    y = 0.4 * model.amplitude - 0.2 * model.rate + 0.01 * np.sin(model.time * 0.8)
    beta, _, a, b = model.metrics(y)
    assert np.isclose(beta.item(), -0.2, atol=0.005) and b.item() < a.item()
    first_test = model.cr < 12
    assert np.all(model.cv_dynamic[np.ix_(first_test, model.cr < 15)] == 0)
    assert np.allclose(model.cv_dynamic.sum(axis=1), 1.0)
    assert np.isclose((2e21 * 10e8 - 1e21 * 5e8) / 3e21 / 1e8, 5)
    print("Selftest superato")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("selftest", "freeze", "calibrate", "observed"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--calibration", type=Path)
    args = parser.parse_args()
    if args.stage == "selftest":
        selftest()
        return
    if args.stage == "freeze":
        frame = selection()
        model = Models(frame)
        Models(frame, degree=3)
        Models(frame, block=18)
        Models(selection(first_family=True))
        write_json(RECEIPT, {"inputs": inputs(), "n": len(frame),
                             "n_cr": int(frame.cr.nunique()), "blocks": model.block_count,
                             "authorization": "si procedi", "response_fit_at_freeze": False})
        return
    if args.out is None:
        parser.error("--out is required")
    frozen = json.loads(RECEIPT.read_text())
    if inputs() != frozen["inputs"]:
        raise ValueError("The frozen inputs do not match")
    receipt_hash = sha(RECEIPT)
    if args.stage == "calibrate":
        result = calibrate(Models(selection()), receipt_hash)
    else:
        if args.calibration is None:
            parser.error("--calibration is required")
        verification = json.loads(args.calibration.read_text())
        if verification["receipt_sha256"] != receipt_hash or verification["passed"] is not True:
            raise ValueError("The synthetic verification gate did not pass")
        bound = verification["critical"]
        frame = selection(observed=True)
        primary = observed_estimate(frame, 2, 12, bound)
        result = {
            "receipt_sha256": receipt_hash, "calibration_sha256": sha(args.calibration),
            "primary": primary,
            "supports_dynamic": primary["interval_mm"][1] < 0 and primary["relative_mse_gain"] > 0,
            "cell_efficiency": {f"{c}{h}": float(d.efficiency_mm.mean())
                                for (c, h), d in frame.groupby(["cycle", "hemisphere"])},
            "sensitivity_descriptive": {
                "cubic_amplitude": observed_estimate(frame, 3, 12, bound),
                "longer_holdouts": observed_estimate(frame, 2, 18, bound),
                "exclude_candidate_recurrences": observed_estimate(
                    selection(observed=True, first_family=True), 2, 12, bound
                ),
            },
        }
        frame.drop(columns=["s_star"]).to_csv(args.out.with_name("EFFICIENCY_BY_CR.csv"), index=False, mode="x")
    write_json(args.out, result)


if __name__ == "__main__":
    main()
