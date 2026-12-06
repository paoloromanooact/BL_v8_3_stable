"""P1 initial axial dipole against hemispheric activity (filone 1), draft protocol docs/PROTOCOL_P1_ACTIVITY_DRAFT.md (not frozen).
Taken over by Claude on 4 Dec 2026 (Codex out of credits) from Codex's preparation in reviews/P1_ACTIVITY_PREP_20261204,
with the corrections of Claude's reviews (normalised response, latitude in the main model, multi-start REML, held-out
scenarios, separate tails, 97.5 %).

Response (per mille): r_i = 1000 * s_c * D_bal_i / D_scale_i, D_scale = 3 Phibar / (4 pi R^2), s_c = -expected_leading_sign(c,
+16 deg) (+1 in cycle 24, -1 in cycle 25): the flux-normalised, cycle-aligned initial axial dipole of the region (a signed
separation of the flux-weighted mean sin-latitudes). Secondary: s_c * D_bal in gauss (descriptive).
Mean model: 4 cycle x hemisphere intercepts + 4 cell slopes of sin|lat| + 4 cell slopes of activity (A_monthly centred on
the cell's mid-IQR). Contrast: Delta = mean over the 4 cells of slope * IQR (low -> high activity within the cell).
Noise: bq_core covariance (bivariate AR(1) over CR, families, sigma_i = sigma0 exp(q log10(Phi/1e21))), REML for psi from
fixed starts (phi 0, 0.5, 0.97), minimum REML kept; GLS contrast and SE given psi-hat.
Interval: studentised pivot t = (Delta-hat - Delta)/se with critical values per tail calibrated on synthetic scenarios
(order statistic floor((n+1) 0.0125) per tail, envelope over the calibration scenarios); verification with new seeds on the
calibration scenarios AND on held-out scenarios. Verdicts at 97.5 %: "supportato" (quenching: Delta < 0, upper < 0),
"opposto" (lower > 0), "non_distinguibile"; "non_valido" if every start fails (counts as non-covering).

    .venv/bin/python scripts/p1_activity.py --selftest
    .venv/bin/python scripts/p1_activity.py --calibrate --workers 2 --out <dir>
    .venv/bin/python scripts/p1_activity.py --verify --workers 2 --out <dir>      # needs <dir>/CRITICAL.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import cho_solve
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_core as core, bq_design as W, p2f_validation as V  # noqa: E402
from sharpbl.cycle import expected_leading_sign  # noqa: E402

RSUN_CM = 6.96e10
ALPHA_TAIL = 0.0125
STARTS_PHI = (0.0, 0.5, 0.97)          # measured 4 Dec: ~1-2.4 s per start; 0.97 needed for the dispersion-floor case
BOUNDS = [(0, 6), (-2, 2), (-5, 5), (-3.5, 3.5), (-3.5, 3.5), (-5, 5)]
SEED_CAL, SEED_VER = 36_770_000, 36_785_000      # zone 36_770_000-36_799_999, to be registered before the freeze
N_CAL, N_VER, N_POW = 1000, 1000, 500
# scenarios: (p2f dependence scenario, noise, dispersion)
CALIB = {"C_ar05_normal": (1, "normal", "exp"), "C_ar09_normal": (2, "normal", "exp"), "C_ar09_t4": (2, "t4", "exp")}
HELDOUT = {"H_ar2": (6, "t4", "exp"), "H_step20": (7, "t4", "exp"), "H_step13_shared": (10, "t4", "exp"),
           "H_ar2_kneg": (11, "t4", "exp"), "H_floor": (2, "t4", "floor"), "H_ar2_normal": (6, "normal", "exp")}
POWER = {"P_m2": ("C_ar09_t4", -2.0), "P_m4": ("C_ar09_t4", -4.0), "P_p4": ("C_ar09_t4", 4.0), "P_m4_step20": ("H_step20", -4.0)}
CRIT_FALSE, CRIT_SIDE, CRIT_COVER = 30, 17, 965   # per 1000, as Joy 24-25
PROTOCOL = ROOT / "docs/PROTOCOL_P1_ACTIVITY.md"
FREEZE = ROOT / "docs/PROTOCOL_P1_ACTIVITY_FREEZE.json"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"


# ---------------------------------------------------------------- design (no response)

def build():
    f = W.design_frame()
    cell = 2 * (f.cyc.to_numpy() == 25) + (f.hemisphere.to_numpy() == "S")
    t = (f.CR - f.CR.min()).to_numpy()
    hemi = (f.hemisphere == "S").to_numpy().astype(int)
    s = f.sinlat.to_numpy()
    act = f.A_monthly.to_numpy()
    lphi = np.log10(f.phi.to_numpy() / 1e21)
    _, fam = np.unique(f.family_id, return_inverse=True)
    q = np.array([np.quantile(act[cell == k], [0.25, 0.75]) for k in range(4)])
    I = np.eye(4)[cell]
    X = np.column_stack([I, I * s[:, None], I * (act - q.mean(axis=1)[cell])[:, None]])
    d = core.Design(t, hemi, s, act - 1.0, lphi, cell, fam, int(t.max()) + 1, 4, with_beta=False)
    d.X, d.m = X, X.shape[1]
    d.vprior = np.full(d.m, np.inf)
    contrast = np.r_[np.zeros(8), (q[:, 1] - q[:, 0]) / 4.0]
    return dict(frame=f, design=d, contrast=contrast, iqr=q, cell=cell)


_D = {}


def D():
    if not _D:
        _D.update(build())
    return _D


# ---------------------------------------------------------------- fit

def reml(p, y, d):
    s = core._system(d, p, y)
    ldet = np.log(s["D"]).sum() + s["ldK"] + s["ldf"] + 2 * np.log(s["cb"][-1]).sum()
    fd = 2 * np.log(np.diag(s["cs"][0])).sum()
    quad = y @ (s["w"] * y) - s["quad_f"] - s["bx"] @ s["Sx_b"] - s["r"] @ s["st"]
    return float(0.5 * (ldet + fd + quad))


def fit(y, d=None, contrast=None):
    """REML from every fixed start; the minimum is kept (Claude's review 3: a later start is used when BETTER, not only
    when the first fails). Returns dict or None if every start fails."""
    dd = D()
    d = d or dd["design"]
    contrast = dd["contrast"] if contrast is None else contrast
    sd0 = float(np.std(y)) or 1.0
    best, vals = None, []
    for ph in STARTS_PHI:
        x0 = np.array([math.log(sd0), -0.15, math.log(0.2 * sd0), math.atanh(ph), 0.3, math.log(0.15 * sd0)])
        try:
            r = minimize(lambda p: reml(p, y, d), x0, method="L-BFGS-B", bounds=BOUNDS)
        except (np.linalg.LinAlgError, ValueError, FloatingPointError):
            continue
        if r.success and np.isfinite(r.fun):
            vals.append(r.fun)
            if best is None or r.fun < best.fun:
                best = r
    if best is None:
        return None
    s = core._system(d, best.x, y)
    se = float(np.sqrt(contrast @ cho_solve(s["cs"], contrast)))
    if not (np.isfinite(se) and se > 0):
        return None
    return dict(delta=float(contrast @ s["st"]), se=se, phi=float(math.tanh(best.x[3])), reml=float(best.fun), x=best.x.tolist(),
                n_starts_ok=len(vals), n_at_min=int(sum(abs(v - best.fun) < 1e-6 for v in vals)), cells=(s["st"][8:] * (D()["iqr"][:, 1] - D()["iqr"][:, 0])).tolist())


# ---------------------------------------------------------------- generators

def simulate(scen, effect, rng, dd=None):
    """Synthetic response (per mille) on the real design: X theta + 6 x(t, h) + 4 family + sd * noise, sd = 28 exp(-0.25 ln(Phi/med))
    (or a floor 14 with the same total at small flux); the activity effect is split equally among the cells so that the
    contrast equals `effect`. Same structure as Codex's stress generators."""
    dd = dd or D()
    d, contrast = dd["design"], dd["contrast"]
    dep, noise, disp = {**CALIB, **HELDOUT}[scen]
    theta = np.r_[np.linspace(2, 8, 8), np.zeros(4)]
    theta[8:] = effect / contrast[8:].sum()
    x = V.gen_x(V.SCENARIOS[dep], d.n_t, rng)
    fam = rng.standard_normal(int(d.fam.max()) + 1)
    e = rng.standard_t(4, d.n) / math.sqrt(2.0) if noise == "t4" else rng.standard_normal(d.n)
    lnf = d.lphi * math.log(10.0) - np.median(d.lphi * math.log(10.0))
    sd = 28.0 * np.exp(-0.25 * lnf) if disp == "exp" else np.sqrt(14.0 ** 2 + (28.0 ** 2 - 14.0 ** 2) * np.exp(-0.9 * lnf))
    return d.X @ theta + 6.0 * x[d.t, d.h] + 4.0 * fam[d.fam] + sd * e, float(contrast @ theta)


