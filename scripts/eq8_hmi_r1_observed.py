"""Equation (8), R1/C2 observed fit (docs/PROTOCOL_EQ8_HMI_R1_C2.md, rev. 3, stage A frozen 14 Dec 2026; amendment
docs/PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md, frozen with stage B).

Separate module: it imports the frozen runner `eq8_hmi_r1.py` without changing it and is fingerprinted by the stage-B
receipt (`results/EQ8_HMI/R1/FREEZE_STAGE_B.json`). Observed responses are read ONLY inside `observed()`, after `gate()`
has verified the stage-A fingerprints and a complete stage-B receipt: approved stage-B text, amendment, power summaries,
replicates and META files of variant A (exact seed sets, tied to the stage-A receipt; the variant-B power is not a
prerequisite, since variant B emits no verdict), this module, Codex's verifier, the SHARP inventory.

Verdicts (Codex review of 14 Dec 2026):
  - only variant A at w = 7, from the variant-A power summary; variant B and every sensitivity are descriptive;
  - "non calibrato" (no verdict) if the adequacy check fails or a statistic is missing or not finite;
  - tau is called identified only if the power study found it identifiable (>= 80 % in at least one central dynamic
    scenario); otherwise only limits are reported (protocol, "Uso").
Note test 3 is descriptive (amendment B) with the Joy law refitted inside each training partition.

    .venv/bin/python scripts/eq8_hmi_r1_observed.py selftest
    .venv/bin/python scripts/eq8_hmi_r1_observed.py observed --out results/EQ8_HMI/R1/OBSERVED
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import eq8_hmi_r1 as E  # noqa: E402  (frozen runner, stage A)

STAGE_B = E.OUT / "FREEZE_STAGE_B.json"
STAGE_B_TEXT = "docs/EQ8_R1_C2_STAGE_B.md"
AMENDMENT = "docs/PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md"
RECOUNT = "scripts/eq8_hmi_r1_recount_codex.py"  # Codex's independent verifier (verbatim copy), fingerprinted in stage B
POWER = E.OUT / "POWER"
META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
CYCLE_MIN_CR, MIN_GUARD = 2223, 6
SENS_WINDOWS = (3, 5, 11, 15)
EPISODE_BLOCK = (2280 - E.BLOCK_ORIGIN) // E.BLOCK  # CR 2280-2291, reported apart
SHARP_UNIT = 1e21     # Mx: T_sharp in 1e21 Mx before the square root (amendment B)
SHARP_MIN_DAYS = 20   # valid days per CR for a T_sharp value (as pilot P0)
SHARP_HOURS = 6       # instant nearest 12:00 TAI within +-6 h
JOY_MIN = 10          # training regions for a Joy slope (as eq8_hmi_sources.joy_residuals)
SHARP_FILES = 197     # monthly SHARP metadata files of the inventory (2010-05 ... 2026-11)
POWER_SCALES = ("sqrt",)  # stage B needs only the variant-A power (Gianluca and Codex, 14 Dec); variant B is descriptive


# ----------------------------------------------------------------------------- gate

def required_files():
    files = [STAGE_B_TEXT, AMENDMENT, RECOUNT, os.path.relpath(__file__)] + sorted(glob.glob(META))
    for scale in POWER_SCALES:
        for level in ("R1", "C2"):
            files += [str(POWER / f"{k}_{level}_{scale}.{x}") for k, x in (("POWER", "json"), ("REPLICATES", "jsonl"),
                                                                            ("META", "json"))]
    return files


def recompute_summary(level, scale):
    """The frozen runner's summary recomputed from the stored replicates (in a temporary directory)."""
    import shutil
    import tempfile
    old = E.SCALE
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(POWER / f"REPLICATES_{level}_{scale}.jsonl", d)
        try:
            E.set_scale(scale)
            s = E.summarize(level, Path(d), allow_incomplete=True)  # seed set already checked exactly by gate()
        finally:
            E.set_scale(old)
    return json.loads(json.dumps(s, default=float))


def gate():
    """Stage A (every listed fingerprint) and the complete stage-B receipt, before any response is read."""
    rec_a = json.loads(E.STAGE_A.read_text())
    bad = [f for f, h in rec_a["sha256"].items() if not os.path.isfile(f) or E.sha(f) != h]
    if bad:
        raise SystemExit(f"observed fit refused: stage-A fingerprints differ {bad}")
    if not STAGE_B.is_file():
        raise SystemExit("observed fit refused: no stage-B freeze receipt")
    rec = json.loads(STAGE_B.read_text())
    inv = sorted(glob.glob(META))
    if len(inv) != SHARP_FILES:
        raise SystemExit(f"observed fit refused: SHARP inventory has {len(inv)} files, {SHARP_FILES} expected")
    approval = rec.get("approval")
    if not (isinstance(approval, str) and approval.strip()):
        raise SystemExit("observed fit refused: stage-B receipt without a written approval")
    listed = rec.get("sha256", {})
    missing = [f for f in required_files() if f not in listed]
    bad = [f for f, h in listed.items() if not os.path.isfile(f) or E.sha(f) != h]
    extra_sharp = [f for f in listed if f.startswith(os.path.dirname(META)) and f not in inv]
    if missing or bad or extra_sharp or rec.get("stage_a_sha256") != E.sha(E.STAGE_A):
        raise SystemExit(f"observed fit refused: stage-B receipt incomplete {missing[:5]} or changed {bad[:5]} {extra_sharp[:5]}")
    text_b = Path(STAGE_B_TEXT).read_text()
    for scale in POWER_SCALES:
        expected_meta = dict(scale=scale, runner_sha256=E.sha(E.__file__), protocol_sha256=E.sha(E.PROTOCOL),
                             stage_a_sha256=E.sha(E.STAGE_A))
        for level in ("R1", "C2"):
            if json.loads((POWER / f"META_{level}_{scale}.json").read_text()) != expected_meta:
                raise SystemExit(f"observed fit refused: META {level}/{scale} not tied to the frozen runner, protocol, "
                                 "stage-A receipt and scale")
            rows = [json.loads(l) for l in (POWER / f"REPLICATES_{level}_{scale}.jsonl").read_text().splitlines()]
            got = [(r["slot"], r["phase"], r["seed"]) for r in rows]
            exp = {(t["slot"], t["phase"], t["seed"]) for t in E.tasks(level)}
            if set(got) != exp or len(got) != len(set(got)):
                raise SystemExit(f"observed fit refused: power replicates {level}/{scale} incomplete or duplicated")
            path = POWER / f"POWER_{level}_{scale}.json"
            if json.loads(path.read_text()) != recompute_summary(level, scale):
                raise SystemExit(f"observed fit refused: summary {level}/{scale} differs from its replicates")
            if E.sha(path) not in text_b:
                raise SystemExit(f"observed fit refused: the stage-B text does not cite the SHA-256 of {path}")
    return rec


