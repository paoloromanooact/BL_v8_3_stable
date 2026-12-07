"""Synthetic check 3a-a: can a tilt distortion that depends JOINTLY on flux and longitude produce the within-minus-between
contrast at +-40 deg (R1) and its drop at +-50 deg (R2) under a null true contrast, or the drop alone under a constant true
contrast (attenuation)? Protocol docs/PROTOCOL_TILT_FLUX_LON_SYNTH_DRAFT.md §3 (draft; frozen text
docs/PROTOCOL_TILT_FLUX_LON_SYNTH.md). Part (b), descriptive by |LON| bands, is not in this script.

Reuses UNCHANGED the frozen 3a script (scripts/tilt_disk_artefact_synth.py: archived daily module, samples, anchors, observed
values, input check) and the archived generator; adds only the distortions of §3.2:
    g(L) = (|LON|/50)^2,  FLw: y += a g(L) (ell - ellbar_h),  FLa: y += a g(L) (ell - ell_ref)
with ellbar_h the per-HARP mean of ell on W and ell_ref the median of ell on the held-out +-50 deg sample. a_1 (§3.3): the
distortion with a = 1 is residualised as sigma_T in 3a (HARP effects, LON and LON^2 removed on the held-out +-50 deg epochs) and
a_1 makes the SD of the residualised distortion on the held-out 40-50 deg epochs equal to sigma_T(45 deg) of the 3a anchors.
Draw order of 3a kept (simulate, then the two unused normal vectors), so N0 equals the 3a replica with the same seed.
Common random numbers: replica r uses default_rng(SEED + r) in every scenario.

    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_flux_lon_synth.py --selftest
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_flux_lon_synth.py --pilot 5      # timing only, nothing written
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_flux_lon_synth.py --run --workers 4   # after the freeze
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tilt_disk_artefact_synth as A  # noqa: E402  (frozen 3a script, unchanged)

PROTOCOL = ROOT / "docs/PROTOCOL_TILT_FLUX_LON_SYNTH.md"
FREEZE = ROOT / "docs/PROTOCOL_TILT_FLUX_LON_SYNTH_FREEZE.json"
OUT = ROOT / "results/TILT_FLUX_LON_SYNTH"
SEED = 36_810_000                 # zone 36_810_000-36_810_999 (replica r -> SEED + r, all scenarios), addendum at the freeze
N_REP = 500
P_MIN = 0.05
BETA = A.BETA                     # 6.0
C_OBS = 3.81                      # T38: true contrast +3.81 deg at 16 deg
KEYS = A.KEYS

SCENARIOS = {                     # name: (truth, distortion kind, sign x amplitude multiple of a_1)
    "N0": ("null", None, 0.0),
    "FLw_p1": ("null", "FLw", 1.0), "FLw_m1": ("null", "FLw", -1.0), "FLw_p05": ("null", "FLw", 0.5), "FLw_m05": ("null", "FLw", -0.5),
    "FLa_p1": ("null", "FLa", 1.0), "FLa_m1": ("null", "FLa", -1.0), "FLa_p05": ("null", "FLa", 0.5), "FLa_m05": ("null", "FLa", -0.5),
    "T38": ("T38", None, 0.0),
    "T38_FLw_p1": ("T38", "FLw", 1.0), "T38_FLw_m1": ("T38", "FLw", -1.0), "T38_FLa_p1": ("T38", "FLa", 1.0), "T38_FLa_m1": ("T38", "FLa", -1.0)}
NULL_ANCHORED = [k for k, v in SCENARIOS.items() if v[0] == "null" and v[1]]
T38_DIST = [k for k, v in SCENARIOS.items() if v[0] == "T38" and v[1]]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gfun(lon):
    return (np.abs(np.asarray(lon, float)) / 50.0) ** 2


def distortion(kind, e, ell_ref, g=None):
    """Distortion with a = 1 on the epochs e (columns HARPNUM, LON_FWT, ell): FLw uses the per-HARP mean of ell over e."""
    ell = e.ell.to_numpy(float)
    gg = gfun(e.LON_FWT) if g is None else g
    if kind == "FLw":
        return gg * (ell - e.groupby("HARPNUM").ell.transform("mean").to_numpy(float))
    if kind == "FLa":
        return gg * (ell - ell_ref)
    raise ValueError(kind)


def residual_sd_40_50(d, e, D):
    """SD of D on the 40-50 deg epochs after removing HARP effects, LON and LON^2 (the residualisation of sigma_T in 3a)."""
    g = e.HARPNUM.to_numpy()
    lon = e.LON_FWT.to_numpy(float)
    yc, lc, l2c = d._demean(g, D, lon, lon ** 2)
    X = np.column_stack([lc, l2c])
    res = yc - X @ np.linalg.lstsq(X, yc, rcond=None)[0]
    a = np.abs(lon)
    return float(res[(a >= 40) & (a <= 50)].std())


def amplitudes(d, Wh, anc):
    """a_1 for FLw and FLa from the held-out +-50 deg sample; ell_ref = median of ell there (fixed before simulating)."""
    ell_ref = float(np.median(Wh.ell.to_numpy(float)))
    sT45 = float(anc["holdout"]["sigma_T"][4])                       # centre 45 deg of the 3a anchors
    out = dict(ell_ref=ell_ref, sigma_T_45=sT45)
    for kind in ("FLw", "FLa"):
        sd1 = residual_sd_40_50(d, Wh, distortion(kind, Wh, ell_ref))
        out[f"a1_{kind}"] = sT45 / sd1
        out[f"sd_resid_a1_{kind}"] = sd1
    return out


def replicate(d, C, W, cw, npar, amp, spec, rng, noise=True, beta_w_t38=None):
    """Synthetic response on W (truth null or T38) plus the scenario's distortion; estimates on C (+-40) and W (+-50)."""
    truth, kind, mult = spec
    bw = beta_w_t38 if truth == "T38" else BETA
    d.GENERATORS["_3aa"] = dict(beta_pre=bw, beta_post=bw, beta_b=BETA)
    y = d.simulate(W, npar, "_3aa", rng, noise=noise)
    rng.standard_normal(len(W))                                      # 3a draw order kept (z, zp of 3a, unused here)
    rng.standard_normal(len(W))
    if kind:
        y = y + mult * amp[f"a1_{kind}"] * distortion(kind, W, amp["ell_ref"])
    eW, eC = W.assign(y=y), C.assign(y=y[cw])
    e40, e50 = d.estimate(eC), d.estimate(eW)
    out = {f"{k}_40": float(e40[k]) for k in KEYS}
    out.update({f"{k}_50": float(e50[k]) for k in KEYS})
    out["shift"] = out["C_w_minus_C_b_50"] - out["C_w_minus_C_b_40"]
    return out


