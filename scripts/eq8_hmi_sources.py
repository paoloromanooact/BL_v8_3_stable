"""Reconstruct the PDF's flux, area and Joy diagnostics from the same SHARP regions."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr

from eq8_hmi_activity import MAP_DIR
from eq8_hmi_compare import ACTIVITY, CATALOG, CELLS, KEYS, Models, observed_estimate, write_json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import geometry

PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_SOURCES.md"
AMENDMENT = ROOT / "docs/PROTOCOL_EQ8_HMI_SOURCES_A1.md"
SIGNED_AMENDMENT = ROOT / "docs/PROTOCOL_EQ8_HMI_SOURCES_A2.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_SOURCES_A2_FREEZE.json"
SHARP = ROOT / "data/sharp/fits"
REFERENCE = ROOT / "results/EQ8_HMI/ANALYSIS/EFFICIENCY_BY_CR.csv"
CALIBRATION = ROOT / "results/EQ8_HMI/ANALYSIS/CALIBRATION.json"
MASKED = ROOT / "results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv"
COLS = ("HARPNUM T_REC CR role phi_mx cycle cycle_state valid_bl npos nneg "
        "hemisphere lat_mean_deg tilt_deg hale_sign d_cm s_bl family_id").split()
RESPONSES = ("epsilon_flux_mm", "epsilon_area_mm", "epsilon_minimal",
             "joy_residual_deg", "joy_residual_flux_deg", "signed_tilt_source_per_flux_mm")


def source_hashes():
    paths = [Path(__file__).resolve(), PROTOCOL, AMENDMENT, SIGNED_AMENDMENT, CATALOG, ACTIVITY, REFERENCE, CALIBRATION, MASKED,
             ROOT / "python/sharpbl/geometry.py", ROOT / "scripts/eq8_hmi_compare.py"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def pixel_area(row, root):
    stamp = row.T_REC.replace(".", "").replace(":", "")
    path = root / stamp[:4] / f"hmi.sharp_cea_720s.{row.HARPNUM}.{stamp}.Br.fits"
    with fits.open(path) as hdus:
        h = hdus[-1].header.copy()
    relevant = ("CTYPE1", "CTYPE2", "CDELT1", "CDELT2", "RSUN_REF")
    if any(key not in h for key in relevant):
        sidecar = path.with_name(path.name.rsplit(".", 2)[0] + ".keys.json")
        if sidecar.exists():
            keys = json.loads(sidecar.read_text())
            for key in relevant:
                if key not in h and keys.get(key) is not None:
                    h[key] = keys[key]
    if h.get("CTYPE1") != "CRLN-CEA" or h.get("CTYPE2") != "CRLT-CEA":
        raise ValueError(f"{path.name}: expected a SHARP equal-area projection")
    return geometry.pixel_area_cm2(h)


def sample_regions(root):
    p = pd.read_csv(CATALOG, usecols=COLS).rename(columns={"CR": "cr"})
    p = p.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25]").copy()
    if p.HARPNUM.duplicated().any() or not p.hale_sign.isin([-1, 1]).all() or p.family_id.isna().any():
        raise ValueError("Invalid source identities or Hale sign")
    p["month"] = p.T_REC.str[:7].str.replace(".", "-", regex=False)
    p["pixel_area_cm2"] = [pixel_area(row, root) for row in p.itertuples(index=False)]
    p["area_cm2"] = (p.npos + p.nneg) * p.pixel_area_cm2
    if not np.isfinite(p[["area_cm2", "phi_mx", "d_cm", "tilt_deg", "lat_mean_deg"]]).all().all():
        raise ValueError("Non-finite source inputs")
    p["latitude_joy"] = np.sin(np.deg2rad(abs(p.lat_mean_deg)))
    p["alpha_joy_deg"] = np.sign(p.lat_mean_deg) * np.rad2deg(np.arcsin(np.sin(np.deg2rad(p.tilt_deg))))
    signed_tilt = np.sin(np.deg2rad(p.alpha_joy_deg)) * p.hale_sign
    geometry_factor = np.cos(np.deg2rad(p.lat_mean_deg)) * signed_tilt
    p["source_flux_mx_cm"] = p.phi_mx * p.d_cm * geometry_factor
    p["source_area_cm3"] = p.area_cm2 * p.d_cm * geometry_factor
    p["source_min_cm2"] = p.area_cm2 * geometry_factor
    p["signed_tilt_source_mx_cm"] = p.phi_mx * p.d_cm * signed_tilt
    if not np.allclose(p.source_flux_mx_cm, np.sign(p.lat_mean_deg) * p.s_bl, rtol=1e-10, atol=1e12):
        raise ValueError("Equation (9) does not match P1")
    p["joy_residual_deg"] = joy_residuals(p)
    p["joy_residual_flux"] = p.joy_residual_deg * p.phi_mx
    return p


def joy_residuals(regions):
    residual = pd.Series(np.nan, index=regions.index, dtype=float)
    start = int(regions.cr.min())
    for _, group in regions.groupby(["cycle", "hemisphere"]):
        for block, test in group.groupby((group.cr - start) // 12):
            lo = start + 12 * block
            train = group[((group.cr < lo - 3) | (group.cr > lo + 14)) &
                          ~group.family_id.isin(test.family_id) & (group.hale_sign == 1)]
            x = train.latitude_joy.to_numpy()
            if len(x) < 10 or np.dot(x, x) <= 0:
                raise ValueError("Joy reference lacks out-of-block training data")
            slope = np.dot(x, train.alpha_joy_deg) / np.dot(x, x)
            residual.loc[test.index] = test.alpha_joy_deg - slope * test.latitude_joy
    if residual.isna().any():
        raise ValueError("Joy residual missing")
    return residual


def aggregate(regions, time):
    combos = []
    for hemispheric in (True, False):
        group = [time, "hemisphere"] if hemispheric else [time]
        tab = regions.groupby(group, as_index=False).agg(
            n=("HARPNUM", "size"), ncycle=("cycle", "nunique"), cycle=("cycle", "first"),
            flux_mx=("phi_mx", "sum"), area_cm2=("area_cm2", "sum"),
            source_flux_mx_cm=("source_flux_mx_cm", "sum"), source_area_cm3=("source_area_cm3", "sum"),
            source_min_cm2=("source_min_cm2", "sum"), signed_tilt_source_mx_cm=("signed_tilt_source_mx_cm", "sum"),
            joy_residual_deg=("joy_residual_deg", "mean"), joy_flux_sum=("joy_residual_flux", "sum"),
        )
        if not hemispheric:
            tab["hemisphere"] = "total"
        tab["epsilon_flux_mm"] = tab.source_flux_mx_cm / tab.flux_mx / 1e8
        tab["epsilon_area_mm"] = tab.source_area_cm3 / tab.area_cm2 / 1e8
        tab["epsilon_minimal"] = tab.source_min_cm2 / tab.area_cm2
        tab["joy_residual_flux_deg"] = tab.joy_flux_sum / tab.flux_mx
        tab["signed_tilt_source_per_flux_mm"] = tab.signed_tilt_source_mx_cm / tab.flux_mx / 1e8
        combos.append(tab.drop(columns="joy_flux_sum"))
    return pd.concat(combos, ignore_index=True).sort_values([time,"hemisphere"])


def original_sample(cells):
    original = pd.read_csv(REFERENCE).rename(columns={"efficiency_mm": "epsilon_previous_mm"})
    matching = original[KEYS + ["epsilon_previous_mm"]].merge(cells, on=KEYS, validate="one_to_one")
    if len(matching) != len(original) or not np.allclose(matching.epsilon_previous_mm, matching.epsilon_flux_mm, atol=1e-10):
        raise ValueError("The reconstructed efficiency does not match the previous test")
    return matching.drop(columns="epsilon_previous_mm")


def compare(cells, activity, bound):
    use = cells.merge(activity[KEYS + ["activity_smoothed_g", "activity_rate_g_per_day"]], on=KEYS,
                      validate="one_to_one").sort_values(KEYS)
    if use[["activity_smoothed_g", "activity_rate_g_per_day"]].isna().any().any():
        raise ValueError("Missing predictors in the specified comparison")
    models = Models(use)
    y_flux = use.epsilon_flux_mm.to_numpy()
    results = {}
    for response in RESPONSES:
        y = use[response].to_numpy()
        if response == "epsilon_flux_mm":
            disparity = float(np.max(abs(y-y_flux)))
        else:
            disparity = None
        stats = observed_estimate(use.assign(efficiency_mm=y), 2, 12, bound)
        # For quantities other than lengths report in the native response units.
        for key in ("contrast", "hac_se", "interval", "rmse_amplitude", "rmse_dynamic"):
            stats[key] = stats.pop(key + "_mm")
        stats["unit"] = {"epsilon_minimal": "dimensionless", "joy_residual_deg": "deg",
                         "joy_residual_flux_deg": "deg"}.get(response, "Mm")
        stats["rho_with_flux_efficiency"] = float(spearmanr(y, y_flux).statistic)
        stats["max_disparity_if_flux"] = disparity
        # Compare Equations (18) and (19) on the same signed T and the same folds.
        signed = np.where(use.cycle == 24, 1.0, -1.0)
        t = use.activity_smoothed_g.to_numpy() * signed
        v = use.activity_rate_g_per_day.to_numpy() * signed
        equation18 = np.column_stack((models.base[:, :4], t, t**2))
        equation19 = np.column_stack((equation18, v, v**2, t*v))
        blocks = models.time // 12
        for name, x in (("eq18",equation18),("eq19",equation19)):
            cv_predictions = np.empty(len(y))
            for b in np.unique(blocks):
                test = blocks == b
                train = (models.time < b*12 - 3) | (models.time > b*12 + 14)
                beta, _, rank, _ = np.linalg.lstsq(x[train], y[train], rcond=None)
                if rank != x.shape[1]:
                    raise ValueError(f"{name} is rank deficient")
                cv_predictions[test] = x[test] @ beta
            stats[name + "_rmse"] = float(np.sqrt(np.mean((y-cv_predictions)**2)))
        results[response] = stats
    return results


def hemispheres(cells, activity):
    d = cells.merge(activity[KEYS + ["activity_rate_g_per_day"]], on=KEYS, validate="one_to_one")
    n, s = [d[d.hemisphere == h].set_index("cr") for h in ("N", "S")]
    joined = n.join(s, lsuffix="_N", rsuffix="_S", how="inner")
    joined = joined[joined.cycle_N == joined.cycle_S]
    north_steeper = abs(joined.activity_rate_g_per_day_N) > abs(joined.activity_rate_g_per_day_S)
    answered = abs(joined.activity_rate_g_per_day_N) != abs(joined.activity_rate_g_per_day_S)
    return {response: {"n": int(answered.sum()),
                       "steeper_is_less_efficient": int((((joined[response+"_N"] < joined[response+"_S"]) & north_steeper) |
                             ((joined[response+"_S"] < joined[response+"_N"]) & ~north_steeper))[answered].sum())}
            for response in RESPONSES[:3]}



def phase_diagnostics(cells, activity):
    d = cells.merge(activity[KEYS + ["activity_smoothed_g", "activity_rate_g_per_day"]], on=KEYS,
                    validate="one_to_one").sort_values(KEYS)
    models = Models(d)
    d["phase"] = np.where(d.activity_rate_g_per_day >= 0, "rise", "decline")
    for _, group in d.groupby(["cycle","hemisphere"]):
        slow = group.activity_rate_g_per_day.abs() <= group.activity_rate_g_per_day.abs().quantile(.25)
        low, high = group.activity_smoothed_g.quantile([.25,.75])
        d.loc[group.index[slow & (group.activity_smoothed_g <= low)], "phase"] = "low_slow"
        d.loc[group.index[slow & (group.activity_smoothed_g >= high)], "phase"] = "high_slow"
    result = {}
    for response in RESPONSES[:3]:
        y = d[response].to_numpy()
        d["amplitude_residual"] = y - models.cv_base @ y
        result[response] = {}
        for phase, group in d.groupby("phase"):
            q1,q3 = group.activity_rate_g_per_day.abs().quantile([.25,.75])
            low = group[group.activity_rate_g_per_day.abs() <= q1]
            high = group[group.activity_rate_g_per_day.abs() >= q3]
            result[response][phase] = dict(n=len(group), mean=float(group[response].mean()),
                                           fast_minus_slow_residual=float(high.amplitude_residual.mean() -
                                                                           low.amplitude_residual.mean()))
    return result


def physical_profile(cells, activity):
    d = cells.merge(activity[KEYS + ["activity_smoothed_g", "activity_rate_g_per_day"]], on=KEYS,
                    validate="one_to_one").sort_values(KEYS)
    x = d.activity_smoothed_g.to_numpy() ** 2 / 100
    v = d.activity_rate_g_per_day.to_numpy() ** 2 / .05 ** 2
    group = np.column_stack([(d.cycle == c) & (d.hemisphere == h) for c,h in CELLS]).argmax(axis=1)
    t = d.cr.to_numpy() - d.cr.min()

    def estimate(mask, y, dynamic):
        g, x_train, v_train, yy = group[mask], x[mask], v[mask], y[mask]

        def predict(parameters):
            a = parameters[0]
            b = parameters[1] if dynamic else 0
            wt = 1/(1+a*x_train+b*v_train)
            n = np.bincount(g,weights=wt*yy,minlength=4)
            m = np.bincount(g,weights=wt*wt,minlength=4)
            if np.any(m <= 0):
                raise ValueError("A physical model training stratum is empty")
            e = np.maximum(0,n/m)
            return e, a, b, wt*e[g]

        def objective(parameters):
            return float(np.mean((yy - predict(parameters)[-1]) ** 2))

        starts = [(0.,0.),(.3,.3),(3.,1.)] if dynamic else [(0.,),(.3,),(3.,)]
        fits = [minimize(objective,start,bounds=[(0,100)]*len(start),method="L-BFGS-B")
                for start in starts]
        converged = [fit for fit in fits if fit.success and np.isfinite(fit.fun)]
        if not converged:
            raise ValueError("Physical response model did not converge")
        return predict(min(converged,key=lambda fit: fit.fun).x)[:3]

    results = {}
    for response in RESPONSES[:3]:
        y = d[response].to_numpy()
        states = {}
        for dynamic in (False,True):
            _,a,b = estimate(np.ones(len(t),dtype=bool),y,dynamic)
            prediction = np.empty(len(y))
            for block in np.unique(t//12):
                test = t//12 == block
                train = (t < block*12 - 3) | (t > block*12 + 14)
                e, aa, bb = estimate(train,y,dynamic)
                prediction[test] = e[group[test]]/(1+aa*x[test]+bb*v[test])
            states["dynamic" if dynamic else "amplitude"] = dict(
                a_per_g2=float(a/100), b_days2_per_g2=float(b/.05**2),
                tau_days_plugin=float(np.sqrt((b/.05**2)/(a/100))) if dynamic and a > 1e-8 else None,
                rmse=float(np.sqrt(np.mean((y-prediction)**2))),
                coefficient_at_bound=bool(a < 1e-8 or a > 99.999 or (dynamic and (b < 1e-8 or b > 99.999))),
            )
        results[response] = states
    return results


def polar_yield(cells, activity, maps, last_cr):
    """Signed change in the axial moment measured in each 60–75 degree belt."""
    initial = cells.merge(activity[KEYS + ["activity_rate_g_per_day"]],on=KEYS,validate="one_to_one")
    needed = set(initial.cr)
    for lag in (7,13):
        needed.update((initial.cr + lag)[initial.cr + lag <= last_cr])
    values = {}
    for cr in sorted(needed):
        path = maps / f"hmi.Synoptic_Mr.{cr}.fits"
        if not path.is_file():
            continue
        with fits.open(path) as hdus:
            hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
            hdr = hdu.header
            if (hdr["CAR_ROT"] != cr or hdr["CTYPE2"] != "CRLT-CEA" or hdr["CUNIT2"].lower() != "sine latitude"
                    or hdr["BUNIT"].strip().lower() != "mx/cm^2"):
                raise ValueError(f"Unexpected polar map {path}")
            ny, nx = hdu.data.shape
            mu = hdr["CRVAL2"]+(np.arange(ny)+1-hdr["CRPIX2"])*hdr["CDELT2"]
            for hemi, sign in (("N",1),("S",-1)):
                take = (sign*mu >= np.sin(np.deg2rad(60))) & (sign*mu <= np.sin(np.deg2rad(75)))
                band = hdu.data[take]
                finite = np.isfinite(band)
                cover = finite.mean()
                if cover >= .95:
                    axial = 3*np.sum(band*mu[take,None],where=finite,dtype=float)/(ny*nx*cover)
                    values[cr,hemi] = axial
    rows = []
    for row in initial.itertuples(index=False):
        for lag in (7,13):
            here = values.get((row.cr,row.hemisphere))
            later = values.get((row.cr+lag,row.hemisphere))
            if here is not None and later is not None:
                cycle_sign = 1 if row.cycle == 24 else -1
                rows.append(dict(cr=row.cr,hemisphere=row.hemisphere,cycle=row.cycle,lag_cr=lag,
                                 d_initial_g=here,d_later_g=later,
                                 yield_g_per_1e22mx=cycle_sign*(later-here)/row.flux_mx*1e22,
                                 rate_g_per_day=row.activity_rate_g_per_day))
    data = pd.DataFrame(rows)
    summary = {}
    for (lag,hemi), group in data.groupby(["lag_cr","hemisphere"]):
        summary[f"{lag}_{hemi}"] = dict(n=len(group), rho=float(spearmanr(
            group.yield_g_per_1e22mx,group.rate_g_per_day.abs()
        ).statistic))
    return data, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--sharp", type=Path, default=SHARP)
    parser.add_argument("--maps", type=Path, default=MAP_DIR)
    args = parser.parse_args()
    if args.stage == "freeze":
        write_json(RECEIPT, {"inputs": source_hashes(), "stage": "matched observational diagnostics; nonblind"})
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != source_hashes():
        raise ValueError("Frozen sources do not match")
    args.out.mkdir(exist_ok=False)
    regions = sample_regions(args.sharp)
    cr = aggregate(regions, "cr")
    monthly = aggregate(regions, "month")
    regions.drop(columns="s_bl").to_csv(args.out / "SOURCE_AND_JOY_BY_HARP.csv", index=False, mode="x")
    cr.to_csv(args.out / "EFFICIENCIES_BY_CR.csv", index=False, mode="x")
    monthly.to_csv(args.out / "EFFICIENCIES_BY_MONTH.csv", index=False, mode="x")
    cells = original_sample(cr)
    full = pd.read_csv(ACTIVITY)
    mask_table = pd.read_csv(MASKED)
    methods = ["source_mask"] + [f"shift_{s}" for s in (60, 120, 180, 240, 300)]
    usable = mask_table[mask_table.method.isin(methods)].pivot(index=KEYS,columns="method",values="rate_g_per_day").dropna()
    common = cells.merge(usable.reset_index()[KEYS],on=KEYS,validate="one_to_one")
    bound = json.loads(CALIBRATION.read_text())["critical"]
    yields, yield_summary = polar_yield(cells, full, args.maps, int(full.cr.max()))
    yields.to_csv(args.out / "POLAR_YIELD_BY_CR.csv", index=False, mode="x")
    result = {
        "receipt_sha256": hashlib.sha256(RECEIPT.read_bytes()).hexdigest(),
        "n_regions": len(regions), "n_comparison": len(cells), "n_masked_comparison": len(common),
        "n_months": int(monthly.month.nunique()), "n_cr": int(cr.cr.nunique()),
        "primary_proxy": compare(cells, full, bound),
        "integral_common": compare(common, full, bound),
        "masked_common": {},
        "paired_hemispheres": hemispheres(cells, full),
        "cycle_phases": phase_diagnostics(cells, full),
        "physical_models_descriptive": physical_profile(cells, full),
        "polar_yield_descriptive": yield_summary,
    }
    for method in methods:
        predictor = mask_table[mask_table.method == method].rename(
            columns={"activity_g": "activity_smoothed_g", "rate_g_per_day": "activity_rate_g_per_day"})
        result["masked_common"][method] = compare(common, predictor, bound)
    write_json(args.out / "SOURCE_COMPARISON.json", result)


if __name__ == "__main__":
    main()