def write_stage_b(approval, freeze_commit):
    """Stage-B receipt, written after the freeze commit (stage-B text, amendment, module, verifier) with Gianluca's go.
    The gate is run at once on the new receipt (no response is read); if it fails, the receipt is removed."""
    if STAGE_B.is_file():
        raise SystemExit("refused: stage-B receipt already exists")
    if not (len(freeze_commit) == 40 and isinstance(approval, str) and approval.strip()):
        raise SystemExit("refused: full freeze commit SHA and a written approval are required")
    files = required_files()
    absent = [f for f in files if not os.path.isfile(f)]
    if absent:
        raise SystemExit(f"refused: files missing {absent[:5]}")
    rec = dict(stage="B", protocol=E.PROTOCOL, amendment=AMENDMENT, stage_b_text=STAGE_B_TEXT, power_scales=list(POWER_SCALES),
               freeze_commit=freeze_commit, approval=approval, stage_a_sha256=E.sha(E.STAGE_A),
               sha256={f: E.sha(f) for f in files})
    STAGE_B.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    try:
        gate()
    except SystemExit:
        STAGE_B.unlink()
        raise
    print("stage-B receipt written and verified:", STAGE_B)


# ----------------------------------------------------------------------------- response (read only after the gate)

def read_response(regions):
    """e_i = d_i cos(lambda_i) sin(gamma_i) H_i in Mm (protocol, Risposte) plus the inputs of the checks and of test 3."""
    cols = ["HARPNUM", "T_REC", "tilt_deg", "hale_sign", "area_cm2", "alpha_joy_deg", "latitude_joy"]
    cat = pd.read_csv(E.CATALOG, usecols=cols)
    m = regions[["HARPNUM", "T_REC"]].merge(cat, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    lat = regions.lat_mean_deg.to_numpy()
    gamma = np.sign(lat) * np.degrees(np.arcsin(np.sin(np.radians(m.tilt_deg.to_numpy()))))
    shape = np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * m.hale_sign.to_numpy()
    e = regions.d_cm.to_numpy() / 1e8 * shape
    if not (np.isfinite(e).all() and np.isfinite(m.area_cm2).all() and np.isfinite(m.alpha_joy_deg).all()):
        raise SystemExit("observed fit stopped: non-finite response, area or Joy input")
    return dict(e=e, e_shape=shape, area=m.area_cm2.to_numpy(), alpha=m.alpha_joy_deg.to_numpy(),
                xjoy=m.latitude_joy.to_numpy(), hale=m.hale_sign.to_numpy(), tilt=m.tilt_deg.to_numpy())


# ----------------------------------------------------------------------------- helpers

def subset(lv, mask):
    """Copy of a level restricted to rows `mask` (not valid for aggregate())."""
    s = copy.copy(lv)
    for a in ("x", "w", "sw", "C", "Ctotal", "cr", "hemisphere", "cycle", "block"):
        setattr(s, a, getattr(lv, a)[mask])
    s.rows = lv.rows[mask].reset_index(drop=True)
    return s


def clean(o):
    """JSON-safe copy: NaN and infinities become null (written with allow_nan=False; Codex, round 3)."""
    if isinstance(o, dict):
        return {(k if isinstance(k, str) else str(float(k)) if isinstance(k, float) else str(k)): clean(v)
                for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if np.isfinite(o) else None
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


def finite(x):
    try:
        return x is not None and bool(np.all(np.isfinite(np.asarray(x, float))))
    except (TypeError, ValueError):
        return False


def block_table(y, lv, P):
    """Out-of-block SSE per block and model; gains with every single block omitted; the CR 2280-2291 block apart."""
    oob = E.heldout(y, lv, P)
    blocks = [None] + sorted(oob["M1"])
    pairs = [("M2", "M1"), ("M4", "M1"), ("Mchi", "M1"), ("M2", "M3"), ("M2", "M4"), ("M2", "M5"), ("M4", "M3"),
             ("M4", "M5"), ("E19", "E18")]
    gains = {f"{a}_over_{b}": {("all" if o is None else str(o)): E.gain(oob, a, b, o) for o in blocks} for a, b in pairs}
    return dict(sse={k: {str(b): v for b, v in d.items()} for k, d in oob.items()}, gains_by_omitted_block=gains,
                episode_block=dict(block=EPISODE_BLOCK, crs=[2280, 2291],
                                   sse={k: d.get(EPISODE_BLOCK) for k, d in oob.items()}))


def bic_table(y, lv, P):
    """Nominal BIC (protocol): k = composition coefficients + free denominator parameters + one per grid choice."""
    fits = E.fit_models(y, lv, P, np.ones(len(y), bool))
    n_cr, p = len(np.unique(lv.cr)), lv.C.shape[1]
    k = {"M0": 0, "M1": 1, "M2": 2, "M2b": 2, "M3": 2, "M4": 3, "M5": 2, "Mchi": 1}
    return {m: dict(k=p + k[m], bic=float(n_cr * np.log(fits[m][0] / n_cr) + (p + k[m]) * np.log(n_cr))) for m in k}


def tau_identifiable(summ):
    """Protocol ("Uso"): tau is identifiable if >= 80 % of the replicates identify it in some central dynamic scenario."""
    rows = [t for t in summ["scenarios"] if t["truth"].get("kind") == "M2" and t["variant"] == {}]
    return bool(any(t["identified"][0] >= 0.80 for t in rows))


def tau_segments(prof, thr):
    inside = np.asarray(prof) <= thr
    segs, cur = [], None
    for i, ok in enumerate(inside):
        if ok and cur is None:
            cur = [i, i]
        elif ok:
            cur[1] = i
        elif cur is not None:
            segs.append(cur)
            cur = None
    if cur is not None:
        segs.append(cur)
    return segs


# ----------------------------------------------------------------------------- verdicts (variant A, w = 7 only)

def verdicts(r, summ, adequacy):
    thr = summ["thresholds"]
    stats = [r.get(k) for k in ("detect", "form2", "s0", "pred1", "eq19", "delta", "a")] + [r.get("tau_profile")]
    stats += [r["margins"].get(m) for m in E.MARGINS]
    if not adequacy.get("calibrated") or not all(finite(s) for s in stats):
        return dict(status="non calibrato", reason="adeguatezza fallita o statistica mancante/non finita",
                    adequacy=adequacy.get("calibrated"))
    segs = tau_segments(r["tau_profile"], thr["tau"])
    n = len(r["tau_profile"])
    closed = bool(r["tau_defined"] and segs and all(s[0] > 0 and s[1] < n - 1 for s in segs))
    identifiable = tau_identifiable(summ)
    set_days = [[E.TAU_GRID[a], E.TAU_GRID[b]] for a, b in segs]
    detect = bool(r["detect"] > thr["detect"])
    form2 = bool(detect and r["form2"] > thr["form2"] and r["s0"] > thr["s0"] and closed and identifiable)
    claimable = bool(summ["form2_specificity"]["form2_claimable"])
    out = dict(status="calibrato", detect=detect, delta=r["delta"],
               tau=(dict(identified=closed, set_days=set_days, estimate_days=r["tau"] if r["tau_defined"] else None)
                    if identifiable else
                    dict(identified=None, limits_days=set_days,
                         note="τ non identificabile nello studio di potenza: si riportano solo limiti")),
               reading=("forma (2) sostenuta" if form2 and claimable else
                        "dinamica rilevata, forma non distinta" if detect else "dinamica non rilevata"),
               note_test1_eq19=bool(r["eq19"] > thr["eq19"]), note_prediction1=bool(r["pred1"] > thr["pred1"]))
    out["margins"] = {str(m): ("insensibile a m" if not summ["margins_declarable"][str(m)]["declarable"] else
                               "soppressione >= m esclusa" if (r["margins"][m] > thr["margin"][str(m)] and r["delta"] < m)
                               else "non esclusa") for m in E.MARGINS}
    return out


def adequacy_check(r, reps):
    """Observed residual statistics of M1 and M2 against the generator range (central verification replicates of the
    null and dynamic truths, frozen with stage B). Missing or non-finite statistics -> not calibrated."""
    out = {}
    for model in ("M1", "M2"):
        sd = [x["adequacy"][model]["sd_cell"] for x in reps if finite(x.get("adequacy", {}).get(model, {}).get("sd_cell"))]
        ar = [x["adequacy"][model]["ar1_cell"] for x in reps if finite(x.get("adequacy", {}).get(model, {}).get("ar1_cell"))]
        o = (r.get("adequacy") or {}).get(model, {})
        ok = bool(sd and ar and finite(o.get("sd_cell")) and finite(o.get("ar1_cell"))
                  and min(sd) <= o["sd_cell"] <= max(sd) and min(ar) <= o["ar1_cell"] <= max(ar))
        out[model] = dict(observed=o, generator_sd=[min(sd), max(sd)] if sd else None,
                          generator_ar1=[min(ar), max(ar)] if ar else None, n_replicates=len(sd), within=ok)
    out["calibrated"] = bool(all(v["within"] for v in out.values()))
    return out


# ----------------------------------------------------------------------------- descriptive analyses

def hac_contrast(y, lv, P, lag):
    """Unconstrained linear contrast: y ~ C + T^2 + rate^2 (weighted); effect of rate^2 from Q1 to Q3 at fixed T, with
    Bartlett HAC errors on per-CR sums of score contributions (N and S together)."""
    t2, rate = E.u_columns(P)
    rs = (rate / E.RATE_SCALE) ** 2
    X = np.column_stack([lv.C, t2[0], rs])
    Xw, yw = X * lv.sw[:, None], y * lv.sw
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    u = yw - Xw @ beta
    bread = np.linalg.pinv(Xw.T @ Xw)
    s = pd.DataFrame(Xw * u[:, None]).groupby(lv.cr).sum()
    s = s.reindex(range(int(lv.cr.min()), int(lv.cr.max()) + 1), fill_value=0.0).to_numpy()
    meat = s.T @ s
    for k in range(1, lag + 1):
        g = s[k:].T @ s[:-k]
        meat += (1 - k / (lag + 1)) * (g + g.T)
    V = bread @ meat @ bread
    q1, q3 = np.quantile(np.abs(rate), [0.25, 0.75])
    dq = (q3 / E.RATE_SCALE) ** 2 - (q1 / E.RATE_SCALE) ** 2
    est, se = float(beta[-1] * dq), float(np.sqrt(V[-1, -1]) * dq)
    return dict(contrast=est, se=se, ci95=[est - 1.96 * se, est + 1.96 * se], lag=lag)


def mixed_model(y, lv, P):
    """Random cell intercept (R1 sensitivity, conditional on the fixed-effects M1/M2 denominators; Codex point d):
    Gaussian profile likelihood over the variance ratio on a grid, GLS for the composition."""
    fits = E.fit_models(y, lv, P, np.ones(len(y), bool))
    codes = pd.factorize(pd.Series(lv.cr.astype(str)) + lv.hemisphere)[0]
    out = {}
    for name in ("M1", "M2"):
        s, params, beta, extra = fits[name]
        X = lv.C / E.denominator(name, params, extra, P)[:, None]
        best = None
        for lam in (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0):
            ll, xs, ys = 0.0, [], []
            for c in np.unique(codes):
                idx = codes == c
                L = np.linalg.cholesky(np.diag(1 / lv.w[idx]) + lam * np.ones((idx.sum(), idx.sum())))
                xs.append(np.linalg.solve(L, X[idx]))
                ys.append(np.linalg.solve(L, y[idx]))
                ll -= np.log(np.diag(L)).sum()
            Xs, yv = np.vstack(xs), np.concatenate(ys)
            b, *_ = np.linalg.lstsq(Xs, yv, rcond=None)
            res = yv - Xs @ b
            ll += -0.5 * len(yv) * np.log(res @ res / len(yv))
            if best is None or ll > best[0]:
                best = (float(ll), lam)
        out[name] = dict(loglik=best[0], var_ratio=best[1])
    out["delta_loglik_M2_minus_M1"] = out["M2"]["loglik"] - out["M1"]["loglik"]
    return out


def note_test2(y, lv, P):
    """Note test 2 (descriptive): four HMI phases per hemisphere and cycle; mean e by |rate| quartile at fixed T quartile."""
    T, rate = P["T0"].to_numpy(), P[f"R{E.W}"].to_numpy()
    df = pd.DataFrame(dict(y=y, w=lv.w, T=T, r=rate, h=lv.hemisphere, c=lv.cycle))
    q = df.groupby(["h", "c"])["T"].rank(pct=True)
    df["phase"] = np.select([q > 0.75, q < 0.25, df.r > 0, df.r < 0], ["massimo", "minimo", "salita", "discesa"], "altro")
    by_phase = {f"{h}{c}_{p}": dict(n=int(len(g)), mean=float(np.average(g.y, weights=g.w)))
                for (h, c, p), g in df.groupby(["h", "c", "phase"])}
    df["tq"] = pd.qcut(df["T"], 4, labels=False)
    df["rq"] = df.groupby("tq").r.transform(lambda s: pd.qcut(s.abs(), 4, labels=False, duplicates="drop"))
    grid = {f"T{int(a)}_R{int(b)}": dict(n=int(len(g)), mean=float(np.average(g.y, weights=g.w)))
            for (a, b), g in df.dropna().groupby(["tq", "rq"])}
    return dict(by_phase=by_phase, by_T_and_rate_quartile=grid)


def note_test4(y, lv, P, ref):
    """Note test 4 (descriptive): N-S pairs in the same CR (concordances) and M1/M2 fitted separately per hemisphere."""
    rate = np.abs(P[f"R{E.W}"].to_numpy())
    df = pd.DataFrame(dict(yw=y * lv.w, w=lv.w, r=rate, h=lv.hemisphere, cr=lv.cr))
    g = df.groupby(["cr", "h"]).agg(yw=("yw", "sum"), w=("w", "sum"), r=("r", "mean"))
    cell = pd.DataFrame({"e": g.yw / g.w, "r": g.r}).unstack("h").dropna()
    rN, rS, eN, eS = cell[("r", "N")], cell[("r", "S")], cell[("e", "N")], cell[("e", "S")]
    conc = int((((rN > rS) & (eN < eS)) | ((rN < rS) & (eN > eS))).sum())
    disc = int((((rN > rS) & (eN > eS)) | ((rN < rS) & (eN < eS))).sum())
    per_h = {}
    for h in ("N", "S"):
        m = lv.hemisphere == h
        r = E.procedure(y[m], subset(lv, m), P[m].reset_index(drop=True), ref, with_cv=False)
        per_h[h] = dict(n=int(m.sum()), sse_M1=r["sse"]["M1"], sse_M2=r["sse"]["M2"], a=r["a"], tau=r["tau"],
                        delta=r["delta"], s0=r["s0"])
    return dict(pairs=int(len(cell)), concordant=conc, discordant=disc, ties=int(len(cell)) - conc - disc,
                per_hemisphere=per_h)


def note_test3(resp, lv, P, regions):
    """Note test 3 (descriptive, amendment B). For each held-out block the Joy law (slope through the origin on
    sin|lambda|, per cycle x hemisphere, Hale-oriented regions only) is refitted on the training partition (outside the
    block and its guard, families of the block excluded); residuals of training and test rows use that slope. Then
    composition + T, + chi_s, + T + chi_s are fitted on the training residuals and scored on the block. Phases: the
    design fit and the score use the rows of the phase; the Joy law uses every training row."""
    _, Rs = E.signed_columns(lv, P)
    T = P["T0"].to_numpy() / E.T_SCALE
    designs = {"T": np.column_stack([lv.C, T]), "chi": np.column_stack([lv.C, Rs]), "T_chi": np.column_stack([lv.C, T, Rs])}
    fam = regions.family_id.to_numpy()
    groups = (pd.Series(lv.cycle.astype(str)) + lv.hemisphere).to_numpy()
    rate = P[f"R{E.W}"].to_numpy()
    guard = max(3, (E.W - 1) // 2)
    parts = []
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        train = ((lv.cr < lo - guard) | (lv.cr > hi + guard)) & ~np.isin(fam, fam[test])
        res = np.full(len(lv.cr), np.nan)
        for gname in np.unique(groups):
            gi = groups == gname
            ref = train & gi & (resp["hale"] == 1)
            x = resp["xjoy"][ref]
            if len(x) >= JOY_MIN and np.dot(x, x) > 0:
                slope = np.dot(x, resp["alpha"][ref]) / np.dot(x, x)
                res[gi] = resp["alpha"][gi] - slope * resp["xjoy"][gi]
        parts.append((test, train, res))

    def run(phase):
        sse = {k: 0.0 for k in designs}
        n_test = 0
        for test, train, res in parts:
            ev = test & phase & np.isfinite(res)
            fit = train & phase & np.isfinite(res)
            if not ev.any() or fit.sum() < lv.C.shape[1] + 3:
                continue
            n_test += int(ev.sum())
            for k, X in designs.items():
                beta = E.sse_for(np.ones(len(res)), np.nan_to_num(res), lv, fit, X)[1]
                sse[k] += float(np.sum(lv.w[ev] * (res[ev] - X[ev] @ beta) ** 2))
        ok = sse["T"] > 0
        return dict(n_scored=n_test, sse=sse, gain_chi_over_T=(1 - sse["chi"] / sse["T"]) if ok else None,
                    gain_Tchi_over_T=(1 - sse["T_chi"] / sse["T"]) if ok else None)

    ones = np.ones(len(lv.cr), bool)
    return dict(status="descrittivo (emendamento B)", all=run(ones), rise=run(rate > 0), decline=run(rate < 0))


# ----------------------------------------------------------------------------- T_sharp (amendment B)

def sharp_daily(family_of):
    """SHARP inventory -> one global daily instant: the T_REC nearest 12:00 TAI within +-6 h among ALL records of the day
    (tie: the earlier), chosen before any HARP filter. Records at that instant with |LON_FWT| <= 60, |LAT_FWT| <= 40 and
    finite USFLUX are kept. Returns (records, valid days with their CR)."""
    d = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "LAT_FWT", "LON_FWT", "USFLUX"]) for f in sorted(glob.glob(META))],
                  ignore_index=True)
    inst = pd.DataFrame({"T_REC": d.T_REC.unique()})
    t = pd.to_datetime(inst.T_REC.str[:19], format="%Y.%m.%d_%H:%M:%S")
    inst["day"], inst["t"] = t.dt.floor("D"), t
    inst["dist"] = (t - inst.day - pd.Timedelta(hours=12)).abs()
    inst = (inst[inst.dist <= pd.Timedelta(hours=SHARP_HOURS)].sort_values(["day", "dist", "t"])
            .drop_duplicates("day")[["day", "T_REC"]])
    jd = inst.day.map(pd.Timestamp.to_julian_date).to_numpy() + 0.5
    inst["cr"] = np.floor((jd - E.CR_EPOCH_JD) / E.CR_SYNODIC).astype(int)
    keep = d.merge(inst, on="T_REC")
    keep = keep[(keep.LON_FWT.abs() <= 60) & (keep.LAT_FWT.abs() <= 40) & np.isfinite(keep.USFLUX)].copy()
    keep["h"] = np.where(keep.LAT_FWT >= 0, "N", "S")
    fam = keep.HARPNUM.map(family_of)
    keep["family"] = fam.fillna(-keep.HARPNUM).astype(int)
    return keep.reset_index(drop=True), inst.reset_index(drop=True)