_G = {}


def _init():
    d = A.load_module()
    C, W, Wh, cw = A.samples(d)
    npar = json.loads(A.RESULT.read_text())["noise"]
    anc = dict(holdout=A.anchors(d, Wh), main=A.anchors(d, W))
    _G.update(d=d, C=C, W=W, Wh=Wh, cw=cw, npar=npar, anc=anc, amp=amplitudes(d, Wh, anc), bw=BETA + C_OBS / d.SIN16)


def _job(r):
    out = []
    for name, spec in SCENARIOS.items():
        rng = np.random.default_rng(SEED + r)
        res = replicate(_G["d"], _G["C"], _G["W"], _G["cw"], _G["npar"], _G["amp"], spec, rng, beta_w_t38=_G["bw"])
        out.append(dict(scenario=name, rep=r, seed=SEED + r, **res))
    return out


def structural():
    return {name: {k: v for k, v in replicate(_G["d"], _G["C"], _G["W"], _G["cw"], _G["npar"], _G["amp"], spec,
                                                np.random.default_rng(0), noise=False, beta_w_t38=_G["bw"]).items()
                   if k in ("C_w_minus_C_b_40", "C_w_minus_C_b_50", "shift", "C_w_40", "C_b_40")} for name, spec in SCENARIOS.items()}