def critical_limits(series, alpha_tail=ALPHA_TAIL):
    """Per tail: order statistic floor((n+1) alpha) of each calibration series, then the envelope (min lower, max upper)."""
    lo, hi = [], []
    for s in series:
        o = np.sort(np.asarray(s, float))
        if not len(o) or not np.isfinite(o).all():
            raise ValueError("calibration series must be complete and finite")
        k = int(math.floor((len(o) + 1) * alpha_tail))
        if k < 1:
            raise ValueError("too few calibration replicates for this tail")
        lo.append(float(o[k - 1]))
        hi.append(float(o[-k]))
    return min(lo), max(hi)


def verdict(f, c_lo, c_hi):
    if f is None:
        return dict(status="non_valido", verdict="non_valido")
    lo, hi = f["delta"] - c_hi * f["se"], f["delta"] - c_lo * f["se"]
    v = "supportato" if hi < 0 else "opposto" if lo > 0 else "non_distinguibile"
    return dict(status="valido", verdict=v, lo=lo, hi=hi)


# ---------------------------------------------------------------- calibration and verification

def _one(args):
    scen, effect, seed = args
    y, truth = simulate(scen, effect, np.random.default_rng(seed))
    t0 = time.time()
    f = fit(y)
    out = dict(scen=scen, effect=effect, seed=seed, truth=truth, seconds=time.time() - t0)
    if f is None:
        return dict(out, valid=False)
    return dict(out, valid=True, t=(f["delta"] - truth) / f["se"], **{k: f[k] for k in ("delta", "se", "phi", "n_starts_ok", "n_at_min")})