def tsharp_raw(keep, days, col=None, drop=()):
    """Per-hemisphere CR means of the daily sums (1e21 Mx) without the records whose `col` is in `drop`. Valid days with an
    empty hemisphere count 0; CRs with fewer than SHARP_MIN_DAYS valid days are missing."""
    k = keep if col is None else keep[~keep[col].isin(drop)]
    s = k.groupby(["day", "h"]).USFLUX.sum().unstack(fill_value=0.0).reindex(columns=["N", "S"], fill_value=0.0)
    tot = days.set_index("day").join(s).fillna({"N": 0.0, "S": 0.0})
    g = tot.groupby("cr")
    n = g.size()
    out = {}
    for h in ("N", "S"):
        v = (g[h].mean() / SHARP_UNIT).where(n >= SHARP_MIN_DAYS)
        out[h] = v.reindex(range(int(v.index.min()), int(v.index.max()) + 1))
    return out


def tsharp_predictors(lv, keep, days, groups, col):
    """Predictor table with T_sharp; `groups` maps a tuple of `col` values to drop -> row indices that use it."""
    P = None
    for drop, idx in groups.items():
        idx = np.asarray(idx)
        Pi = E.predictor_table(tsharp_raw(keep, days, col, drop), lv.hemisphere[idx], lv.x[idx])
        if P is None:
            P = pd.DataFrame(np.nan, index=range(len(lv.cr)), columns=Pi.columns)
        P.iloc[idx] = Pi.to_numpy()
    return P


