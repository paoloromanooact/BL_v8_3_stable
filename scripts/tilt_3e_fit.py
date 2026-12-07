"""3e observed fit: tilt after minus before the observed USFLUX maximum at equal P1 flux within the same HARP, read by
amendment E1 (docs/PROTOCOL_TILT_3E_AMENDMENT_E1.md, frozen by docs/PROTOCOL_TILT_3E_AMENDMENT_E1_FREEZE.json).

tilt_3e_prepost.py is imported UNCHANGED (pool, maximum, pairing, interpolation weights, bootstrap). No observed tilt is
read before the gates pass (--fit):
- the E1 receipt holds: sha256 of the E1 text, code_sha256 {path: sha} (this script, tilt_3e_prepost, tilt_within_harp,
  bq_design), inputs_sha256 (daily EPOCHS.csv, 12 h archive EPOCHE_TILT.csv, P1 catalogue), hourly_metadata_sha256
  (tilt_within_harp.metadata_sha), seed, freeze_commit (an ancestor of HEAD holding the E1 text with the same SHA),
  not_blind (non-empty text); the tracked tree is clean;
- the census identity of E1 §1 holds (2217 / 104 / 70 / 65 / 19, 65 families, 26 blocks).
Then: the daily tilt gamma = sign(lat) * degrees(arcsin(clip(sintilt))) (tilt_within_harp convention) is read by key
(HARPNUM, T_REC) for the pool rows, and the 12 h archive tilt column y for its rows.

Analyses (E1 §2), one rng default_rng(SEED_FIT) consumed in this fixed order: main family interval (B = 399), cluster,
wide family, wide cluster (calibrated); quasi-symmetry <= 10 deg and <= 20 deg, maximum excluded (epochs within 12 h of
the hourly maximum removed, pairing recomputed), flux weights w ~ 10^x* (descriptive); 12 h (all pairable, and 12 h vs
24 h on the HARPs pairable in both); covariates of pairable vs other HARPs (no tilt). Intervals only with >= 3 HARPs and
>= 2 groups; 1-2 HARPs -> estimate only; 0 -> not computable; < 10 HARPs flagged unstable.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_fit.py --selftest     # synthetic tilts only
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_fit.py --check        # gates only, reads no tilt
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_fit.py --fit --out reviews/TILT_3E_OBSERVED_<date>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))
import tilt_3e_prepost as T  # noqa: E402  (imported unchanged)
import tilt_within_harp as TW  # noqa: E402

THIS = "scripts/tilt_3e_fit.py"
E1 = ROOT / "docs/PROTOCOL_TILT_3E_AMENDMENT_E1.md"
E1_FREEZE = ROOT / "docs/PROTOCOL_TILT_3E_AMENDMENT_E1_FREEZE.json"
ARCH12 = ROOT / "reviews/BL_HANDOFF_CODEX_20261205/fit_12h/EPOCHE_TILT.csv"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
CAL_MANIFEST = ROOT / "reviews/TILT_3E_CALIBRATION_20261207/MANIFEST.json"
CODE = (THIS, "scripts/tilt_3e_prepost.py", "scripts/tilt_within_harp.py", "python/sharpbl/bq_design.py", "python/sharpbl/run_p2.py")
INPUTS = {"EPOCHS": T.EPOCHS, "ARCH12": ARCH12, "CATALOG": CATALOG, "SILSO": ROOT / "ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv",
          "CAL_MANIFEST": CAL_MANIFEST}
EXPECTED_12H = dict(pairable=40, common=17)                # Codex census (6 Dec) and selftest of 7 Dec
SEED_FIT = 36_829_900                                      # SEED_REGISTRY_ADDENDUM_20261207_3E
B = T.B_CAL                                                # 399, as calibrated (E1 §2)
MAX_EXCL_H = 12.0
ARCH12_COLS = ["HARPNUM", "T_REC", "LON_FWT", "phase", "phi_mx", "lat_mean_deg", "status", "valid_p1", "cluster"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


# ---------------------------------------------------------------- gates (no tilt)

def gate_issues(receipt=E1_FREEZE, text=E1, check_git=True):
    if not Path(receipt).exists() or not Path(text).exists():
        return ["E1 not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "code_sha256", "inputs_sha256", "hourly_metadata_sha256", "seed", "freeze_commit", "not_blind")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    if fz["sha256"] != sha(text):
        iss.append("E1 text differs from its receipt")
    if set(fz["code_sha256"]) != set(CODE) or any(sha(ROOT / c) != h for c, h in fz["code_sha256"].items()):
        iss.append("code differs from the receipt")
    if set(fz["inputs_sha256"]) != set(INPUTS) or any(sha(INPUTS[k]) != h for k, h in fz["inputs_sha256"].items()):
        iss.append("inputs differ from the receipt")
    if fz["inputs_sha256"].get("EPOCHS") != T.EPOCHS_SHA:
        iss.append("daily EPOCHS SHA differs from tilt_3e_prepost.EPOCHS_SHA")
    if fz["hourly_metadata_sha256"] != TW.metadata_sha():
        iss.append("hourly metadata differ from the receipt")
    if fz["seed"] != SEED_FIT:
        iss.append("seed differs from the receipt")
    if not (isinstance(fz["not_blind"], str) and fz["not_blind"].strip()):
        iss.append("non-blindness declaration missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full 40-hex commit SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor of HEAD, or without this E1 text")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0:
            iss.append("git status failed")
        elif st.stdout.strip():
            iss.append("tracked tree not clean")
    return iss


def design():
    """Pool, hourly maximum, census (identity checked), phase and pairing of the main daily design (no tilt); the design
    fingerprint (same hash as tilt_3e_calibrate.setup) must equal the one in the calibration manifest."""
    e, hourly, tm = T.build()
    c, pairs, A = T.census(e, tm)
    if any(c[k] != v for k, v in T.EXPECTED.items()):
        raise SystemExit(f"census identity failed: {c}")
    dh = hashlib.sha256(e.to_csv(index=False).encode() + hourly.to_csv(index=False).encode()).hexdigest()
    if dh != json.loads(CAL_MANIFEST.read_text())["design_sha256"]:
        raise SystemExit("design fingerprint differs from the calibration manifest")
    return e, hourly, tm, c, pairs, A


def design12(h):
    """12 h archive WITHOUT its tilt column: pool rules of the daily design where they apply (|LON| <= 40, P1 valid,
    status ok, held-out families excluded), x = log10 phi_mx, phase from the archive (after the hourly maximum)."""
    a = pd.read_csv(ARCH12, usecols=ARCH12_COLS)
    assert "y" not in a.columns
    hold = TW.holdout_families(h)
    a = a[(a.status == "ok") & a.valid_p1 & (a.LON_FWT.abs() <= T.WIN) & a.HARPNUM.isin(h.index)].copy()
    a = a[~h.loc[a.HARPNUM, "family_id"].isin(hold).to_numpy()]
    a["t"] = TW.t_days(a.T_REC.to_numpy())
    a["x"] = np.log10(a.phi_mx.to_numpy(float))
    a["family_id"] = h.loc[a.HARPNUM, "family_id"].to_numpy()
    a["A"] = (a.phase == "after").astype(float)
    return a.sort_values(["HARPNUM", "t"]).reset_index(drop=True)


def full_check(check_git=True):
    """Every gate that does not need the tilt: receipt, daily census and design fingerprint, 12 h census (pairable and
    common HARPs). Returns (issues, design objects)."""
    iss = gate_issues(check_git=check_git)
    if iss:
        return iss, None
    e, hourly, tm, c, pairs, A = design()
    h = TW.harp_table()
    e12 = design12(h)
    _, p12 = T.pairing(e12, e12.A.to_numpy())
    n12, nc = len(p12), len(set(p12) & set(pairs))
    if (n12, nc) != (EXPECTED_12H["pairable"], EXPECTED_12H["common"]):
        iss.append(f"12 h census differs: {n12} pairable, {nc} common")
    return iss, (e, hourly, tm, c, pairs, A, h, e12)


# ---------------------------------------------------------------- estimates (response given)

def side_values(pairs, v):
    """Per HARP (sorted keys): before and after values of column v with the interpolation weights."""
    keys = sorted(pairs)
    bef = np.array([sum(w * v[r] for r, w in pairs[k][2]) for k in keys])
    aft = np.array([sum(w * v[r] for r, w in pairs[k][3]) for k in keys])
    return keys, bef, aft


def weighted_interval(d, w, groups, rng, b=B):
    """Cluster bootstrap of the weighted mean (ratio of weighted sums), symmetric pivot 95 %."""
    c = float((w * d).sum() / w.sum())
    ug, gi = np.unique(groups, return_inverse=True)
    sw, swd = np.bincount(gi, w), np.bincount(gi, w * d)
    draws = rng.integers(0, len(ug), size=(b, len(ug)))
    cs = swd[draws].sum(1) / sw[draws].sum(1)
    q = float(np.quantile(np.abs(cs - c), 0.95))
    return dict(est=c, lo=c - q, hi=c + q, plo=float(np.quantile(cs, 0.025)), phi=float(np.quantile(cs, 0.975)), se=float(cs.std(ddof=1)))


def summary(d, groups, rng, w=None, b=B, dl=None):
    """Small-subset rule of E1 §2; dl = per-HARP ΔLON of the same HARPs, averaged with the same weights."""
    n, ng = len(d), len(np.unique(groups)) if len(d) else 0
    out = dict(n_harps=int(n), n_groups=int(ng), unstable=bool(0 < n < 10))
    if dl is not None and n:
        out["dlon_mean"] = float(dl.mean()) if w is None else float((w * dl).sum() / w.sum())
    if n == 0:
        return dict(out, status="non calcolabile")
    if n < 3 or ng < 2:
        est = float(d.mean()) if w is None else float((w * d).sum() / w.sum())
        return dict(out, status="solo stima", est=est)
    iv = T.boot_interval(d, groups, rng, b) if w is None else weighted_interval(d, w, groups, rng, b)
    return dict(out, status="intervallo", **iv, verdict="positivo" if iv["lo"] > 0 else "negativo" if iv["hi"] < 0 else "contiene zero")


def analyse(e, tm, pairs, y, e12=None, y12=None, seed=SEED_FIT):
    rng = np.random.default_rng(seed)
    first = e.groupby("HARPNUM")[["family_id", "cluster"]].first()
    keys, d = T.contrasts(pairs, y)
    fam, clu = first.loc[keys, "family_id"].to_numpy(), first.loc[keys, "cluster"].to_numpy()
    wide = np.array([pairs[k][1] >= T.WIDE_DEX for k in keys])
    lon = e.LON_FWT.to_numpy(float)
    _, lb, la = side_values(pairs, lon)
    res = dict(n_harps=len(keys), n_families=int(len(np.unique(fam))), n_clusters=int(len(np.unique(clu))),
               dlon_mean=float((la - lb).mean()), dlon_min=float((la - lb).min()), dlon_max=float((la - lb).max()))
    dl = la - lb
    res["main_family"] = summary(d, fam, rng, dl=dl)                    # calibrated (E1 §2-3)
    res["cluster"] = summary(d, clu, rng, dl=dl)
    res["wide_family"] = summary(d[wide], fam[wide], rng, dl=dl[wide])
    res["wide_cluster"] = summary(d[wide], clu[wide], rng, dl=dl[wide])
    for lim in (10.0, 20.0):                                            # descriptive, not calibrated
        m = np.abs(lb + la) <= lim
        res[f"quasi_symmetric_{int(lim)}"] = summary(d[m], fam[m], rng, dl=dl[m])
    t = e.t.to_numpy()
    keep = np.abs(t - tm.reindex(e.HARPNUM).to_numpy()) * 24.0 > MAX_EXCL_H
    ex = e[keep].reset_index(drop=True)
    _, pairs_x = T.pairing(ex, A_of(ex, tm))
    kx, dx = T.contrasts(pairs_x, y[keep])
    _, lbx, lax = side_values(pairs_x, ex.LON_FWT.to_numpy(float))
    fx = ex.groupby("HARPNUM").family_id.first().loc[kx].to_numpy() if kx else np.array([])
    res["max_excluded"] = dict(summary(dx, fx, rng, dl=lax - lbx), harps_dropped=int(len(set(keys) - set(kx))), harps_added=int(len(set(kx) - set(keys))))
    w = 10.0 ** np.array([pairs[k][0] for k in keys])
    res["flux_weights"] = summary(d, fam, rng, w=w / w.sum(), dl=dl)
    if e12 is not None:
        _, p12 = T.pairing(e12, e12.A.to_numpy())
        k12, d12 = T.contrasts(p12, y12)
        _, lb12, la12 = side_values(p12, e12.LON_FWT.to_numpy(float))
        dl12 = la12 - lb12
        f12 = e12.groupby("HARPNUM").family_id.first().loc[k12].to_numpy() if k12 else np.array([])
        res["h12_all"] = summary(d12, f12, rng, dl=dl12)
        common = sorted(set(k12) & set(keys))
        i12 = [k12.index(k) for k in common]
        i24 = [keys.index(k) for k in common]
        fc = first.loc[common, "family_id"].to_numpy() if common else np.array([])
        res["h12_common"] = summary(d12[i12], fc, rng, dl=dl12[i12])
        res["h24_common"] = summary(d[i24], fc, rng, dl=dl[i24])
        res["h12_minus_h24_common"] = summary(d12[i12] - d[i24], fc, rng)
    return res


def A_of(e, tm):
    return np.where(e.t.to_numpy() > tm.reindex(e.HARPNUM).to_numpy(), 1.0, 0.0)


def covariates(e, pairs):
    """Pairable vs other HARPs of the pool (no tilt): x_max = largest log10 P1 among the daily epochs of the pool (|LON| <=
    40; not the P1 at the hourly USFLUX maximum), mean |lat|, duration = last minus first pool epoch in days."""
    g = e.groupby("HARPNUM").agg(x_max=("x", "max"), lat=("lat_mean_deg", lambda v: v.abs().mean()), t0=("t", "min"), t1=("t", "max"))
    g["duration_days"] = g.t1 - g.t0
    out = {}
    for name, m in (("pairable", g.index.isin(pairs)), ("others", ~g.index.isin(pairs))):
        out[name] = {c: dict(n=int(m.sum()), **{q: float(g.loc[m, c].quantile(p)) for q, p in (("q25", .25), ("median", .5), ("q75", .75))})
                     for c in ("x_max", "lat", "duration_days")}
    return out


# ---------------------------------------------------------------- observed tilt (after the gates only)

def observed_daily(e):
    E = pd.read_csv(T.EPOCHS, usecols=["HARPNUM", "T_REC", "sintilt", "lat_mean_deg"])
    E["y"] = np.sign(E.lat_mean_deg) * np.degrees(np.arcsin(np.clip(E.sintilt, -1, 1)))
    m = e[["HARPNUM", "T_REC"]].merge(E.drop_duplicates(["HARPNUM", "T_REC"]), on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    if len(m) != len(e) or not np.isfinite(m.y.to_numpy(float)).all():
        raise SystemExit("observed daily tilt missing or not finite for some pool rows")
    return m.y.to_numpy(float)


def observed_12h(e12):
    a = pd.read_csv(ARCH12, usecols=["HARPNUM", "T_REC", "y"])
    m = e12[["HARPNUM", "T_REC"]].merge(a, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    if not np.isfinite(m.y.to_numpy(float)).all():
        raise SystemExit("12 h tilt missing for some rows")
    return m.y.to_numpy(float)


def fit(out):
    iss, objs = full_check()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    e, hourly, tm, c, pairs, A, h, e12 = objs
    meta = dict(head=git("rev-parse", "HEAD").stdout.strip(), started=time.strftime("%FT%T%z"), census=c, seed=SEED_FIT, B=B,
                receipt_sha256=sha(E1_FREEZE), covariates=covariates(e, pairs))
    (out / "META.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    y, y12 = observed_daily(e), observed_12h(e12)                      # first tilt read
    res = analyse(e, tm, pairs, y, e12, y12)
    meta["finished"] = time.strftime("%FT%T%z")
    (out / "META.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    (out / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    m = res["main_family"]
    print(f"main (family, B = {B}): {m['est']:.2f} deg [{m['lo']:.2f}; {m['hi']:.2f}] on {m['n_harps']} HARPs; "
          f"dLON mean {res['dlon_mean']:.1f} deg")
    return True


# ---------------------------------------------------------------- selftest (synthetic tilts only)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    ok("seed 36_829_900 inside the registered 3e zone and outside production/selftest/dry-run values",
       36_829_539 < SEED_FIT < 36_830_000 and "36_829_900" in (ROOT / "docs/SEED_REGISTRY_ADDENDUM_20261207_3E.md").read_text())
    iss = gate_issues(receipt=ROOT / "nonexistent.json", check_git=False)
    ok("gate refuses without the E1 receipt", iss == ["E1 not frozen (text or receipt missing)"], iss)
    e, hourly, tm, c, pairs, A = design()
    ok("census identity (2217 / 104 / 70 / 65 / 19, 65 families, 26 blocks)", True, c)
    h = TW.harp_table()
    e12 = design12(h)
    ok("12 h archive read without its tilt column; pool rules applied", "y" not in e12.columns and len(e12) > 0
       and e12.LON_FWT.abs().max() <= T.WIN, f"{len(e12)} rows, {e12.HARPNUM.nunique()} HARPs")
    npar = T.noise_params()
    sel = np.arange(len(e))
    y_lvl = T.simulate(e, sel, A, npar, dict(level=6.0), None, noise=False)
    s12 = np.sin(np.radians(e12.groupby("HARPNUM").lat_mean_deg.transform(lambda v: v.abs().mean()).to_numpy()))
    y12_lvl = 30.0 * s12 + 6.0 * e12.A.to_numpy()                      # per-HARP Joy term, cancels in the contrast
    r0 = analyse(e, tm, pairs, y_lvl, e12, y12_lvl, seed=1)
    m0 = r0["main_family"]
    ok("noise-free level 6 deg after the maximum (Joy term cancels at equal x): main estimate = 6 with a zero-width interval; "
       "flux weights and quasi-symmetric subsets also 6", abs(m0["est"] - 6) < 1e-9 and abs(m0["hi"] - m0["lo"]) < 1e-9
       and abs(r0["flux_weights"]["est"] - 6) < 1e-9 and all(abs(r0[k].get("est", 6) - 6) < 1e-9 for k in ("quasi_symmetric_10", "quasi_symmetric_20")),
       {k: (r0[k]["status"], r0[k]["n_harps"]) for k in ("main_family", "quasi_symmetric_10", "quasi_symmetric_20", "max_excluded")})
    ok("12 h noise-free level: estimate 6 on all and on the common HARPs; 12 h minus 24 h = 0",
       abs(r0["h12_all"].get("est", np.nan) - 6) < 1e-9 and abs(r0["h12_minus_h24_common"].get("est", 0)) < 1e-9,
       {k: (r0[k]["status"], r0[k]["n_harps"]) for k in ("h12_all", "h12_common", "h12_minus_h24_common")})
    y = T.simulate(e, sel, A, npar, dict(level=0.0), np.random.default_rng(7))
    keys, d = T.contrasts(pairs, y)
    r1 = analyse(e, tm, pairs, y, e12, y12_lvl, seed=1)
    r2 = analyse(e, tm, pairs, y, e12, y12_lvl, seed=1)
    ok("noisy synthetic: main estimate = mean of the 65 per-HARP contrasts; equal flux weights reproduce it; same seed -> "
       "identical result", abs(r1["main_family"]["est"] - d.mean()) < 1e-12 and r1 == r2
       and abs(summary(d, np.arange(len(d)) % 5, np.random.default_rng(0), w=np.ones(len(d)))["est"] - d.mean()) < 1e-12,
       f"{r1['main_family']['est']:.2f} [{r1['main_family']['lo']:.2f}; {r1['main_family']['hi']:.2f}]")
    ok("ΔLON with the tilt weights: positive in all 65 HARPs (+19.87 to +66.03 deg)", abs(r1["dlon_min"] - 19.87) < 0.01
       and abs(r1["dlon_max"] - 66.03) < 0.01, f"{r1['dlon_min']:.2f} .. {r1['dlon_max']:.2f}, mean {r1['dlon_mean']:.2f}")
    sm = [summary(np.array([]), np.array([]), np.random.default_rng(0)), summary(np.array([1.0, 2.0]), np.array([1, 2]), np.random.default_rng(0)),
          summary(np.array([1.0, 2.0, 3.0]), np.array([1, 1, 1]), np.random.default_rng(0)), summary(np.arange(5.0), np.arange(5) % 2, np.random.default_rng(0))]
    ok("small subsets: 0 -> not computable; 2 HARPs -> estimate only; 1 group -> estimate only; 5 HARPs 2 groups -> interval, unstable",
       [s["status"] for s in sm] == ["non calcolabile", "solo stima", "solo stima", "intervallo"] and sm[3]["unstable"])
    mx = r1["max_excluded"]
    ok("maximum excluded: pairing recomputed on the remaining epochs (dropped/added HARPs counted)",
       mx["n_harps"] == 65 - mx["harps_dropped"] + mx["harps_added"], {k: mx[k] for k in ("n_harps", "harps_dropped", "harps_added", "status")})
    cv = covariates(e, pairs)
    _, p12 = T.pairing(e12, e12.A.to_numpy())
    ok("12 h census: 40 pairable, 17 common with the daily 65 (checked again by full_check before any tilt)",
       (len(p12), len(set(p12) & set(pairs))) == (EXPECTED_12H["pairable"], EXPECTED_12H["common"]), (len(p12), len(set(p12) & set(pairs))))
    ok("ΔLON reported for every variant with its own weights (main, flux weights, max excluded, 12 h)",
       all("dlon_mean" in r1[k] for k in ("main_family", "wide_family", "quasi_symmetric_20", "max_excluded", "flux_weights", "h12_all", "h24_common"))
       and abs(r1["main_family"]["dlon_mean"] - r1["dlon_mean"]) < 1e-12,
       {k: round(r1[k]["dlon_mean"], 2) for k in ("main_family", "flux_weights", "max_excluded", "h12_all")})
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        Path(td, "E1.md").write_text("x")
        fz = dict(sha256=sha(Path(td, "E1.md")), code_sha256={c: sha(ROOT / c) for c in CODE}, inputs_sha256={k: sha(v) for k, v in INPUTS.items()},
                  hourly_metadata_sha256=TW.metadata_sha(), seed=SEED_FIT, freeze_commit="HEAD", not_blind="x")
        Path(td, "R.json").write_text(json.dumps(fz))
        g_head = gate_issues(receipt=Path(td, "R.json"), text=Path(td, "E1.md"))
        Path(td, "R.json").write_text(json.dumps(dict(fz, freeze_commit="0" * 40)))
        g_zero = gate_issues(receipt=Path(td, "R.json"), text=Path(td, "E1.md"), check_git=False)
    ok("gate: freeze_commit 'HEAD' refused (full 40-hex SHA required); a complete receipt with valid SHAs passes the file checks",
       g_head == ["freeze_commit is not a full 40-hex commit SHA"] and g_zero == [], (g_head, g_zero))
    ok("design fingerprint = calibration manifest", True)               # design() above would have stopped otherwise
    ok("covariates: 65 pairable vs 2152 others", cv["pairable"]["x_max"]["n"] == 65 and cv["others"]["x_max"]["n"] == 2152,
       {g: {k: round(v["median"], 2) for k, v in cv[g].items()} for g in cv})
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--fit", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.check:
        iss, _ = full_check()
        print("check:", "OK" if not iss else "; ".join(iss))
        sys.exit(0 if not iss else 1)
    if not a.out:
        sys.exit("--out required")
    sys.exit(0 if fit(a.out) else 1)