def _pool(jobs, workers):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(workers) as ex:
        return pd.DataFrame(list(ex.map(_one, jobs, chunksize=2)))


def calibrate(out, workers, n=N_CAL):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(s, 0.0, SEED_CAL + 1000 * i + r) for i, s in enumerate(CALIB) for r in range(n)]
    R = _pool(jobs, workers)
    R.to_csv(out / "CALIBRATION.csv", index=False)
    bad = R.groupby("scen").valid.apply(lambda v: int((~v).sum())).to_dict()
    if any(bad.values()) or R.groupby("scen").size().min() < n:
        raise SystemExit(f"calibration incomplete or with invalid fits: {bad}; no critical values written")
    c_lo, c_hi = critical_limits([R[R.scen == s].t.to_numpy() for s in CALIB])
    crit = dict(c_lo=c_lo, c_hi=c_hi, n=n, alpha_tail=ALPHA_TAIL, scenarios=list(CALIB), code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                per_scenario={s: list(critical_limits([R[R.scen == s].t.to_numpy()])) for s in CALIB})
    (out / "CRITICAL.json").write_text(json.dumps(crit, indent=1) + "\n")
    print(json.dumps(crit, indent=1))
    return crit


def verify(out, workers, n=N_VER, n_pow=N_POW):
    out = Path(out)
    crit = json.loads((out / "CRITICAL.json").read_text())
    names = list(CALIB) + list(HELDOUT)
    jobs = [(s, 0.0, SEED_VER + 1000 * i + r) for i, s in enumerate(names) for r in range(n)]
    jobs += [(POWER[p][0], POWER[p][1], SEED_VER + 1000 * (len(names) + j) + r) for j, p in enumerate(POWER) for r in range(n_pow)]
    R = _pool(jobs, workers)
    R.to_csv(out / "VERIFICATION.csv", index=False)
    res = dict(critical=crit, scenarios={}, power={})
    for s in names:
        d = R[(R.scen == s) & (R.effect == 0.0)]
        v = [verdict(dict(delta=a, se=b) if ok else None, crit["c_lo"], crit["c_hi"]) for a, b, ok in zip(d.delta, d.se, d.valid)]
        sup, opp = sum(x["verdict"] == "supportato" for x in v), sum(x["verdict"] == "opposto" for x in v)
        cov = sum(x["status"] == "valido" and x["lo"] <= t <= x["hi"] for x, t in zip(v, d.truth))
        res["scenarios"][s] = dict(n=len(d), invalid=int((~d.valid).sum()), supportato=sup, opposto=opp, covers=int(cov),
                                   held_out=s in HELDOUT, passes=bool(len(d) == n and sup + opp <= CRIT_FALSE * n / 1000
                                                                     and max(sup, opp) <= CRIT_SIDE * n / 1000 and cov >= CRIT_COVER * n / 1000))
    for p, (s, eff) in POWER.items():
        d = R[(R.scen == s) & (R.effect == eff)]
        v = [verdict(dict(delta=a, se=b) if ok else None, crit["c_lo"], crit["c_hi"]) for a, b, ok in zip(d.delta, d.se, d.valid)]
        hit = "supportato" if eff < 0 else "opposto"
        res["power"][p] = dict(n=len(d), valid=int(d.valid.sum()), detected=sum(x["verdict"] == hit for x in v),
                               covers=sum(x["status"] == "valido" and x["lo"] <= t <= x["hi"] for x, t in zip(v, d.truth)))
    res["procedure_validated"] = all(r["passes"] for r in res["scenarios"].values())
    (out / "VERIFICATION.json").write_text(json.dumps(res, indent=1, default=int) + "\n")
    print(json.dumps({k: v["passes"] for k, v in res["scenarios"].items()}, indent=1), "validated", res["procedure_validated"])
    return res