def tsharp_scales(P_sh, P_syn):
    """Proxy-specific fixed scales (amendment B): T_sharp scale and rate scale have the same ratio to the median level and
    to the median |rate| (w = 7) as the T_syn scales on the same R1 rows."""
    t_ratio = E.T_SCALE / np.median(P_syn["T0"])
    r_ratio = E.RATE_SCALE / np.median(np.abs(P_syn[f"R{E.W}"]))
    return float(np.median(P_sh["T0"]) * t_ratio), float(np.median(np.abs(P_sh[f"R{E.W}"])) * r_ratio)


def tsharp_variant(S, resp):
    """T_sharp sensitivity (variant A, masked sample, descriptive): own family excluded (R1), HARPs of the cell excluded
    (C2); delta references from the R1 T_sharp predictors; proxy-specific scales."""
    cat = pd.read_csv(E.CATALOG, usecols=["HARPNUM", "family_id"])
    keep, days = sharp_daily(dict(zip(cat.HARPNUM, cat.family_id)))
    regs = S["regions"]
    lvR, lvC = S["lv"]["R1"], S["lv"]["C2"]
    gR = {}
    for i, f in enumerate(regs.family_id.to_numpy()):
        gR.setdefault((int(f),), []).append(i)
    P_R = tsharp_predictors(lvR, keep, days, gR, "family")
    reg = regs.loc[lvC.reg_index]
    harps = pd.Series(reg.HARPNUM.to_numpy()).groupby(lvC.member).apply(lambda s: tuple(sorted(s.tolist())))
    gC = {}
    for c, h in harps.items():
        gC.setdefault(h, []).append(int(c))
    P_C = tsharp_predictors(lvC, keep, days, gC, "HARPNUM")
    okR = P_R.notna().all(axis=1).to_numpy()
    okC = P_C.notna().all(axis=1).to_numpy()
    ts, rs = tsharp_scales(P_R[okR], lvR.predictors(S["raw"])[okR])
    out = dict(days_valid=int(len(days)), records=int(len(keep)), scales=dict(T=ts, rate=rs, unit_mx=SHARP_UNIT))
    t0, r0 = E.T_SCALE, E.RATE_SCALE
    try:
        E.T_SCALE, E.RATE_SCALE = ts, rs
        subR = subset(lvR, okR)
        ref = E.reference(subR, P_R[okR].reset_index(drop=True))
        out["ref"] = ref
        for level, lv, P, ok, y in (("R1", lvR, P_R, okR, resp["e"]), ("C2", lvC, P_C, okC, lvC.aggregate(resp["e"]))):
            r = E.procedure(y[ok], subset(lv, ok), P[ok].reset_index(drop=True), ref, with_cv=True)
            out[level] = dict(n=int(ok.sum()), n_all=int(len(ok)), fit=r)
    finally:
        E.T_SCALE, E.RATE_SCALE = t0, r0
    return out


