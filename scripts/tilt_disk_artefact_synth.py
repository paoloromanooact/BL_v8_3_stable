"""Synthetic check 3a: can measurement artefacts that grow with the distance from the central meridian produce the
within-minus-between tilt contrast (P1, +-40 deg) and its shift from +-40 to +-50 deg, under a true null contrast?
Protocol docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH_DRAFT.md (draft; frozen text docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md).

Reuses the archived module of the daily run (sample, estimate, simulate) on the real design: the synthetic response is
generated once on W (+-50 deg, same HARPs as the +-40 deg sample) and estimated on W and on C (+-40 deg). Anchors of the
artefact amplitudes come from the held-out families. Common random numbers: replica r uses default_rng(SEED + r) in every
scenario.

    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_disk_artefact_synth.py --selftest
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_disk_artefact_synth.py --pilot 5      # timing only, nothing written
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_disk_artefact_synth.py --run --workers 4
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204"
MODULE = RUN / "tilt_within_harp_local.py"
EPOCHS = RUN / "risultati/EPOCHS.csv"
RESULT = RUN / "risultati/RESULT.json"
SENS = ROOT / "reviews/BL_HANDOFF_CODEX_20261205/sensibilita_pilota/SENSIBILITA.json"
PROTOCOL = ROOT / "docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md"
FREEZE = ROOT / "docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH_FREEZE.json"
OUT = ROOT / "results/TILT_DISK_ARTEFACT_SYNTH"

SEED = 36_800_000                 # zone 36_800_000-36_800_999 (replica r -> SEED + r, all scenarios)
N_REP = 500
BETA = 6.0
P_MIN = 0.05
KEYS = ("C_w", "C_b", "C_w_minus_C_b")

SCENARIOS = {                     # name: beta, flux bias a, flux noise k, tilt noise k, tilt out-of-model sign, tilt shrink k, anchors
    "N0": dict(), "N0_b0": dict(beta=0.0),
    "FB_p1": dict(fb=1.0), "FB_p05": dict(fb=0.5), "FB_m1": dict(fb=-1.0),
    "FN_1": dict(fn=1.0), "FN_2": dict(fn=2.0), "TN_1": dict(tn=1.0),
    "TO_p": dict(to=1.0), "TO_m": dict(to=-1.0), "TS_p": dict(ts=0.10), "TS_m": dict(ts=-0.10),
    "C1": dict(fb=1.0, fn=1.0, tn=1.0), "C1_b0": dict(beta=0.0, fb=1.0, fn=1.0, tn=1.0),
    "C2": dict(fb=1.0, fn=1.0, tn=1.0, ts=0.10), "C3": dict(fb=1.0, fn=1.0, tn=1.0, ts=-0.10),
    "C4": dict(fb=1.0, fn=1.0, tn=1.0, to=1.0), "C5": dict(fb=1.0, fn=1.0, tn=1.0, to=-1.0),
    "C1_main": dict(fb=1.0, fn=1.0, tn=1.0, anchors="main")}
ANCHORED = ("FB_p1", "FB_p05", "FN_1", "TN_1", "C1", "C2", "C3", "C4", "C5")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_module():
    spec = importlib.util.spec_from_file_location("tilt_daily_frozen", MODULE)
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    return d


# ---------------------------------------------------------------- data, samples, anchors

def _filter(e):
    """Same filters as SENSIBILITA.json: finite ell, USFLUX > 0, >= 2 epochs per HARP."""
    e = e[np.isfinite(e.ell) & e.USFLUX.gt(0)]
    return e[e.groupby("HARPNUM").HARPNUM.transform("size").ge(2)].reset_index(drop=True)


def samples(d):
    h = d.harp_table()
    peak = d.flux_max_time(h.index)
    hold = d.holdout_families(h)
    fam = set(h.family_id) - hold
    E = pd.read_csv(EPOCHS, low_memory=False)
    C = _filter(d.sample(E, h, peak, 40, fam))
    W = d.sample(E, h, peak, 50, fam)
    W = _filter(W[W.HARPNUM.isin(C.HARPNUM)])
    Wh = _filter(d.sample(E, h, peak, 50, hold))
    pos = pd.Series(np.arange(len(W)), index=pd.MultiIndex.from_arrays([W.HARPNUM, W.T_REC]))
    c_in_w = pos.reindex(pd.MultiIndex.from_arrays([C.HARPNUM, C.T_REC])).to_numpy()
    if np.isnan(c_in_w.astype(float)).any():
        raise SystemExit("C is not a subset of W")
    return C, W, Wh, c_in_w.astype(int)


def anchors(d, e):
    """f(L) [dex], sigma_F(L) [dex], sigma_T(L) [deg] from sample e (+-50 deg), as tables over |LON| class centres."""
    g = e.HARPNUM.to_numpy()
    a = e.LON_FWT.abs().to_numpy()
    lc = d._demean(g, e.ell.to_numpy(float))[0]
    b5 = np.clip((a // 5).astype(int), 0, 9)
    f = np.array([lc[b5 == k].mean() for k in range(10)])
    t = d.t_days(e.T_REC.to_numpy())
    o = np.lexsort((t, g))
    gs, ts, ls, as_ = g[o], t[o], e.ell.to_numpy(float)[o], a[o]
    same = (gs[1:] == gs[:-1]) & (np.diff(ts) < 1.1)
    dl = np.diff(ls)[same]
    am = ((as_[1:] + as_[:-1]) / 2)[same]
    b10 = np.clip((am // 10).astype(int), 0, 4)
    v = np.array([dl[b10 == k].var() for k in range(5)])
    sF = np.sqrt(np.maximum(v - v[0], 0.0) / 2.0)
    yc, lonc, l2c = d._demean(g, e.y.to_numpy(float), e.LON_FWT.to_numpy(float), e.LON_FWT.to_numpy(float) ** 2)
    X = np.column_stack([lonc, l2c])
    res = yc - X @ np.linalg.lstsq(X, yc, rcond=None)[0]
    bt = np.clip((a // 10).astype(int), 0, 4)
    sd = np.array([res[bt == k].std() for k in range(5)])
    sT = np.sqrt(np.maximum(sd ** 2 - sd[0] ** 2, 0.0))
    return dict(centres5=[2.5 + 5 * k for k in range(10)], f=f.tolist(), n_f=np.bincount(b5, minlength=10).tolist(),
                centres10=[5.0 + 10 * k for k in range(5)], diff_var=v.tolist(), sigma_F=sF.tolist(),
                n_pairs_sigma_F=np.bincount(b10, minlength=5).tolist(), resid_sd=sd.tolist(), sigma_T=sT.tolist(),
                n_sigma_T=np.bincount(bt, minlength=5).tolist(),
                n_epochs=len(e), n_harps=int(e.HARPNUM.nunique()), n_pairs=int(same.sum()))


def profiles(anc, lon):
    a = np.abs(lon)
    return (np.interp(a, anc["centres5"], anc["f"]), np.interp(a, anc["centres10"], anc["sigma_F"]),
            np.interp(a, anc["centres10"], anc["sigma_T"]))


# ---------------------------------------------------------------- one replica

def replicate(d, C, W, cw, npar, anc, spec, rng, noise=True):
    """Synthetic response on W with the scenario's artefacts; returns the estimates on C (+-40) and W (+-50)."""
    beta = spec.get("beta", BETA)
    lon = W.LON_FWT.to_numpy(float)
    f, sF, sT = profiles(anc[spec.get("anchors", "holdout")], lon)
    ell_real = W.ell.to_numpy(float)
    ell_true = ell_real - spec.get("fb", 0.0) * f
    d.GENERATORS["_3a"] = dict(beta_pre=beta, beta_post=beta, beta_b=beta)
    y = d.simulate(W.assign(ell=ell_true), npar, "_3a", rng, noise=noise)
    z = rng.standard_normal(len(W))
    zp = rng.standard_normal(len(W))
    ell_meas = ell_real + (spec.get("fn", 0.0) * sF * z if noise else 0.0)
    y = y * (1.0 - spec.get("ts", 0.0) * (np.abs(lon) / 50.0) ** 2)
    y = y + spec.get("to", 0.0) * (2.0 * (lon / 40.0) ** 3 + 1.5 * np.abs(lon / 40.0) ** 3)
    y = y + (spec.get("tn", 0.0) * sT * zp if noise else 0.0)
    eW = W.assign(y=y, ell=ell_meas)
    eC = C.assign(y=y[cw], ell=ell_meas[cw])
    e40, e50 = d.estimate(eC), d.estimate(eW)
    out = {f"{k}_40": float(e40[k]) for k in KEYS}
    out.update({f"{k}_50": float(e50[k]) for k in KEYS})
    out["shift"] = out["C_w_minus_C_b_50"] - out["C_w_minus_C_b_40"]
    return out