# ---------------------------------------------------------------- observed response (only after the freeze; not run here)

def observed_response(frame):
    """1000 * s_c * D_bal / D_scale per primary record of the design (reads the P1 dipoles: only after the freeze)."""
    cat = pd.read_csv(ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False,
                      usecols=["HARPNUM", "T_REC", "d_axial_bal_g", "phi_pos_mx", "phi_neg_mx", "cycle"])
    m = frame[["HARPNUM", "T_REC"]].merge(cat, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    sc = np.array([-expected_leading_sign(int(c), 16.0) for c in m.cycle])
    dscale = 3.0 * 0.5 * (m.phi_pos_mx + m.phi_neg_mx) / (4.0 * math.pi * RSUN_CM ** 2)
    return 1000.0 * sc * m.d_axial_bal_g.to_numpy() / dscale.to_numpy()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gate(cal_dir, protocol=PROTOCOL, freeze=FREEZE):
    """Observed reading only with: frozen protocol text, this code, catalogue, CRITICAL.json and VERIFICATION.json as in the
    receipt, verification passed, seeds declared, user go (non-empty text)."""
    if not (Path(protocol).exists() and Path(freeze).exists()):
        return ["protocol not frozen"]
    fz = json.loads(Path(freeze).read_text())
    cal_dir = Path(cal_dir)
    probs = []
    for k, f in (("sha256", protocol), ("code_sha256", __file__), ("catalog_sha256", CATALOG),
                 ("critical_sha256", cal_dir / "CRITICAL.json"), ("verification_sha256", cal_dir / "VERIFICATION.json")):
        if not Path(f).exists() or fz.get(k) != sha(f):
            probs.append(f"receipt field {k} missing or different")
    if Path(cal_dir / "VERIFICATION.json").exists() and not json.loads((cal_dir / "VERIFICATION.json").read_text()).get("procedure_validated"):
        probs.append("verification not passed: the observed result can only be descriptive (declare it in a new receipt)")
    if not (isinstance(fz.get("user_go"), str) and fz["user_go"].strip()):
        probs.append("user go missing")
    if not (isinstance(fz.get("seeds"), str) and "36_770_000" in fz["seeds"] and "36_785_000" in fz["seeds"]):
        probs.append("seeds not declared in the receipt")
    return probs


def observed(cal_dir, out):
    """Observed contrast after the freeze: main (normalised) response with the calibrated interval; descriptive
    sensitivities (d_axial_g, common slope not implemented here, s_c * D_bal in gauss)."""
    probs = gate(cal_dir)
    if probs:
        raise SystemExit("gate: " + "; ".join(probs))
    dd = D()
    crit = json.loads((Path(cal_dir) / "CRITICAL.json").read_text())
    y = observed_response(dd["frame"])
    if not np.isfinite(y).all():
        raise SystemExit(f"{int((~np.isfinite(y)).sum())} records without a finite response: stop (no silent drop)")
    f = fit(y)
    res = dict(main=dict(fit=f, **verdict(f, crit["c_lo"], crit["c_hi"])), cells_iqr=dd["iqr"].tolist())
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res["main"], indent=1, default=float))