def summarise(reps, struct, obs):
    """Per scenario: counts and Monte Carlo SE of P(C40 >= obs), P(shift <= obs), P(both); quantiles; structural part;
    paired differences from N0 (null scenarios) or from T38 (T38 scenarios) on the same random numbers. A scenario with
    any non-finite replica is not valid."""
    rows = []
    for name, spec in SCENARIOS.items():
        base = reps[reps.scenario == ("T38" if spec[0] == "T38" else "N0")].set_index("rep")
        r = reps[reps.scenario == name].set_index("rep")
        fin = np.isfinite(r[["C_w_minus_C_b_40", "C_w_minus_C_b_50", "shift"]].to_numpy()).all(axis=1)
        rf, nf, n = r[fin], int(fin.sum()), len(r)
        k1 = int((rf.C_w_minus_C_b_40 >= obs["C40"]).sum())
        k2 = int((rf["shift"] <= obs["shift"]).sum())
        k12 = int(((rf.C_w_minus_C_b_40 >= obs["C40"]) & (rf["shift"] <= obs["shift"])).sum())
        p1, p2, p12 = (k / nf if nf else np.nan for k in (k1, k2, k12))
        valid = nf == n == N_REP
        se = (lambda p: float(np.sqrt(p * (1 - p) / nf)) if nf else np.nan)
        row = dict(scenario=name, truth=spec[0], distortion=spec[1] or "", multiple_of_a1=spec[2], n_rep=n, n_finite=nf, valid=valid,
                   n_C40_ge_obs=k1, P_C40_ge_obs=p1, mc_se_P1=se(p1), n_shift_le_obs=k2, P_shift_le_obs=p2, mc_se_P2=se(p2),
                   n_both=k12, P_both=p12, mc_se_both=se(p12),
                   reproduces_R1=bool(valid and p1 >= P_MIN), reproduces_R2=bool(valid and p2 >= P_MIN), explains_both=bool(valid and p12 >= P_MIN))
        for col in [f"{k}_{w}" for w in (40, 50) for k in KEYS] + ["shift"]:
            q = np.nanquantile(rf[col], [0.025, 0.5, 0.975])
            row.update({f"{col}_mean": float(rf[col].mean()), f"{col}_sd": float(rf[col].std()),
                        f"{col}_q025": float(q[0]), f"{col}_q50": float(q[1]), f"{col}_q975": float(q[2])})
        ref = "T38" if spec[0] == "T38" else "N0"
        for col, tag in (("C_w_minus_C_b_40", "dC40"), ("shift", "dshift")):
            dd = (r[col] - base[col].reindex(r.index)).to_numpy()
            dd = dd[np.isfinite(dd)]
            q = np.quantile(dd, [0.025, 0.975]) if len(dd) else (np.nan, np.nan)
            row.update({f"paired_{tag}_vs_{ref}_mean": float(dd.mean()) if len(dd) else np.nan,
                        f"paired_{tag}_vs_{ref}_q025": float(q[0]), f"paired_{tag}_vs_{ref}_q975": float(q[1])})
        row.update({f"struct_{k}": v for k, v in struct[name].items()})
        rows.append(row)
    return pd.DataFrame(rows)


def reading(summ):
    """§3.7, fixed in the protocol."""
    s = summ.set_index("scenario")
    anchored_both = [n for n in NULL_ANCHORED if s.loc[n, "explains_both"]]
    null_text = ("con questo disegno il contrasto e il calo non sono separabili da una distorsione di questa forma" if anchored_both else
                 "una distorsione flusso x longitudine di queste forme e ampiezze non produce insieme il contrasto e il suo calo")
    t38_alone = bool(s.loc["T38", "reproduces_R2"])
    att = [n for n in T38_DIST if s.loc[n, "paired_dshift_vs_T38_q975"] < 0 and s.loc[n, "reproduces_R2"]]
    return dict(null_anchored_explaining_both=anchored_both, null_reading=null_text,
                R1_null=[n for n in NULL_ANCHORED if s.loc[n, "reproduces_R1"]], R2_null=[n for n in NULL_ANCHORED if s.loc[n, "reproduces_R2"]],
                T38_alone_reproduces_R2=t38_alone, attenuation_scenarios=att, valid_all=bool(s.valid.all()))