_G = {}


def _init():
    d = load_module()
    C, W, Wh, cw = samples(d)
    npar = json.loads(RESULT.read_text())["noise"]
    _G.update(d=d, C=C, W=W, cw=cw, npar=npar, anc=dict(holdout=anchors(d, Wh), main=anchors(d, W)))


def _job(r):
    out = []
    for name, spec in SCENARIOS.items():
        rng = np.random.default_rng(SEED + r)
        res = replicate(_G["d"], _G["C"], _G["W"], _G["cw"], _G["npar"], _G["anc"], spec, rng)
        out.append(dict(scenario=name, rep=r, seed=SEED + r, **res))
    return out


# ---------------------------------------------------------------- summary, gate, run

def observed():
    s = json.loads(SENS.read_text())
    c40 = s["40"]["P1"]["C_w_minus_C_b"]["estimate"]
    return dict(C40=c40, shift=s["paired_window_comparison"]["P1"]["estimate"], C50=s["50_same_HARP"]["P1"]["C_w_minus_C_b"]["estimate"])


def summarise(reps, struct, obs):
    """Per scenario: non-finite replicas counted (scenario not valid if any), counts and Monte Carlo SE of the
    probabilities, quantiles, structural part and the paired difference from N0 (same random numbers)."""
    rows = []
    base = reps[reps.scenario == "N0"].set_index("rep")
    for name in SCENARIOS:
        r = reps[reps.scenario == name].set_index("rep")
        n = len(r)
        fin = np.isfinite(r[["C_w_minus_C_b_40", "C_w_minus_C_b_50", "shift"]].to_numpy()).all(axis=1)
        rf = r[fin]
        nf = int(fin.sum())
        k1 = int((rf.C_w_minus_C_b_40 >= obs["C40"]).sum())
        k2 = int((rf["shift"] <= obs["shift"]).sum())
        k12 = int(((rf.C_w_minus_C_b_40 >= obs["C40"]) & (rf["shift"] <= obs["shift"])).sum())
        p1, p2, p12 = (k / nf if nf else np.nan for k in (k1, k2, k12))
        valid = nf == n == N_REP
        row = dict(scenario=name, anchored=name in ANCHORED, n_rep=n, n_finite=nf, valid=valid,
                   n_C40_ge_obs=k1, P_C40_ge_obs=p1, mc_se_P1=float(np.sqrt(p1 * (1 - p1) / nf)) if nf else np.nan,
                   n_shift_le_obs=k2, P_shift_le_obs=p2, mc_se_P2=float(np.sqrt(p2 * (1 - p2) / nf)) if nf else np.nan,
                   n_both=k12, P_both=p12, mc_se_both=float(np.sqrt(p12 * (1 - p12) / nf)) if nf else np.nan,
                   reproduces_R1=bool(valid and p1 >= P_MIN), reproduces_R2=bool(valid and p2 >= P_MIN))
        for col in [f"{k}_{w}" for w in (40, 50) for k in KEYS] + ["shift"]:
            q = np.nanquantile(rf[col], [0.025, 0.5, 0.975])
            row.update({f"{col}_mean": float(rf[col].mean()), f"{col}_sd": float(rf[col].std()),
                        f"{col}_q025": float(q[0]), f"{col}_q50": float(q[1]), f"{col}_q975": float(q[2])})
        for col, tag in (("C_w_minus_C_b_40", "dC40"), ("shift", "dshift")):
            dd = (r[col] - base[col].reindex(r.index)).to_numpy()
            dd = dd[np.isfinite(dd)]
            q = np.quantile(dd, [0.025, 0.975]) if len(dd) else (np.nan, np.nan)
            row.update({f"paired_{tag}_vs_N0_mean": float(dd.mean()) if len(dd) else np.nan,
                        f"paired_{tag}_vs_N0_q025": float(q[0]), f"paired_{tag}_vs_N0_q975": float(q[1])})
        row.update({f"struct_{k}": v for k, v in struct[name].items()})
        rows.append(row)
    return pd.DataFrame(rows)