# ----------------------------------------------------------------------------- full analysis of one response

def windows(y, lv, S, thr=None):
    """Other rate windows (descriptive): level kept at SG 7 (predictors built at w = 7), rate column, guard and delta
    reference quartiles of window w; thresholds are calibrated only for w = 7. With the variant-A summary, the margin
    statistics are compared with the w = 7 thresholds as a descriptive check (protocol, "Esclusione su tutte le finestre")."""
    P = lv.predictors(S["raw"])
    PR = S["lv"]["R1"].predictors(S["raw"])
    out = {}
    w7 = E.W
    try:
        for w in SENS_WINDOWS:
            E.W = w
            ref_w = E.reference(S["lv"]["R1"], PR)
            r = E.procedure(y, lv, P, ref_w, with_cv=True)
            out[str(w)] = dict(ref=ref_w, fit=r)
            if thr is not None:
                out[str(w)]["margins_vs_w7_thresholds"] = {
                    str(m): dict(statistic=r["margins"][m], threshold_w7=thr["margin"][str(m)], delta=r["delta"],
                                 same_direction_as_exclusion=bool(r["margins"][m] > thr["margin"][str(m)] and r["delta"] < m))
                    for m in E.MARGINS}
    finally:
        E.W = w7
    return out


def responses_for(level, lv, resp):
    """R1: e_i (primary) and the region analogue of (12). C2: (13) primary; (11)/(14) and (12)/(14) area-weighted checks."""
    if level == "R1":
        return "e", {"e": resp["e"], "shape_12": resp["e_shape"]}
    out = {"eps_13": lv.aggregate(resp["e"])}
    a = resp["area"][lv.reg_index]
    den = np.bincount(lv.member, weights=a, minlength=len(lv.rows))
    for lab, v in (("eps_11_over_14", resp["e"]), ("eps_12_over_14", resp["e_shape"])):
        out[lab] = np.bincount(lv.member, weights=a * v[lv.reg_index], minlength=len(lv.rows)) / den
    return "eps_13", out