def gate():
    probs = []
    if not (PROTOCOL.exists() and FREEZE.exists()):
        return ["protocol not frozen"]
    fz = json.loads(FREEZE.read_text())
    if sha(PROTOCOL) != fz.get("sha256"):
        probs.append("protocol text differs from the receipt")
    for k, p in (("script_sha256", Path(__file__)), ("script_3a_sha256", Path(A.__file__)), ("module_sha256", A.MODULE),
                 ("epochs_sha256", A.EPOCHS), ("result_sha256", A.RESULT), ("sens_sha256", A.SENS)):
        if sha(p) != fz.get(k):
            probs.append(f"{p.name} differs from the receipt")
    if fz.get("seed") != SEED or not str(fz.get("approval", "")).strip():
        probs.append("seed or approval missing/different in the receipt")
    fc = str(fz.get("freeze_commit", ""))
    anc = len(fc) == 40 and subprocess.run(["git", "merge-base", "--is-ancestor", fc, "HEAD"], cwd=ROOT).returncode == 0
    blob = subprocess.run(["git", "show", f"{fc}:docs/{PROTOCOL.name}"], cwd=ROOT, capture_output=True) if anc else None
    if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz.get("sha256")):
        probs.append("freeze commit missing, not a full SHA ancestor of HEAD, or without this protocol")
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True)
    if st.returncode != 0 or st.stdout.strip():
        probs.append("tracked tree not clean")
    if OUT.exists():
        probs.append("output directory exists (single run)")
    return probs


