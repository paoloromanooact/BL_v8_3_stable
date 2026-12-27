"""Independent recount by Claude of the P10c run (docs/PROTOCOL_EQ8_P10C.md). Does not import scripts/eq8_p10c.py.

Uses only the step-A likelihood (eq8_a_bayes.Precomp) and the frozen E-b generator of P10b (eq8_p10b.gen_y) as building blocks;
grid, thresholds (951st/937th/964th order statistics), regions, components, geometry, selection, noise statistics and bands
(6th/995th), validation summary and the observed reading are rewritten here. Recomputes: hashes; thresholds from CAL_LAMBDA.npy;
five calibration points in full (1000 replicates each); the noise bands (2000 replicates); the whole validation (9000
replicates); the observed region and reading. Writes RICONTEGGIO_P10C_CLAUDE.json.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.stats import beta as beta_dist

ROOT = Path("/home/gianluca/BL_v8_3_stable")
sys.path.insert(0, str(ROOT / "scripts"))
import eq8_p10b as PB  # noqa: E402

A, E = PB.A, PB.E
OUT = ROOT / "results/EQ8_P10C"
YEAR = 365.25


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    mm = []
    rep = {}
    rec = json.loads((OUT / "RUN_RECEIPT_P10C.json").read_text())
    rep["receipt_ok"] = all(sha(OUT / p) == h for p, h in rec["products"].items()) and rec["freeze_receipt_sha256"] == sha(OUT / "FREEZE_P10C.json")
    fr = json.loads((OUT / "FREEZE_P10C.json").read_text())
    rep["freeze_files_ok"] = all(sha(ROOT / f) == h for f, h in fr["files"].items())
    cal = json.loads((OUT / "CALIBRATION_P10C.json").read_text())
    summ = json.loads((OUT / "SUMMARY_P10C.json").read_text())
    import os
    os.chdir(ROOT)
    PB.setup(spline=False)
    SA = PB.S["SA"]
    d, d1, th, ref, t2m = SA["data"]["C2"], SA["data"]["R1"], PB.S["theta"], PB.S["ref"], PB.S["t_med2"]
    agg = SA["lv"]["C2"].aggregate
    a_ax, b_ax = A.ab_axes(d)
    a = np.concatenate([[0.0, a_ax[1] / 8, a_ax[1] / 4, a_ax[1] / 2], a_ax[1:], [A.a_of_c(0.85, t2m), A.a_of_c(0.90, t2m)]])
    b = np.concatenate([b_ax, [b_ax[-1] * 4, b_ax[-1] * 16]])
    NA, NB = len(a), len(b)
    if not (np.allclose(a, cal["grid"]["a"]) and np.allclose(b, cal["grid"]["b"])):
        mm.append("grid")
    pre = A.Precomp(d, th, [A.g_of(d, ai, b=bj) for ai in a for bj in b])
    L = np.load(OUT / "CAL_LAMBDA.npy")
    Ls = np.sort(L, axis=1)
    crit, clo, chi = Ls[:, 950], Ls[:, 936], Ls[:, 963]
    for nm, x in (("crit", crit), ("crit_lo", clo), ("crit_hi", chi)):
        if not np.allclose(x, np.array(cal[nm], float), rtol=0, atol=0):
            mm.append(nm)

    def resp(seed, aa, bb):
        return agg(PB.gen_y(np.random.default_rng(seed), 1 + aa * d1.t2 + bb * d1.r ** 2, False, 0.18))

    def lp_of(y):
        return pre.ll(y, profiled=True)
    # five calibration points in full
    for g in (0, 5 * NB + 3, 14 * NB + 20, 30 * NB + 30, NA * NB - 1):
        ia, ib = divmod(g, NB)
        lam = np.array([2 * (lp.max() - lp[g]) for lp in (lp_of(resp(48_000_000 + 1000 * g + r, a[ia], b[ib])) for r in range(1000))])
        if not np.allclose(np.maximum(lam, 0), L[g], rtol=0, atol=1e-9):
            mm.append(f"calibration point {g}")

    def tau_y(i, j):
        return math.sqrt(b[j] / a[i]) / YEAR if a[i] > 0 and b[j] > 0 else None

    def geom(R):
        lab, nc = ndimage.label(R, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        ii, jj = np.nonzero(R)
        taus = [tau_y(i, j) for i, j in zip(ii, jj) if a[i] > 0 and b[j] > 0]
        f = dict(n_nodes=int(R.sum()), n_components=int(nc), origin=bool(R[0, 0]), b0=bool(R[1:, 0].any()), sd=bool(R[0, 1:].any()),
                 amin8=bool(R[1, 1:].any()), extension=bool(R[NA - 2:, :].any() or R[:, NB - 2:].any()),
                 tau_min=min(taus) if taus else None, tau_max=max(taus) if taus else None)
        f["geometry_ok"] = bool(nc == 1 and not (f["origin"] or f["b0"] or f["sd"] or f["amin8"] or f["extension"])
                                and taus and 0.5 <= min(taus) and max(taus) <= 5.0)
        f["delta_max_nodes"] = float(max(A.delta_ab(a[i], b[j], ref) for i, j in zip(ii, jj))) if len(ii) else None
        return f, lab
    # noise statistics (own GLS)
    Sig = d.cov(th)
    Si = np.linalg.inv(Sig)
    C = d.C
    M = np.linalg.inv(C.T @ Si @ C)
    sd_res = np.sqrt(np.diag(Sig - C @ M @ C.T))
    cr, hemi = np.asarray(d.cr), np.asarray(d.hemi)
    nreg = np.bincount(SA["lv"]["C2"].member[SA["lv"]["C2"].member >= 0], minlength=d.n)
    med = np.median(nreg)
    key = {(h, c): i for i, (h, c) in enumerate(zip(hemi, cr))}
    p1 = [(i, key[(hemi[i], cr[i] + 1)]) for i in range(d.n) if (hemi[i], cr[i] + 1) in key]
    pns = [(i, key[("S", cr[i])]) for i in range(d.n) if hemi[i] == "N" and ("S", cr[i]) in key]

    def corr(z, pairs):
        if len(pairs) < 10:
            return None
        x, y = z[[i for i, _ in pairs]], z[[j for _, j in pairs]]
        return None if x.std() <= 1e-10 or y.std() <= 1e-10 else float(np.corrcoef(x, y)[0, 1])

    def stats(y):
        z = (y - C @ (M @ (C.T @ (Si @ y)))) / sd_res
        hi, lo = z[nreg > med], z[nreg < med]
        vl = np.var(lo, ddof=1) if len(lo) >= 10 else 0.0
        return dict(s1=float(np.sqrt(np.mean(z * z))), s2=corr(z, p1), s3=corr(z, pns),
                    s4=float(np.var(hi, ddof=1) / vl) if len(hi) >= 10 and vl > 1e-20 else None)
    bands = {}
    for m, nm in ((0, "M0"), (1, "M1")):
        aa = 0.0 if m == 0 else A.a_of_c(0.10, t2m)
        S = [stats(resp(50_110_000 + 1000 * m + r, aa, 0.0)) for r in range(1000)]
        bands[nm] = {k: (float(np.sort([s[k] for s in S if s[k] is not None])[5]), float(np.sort([s[k] for s in S if s[k] is not None])[994]))
                     for k in ("s1", "s2", "s3", "s4")}
        for k in ("s1", "s2", "s3", "s4"):
            if not np.allclose(bands[nm][k], cal["bands"][nm][k], rtol=0, atol=1e-12):
                mm.append(f"band {nm} {k}")

    def adequate(st):
        return any(all(st[k] is None or bands[n][k][0] <= st[k] <= bands[n][k][1] for k in ("s1", "s2", "s3", "s4")) for n in ("M0", "M1"))
    # validation
    T = cal["truths"]
    val = {}
    for v, t in enumerate(T):
        cov = sel = cas = covsel = 0
        for r in range(1000):
            y = resp(50_100_000 + 1000 * v + r, t["a"], t["b"])
            lp = lp_of(y)
            R = (2 * (lp.max() - lp) <= crit).reshape(NA, NB)
            f, lab = geom(R)
            s_ok = adequate(stats(y)) and f["geometry_ok"]
            if t["on_node"]:
                cov += int(R[t["ia"], t["ib"]])
            if s_ok:
                sel += 1
                cas += int(f["tau_min"] <= t["tau_years"] <= f["tau_max"])
                if t["on_node"]:
                    covsel += int(R[t["ia"], t["ib"]])
        val[t["name"]] = dict(covered=cov if t["on_node"] else None, selected=sel, hull_covered=cas)
        ref_v = cal["validation"][t["name"]]
        if (t["on_node"] and ref_v["covered"] != cov) or ref_v["selected"] != sel or ref_v["coverage_after_selection"]["k"] != cas:
            mm.append(f"validation {t['name']}: {ref_v.get('covered')}/{ref_v['selected']}/{ref_v['coverage_after_selection']['k']} vs {cov}/{sel}/{cas}")
    cal_reg = all(beta_dist.ppf(0.05 / 7, val[T[v]["name"]]["covered"], 1000 - val[T[v]["name"]]["covered"] + 1) >= 0.90 for v in range(7))
    if cal_reg != cal["validation"]["calibrated_region"]:
        mm.append("calibrated_region")
    # observed
    resp_obs = pd.read_csv(A.ROWS_R1, usecols=["HARPNUM", "T_REC", "response_e_mm"])
    m_ = SA["rows"][["HARPNUM", "T_REC"]].merge(resp_obs, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    y = agg(m_.response_e_mm.to_numpy(float))
    lp = lp_of(y)
    R = (2 * (lp.max() - lp) <= crit).reshape(NA, NB)
    f, _ = geom(R)
    st = stats(y)
    adq = adequate(st)
    for k in ("n_nodes", "n_components", "origin", "b0", "sd", "amin8", "extension", "geometry_ok"):
        if f[k] != summ["geometry"][k]:
            mm.append(f"observed geometry {k}: {summ['geometry'][k]} vs {f[k]}")
    for k in ("tau_min", "tau_max", "delta_max_nodes"):
        x, yv = f[k], summ["geometry"][k]
        if (x is None) != (yv is None) or (x is not None and abs(x - yv) > 1e-9 * max(1, abs(x))):
            mm.append(f"observed {k}")
    if adq != summ["noise_adequate"]:
        mm.append("noise adequacy")
    rep.update(observed=dict(geometry=f, noise_stats=st, adequate=adq), validation=val, calibrated_region=cal_reg,
               mismatches=mm, n_mismatches=len(mm))
    (ROOT / "reviews/AUTONOMA_20261224_AT/RICONTEGGIO_P10C_CLAUDE.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: rep[k] for k in ("receipt_ok", "freeze_files_ok", "n_mismatches", "calibrated_region")}, ensure_ascii=False))
    print(json.dumps(rep["observed"], ensure_ascii=False, default=str)[:1500])
    print(mm[:20])


if __name__ == "__main__":
    main()
