#!/usr/bin/env python3
"""Equation (8), step C: test 5 of the April note, polar-field yield (eq. 23, first form), HMI only, no SSN.

YP(k; Delta) = s_c [Dbar_h(k + Delta) - Dbar_h(k)] / sum_{i in window k} Phi_i, against |dT/dt| at fixed T (variant A).
Rules: docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the freeze receipt (protocol, code, inputs, maps)
  run                            calibration and power, then the single observed fit (one run only)
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from astropy.io import fits
import numpy as np
import pandas as pd

PROTOCOL = Path("docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md")
OUT = Path("results/EQ8_HMI/C_TEST5")
RECEIPT = OUT / "FREEZE_C_TEST5.json"
CATALOG = Path("results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv")
COMMON = Path("results/EQ8_HMI/R1_PRECHECKS/COMMON_SAMPLE.csv")
MASKED = Path("results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv")
MAPS = Path("/storage/shared/gianluca/HMI_synoptic_Mr_unfilled")
WSO = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/WSO/Polar.html")
WSO_SHA = "3168d36b876f7950087db5aafe79401d945f6eda3b08e48411950ba588ab0afc"
CR_RANGE = (2096, 2316)
CARRINGTON_DAYS = 27.2753
CR_SYNODIC = 27.2752316
CR_EPOCH_JD = 2398140.2270
W = 7                     # source window and SG window (CR)
HALF = W // 2
MIN_REGIONS = 3
BELT = (60.0, 75.0)
MIN_COVER = 0.95
DBAR_MIN = 5              # valid maps out of 7 for Dbar (sensitivity: 7)
LAG_PRIMARY, LAG_CHECK = 13, 26
LAG_DESCRIPTIVE = 7       # half a year, exposed to B0: descriptive only
BLOCK = 26
BLOCK_SENS = (13, 39)
N_BOOT = 2000
SEED = 37_600_000
TRUTHS = (0.0, -0.10, -0.20, -0.30, -0.50)
N_REP = 400
SIGN = {24: 1.0, 25: -1.0}
GROUPS = [(c, h) for c in (24, 25) for h in "NS"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- inputs

def sg(values, deriv):
    """Centred quadratic Savitzky-Golay over W CR on complete windows only (as eq8_hmi_r1_prechecks.sg)."""
    from scipy.signal import savgol_coeffs
    c = savgol_coeffs(W, 2, deriv=deriv, delta=CARRINGTON_DAYS, use="dot")
    out = np.full(len(values), np.nan)
    for k in range(HALF, len(values) - HALF):
        win = values[k - HALF:k + HALF + 1]
        if np.isfinite(win).all():
            out[k] = c @ win
    return out


def activity(method="unmasked"):
    """T = SG7(sqrt(max(T_syn, 0))) and |dT/dt| per hemisphere on the CR grid (variant A)."""
    a = pd.read_csv(MASKED)
    a = a[(a.method == method) & (a.status == "ok")]
    grid = np.arange(CR_RANGE[0], CR_RANGE[1] + 1)
    out = {}
    for h in "NS":
        s = a[a.hemisphere == h].set_index("cr").raw_activity_g.reindex(grid)
        t = np.sqrt(s.clip(lower=0).to_numpy())
        out[h] = pd.DataFrame(dict(T=sg(t, 0), rate=np.abs(sg(t, 1))), index=grid)
    return out


def regions():
    cat = pd.read_csv(CATALOG, usecols=["HARPNUM", "role", "phi_mx", "cr", "hemisphere", "cycle"])
    common = pd.read_csv(COMMON)
    if not (cat.HARPNUM.to_numpy() == common.HARPNUM.to_numpy()).all():
        raise ValueError("catalogue and common sample are not aligned by HARPNUM")
    keep = common.common_integral.to_numpy() & cat.role.isin(["primary", "both"]).to_numpy()
    r = cat[keep].copy()
    if r.HARPNUM.duplicated().any() or not r.cycle.isin([24, 25]).all():
        raise ValueError("duplicated HARP or cycle outside 24/25")
    return r


def belt_moment(image, header, hemisphere):
    """3 sum_{belt, finite} B mu / (N_map f_cover), mu = signed sin(latitude); None below 95 % cover."""
    if (header["CTYPE2"] != "CRLT-CEA" or header["CUNIT2"].lower() != "sine latitude"
            or header["BUNIT"].strip().lower() != "mx/cm^2"):
        raise ValueError("unexpected map grid or unit")
    ny, nx = image.shape
    mu = header["CRVAL2"] + (np.arange(ny) + 1 - header["CRPIX2"]) * header["CDELT2"]
    s = 1 if hemisphere == "N" else -1
    take = (s * mu >= np.sin(np.deg2rad(BELT[0]))) & (s * mu <= np.sin(np.deg2rad(BELT[1])))
    band = image[take].astype(float)
    finite = np.isfinite(band)
    cover = finite.mean()
    if cover < MIN_COVER:
        return None
    return float(3 * np.sum(np.where(finite, band, 0.0) * mu[take, None]) / (ny * nx * cover))


def polar_moments():
    rows = []
    for cr in range(CR_RANGE[0], CR_RANGE[1] + 1):
        path = MAPS / f"hmi.Synoptic_Mr.{cr}.fits"
        if not path.is_file():
            rows += [dict(cr=cr, hemisphere=h, D_g=np.nan) for h in "NS"]
            continue
        with fits.open(path) as hdus:
            hdu, = [x for x in hdus if x.is_image and x.header.get("NAXIS") == 2]
            if hdu.header["CAR_ROT"] != cr:
                raise ValueError(f"{path}: CAR_ROT differs from the name")
            for h in "NS":
                d = belt_moment(hdu.data, hdu.header, h)
                rows.append(dict(cr=cr, hemisphere=h, D_g=np.nan if d is None else d))
    return pd.DataFrame(rows)


def wso_moments():
    """WSO raw polar field per CR (G): N for the north, -S for the south (same dipole sign convention as HMI)."""
    if sha(WSO) != WSO_SHA:
        raise ValueError("WSO file differs from the fixed copy")
    rows = []
    for m in WSO_LINE.finditer(WSO.read_text(errors="replace")):
        cr = wso_cr(m)
        n, s = (np.nan if x.startswith("XXX") else float(x) for x in m.groups()[6:8])
        rows += [dict(cr=cr, hemisphere="N", D_g=0.01 * n), dict(cr=cr, hemisphere="S", D_g=-0.01 * s)]
    w = pd.DataFrame(rows).dropna()
    return w.groupby(["cr", "hemisphere"], as_index=False).D_g.mean()


WSO_LINE = re.compile(r"^(\d{4}):(\d{2}):(\d{2})_(\d{2})h:(\d{2})m:(\d{2})s\s+(\S+)N\s+(\S+)S\s+(\S+)Avg", re.M)
MWO_EPOCH_JD, MWO_PERIOD = 2398167.329, 27.2753   # CR convention of the MWO parser (src/calibration/W1_WSO_BRIDGE.py)


def wso_cr(m):
    """CR of the central timestamp with the MWO parser convention: floor(1 + (JD - 2398167.329) / 27.2753)."""
    jd = pd.Timestamp("{}-{}-{} {}:{}:{}".format(*m.groups()[:6])).to_julian_date()
    return int(np.floor(1 + (jd - MWO_EPOCH_JD) / MWO_PERIOD))


def dbar(moments, min_valid):
    """Centred 7-CR mean of D per hemisphere with at least min_valid valid maps."""
    grid = np.arange(CR_RANGE[0], CR_RANGE[1] + 1)
    out = {}
    for h in "NS":
        d = moments[moments.hemisphere == h].set_index("cr").D_g.reindex(grid).to_numpy()
        v = np.full(len(d), np.nan)
        for k in range(HALF, len(d) - HALF):
            win = d[k - HALF:k + HALF + 1]
            if np.isfinite(win).sum() >= min_valid:
                v[k] = np.nanmean(win)
        out[h] = pd.Series(v, index=grid)
    return out


def cells(reg, act, db, lag):
    """One row per (centre k, hemisphere) with >= 3 HARP of one cycle in [k-3, k+3], finite T, |Tdot| and both Dbar."""
    rows = []
    for h in "NS":
        rh = reg[reg.hemisphere == h]
        for k in range(CR_RANGE[0] + HALF, CR_RANGE[1] - HALF + 1):
            win = rh[rh.cr.between(k - HALF, k + HALF)]
            if len(win) < MIN_REGIONS or win.cycle.nunique() != 1:
                continue
            c = int(win.cycle.iloc[0])
            t, rate = act[h]["T"].get(k, np.nan), act[h]["rate"].get(k, np.nan)
            d0, d1 = db[h].get(k, np.nan), db[h].get(k + lag, np.nan)
            if not np.isfinite([t, rate, d0, d1]).all():
                continue
            phi = float(win.phi_mx.sum())
            rows.append(dict(k=k, hemisphere=h, cycle=c, n_harp=len(win), phi_sum_mx=phi, T=t, abs_rate=rate,
                             d0_g=d0, d1_g=d1, yp=SIGN[c] * (d1 - d0) / phi * 1e22))
    return pd.DataFrame(rows, columns=CELL_COLUMNS)


CELL_COLUMNS = ["k", "hemisphere", "cycle", "n_harp", "phi_sum_mx", "T", "abs_rate", "d0_g", "d1_g", "yp"]


# ----------------------------------------------------------------------------- fit and bootstrap

def design(df, with_rate=True):
    cols = [((df.cycle == c) & (df.hemisphere == h)).to_numpy(float) for c, h in GROUPS]
    cols += [df["T"].to_numpy(), df["T"].to_numpy() ** 2]
    if with_rate:
        cols.append(df.abs_rate.to_numpy())
    return np.column_stack(cols)


def weights(df, equal=False):
    return np.ones(len(df)) if equal else (df.phi_sum_mx / df.phi_sum_mx.mean()).to_numpy()


def wls_map(X, w):
    """Rows of (X'WX)^+ X'W (columns absent from the sample dropped); last row maps y to the last coefficient."""
    keep = np.abs(X).sum(axis=0) > 0
    Xk = X[:, keep]
    return np.linalg.pinv(Xk * np.sqrt(w)[:, None]) * np.sqrt(w)[None, :], keep


def gamma(df, y=None, equal=False):
    y = df.yp.to_numpy() if y is None else y
    M, _ = wls_map(design(df), weights(df, equal))
    return float(M[-1] @ y)


def coefficients(df, with_rate=True, equal=False):
    """Named WLS coefficients of M0 (with_rate=False) or M5 (groups absent from the sample omitted)."""
    names = [f"alpha_{c}{h}" for c, h in GROUPS] + ["beta_T", "beta_T2"] + (["gamma_abs_rate"] if with_rate else [])
    M, keep = wls_map(design(df, with_rate), weights(df, equal))
    beta = M @ df.yp.to_numpy()
    return dict(zip([n for n, k in zip(names, keep) if k], map(float, beta)))


def m0_fit(df, equal=False):
    X, w = design(df, with_rate=False), weights(df, equal)
    M, keep = wls_map(X, w)
    beta = M @ df.yp.to_numpy()
    return X[:, keep] @ beta


def boot_sets(k, block, n, seed):
    """Calendar moving blocks of `block` CR (gaps included), N and S together: index sets into the cell table."""
    rng = np.random.default_rng(seed)
    lo, hi = int(k.min()), int(k.max())
    span = hi - lo + 1
    starts_all = np.arange(lo, hi - block + 2)
    by_cr = {c: np.flatnonzero(k == c) for c in range(lo, hi + 1)}
    sets = []
    for _ in range(n):
        crs = []
        while len(crs) < span:
            s = int(rng.choice(starts_all))
            crs.extend(range(s, s + block))
        idx = [i for c in crs[:span] for i in by_cr[c]]  # truncated to the original calendar length
        sets.append(np.array(idx, int))
    return sets


def boot_maps(df, sets, equal=False):
    """Per bootstrap set: gamma row and weighted-mean row (linear in y), so replicas reuse them."""
    X, w = design(df), weights(df, equal)
    g, m = [], []
    for idx in sets:
        M, _ = wls_map(X[idx], w[idx])
        g.append(M[-1])
        m.append(w[idx] / w[idx].sum())
    return g, m


def interval(values):
    lo, hi = np.percentile(values, [2.5, 97.5])
    return [float(lo), float(hi)]


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [float((c - r) / d), float((c + r) / d)]


VERDICTS = ("resa minore associata a |Ṫ|", "resa maggiore associata a |Ṫ|", "indeciso")


def verdict(ci13, gamma26):
    """Lag 13: interval of gamma; lag 26: point estimate only (control required for the reduction verdict)."""
    if ci13[1] < 0 and gamma26 < 0:
        return "resa minore associata a |Ṫ|"
    if ci13[0] > 0:
        return "resa maggiore associata a |Ṫ|"
    return "indeciso"


def bartlett_multipliers(crs, rng, n):
    """m_i = sum_{a=0}^{25} z_{i-a} / sqrt(26), z iid standard normal per calendar CR (covariance 1 - |i-j|/26)."""
    z = rng.standard_normal((n, len(crs) + BLOCK - 1))
    c = np.cumsum(np.pad(z, ((0, 0), (1, 0))), axis=1)
    return (c[:, BLOCK:] - c[:, :-BLOCK]) / np.sqrt(BLOCK)


# ----------------------------------------------------------------------------- calibration, power, fit

def analysis(write=True):
    reg, act = regions(), activity()
    moments = polar_moments()
    db = dbar(moments, DBAR_MIN)
    data = {lag: cells(reg, act, db, lag) for lag in (LAG_PRIMARY, LAG_CHECK)}
    sets = {lag: boot_sets(data[lag].k.to_numpy(), BLOCK, N_BOOT, SEED + lag) for lag in data}
    maps = {lag: boot_maps(data[lag], sets[lag]) for lag in data}

    # weighted mean of the yield at lag 13 and its interval (same resamples); decides whether effects are simulated
    df13 = data[LAG_PRIMARY]
    w13 = weights(df13)
    ybar = float(np.sum(w13 * df13.yp) / w13.sum())
    ci_mean = interval([m @ df13.yp.to_numpy()[idx] for m, idx in zip(maps[LAG_PRIMARY][1], sets[LAG_PRIMARY])])
    sd_rate = float(df13.abs_rate.std(ddof=1))

    # calibration and power (residuals of M0 fitted to the observed response; gamma never enters the generator)
    pred0 = {lag: m0_fit(data[lag]) for lag in data}
    resid = {lag: data[lag].yp.to_numpy() - pred0[lag] for lag in data}
    allk = np.arange(min(d.k.min() for d in data.values()), max(d.k.max() for d in data.values()) + 1)
    truths = TRUTHS if ci_mean[0] > 0 else TRUTHS[:1]  # effects only if the weighted mean is entirely positive
    power = {}
    for slot, truth in enumerate(truths):
        slope = truth * ybar / sd_rate          # same slope in gamma units injected at both lags
        rng = np.random.default_rng(SEED + 1000 * (slot + 1))
        mult = bartlett_multipliers(allk, rng, N_REP)            # shared by hemispheres and lags
        counts = {v: 0 for v in VERDICTS}
        for r in range(N_REP):
            m_cr = pd.Series(mult[r], index=allk)
            ys = {lag: pred0[lag] + resid[lag] * m_cr.loc[data[lag].k].to_numpy() + slope * data[lag].abs_rate.to_numpy()
                  for lag in data}
            ci13 = interval([g @ ys[LAG_PRIMARY][idx] for g, idx in zip(maps[LAG_PRIMARY][0], sets[LAG_PRIMARY])])
            v = verdict(ci13, gamma(data[LAG_CHECK], ys[LAG_CHECK]))
            counts[v] += 1
        power[f"{truth:+.2f}"] = {v: dict(n=c, frac=c / N_REP, wilson=wilson(c, N_REP)) for v, c in counts.items()}
    null = power[f"{0.0:+.2f}"]
    directional = sum(c["n"] for v, c in null.items() if v != "indeciso")
    calibrated = wilson(directional, N_REP)[1] <= 0.05

    # the single observed fit
    df26 = data[LAG_CHECK]
    g13 = gamma(df13)
    ci13 = interval([g @ df13.yp.to_numpy()[idx] for g, idx in zip(maps[LAG_PRIMARY][0], sets[LAG_PRIMARY])])
    g26 = gamma(df26)
    ci26 = interval([g @ df26.yp.to_numpy()[idx] for g, idx in zip(maps[LAG_CHECK][0], sets[LAG_CHECK])])
    reading = verdict(ci13, g26) if calibrated else "non calibrato"   # lag 26: point estimate only in the verdict
    out = dict(n_cells={str(l): len(d) for l, d in data.items()}, n_cells_by_hemisphere={
        str(l): d.hemisphere.value_counts().to_dict() for l, d in data.items()},
        gamma_13=g13, gamma_13_ci=ci13, gamma_26=g26, gamma_26_ci_descriptive=ci26, weighted_mean_yield_13=ybar, weighted_mean_yield_13_ci=ci_mean,
        calibrated=calibrated, null_directional=dict(n=directional, wilson=wilson(directional, N_REP)), reading=reading)
    if ci_mean[0] > 0:  # gamma* and the power at -20 % only if the weighted-mean yield is entirely positive
        out["gamma_star_13"] = g13 * sd_rate / ybar
        out["power_at_minus_20"] = power[f"{-0.20:+.2f}"]
    out["equal_weights"] = dict(gamma_13=gamma(df13, equal=True), gamma_26=gamma(df26, equal=True))
    out["models"] = {str(l): dict(M0=coefficients(d, False), M5=coefficients(d, True)) for l, d in data.items()}
    d7l = cells(reg, act, db, LAG_DESCRIPTIVE)
    s7 = boot_sets(d7l.k.to_numpy(), BLOCK, N_BOOT, SEED + LAG_DESCRIPTIVE)
    g7, _ = boot_maps(d7l, s7)
    out["lag_7_descriptive"] = dict(n=len(d7l), gamma=gamma(d7l),
                                    gamma_ci=interval([g @ d7l.yp.to_numpy()[idx] for g, idx in zip(g7, s7)]))
    sens = {}
    for L in BLOCK_SENS:
        s2 = boot_sets(df13.k.to_numpy(), L, N_BOOT, SEED + 100 + L)
        gl, _ = boot_maps(df13, s2)
        sens[f"block_{L}"] = interval([g @ df13.yp.to_numpy()[idx] for g, idx in zip(gl, s2)])
    d7 = {lag: cells(reg, act, dbar(moments, 7), lag) for lag in (LAG_PRIMARY, LAG_CHECK)}
    sens["dbar_seven_valid"] = dict(gamma_13=gamma(d7[LAG_PRIMARY]), gamma_26=gamma(d7[LAG_CHECK]),
                                    n=len(d7[LAG_PRIMARY]))
    dm = cells(reg, activity("source_mask"), db, LAG_PRIMARY)
    sens["T_masked"] = dict(gamma_13=gamma(dm), n=len(dm))
    out["sensitivities"] = sens
    out["oob_descriptive"] = oob(df13, LAG_PRIMARY)
    wso_db = dbar(wso_moments(), DBAR_MIN)
    dw = cells(reg, act, wso_db, LAG_PRIMARY)
    key = ["k", "hemisphere"]
    both = dw[key].merge(df13[key], on=key)            # paired comparison on the intersection of cells
    dw = dw.merge(both, on=key).sort_values(key).reset_index(drop=True)
    dh = df13.merge(both, on=key).sort_values(key).reset_index(drop=True)
    wso = {}
    span = int(both.k.max() - both.k.min() + 1) if len(both) else 0
    fit_wso = len(both) >= 20 and span >= BLOCK      # at least 20 common cells over a calendar of at least 26 CR
    sw = boot_sets(dw.k.to_numpy(), BLOCK, N_BOOT, SEED + 200) if fit_wso else []  # same resamples for both
    for name, d in (("wso", dw), ("hmi", dh)) if fit_wso else ():
        gg, _ = boot_maps(d, sw)
        wso[name] = dict(n=len(d), gamma_13=gamma(d), gamma_13_ci=interval([g @ d.yp.to_numpy()[idx]
                                                                            for g, idx in zip(gg, sw)]))
    out["wso_descriptive"] = wso or dict(n=len(both), calendar_span_cr=span,
                                         note="fewer than 20 common cells or calendar shorter than 26 CR: not fitted")
    if write:
        moments.to_csv(OUT / "POLAR_MOMENT_BY_CR.csv", index=False)
        pd.concat([d.assign(lag_cr=l) for l, d in data.items()]).to_csv(OUT / "YIELD_CELLS.csv", index=False)
        (OUT / "POWER_TEST5.json").write_text(json.dumps(dict(power=power, calibrated=calibrated), indent=2) + "\n")
        (OUT / "FIT_TEST5.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
    return out


def oob(df, lag):
    """Descriptive out-of-block error, M5 against M0: blocks of 26 CR; training cells within lag + 6 CR of a block's
    edges are excluded (overlapping temporal support)."""
    y, w = df.yp.to_numpy(), weights(df)
    k = df.k.to_numpy()
    sse = {"M0": 0.0, "M5": 0.0}
    for start in range(int(k.min()), int(k.max()) + 1, BLOCK):
        test = (k >= start) & (k < start + BLOCK)
        train = (k < start - (lag + 6)) | (k >= start + BLOCK + lag + 6)
        if not test.any() or train.sum() < 20:
            continue
        for name, rate in (("M0", False), ("M5", True)):
            X = design(df, rate)
            M, keep = wls_map(X[train], w[train])
            beta = M @ y[train]
            pred = X[test][:, keep] @ beta
            sse[name] += float(np.sum(w[test] * (y[test] - pred) ** 2))
    return dict(sse=sse, relative_change=(sse["M5"] - sse["M0"]) / sse["M0"] if sse["M0"] else None)


# ----------------------------------------------------------------------------- freeze, run, selftest

def inputs():
    paths = [PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), CATALOG, COMMON, MASKED, WSO]
    out = {str(p): sha(p) for p in paths}
    out.update({p.name: sha(p) for p in sorted(MAPS.glob("hmi.Synoptic_Mr.[0-9]*.fits"))})
    return out


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("C freeze requires the final protocol and Gianluca's approval")
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_C_TEST5", approval=approval, seed_base=SEED, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("C refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_C_TEST5" or not r.get("approval", "").strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != inputs():
        raise SystemExit("C refused: receipt or fingerprints differ")


def run():
    verify_receipt()
    try:
        with (OUT / "RUN_STARTED").open("x") as f:
            f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("C refused: a run was already started") from None
    out = analysis(write=True)
    products = ["POLAR_MOMENT_BY_CR.csv", "YIELD_CELLS.csv", "POWER_TEST5.json", "FIT_TEST5.json"]
    with (OUT / "RUN_RECEIPT_C_TEST5.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT), products={p: sha(OUT / p) for p in products}), f, indent=2)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("n_cells", "gamma_13", "gamma_13_ci", "gamma_26", "calibrated", "reading")},
                     indent=1, default=float))


def selftest():
    rng = np.random.default_rng(5)
    # 1. WLS map recovers a known gamma; the bootstrap linear map equals a direct refit
    n = 300
    df = pd.DataFrame(dict(k=np.repeat(np.arange(2110, 2260), 2), hemisphere=np.tile(["N", "S"], 150),
                           cycle=np.where(np.repeat(np.arange(2110, 2260), 2) < 2190, 24, 25),
                           T=rng.uniform(0.5, 2, n), abs_rate=rng.uniform(0, 0.01, n),
                           phi_sum_mx=rng.uniform(1e22, 5e22, n)))
    df["yp"] = 1 + 0.3 * df["T"] - 0.1 * df["T"] ** 2 - 40 * df.abs_rate + rng.normal(0, 0.05, n)
    assert abs(gamma(df) + 40) < 5, gamma(df)
    sets = boot_sets(df.k.to_numpy(), BLOCK, 5, 1)
    g, _ = boot_maps(df, sets)
    for gi, idx in zip(g, sets):
        X, w = design(df.iloc[idx]), weights(df.iloc[idx])
        keep = np.abs(X).sum(0) > 0
        beta = np.linalg.lstsq(X[:, keep] * np.sqrt(w)[:, None], df.yp.to_numpy()[idx] * np.sqrt(w), rcond=None)[0]
        assert abs(beta[-1] - gi @ df.yp.to_numpy()[idx]) < 1e-8
    # 2. resamples have the calendar length (truncated) and keep N and S of a CR together
    for idx in sets:
        assert len(idx) == len(df)
        kk = df.k.to_numpy()[idx]
        assert all((df.hemisphere.to_numpy()[idx][kk == c] == "N").sum() == (kk == c).sum() / 2 for c in np.unique(kk))
    # 3. Bartlett multipliers: unit variance, correlation 1 - d/26
    m = bartlett_multipliers(np.arange(0, 60), np.random.default_rng(2), 20000)
    assert abs(m[:, 10].var() - 1) < 0.05 and abs(np.corrcoef(m[:, 10], m[:, 23])[0, 1] - 0.5) < 0.05
    # 4. belt moment: uniform +1 G in both polar belts gives a positive north and a negative south contribution
    ny, nx = 1440, 3600
    hdr = {"CTYPE2": "CRLT-CEA", "CUNIT2": "Sine Latitude", "BUNIT": "Mx/cm^2", "CRVAL2": 0.0, "CRPIX2": 720.5,
           "CDELT2": 1 / 720}
    img = np.ones((ny, nx))
    assert belt_moment(img, hdr, "N") > 0 and belt_moment(img, hdr, "S") < 0
    img[:, :200] = np.nan
    assert belt_moment(img, hdr, "N") is None or belt_moment(img, hdr, "N") > 0
    # 5. verdict rule and Wilson bounds
    assert verdict([-2, -1], -0.5) == "resa minore associata a |Ṫ|" and verdict([-2, -1], 0.1) == "indeciso"
    assert verdict([0.1, 1], 0.3) == "resa maggiore associata a |Ṫ|" and verdict([-1, 1], -1) == "indeciso"
    assert abs(wilson(3, 200)[1] - 0.04317) < 1e-4
    # 6. WSO line pattern
    line = "2010:01:03_21h:07m:13s   -18N   60S  -39Avg   20nhz filt:  -46Nf   50Sf  -48Avgf"
    m = WSO_LINE.search(line)
    assert m.groups()[6:8] == ("-18", "60") and wso_cr(m) == 2092, wso_cr(m)
    assert WSO_LINE.search(line.replace("-18N", "XXXN")).groups()[6].startswith("XXX")
    print("selftest ok")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("selftest", "freeze", "run"))
    p.add_argument("--approval", default="")
    a = p.parse_args()
    {"selftest": selftest, "freeze": lambda: freeze(a.approval), "run": run}[a.stage]()


if __name__ == "__main__":
    main()