# ---------------------------------------------------------------- selftest (synthetic only)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    dd = D()
    d = dd["design"]
    ok("design: 2485 records, 12 mean columns (4 intercepts, 4 sin|lat|, 4 activity), full rank", d.n == 2485 and d.m == 12
       and np.linalg.matrix_rank(d.X) == 12)
    ok("cycle alignment s_c = -expected_leading_sign(c, +16 deg) for BOTH hemispheres: +1 in cycle 24, -1 in cycle 25",
       [-expected_leading_sign(c, 16.0) for c in (24, 25)] == [1, -1])
    theta = np.r_[np.linspace(2, 8, 8), np.array([1.0, -2.0, 3.0, 5.0]) * 1e-1]
    y = d.X @ theta
    b = np.linalg.lstsq(d.X, y, rcond=None)[0]
    ok("contrast arithmetic: noise-free recovery of the equal-weight IQR contrast", abs(dd["contrast"] @ b - dd["contrast"] @ theta) < 1e-10)
    # multi-start keeps the better optimum: on 6 seeds the kept REML is never above any single-start REML
    worse = 0
    for r in range(6):
        y, _ = simulate("H_floor", 0.0, np.random.default_rng(900 + r))
        f = fit(y)
        sd0 = float(np.std(y))
        x0 = np.array([math.log(sd0), -0.15, math.log(0.2 * sd0), math.atanh(0.5), 0.3, math.log(0.15 * sd0)])
        r1 = minimize(lambda p: reml(p, y, d), x0, method="L-BFGS-B", bounds=BOUNDS)
        worse += int(f is not None and f["reml"] > r1.fun + 1e-6)
    ok("multi-start: the kept REML is never worse than the single start phi 0.5 (6 seeds, dispersion floor)", worse == 0)
    ok("critical limits: order statistics per tail and envelope; too few replicates refused",
       critical_limits([np.arange(1000), np.arange(1000) - 6]) == (5.0, 988.0))
    try:
        critical_limits([np.arange(60)])
        ok("critical limits refuse 60 replicates at 1.25 %", False)
    except ValueError:
        ok("critical limits refuse 60 replicates at 1.25 %", True)
    v = verdict(dict(delta=-5.0, se=1.0), -2.5, 2.5)
    ok("verdict: upper < 0 -> supportato; invalid fit -> non_valido", v["verdict"] == "supportato" and abs(v["hi"] + 2.5) < 1e-12
       and verdict(None, -2.5, 2.5)["verdict"] == "non_valido")
    ys, tr = simulate("C_ar09_t4", -4.0, np.random.default_rng(5))
    t0 = time.time()
    f = fit(ys)
    ok("one fit on a synthetic effect -4 (timing, recovery within 3 SE)", f is not None and abs(f["delta"] - tr) < 3 * f["se"],
       f"Delta {f['delta']:.2f} +- {f['se']:.2f} (true {tr}), phi {f['phi']:.2f}, starts at min {f['n_at_min']}/{f['n_starts_ok']}, {time.time() - t0:.1f} s")
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        ok("gate refuses without a frozen protocol", gate(td, Path(td) / "P.md", Path(td) / "F.json") == ["protocol not frozen"])
        Path(td, "P.md").write_text("x")
        Path(td, "F.json").write_text(json.dumps(dict(sha256=sha(Path(td, "P.md")))))
        pr = gate(td, Path(td) / "P.md", Path(td) / "F.json")
        ok("gate lists the missing receipt fields, user go and seeds", "user go missing" in pr and "seeds not declared in the receipt" in pr
           and len(pr) >= 5, f"{len(pr)} problems")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    for fl in ("--selftest", "--calibrate", "--verify", "--observed"):
        g.add_argument(fl, action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=None)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.observed:
        observed(a.out, Path(a.out) / "OBSERVED")
    elif a.calibrate:
        calibrate(a.out, a.workers, a.n or N_CAL)
    else:
        verify(a.out, a.workers, a.n or N_VER, min(a.n or N_POW, N_POW))