def grid_profiles(y, lv, P):
    """Profiles of the M3 lag and of the M5 memory scale kappa (protocol: kappa reported with its profile)."""
    mask = np.ones(len(y), bool)
    lag = {l: E.fit_denominator(((P[f"T{l}"].to_numpy() / E.T_SCALE) ** 2)[:, None], y, lv, mask)[0] for l in E.LAGS}
    kap = {k: E.fit_denominator(((P[f"M{k}"].to_numpy() / E.T_SCALE) ** 2)[:, None], y, lv, mask)[0] for k in E.KAPPAS}
    rel = lambda d: {str(k): (v - min(d.values())) / min(d.values()) for k, v in d.items()}  # noqa: E731
    return dict(lag_sse=rel(lag), kappa_sse=rel(kap))


def shifted_raw(raw):
    """Integral-proxy sensitivity T - T_min: per hemisphere, the minimum of the transformed CR series is subtracted
    before smoothing (amendment B); returned on the physical scale so that the runner's transform gives T - T_min."""
    out = {}
    for h, s in raw.items():
        t = E.transform(s)
        t = t - t.min()
        out[h] = t ** 2 if E.SCALE == "sqrt" else t
    return out


def hide_tau(fit, r, summ):
    """If the power study finds tau unidentifiable, no point estimate is published: only the limits (Codex, round 2)."""
    limits = [[E.TAU_GRID[i], E.TAU_GRID[j]] for i, j in tau_segments(r["tau_profile"], summ["thresholds"]["tau"])]
    if not tau_identifiable(summ):
        fit.update(tau=None, tau_defined=None, tau_note="τ non identificabile nello studio di potenza: solo limiti",
                   tau_limits_days=limits)
    elif not r["tau_defined"]:  # a at the zero border: tau undefined (protocol), profile and limits kept (Codex, round 3)
        fit.update(tau=None, tau_note="a al bordo zero: τ non definito", tau_limits_days=limits)
    return fit


def analyse_level(level, ys, main, lv, P, S, summ, reps, verdict, resp):
    y, ref = ys[main], S["ref"]
    r = E.procedure(y, lv, P, ref, with_cv=True)
    out = dict(response=main, n=int(len(y)), fit={k: v for k, v in r.items() if k != "tau_profile"},
               tau_profile=dict(grid_days=list(E.TAU_GRID), values=r["tau_profile"]),
               profiles=grid_profiles(y, lv, P), blocks=block_table(y, lv, P), bic=bic_table(y, lv, P))
    if verdict:
        out["adequacy"] = adequacy_check(r, reps)
        out["verdicts"] = verdicts(r, summ, out["adequacy"])
        hide_tau(out["fit"], r, summ)
    out["checks"] = {k: E.procedure(v, lv, P, ref, with_cv=False) for k, v in ys.items() if k != main}
    out["hac_contrast"] = hac_contrast(y, lv, P, max(12, E.W - 1))
    out["note_test2"] = note_test2(y, lv, P)
    out["note_test4"] = note_test4(y, lv, P, ref)
    m = np.abs(lv.cr - CYCLE_MIN_CR) > MIN_GUARD
    out["cycle_minimum_excluded"] = dict(n=int(m.sum()), fit=E.procedure(y[m], subset(lv, m), P[m].reset_index(drop=True),
                                                                          ref, with_cv=True))
    C0 = lv.C
    try:
        lv.C = lv.Ctotal
        out["total_effect"] = E.procedure(y, lv, P, ref, with_cv=False)
    finally:
        lv.C = C0
    out["windows"] = windows(y, lv, S, summ["thresholds"] if verdict else None)
    if level == "R1":
        out["mixed_model"] = mixed_model(y, lv, P)
        out["note_test3"] = note_test3(resp, lv, P, S["regions"])
        w0, sw0 = lv.w.copy(), lv.sw.copy()
        try:
            for lab, w in (("unweighted", np.ones_like(w0)), ("sqrt_phi", np.sqrt(w0))):
                lv.w, lv.sw = w, np.sqrt(w)
                out[f"weights_{lab}"] = E.procedure(y, lv, P, ref, with_cv=False)
        finally:
            lv.w, lv.sw = w0, sw0
    if S["proxy"] == "integral":
        raw0 = shifted_raw(S["raw"])
        ref0 = E.reference(S["lv"]["R1"], S["lv"]["R1"].predictors(raw0))
        out["T_minus_Tmin"] = dict(ref=ref0, fit=E.procedure(y, lv, lv.predictors(raw0), ref0, with_cv=True))
    return out


def aggregation(R, C):
    """R1 (primary) against C2 (non-blind replica): any disagreement is "non robusto al livello di aggregazione"."""
    vr, vc = R.get("verdicts", {}), C.get("verdicts", {})
    keys = ("status", "reading", "margins")
    diff = [k for k in keys if vr.get(k) != vc.get(k)]
    return dict(differences=diff, reading="concordi" if not diff else "non robusto al livello di aggregazione")


def run_variant(scale, proxy, resp_reader, summ=None, reps=None):
    """Every analysis on one scale and proxy; verdicts only when a power summary is passed (variant A, masked)."""
    E.set_scale(scale)
    E.SETUP.clear()
    S = dict(E.setup(proxy), proxy=proxy)
    resp = resp_reader(S["regions"])
    out = dict(scale=scale, proxy=proxy, ref=S["ref"], verdicts_emitted=summ is not None)
    for level in ("R1", "C2"):
        lv = S["lv"][level]
        main, ys = responses_for(level, lv, resp)
        out[level] = analyse_level(level, ys, main, lv, lv.predictors(S["raw"]), S, summ and summ[level],
                                   reps and reps[level], summ is not None, resp)
    if summ is not None:
        out["aggregation"] = aggregation(out["R1"], out["C2"])
    return out, S, resp


def load_power(scale):
    summ, reps = {}, {}
    for level in ("R1", "C2"):
        summ[level] = json.loads((POWER / f"POWER_{level}_{scale}.json").read_text())
        rows = [json.loads(l) for l in (POWER / f"REPLICATES_{level}_{scale}.jsonl").read_text().splitlines()]
        reps[level] = [r for r in rows if r["phase"] == "ver" and r["variant"] == {}
                       and r["truth"]["kind"] in ("M0", "M1", "M3", "M5", "M2")]
    return summ, reps