def gate():
    probs = []
    if not (PROTOCOL.exists() and FREEZE.exists()):
        return ["protocol not frozen"]
    fz = json.loads(FREEZE.read_text())
    if sha(PROTOCOL) != fz.get("sha256"):
        probs.append("protocol text differs from the receipt")
    if sha(__file__) != fz.get("script_sha256"):
        probs.append("script differs from the receipt")
    for k, p in (("module_sha256", MODULE), ("epochs_sha256", EPOCHS), ("result_sha256", RESULT), ("sens_sha256", SENS)):
        if sha(p) != fz.get(k):
            probs.append(f"input {p.name} differs from the receipt")
    fc = str(fz.get("freeze_commit", ""))
    anc = fc and subprocess.run(["git", "merge-base", "--is-ancestor", fc, "HEAD"], cwd=ROOT).returncode == 0
    blob = subprocess.run(["git", "show", f"{fc}:docs/{PROTOCOL.name}"], cwd=ROOT, capture_output=True) if fc else None
    if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz.get("sha256")):
        probs.append("freeze commit missing, not an ancestor of HEAD, or without this protocol")
    head = subprocess.run(["git", "show", f"HEAD:scripts/{Path(__file__).name}"], cwd=ROOT, capture_output=True)
    if head.returncode != 0 or hashlib.sha256(head.stdout).hexdigest() != sha(__file__):
        probs.append("script differs from HEAD")
    if OUT.exists():
        probs.append("output directory exists (single run)")
    return probs


