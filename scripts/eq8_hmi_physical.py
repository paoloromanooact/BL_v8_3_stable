"""Matched physical Equation (1), Equation (2), and lagged-amplitude comparison."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from eq8_hmi_compare import ACTIVITY, CELLS, KEYS, write_json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/EQ8_HMI"
PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_PHYSICAL_LAG.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_PHYSICAL_LAG_FREEZE.json"
EFFICIENCY = DATA / "SOURCES/EFFICIENCIES_BY_CR.csv"
REFERENCE = DATA / "ANALYSIS/EFFICIENCY_BY_CR.csv"
MASKED = DATA / "MASK/MASKED_ACTIVITY.csv"
RESPONSES = ("epsilon_flux_mm", "epsilon_area_mm", "epsilon_minimal")
LAGS = (0, 1, 2, 3, 4)
UPPER = 100.0


def source_hashes():
    paths = (Path(__file__).resolve(), PROTOCOL, EFFICIENCY, REFERENCE, MASKED, ACTIVITY,
             ROOT / "scripts/eq8_hmi_compare.py")
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def features():
    reference = pd.read_csv(REFERENCE, usecols=KEYS + ["cycle"])
    responses = pd.read_csv(EFFICIENCY, usecols=KEYS + list(RESPONSES))
    cell = reference.merge(responses, on=KEYS, validate="one_to_one")
    all_masks = pd.read_csv(MASKED)
    common = all_masks.pivot(index=KEYS, columns="method", values="rate_g_per_day").dropna().reset_index()[KEYS]
    cell = cell.merge(common, on=KEYS, validate="one_to_one")
    field = {
        "integral": pd.read_csv(ACTIVITY).rename(columns={"activity_smoothed_g":"amplitude",
                                                          "activity_rate_g_per_day":"rate"}),
        "masked": all_masks.query("method == 'source_mask'").rename(
            columns={"activity_g":"amplitude","rate_g_per_day":"rate"}
        ),
    }
    required = []
    for label, series in field.items():
        cell = cell.merge(series[KEYS + ["rate"]].rename(columns={"rate":label+"_rate"}),
                          on=KEYS, validate="one_to_one")
        required.append(label+"_rate")
        for lag in LAGS:
            name = f"{label}_{lag}"
            shifted = series[KEYS + ["amplitude"]].assign(cr=lambda x: x.cr + lag)
            cell = cell.merge(shifted.rename(columns={"amplitude":name}), on=KEYS, how="left",
                              validate="one_to_one")
            required.append(name)
    return cell.dropna(subset=required).sort_values(KEYS).reset_index(drop=True), int(reference.cr.min())


def fit(y, group, x, rate2=None):
    if len(np.unique(group)) != len(CELLS):
        raise ValueError("A training sample is missing a cycle/hemisphere")
    components = np.column_stack((x, rate2)) if rate2 is not None else x[:,None]

    def profile(theta):
        inv = 1/(1+components @ theta)
        dot = np.bincount(group, weights=y * inv, minlength=len(CELLS))
        square = np.bincount(group, weights=inv**2, minlength=len(CELLS))
        scale = np.maximum(0,dot/square)
        residual = y - inv * scale[group]
        gradient = 2*np.mean((residual * inv**2 * scale[group])[:,None] * components, axis=0)
        return np.mean(residual**2), gradient, scale

    if rate2 is None:
        starts = [(0.,), (.3,), (3.,)]
    else:
        starts = [(0.,0.),(.3,.3),(3.,1.)]
    results = [minimize(lambda p: profile(p)[:2], start, jac=True, method="L-BFGS-B",
                        bounds=[(0,UPPER)]*len(start), options={"ftol": 1e-13, "gtol": 1e-9})
               for start in starts]
    passed = [r for r in results if r.success and np.isfinite(r.fun)]
    if not passed:
        raise ValueError("Physical response model did not converge")
    best = min(passed, key=lambda r:r.fun)
    return best.fun, best.x, profile(best.x)[2]


def compare(frame, origin, proxy, response):
    y = frame[response].to_numpy()
    y_scale = np.sqrt(np.mean(y**2))
    if not y_scale > 0:
        raise ValueError("The response has zero scale")
    y = y / y_scale
    group = np.column_stack([(frame.cycle == c) & (frame.hemisphere == h) for c,h in CELLS]).argmax(axis=1)
    x = {lag:(frame[f"{proxy}_{lag}"].to_numpy()/10)**2 for lag in LAGS}
    rate = (frame[proxy+"_rate"].to_numpy()/.05)**2
    time = frame.cr.to_numpy() - origin
    blocks = time//12
    names = ("eq1", "eq2", "delay")
    prediction = {k:np.empty_like(y) for k in names}
    test_blocks = []

    def estimates(selected):
        yw, gw = y[selected], group[selected]
        amp = fit(yw, gw, x[0][selected])
        dyn = fit(yw, gw, x[0][selected], rate[selected])
        delayed = [amp] + [fit(yw, gw, x[l][selected]) for l in LAGS[1:]]
        chosen = min(LAGS,key=lambda lag:(delayed[lag][0],lag))
        return amp, dyn, delayed, chosen

    for block in np.unique(blocks):
        test = blocks == block
        train = (time < 12*block - 3) | (time > 12*block + 14)
        amp,dyn,delays,chosen = estimates(train)
        for label, (loss,theta,e), lag in [
            ("eq1", amp, 0), ("eq2",dyn,0), ("delay",delays[chosen],chosen)
        ]:
            denominator = 1 + theta[0]*x[lag][test]
            if label == "eq2":
                denominator += theta[1]*rate[test]
            prediction[label][test] = e[group[test]] / denominator
        test_blocks.append(dict(cr_start=int(origin+12*block), n=int(test.sum()),
                                delay_trained_cr=int(chosen), sse={
                                    label:float(y_scale**2*np.sum((y[test]-values[test])**2))
                                    for label,values in prediction.items()}))
    amp,dyn,delays,chosen = estimates(np.ones(len(y),dtype=bool))
    metric = {}
    for kind, (loss, theta, _), lag in (("eq1",amp,0),("eq2",dyn,0),("delay",delays[chosen],chosen)):
        mse = np.mean((y-prediction[kind])**2) * y_scale**2
        a = float(theta[0]/100)
        b = float(theta[1]/.05**2) if kind == "eq2" else 0.0
        metric[kind] = dict(train_rmse=float(np.sqrt(loss)*y_scale), heldout_rmse=float(np.sqrt(mse)),
                            heldout_mse=float(mse), a_per_g2=a, b_days2_per_g2=b, best_delay_cr=int(lag),
                            at_lower_amp_bound=bool(theta[0]<1e-8),
                            at_lower_rate_bound=bool(kind=="eq2" and theta[1]<1e-8),
                            any_upper_bound=bool(np.any(theta>UPPER-1e-6)))
    return dict(models=metric, blocks=test_blocks,
                unit="dimensionless" if response=="epsilon_minimal" else "Mm")


def selftest():
    x = np.linspace(.1,2.1,200)
    v = np.sin(x*5)**2
    group = np.arange(len(x))%4
    e = 1+group*.1
    y = e/(1+.3*x+.5*v)
    loss,theta,scale = fit(y,group,x,v)
    assert loss < 1e-12 and np.allclose(theta,[.3,.5],atol=1e-5)
    assert np.allclose(scale,[1,1.1,1.2,1.3],atol=1e-5)
    y = e/(1+.3*x)
    loss,theta,_ = fit(y,group,x,v)
    assert loss < 1e-12 and theta[1] < 1e-5
    print("Selftest superato")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("selftest","freeze","run"))
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    if args.stage == "selftest":
        selftest()
        return
    if args.stage == "freeze":
        write_json(RECEIPT,dict(inputs=source_hashes(),stage="descriptive matched retrospective comparison"))
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != source_hashes():
        raise ValueError("Frozen sources do not match")
    frame, origin = features()
    results = {p:{r:compare(frame,origin,p,r) for r in RESPONSES} for p in ("integral","masked")}
    write_json(args.out,dict(receipt_sha256=hashlib.sha256(RECEIPT.read_bytes()).hexdigest(),
                             n=len(frame), n_cr=int(frame.cr.nunique()), strata={
                                 f"{c}{h}":len(frame[(frame.cycle==c)&(frame.hemisphere==h)]) for c,h in CELLS
                             }, results=results))


if __name__ == "__main__":
    main()
