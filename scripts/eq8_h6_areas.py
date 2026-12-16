#!/usr/bin/env python3
"""Equation (8), step H6 (note section 8.3): hemispheric sunspot AREAS as the activity proxy T, ARISE efficiency on
MDI + HMI as the response (cycles 23-24, CR up to October 2016), test 1 of the note (amplitude against amplitude +
derivative: M0, M1, M2; Eq. 18 against Eq. 19). Rules: docs/PROTOCOL_EQ8_H6_AREAS.md (draft: ..._DRAFT.md).

The observed ARISE dipoles (column N 'Di (G)', P 'Di_bmr(G)') are read ONLY by `run`, after the freeze receipt is
verified and after the calibration/power replicates are complete and summarised (thresholds written first).
No SSN is read. The MWO repository is read only.

Run from the BL repository root.
  selftest                          synthetic checks only (no catalogue value, no area value)
  predictors                        area predictors only -> stdout summary (no response)
  timing                            time of one replicate (no response)
  freeze --approval "<text>"        freeze receipt (protocol, code, inputs, generator, seeds)
  run [--procs N] [--out DIR] [--dry-synthetic]
                                    calibration/power replicates -> thresholds -> ONE observed fit;
                                    --dry-synthetic: observed response replaced by a synthetic one (M0 truth, seed
                                    outside the registry), output outside results/, no receipt needed
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import eq8_hmi_r1 as E  # noqa: E402  (runner: fit_denominator, sse_for, tau_u, eq_design, gain, reference, tau_for)
import eq8_e_power as EB  # noqa: E402  (ARISE metadata reader, cycles, LevelE, generator ingredients)

E.set_scale("sqrt")                 # fixed scales T/sqrt(10), tau in days (locked; EQ8_SCALE is ignored)
assert E.SCALE == "sqrt" and abs(E.T_SCALE - np.sqrt(10.0)) < 1e-15

PROTOCOL = Path("docs/PROTOCOL_EQ8_H6_AREAS.md")
OUT = Path("results/EQ8_HMI/H6_AREAS")
RECEIPT_NAME = "FREEZE_H6_AREAS.json"
AREAS = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/SUNSPOT_AREA_HEMI/daily_area.txt")
AREAS_SHA = "e2079e76f2aeb6e951afd424867acef8e0f3467cfc2b05ec7fc7d9fe791ba865"
GENERATOR = EB.GENERATOR
GENERATOR_SHA = "f7c48d7d298f2c8058983ccc88ebe883476216687b2950587dc6f197d964a4b9"   # FREEZE_E_B.json
ROWS_R1 = EB.ROWS_R1
JD0, PERIOD = EB.JD0, EB.PERIOD
CR_FIRST = 1895                     # areas aggregated from here (SG support before CR 1909)
END_DATE = pd.Timestamp("2016-11-01")  # only CR entirely before the end of the area file (31 Oct 2016)
MIN_DAY_FRACTION = 0.8              # CR valid if >= 80 % of its days are valid in that hemisphere
AREA_UNIT = 100.0                   # T = sqrt(A / 100 microhemispheres): the runner's fixed scales apply
W = 7
CARRINGTON_DAYS = 27.2753           # as E-a (SG derivative per day)
SWITCH_CR = 2097
CYCLES_H6 = (23, 24)
SIGMA_C = {23: -1.0, 24: 1.0}
R_ARISE, R_REF = 6.955e10, 6.96e10  # as E1 (ARparameters.py; RSUN_REF of our d_cm)
SEED = 37_740_000
N_CAL, N_VER = 500, 1000
FP_MAX = 62                         # <= 62 / 1000 directional verdicts under a null (passes 96.2 % at 5 %)
POWER_MIN = 0.80                    # Wilson lower bound of the power
C2_MIN_CELLS = 100
DESIGNS = ("mdi", "both", "hmi_arise", "r1_ours")
TRUTHS = ({"kind": "M0"}, {"kind": "M1"}, {"kind": "M2", "delta": 0.2}, {"kind": "M2", "delta": 0.3})
NOISE = (1.0, 2.0)
GRID = (CR_FIRST, 2190)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- predictors (areas)

def cr_of_day(dates):
    """Carrington rotation of each civil day (noon UT), runner constants: CR k spans X in [k, k + 1)."""
    jd = dates.map(pd.Timestamp.to_julian_date).to_numpy() + 0.5
    return np.floor((jd - JD0) / PERIOD).astype(int)


def cr_start(k):
    return pd.to_datetime(JD0 + PERIOD * np.asarray(k, float) - 2440587.5, unit="D")


def area_by_cr(path=AREAS):
    """Mean daily area per CR x hemisphere (microhemispheres); -1 = missing; validity by MIN_DAY_FRACTION."""
    if sha(path) != AREAS_SHA:
        raise SystemExit("H6 refused: daily_area.txt differs from the registered SHA-256")
    d = pd.read_csv(path, sep=r"\s+")
    if list(d.columns) != ["YYYY", "MM", "DD", "Total", "North", "South"]:
        raise SystemExit("H6 refused: unexpected header of daily_area.txt")
    d["date"] = pd.to_datetime(dict(year=d.YYYY, month=d.MM, day=d.DD))
    d["cr"] = cr_of_day(d.date)
    d = d[d.cr >= CR_FIRST]
    last = int(d.cr.max())
    if cr_start(last + 1) > END_DATE:      # the last CR is cut by the end of the file
        last -= 1
    while cr_start(last + 1) > END_DATE:
        last -= 1
    d = d[d.cr <= last]
    full = pd.Series(pd.date_range(cr_start(CR_FIRST).normalize() - pd.Timedelta(days=1),
                                   cr_start(last + 1).normalize() + pd.Timedelta(days=1)))
    expected = pd.Series(cr_of_day(full)).value_counts()
    rows = []
    for (k, g) in d.groupby("cr"):
        n_days = int(expected.get(k, 0))
        for h, col in (("N", "North"), ("S", "South")):
            v = g[col].to_numpy(float)
            ok = v >= 0
            bad = (v < 0) & (v != -1)
            if bad.any():
                raise SystemExit("H6 refused: negative area other than -1")
            valid = ok.sum() >= MIN_DAY_FRACTION * n_days and len(v) == n_days
            rows.append(dict(cr=int(k), hemisphere=h, n_days=n_days, n_valid=int(ok.sum()),
                             A=float(v[ok].mean()) if ok.any() else np.nan, status="ok" if valid else "gap"))
    return pd.DataFrame(rows), last


def area_series(path=AREAS):
    """T_raw = sqrt(A / 100); SG(7, quadratic) value and derivative per day on complete windows of 7 consecutive valid
    CR (as the E-a smoothing); per hemisphere on the consecutive CR grid."""
    frame, last = area_by_cr(path)
    c0 = savgol_coeffs(W, 2, use="dot")
    c1 = savgol_coeffs(W, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot")
    half = W // 2
    frame["T_raw"] = np.sqrt(frame.A / AREA_UNIT)
    frame["T"] = np.nan
    frame["Tdot_per_day"] = np.nan
    for _, g in frame.groupby("hemisphere"):
        g = g.sort_values("cr")
        cr, t, ok = g.cr.to_numpy(), g.T_raw.to_numpy(), (g.status == "ok").to_numpy()
        for k in range(half, len(g) - half):
            w = slice(k - half, k + half + 1)
            if ok[w].all() and (np.diff(cr[w]) == 1).all():
                frame.loc[g.index[k], "T"] = c0 @ t[w]
                frame.loc[g.index[k], "Tdot_per_day"] = c1 @ t[w]
    frame["T_negative_clipped"] = frame["T"] < 0          # SG artefact near a deep minimum: amplitude set to 0
    frame.loc[frame["T_negative_clipped"], "T"] = 0.0     # (the derivative is not changed)
    grid = np.arange(GRID[0], GRID[1] + 1)
    series = {}
    for h in "NS":
        g = frame[frame.hemisphere == h].set_index("cr")
        series[h] = dict(T7=g["T"].reindex(grid), R7=g["Tdot_per_day"].reindex(grid))
    return frame, series, last


def predictors(series, hemisphere, x):
    """T0 (SG value) and R7 (SG derivative per day) at fractional position x, runner interpolation between centres."""
    out = pd.DataFrame({"T0": np.full(len(x), np.nan), f"R{W}": np.full(len(x), np.nan)})
    for h in "NS":
        m = hemisphere == h
        out.loc[m, "T0"] = E.interp_at(series[h]["T7"], x[m])
        out.loc[m, f"R{W}"] = E.interp_at(series[h]["R7"], x[m])
    return out


# ----------------------------------------------------------------------------- samples and levels

def arise_sample(series):
    """ARISE metadata (E-b reader, no D), cycles by the E-b rule on the full catalogue, cycles 23-24 only, finite T0/R7."""
    f = EB.read_arise()
    cyc, _ = EB.assign_cycles(f)
    f["cycle"] = cyc
    counts = dict(read=len(f), ambiguous=int(f.cycle.isna().sum()))
    f = f[f.cycle.notna()].copy()
    f["cycle"] = f.cycle.astype(int)
    counts["cycle25"] = int((f.cycle == 25).sum())
    f = f[f.cycle.isin(CYCLES_H6)].copy()
    f = f[f.phi > 0].copy()
    P = predictors(series, f.hemisphere.to_numpy(), f.X.to_numpy())
    ok = P.notna().all(axis=1).to_numpy()
    counts["no_predictor"] = int((~ok).sum())
    f = f[ok].reset_index(drop=True)
    f["phi_tilde"] = EB.phi_map(f)
    counts["sample"] = len(f)
    return f, counts


class LevelOurs:
    """Our HMI R1 rows (control faithful to the note): runner composition C0-C7 (zero columns dropped), weights Phi."""

    def __init__(self, kind, rows):
        self.kind, self.regions = kind, rows
        if kind == "R1":
            self.rows, self.x = rows, rows.x.to_numpy()
            self.w = (rows.phi_mx / rows.phi_mx.mean()).to_numpy()
            C = rows[[f"C{i}" for i in range(8)]].to_numpy()
            self.member = np.arange(len(rows))
            self.reg_index = np.arange(len(rows))
        else:
            key = rows.cr.astype(str) + rows.hemisphere
            reg = rows[key.map(key.value_counts()).to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby(["cr", "hemisphere"], sort=True)
            cells = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), mphi=("phi_mx", "mean"), age=("age_days", "mean"),
                          cycle=("cycle", "first")).reset_index()
            self.rows, self.x = cells, cells.cr.to_numpy() + 0.5
            self.w = np.ones(len(cells))
            lat = (cells.wl / cells.phi).to_numpy()
            groups = [((cells.cycle == 24) & (cells.hemisphere == h)).to_numpy(float) for h in "NS"]
            C = np.column_stack(groups + [lat - 15, np.log(cells.mphi.to_numpy()), cells.age.to_numpy()])
            ckey = cells.cr.astype(str) + cells.hemisphere
            self.member = pd.Index(ckey).get_indexer(reg.cr.astype(str) + reg.hemisphere)
        self.C = C[:, np.abs(C).sum(axis=0) > 0]
        r = self.rows
        self.cr = r.cr.to_numpy()
        self.hemisphere = r.hemisphere.to_numpy()
        self.cycle = r.cycle.to_numpy()
        self.block = (self.cr - E.BLOCK_ORIGIN) // E.BLOCK
        self.sw = np.sqrt(self.w)

    def aggregate(self, e_regions):
        if self.kind == "R1":
            return e_regions
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.phi_mx.to_numpy() * e_regions[self.reg_index], minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


OURS_COLUMNS = ["HARPNUM", "T_REC", "x", "phi_mx", "lat_mean_deg", "age_days", "cr", "hemisphere", "cycle"] + \
    [f"C{i}" for i in range(8)]


def ours_sample(series, last_centre):
    """Metadata of our R1 rows only (the response column is read after the thresholds, in observed_response)."""
    r = pd.read_csv(ROWS_R1, usecols=OURS_COLUMNS)
    r = r[(r.cycle == 24)].copy()
    P = predictors(series, r.hemisphere.to_numpy(), r.x.to_numpy())
    ok = P.notna().all(axis=1).to_numpy()
    r = r[ok].reset_index(drop=True)
    r["phi_tilde"] = r.phi_mx
    r["lat"] = r.lat_mean_deg
    return r


S = {}


def setup(path=AREAS):
    frame, series, last = area_series(path)
    arise, counts = arise_sample(series)
    ours = ours_sample(series, last)
    designs = {"mdi": arise[(arise.CR <= SWITCH_CR - 1) & (arise.cycle == 23)].reset_index(drop=True),
               "both": arise,
               "hmi_arise": arise[arise.CR >= SWITCH_CR].reset_index(drop=True)}
    lv, Pl, refs = {}, {}, {}
    for d, sub in designs.items():
        lv[(d, "R1")] = EB.LevelE("R1", sub)
        c2 = EB.LevelE("C2", sub)
        if len(c2.rows) >= C2_MIN_CELLS:
            lv[(d, "C2")] = c2
    lv[("r1_ours", "R1")] = LevelOurs("R1", ours)
    c2 = LevelOurs("C2", ours)
    if len(c2.rows) >= C2_MIN_CELLS:
        lv[("r1_ours", "C2")] = c2
    for key, L in lv.items():
        Pl[key] = predictors(series, L.hemisphere, L.x)
    for d in DESIGNS:
        refs[d] = E.reference(lv[(d, "R1")], Pl[(d, "R1")])
    a1 = {d: (1 / 0.9 - 1) / (refs[d]["T_med"] / E.T_SCALE) ** 2 for d in DESIGNS}
    taus = {d: {t["delta"]: E.tau_for(t["delta"], a1[d], refs[d]) for t in TRUTHS if t["kind"] == "M2"} for d in DESIGNS}
    for d in DESIGNS:
        for t in taus[d].values():
            if not (np.isfinite(t) and 0 <= t <= E.TAU_GRID[-1]):
                raise SystemExit(f"H6 refused: true tau outside the grid ({d}: {taus[d]})")
    S.update(frame=frame, series=series, last=last, arise=arise, counts=counts, ours=ours, designs=designs, lv=lv,
             Pl=Pl, refs=refs, a1=a1, taus=taus, gen=json.loads(GENERATOR.read_text()))
    return S


# ----------------------------------------------------------------------------- models (M0, M1, M2; Eq. 18-19)

def t2_rate(P):
    return (P["T0"].to_numpy() / E.T_SCALE) ** 2, P[f"R{W}"].to_numpy()


def fit3(y, lv, P, mask):
    t2, rate = t2_rate(P)
    m = {"M0": E.fit_denominator(np.zeros((len(y), 0)), y, lv, mask),
         "M1": E.fit_denominator(t2[:, None], y, lv, mask)}
    prof = [(tau, *E.fit_denominator(E.tau_u(t2, rate, tau)[:, None], y, lv, mask)) for tau in E.TAU_GRID]
    best = min(prof, key=lambda p: (p[1] * (1 - E.TIE), p[0]))
    best = min([p for p in prof if p[1] <= best[1] * (1 + E.TIE)], key=lambda p: p[0])
    m["M2"] = (best[1], best[2], best[3])
    m["tau"] = best[0]
    m["profile"] = [(p[0], p[1], float(p[2][0])) for p in prof]
    return m


def denom(name, params, tau, P):
    t2, rate = t2_rate(P)
    if name == "M0":
        return np.ones(len(rate))
    if name == "M1":
        return 1 + params[0] * t2
    return 1 + params[0] * E.tau_u(t2, rate, tau)


def heldout3(y, lv, P):
    """Out-of-block weighted SSE per block for M0, M1, M2, E18, E19 (runner blocks and guard)."""
    guard = max(3, (W - 1) // 2)
    out = {n: {} for n in ("M0", "M1", "M2", "E18", "E19")}
    lin = E.eq_design(lv, P, lv.C)
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        train = (lv.cr < lo - guard) | (lv.cr > hi + guard)
        fits = fit3(y, lv, P, train)
        for n in ("M0", "M1", "M2"):
            s, params, beta = fits[n]
            pred = (lv.C[test] @ beta) / denom(n, params, fits["tau"], P)[test]
            out[n][int(b)] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
        for k, X in lin.items():
            beta = E.sse_for(np.ones(len(y)), y, lv, train, X)[1]
            out[k][int(b)] = float(np.sum(lv.w[test] * (y[test] - X[test] @ beta) ** 2))
    return out


def robust_gain(oob, a, b):
    blocks = [None] + list(oob[b].keys())
    return min(E.gain(oob, a, b, o) for o in blocks)


def residual_stats(y, lv, P, fit):
    """sd of the flux-weighted cell means of the M1 residuals and their lag-1 autocorrelation (runner definition)."""
    s, params, beta = fit
    r = y - (lv.C @ beta) / denom("M1", params, None, P)
    df = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "rw": r * lv.w, "w": lv.w})
    cell = df.groupby(["h", "cr"]).sum()
    cm = (cell.rw / cell.w).rename("m").reset_index()
    ar = []
    for _, g in cm.groupby("h"):
        g = g.sort_values("cr")
        consec = np.diff(g.cr.to_numpy()) == 1
        a, b = g.m.to_numpy()[:-1][consec], g.m.to_numpy()[1:][consec]
        if len(a) > 2:
            ar.append(float(np.corrcoef(a, b)[0, 1]))
    out = dict(sd_cell=float(cm.m.std(ddof=1)), ar1_cell=float(np.mean(ar)) if ar else None)
    if lv.kind == "R1":   # regional dispersion within cells (CR x hemisphere with >= 2 regions), by tercile of Phi
        key = lv.cr * 2 + (lv.hemisphere == "S")
        _, inv = np.unique(key, return_inverse=True)
        cnt = np.bincount(inv)
        mean_c = np.bincount(inv, weights=lv.w * r) / np.bincount(inv, weights=lv.w)
        dev = r - mean_c[inv]
        multi = cnt[inv] >= 2
        band = np.digitize(lv.w, np.quantile(lv.w, [1 / 3, 2 / 3]))
        for b in range(3):
            m = multi & (band == b)
            out[f"sd_within_{b + 1}"] = float(np.sqrt(np.mean(dev[m] ** 2)))
    return out


SCALE_STATS = ("sd_cell", "sd_within_1", "sd_within_2", "sd_within_3")


def procedure(y, lv, P, ref, blocks=False):
    mask = np.ones(len(y), bool)
    fits = fit3(y, lv, P, mask)
    a1, a2, tau = float(fits["M1"][1][0]), float(fits["M2"][1][0]), fits["tau"]
    prof = np.array([p[1] for p in fits["profile"]])
    oob = heldout3(y, lv, P)
    t2m = (ref["T_med"] / E.T_SCALE) ** 2
    return dict(G1=E.gain(oob, "M1", "M0"), G2=robust_gain(oob, "M2", "M1"), G19=robust_gain(oob, "E19", "E18"),
                a_M1=a1, drop_M1=float(1 - 1 / (1 + a1 * t2m)), a_M2=a2, tau=tau,
                tau_defined=bool(a2 > E.BORDER and tau > 0), delta=float(E.delta_of(a2, tau, ref)),
                tau_profile=((prof - prof.min()) / prof.min()).tolist(),
                oob_total={k: sum(v.values()) for k, v in oob.items()}, resid=residual_stats(y, lv, P, fits["M1"]),
                **({"oob_blocks": oob} if blocks else {}))


# ----------------------------------------------------------------------------- generator (E-b, frozen)

def truth_D(truth, P, design):
    t2, rate = t2_rate(P)
    if truth["kind"] == "M0":
        return np.ones(len(rate))
    a1 = S["a1"][design]
    if truth["kind"] == "M1":
        return 1 + a1 * t2
    return 1 + a1 * E.tau_u(t2, rate, S["taus"][design][truth["delta"]])


def regional(R, eps, noise, gen):
    keys = R.CR.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S") if "CR" in R else \
        R.cr.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S")
    phi = (R.phi if "phi" in R else R.phi_mx).to_numpy()
    return EB.recentre(EB.sigma_of(R, gen, noise) * eps, phi, keys)


def synthetic(truth, design, eps, u_grid, noise, gen):
    """y = mu0 / D_truth + recentred sigma(Phi~) eps + u_{h,CR}, on the regions of the design (E-b generator)."""
    R = S["ours"] if design == "r1_ours" else S["designs"][design]
    P = S["Pl"][(design, "R1")]
    crs = (R.cr if design == "r1_ours" else R.CR).to_numpy()
    hrow = np.where(R.hemisphere.to_numpy() == "N", 0, 1)
    u = u_grid[hrow, crs - GRID[0]]
    return EB.mean_signal(R, gen) / truth_D(truth, P, design) + regional(R, eps, noise, gen) + u


def draws(seed):
    """Region normals for the ARISE sample (all designs select rows of it) and for our R1 rows; cell innovations per
    hemisphere on the full CR grid. All truths and noise levels share the draws of a replicate."""
    rng = np.random.default_rng(seed)
    eps_a = rng.standard_normal(len(S["arise"]))
    eps_o = rng.standard_normal(len(S["ours"]))
    z = rng.standard_normal((2, GRID[1] - GRID[0] + 1))
    return eps_a, eps_o, z


def eps_for(design, eps_a, eps_o):
    if design == "r1_ours":
        return eps_o
    a = S["arise"]
    if design == "both":
        return eps_a
    m = ((a.CR <= SWITCH_CR - 1) & (a.cycle == 23)) if design == "mdi" else (a.CR >= SWITCH_CR)
    return eps_a[m.to_numpy()]


DRY_SEED = 90_740_000                # dry run only, outside the registry


def seed_of(phase, r, dry=False):
    """Official seeds 37_740_000 + r (calibration) and 37_741_000 + r (verification); dry runs, timing and the dry
    observed response use 90_740_000 + the same offsets (+ 9000 for the response), outside the registry."""
    base = DRY_SEED if dry else SEED
    return base + {"cal": 0, "ver": 1000, "response": 9000}[phase] + r


def one_replicate(task):
    phase, r, dry = task
    gen = S["gen"]
    eps_a, eps_o, z = draws(seed_of(phase, r, dry))
    out = []
    for noise in NOISE:
        u_grid = noise * np.sqrt(gen["cell"]["v"]) * EB.ar1_unit(z, gen["cell"]["phi"])
        for d in DESIGNS:
            eps = eps_for(d, eps_a, eps_o)
            truths = TRUTHS if phase == "ver" else TRUTHS[:2]
            for t in truths:
                y = synthetic(t, d, eps, u_grid, noise, gen)
                for level in ("R1", "C2"):
                    if (d, level) not in S["lv"]:
                        continue
                    lv = S["lv"][(d, level)]
                    res = procedure(lv.aggregate(y), lv, S["Pl"][(d, level)], S["refs"][d])
                    res.pop("tau_profile")
                    out.append(dict(phase=phase, r=r, noise=noise, design=d, level=level,
                                    truth=t["kind"] + (f"_{t['delta']}" if "delta" in t else ""), **res))
    return out


def _init(path):
    setup(path)


# ----------------------------------------------------------------------------- thresholds, checks, verdicts

STATS = {"G1": ("M0",), "G2": ("M0", "M1"), "G19": ("M0", "M1")}
POWER_TRUTH = {"G1": "M1", "G2": "M2_0.2", "G19": "M2_0.2"}


def wilson(k, n):
    return E.wilson(k, n)


def thresholds_and_checks(rows):
    """Thresholds from calibration (q95 'higher', max over the nulls of each statistic and over the two noise levels);
    false-positive counts and power in verification at each noise level."""
    df = pd.DataFrame(rows)
    out = {}
    for (d, level), g in df.groupby(["design", "level"]):
        rec = {}
        cal, ver = g[g.phase == "cal"], g[g.phase == "ver"]
        for st, nulls in STATS.items():
            thr = max(E.q95(cal[(cal.truth == n) & (cal.noise == nz)][st]) for n in nulls for nz in NOISE)
            thr = max(thr, 0.0)
            fp, pw = {}, {}
            for nz in NOISE:
                for n in nulls:
                    v = ver[(ver.truth == n) & (ver.noise == nz)][st].to_numpy()
                    k = int(np.sum((v > thr) & (v > 0)))
                    fp[f"{n}@{nz}"] = dict(k=k, n=len(v), rate=k / len(v), wilson=wilson(k, len(v)),
                                         ok=bool(k <= FP_MAX * len(v) / 1000))
                v = ver[(ver.truth == POWER_TRUTH[st]) & (ver.noise == nz)][st].to_numpy()
                k = int(np.sum((v > thr) & (v > 0)))
                pw[str(nz)] = dict(k=k, n=len(v), rate=k / len(v), wilson=wilson(k, len(v)),
                                  adequate=bool(wilson(k, len(v))[0] >= POWER_MIN))
            rec[st] = dict(threshold=thr, false_positive=fp, calibrated=all(x["ok"] for x in fp.values()), power=pw)
        rr = {}
        keys = [k for k in ("sd_cell", "ar1_cell", "sd_within_1", "sd_within_2", "sd_within_3")
                if k in ver.resid.iloc[0]]
        for nz in NOISE:
            m1 = ver[(ver.truth == "M1") & (ver.noise == nz)]
            rr[str(nz)] = {}
            for k in keys:
                v = m1.resid.map(lambda x: x[k]).to_numpy(float)
                rr[str(nz)][k] = [float(np.nanquantile(v, .025, method="lower")),
                                  float(np.nanquantile(v, .975, method="higher"))]
        # reproduction envelope: union of the 2.5-97.5 % bands of the two noise levels (Codex H6A_R1, point 4)
        rr["envelope"] = {k: [min(rr[str(nz)][k][0] for nz in NOISE), max(rr[str(nz)][k][1] for nz in NOISE)]
                          for k in keys}
        rec["reproduction_M1"] = rr
        out[f"{d}/{level}"] = rec
    return out


def compatible_noise(resid, rec):
    """Noise levels whose 2.5-97.5 % bands contain every observed scale statistic (sd of cell means, within-cell sd
    by tercile of Phi); AR(1) is not used here because the noise factor does not order it."""
    rr = rec["reproduction_M1"]
    out = []
    for nz in NOISE:
        band = rr[str(nz)]
        if all(band[k][0] <= resid[k] <= band[k][1] for k in SCALE_STATS if k in band):
            out.append(nz)
    return out


def verdict(stat, value, rec, compatible):
    """Detection: value > threshold and > 0. Power adequate if the Wilson lower bound is >= 80 % at every noise level
    compatible with the observed residuals (all levels if none is)."""
    r = rec[stat]
    if not r["calibrated"]:
        return "non calibrato"
    hit = value > r["threshold"] and value > 0
    if hit:
        return {"G1": "M1 migliora su M0", "G2": "M2 migliora su M1", "G19": "(19) migliora su (18)"}[stat]
    levels = compatible or list(NOISE)
    adequate = all(r["power"][str(nz)]["adequate"] for nz in levels)
    base = {"G1": "miglioramento di M1 su M0 non rilevato", "G2": "miglioramento di M2 su M1 non rilevato",
            "G19": "miglioramento di (19) su (18) non rilevato"}[stat]
    return base + ("" if adequate else "; non decidibile per potenza")


# ----------------------------------------------------------------------------- observed response (after the freeze)

def observed_response(design):
    """ARISE map efficiency with the E1 reader and formula (signed by cycle); our response_e_mm for r1_ours."""
    if design == "r1_ours":
        resp = pd.read_csv(ROWS_R1, usecols=["HARPNUM", "T_REC", "response_e_mm"])
        m = S["ours"][["HARPNUM", "T_REC"]].merge(resp, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
        e = m.response_e_mm.to_numpy(float)
        return e, dict(missing=int((~np.isfinite(e)).sum()))
    import eq8_arise_efficiency_e1 as E1
    if "values" not in S:
        v = E1.read_arise_values()
        S["values"] = v
    v = S["values"]
    R = S["designs"][design]
    m = R[["CR", "Label", "cycle"]].merge(v[["CR", "Label", "flux_pos", "flux_neg", "Di", "Di_bmr"]], on=["CR", "Label"],
                                          how="left", validate="one_to_one")
    phi_native = m.flux_pos + m.flux_neg.abs()
    sigma = m.cycle.map(SIGMA_C)
    e = E1.efficiency(sigma, m.Di, phi_native, E1.R_ARISE).to_numpy(float)
    e_bmr = E1.efficiency(sigma, m.Di_bmr, phi_native, E1.R_ARISE).to_numpy(float)
    S.setdefault("e_bmr", {})[design] = e_bmr
    return e, dict(missing=int((~np.isfinite(e)).sum()))


def expected_keys():
    """Exact set of (phase, r, noise, design, level, truth) keys of a complete run."""
    name = [t["kind"] + (f"_{t['delta']}" if "delta" in t else "") for t in TRUTHS]
    out = set()
    for phase, n, truths in (("cal", N_CAL, name[:2]), ("ver", N_VER, name)):
        for r in range(n):
            for nz in NOISE:
                for (d, level) in S["lv"]:
                    for t in truths:
                        out.add((phase, r, nz, d, level, t))
    return out


def fit_observed(y, d, level, checks):
    lv = S["lv"][(d, level)]
    res = procedure(lv.aggregate(y), lv, S["Pl"][(d, level)], S["refs"][d], blocks=True)
    rec = checks[f"{d}/{level}"]
    env = rec["reproduction_M1"]["envelope"]
    inside = {k: bool(env[k][0] <= res["resid"][k] <= env[k][1]) for k in env}
    comp = compatible_noise(res["resid"], rec)
    res.update(reproduction_inside=inside, compatible_noise=comp, n_rows=len(lv.rows))
    res["verdicts"] = {st: (verdict(st, res[st], rec, comp) if all(inside.values())
                            else "non calibrato (generatore non riproduce i residui)") for st in STATS}
    return res


def sensitivity(y, d, level, extra_column=None):
    """Descriptive refit (thresholds of the corresponding design as reference only); stops on non-finite responses."""
    if not np.isfinite(y).all():
        return f"fermo: risposta non finita in {int((~np.isfinite(y)).sum())} righe"
    lv = S["lv"][(d, level)]
    C_old = lv.C
    if extra_column is not None:
        lv.C = np.column_stack([C_old, extra_column(lv)])
    try:
        return procedure(lv.aggregate(y), lv, S["Pl"][(d, level)], S["refs"][d], blocks=True)
    finally:
        lv.C = C_old


def run(procs, out, dry=False, limit=None):
    out.mkdir(parents=True, exist_ok=True)
    if not dry:
        verify_receipt(out)
        with open(out / "RUN_STARTED", "x") as f:          # exclusive: one run only
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    setup()
    tasks = [("cal", r, dry) for r in range(N_CAL)] + [("ver", r, dry) for r in range(N_VER)]
    if limit:
        tasks = [t for t in tasks if t[1] < limit]
    rows = []
    t0 = time.time()
    with Pool(procs, initializer=_init, initargs=(AREAS,)) as pool:
        for i, res in enumerate(pool.imap_unordered(one_replicate, tasks, chunksize=1)):
            rows.extend(res)
            if (i + 1) % 50 == 0:
                print(f"{i + 1}/{len(tasks)} replicates, {time.time() - t0:.0f} s", flush=True)
    keys = [(r["phase"], r["r"], r["noise"], r["design"], r["level"], r["truth"]) for r in rows]
    if len(set(keys)) != len(keys):
        raise SystemExit("H6 stopped: duplicated replicate rows (response not opened)")
    if not limit and set(keys) != expected_keys():
        raise SystemExit("H6 stopped: replicate keys differ from the expected set (response not opened)")
    with open(out / "REPLICATES_H6.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    checks = thresholds_and_checks(rows)
    (out / "THRESHOLDS_H6.json").write_text(json.dumps(checks, indent=1))
    thr_sha = sha(out / "THRESHOLDS_H6.json")
    print("thresholds written before the observed fit:", thr_sha, flush=True)
    # ---- the observed fit (once) ----
    clipped = S["frame"][S["frame"].T_negative_clipped]
    summary = dict(thresholds_sha256=thr_sha, counts=S["counts"], last_complete_cr=S["last"], refs=S["refs"],
                   taus=S["taus"], dry_synthetic=dry, clipped_T_centres=clipped[["cr", "hemisphere"]].values.tolist(),
                   first_cr={d: int(S["designs"][d].CR.min()) for d in S["designs"]}, results={})
    era = (lambda lv: (lv.cr >= SWITCH_CR).astype(float))
    for d in DESIGNS:
        if dry:
            rng = np.random.default_rng(seed_of("response", 0, dry=True))
            eps_a, eps_o = rng.standard_normal(len(S["arise"])), rng.standard_normal(len(S["ours"]))
            z = rng.standard_normal((2, GRID[1] - GRID[0] + 1))
            u = np.sqrt(S["gen"]["cell"]["v"]) * EB.ar1_unit(z, S["gen"]["cell"]["phi"])
            y = synthetic({"kind": "M0"}, d, eps_for(d, eps_a, eps_o), u, 1.0, S["gen"])
            S.setdefault("e_bmr", {})[d] = y
        else:
            y, _ = observed_response(d)
        fin = np.isfinite(y)
        for level in ("R1", "C2"):
            if (d, level) not in S["lv"]:
                summary["results"][f"{d}/{level}"] = "C2 non eseguito (< 100 celle)"
            elif not fin.all():
                summary["results"][f"{d}/{level}"] = f"fermo: risposta non finita in {int((~fin).sum())} righe"
            else:
                summary["results"][f"{d}/{level}"] = fit_observed(y, d, level, checks)
        if d == "both":   # era sensitivity: intercept for CR >= 2097 (descriptive)
            for level in ("R1", "C2"):
                if (d, level) in S["lv"]:
                    summary["results"][f"both_era/{level}"] = sensitivity(y, d, level, era)
        if d != "r1_ours":   # bipole dipole (Di_bmr) sensitivity, descriptive, R1 only
            summary["results"][f"{d}_bmr/R1"] = sensitivity(S["e_bmr"][d], d, "R1")
    (out / "SUMMARY_H6.json").write_text(json.dumps(summary, indent=1, default=float))
    if not dry:
        rec = dict(freeze_receipt_sha256=sha(out / RECEIPT_NAME), products={
            n: sha(out / n) for n in ("REPLICATES_H6.jsonl", "THRESHOLDS_H6.json", "SUMMARY_H6.json")})
        with open(out / "RUN_RECEIPT_H6.json", "x") as f:
            f.write(json.dumps(rec, indent=1))
    print(json.dumps({k: (v["verdicts"] if isinstance(v, dict) and "verdicts" in v else v)
                      for k, v in summary["results"].items() if not isinstance(v, dict) or "verdicts" in v},
                     indent=1, ensure_ascii=False))


# ----------------------------------------------------------------------------- freeze

def inputs():
    return [PROTOCOL, Path("scripts/eq8_h6_areas.py"), Path("scripts/eq8_hmi_r1.py"), Path("scripts/eq8_e_power.py"),
            Path("scripts/eq8_arise_efficiency_e1.py"), Path("scripts/eq8_arise_match_p0.py"), AREAS, GENERATOR, ROWS_R1,
            EB.ARISE, EB.CATALOG, EB.COMMON, Path("python/sharpbl/cycle_boundary.py")]


def freeze(approval, out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    if sha(GENERATOR) != GENERATOR_SHA:
        raise SystemExit("H6 refused: E-b generator differs from its freeze receipt")
    eb = json.loads(EB.RECEIPT.read_text())["sha256"]
    if eb.get(str(EB.ARISE)) != sha(EB.ARISE) or eb.get(str(GENERATOR)) != sha(GENERATOR):
        raise SystemExit("H6 refused: ARISE or the generator differ from the E-b freeze receipt")
    rec = dict(stage="H6 areas", approval=approval, seed_base=SEED, frozen=time.strftime("%Y-%m-%d %H:%M:%S"),
               sha256={str(p): sha(p) for p in inputs()})
    with open(out / RECEIPT_NAME, "x") as f:            # exclusive: never overwrite a receipt
        f.write(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


def verify_receipt(out=OUT):
    rec = json.loads((out / RECEIPT_NAME).read_text())
    if set(rec["sha256"]) != {str(p) for p in inputs()}:
        raise SystemExit("H6 refused: the receipt does not list exactly the inputs of the code")
    if rec.get("seed_base") != SEED:
        raise SystemExit("H6 refused: seed base differs from the receipt")
    for p, h in rec["sha256"].items():
        if sha(p) != h:
            raise SystemExit(f"H6 refused: {p} differs from the freeze receipt")
    if (out / "RUN_STARTED").exists():
        raise SystemExit("H6 refused: a run was already started (one run only)")
    if sha(GENERATOR) != GENERATOR_SHA:
        raise SystemExit("H6 refused: E-b generator differs from its freeze receipt")


# ----------------------------------------------------------------------------- selftest, timing

def selftest():
    # CR of a day: the start of CR 2097 (2010-05-19 21:18 UT) -> 19 May is CR 2096 at noon, 20 May is CR 2097
    d = pd.Series(pd.to_datetime(["2010-05-19", "2010-05-20"]))
    assert list(cr_of_day(d)) == [2096, 2097], cr_of_day(d)
    # SG on a quadratic in CR is exact
    c0 = savgol_coeffs(W, 2, use="dot")
    c1 = savgol_coeffs(W, 2, deriv=1, delta=27.2753, use="dot")
    k = np.arange(7) - 3.0
    t = 2 + 0.3 * k + 0.05 * k ** 2
    assert abs(c0 @ t - 2) < 1e-12 and abs(c1 @ t - 0.3 / 27.2753) < 1e-12
    # synthetic area file: gaps and the end-of-file rule
    tmp = Path("/tmp/h6_selftest_area.txt")
    days = pd.date_range("2008-01-01", "2009-12-31")
    rng = np.random.default_rng(1)
    n = rng.uniform(0, 500, len(days))
    s = rng.uniform(0, 500, len(days))
    n[100:110] = -1        # 10 missing days in one CR at the North -> gap (< 80 %)
    lines = [" YYYY MM DD  Total  North  South"] + [f" {x.year} {x.month:2d} {x.day:2d} {a + b:6.1f} {a:6.1f} {b:6.1f}"
                                                   if a >= 0 else f" {x.year} {x.month:2d} {x.day:2d}   -1.0   -1.0 {b:6.1f}"
                                                   for x, a, b in zip(days, n, s)]
    tmp.write_text("\n".join(lines) + "\n")
    global AREAS_SHA, END_DATE
    keep = AREAS_SHA, END_DATE
    AREAS_SHA, END_DATE = sha(tmp), pd.Timestamp("2010-01-01")
    try:
        fr, last = area_by_cr(tmp)
    finally:
        AREAS_SHA, END_DATE = keep
    gap_cr = int(cr_of_day(pd.Series([days[105]]))[0])
    g = fr.set_index(["cr", "hemisphere"])
    assert g.loc[(gap_cr, "N"), "status"] == "gap" and g.loc[(gap_cr, "S"), "status"] == "ok"
    assert cr_start(last + 1) <= pd.Timestamp("2010-01-01") < cr_start(last + 2)
    first = int(fr.cr.min())
    # first CR of the synthetic file is cut at the start: its n_days counts the full CR, so it is a gap
    assert (fr[fr.cr == first].status == "gap").all()
    # efficiency sign: positive D with sigma = +1 (cycle 24) gives positive e; -1 for cycle 23
    import eq8_arise_efficiency_e1 as E1
    e = E1.efficiency(pd.Series([1.0, -1.0]), pd.Series([0.01, 0.01]), pd.Series([1e22, 1e22]), E1.R_ARISE)
    assert e.iloc[0] > 0 > e.iloc[1]
    # robust gain: minimum over the total and the single-block omissions
    oob = {"A": {0: 1.0, 1: 3.0}, "B": {0: 2.0, 1: 3.0}}
    assert abs(robust_gain(oob, "A", "B") - 0.0) < 1e-12
    # model recovery on a synthetic level: M1 truth with large amplitude is detected by G1 > 0
    n = 600
    rng = np.random.default_rng(2)
    cr = np.sort(rng.integers(1910, 2090, n))
    rows = pd.DataFrame({"CR": cr, "hemisphere": rng.choice(["N", "S"], n), "lat": rng.uniform(5, 35, n),
                         "phi": rng.lognormal(50, 0.5, n), "cycle": np.where(cr < 2078, 23, 24), "X": cr + 0.5})
    lv = EB.LevelE("R1", rows)
    T = 1 + 2 * np.sin((cr - 1910) / 60.0) ** 2
    P = pd.DataFrame({"T0": T, f"R{W}": np.gradient(T) / 27.2753})
    y_true = 10 * np.ones(n)
    y = y_true / (1 + 3.0 * (T / E.T_SCALE) ** 2) + rng.normal(0, 0.5, n)
    res = procedure(y, lv, P, dict(T_med=float(np.median(T)), q1=0.001, q3=0.003))
    assert res["G1"] > 0 and res["a_M1"] > 1, res
    y0 = y_true + rng.normal(0, 0.5, n)
    res0 = procedure(y0, lv, P, dict(T_med=float(np.median(T)), q1=0.001, q3=0.003))
    assert res0["G1"] < 0.01, res0["G1"]
    # verdict logic
    rec = {"G1": dict(threshold=0.01, calibrated=True, power={"1.0": dict(adequate=True), "2.0": dict(adequate=False)})}
    assert verdict("G1", 0.02, rec, [1.0]) == "M1 migliora su M0"
    assert verdict("G1", 0.005, rec, [1.0]) == "miglioramento di M1 su M0 non rilevato"
    assert verdict("G1", 0.005, rec, [1.0, 2.0]).endswith("non decidibile per potenza")
    assert verdict("G1", 0.005, rec, []).endswith("non decidibile per potenza")
    rec["G1"]["calibrated"] = False
    assert verdict("G1", 0.5, rec, [1.0]) == "non calibrato"
    # seeds: dry and official ranges disjoint
    assert seed_of("cal", 0, True) != seed_of("cal", 0) and seed_of("ver", 999) == 37_741_999
    print("selftest ok")


def timing():
    setup()
    t = time.time()
    res = one_replicate(("cal", 0, True))
    print(f"one calibration replicate: {time.time() - t:.1f} s, {len(res)} procedures")
    print({k: (len(v.rows) if hasattr(v, "rows") else None) for k, v in S["lv"].items()})
    print("counts", S["counts"], "last CR", S["last"], "refs", S["refs"], "taus", S["taus"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "predictors", "timing", "freeze", "run"])
    ap.add_argument("--approval")
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--out")
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "predictors":
        frame, series, last = area_series()
        print("last complete CR", last, "rows", len(frame), "gaps", int((frame.status != "ok").sum()))
        print(frame.groupby("hemisphere").T.describe())
    elif a.cmd == "timing":
        timing()
    elif a.cmd == "freeze":
        if not a.approval:
            raise SystemExit("--approval required")
        freeze(a.approval)
    elif a.cmd == "run":
        if a.dry_synthetic:
            out = Path(a.out or "/tmp/H6_AREAS_DRY")
            if str(out.resolve()).startswith(str(Path("results").resolve())):
                raise SystemExit("dry run must write outside results/")
            run(a.procs, out, dry=True, limit=a.limit)
        else:
            run(a.procs, OUT)


if __name__ == "__main__":
    main()
