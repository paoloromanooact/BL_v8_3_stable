#!/usr/bin/env python3
"""Equation (8): BIC of the two forms and of tau for EVERY version of T used in the project (Gianluca, 23 Dec: «dei vari modelli
usati dobbiamo dire con analisi BIC quale tau otteniamo»; «il T su cui calcoli tau deve essere esplicitato e lo devi fare per
tutti i T generati a partire da Br, SSN o altro»).

POST HOC and DESCRIPTIVE: no verdict of any frozen step changes. Same response, same sample and same fitting code for every T:
the HMI BL efficiency of the R1 regions (e_i = d cos(lambda) sin(alpha) H, Mm, flux weights) and of the C2 cells (CR x hemisphere,
>= 3 regions), the composition columns of the runner, and the runner's fit_denominator (scripts/eq8_hmi_r1.py, frozen):
  M0: D = 1;  M1 (Eq. 1): D = 1 + a (T/s)^2;  M2 (Eq. 2): D = 1 + a [(T/s)^2 + (tau Tdot/s)^2], tau on the runner grid (days).
BIC as in the protocol of step B (eq8_hmi_r1_observed.bic_table): n = number of distinct CR, k = composition + 1 (a) + 1 (tau),
BIC = n ln(SSE/n) + k ln n. For each T: BIC of M0, M1, M2(tau) for every tau, the tau of minimum BIC and the set of tau with
BIC(tau) - min <= 2. Validation: the masked HMI T (variant A) reproduces the published BIC of step B.

Run from the BL repository root: .venv/bin/python scripts/eq8_bic_tau_versions.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_figures_nota as F  # noqa: E402

OUT = Path("results/EQ8_BIC")
ROWS = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
OBSERVED = Path("results/EQ8_HMI/R1/OBSERVED/OBSERVED.json")
JD0, PERIOD = 2398140.2270, 27.2752316


def frac_cr_of_year(y):
    jd = 2451545.0 + (np.asarray(y, float) - 2000.0) * 365.25
    return (jd - JD0) / PERIOD


def interp_series(pos, val, x, max_gap=1.6):
    """Linear interpolation of (pos, val) at x; NaN if a neighbour is missing or the neighbours are farther than max_gap units."""
    o = np.argsort(pos)
    pos, val = np.asarray(pos, float)[o], np.asarray(val, float)[o]
    ok = np.isfinite(val)
    out = np.full(len(x), np.nan)
    j = np.searchsorted(pos, x)
    for i, (xx, jj) in enumerate(zip(x, j)):
        if jj < len(pos) and abs(pos[jj] - xx) < 1e-9:       # exactly at a sample position: its value, neighbours not needed
            out[i] = val[jj] if ok[jj] else np.nan
        elif 0 < jj < len(pos):
            a, b = jj - 1, jj
            if ok[a] and ok[b] and pos[b] - pos[a] <= max_gap:
                f = (xx - pos[a]) / (pos[b] - pos[a])
                out[i] = (1 - f) * val[a] + f * val[b]
    return out


def predictors_for(d, unit, lv):
    """T and Tdot (per day) of one version at the positions of the rows of level lv (R1: region x; C2: cell centre)."""
    T = np.full(len(lv.x), np.nan)
    R = np.full(len(lv.x), np.nan)
    for h in ("N", "S"):
        g = d[d.hemisphere == h] if (d.hemisphere == h).any() else d[d.hemisphere == "G"]
        if g.empty:
            continue
        if unit == "rotazione":
            pos = g.key.to_numpy() + 0.5
        else:                                               # centre of the calendar month, exactly, in fractional CR
            yy, mm = (g.key.to_numpy() - 1) // 12, (g.key.to_numpy() - 1) % 12 + 1
            start = pd.to_datetime(dict(year=yy, month=mm, day=1))
            end = start + pd.offsets.MonthBegin(1)
            jd = (start.map(pd.Timestamp.to_julian_date).to_numpy() + end.map(pd.Timestamp.to_julian_date).to_numpy()) / 2
            pos = (jd - JD0) / PERIOD
        m = lv.hemisphere == h
        T[m] = interp_series(pos, g["T"].to_numpy(), lv.x[m], 1.6 if unit == "rotazione" else 1.3)
        R[m] = interp_series(pos, g.Tdot_per_year.to_numpy() / 365.25, lv.x[m], 1.6 if unit == "rotazione" else 1.3)
    return T, R


def bic_profile(y, lv, T, R, s, mask):
    n_cr, p = len(np.unique(lv.cr[mask])), lv.C.shape[1]

    def bic(sse, k):
        return float(n_cr * np.log(sse / n_cr) + (p + k) * np.log(n_cr))
    t2 = (T / s) ** 2
    s0 = E.fit_denominator(np.zeros((len(y), 0)), y, lv, mask)[0]
    s1, c1, _ = E.fit_denominator(t2[:, None], y, lv, mask)
    prof = []
    for tau in E.TAU_GRID:
        u = t2 + (tau * R / s) ** 2
        sse, c, _ = E.fit_denominator(u[:, None], y, lv, mask)
        prof.append((tau, sse, float(c[0]), bic(sse, 2)))
    return dict(n_rows=int(mask.sum()), n_cr=n_cr, bic_M0=bic(s0, 0), bic_M1=bic(s1, 1), a_M1=float(c1[0]),
                profile=[dict(tau_days=t, sse=float(sv), a=a, bic=b) for t, sv, a, b in prof])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    S = E.setup("masked")
    lv = S["lv"]
    rows = pd.read_csv(ROWS)
    reg = S["regions"]
    assert (rows.HARPNUM.to_numpy() == reg.HARPNUM.to_numpy()).all() and (rows.T_REC.to_numpy() == reg.T_REC.to_numpy()).all()
    y = {"R1": rows.response_e_mm.to_numpy(float)}
    y["C2"] = lv["C2"].aggregate(y["R1"])
    versions = F.t_versions()
    # common scale: s = sqrt(10) * median(|T_version|) / median(|T_variant_A|) on the rows of each level (the runner's fixed
    # scale for variant A); BIC and tau do not depend on s, only the bound A_MAX of a does
    TA = {k: predictors_for(versions["03_Br_HMI_mascherato"][0], "rotazione", lv[k])[0] for k in lv}
    results, curves = [], []
    for name, (d, unit, signed, desc, form, tunit) in versions.items():
        for k in ("R1", "C2"):
            T, R = predictors_for(d, unit, lv[k])
            mask = np.isfinite(T) & np.isfinite(R) & np.isfinite(y[k])
            if mask.sum() < 30 or len(np.unique(lv[k].cr[mask])) < 10:
                results.append(dict(version=name, level=k, n_rows=int(mask.sum()), note="troppo poche righe con T e Ṫ"))
                continue
            ref = np.nanmedian(np.abs(TA[k][mask]))
            s = np.sqrt(10.0) * np.nanmedian(np.abs(T[mask])) / ref if np.isfinite(ref) and ref > 0 else np.sqrt(10.0)
            r = bic_profile(y[k], lv[k], T, R, s, mask)
            pr = pd.DataFrame(r["profile"])
            bmin = pr.bic.min()
            tau_hat = int(pr.loc[pr.bic.idxmin(), "tau_days"])
            supp = pr[pr.bic - bmin <= 2.0].tau_days
            best_model = min((("M0", r["bic_M0"]), ("M1", r["bic_M1"]), ("M2", bmin)), key=lambda t: t[1])[0]
            results.append(dict(version=name, level=k, T_definition=desc, n_rows=r["n_rows"], n_cr=r["n_cr"], scale_s=s,
                                bic_M0=r["bic_M0"], bic_M1=r["bic_M1"], bic_M2_best=bmin, dBIC_M1_M0=r["bic_M1"] - r["bic_M0"],
                                dBIC_M2_M1=bmin - r["bic_M1"], best_model=best_model, a_M1=r["a_M1"],
                                tau_bic_days=tau_hat, a_at_tau=float(pr.loc[pr.bic.idxmin(), "a"]),
                                tau_dBIC2_min_days=int(supp.min()), tau_dBIC2_max_days=int(supp.max()),
                                bic_range_over_tau=float(pr.bic.max() - bmin)))
            curves += [dict(version=name, level=k, tau_days=row.tau_days, bic_M2=row.bic, bic_M1=r["bic_M1"], bic_M0=r["bic_M0"],
                            a=row.a) for row in pr.itertuples()]
            print(name, k, "n", r["n_rows"], "M0 %.2f M1 %.2f M2 %.2f tau %d" % (r["bic_M0"], r["bic_M1"], bmin, tau_hat), flush=True)
    res = pd.DataFrame(results)
    res.to_csv(OUT / "BIC_TAU_BY_T_VERSION.csv", index=False)
    pd.DataFrame(curves).to_csv(OUT / "BIC_TAU_CURVES.csv", index=False)
    # validation against the published BIC of step B (variant A = masked HMI T)
    ob = json.loads(OBSERVED.read_text())["A_primary"]
    val = {}
    for k in ("R1", "C2"):
        row = res[(res.version == "03_Br_HMI_mascherato") & (res.level == k)].iloc[0]
        val[k] = dict(M0=(row.bic_M0, ob[k]["bic"]["M0"]["bic"]), M1=(row.bic_M1, ob[k]["bic"]["M1"]["bic"]),
                      M2=(row.bic_M2_best, ob[k]["bic"]["M2"]["bic"]))
    (OUT / "VALIDATION.json").write_text(json.dumps(val, indent=1) + "\n")
    print(json.dumps(val, indent=1))


if __name__ == "__main__":
    main()