def run(workers, n_rep=N_REP, pilot=False):
    if not pilot:
        probs = gate()
        if probs:
            sys.exit("gate: " + "; ".join(probs))
    _init()
    ok, info = A.check_inputs(_G["d"], _G["C"], _G["W"])
    if not ok:
        sys.exit(f"input check failed: {info}")
    obs = A.observed()
    struct = structural()
    t0 = time.time()
    with Pool(workers, initializer=_init) as pool:
        rows = [x for chunk in pool.imap(_job, range(n_rep), chunksize=2) for x in chunk]
    dt = time.time() - t0
    reps = pd.DataFrame(rows)
    summ = summarise(reps, struct, obs)
    print(f"{n_rep} replicas x {len(SCENARIOS)} scenarios in {dt:.0f} s ({dt / n_rep:.2f} s per replica, {workers} workers)")
    print(summ[["scenario", "valid", "n_C40_ge_obs", "n_shift_le_obs", "n_both", "C_w_minus_C_b_40_mean", "shift_mean",
                "struct_C_w_minus_C_b_40", "struct_C_w_minus_C_b_50", "struct_shift"]].round(3).to_string(index=False))
    if pilot:
        return 0
    tmp = OUT.parent / (OUT.name + ".tmp")
    tmp.mkdir(parents=True)
    reps.to_csv(tmp / "REPLICHE.csv.gz", index=False)
    summ.to_csv(tmp / "SCENARI.csv", index=False)
    (tmp / "AMPIEZZE.json").write_text(json.dumps(dict(amplitudes=_G["amp"], beta_w_T38=_G["bw"]), indent=2) + "\n")
    fz = json.loads(FREEZE.read_text())
    meta = dict(protocol_sha256=sha(PROTOCOL), freeze_commit=fz["freeze_commit"], script_sha256=sha(__file__),
                script_3a_sha256=sha(A.__file__), git_head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
                seed=SEED, n_rep=n_rep, p_min=P_MIN, observed=obs, input_check=info, seconds=dt, reading=reading(summ))
    meta["products_sha256"] = {p.name: sha(p) for p in sorted(tmp.iterdir())}
    (tmp / "META.json").write_text(json.dumps(meta, indent=2, default=float) + "\n")
    tmp.rename(OUT)
    print(json.dumps(meta["reading"], indent=1, ensure_ascii=False))
    return 0


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    _init()
    d, C, W, Wh, cw, npar, anc, amp = (_G[k] for k in ("d", "C", "W", "Wh", "cw", "npar", "anc", "amp"))
    good, info = A.check_inputs(d, C, W)
    ok("real estimates reproduced (3a input check)", good, info)
    ok("sigma_T(45) of the held-out anchors is the protocol's 9.54 deg", abs(amp["sigma_T_45"] - 9.54) < 0.005, round(amp["sigma_T_45"], 4))
    for kind in ("FLw", "FLa"):
        sd = residual_sd_40_50(d, Wh, amp[f"a1_{kind}"] * distortion(kind, Wh, amp["ell_ref"]))
        ok(f"a_1 ({kind}): residualised SD at 40-50 deg = sigma_T(45) within 1e-9", abs(sd - amp["sigma_T_45"]) < 1e-9,
           dict(a1=round(amp[f"a1_{kind}"], 4), sd=sd))
    t = time.time()
    for r in (0, 3):
        mine = replicate(d, C, W, cw, npar, amp, SCENARIOS["N0"], np.random.default_rng(A.SEED + r), beta_w_t38=_G["bw"])
        ref = A.replicate(d, C, W, cw, npar, anc, {}, np.random.default_rng(A.SEED + r))
        ok(f"N0 = 3a replica {r} with the same seed (within 1e-12)", all(abs(mine[k] - ref[k]) <= 1e-12 for k in ref), mine["C_w_minus_C_b_40"])
    per = (time.time() - t) / 4
    Wc = W.assign(ell=W.groupby("HARPNUM").ell.transform("mean"))
    Cc = C.assign(ell=Wc.ell.to_numpy()[cw])
    a = replicate(d, Cc, Wc, cw, npar, amp, SCENARIOS["FLw_p1"], np.random.default_rng(11), beta_w_t38=_G["bw"])
    b = replicate(d, Cc, Wc, cw, npar, amp, SCENARIOS["N0"], np.random.default_rng(11), beta_w_t38=_G["bw"])
    dz = float(np.abs(distortion("FLw", Wc, amp["ell_ref"])).max())
    same = all((np.isnan(a[k]) and np.isnan(b[k])) or abs(a[k] - b[k]) < 1e-12 for k in a)
    ok("FLw with ell constant within each HARP changes nothing (C_w undefined there: NaN on both sides)", dz < 1e-12 and same, dz)
    We = W.assign(ell=amp["ell_ref"])
    ok("FLa with g = 1 and ell = ell_ref is zero", np.abs(distortion("FLa", We, amp["ell_ref"], g=np.ones(len(We)))).max() == 0.0)
    st = structural()
    ok("T38 without noise: structural contrast +3.81 at +-50 deg (truth on W)", abs(st["T38"]["C_w_minus_C_b_50"] - C_OBS) < 1e-6,
       {k: round(v, 4) for k, v in st["T38"].items()})
    ok("N0 without noise: structural contrast 0 at +-50 deg", abs(st["N0"]["C_w_minus_C_b_50"]) < 1e-8, round(st["N0"]["C_w_minus_C_b_40"], 4))
    again = replicate(d, C, W, cw, npar, amp, SCENARIOS["FLa_m05"], np.random.default_rng(5), beta_w_t38=_G["bw"])
    ok("same seed, same numbers", again == replicate(d, C, W, cw, npar, amp, SCENARIOS["FLa_m05"], np.random.default_rng(5), beta_w_t38=_G["bw"]))
    ok("gate refuses before the freeze", gate() == ["protocol not frozen"])
    print(f"amplitudes: {json.dumps({k: round(v, 4) for k, v in amp.items()})}; beta_w(T38) = {_G['bw']:.3f}; "
          f"{per:.2f} s per scenario-replica -> {per * len(SCENARIOS) * N_REP / 4 / 60:.1f} min with 4 workers")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--pilot", type=int)
    g.add_argument("--run", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    sys.exit(run(a.workers, n_rep=a.pilot or N_REP, pilot=bool(a.pilot)))
