"""Programme L, L2 campaign (DRAFT of step L-3, pre-freeze): synthetic calibration of the local dynamic quenching test.

Implements docs/PROTOCOL_LOCAL_DQ_L2_DRAFT.md section 7 (rev. 3) on top of the synthetic machinery of scripts/local_dq_l14.py
(numba pixel path, L1 model fit). Pillar: quenching HMI. Answers the note's eq. (1)-(2), the two forms of eq. (8) at the scale
of a single region and prediction 3 of section 11; tau_loc is the regional scale, distinct from the hemispheric tau.

Blindness: reads only the L2-admitted inputs through local_dq_l14.Access (L0 predictor products, hourly metadata keywords, the
aggregate R1 level column). No observed response of the L sample is read here (L4 is a separate, closed branch).

Stages:
  tasks    one task = (scenario, phase, replicate block); every task writes its outputs atomically and a DONE marker last,
           so a run can be stopped and resumed at any point (scenario and replicate granularity);
  summary  threshold S*, interval levels alpha', ellipse threshold, verification counts, recoveries (Wilson), tau_loc table
           and the outcome of each contrast (L2 sections 3, 4, 7).
Seeds: key [band, scenario code, phase, replicate, version, stream, HARPNUM] with stream codes LEVELS/GEOM_ERR/PERT/BOOT and
HARPNUM = 0 for replicate-level draws (L2 section 7.8). Campaign band 962 000 000-962 098 999; benchmark/pilot 962 099 000+.

    .venv/bin/python scripts/local_dq_l14_campaign.py --bench --out /tmp/claude-1004/l2_bench --workers 8
    .venv/bin/python scripts/local_dq_l14_campaign.py --run --out results/LOCAL_DQ_L1L4 --workers 8      (after the freeze)
    .venv/bin/python scripts/local_dq_l14_campaign.py --summary --out results/LOCAL_DQ_L1L4
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import pickle  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local_dq_l14 as S  # noqa: E402

SEED_BAND = 962_000_000
SEED_BENCH = 962_099_000
STREAM = dict(LEVELS=1, GEOM_ERR=2, PERT=3, BOOT=4)
N_BOOT = 1000
ALPHA_GRID = (0.05, 0.04, 0.03, 0.02, 0.01, 0.005)
TAU_GRID_D = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
N_CAL_GEOM, N_CAL_PERT, N_VER = 200, 5, 1000
N_STAT = 1000
STAT_BLOCK = 10                       # statistical-null replicates per task
SUPPORT_MIN_HARPS, LON_BAND_DEG, LON_BAND_START, DLON_MAX = 10, 20.0, -50.0, 30.0

# ------------------------------------------------------------------ scenarios (L2 section 7.1, Q3 order)
STAT_SCEN = []
_c = 1
for a_kind in ("a0", "a20"):
    for sig in (4.0, 10.0):
        for corr in ("iid", "ar1"):
            STAT_SCEN.append(dict(name=f"stat_{a_kind}_s{int(sig)}_{corr}", code=_c, kind="stat", a_kind=a_kind, sigma_mm=sig,
                                  corr=corr))
            _c += 1
GEOM_SCEN = [
    dict(name="geom_half_sd10", code=11, kind="geom", scen=dict(law="half", tilt_sd=10.0)),
    dict(name="geom_nominal_sd15", code=12, kind="geom", scen=dict(law="nominal", tilt_sd=15.0)),
    dict(name="geom_nominal_sd10", code=13, kind="geom", scen=dict(law="nominal", tilt_sd=10.0), both_scales=True,
         alt_code=14, injections=True),
    dict(name="geom_nominal_sd10_londouble", code=15, kind="geom", scen=dict(law="nominal", tilt_sd=10.0, lon_double=True)),
    dict(name="geom_double_sd10", code=16, kind="geom", scen=dict(law="double", tilt_sd=10.0)),
    dict(name="geom_nominal_sd5", code=17, kind="geom", scen=dict(law="nominal", tilt_sd=5.0)),
    dict(name="geom_constant_sd10", code=18, kind="geom", scen=dict(law="constant", tilt_sd=10.0)),
]
ORDER = STAT_SCEN + GEOM_SCEN
# null scenarios entering S*, alpha' and the ellipse threshold: 8 statistical + 7 geometric + nominal at the alternative scale
NULLS = [s["name"] for s in STAT_SCEN] + [g["name"] for g in GEOM_SCEN] + ["geom_nominal_sd10_alt"]


def key(band, code, phase, rep, version, stream, harp=0):
    return [int(band), int(code), int(phase), int(rep), int(version), int(stream), int(harp)]


# ------------------------------------------------------------------ worker state
_W = {}


def _init(design_path, band, cfg):
    with open(design_path, "rb") as f:
        _W["D"] = pickle.load(f)
    _W["seqs"] = S.seq_list(_W["D"])
    _W["B"] = S.fast_boundary()
    _W["band"] = band
    _W["cfg"] = cfg
    S.CONFIG["perturbation"].update(cfg.get("perturbation", {}))
    S.USE_FAST_FIT = True
    D = _W["D"]
    ep, M = D["ep"], D["maps"]
    _W["lon_ep"] = M.LON.to_numpy(float)[ep["i"]]
    _W["t_ep"] = M.t_h.to_numpy(float)[ep["i"]] / 24.0
    _W["lat_seq"] = {q["harp"]: float(np.median(q["lat"])) for q in _W["seqs"]}


# ------------------------------------------------------------------ support (L2 section 1)
def support(X, refs, group=None):
    """Within the T_ref band (|ln T/T_ref| <= 0.10), per compared group: HARPs with a same-branch pair reaching <= v25 and
    >= v75 of |Tdot|, both epochs in LON bands (20 deg from -50) represented by every group, |dLON| <= 30 deg. Returns the
    per-group counts and ok (every group >= 10)."""
    s = X["sel"]
    T, td, lon = X["T"], np.abs(X["Tdot"]), X["x"] * S.LON_SCALE
    inb = s & np.isfinite(T) & (T > 0) & (np.abs(np.log(np.where(T > 0, T, 1.0) / refs["T_ref"])) <= 0.10) & np.isfinite(td)
    band = np.floor((lon - LON_BAND_START) / LON_BAND_DEG).astype(int)
    grp = np.zeros(len(s), int) if group is None else np.asarray(group, int)
    gids = np.unique(grp)
    common = None
    for gg in gids:
        bset = set(band[inb & (grp == gg)].tolist())
        common = bset if common is None else common & bset
    common = common or set()
    okb = inb & np.isin(band, sorted(common))
    counts = {}
    df = pd.DataFrame(dict(h=X["harp"], br=X["branch"], g=grp, lo=okb & (td <= refs["v25"]), hi=okb & (td >= refs["v75"]),
                           lon=lon))
    for gg in gids:
        good = set()                                   # distinct HARPs (a HARP qualifying in both branches counts once)
        for (h, _), q in df[(df.g == gg) & (df.lo | df.hi)].groupby(["h", "br"]):
            lo_l, hi_l = q.lon[q.lo].to_numpy(), q.lon[q.hi].to_numpy()
            if lo_l.size and hi_l.size and np.min(np.abs(lo_l[:, None] - hi_l[None, :])) <= DLON_MAX:
                good.add(int(h))
        counts[int(gg)] = len(good)
    losses = {int(gg): int(len(np.unique(X["harp"][s & (grp == gg)])) - counts[int(gg)]) for gg in gids}
    return dict(counts=counts, harps_without_pair=losses, common_lon_bands=sorted(int(b) for b in common),
                ok=bool(all(v >= SUPPORT_MIN_HARPS for v in counts.values()) and len(counts) > 0))


# ------------------------------------------------------------------ analysis of one replicate-version (L2 section 7.4)
def _fitdata(X, y, bcode=None, nb=1, refs=None):
    s = X["sel"]
    return S.FitData(y[s], X["T"][s], X["Tdot"][s], X["x"][s], X["b0"][s], X["key"][s], X["harp"][s],
                     bcode=None if bcode is None else np.asarray(bcode)[s], nb=nb, refs=refs)


def _quantiles(v, nboot):
    """Equal-tailed bootstrap quantiles (linear interpolation) at every alpha' of the grid; unavailable (None) when fewer than
    95 % of the resamples are finite."""
    v = np.asarray(v, float)
    f = v[np.isfinite(v)]
    if f.size < 0.95 * nboot:
        return None
    return {f"{al}": [float(np.quantile(f, al / 2)), float(np.quantile(f, 1 - al / 2))] for al in ALPHA_GRID}


def _boot_weights(rng, nh, nboot):
    return np.stack([np.bincount(rng.integers(0, nh, nh), minlength=nh).astype(float) for _ in range(nboot)])


def _boot_fit(D, W, th0):
    """Refit M2 of model D on every resample (rows of W: integer HARP weights); returns theta per resample (NaN if failed)."""
    out = np.full((W.shape[0], len(th0)), np.nan)
    for r in range(W.shape[0]):
        f = S._fit(D, np.ones(len(th0), bool), th0, W[r][D.harp])
        if f["converged"] and np.all(np.isfinite(f["theta"])):        # failed fits excluded (CODICE_L3_R1)
            out[r] = f["theta"]
    return out


def _mahal2(center, cov, truth):
    if center is None or cov is None or not np.all(np.isfinite(cov)) or np.linalg.det(cov) <= 0:
        return np.inf
    d = np.asarray(truth, float) - np.asarray(center, float)
    return float(d @ np.linalg.solve(cov, d))


def supports(X, refs):
    """Support of the three contrasts for one selection (computed once per replicate-version, reused by the injections)."""
    return dict(P=support(X, refs)["ok"], NS=support(X, refs, group=X["hemi"])["ok"],
                BR=support(X, refs, group=X["branch"])["ok"])


def analyse(X, y, refs, W, families=("P", "NS", "BR"), truth_ab=(0.0, 0.0), boot=True, sup=None):
    """Fits (M1/M2 primary; N-S and branch two-group M2), HARP bootstrap with the shared weights W, quantiles per family,
    bootstrap covariance of (a, b) and squared Mahalanobis distance of the true (a, b). Fit errors, estimates at the bound
    and missing support are recorded."""
    out = dict(n=int(X["sel"].sum()))
    sup = supports(X, refs) if sup is None else sup
    if "P" in families:
        D = _fitdata(X, y, refs=refs)
        if D.nh < 2:
            return dict(out, error="too_few_harps")
        r = S.fit_m1_m2(D)
        out["P"] = dict(stat=r["stat"], a=r["a"], b=r["b"][0], delta=r["delta"][0], conv=r["conv"], at_bound=r["at_bound"],
                        support=sup["P"])
        if boot:
            th0 = np.r_[r["a"], r["b"], r["c"]]
            TB = _boot_fit(D, W[:, :D.nh], th0)
            dB = S.delta_ref(TB[:, 0], TB[:, 1], refs)
            out["P"]["q"] = _quantiles(dB, W.shape[0])
            ok = np.all(np.isfinite(TB[:, :2]), axis=1)
            if ok.sum() >= 0.95 * W.shape[0] and r["conv"] and not r["at_bound"] and sup["P"]:   # same rule as _avail
                cov = np.cov(TB[ok, :2].T)
                out["P"]["cov_ab"] = cov.tolist()
                out["P"]["d2_true"] = _mahal2((r["a"], r["b"][0]), cov, truth_ab)
            else:
                out["P"]["cov_ab"], out["P"]["d2_true"] = None, np.inf
    for fam, code in (("NS", X["hemi"]), ("BR", X["branch"])):
        if fam not in families:
            continue
        D = _fitdata(X, y, bcode=code, nb=2, refs=refs)
        r = S.fit_m1_m2(D)
        o = dict(delta=r["delta"], diff=r["delta"][0] - r["delta"][1], conv=r["conv"], at_bound=r["at_bound"],
                 support=sup[fam])
        if boot:
            th0 = np.r_[r["a"], r["b"], r["c"]]
            TB = _boot_fit(D, W[:, :D.nh], th0)
            o["q"] = _quantiles(S.delta_ref(TB[:, 0], TB[:, 1], refs) - S.delta_ref(TB[:, 0], TB[:, 2], refs), W.shape[0])
        out[fam] = o
    return out


# ------------------------------------------------------------------ statistical nulls (L2 section 7.3)
def stat_epochs(D):
    """L0 primary epochs with L0 predictors and the L0 selection as it is (L2 section 7.3, CODICE_L3_R1): no response filter and
    no two-epoch rule (the 136 epochs of single-epoch HARP-branches stay; their profiled level absorbs them exactly)."""
    ep, M = D["ep"], D["maps"]
    T = M.T_value_G.to_numpy(float)[ep["i"]]
    key_ = ep["harp"] * 2 + ep["branch"]
    sel = np.isfinite(T) & (T > 0) & np.isfinite(ep["tdot_l0"])
    b0 = M.CRLT_OBS.to_numpy(float)[ep["i"]] if "CRLT_OBS" in M else np.zeros(len(T))
    return dict(sel=sel, T=T, Tdot=ep["tdot_l0"].astype(float), x=_W["lon_ep"] / S.LON_SCALE, b0=b0, key=key_, harp=ep["harp"],
                branch=ep["branch"], hemi=ep["hemi"])


def stat_errors(rng, harp, t_d, sigma, corr):
    """Gaussian errors, independent across HARPs; AR(1) stationary within a HARP at the actual times (corr exp(-|dt|/2 d))."""
    eps = np.empty(len(harp))
    if corr == "iid":
        return rng.normal(0, sigma, len(harp))
    order = np.lexsort((t_d, harp))
    h_s, t_s = harp[order], t_d[order]
    z = rng.normal(0, sigma, len(harp))
    e = np.empty(len(harp))
    for k in range(len(order)):
        if k == 0 or h_s[k] != h_s[k - 1]:
            e[k] = z[k]
        else:
            r = np.exp(-abs(t_s[k] - t_s[k - 1]) / 2.0)
            e[k] = r * e[k - 1] + np.sqrt(1 - r * r) * z[k]
    eps[order] = e
    return eps


def task_stat(task):
    sc, phase, r0, r1 = task["scen"], task["phase"], task["r0"], task["r1"]
    D, band, cfg = _W["D"], _W["band"], _W["cfg"]
    X = stat_epochs(D)
    refs = D["refs"]
    a = 0.0 if sc["a_kind"] == "a0" else S.a_static20(refs)
    rows = []
    for rep in range(r0, r1):
        lv = S.assign_levels(np.random.default_rng(key(band, sc["code"], phase, rep, 0, STREAM["LEVELS"])), _W["seqs"],
                             D["mu_pool"], cfg["rho"])
        mu = np.array([lv[int(h)] for h in X["harp"]])
        eps = stat_errors(np.random.default_rng(key(band, sc["code"], phase, rep, 0, STREAM["GEOM_ERR"])), X["harp"], _W["t_ep"],
                          sc["sigma_mm"], sc["corr"])
        y = mu / (1 + a * (X["T"] / S.T_SCALE) ** 2) + eps
        nh = len(np.unique(X["harp"][X["sel"]]))
        W = _boot_weights(np.random.default_rng(key(band, sc["code"], phase, rep, 0, STREAM["BOOT"])), nh, cfg["n_boot"])
        res = analyse(X, y, refs, W, truth_ab=(a, 0.0))
        mus = np.array([lv[h] for h in np.unique(X["harp"][X["sel"]])])
        n_h = pd.Series(X["sel"].astype(int)).groupby(X["harp"]).sum()
        info = n_h.reindex(np.unique(X["harp"][X["sel"]])).to_numpy() * mus ** 2
        terc = np.quantile(np.abs(mus), [1 / 3, 2 / 3])
        tb = np.digitize(np.abs(mus), terc)
        res["info_share_by_abs_mu_tertile"] = [float(info[tb == k].sum() / info.sum()) for k in range(3)]
        rows.append(dict(scenario=sc["name"], phase=phase, rep=rep, version=0, **res))
    return rows


# ------------------------------------------------------------------ geometric nulls (L2 sections 2, 7.1-7.2)
def measure_geometry(sc, phase, g, n_pert, scales, measure_clean):
    """All sequences of geometry g: clean normalisation (and clean BL measurement if requested), n_pert perturbations per scale.
    Returns meas[field][version, map] with version 0 = clean and 1.. = perturbed (scale-major), plus per-HARP level and truth."""
    D, band, cfg, seqs = _W["D"], _W["band"], _W["cfg"], _W["seqs"]
    nm = len(D["maps"])
    cols = [c for c in scales for _ in range(n_pert)]
    nv = 1 + len(cols)
    meas = {k: np.full((nv, nm), np.nan) for k in S.FIELDS}
    truth = np.full(nm, np.nan)
    lv = S.assign_levels(np.random.default_rng(key(band, sc["code"], phase, g, 0, STREAM["LEVELS"])), seqs, D["mu_pool"], cfg["rho"])
    tm = {}
    for q in seqs:
        h = q["harp"]
        rg = np.random.default_rng(key(band, sc["code"], phase, g, 0, STREAM["GEOM_ERR"], h))
        prs = [np.random.default_rng(key(band, sc["code"] if si == 0 else sc["alt_code"], phase, g, 1 + p, STREAM["PERT"], h))
               for si, _ in enumerate(scales) for p in range(n_pert)]
        r = S.run_sequence_nb(q, {**sc["scen"], "force_mu": lv[h]}, rg, prs, D["mu_pool"], _W["B"], "compact",
                              measure_clean=measure_clean, sigma_cols=cols, timers=tm)
        for k in S.FIELDS:
            meas[k][:, q["idx"]] = r[k]
        truth[q["idx"]] = r["truth_e"]
    return meas, truth, lv, cols, tm


def realised_levels(meas, X0):
    """PILOTA_R1 P2: signed mean of the clean re-measured e over the clean valid primary epochs of each HARP-branch."""
    ok = S.response_ok({k: meas[k][0][_W["D"]["ep"]["i"]] for k in S.FIELDS})
    e0 = meas["e"][0][_W["D"]["ep"]["i"]]
    df = pd.DataFrame(dict(k=X0["key"], e=np.where(ok, e0, np.nan)))
    return df.groupby("k").e.mean()      # NaN where no clean valid epoch: no increment (frequency reported)


def injections(X, Xc, mu_real, refs, W, a20, sup):
    """L2 sections 7.2, 7.6, 7.7 on one verification replicate-version of the nominal geometry (G = 1, q_null = 1 for the
    geometric base). Perturbed predictors and selection are reused; the increment uses the clean T and Tdot."""
    mu = mu_real.reindex(X["key"]).to_numpy()
    has = np.isfinite(mu)
    mu0 = np.where(has, mu, 0.0)
    Tc, Tdc = Xc["T"], Xc["Tdot"]
    out = dict(no_level_frac=float(np.mean(~has[X["sel"]])))

    def y_of(a, b_by):
        return X["e"] + mu0 * (S.q_of(a, b_by, Tc, Tdc) - 1.0)

    def b_group(a, d1, d2, code):
        b1, b2 = S.b_for_delta(a, refs, d1 / 100.0), S.b_for_delta(a, refs, d2 / 100.0)
        return np.where(np.asarray(code) == 0, b1, b2)

    def feasible(*bs):                                  # an unreachable target leaves its outcome closed (L2 section 7.6)
        return all(np.isfinite(b) and b >= 0 for b in bs)
    for name, a in (("P20_a0", 0.0), ("P20_a20", a20)):
        b = S.b_for_delta(a, refs, 0.20)
        out[name] = analyse(X, y_of(a, b), refs, W, families=("P",), boot=False, sup=sup) if feasible(b) else dict(infeasible=True)
    for name, d1, d2 in (("NS_20_0", 20, 0), ("NS_0_20", 0, 20), ("NS_20_20", 20, 20)):
        ok = feasible(S.b_for_delta(0.0, refs, d1 / 100), S.b_for_delta(0.0, refs, d2 / 100))
        out[name] = analyse(X, y_of(0.0, b_group(0.0, d1, d2, X["hemi"])), refs, W, families=("NS",), sup=sup) if ok \
            else dict(infeasible=True)
    for name, d1, d2 in (("BR_10_0", 10, 0), ("BR_0_10", 0, 10), ("BR_10_10", 10, 10)):
        ok = feasible(S.b_for_delta(0.0, refs, d1 / 100), S.b_for_delta(0.0, refs, d2 / 100))
        out[name] = analyse(X, y_of(0.0, b_group(0.0, d1, d2, X["branch"])), refs, W, families=("BR",), sup=sup) if ok \
            else dict(infeasible=True)
    for tau in TAU_GRID_D:
        b = a20 * tau ** 2
        out[f"TAU_a20_{tau}"] = analyse(X, y_of(a20, b), refs, W, families=("P",), truth_ab=(a20, b), sup=sup)
        out[f"TAU_a20_{tau}"]["b_true"], out[f"TAU_a20_{tau}"]["delta_true"] = b, float(S.delta_ref(a20, b, refs))
        out[f"TAU_a0_{tau}"] = analyse(X, y_of(0.0, b), refs, W, families=("P",), boot=False, sup=sup)
        out[f"TAU_a0_{tau}"]["b_true"], out[f"TAU_a0_{tau}"]["delta_true"] = b, float(S.delta_ref(0.0, b, refs))
    return out


def task_geom(task):
    sc, phase, g = task["scen"], task["phase"], task["g"]
    D, band, cfg = _W["D"], _W["band"], _W["cfg"]
    t0 = time.perf_counter()
    n_pert = N_CAL_PERT if phase == 0 else 1
    scales = ["sig", "sig_alt"] if sc.get("both_scales") else ["sig"]
    inj = bool(sc.get("injections")) and phase == 1
    meas, truth, lv, cols, tm = measure_geometry(sc, phase, g, n_pert, scales, measure_clean=inj or task.get("clean_diag", False))
    t_pix = time.perf_counter() - t0
    refs = D["refs"]
    X0 = S.epochs_from(meas, D, 0)
    mu_real = realised_levels(meas, X0) if inj else None
    rows = []
    for v in range(1, 1 + len(cols)):
        X = S.epochs_from(meas, D, v)
        nh = len(np.unique(X["harp"][X["sel"]]))
        W = _boot_weights(np.random.default_rng(key(band, sc["code"], phase, g, v, STREAM["BOOT"])), max(nh, 1), cfg["n_boot"])
        name = sc["name"] + ("_alt" if cols[v - 1] == "sig_alt" else "")
        sup = supports(X, refs)
        res = analyse(X, X["e"], refs, W, truth_ab=(0.0, 0.0), sup=sup)
        res["support_counts"] = {f: support(X, refs, group=gc)["counts"] for f, gc in (("P", None), ("NS", X["hemi"]),
                                                                                      ("BR", X["branch"]))}
        dl = np.log(meas["T"][v]) - np.log(meas["T"][0])
        sig = D["maps"]["sigma_ln_T" if cols[v - 1] == "sig" else "sigma_ln_alt_T"].to_numpy(float)
        res["sd_z"] = float(np.nanstd(dl / sig))
        if inj:
            res["inj"] = injections(X, X0, mu_real, refs, W, S.a_static20(refs), sup)
        rows.append(dict(scenario=name, phase=phase, rep=g, version=v, **res))
    rows[0]["timing"] = dict(pixels_s=t_pix, total_s=time.perf_counter() - t0, n_versions=len(cols))
    # per map (L2 section 2 / 7.1): synthetic dipole before the thresholds and the re-measured value of every version
    arrays = dict(truth_e=truth.astype(np.float32), e=meas["e"].astype(np.float32), T=meas["T"].astype(np.float32),
                  response_ok=np.stack([S.response_ok({k: meas[k][v] for k in S.FIELDS}) for v in range(meas["e"].shape[0])]),
                  version_scale=np.array(["clean"] + cols), level_by_harp=np.array([[h, m] for h, m in lv.items()], float))
    return rows, arrays


# ------------------------------------------------------------------ task driver with atomic outputs and resume
def task_dir(out, t):
    if t["scen"]["kind"] == "stat":
        return Path(out) / "tasks" / t["scen"]["name"] / f"ph{t['phase']}" / f"r{t['r0']:04d}"
    return Path(out) / "tasks" / t["scen"]["name"] / f"ph{t['phase']}" / f"g{t['g']:04d}"


def run_task(t):
    d = task_dir(t["out"], t)
    if (d / "DONE").exists():
        return dict(dir=str(d), skipped=True)
    if t.get("deadline") and time.time() > t["deadline"]:
        return dict(dir=str(d), skipped="wall_cap_reached")        # cap decided by Gianluca (D-L2-1): no new task
    t0 = time.perf_counter()
    rows, arrays = (task_stat(t), None) if t["scen"]["kind"] == "stat" else task_geom(t)
    tmp = d.parent / (d.name + f".tmp{os.getpid()}")
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    (tmp / "rows.json").write_text(json.dumps(rows, default=float))
    if arrays is not None:
        np.savez_compressed(tmp / "maps.npz", **arrays)
    (tmp / "DONE").write_text(json.dumps(dict(wall_s=time.perf_counter() - t0, pid=os.getpid(), host=os.uname()[1])))
    if d.exists():
        shutil.rmtree(d)
    os.replace(tmp, d)
    return dict(dir=str(d), skipped=False, wall_s=time.perf_counter() - t0)


def build_tasks(out, scen_names=None, phases=(0, 1), limits=None):
    tasks = []
    for sc in ORDER:
        if scen_names and sc["name"] not in scen_names:
            continue
        for ph in phases:
            if sc["kind"] == "stat":
                n = (limits or {}).get("stat", N_STAT)
                for r0 in range(0, n, STAT_BLOCK):
                    tasks.append(dict(out=str(out), scen=sc, phase=ph, r0=r0, r1=min(r0 + STAT_BLOCK, n)))
            else:
                n = (limits or {}).get(f"geom{ph}", N_CAL_GEOM if ph == 0 else N_VER)
                tasks.extend(dict(out=str(out), scen=sc, phase=ph, g=g) for g in range(n))
    return tasks


FREEZE_RECEIPTS = (S.ROOT / "docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json", S.ROOT / "docs/LOCAL_DQ_L14_CODE_FREEZE.json")
REQUIRED_L2_FILES = ("docs/PROTOCOL_LOCAL_DQ_L1.md", "docs/PROTOCOL_LOCAL_DQ_L2.md", "scripts/local_dq_l14.py",
                     "scripts/local_dq_l14_kernels.py", "scripts/local_dq_l14_campaign.py", "scripts/local_dq_l0.py",
                     "python/sharpbl/measure.py", "python/sharpbl/geometry.py", "python/sharpbl/cycle.py",
                     "python/sharpbl/cycle_boundary.py", "results/P1/CYCLE_BOUNDARY_FITS.csv", "results/LOCAL_DQ_L1L4/design.pkl",
                     "results/LOCAL_DQ_L1L4/ACCESS.json")


CAP_DECISION = S.ROOT / "docs/LOCAL_DQ_L2_CAP_DECISION.json"   # written only from Gianluca's answer to D-L2-1


def _num(x, integer=False):
    """Finite real (or integer) number representable as a float, booleans excluded (FREEZE_R6: huge JSON integers are an
    error, not an exception)."""
    import math
    if isinstance(x, bool) or not isinstance(x, (int, float)) or (integer and not isinstance(x, int)):
        return False
    try:
        return math.isfinite(float(x))
    except OverflowError:
        return False


CAP_MAX_HOURS = 24.0 * 366              # a cap beyond one year is not a plausible decision: validation error


def _load_obj(path, probs):
    """JSON file whose root must be an object; otherwise a validation error and None."""
    try:
        rec = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        probs.append(f"{path.name}: unreadable JSON ({type(exc).__name__})")
        return None
    if not isinstance(rec, dict):
        probs.append(f"{path.name}: root must be a JSON object, found {type(rec).__name__}")
        return None
    return rec


def freeze_gate():
    """Campaign gate (L2 section 7.9; CODICE_L3_R2, FREEZE_R1-R5). Every receipt is validated field by field (types included)
    before use: both receipts exist with a JSON object as root; 'files' maps relative paths (str) to SHA-256 (str) and every file
    matches; the mandatory fingerprints and the L2 seed addendum are present; 'campaign' holds the agreed values (n_boot 1000,
    rho of the code, workers 8, design path); 'versions' holds exactly the six installed versions; the wall cap decided by
    Gianluca (D-L2-1) is a finite number > 0 (booleans excluded) with its source. Returns (cap_hours, problems)."""
    probs, cap = [], None
    recs = []
    for rp in FREEZE_RECEIPTS:
        if not rp.exists():
            probs.append(f"missing {rp.name}")
            recs.append(None)
            continue
        rec = _load_obj(rp, probs)
        recs.append(rec)
        if rec is None:
            continue
        files = rec.get("files")
        if not isinstance(files, dict) or not files or not all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
            probs.append(f"{rp.name}: files must be a non-empty JSON object of path -> SHA-256 strings")
            rec["files"] = {}
            continue
        for rel, h in files.items():
            if not (S.ROOT / rel).is_file() or S.sha(S.ROOT / rel) != h:
                probs.append(f"changed or missing: {rel}")
    code = recs[1] if len(recs) > 1 else None
    if code is not None:
        listed = set(code.get("files", {})) | set((recs[0] or {}).get("files", {}) if isinstance((recs[0] or {}).get("files"), dict) else {})
        camp = code.get("campaign")
        if not isinstance(camp, dict):
            probs.append(f"campaign must be a JSON object, found {type(camp).__name__}")
            camp = {}
        agreed = dict(n_boot=N_BOOT, rho=S.JOY["rho"], workers=8, design="results/LOCAL_DQ_L1L4/design.pkl")
        if "perturbation" in camp and camp["perturbation"] != {}:          # FREEZE_R6: only the frozen code constants
            probs.append(f"campaign.perturbation = {camp['perturbation']!r}: only absent or {{}} is admitted")
        unknown = sorted(set(camp) - set(agreed) - {"perturbation"})
        if unknown:
            probs.append(f"unknown campaign keys: {unknown}")
        for k, v in agreed.items():
            x = camp.get(k)
            ok_type = isinstance(x, str) if k == "design" else _num(x, integer=k in ("n_boot", "workers"))
            if not ok_type or x != v:
                probs.append(f"campaign.{k} = {x!r}, agreed {v!r}")
        absent = sorted((set(REQUIRED_L2_FILES) | {agreed["design"]}) - listed)
        if absent:
            probs.append(f"mandatory fingerprints absent: {absent}")
        if not any("LOCAL_DQ_L2" in f and "SEED_REGISTRY_ADDENDUM" in f for f in listed):
            probs.append("seed addendum of L2 not fingerprinted")
        import numba
        import scipy
        now = dict(numpy=np.__version__, scipy=scipy.__version__, numba=numba.__version__,
                   llvmlite=__import__("llvmlite").__version__, pandas=pd.__version__, python=sys.version.split()[0])
        got = code.get("versions")
        if not isinstance(got, dict):
            probs.append(f"versions must be a JSON object, found {type(got).__name__}")
            got = {}
        probs += [f"version {k} missing in the code receipt" for k in now if k not in got]
        probs += [f"unknown version key {k!r} in the code receipt" for k in got if k not in now]
        probs += [f"version {k}: installed {now[k]}, receipt {got[k]!r}" for k in now if k in got and got[k] != now[k]]
    if CAP_DECISION.exists():
        dec = _load_obj(CAP_DECISION, probs)
        if dec is not None and dec.get("decided_by") == "Gianluca" and isinstance(dec.get("source"), str) and dec["source"]:
            c = dec.get("wall_cap_hours")
            cap = float(c) if _num(c) and 0 < float(c) <= CAP_MAX_HOURS and np.isfinite(3600.0 * float(c)) else None
    if cap is None:
        probs.append("wall cap (D-L2-1) not decided by Gianluca as a number of hours in (0, 8784] (docs/LOCAL_DQ_L2_CAP_DECISION.json)")
    return cap, probs


def run(out, workers, band, cfg, scen_names=None, phases=(0, 1), limits=None, design=None, cap_hours=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    dp = Path(design) if design else out / "design.pkl"
    tasks = build_tasks(out, scen_names, phases, limits)
    if cap_hours:
        st = out / "FIRST_START.json"
        if not st.exists():
            st.write_text(json.dumps(dict(t=time.time(), iso=time.strftime("%Y-%m-%dT%H:%M:%S"), cap_hours=cap_hours)))
        deadline = json.loads(st.read_text())["t"] + 3600.0 * cap_hours
        for t in tasks:
            t["deadline"] = deadline
    log = out / "run.log"
    _init(str(dp), band, cfg)
    run_header(out, band, cfg, dp)
    t0 = time.perf_counter()
    done = 0
    with mp.get_context("fork").Pool(workers, initializer=_init, initargs=(str(dp), band, cfg), maxtasksperchild=50) as pool:
        for r in pool.imap(run_task, tasks):          # ordered: the scenario order of Q3 is kept
            done += 1
            with open(log, "a") as f:
                f.write(json.dumps(dict(t=time.strftime("%Y-%m-%dT%H:%M:%S"), done=done, of=len(tasks),
                                        elapsed_s=round(time.perf_counter() - t0, 1), **r)) + "\n")
    return done


# ------------------------------------------------------------------ run header (L2 section 5 products)
def run_header(out, band, cfg, design_path):
    """CONFIG.json: configuration, SHA-256 of code, design and inputs (from the design ACCESS log), seed table, versions."""
    import numba
    import scipy
    here = Path(__file__).resolve().parent
    acc = Path(design_path).with_name("ACCESS.json")
    hdr = dict(band=band, cfg=cfg, generator_config=S.CONFIG, laws=S.LAWS, joy=S.JOY, tune=S.TUNE,
               n=dict(boot=cfg["n_boot"], cal_geom=N_CAL_GEOM, cal_pert=N_CAL_PERT, ver=N_VER, stat=N_STAT, stat_block=STAT_BLOCK),
               alpha_grid=ALPHA_GRID, tau_grid_d=TAU_GRID_D, order=[sc["name"] for sc in ORDER], nulls=NULLS,
               seed_key="[band, scenario code, phase, replicate, version, stream, HARPNUM]", streams=STREAM,
               scenario_codes={sc["name"]: sc["code"] for sc in ORDER} | {"geom_nominal_sd10_alt": 14},
               intentional_reuse=["the nominal geometry and clean maps are shared by the two noise scales (pert. keys differ by code)",
                                  "injections and the tau_loc grid reuse the verification geometries, perturbations and bootstrap "
                                  "weights of the nominal null (same W for every injection of a replicate-version)",
                                  "the bootstrap weights of a replicate-version are shared by the P, NS and BR models"],
               code_sha256={f.name: S.sha(f) for f in (here / "local_dq_l14.py", here / "local_dq_l14_kernels.py",
                                                       here / "local_dq_l14_campaign.py", here / "local_dq_l0.py")},
               design_sha256=S.sha(design_path), inputs=json.loads(acc.read_text()) if acc.exists() else None,
               versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, numba=numba.__version__,
                             llvmlite=__import__("llvmlite").__version__, pandas=pd.__version__), refs=_W.get("D", {}).get("refs") if _W else None)
    txt = json.dumps(hdr, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    p = Path(out) / "CONFIG.json"
    if p.exists():                       # resume: refuse a configuration, code or design different from the first start
        old_ = json.loads(p.read_text())
        new_ = json.loads(txt)
        diff = [k for k in ("band", "cfg", "generator_config", "laws", "joy", "n", "alpha_grid", "tau_grid_d", "order", "nulls",
                            "streams", "scenario_codes", "code_sha256", "design_sha256", "versions") if old_.get(k) != new_.get(k)]
        if diff:
            raise SystemExit(f"resume refused: {diff} differ from {p}")
        return
    p.write_text(txt)


# ------------------------------------------------------------------ P6: B = 1000 against B = 2000 on prefixed replicates
def compare_B(design_path, rho, n_rep=24, workers=8):
    """Same first 1000 resamples: intervals and classifications at every alpha' of the grid (cover 0 / exclude 0 / inside
    (-10, 10)) and finite tau_loc at chi-square-type thresholds, with B = 1000 and B = 2000, on prefixed synthetic replicates
    (statistical null a20 s4 AR(1) and the same with a dynamic injection Delta = 20 % on the N side)."""
    with mp.get_context("fork").Pool(workers, initializer=_init, initargs=(design_path, SEED_BENCH, dict(n_boot=2000, rho=rho))) as pool:
        out = pool.map(_compare_one, range(n_rep))
    changes = {}
    for o in out:
        for k, v in o.items():
            changes[k] = changes.get(k, 0) + int(v)
    return dict(n_rep=n_rep, changes=changes)


def _compare_one(rep):
    D, refs = _W["D"], _W["D"]["refs"]
    X = stat_epochs(D)
    a = S.a_static20(refs)
    lv = S.assign_levels(np.random.default_rng(key(SEED_BENCH, 77, 0, rep, 0, STREAM["LEVELS"])), _W["seqs"], D["mu_pool"], _W["cfg"]["rho"])
    mu = np.array([lv[int(h)] for h in X["harp"]])
    eps = stat_errors(np.random.default_rng(key(SEED_BENCH, 77, 0, rep, 0, STREAM["GEOM_ERR"])), X["harp"], _W["t_ep"], 4.0, "ar1")
    bN = np.where(X["hemi"] == 0, S.b_for_delta(a, refs, 0.20), 0.0) if rep % 2 else 0.0
    y = mu * S.q_of(a, bN, X["T"], X["Tdot"]) + eps
    nh = len(np.unique(X["harp"][X["sel"]]))
    W = _boot_weights(np.random.default_rng(key(SEED_BENCH, 77, 0, rep, 0, STREAM["BOOT"])), nh, 2000)
    r2 = analyse(X, y, refs, W, truth_ab=(a, 0.0))
    r1 = analyse(X, y, refs, W[:1000], truth_ab=(a, 0.0))
    ch = {}
    for fam in ("P", "NS", "BR"):
        for al in ALPHA_GRID:
            q1, q2 = r1[fam].get("q"), r2[fam].get("q")
            if q1 is None or q2 is None:
                ch[f"{fam}|{al}|availability"] = (q1 is None) != (q2 is None)
                continue
            i1, i2 = q1[f"{al}"], q2[f"{al}"]
            ch[f"{fam}|{al}|covers0"] = (i1[0] <= 0 <= i1[1]) != (i2[0] <= 0 <= i2[1])
            ch[f"{fam}|{al}|inside10"] = (-10 < i1[0] and i1[1] < 10) != (-10 < i2[0] and i2[1] < 10)
    for d2 in (5.991, 9.210, 13.816):
        ch[f"tau_finite|{d2}"] = (finite_tau(r1["P"], d2) is None) != (finite_tau(r2["P"], d2) is None)
    return ch


# ------------------------------------------------------------------ summary (L2 sections 3, 4, 7.5-7.7)
def wilson_lo(k, n, z=1.959963984540054):
    if n == 0:
        return 0.0
    p = k / n
    den = 1 + z * z / n
    return float((p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / den)


def load_rows(out):
    """Rows of the completed tasks only (rows.json with its DONE marker); identities must be unique."""
    rows, seen, dup = [], set(), []
    for f in sorted(Path(out, "tasks").glob("*/ph*/*/rows.json")):
        if not (f.parent / "DONE").exists():
            continue
        for r in json.loads(f.read_text()):
            ident = (r["scenario"], r["phase"], r["rep"], r["version"])
            if ident in seen:
                dup.append(ident)
            seen.add(ident)
            rows.append(r)
    if dup:
        raise SystemExit(f"duplicate replicate identities: {dup[:5]}")
    return rows


def _avail(o):
    """Same availability rule in calibration, verification and injections: interval present, point fit converged and not at
    the bound, support present (CODICE_L3_R1)."""
    return bool(o and o.get("q") and o.get("conv") and not o.get("at_bound") and o.get("support", True))


def _evaluable(p):
    """Directional test evaluable: converged, not at the bound, support present (same criterion in S* and in _fav)."""
    return bool(p and p.get("conv") and not p.get("at_bound") and p.get("support"))


def _stat_eval(r):
    """Directional statistic for the P95 of the nulls: zero when not evaluable (FREEZE_R2) or when b_hat <= 0 (already 0)."""
    p = r.get("P")
    return float(p["stat"]) if _evaluable(p) else 0.0


def _fav(r, s_star):
    p = r.get("P")
    return bool(_evaluable(p) and p["stat"] > s_star and p["b"] > 0)


def _in_ellipse(P, d2_star):
    """Region covers the true pair: finite distance and finite threshold (an unavailable region is a miss, FREEZE_R2)."""
    d = _d2(P)
    return bool(np.isfinite(d) and np.isfinite(d2_star) and d <= d2_star)


def _covers(o, al, truth):
    if not _avail(o):
        return False
    lo, hi = o["q"][f"{al}"]
    return lo <= truth <= hi


def _interval(o, al):
    return o["q"][f"{al}"] if _avail(o) else None


def _q95(vals):
    v = np.sort(np.asarray(vals, float))
    return float(v[int(np.ceil(0.95 * len(v))) - 1]) if len(v) else np.nan


EXPECTED = 1000                        # rows per null and phase (stat: 1000 reps; geom cal: 200 x 5; geom ver: 1000 x 1)


def expected_keys(name, phase):
    """Exact set of (replicate, version) identities of one null and phase (CODICE_L3_R2)."""
    if name.startswith("stat_"):
        return {(r, 0) for r in range(N_STAT)}
    alt = name.endswith("_alt")
    if phase == 0:
        v0 = N_CAL_PERT if alt else 0
        return {(g, v0 + v) for g in range(N_CAL_GEOM) for v in range(1, N_CAL_PERT + 1)}
    return {(g, 2 if alt else 1) for g in range(N_VER)}


def summary(out, expect=EXPECTED):
    rows = load_rows(out)
    R = {}
    for r in rows:
        R.setdefault((r["scenario"], r["phase"]), []).append(r)
    cal = {n: R.get((n, 0), []) for n in NULLS}
    ver = {n: R.get((n, 1), []) for n in NULLS}
    counts = {f"{n}|{ph}": len(R.get((n, ph), [])) for n in NULLS for ph in (0, 1)}
    missing = {}
    for n in NULLS:
        for ph in (0, 1):
            want = expected_keys(n, ph) if expect == EXPECTED else None
            got = {(r["rep"], r["version"]) for r in R.get((n, ph), [])}
            if (want is not None and got != want) or (want is None and len(got) != expect):
                missing[f"{n}|{ph}"] = dict(n=len(got), absent=len(want - got) if want else None,
                                            unexpected=len(got - want) if want else None)
    inj_missing = {n: (N_VER if expect == EXPECTED else expect) - len({r["rep"] for r in ver[n] if r.get("inj")})
                   for n in ("geom_nominal_sd10", "geom_nominal_sd10_alt")}
    complete_cal = not any(k.endswith("|0") for k in missing)       # every expected calibration key present (FREEZE_R1)
    complete = complete_cal and not missing and not any(inj_missing.values())
    res = dict(counts=counts, missing=missing, injections_missing=inj_missing, complete=complete, expected_per_cell=expect)
    # S*: 950th ordered statistic of 1000 per null (missing/unevaluable = 0), maximum over the nulls
    p95 = {n: _q95([_stat_eval(r) for r in rr]) for n, rr in cal.items()}
    res["P95"] = p95
    res["P95_by_block_of_40_geometries"] = {
        n: [_q95([_stat_eval(r) for r in rr if r["rep"] // 40 == b]) for b in range(5)] for n, rr in cal.items() if n.startswith("geom")}
    res["n_not_evaluable"] = {n: sum(_stat_eval(r) == 0.0 and not _evaluable(r.get("P")) for r in rr) for n, rr in cal.items()}
    s_star = float(max(p95.values())) if complete_cal else np.nan
    res["S_star"] = s_star
    # alpha' per family: largest grid value with non-coverage of 0 <= 50/1000 in every calibration null
    alpha = {}
    for fam in ("P", "NS", "BR"):
        alpha[fam] = None
        if not complete_cal:
            continue
        for al in ALPHA_GRID:
            if all(sum(not _covers(r.get(fam), al, 0.0) for r in rr) <= 50 for rr in cal.values()):
                alpha[fam] = al
                break
    res["alpha"] = alpha
    # ellipse threshold: max over nulls of the 950th ordered squared distance of the true pair (unavailable = inf)
    d2q = {n: _q95([_d2(r.get("P")) for r in rr]) for n, rr in cal.items()}
    d2_star = max(d2q.values()) if complete_cal else np.inf
    res["d2_q95"], res["d2_star"] = d2q, d2_star
    # verification of every null
    V = {}
    for n, rr in ver.items():
        v = dict(n=len(rr), false_favour=sum(_fav(r, s_star) for r in rr))
        for fam in ("P", "NS", "BR"):
            al = alpha[fam]
            v[f"miss_{fam}"] = None if al is None else sum(not _covers(r.get(fam), al, 0.0) for r in rr)
            v[f"unavailable_{fam}"] = sum(not _avail(r.get(fam)) for r in rr)
        v["miss_ellipse"] = sum(not _in_ellipse(r.get("P"), d2_star) for r in rr)
        V[n] = v
    res["verification"] = V
    # injections on the nominal verification, both scales (Wilson: two-sided 95 % lower bound)
    INJ = {}
    for n in ("geom_nominal_sd10", "geom_nominal_sd10_alt"):
        rr = [r for r in ver[n] if r.get("inj")]
        N = len(rr)
        I = dict(n=N, no_level_frac_mean=float(np.mean([r["inj"]["no_level_frac"] for r in rr])) if N else None,
                 infeasible=sorted({k for r in rr for k, v in r["inj"].items() if isinstance(v, dict) and v.get("infeasible")}))
        for name in ("P20_a0", "P20_a20"):
            k = sum(_fav(r["inj"][name], s_star) for r in rr)
            I[name] = dict(k=k, wilson_lo=wilson_lo(k, N))
        aNS, aBR = alpha["NS"], alpha["BR"]
        for name, test in (("NS_20_0", lambda iv: iv[0] > 0), ("NS_0_20", lambda iv: iv[1] < 0)):
            k = sum(bool(aNS is not None and (iv := _interval(r["inj"][name].get("NS"), aNS)) and test(iv)) for r in rr)
            I[name] = dict(k=k, wilson_lo=wilson_lo(k, N))
        ivs = [None if aNS is None else _interval(r["inj"]["NS_20_20"].get("NS"), aNS) for r in rr]
        I["NS_20_20_unavailable"] = sum(iv is None for iv in ivs)
        I["NS_20_20_excludes_zero"] = sum(iv is not None and (iv[0] > 0 or iv[1] < 0) for iv in ivs)
        I["NS_20_20_false_contrast"] = I["NS_20_20_excludes_zero"]        # section 7.6; unavailable reported apart (FREEZE_R1)
        for name in ("BR_10_0", "BR_0_10"):
            I[f"{name}_false_equivalence"] = sum(bool(aBR is not None and (iv := _interval(r["inj"][name].get("BR"), aBR))
                                                      and -10 < iv[0] and iv[1] < 10) for r in rr)
        k = sum(bool(aBR is not None and (iv := _interval(r["inj"]["BR_10_10"].get("BR"), aBR)) and -10 < iv[0] and iv[1] < 10)
                for r in rr)
        I["BR_10_10"] = dict(k=k, wilson_lo=wilson_lo(k, N))
        tau = []
        for t in TAU_GRID_D:
            ka = sum(_fav(r["inj"][f"TAU_a20_{t}"], s_star) for r in rr)
            k0 = sum(_fav(r["inj"][f"TAU_a0_{t}"], s_star) for r in rr)
            cov_miss = sum(not _in_ellipse(r["inj"][f"TAU_a20_{t}"].get("P"), d2_star) for r in rr)
            fin = sum(finite_tau(r["inj"][f"TAU_a20_{t}"].get("P"), d2_star) is not None for r in rr)
            g0 = rr[0]["inj"] if N else {}
            tau.append(dict(tau_d=t, b=g0.get(f"TAU_a20_{t}", {}).get("b_true", np.nan),
                            delta_a20=g0.get(f"TAU_a20_{t}", {}).get("delta_true", np.nan),
                            delta_a0=g0.get(f"TAU_a0_{t}", {}).get("delta_true", np.nan),
                            power_a20=ka / max(N, 1), wilson_lo_a20=wilson_lo(ka, N), power_a0=k0 / max(N, 1),
                            wilson_lo_a0=wilson_lo(k0, N), ellipse_miss=cov_miss, finite_tau_frac=fin / max(N, 1)))
        I["tau"] = tau
        INJ[n] = I
    res["injections"] = INJ
    res["outcomes"] = outcomes(res)
    (Path(out) / "L2_RESULT.json").write_text(json.dumps(res, indent=1, default=float))
    pd.DataFrame([dict(scale=n, **t) for n, I in INJ.items() for t in I["tau"]]).to_csv(Path(out) / "L2_TAU_TABLE.csv", index=False)
    return res


def ellipse_in_quadrant(P, d2_star):
    """Exact test that the ellipse {x: (x - c)' Sigma^-1 (x - c) <= d2} lies in a > 0, b > 0: its coordinate minima are
    c_a - sqrt(d2 Sigma_aa) and c_b - sqrt(d2 Sigma_bb)."""
    if not P or P.get("cov_ab") is None or not np.isfinite(d2_star):
        return False
    c, V = np.array([P["a"], P["b"]], float), np.array(P["cov_ab"], float)
    if not np.all(np.isfinite(V)) or np.linalg.det(V) <= 0 or V[0, 0] <= 0 or V[1, 1] <= 0:
        return False
    return bool(c[0] - np.sqrt(d2_star * V[0, 0]) > 0 and c[1] - np.sqrt(d2_star * V[1, 1]) > 0)


def _d2(P):
    """Squared distance of the true pair, inf when the region is unavailable (failed fit, bound, no support)."""
    if not P or not P.get("conv") or P.get("at_bound") or not P.get("support", True):
        return np.inf
    return P.get("d2_true", np.inf)


def finite_tau(P, d2_star):
    """Finite tau_loc interval only if the whole ellipse lies in a > 0, b > 0 (exact test); the extremes of b/a over the
    ellipse are the slopes r of the two lines b = r a through the origin tangent to it: with P = Sigma^-1, k = c'Pc - d2 > 0,
    u = (1, r): (u'Pc)^2 = k u'Pu, a quadratic in r. Interval = [sqrt(r_min), sqrt(r_max)] in days."""
    if not P or not P.get("conv") or P.get("at_bound") or not P.get("support", True) or not ellipse_in_quadrant(P, d2_star):
        return None
    c, V = np.array([P["a"], P["b"]], float), np.array(P["cov_ab"], float)
    Pm = np.linalg.inv(V)
    k = float(c @ Pm @ c) - d2_star
    if k <= 0:
        return None
    al, be = Pm[0, 0] * c[0] + Pm[0, 1] * c[1], Pm[0, 1] * c[0] + Pm[1, 1] * c[1]
    A2, A1, A0 = be * be - k * Pm[1, 1], 2 * (al * be - k * Pm[0, 1]), al * al - k * Pm[0, 0]
    disc = A1 * A1 - 4 * A2 * A0
    if A2 == 0 or disc < 0:
        return None
    r = np.sort([(-A1 - np.sqrt(disc)) / (2 * A2), (-A1 + np.sqrt(disc)) / (2 * A2)])
    if r[0] <= 0:
        return None
    return float(np.sqrt(r[0])), float(np.sqrt(r[1]))


def outcomes(res):
    """L2 section 7.6: per contrast 'calibrato e con potenza' / 'non calibrato' / 'non decidibile per potenza'."""
    lim = 62
    V, I, al = res["verification"], res["injections"], res["alpha"]
    out = {}
    if not res.get("complete", True):
        txt = "non calibrato (campagna incompleta: celle mancanti in L2_RESULT.json)"
        return dict(primario=txt, nord_sud=txt, rami=txt, tau_loc_min_per_scale=None, tau_loc_min_both_scales=None,
                    ellipse_calibrated=False)
    closed = {k for s_ in I for k in I[s_]["infeasible"]}
    calP = al["P"] is not None and all(v["false_favour"] <= lim and (v["miss_P"] or 0) <= lim for v in V.values() if v["n"])
    powP = all(I[s][k]["wilson_lo"] >= 0.80 for s in I for k in ("P20_a0", "P20_a20")) if I else False
    out["primario"] = "non calibrato" if not calP else ("calibrato e con potenza" if powP else "non decidibile per potenza")
    if closed & {"P20_a0", "P20_a20"}:
        out["primario"] = "esito chiuso: bersaglio irrealizzabile ai riferimenti fissati"
    calNS = al["NS"] is not None and all((v["miss_NS"] or 0) <= lim for v in V.values() if v["n"]) and \
        all(I[s]["NS_20_20_false_contrast"] <= lim for s in I)
    powNS = all(I[s][k]["wilson_lo"] >= 0.80 for s in I for k in ("NS_20_0", "NS_0_20")) if I else False
    out["nord_sud"] = "non calibrato" if not calNS else ("calibrato e con potenza" if powNS else "non decidibile per potenza")
    if closed & {"NS_20_0", "NS_0_20", "NS_20_20"}:
        out["nord_sud"] = "esito chiuso: bersaglio irrealizzabile ai riferimenti fissati"
    calBR = al["BR"] is not None and all((v["miss_BR"] or 0) <= lim for v in V.values() if v["n"]) and \
        all(I[s][f"{k}_false_equivalence"] <= lim for s in I for k in ("BR_10_0", "BR_0_10"))
    powBR = all(I[s]["BR_10_10"]["wilson_lo"] >= 0.80 for s in I) if I else False
    out["rami"] = "non calibrato" if not calBR else ("calibrato e con potenza" if powBR else "non decidibile per potenza")
    if closed & {"BR_10_0", "BR_0_10", "BR_10_10"}:
        out["rami"] = "esito chiuso: bersaglio irrealizzabile ai riferimenti fissati"
    # tau_loc: first grid point per scale (and simultaneously) with Wilson >= 0.80, primary calibrated
    tmin = {}
    for s in I:
        tmin[s] = next((t["tau_d"] for t in I[s]["tau"] if calP and t["wilson_lo_a20"] >= 0.80), None)
    both = next((t1["tau_d"] for t1, t2 in zip(*(I[s]["tau"] for s in I)) if calP and t1["wilson_lo_a20"] >= 0.80
                 and t2["wilson_lo_a20"] >= 0.80), None) if len(I) == 2 else None
    out["tau_loc_min_per_scale"] = {s: (v if v is not None else "soglia non raggiunta fino a 16 giorni negli scenari simulati")
                                    for s, v in tmin.items()}
    out["tau_loc_min_both_scales"] = both if both is not None else "soglia non raggiunta fino a 16 giorni negli scenari simulati"
    out["ellipse_calibrated"] = bool(np.isfinite(res["d2_star"]) and all(v["miss_ellipse"] <= lim for v in V.values() if v["n"])
                                     and all(t["ellipse_miss"] <= lim for s in I for t in I[s]["tau"]))
    return out


# ------------------------------------------------------------------ self-test (synthetic, no response access)
def selftest():
    ok_all = True

    def check(name, cond, detail=""):
        nonlocal ok_all
        ok_all &= bool(cond)
        print(f"[{'OK' if cond else 'FAIL'}] {name} {detail}")
    # Wilson lower bound
    check("Wilson lower bound (800/1000 -> 0.774; 0/10 -> 0)", abs(wilson_lo(800, 1000) - 0.7741) < 1e-3 and wilson_lo(0, 10) == 0.0,
          f"{wilson_lo(800, 1000):.4f}")
    # AR(1) errors: lag-1 correlation exp(-1/2) at daily spacing, independence across HARPs, marginal SD
    rng = np.random.default_rng(1)
    harp = np.repeat(np.arange(4000), 6)
    t = np.tile(np.arange(6.0), 4000)
    e = stat_errors(rng, harp, t, 4.0, "ar1").reshape(4000, 6)
    r1 = np.corrcoef(e[:, :-1].ravel(), e[:, 1:].ravel())[0, 1]
    rh = np.corrcoef(e[:-1, 0], e[1:, 0])[0, 1]
    check("AR(1) errors: lag-1 corr exp(-0.5), SD 4, none across HARPs", abs(r1 - np.exp(-0.5)) < 0.02 and abs(e.std() - 4) < 0.05
          and abs(rh) < 0.05, f"r1={r1:.3f} sd={e.std():.3f} r_across={rh:.3f}")
    # support: 10 HARPs with a qualifying pair pass, 9 do not; a pair 40 deg apart does not count
    refs = dict(T_ref=2500.0, v25=100.0, v75=300.0)
    def mk(nh, dlon=10.0):
        h = np.repeat(np.arange(nh), 2)
        return dict(sel=np.ones(2 * nh, bool), T=np.full(2 * nh, 2500.0), Tdot=np.tile([50.0, 400.0], nh),
                    x=np.tile([0.0, dlon], nh) / S.LON_SCALE, harp=h, branch=np.zeros(2 * nh, int))
    check("support: >= 10 HARPs with a same-branch pair at the outer quartiles", support(mk(10), refs)["ok"]
          and not support(mk(9), refs)["ok"] and not support(mk(12, dlon=40.0), refs)["ok"])
    # ellipse: inside a>0, b>0 -> finite interval with the right ratio range; crossing a = 0 -> None
    OK3 = dict(conv=True, at_bound=False, support=True)
    P = dict(a=1.0, b=4.0, cov_ab=[[0.01, 0.0], [0.0, 0.04]], **OK3)
    ft = finite_tau(P, 1.0)
    check("finite tau_loc interval from the ellipse (sqrt(b/a) on its boundary)", ft is not None and ft[0] < 2.0 < ft[1]
          and abs(ft[0] - np.sqrt(3.8 / 1.1)) < 0.05, f"{ft}")
    check("ellipse crossing a = 0 gives no finite interval", finite_tau(dict(a=0.05, b=4.0, cov_ab=[[0.01, 0], [0, 0.04]], **OK3), 1.0)
          is None)
    check("a failed or at-bound fit gives no finite interval even inside the quadrant",
          finite_tau(dict(P, conv=False), 1.0) is None and finite_tau(dict(P, at_bound=True), 1.0) is None
          and _d2(dict(P, support=False, d2_true=0.1)) == np.inf)
    check("unavailable region with infinite threshold is a miss, not a cover", not _in_ellipse(dict(P, d2_true=np.inf), np.inf)
          and not _in_ellipse(dict(P, d2_true=1.0), np.inf) and _in_ellipse(dict(P, d2_true=1.0), 2.0))
    check("statistic of a fit at the bound or without support counts zero in the P95",
          _stat_eval(dict(P=dict(stat=0.5, conv=True, at_bound=True, support=True))) == 0.0
          and _stat_eval(dict(P=dict(stat=0.5, conv=True, at_bound=False, support=False))) == 0.0
          and _stat_eval(dict(P=dict(stat=0.5, conv=True, at_bound=False, support=True))) == 0.5)
    check("Mahalanobis distance", abs(_mahal2((1.0, 4.0), np.array([[0.01, 0], [0, 0.04]]), (1.1, 4.2)) - 2.0) < 1e-12)
    # quantiles: unavailable below 95 % finite resamples
    v = np.r_[np.arange(94.0), np.full(6, np.nan)]
    check("bootstrap interval unavailable with < 95 % finite resamples", _quantiles(v, 100) is None
          and _quantiles(np.arange(100.0), 100)["0.05"][0] == np.quantile(np.arange(100.0), 0.025))
    # summary logic on fabricated rows: S* = 950th ordered value, alpha' search, counts
    rows = []
    for n in NULLS:
        for ph in (0, 1):
            for k, (rep, ver) in enumerate(sorted(expected_keys(n, ph))):
                st = (k % 1000) / 1000.0 * 0.01
                q = {f"{al}": [-1.0, 1.0] if k >= 30 else [0.5, 1.0] for al in ALPHA_GRID}
                rows.append(dict(scenario=n, phase=ph, rep=rep, version=ver, P=dict(stat=st, b=0.1, a=0.0, delta=0.0, conv=True,
                                 at_bound=False, support=True, q=q, d2_true=float(k % 100) / 10, cov_ab=None),
                                 NS=dict(q=q, conv=True, at_bound=False, support=True),
                                 BR=dict(q=q, conv=True, at_bound=False, support=True)))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "tasks" / "x" / "ph0" / "g0000"
        d.mkdir(parents=True)
        (d / "rows.json").write_text(json.dumps(rows))
        (d / "DONE").write_text("{}")
        res = summary(td)
    check("S* = 950th ordered statistic (0.00949), alpha' = 0.05 with 30/1000 misses, false favours = 50",
          abs(res["S_star"] - 0.00949) < 1e-12 and res["alpha"]["P"] == 0.05
          and res["verification"][NULLS[0]]["false_favour"] == 50 and res["verification"][NULLS[0]]["miss_P"] == 30,
          f"S*={res['S_star']}, alpha={res['alpha']}, v={res['verification'][NULLS[0]]}")
    check("missing injections -> campaign incomplete -> every contrast 'non calibrato'", not res["complete"]
          and all(res["outcomes"][k].startswith("non calibrato") for k in ("primario", "nord_sud", "rami")))
    # support counts distinct HARPs: 5 HARPs qualifying in both branches are 5, not 10
    h = np.repeat(np.arange(5), 4)
    X5 = dict(sel=np.ones(20, bool), T=np.full(20, 2500.0), Tdot=np.tile([50.0, 400.0], 10), x=np.zeros(20), harp=h,
              branch=np.tile([0, 0, 1, 1], 5))
    sp = support(X5, refs)
    check("support counts distinct HARPs (5 HARPs in both branches -> 5, not enough)", sp["counts"][0] == 5 and not sp["ok"])
    # ellipse crossing b = 0 between angular samples is caught by the exact test
    check("ellipse crossing b = 0 (thin, tilted) -> no finite interval", finite_tau(dict(a=1.0, b=0.05, cov_ab=[[0.04, 0.0038],
          [0.0038, 0.0004]], **OK3), 9.0) is None and ellipse_in_quadrant(dict(a=1.0, b=0.05, cov_ab=[[0.04, 0.0038], [0.0038, 0.0004]]),
                                                                    1.0))
    # weighted bootstrap fit = fit on the materialised resample (copies with distinct identities)
    rng = np.random.default_rng(5)
    nh, per = 60, 6
    hh = np.repeat(np.arange(nh), per)
    T = rng.uniform(1000, 4000, nh * per)
    Td = rng.normal(0, 200, nh * per)
    mu = rng.normal(8, 15, nh)[hh]
    y = mu * S.q_of(0.1, 2.0, T, Td) + rng.normal(0, 3, nh * per)
    Xb = dict(sel=np.ones(nh * per, bool), T=T, Tdot=Td, x=rng.uniform(-1, 1, nh * per), b0=rng.uniform(-7, 7, nh * per),
              key=hh * 2, harp=hh, branch=np.zeros(nh * per, int), hemi=np.zeros(nh * per, int))
    D = _fitdata(Xb, y, refs=dict(T_ref=2500.0, v25=100.0, v75=300.0))
    w = np.bincount(rng.integers(0, nh, nh), minlength=nh).astype(float)
    fw = S._fit(D, np.ones(5, bool), np.zeros(5), w[D.harp])
    idx = np.concatenate([np.flatnonzero(hh == k) for k in range(nh) for _ in range(int(w[k]))])
    cid = np.concatenate([np.full(per, c) for c, k in enumerate(k for k in range(nh) for _ in range(int(w[k])))])
    Xm = {k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in Xb.items()}
    Xm.update(key=cid * 2, harp=cid, sel=np.ones(len(idx), bool))
    fm = S._fit(_fitdata(Xm, y[idx], refs=dict(T_ref=2500.0, v25=100.0, v75=300.0)), np.ones(5, bool), np.zeros(5))
    D0 = _fitdata(Xb, y, refs=dict(T_ref=2500.0, v25=100.0, v75=300.0))
    w0 = w.copy()
    w0[0] = 0.0
    D0.u = D0.u.copy()
    D0.u[D0.harp == 0] = -1.0 / 0.1                     # den = 1 + a u = 0 at a = 0.1 on the rows of the undrawn HARP 0
    fz = S._fit(D0, np.ones(5, bool), np.r_[0.1, 0, 0, 0, 0], w0[D0.harp])
    check("zero-weight rows with a zero denominator do not enter the fit (finite SSE)", np.isfinite(fz["sse"]),
          f"sse={fz['sse']:.4g}")
    check("weighted resample fit = materialised resample fit (distinct copies)", np.max(np.abs(fw["theta"] - fm["theta"])) < 1e-6,
          f"max |dtheta| = {np.max(np.abs(fw['theta'] - fm['theta'])):.1e}")
    print("SELFTEST", "PASSED" if ok_all else "FAILED")
    return ok_all


def campaign_run(out, camp, cap, band, limits=None, scen=None):
    """The --run path after the gate: configuration from the receipt, run with the wall cap, then the summary of 'out'."""
    cfg = dict(n_boot=camp["n_boot"], rho=camp["rho"], perturbation={})
    if cfg["rho"] != S.JOY["rho"]:
        raise SystemExit("receipt configuration differs from the frozen code constants")
    run(out, camp["workers"], band, cfg, scen, design=S.ROOT / camp["design"] if not Path(camp["design"]).is_absolute()
        else Path(camp["design"]), cap_hours=cap, limits=limits)
    return summary(out)


def dry_run_check(tmp, design):
    """FREEZE_R1: the --run path up to the summary on a tiny campaign under /tmp (bench seeds): (1) a short run completes some
    tasks and the summary reports the campaign incomplete; (2) with the deadline already passed no new task starts."""
    camp = dict(n_boot=10, rho=S.JOY["rho"], design=str(design), workers=2)
    r1 = campaign_run(Path(tmp) / "a", camp, 1000.0, SEED_BENCH, limits=dict(stat=10, geom0=0, geom1=0), scen=["stat_a0_s4_iid"])
    st = Path(tmp) / "b" / "FIRST_START.json"
    st.parent.mkdir(parents=True, exist_ok=True)
    st.write_text(json.dumps(dict(t=time.time() - 3 * 3600, cap_hours=1.0)))
    r2 = campaign_run(Path(tmp) / "b", camp, 1.0, SEED_BENCH, limits=dict(stat=10, geom0=0, geom1=0), scen=["stat_a0_s4_iid"])
    n_done_b = len(list((Path(tmp) / "b" / "tasks").glob("*/ph*/*/DONE"))) if (Path(tmp) / "b" / "tasks").exists() else 0
    ok = (not r1["complete"] and r1["counts"]["stat_a0_s4_iid|0"] == 10 and r1["outcomes"]["primario"].startswith("non calibrato")
          and n_done_b == 0 and not r2["complete"])
    return dict(ok=ok, run1_counts=r1["counts"]["stat_a0_s4_iid|0"], run1_outcome=r1["outcomes"]["primario"], run2_done=n_done_b)


# ------------------------------------------------------------------ main
def default_cfg(n_boot=N_BOOT):
    return dict(n_boot=n_boot, rho=S.JOY["rho"], perturbation={})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--bench", action="store_true")
    g.add_argument("--run", action="store_true")
    g.add_argument("--summary", action="store_true")
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--compare-b", action="store_true", help="P6: B = 1000 vs B = 2000 on prefixed synthetic replicates")
    g.add_argument("--dry-run-check", action="store_true", help="FREEZE_R1: --run path to the summary, with the cap, under /tmp")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--design", default=None)
    ap.add_argument("--scen", nargs="*", default=None)
    ap.add_argument("--n-boot", type=int, default=N_BOOT)
    ap.add_argument("--rho", type=float, default=None)
    ap.add_argument("--limit-stat", type=int, default=None)
    ap.add_argument("--limit-geom0", type=int, default=None)
    ap.add_argument("--limit-geom1", type=int, default=None)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.summary:
        print(json.dumps(summary(a.out)["outcomes"], indent=1, default=float))
        return
    cfg = default_cfg(a.n_boot)
    if a.rho is not None:
        cfg["rho"] = a.rho
    if cfg["rho"] is None:
        raise SystemExit("rho of the Joy copula not set (tune_joy, then freeze)")
    limits = {k: v for k, v in (("stat", a.limit_stat), ("geom0", a.limit_geom0), ("geom1", a.limit_geom1)) if v is not None}
    if a.dry_run_check:
        if not str(Path(a.out).resolve()).startswith("/tmp/"):
            raise SystemExit("dry run outputs must stay under /tmp")
        R = dry_run_check(a.out, a.design)
        print(json.dumps(R, indent=1))
        sys.exit(0 if R["ok"] else 1)
    if a.compare_b:
        R = compare_B(a.design or str(Path(a.out) / "design.pkl"), cfg["rho"])
        (Path(a.out) / "COMPARE_B.json").write_text(json.dumps(R, indent=1))
        print(json.dumps(R, indent=1))
        return
    if a.bench:
        if not str(Path(a.out).resolve()).startswith("/tmp/"):
            raise SystemExit("benchmark outputs must stay under /tmp")
        run(a.out, a.workers, SEED_BENCH, cfg, a.scen, limits=limits, design=a.design)
        return
    cap, probs = freeze_gate()
    if probs:
        raise SystemExit("--run is enabled only after the freeze of L1+L2, code, configuration and seeds: " + "; ".join(probs))
    if any(v is not None for v in (a.design, a.rho, a.scen, a.limit_stat, a.limit_geom0, a.limit_geom1)) or a.n_boot != N_BOOT:
        raise SystemExit("--run takes configuration, design, workers and cap from the code receipt only (CODICE_L3_R2)")
    camp = json.loads(FREEZE_RECEIPTS[1].read_text())["campaign"]
    res = campaign_run(S.ROOT / "results/LOCAL_DQ_L1L4", camp, cap, SEED_BAND)
    print(json.dumps(res["outcomes"], indent=1, default=float))


if __name__ == "__main__":
    main()