def write_recount_inputs(out_dir, S, resp):
    """Inputs for Codex's independent recount (amendment B, section 5): every region with the ingredients of e_i, its C2
    cell, composition, weight, block and all predictors (levels, lags, rates, memory); every C2 cell with keys,
    composition, predictors and (13). Column names are those of the runner."""
    lvR, lvC = S["lv"]["R1"], S["lv"]["C2"]
    regs = S["regions"]
    cell_of = np.full(len(regs), -1)
    cell_of[lvC.reg_index] = lvC.member
    for level, lv in (("R1", lvR), ("C2", lvC)):
        P = lv.predictors(S["raw"])
        if level == "R1":
            df = regs[["HARPNUM", "T_REC", "family_id", "x", "phi_mx", "d_cm", "lat_mean_deg", "age_days"]].copy()
            for k, c in (("tilt", "tilt_deg"), ("hale", "hale_sign"), ("area", "area_cm2"), ("alpha", "alpha_joy_deg"),
                         ("xjoy", "latitude_joy")):
                df[c] = resp[k]
            df["c2_cell"] = cell_of
            df["response_e_mm"] = resp["e"]
        else:
            # Codex's verifier merges this file on (cr, hemisphere) and rebuilds response and composition from R1:
            # keys and predictors only; the cell details go to a separate file
            keys = pd.DataFrame({"cr": lv.cr, "hemisphere": lv.hemisphere})
            pd.concat([keys, P.reset_index(drop=True)], axis=1).to_csv(
                Path(out_dir) / f"ROWS_{level}_{E.SCALE}_{S['proxy']}.csv", index=False)
            df = lv.rows[["n", "phi", "wl", "mphi", "age"]].copy()
            df["c2_cell"] = np.arange(len(lv.rows))
            df["response_eps13_mm"] = lv.aggregate(resp["e"])
        df["cr"], df["hemisphere"], df["cycle"], df["block"], df["weight"] = lv.cr, lv.hemisphere, lv.cycle, lv.block, lv.w
        for j in range(lv.C.shape[1]):
            df[f"C{j}"] = lv.C[:, j]
        for c in P.columns:
            df[c] = P[c].to_numpy()
        name = "ROWS" if level == "R1" else "CELLS_DETAIL"
        df.to_csv(Path(out_dir) / f"{name}_{level}_{E.SCALE}_{S['proxy']}.csv", index=False)


def observed(out):
    gate()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    summ, reps = load_power("sqrt")
    res = {}
    res["A_primary"], S, resp = run_variant("sqrt", "masked", read_response, summ, reps)
    write_recount_inputs(out, S, resp)
    res["A_tsharp"] = tsharp_variant(S, resp)
    res["A_integral"] = run_variant("sqrt", "integral", read_response)[0]
    res["B_direct"] = run_variant("direct", "masked", read_response)[0]  # descriptive: no verdict
    res["receipt_stage_b_sha256"] = E.sha(STAGE_B)
    (out / "OBSERVED.json").write_text(json.dumps(clean(res), indent=1, allow_nan=False, ensure_ascii=False) + "\n")
    print("observed fit written:", out / "OBSERVED.json")


# ----------------------------------------------------------------------------- selftest (synthetic only)