def check_inputs(d, C, W):
    """The estimator on the real data reproduces the recorded estimates (SENSIBILITA.json)."""
    s = json.loads(SENS.read_text())
    e40, e50 = d.estimate(C), d.estimate(W)
    ok = (len(C) == s["40"]["n_epochs"] and len(W) == s["50_same_HARP"]["n_epochs"]
          and all(abs(e40[k] - s["40"]["P1"][k]["estimate"]) < 1e-6 for k in KEYS)
          and all(abs(e50[k] - s["50_same_HARP"]["P1"][k]["estimate"]) < 1e-6 for k in KEYS))
    return ok, dict(n40=len(C), n50=len(W), C40=e40["C_w_minus_C_b"], C50=e50["C_w_minus_C_b"])


def structural(d, C, W, cw, npar, anc):
    """Deterministic part of each scenario (no sigma_h, no AR noise, no random artefacts)."""
    out = {}
    for name, spec in SCENARIOS.items():
        r = replicate(d, C, W, cw, npar, anc, spec, np.random.default_rng(0), noise=False)
        out[name] = {k: r[k] for k in ("C_w_minus_C_b_40", "C_w_minus_C_b_50", "shift", "C_w_40", "C_b_40")}
    return out


def run(workers, n_rep=N_REP, pilot=False):
    if not pilot:
        probs = gate()
        if probs:
            sys.exit("gate: " + "; ".join(probs))
    _init()
    d, C, W, cw, npar, anc = (_G[k] for k in ("d", "C", "W", "cw", "npar", "anc"))
    ok, info = check_inputs(d, C, W)
    if not ok:
        sys.exit(f"input check failed: {info}")
    obs = observed()
    struct = structural(d, C, W, cw, npar, anc)
    t0 = time.time()
    with Pool(workers, initializer=_init) as pool:
        rows = [x for chunk in pool.imap(_job, range(n_rep), chunksize=2) for x in chunk]
    dt = time.time() - t0
    reps = pd.DataFrame(rows)
    summ = summarise(reps, struct, obs)
    print(f"{n_rep} replicas x {len(SCENARIOS)} scenarios in {dt:.0f} s ({dt / n_rep:.2f} s per replica, {workers} workers)")
    print(summ[["scenario", "valid", "n_C40_ge_obs", "n_shift_le_obs", "n_both", "C_w_minus_C_b_40_mean", "shift_mean",
                "paired_dC40_vs_N0_mean", "struct_C_w_minus_C_b_40", "struct_shift"]].round(3).to_string(index=False))
    if pilot:
        return 0
    tmp = OUT.parent / (OUT.name + ".tmp")
    tmp.mkdir(parents=True)
    reps.to_csv(tmp / "REPLICHE.csv.gz", index=False)
    summ.to_csv(tmp / "SCENARI.csv", index=False)
    (tmp / "ANCORE.json").write_text(json.dumps(anc, indent=2) + "\n")
    fz = json.loads(FREEZE.read_text())
    meta = dict(protocol_sha256=sha(PROTOCOL), freeze_receipt_sha256=sha(FREEZE), freeze_commit=fz["freeze_commit"],
                script_sha256=sha(__file__), module_sha256=sha(MODULE), epochs_sha256=sha(EPOCHS), result_sha256=sha(RESULT),
                sens_sha256=sha(SENS), git_head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
                seed=SEED, n_rep=n_rep, beta=BETA, p_min=P_MIN, observed=obs, input_check=info, noise=npar, seconds=dt,
                reading=dict(R1_anchored=[n for n in ANCHORED if bool(summ.set_index("scenario").loc[n, "reproduces_R1"])],
                             R2_anchored=[n for n in ANCHORED if bool(summ.set_index("scenario").loc[n, "reproduces_R2"])]))
    meta["products_sha256"] = {p.name: sha(p) for p in sorted(tmp.iterdir())}
    (tmp / "META.json").write_text(json.dumps(meta, indent=2, default=float) + "\n")
    tmp.rename(OUT)
    print(f"written {OUT}; anchored scenarios reproducing R1: {meta['reading']['R1_anchored']}; R2: {meta['reading']['R2_anchored']}")
    return 0


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")

    _init()
    d, C, W, cw, npar, anc = (_G[k] for k in ("d", "C", "W", "cw", "npar", "anc"))
    good, info = check_inputs(d, C, W)
    ok("real estimates reproduced (SENSIBILITA.json)", good, info)
    ok("C rows found in W", len(cw) == len(C) and np.array_equal(W.HARPNUM.to_numpy()[cw], C.HARPNUM.to_numpy()))
    r0 = replicate(d, C, W, cw, npar, anc, {}, np.random.default_rng(0), noise=False)
    ok("structural contrast null at +-50 without artefacts (truth defined on W)", abs(r0["C_w_minus_C_b_50"]) < 1e-8
       and abs(r0["C_w_50"] - BETA * d.SIN16) < 1e-8 and abs(r0["C_b_50"] - BETA * d.SIN16) < 1e-8, r0)
    ok("structural offset at +-40 small (s and lbar recomputed in the window, declared)", abs(r0["C_w_minus_C_b_40"]) < 0.1,
       r0["C_w_minus_C_b_40"])
    lon = W.LON_FWT.to_numpy(float)
    base = replicate(d, C, W, cw, npar, anc, {}, np.random.default_rng(7))
    eW = W.assign(y=d.simulate(W, npar, "_3a", np.random.default_rng(7)))
    q = eW.assign(y=eW.y + 0.05 * lon + 3.0 * (lon / 40.0) ** 2)
    dq = abs(d.estimate(q)["C_w"] - d.estimate(eW)["C_w"])
    ok("tilt distortion linear + quadratic in LON leaves C_w unchanged", dq < 1e-8, dq)
    shift_h = eW.assign(ell=eW.ell + 0.3 * (eW.HARPNUM.to_numpy() % 7))
    ds = abs(d.estimate(shift_h)["C_w"] - d.estimate(eW)["C_w"])
    ok("constant per-HARP flux shift leaves C_w unchanged", ds < 1e-8, ds)
    again = replicate(d, C, W, cw, npar, anc, {}, np.random.default_rng(7))
    ok("same seed, same numbers", again == base)
    fb = replicate(d, C, W, cw, npar, anc, dict(fb=1.0), np.random.default_rng(0), noise=False)
    ok("flux-bias scenario changes the structural contrast (artefact reaches the estimator)", abs(fb["C_w_minus_C_b_40"]) > 1e-6, fb["C_w_minus_C_b_40"])
    a = anc["holdout"]
    ok("anchors finite and non-negative noise", all(np.isfinite(a[k]).all() for k in ("f", "sigma_F", "sigma_T"))
       and min(a["sigma_F"]) >= 0 and min(a["sigma_T"]) >= 0, {k: np.round(a[k], 3).tolist() for k in ("f", "sigma_F", "sigma_T")})
    ok("seed zone", SEED + N_REP - 1 <= 36_800_999)
    t0 = time.time()
    _job(0)
    print(f"one replica (all {len(SCENARIOS)} scenarios): {time.time() - t0:.2f} s")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--pilot", type=int, metavar="N_REP")
    g.add_argument("--run", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    sys.exit(run(a.workers, n_rep=a.pilot, pilot=True) if a.pilot else run(a.workers))
