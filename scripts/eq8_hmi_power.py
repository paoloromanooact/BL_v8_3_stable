"""Calibrate detection of the dynamical quenching term on the matched HMI design."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import itertools
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
REPO = HERE.parent if (HERE / "eq8_hmi_physical.py").is_file() else Path.cwd()
sys.path.insert(0, str(REPO / "scripts"))
import eq8_hmi_physical as physical

PROTOCOL_NAME = "PROTOCOL_EQ8_HMI_POWER.md"
PROXIES = ("masked", "integral")
NULLS = ("flat", "amplitude", "delay")
LEVELS = (0.025, 0.05, 0.10, 0.20, 0.30)
RESPONSE = "epsilon_flux_mm"
BORDER = 1e-8
SEED = 20261212


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(protocol):
    return {
        "power_runner": digest(Path(__file__)),
        "power_protocol": digest(protocol),
        **physical.source_hashes(),
        "physical_result": digest(physical.DATA / "ANALYSIS/PHYSICAL_LAG.json"),
    }


def setup():
    global DESIGNS
    frame, origin = physical.features()
    assert len(frame) == 279 and frame.cr.nunique() == 167
    time = frame.cr.to_numpy() - origin
    block = time // 12
    unique, index = np.unique(block, return_inverse=True)
    assert len(unique) == 16
    folds = [
        ((time < 12*key - 3) | (time > 12*key + 14), block == key)
        for key in unique
    ]
    group = np.column_stack([
        (frame.cycle == cycle) & (frame.hemisphere == hemi)
        for cycle, hemi in physical.CELLS
    ]).argmax(axis=1)
    y = frame[RESPONSE].to_numpy()
    DESIGNS = {}
    for proxy in PROXIES:
        x = np.array([(frame[f"{proxy}_{lag}"].to_numpy()/10)**2 for lag in physical.LAGS])
        rate = frame[proxy+"_rate"].to_numpy() / .05
        rate2 = rate**2
        y_scale = np.sqrt(np.mean(y**2))
        _, theta, e = physical.fit(y/y_scale, group, x[0])
        base = y_scale*e[group]
        residual = y - base/(1+theta[0]*x[0])
        median = np.median(frame[f"{proxy}_0"].to_numpy()/10)**2
        a = (1/.90-1)/median
        low, high = np.quantile(abs(rate), [.25,.75])**2
        means = {
            "flat": (base, 0., 0.),
            "amplitude": (base/(1+a*x[0]), a, 0.),
            "delay": (base/(1+a*x[3]), a, 0.),
        }
        for level in LEVELS:
            b = level*(1+a*median)/((1-level)*high-low)
            assert 0 < b < physical.UPPER and 0 < a < physical.UPPER
            assert np.isclose(1-(1+a*median+b*low)/(1+a*median+b*high), level)
            means[str(level)] = (base/(1+a*x[0]+b*rate2), a, b)
        DESIGNS[proxy] = dict(group=group, x=x, rate2=rate2, y=y, residual=residual,
                              means=means, folds=folds, block=index)


def evaluate(y, design):
    group, x, rate2 = (design[key] for key in ("group", "x", "rate2"))
    scale = np.sqrt(np.mean(y**2))
    ys = y/scale
    block_sse = []
    for train, test in design["folds"]:
        yy, gg = ys[train], group[train]
        amp = physical.fit(yy, gg, x[0,train])
        dyn = physical.fit(yy, gg, x[0,train], rate2[train])
        delays = [amp] + [physical.fit(yy, gg, xx[train]) for xx in x[1:]]
        lag = min(physical.LAGS, key=lambda l: (delays[l][0], l))
        predictions = (
            amp[2][group[test]]/(1+amp[1][0]*x[0,test]),
            delays[lag][2][group[test]]/(1+delays[lag][1][0]*x[lag,test]),
            dyn[2][group[test]]/(1+dyn[1][0]*x[0,test]+dyn[1][1]*rate2[test]),
        )
        block_sse.append([np.sum((ys[test]-p)**2) for p in predictions])
    blocks = np.array(block_sse)
    total = blocks.sum(axis=0)
    omitted = total - blocks
    score = np.min(1-omitted[:,2,None]/omitted[:,:2])
    amp = physical.fit(ys, group, x[0])
    dyn = physical.fit(ys, group, x[0], rate2)
    a, b = dyn[1]
    return dict(
        score=float(score),
        gain_vs_amplitude=float(1-total[2]/total[0]),
        gain_vs_delay=float(1-total[2]/total[1]),
        wins_vs_amplitude=int(np.sum(blocks[:,2] < blocks[:,0])),
        wins_vs_delay=int(np.sum(blocks[:,2] < blocks[:,1])),
        rmse_amplitude=float(scale*np.sqrt(total[0]/len(y))),
        rmse_dynamic=float(scale*np.sqrt(total[2]/len(y))),
        rmse_delay=float(scale*np.sqrt(total[1]/len(y))),
        a=float(a),
        b=float(b),
        tau_days=float(200*np.sqrt(b/a)) if a > BORDER and b > BORDER else None,
        bic_delta_iid=float(len(y)*np.log(dyn[0]/amp[0])+np.log(len(y))),
    )


def simulate(task):
    proxy_index, phase, replicate, scenario = task
    proxy = PROXIES[proxy_index]
    design = DESIGNS[proxy]
    rng = np.random.default_rng(np.random.SeedSequence([SEED, proxy_index, phase, replicate]))
    signs = rng.choice((-1,1), size=len(design["folds"]))
    mean, _, _ = design["means"][scenario]
    y = mean + design["residual"]*signs[design["block"]]
    return dict(proxy=proxy, phase=phase, replicate=replicate, scenario=scenario, **evaluate(y, design))


def wilson(success, n):
    z = norm.ppf(.975)
    p = success/n
    center = (p+z*z/(2*n))/(1+z*z/n)
    half = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0., center-half), min(1., center+half)]


def summarize(proxy, rows, observed):
    design = DESIGNS[proxy]
    calibration = [r for r in rows if r["proxy"] == proxy and r["phase"] == 0]
    evaluation = [r for r in rows if r["proxy"] == proxy and r["phase"] == 1]
    thresholds = {s:float(np.quantile([r["score"] for r in calibration if r["scenario"] == s],
                                      .95, method="higher")) for s in NULLS}
    threshold = max(0., *thresholds.values())
    scenarios = {}
    for name in (*NULLS, *map(str, LEVELS)):
        selected = [r for r in evaluation if r["scenario"] == name]
        success = sum(r["score"] > threshold for r in selected)
        a_positive = sum(r["a"] > BORDER for r in selected)
        tau = [r["tau_days"] for r in selected if r["tau_days"] is not None]
        _, a, b = design["means"][name]
        n = len(selected)
        scenarios[name] = dict(
            n=n, detected=success, frequency=success/n, wilson_95=wilson(success,n),
            a_truth_per_g2=a/100, b_truth_days2_per_g2=b/.05**2,
            tau_truth_days=200*np.sqrt(b/a) if b > 0 else None,
            a_off_boundary=a_positive, tau_estimable=len(tau),
            tau_days_quantiles=np.quantile(tau,[.1,.5,.9]).tolist() if tau else None,
        )
    min_power = next((level for level in LEVELS if scenarios[str(level)]["frequency"] >= .80), None)
    return dict(null_thresholds=thresholds, threshold=threshold, scenarios=scenarios,
                min_grid_effect_at_80_power=min_power,
                observed=dict(observed, passes=observed["score"] > threshold))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    protocol = args.out / PROTOCOL_NAME
    if not protocol.is_file():
        protocol = REPO / "docs" / PROTOCOL_NAME
    receipt = args.out / "POWER_FREEZE.json"
    hashes = sources(protocol)
    if args.stage == "freeze":
        physical.write_json(receipt, hashes)
        return
    assert json.loads(receipt.read_text()) == hashes
    physical.selftest()
    setup()
    observed = {proxy:evaluate(DESIGNS[proxy]["y"], DESIGNS[proxy]) for proxy in PROXIES}
    original = json.loads((physical.DATA/"ANALYSIS/PHYSICAL_LAG.json").read_text())
    for proxy, result in observed.items():
        for key, model in zip(("amplitude","dynamic","delay"), ("eq1","eq2","delay"), strict=True):
            expected = original["results"][proxy][RESPONSE]["models"][model]["heldout_rmse"]
            assert np.isclose(result[f"rmse_{key}"], expected, atol=1e-10, rtol=0)
    print("Fit osservativi riprodotti", flush=True)
    tasks = itertools.chain(
        itertools.product(range(len(PROXIES)), (0,), range(199), NULLS),
        itertools.product(range(len(PROXIES)), (1,), range(200), (*NULLS, *map(str, LEVELS))),
    )
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i, row in enumerate(pool.map(simulate, tasks, chunksize=4), 1):
            rows.append(row)
            if i % 200 == 0:
                print(f"{i} repliche completate", flush=True)
    assert len(rows) == 4394
    with (args.out/"POWER_REPLICATES.csv").open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    physical.write_json(args.out/"POWER_RESULTS.json", dict(
        freeze_sha256=digest(receipt),
        results={proxy:summarize(proxy,rows,observed[proxy]) for proxy in PROXIES},
    ))


if __name__ == "__main__":
    main()