def selftest():
    def trap(*a, **k):
        raise AssertionError("observed response read in selftest")

    rng = np.random.default_rng(7)

    def synthetic(regions):
        e, _ = E.simulate(rng, regions, E.SETUP["raw"], E.SETUP["Pstar"], {"kind": "M2", "delta": 0.3}, {}, E.SETUP["ref"])
        n = len(e)
        lat = regions.lat_mean_deg.to_numpy()
        d = regions.d_cm.to_numpy() / 1e8
        hale = np.where(rng.random(n) < 0.9, 1, -1)
        # tilt consistent with e = d cos(lat) sign(lat) sin(tilt) H, so that exports can be recounted
        tilt = np.degrees(np.arcsin(np.clip(e / (d * np.cos(np.radians(lat)) * np.sign(lat) * hale), -1, 1)))
        return dict(e=e, e_shape=e / d, area=10 ** rng.uniform(18, 19.5, n),
                    alpha=30 * np.sin(np.radians(np.abs(lat))) + rng.standard_normal(n) * 20,
                    xjoy=np.sin(np.radians(np.abs(lat))), hale=hale, tilt=tilt)

    global read_response
    real, read_response = read_response, trap
    try:
        fake = dict(thresholds=dict(detect=1e-8, form2=1e-8, s0=1e-8, pred1=1e-8, eq19=1e-8, tau=0.05,
                                    margin={str(m): 0.0 for m in E.MARGINS}),
                    margins_declarable={str(m): dict(declarable=(m != 0.05)) for m in E.MARGINS},
                    form2_specificity=dict(form2_claimable=True),
                    scenarios=[dict(truth={"kind": "M2", "delta": 0.3}, variant={}, identified=[0.9, 0.85, 0.94])])
        reps_ok = [dict(adequacy={k: dict(sd_cell=v, ar1_cell=a) for k in ("M1", "M2")}) for v, a in ((0.0, -1.0), (1e9, 1.0))]
        res, S, resp = run_variant("sqrt", "masked", synthetic, {"R1": fake, "C2": fake}, {"R1": reps_ok, "C2": reps_ok})
        R, C = res["R1"], res["C2"]
        v = R["verdicts"]
        assert v["status"] == "calibrato" and v["margins"]["0.05"] == "insensibile a m", v
        assert set(C["checks"]) == {"eps_11_over_14", "eps_12_over_14"} and set(R["checks"]) == {"shape_12"}
        assert set(R["windows"]) == set(C["windows"]) == {"3", "5", "11", "15"}
        assert R["windows"]["3"]["ref"]["q3"] != R["windows"]["15"]["ref"]["q3"]  # own delta reference per window
        assert "total_effect" in C and R["cycle_minimum_excluded"]["n"] < R["n"]
        assert C["cycle_minimum_excluded"]["n"] <= C["n"]  # masked C2: no cell within +-6 CR of CR 2223
        assert set(R["note_test4"]["per_hemisphere"]) == {"N", "S"}
        assert R["note_test3"]["status"].startswith("descrittivo") and R["note_test3"]["all"]["n_scored"] > 0
        assert str(EPISODE_BLOCK) in R["blocks"]["sse"]["M1"] and "all" in R["blocks"]["gains_by_omitted_block"]["M2_over_M1"]
        assert R["bic"]["M2"]["k"] == R["bic"]["M1"]["k"] + 1 == S["lv"]["R1"].C.shape[1] + 2
        assert E.W == 7 and E.SCALE == "sqrt"
        # verdict rules: failed adequacy or a non-finite statistic suspends; tau not identifiable -> limits only
        r = E.procedure(resp["e"], S["lv"]["R1"], S["lv"]["R1"].predictors(S["raw"]), S["ref"])
        assert verdicts(r, fake, dict(calibrated=False))["status"] == "non calibrato"
        assert verdicts(dict(r, detect=float("nan")), fake, dict(calibrated=True))["status"] == "non calibrato"
        assert verdicts(dict(r, delta=None), fake, dict(calibrated=True))["status"] == "non calibrato"
        fake2 = copy.deepcopy(fake)
        fake2["scenarios"][0]["identified"] = [0.5, 0.4, 0.6]
        v2 = verdicts(r, fake2, dict(calibrated=True))
        assert v2["tau"]["identified"] is None and "limits_days" in v2["tau"] and v2["reading"] != "forma (2) sostenuta"
        f2 = hide_tau({k: x for k, x in r.items() if k != "tau_profile"}, r, fake2)
        assert f2["tau"] is None and f2["tau_defined"] is None and "tau_limits_days" in f2
        assert hide_tau(dict(tau=400), dict(r, tau_defined=True), fake)["tau"] == 400
        assert hide_tau(dict(tau=400), dict(r, tau_defined=False), fake)["tau"] is None
        assert verdicts(dict(r, tau_defined=False), fake, dict(calibrated=True))["tau"]["estimate_days"] is None
        js = json.dumps(clean({0.1: float("nan"), "x": [np.float64("inf"), np.int64(3), np.bool_(True)]}), allow_nan=False)
        assert js == '{"0.1": null, "x": [null, 3, true]}', js
        assert res["aggregation"]["reading"] in ("concordi", "non robusto al livello di aggregazione")
        assert set(R["profiles"]["kappa_sse"]) == {str(k) for k in E.KAPPAS} and min(R["profiles"]["lag_sse"].values()) == 0
        assert "margins_vs_w7_thresholds" in R["windows"]["5"]
        t4 = R["note_test4"]
        assert t4["concordant"] + t4["discordant"] + t4["ties"] == t4["pairs"]
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            write_recount_inputs(d, S, resp)
            rows = pd.read_csv(Path(d) / "ROWS_R1_sqrt_masked.csv")
            cells = pd.read_csv(Path(d) / "CELLS_DETAIL_C2_sqrt_masked.csv")
            keys = pd.read_csv(Path(d) / "ROWS_C2_sqrt_masked.csv")
            assert list(keys.columns[:2]) == ["cr", "hemisphere"] and "weight" not in keys and len(keys) == len(cells)
            assert {"T6", "M8", "R15", "tilt_deg", "c2_cell"} <= set(rows.columns) and len(cells) == len(S["lv"]["C2"].cr)
            # (13) recomputed from the region file
            g = rows[rows.c2_cell >= 0].assign(pe=lambda t: t.phi_mx * t.response_e_mm).groupby("c2_cell")
            assert np.allclose((g.pe.sum() / g.phi_mx.sum()).to_numpy(), cells.response_eps13_mm.to_numpy())
            # Codex's independent verifier on the synthetic exports (no receipt, no out-of-block part)
            import subprocess
            cp = subprocess.run([sys.executable, RECOUNT, str(Path(d) / "ROWS_R1_sqrt_masked.csv"),
                                 str(Path(d) / "ROWS_C2_sqrt_masked.csv"), "--synthetic", "--no-cv"],
                                capture_output=True, text=True, check=True)
            rc = json.loads(cp.stdout)
            for level, mine in (("R1", R["fit"]), ("C2", C["fit"])):
                for k in ("M0", "M1", "M2", "E18", "E19"):
                    if k in rc[level]["sse"] and k in mine["sse"]:
                        assert abs(rc[level]["sse"][k] / mine["sse"][k] - 1) < 1e-6, (level, k, rc[level]["sse"][k], mine["sse"][k])
                assert rc[level]["tau"] == mine["tau"] and abs(rc[level]["delta"] - mine["delta"]) < 1e-6, (level, rc[level], mine)
        if (POWER / "REPLICATES_R1_sqrt.jsonl").is_file():
            rs = recompute_summary("R1", "sqrt")
            assert "thresholds" in rs and E.SCALE == "sqrt"
        bad_reps = [dict(adequacy={k: dict(sd_cell=1.0, ar1_cell=None) for k in ("M1", "M2")})]
        assert adequacy_check(r, bad_reps)["calibrated"] is False
        assert adequacy_check(dict(r, adequacy=None), reps_ok)["calibrated"] is False
        # tau segments: an interval touching the grid edge is not closed
        prof = [1.0] * len(E.TAU_GRID)
        prof[5] = prof[6] = 0.0
        assert tau_segments(prof, 0.05) == [[5, 6]]
        # T_sharp: one global instant per day, own family / cell excluded, proxy-specific scales
        ts = tsharp_variant(S, resp)
        assert 5533 <= ts["days_valid"] <= 5649, ts["days_valid"]
        assert ts["R1"]["n"] > 0.8 * ts["R1"]["n_all"] and ts["C2"]["n"] > 0.8 * ts["C2"]["n_all"], ts
        assert E.T_SCALE == E.SCALES["sqrt"][0] and E.RATE_SCALE == E.SCALES["sqrt"][1]
        # integral proxy: T - T_min sensitivity
        resI = run_variant("sqrt", "integral", synthetic)[0]
        assert "T_minus_Tmin" in resI["R1"] and "T_minus_Tmin" not in R
        sh = shifted_raw(S["raw"])
        assert all(abs(float(np.nanmin(E.transform(sh[h])))) < 1e-12 for h in sh)
        # variant B: descriptive, no verdicts
        resB = run_variant("direct", "masked", synthetic)[0]
        assert "verdicts" not in resB["R1"] and resB["verdicts_emitted"] is False
        # gate refuses without a stage-B receipt, before reading any response
        if not STAGE_B.is_file():
            try:
                gate()
                raise AssertionError("gate did not refuse")
            except SystemExit as exc:
                assert "stage-B" in str(exc)
        print("selftest passed", json.dumps(dict(tsharp_days=ts["days_valid"], tsharp_scales=ts["scales"],
                                                 tsharp_n=[ts["R1"]["n"], ts["R1"]["n_all"], ts["C2"]["n"],
                                                           ts["C2"]["n_all"]]), default=float))
    finally:
        read_response = real
        E.set_scale("sqrt")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["selftest", "observed", "freeze-b"])
    p.add_argument("--out", default=str(E.OUT / "OBSERVED"))
    p.add_argument("--approval", default="")
    p.add_argument("--freeze-commit", default="")
    a = p.parse_args()
    if a.mode == "selftest":
        selftest()
    elif a.mode == "freeze-b":
        write_stage_b(a.approval, a.freeze_commit)
    else:
        observed(a.out)


if __name__ == "__main__":
    main()
