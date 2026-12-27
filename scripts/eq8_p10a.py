#!/usr/bin/env python3
"""Equation (8), step P10a: predictors T and Tdot of HMI version 03 on synthetic signals with known derivative.

Protocol docs/PROTOCOL_EQ8_P10A_DRAFT.md (rev. 2; frozen copy docs/PROTOCOL_EQ8_P10A.md), which includes the Codex proposal
reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10A_PROPOSTA_R1.txt. Note: eq. (5), (15)-(17), sections 9.5-9.7; it prepares the
comparison of the two forms of eq. (8) and tau (P10b, P10c).

Reads only predictor columns: the raw masked activity (results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv) and, with explicit usecols,
keys, positions, fluxes and exported predictors of the frozen step-A rows (no efficiency, tilt or Hale column). Every filter,
interpolation, lag and memory is a fixed linear operator on the CR grid of each hemisphere (the validity pattern does not
depend on the replicate), checked against the step-A exports and against the original functions.

Commands:
  selftest | design | timing | freeze | run [--dry --out DIR]
"""
import argparse
import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import make_smoothing_spline
from scipy.signal import savgol_coeffs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_hmi_r1 as H  # noqa: E402  (interp_at, transform, memory, CYCLE_START_CR)
import eq8_hmi_r1_prechecks as PC  # noqa: E402  (series, sg, MASKED, CARRINGTON_DAYS)

DRAFT = Path("docs/PROTOCOL_EQ8_P10A_DRAFT.md")
PROTOCOL = Path("docs/PROTOCOL_EQ8_P10A.md")
PROPOSAL = Path("reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10A_PROPOSTA_R1.txt")
ROWS_R1 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
ROWS_C2 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_C2_sqrt_masked.csv")
OUT = Path("results/EQ8_P10A")
PRED = ["T0", "T1", "T2", "T3", "T4", "T5", "T6", "R7", "M1", "M2", "M3", "M5", "M8"]
USECOLS_R1 = ["HARPNUM", "T_REC", "family_id", "x", "phi_mx", "lat_mean_deg", "age_days", "c2_cell", "cr", "hemisphere",
              "cycle"] + PRED
USECOLS_C2 = ["cr", "hemisphere"] + PRED
FORBIDDEN = {"tilt_deg", "hale_sign", "alpha_joy_deg", "latitude_joy", "response_e_mm", "weight", "area_cm2", "d_cm", "block",
             "C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7"}
DELTA = PC.CARRINGTON_DAYS          # 27.2753 d
SIGN_CR = H.CYCLE_START_CR[25]      # 2223
LAM = (12.0 / (2.0 * math.pi)) ** 4
T_SCALE = math.sqrt(10.0)           # sqrt(10 G), as step A
P_LIST, R_LIST = (120, 147, 174), (0.35, 0.50, 0.65)
AMP = ((0.7, 1.3), (1.0, 1.0), (1.3, 0.7))      # multipliers of cycles 24 and 25
SCEN = {1: (0.5, False, 0.0, 0.0), 2: (1.0, False, 0.0, 0.0), 3: (1.0, False, 0.6, 0.3), 4: (2.0, True, 0.6, 0.3)}
BASE_BUILD, BASE_VERIF, BASE_TIMING, DRY_SHIFT = 47_830_000, 47_832_000, 47_835_000, 50_000_000
N_BUILD, N_VERIF = 1000, 2000
TOL = {"E0": {"T": dict(g=(0.98, 1.02), e=0.05), "R": dict(g=(0.95, 1.05), e=0.10)},
       "E2": {"T": dict(g=(0.90, 1.10), e=0.25, cov=(0.92, 0.98), w=1.0), "R": dict(g=(0.80, 1.20), e=0.50, cov=(0.92, 0.98), w=2.0)}}
PRIMARY = [2, 8, 14, 20, 26, 32, 38, 44, 50]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jdump(obj, path):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False))


# ============================================================================ design and operators

def read_rows():
    """Step-A rows with explicit usecols; never a response column."""
    assert not FORBIDDEN & set(USECOLS_R1) and not FORBIDDEN & set(USECOLS_C2)
    r1 = pd.read_csv(ROWS_R1, usecols=USECOLS_R1)
    c2 = pd.read_csv(ROWS_C2, usecols=USECOLS_C2)
    assert set(r1.columns) == set(USECOLS_R1) and set(c2.columns) == set(USECOLS_C2)
    return r1, c2


def raw_series(method="source_mask"):
    act = pd.read_csv(PC.MASKED)
    act = act[act.status == "ok"]
    return PC.series(act[act.method == method], "raw_activity_g")


def sg_matrix(valid, deriv):
    """Rows: SG7 (quadratic, centred, complete windows) operator on the CR grid; NaN-free rows only where valid."""
    c = savgol_coeffs(7, 2, deriv=deriv, delta=DELTA, use="dot")
    n = len(valid)
    W = np.zeros((n, n))
    ok = np.zeros(n, bool)
    for k in range(3, n - 3):
        if valid[k - 3:k + 4].all():
            W[k, k - 3:k + 4] = c
            ok[k] = True
    return W, ok


def spline_matrix(valid, ok_sg):
    """Smoothing spline (lam fixed) per continuous segment of >= 7 valid CR, value and derivative per day at the centres
    admitted by SG7; linear in the data, built from unit vectors."""
    n = len(valid)
    S0, S1 = np.zeros((n, n)), np.zeros((n, n))
    k = 0
    while k < n:
        if not valid[k]:
            k += 1
            continue
        e = k
        while e < n and valid[e]:
            e += 1
        m = e - k
        if m >= 7:
            z = np.arange(m, dtype=float)
            for c in range(m):
                y = np.zeros(m)
                y[c] = 1.0
                f = make_smoothing_spline(z, y, lam=LAM)
                S0[k:e, k + c] = f(z)
                S1[k:e, k + c] = f.derivative()(z) / DELTA
        k = e
    S0[~ok_sg] = 0.0
    S1[~ok_sg] = 0.0
    return S0, S1


def memory_matrix(valid, kappa):
    """eq8_hmi_r1.memory as a linear operator (causal exponential mean, 3 kappa, renormalised, >= 2/3 of the weight)."""
    n = len(valid)
    kk = np.arange(3 * kappa + 1)
    wk = np.exp(-kk / kappa)
    M = np.zeros((n, n))
    ok = np.zeros(n, bool)
    for t in range(n):
        idx = t - kk
        good = (idx >= 0) & valid[np.clip(idx, 0, None)]
        if wk[good].sum() >= 2 / 3 * wk.sum():
            M[t, idx[good]] = wk[good] / wk[good].sum()
            ok[t] = True
    return M, ok


def interp_matrix(cr0, n, x, ok_center):
    """eq8_hmi_r1.interp_at as a matrix: rows = positions x, columns = grid CR (cr0 + index); exact centre uses only it."""
    n0 = np.floor(x - 0.5).astype(int)
    f = x - 0.5 - n0
    I = np.zeros((len(x), n))
    good = np.ones(len(x), bool)
    for i, (a, fi) in enumerate(zip(n0 - cr0, f)):
        if fi == 0:
            if 0 <= a < n and ok_center[a]:
                I[i, a] = 1.0
            else:
                good[i] = False
        else:
            if 0 <= a and a + 1 < n and ok_center[a] and ok_center[a + 1]:
                I[i, a], I[i, a + 1] = 1 - fi, fi
            else:
                good[i] = False
    return I, good


class Design:
    """Common sample, CR grids and fixed operators per hemisphere (R1 regions and C2 cells)."""

    def __init__(self, method="source_mask"):
        self.raw = raw_series(method)
        r1, c2 = read_rows()
        self.r1, self.c2 = r1, c2
        self.pos = {}
        self.ops = {}
        for h in ("N", "S"):
            s = self.raw[h]
            cr0, n = int(s.index[0]), len(s)
            valid = np.isfinite(s.to_numpy())
            W0, ok = sg_matrix(valid, 0)
            W1, ok1 = sg_matrix(valid, 1)
            assert (ok == ok1).all()
            S0, S1 = spline_matrix(valid, ok)
            mem = {k: memory_matrix(valid, k) for k in (1, 2, 3, 5, 8)}
            ent = dict(cr0=cr0, n=n, valid=valid, ok=ok, grid_x=np.arange(cr0, cr0 + n) + 0.5)
            for lev, frame, xcol in (("R1", r1, None), ("C2", c2, None)):
                m = (frame.hemisphere == h).to_numpy()
                x = frame.x.to_numpy()[m] if lev == "R1" else frame.cr.to_numpy()[m] + 0.5
                I, good = interp_matrix(cr0, n, x, ok)
                assert good.all(), f"positions outside the SG7 support ({lev} {h})"
                lag = {}
                for L in range(1, 7):
                    IL, gL = interp_matrix(cr0, n, x - L, ok)
                    lag[L] = (IL @ W0, gL)
                memo = {}
                for k, (Mk, okk) in mem.items():
                    Ik, gk = interp_matrix(cr0, n, x, okk)
                    memo[k] = (Ik @ Mk, gk)
                ent[lev] = dict(mask=m, x=x, sign=np.where(np.floor(x) < SIGN_CR, 1.0, -1.0), cr_cat=frame.cr.to_numpy()[m],
                                SG_T=I @ W0, SG_R=I @ W1, SP_T=I @ S0, SP_R=I @ S1, lag=lag, mem=memo)
            self.ops[h] = ent
        # weights for the metrics: 1 per C2 cell; flux share within the hemisphere subset for R1
        self.w = {}
        for h in ("N", "S"):
            m1 = self.ops[h]["R1"]["mask"]
            phi = self.r1.phi_mx.to_numpy()[m1]
            self.w[("R1", h)] = phi / phi.sum()
            n2 = self.ops[h]["C2"]["mask"].sum()
            self.w[("C2", h)] = np.full(n2, 1.0 / n2)

    def predictors(self, U, h, lev, filt="SG"):
        """Level (unsigned) and derivative per day at the positions, from U on the grid (n,) or (n, B)."""
        o = self.ops[h][lev]
        U0 = np.nan_to_num(U)
        return o[f"{filt}_T"] @ U0, o[f"{filt}_R"] @ U0


def check_design(D):
    """Keys, membership and reproduction of the step-A exports (T0-T6, R7, memories) on both levels."""
    r1, c2 = D.r1, D.c2
    out = dict(n_R1=len(r1), n_C2=len(c2), unique_R1=int(r1[["HARPNUM", "T_REC"]].drop_duplicates().shape[0]),
               unique_C2=int(c2[["cr", "hemisphere"]].drop_duplicates().shape[0]), c2_minus1=int((r1.c2_cell == -1).sum()))
    cell = r1[r1.c2_cell >= 0]
    out["c2_cell_ok"] = bool(((c2.cr.to_numpy()[cell.c2_cell] == cell.cr.to_numpy())
                              & (c2.hemisphere.to_numpy()[cell.c2_cell] == cell.hemisphere.to_numpy())).all())
    out["floor_x_ne_cr"] = int((np.floor(r1.x) != r1.cr).sum())
    maxdiff = {}
    for lev, frame in (("R1", r1), ("C2", c2)):
        for col in PRED:
            got = np.full(len(frame), np.nan)
            for h in ("N", "S"):
                U = H.transform(D.raw[h]).to_numpy()
                U0 = np.nan_to_num(U)
                o = D.ops[h][lev]
                if col == "T0":
                    v = o["SG_T"] @ U0
                elif col == "R7":
                    v = o["SG_R"] @ U0
                elif col[0] == "T":
                    A, g = o["lag"][int(col[1])]
                    v = np.where(g, A @ U0, np.nan)
                else:
                    A, g = o["mem"][int(col[1:])]
                    v = np.where(g, A @ U0, np.nan)
                got[o["mask"]] = v
            ref = frame[col].to_numpy()
            both = np.isfinite(ref)
            assert (np.isfinite(got) == both).all(), f"support differs {lev} {col}"
            d = np.abs(got[both] - ref[both]) / (1 + np.abs(ref[both]))
            maxdiff[f"{lev}/{col}"] = float(d.max())
    out["max_rel_diff"] = maxdiff
    out["reproduces_A"] = all(v <= 1e-10 for v in maxdiff.values())
    return out


# ============================================================================ synthetic truths

def truth_table(D):
    """63 truths: j = 2 (9 iP + 3 ir + ia) + id, then 9 rapid on the primaries (j = 54 + 3 iP + ir)."""
    F, B = {}, {}
    for h in ("N", "S"):
        U = H.transform(D.raw[h]).dropna().to_numpy()
        F[h] = float(np.quantile(U, 0.10))
        B[h] = float(np.quantile(U, 0.90) - np.quantile(U, 0.10))
        assert B[h] > 0
    rows = []
    for iP, P in enumerate(P_LIST):
        for ir, r in enumerate(R_LIST):
            for ia, amp in enumerate(AMP):
                for idd in (0, 1):
                    j = 2 * (9 * iP + 3 * ir + ia) + idd
                    rows.append(dict(j=j, iP=iP, ir=ir, ia=ia, id=idd, P=P, r=r, m24=amp[0], m25=amp[1], rapid=False,
                                     primary=(ia == 1 and idd == 0)))
    for iP, P in enumerate(P_LIST):
        for ir, r in enumerate(R_LIST):
            rows.append(dict(j=54 + 3 * iP + ir, iP=iP, ir=ir, ia=1, id=0, P=P, r=r, m24=1.0, m25=1.0, rapid=True, primary=False))
    T = pd.DataFrame(rows).sort_values("j").reset_index(drop=True)
    assert list(T.j) == list(range(63)) and list(T.j[T.primary]) == PRIMARY
    for h in ("N", "S"):
        T[f"F_{h}"], T[f"B_{h}"] = F[h], B[h]
    return T


def truth_eval(row, h, x):
    """U*(x) (sqrt G) and dU*/dt (sqrt G per day) at fractional CR x; plus cycle index, rise flag."""
    z = np.asarray(x, float) - SIGN_CR
    P, r = row["P"], row["r"]
    off = 0.0 if row["id"] == 0 else (-4.0 if h == "N" else 4.0)
    bfac = 1.0 if row["id"] == 0 else (1.15 if h == "N" else 0.85)
    c = np.floor((z - off) / P)                  # 0 -> cycle 25, -1 -> cycle 24
    q = (z - off) / P - c
    mult = np.where(c >= 0, row["m25"], row["m24"])
    Bc = row[f"B_{h}"] * bfac * mult
    p = np.where(q <= r, q / (2 * r), 0.5 + (q - r) / (2 * (1 - r)))
    dp = np.where(q <= r, 1 / (2 * r), 1 / (2 * (1 - r)))
    U = row[f"F_{h}"] + Bc * np.sin(np.pi * p) ** 2
    dU = np.pi * Bc / (P * DELTA) * np.sin(2 * np.pi * p) * dp
    if row["rapid"]:
        ph = 0.0 if h == "N" else np.pi / 2
        mod = 1 + 0.10 * np.sin(2 * np.pi * z / 12 + ph)
        dmod = 0.10 * np.cos(2 * np.pi * z / 12 + ph) * 2 * np.pi / (12 * DELTA)
        F0 = row[f"F_{h}"]
        dU = dU * mod + (U - F0) * dmod
        U = F0 + (U - F0) * mod
    return U, dU, (c + 25).astype(int), q <= r


# ============================================================================ noise

def noise_scale(D):
    out = {}
    for h in ("N", "S"):
        A = D.raw[h].to_numpy()
        d = A[2:] - 2 * A[1:-1] + A[:-2]
        d = d[np.isfinite(d)]
        mad = float(np.median(np.abs(d - np.median(d))))
        S = mad / (0.67448975 * math.sqrt(6))
        conv = False
        if len(d) < 30 or S <= 0:
            S, conv = 0.05 * float(np.nanmedian(A)), True
        out[h] = dict(n_triples=int(len(d)), MAD=mad, S=S, conventional=conv)
    return out


def draw_Z(n, rho, cns, seeds):
    """AR(1) bivariate innovations, stationary start, contemporaneous N-S correlation cns; one generator per replicate."""
    B = len(seeds)
    eta = np.empty((B, n, 2))
    for b, ss in enumerate(seeds):
        g = np.random.Generator(np.random.PCG64(np.random.SeedSequence(list(ss))))
        e = g.standard_normal((n, 2))
        eta[b, :, 0] = e[:, 0]
        eta[b, :, 1] = cns * e[:, 0] + math.sqrt(1 - cns * cns) * e[:, 1]
    Z = np.empty_like(eta)
    Z[:, 0] = eta[:, 0]
    a = math.sqrt(1 - rho * rho)
    for k in range(1, n):
        Z[:, k] = rho * Z[:, k - 1] + a * eta[:, k]
    return Z


class Grid:
    """Common CR axis of the two hemispheres (the noise evolves on the full common grid)."""

    def __init__(self, D):
        lo = min(D.ops[h]["cr0"] for h in ("N", "S"))
        hi = max(D.ops[h]["cr0"] + D.ops[h]["n"] for h in ("N", "S"))
        self.cr0, self.n = lo, hi - lo
        self.x = np.arange(lo, hi) + 0.5
        self.sl = {h: slice(D.ops[h]["cr0"] - lo, D.ops[h]["cr0"] - lo + D.ops[h]["n"]) for h in ("N", "S")}


# ============================================================================ metrics

def wstats(w, ystar, yhat):
    """Weighted error statistics per replicate (yhat shape (P, B)); also returns sd_w of the truth."""
    e = yhat - ystar[:, None]
    me = w @ e
    mae = w @ np.abs(e)
    mse = w @ (e * e)
    ys = ystar - w @ ystar
    vs = w @ (ys * ys)
    yh = yhat - (w @ yhat)[None, :]
    cov = w @ (ys[:, None] * yh)
    vh = w @ (yh * yh)
    with np.errstate(divide="ignore", invalid="ignore"):
        G = cov / vs
        corr = cov / np.sqrt(vs * vh)
        sdr = np.sqrt(vh / vs)
    return dict(me=me, mae=mae, mse=mse, G=G, corr=corr, sdr=sdr), math.sqrt(vs)


def summarise(d, sd):
    """Means over replicates, standard errors (ddof = 1), E = sqrt(mean MSE)/sd with delta-method SE, RMSE in native units."""
    n = len(d["me"])
    out = dict(n=n, sd_true=sd)
    for k, v in d.items():
        v = np.asarray(v, float)
        out[k] = float(v.mean())
        out[f"se_{k}"] = float(v.std(ddof=1) / math.sqrt(n)) if n > 1 else 0.0
        out[f"sum_{k}"] = float(v.sum())
        out[f"sumsq_{k}"] = float((v * v).sum())
    out["rmse"] = math.sqrt(out["mse"])
    out["se_rmse"] = out["se_mse"] / (2 * out["rmse"]) if out["rmse"] > 0 else 0.0
    out["E"] = out["rmse"] / sd if sd > 0 else None
    out["se_E"] = out["se_rmse"] / sd if sd > 0 else None
    return out


def subgroup_masks(D, row, h, lev):
    o = D.ops[h][lev]
    x = o["x"]
    U, dU, cyc, rise = truth_eval(row, h, x)
    valid = D.ops[h]["valid"]
    bad = np.where(~valid)[0] + D.ops[h]["cr0"] + 0.5
    dist_hole = np.min(np.abs(x[:, None] - bad[None, :]), axis=1) if len(bad) else np.full(len(x), np.inf)
    return {"cycle24": cyc == 24, "cycle25": cyc == 25, "outside_24_25": (cyc != 24) & (cyc != 25), "rise": rise,
            "decline": ~rise, "near_sign": np.abs(x - SIGN_CR) <= 3, "near_hole": dist_hole <= 6}


def block_metrics(D, row, h, lev, Tv, Rv, Tb=None, Rb=None):
    """Every metric of one (h, lev, filter) for verification predictions Tv, Rv (P, B); construction Tb, Rb for coverage."""
    w = D.w[(lev, h)]
    o = D.ops[h][lev]
    U, dU, _, _ = truth_eval(row, h, o["x"])
    sign = o["sign"]
    res, per_pos = {}, {}
    for Y, yv, yb, ys in (("T", Tv, Tb, U), ("R", Rv, Rb, dU)):
        d, sd = wstats(w, ys, yv)
        m = summarise(d, sd)
        dsg, sd_sg = wstats(w, sign * ys, sign[:, None] * yv)   # signed (eq. 15): T = s L, Tdot_branch = s Ldot
        m["G_signed"] = float(np.mean(dsg["G"]))
        m["me_signed"] = float(np.mean(dsg["me"]))
        m["corr_signed"] = float(np.mean(dsg["corr"]))
        m["sdr_signed"] = float(np.mean(dsg["sdr"]))
        m["sd_true_signed"] = sd_sg
        m["E_signed"] = math.sqrt(float(np.mean(dsg["mse"]))) / sd_sg if sd_sg > 0 else None
        if yb is not None:
            eb = yb - ys[:, None]
            q_lo, q_hi = np.quantile(eb, 0.025, axis=1), np.quantile(eb, 0.975, axis=1)
            ev = yv - ys[:, None]
            inside = (ev >= q_lo[:, None]) & (ev <= q_hi[:, None])
            c_rep = w @ inside
            m["coverage"] = dict(mean=float(c_rep.mean()), se=float(c_rep.std(ddof=1) / math.sqrt(len(c_rep))),
                                 min_position=float(inside.mean(1).min()),
                                 width_ratio_median=float(np.median(q_hi - q_lo) / sd))
            per_pos[f"{Y}_q_lo"], per_pos[f"{Y}_q_hi"] = q_lo, q_hi
            per_pos[f"{Y}_cover_count"] = inside.sum(1)
        sub = {}
        for gname, gm in subgroup_masks(D, row, h, lev).items():
            ent = dict(n_pos=int(gm.sum()), n_cr=int(len(np.unique(o["cr_cat"][gm]))))
            if gm.sum() >= 1:
                wg = w[gm] / w[gm].sum()
                dg, sdg = wstats(wg, ys[gm], yv[gm])
                ent["me"] = float(dg["me"].mean())
                ent["rmse"] = math.sqrt(float(dg["mse"].mean()))
                ent["E"] = ent["rmse"] / sdg if sdg > 0 else None
                ent["G"] = float(np.nanmean(dg["G"])) if sdg > 0 else None
            else:
                ent["empty"] = True
            sub[gname] = ent
        m["sub"] = sub
        res[Y] = m
    # extras: u^2, v^2 errors, error correlation (unsigned and signed: the signed errors are centred per replicate after the
    # sign, so the two differ when the sign changes across positions), weighted wrong sign of Tdot above threshold
    eT, eR = Tv - U[:, None], Rv - dU[:, None]
    eu2 = (Tv ** 2 - (U ** 2)[:, None]) / 10.0
    ev2 = (Rv ** 2 - (dU ** 2)[:, None]) / 10.0
    def wcorr(a, b):
        ca, cb = a - w @ a, b - w @ b
        with np.errstate(divide="ignore", invalid="ignore"):
            return (w @ (ca * cb)) / np.sqrt((w @ (ca * ca)) * (w @ (cb * cb)))
    corr = wcorr(eT, eR)
    corr_s = wcorr(sign[:, None] * eT, sign[:, None] * eR)
    rms = math.sqrt(float(w @ (dU * dU)))
    big = np.abs(dU) >= 0.25 * rms
    if big.any():
        wb = w[big] / w[big].sum()
        wrong = wb @ (np.sign(Rv[big]) != np.sign(dU[big])[:, None])
        wrong_m = float(wrong.mean())
    else:
        wrong_m = None
    res["extra"] = dict(me_u2=float((w @ eu2).mean()), rmse_u2=math.sqrt(float((w @ eu2 ** 2).mean())),
                        me_v2=float((w @ ev2).mean()), rmse_v2=math.sqrt(float((w @ ev2 ** 2).mean())),
                        err_corr_TR=float(np.nanmean(corr)), err_corr_TR_signed=float(np.nanmean(corr_s)), wrong_sign_Tdot=wrong_m, n_above_threshold=int(big.sum()))
    return res, per_pos


def scenario_block(D, G, row, e, n_build, n_verif, base_b, base_v, keep_examples=3):
    """All metrics of one truth x scenario (e = 0 deterministic); returns (json block, arrays for the npz)."""
    j = int(row["j"])
    Astar = np.empty((G.n, 2))
    for k, h in enumerate(("N", "S")):
        U, _, _, _ = truth_eval(row, h, G.x)
        Astar[:, k] = U * U
    S = noise_scale(D)

    def predict(Arep):
        out = {}
        for k, h in enumerate(("N", "S")):
            Uh = np.sqrt(np.clip(Arep[G.sl[h], k, :], 0, None))
            Uh[~D.ops[h]["valid"], :] = 0.0
            for lev in ("R1", "C2"):
                for filt in ("SG", "SP"):
                    out[(h, lev, filt)] = D.predictors(Uh, h, lev, filt)
        return out

    res = dict(j=j, e=e, n_build=n_build if e else 0, n_verif=n_verif if e else 1, metrics={})
    arrays = {}
    if e == 0:
        pr = predict(Astar[:, :, None])
        for (h, lev, filt), (Th, Rh) in pr.items():
            m, _ = block_metrics(D, row, h, lev, Th, Rh)
            res["metrics"][f"{filt}/{lev}/{h}"] = m
            arrays[f"pred_{filt}_{lev}_{h}"] = np.stack([Th[:, 0], Rh[:, 0]])
        return res, arrays
    c, hetero, rho, cns = SCEN[e]
    scale = np.array([S["N"]["S"], S["S"]["S"]])
    gfac = np.sqrt(Astar / np.median(Astar, axis=0)) if hetero else np.ones_like(Astar)

    def replicate_block(base, nrep):
        Z = draw_Z(G.n, rho, cns, [(base + i, j, e) for i in range(nrep)])
        A = Astar[None] + c * scale[None, None, :] * gfac[None] * Z
        return predict(np.transpose(np.clip(A, 0, None), (1, 2, 0))), float(np.mean(A < 0))

    build, tr_b = replicate_block(base_b, n_build)
    verif, tr_v = replicate_block(base_v, n_verif)
    res["truncation_frac"] = (tr_b * n_build + tr_v * n_verif) / (n_build + n_verif)
    for key in verif:
        h, lev, filt = key
        Tb, Rb = build[key]
        Tv, Rv = verif[key]
        m, per_pos = block_metrics(D, row, h, lev, Tv, Rv, Tb, Rb)
        res["metrics"][f"{filt}/{lev}/{h}"] = m
        for k, v in per_pos.items():
            arrays[f"{k}_{filt}_{lev}_{h}"] = v
        arrays[f"examples_{filt}_{lev}_{h}"] = np.stack([np.concatenate([Tb[:, :keep_examples], Tv[:, :keep_examples]], 1),
                                                         np.concatenate([Rb[:, :keep_examples], Rv[:, :keep_examples]], 1)])
    return res, arrays


# ============================================================================ verdict

def classify(est, se, lo=None, hi=None, uncertain=True):
    ok = (lo is None or est >= lo) and (hi is None or est <= hi)
    if uncertain and se and se > 0:
        if any(abs(est - b) <= 2 * se for b in (lo, hi) if b is not None):
            return "incerto"
    return "superato" if ok else "fallito"


def verdict(blocks):
    """SG7 tolerances on the 9 primary truths, C2, N and S separately (protocol section 5)."""
    out = {}
    for j in PRIMARY:
        for h in ("N", "S"):
            r = {}
            m0 = blocks[(j, 0)]["metrics"][f"SG/C2/{h}"]
            m2 = blocks[(j, 2)]["metrics"][f"SG/C2/{h}"]
            for Y in ("T", "R"):
                t0, t2 = TOL["E0"][Y], TOL["E2"][Y]
                r[f"E0/{Y}/gain"] = classify(m0[Y]["G"], 0, *t0["g"], uncertain=False)
                r[f"E0/{Y}/E"] = classify(m0[Y]["E"], 0, None, t0["e"], uncertain=False)
                r[f"E2/{Y}/gain"] = classify(m2[Y]["G"], m2[Y]["se_G"], *t2["g"])
                r[f"E2/{Y}/E"] = classify(m2[Y]["E"], m2[Y]["se_E"], None, t2["e"])
                cv = m2[Y]["coverage"]
                r[f"E2/{Y}/coverage"] = classify(cv["mean"], cv["se"], *t2["cov"])
                r[f"E2/{Y}/width"] = classify(cv["width_ratio_median"], 0, None, t2["w"], uncertain=False)
            out[f"j{j}/{h}"] = r
    flat = [v for r in out.values() for v in r.values()]
    E0 = [v for r in out.values() for k, v in r.items() if k.startswith("E0")]
    E2 = [v for r in out.values() for k, v in r.items() if k.startswith("E2") and "coverage" not in k]
    COV = [v for r in out.values() for k, v in r.items() if "coverage" in k]
    summary = dict(
        E0="SG7 inadeguato per la ricostruzione primaria" if "fallito" in E0 else "E0 superato",
        E2=("recupero insufficiente sotto il rumore di riferimento" if "fallito" in E2 else
            ("verifica aperta (incerto)" if "incerto" in E2 else "E2 superato")),
        coverage=("anomalia di copertura da diagnosticare" if "fallito" in COV else
                  ("verifica aperta (incerto)" if "incerto" in COV else "controllo di propagazione superato")),
        counts={k: flat.count(k) for k in ("superato", "fallito", "incerto")},
        by_criterion={c: {k: sum(1 for r in out.values() if r[c] == k) for k in ("superato", "fallito", "incerto")}
                      for c in next(iter(out.values())).keys()})
    return dict(per_truth=out, summary=summary)


# ============================================================================ design manifest

def design_manifest(D):
    """Keys, C2 rebuilt from R1 (cells with >= 3 regions), memberships, fluxes, exclusions, support, comparison with A,
    noise scale and diagnostics, spline gain, library versions. Raises if the design differs from step A."""
    cd = check_design(D)
    r1, c2 = D.r1, D.c2
    cells = r1.groupby(["cr", "hemisphere"]).size()
    rebuilt = cells[cells >= 3].reset_index()[["cr", "hemisphere"]]
    order_ok = bool(len(rebuilt) == len(c2) and (rebuilt.cr.to_numpy() == c2.cr.to_numpy()).all()
                    and (rebuilt.hemisphere.to_numpy() == c2.hemisphere.to_numpy()).all())
    in_cell = r1.set_index(["cr", "hemisphere"]).index.isin(pd.MultiIndex.from_frame(rebuilt))
    members_ok = bool(((r1.c2_cell >= 0).to_numpy() == in_cell).all())
    flux = r1[r1.c2_cell >= 0].groupby("c2_cell").phi_mx.sum()
    checks = dict(design=cd, c2_rebuilt_order=order_ok, c2_membership=members_ok, n_excluded_R1=int((r1.c2_cell < 0).sum()),
                  cell_flux_min=float(flux.min()), cell_flux_max=float(flux.max()), c2_positions_centre=True)
    ok = (cd["reproduces_A"] and cd["n_R1"] == 1938 and cd["n_C2"] == 255 and cd["unique_R1"] == 1938
          and cd["unique_C2"] == 255 and cd["c2_cell_ok"] and order_ok and members_ok and checks["n_excluded_R1"] == 68)
    import scipy
    support = {h: dict(cr0=D.ops[h]["cr0"], n=D.ops[h]["n"], n_valid=int(D.ops[h]["valid"].sum()),
                       n_sg7_centres=int(D.ops[h]["ok"].sum())) for h in ("N", "S")}
    m = 240
    v = np.ones(m, bool)
    W0m, okm = sg_matrix(v, 0)
    S0m, _ = spline_matrix(v, okm)
    y = np.sin(2 * np.pi * np.arange(m) / 12)
    sel = slice(24, m - 24)
    return dict(ok=bool(ok), checks=checks, support=support, noise_scale=noise_scale(D),
                spline_gain_12CR=float(np.dot((S0m @ y)[sel], y[sel]) / np.dot(y[sel], y[sel])),
                sg7_gain_12CR=float(np.dot((W0m @ y)[sel], y[sel]) / np.dot(y[sel], y[sel])),
                versions=dict(numpy=np.__version__, scipy=scipy.__version__, pandas=pd.__version__, python=sys.version.split()[0]),
                n_positions={f"{lev}/{h}": int(D.ops[h][lev]["mask"].sum()) for h in ("N", "S") for lev in ("R1", "C2")})


def noise_diagnostics(D):
    diag = {}
    for h in ("N", "S"):
        A = D.raw[h]
        d = (A.shift(-1) - 2 * A + A.shift(1)).dropna()
        terc = pd.qcut(A.reindex(d.index), 3, labels=False)
        diag[h] = {f"tercile{t}": float(np.median(np.abs(d[terc == t] - np.median(d[terc == t]))) / (0.67448975 * math.sqrt(6)))
                   for t in range(3)}
        for sh in ("shift_60", "shift_120", "shift_180", "shift_240", "shift_300"):
            Ss = raw_series(sh)[h]
            both = A.dropna().index.intersection(Ss.dropna().index)
            diff = (A[both] - Ss[both]).to_numpy()
            diag[h][sh] = dict(n=int(len(both)), mean=float(diff.mean()), sd=float(diff.std(ddof=1)))
    return diag


# ============================================================================ commands

def selftest():
    t0 = time.time()
    rep = {}
    c0 = savgol_coeffs(7, 2, deriv=0, delta=DELTA, use="dot")
    c1 = savgol_coeffs(7, 2, deriv=1, delta=DELTA, use="dot")
    rep["sg_weights"] = bool(np.allclose(c0, np.array([-2, 3, 6, 7, 6, 3, -2]) / 21, atol=1e-14, rtol=0)
                             and np.allclose(c1, np.arange(-3, 4) / (28 * DELTA), atol=1e-16, rtol=0))
    n = 40
    valid = np.ones(n, bool)
    valid[20] = False
    W0, ok = sg_matrix(valid, 0)
    W1, _ = sg_matrix(valid, 1)
    S0, S1 = spline_matrix(valid, ok)
    k = np.arange(n, dtype=float)
    tests = {}
    for name, y, dy in (("const", np.full(n, 3.0), np.zeros(n)), ("line", 2 + 0.5 * k, np.full(n, 0.5 / DELTA)),
                        ("quad", 1 + 0.1 * k + 0.02 * k * k, (0.1 + 0.04 * k) / DELTA)):
        yv = np.where(valid, y, 0)
        tests[f"SG/{name}"] = bool(np.allclose((W0 @ yv)[ok], y[ok], atol=1e-10) and np.allclose((W1 @ yv)[ok], dy[ok], atol=1e-12))
        if name != "quad":
            tests[f"SP/{name}"] = bool(np.allclose((S0 @ yv)[ok], y[ok], atol=1e-8) and np.allclose((S1 @ yv)[ok], dy[ok], atol=1e-10))
    imp = np.zeros(n)
    imp[10] = 1.0
    tests["SG/impulse"] = bool(np.allclose((W0 @ imp)[7:14], c0[::-1], atol=1e-14))
    tests["hole_and_edges"] = bool((~ok[[0, 1, 2, 17, 18, 19, 20, 21, 22, 23, n - 3, n - 2, n - 1]]).all() and ok[[3, 16, 24, n - 4]].all())
    I, good = interp_matrix(0, n, np.array([5.5, 5.75, 19.75, 30.5]), ok)
    tests["interp"] = bool(good[0] and good[1] and not good[2] and good[3] and I[0, 5] == 1 and I[0, 6] == 0
                           and abs(I[1, 5] - 0.75) < 1e-15 and abs(I[1, 6] - 0.25) < 1e-15)
    s = pd.Series(np.where(valid, 1 + 0.1 * k, np.nan), index=range(100, 100 + n))
    xs = np.array([110.5, 110.8, 125.3])
    ok_c = np.isfinite(PC.sg(s, 7, 0).to_numpy())
    Ii, gi = interp_matrix(100, n, xs, ok_c)
    ref_i = H.interp_at(PC.sg(s, 7, 0), xs)
    tests["interp_vs_eq8_hmi_r1"] = bool(np.allclose((Ii @ (W0 @ np.nan_to_num(s.to_numpy())))[gi], ref_i[gi], atol=1e-12))
    Mm, okm = memory_matrix(valid, 3)
    ref_m = H.memory(s, 3).to_numpy()
    tests["memory_vs_eq8_hmi_r1"] = bool((okm == np.isfinite(ref_m)).all()
                                         and np.allclose((Mm @ np.nan_to_num(s.to_numpy()))[okm], ref_m[okm], atol=1e-12))
    tests["sign"] = bool(np.array_equal(np.where(np.floor(np.array([2222.9, 2223.0, 2223.4])) < SIGN_CR, 1, -1), [1, -1, -1]))
    rep["operators"] = tests
    D = Design()
    man = design_manifest(D)
    rep["design"] = man
    T = truth_table(D)
    errs = []
    for _, row in T.iterrows():
        for h in ("N", "S"):
            x = np.linspace(2100, 2300, 4001) + 0.123
            U, dU, _, _ = truth_eval(row, h, x)
            hh = 1e-4
            Up, _, _, _ = truth_eval(row, h, x + hh)
            Um, _, _, _ = truth_eval(row, h, x - hh)
            errs.append(float(np.max(np.abs((Up - Um) / (2 * hh * DELTA) - dU)) / (np.max(np.abs(dU)) + 1e-30)))
    rep["truth_derivative_max_rel_err"] = max(errs)
    rep["truths_63"] = bool(len(T) == 63 and list(T.j[T.primary]) == PRIMARY)
    # AR(1) check with the reserved timing seeds (E3 parameters, long series): 100 replicates, j = 0, e = 3
    Z = draw_Z(4000, 0.6, 0.3, [(BASE_TIMING + i, 0, 3) for i in range(100)])
    lag1 = float(np.mean(Z[:, 1:, 0] * Z[:, :-1, 0]))
    ns = float(np.mean(Z[:, :, 0] * Z[:, :, 1]))
    var = float(np.mean(Z[:, :, 0] ** 2))
    rep["noise_check"] = dict(lag1=lag1, ns=ns, var=var, seeds=[BASE_TIMING, BASE_TIMING + 99],
                              ok=bool(abs(lag1 - 0.6) < 0.02 and abs(ns - 0.3) < 0.02 and abs(var - 1) < 0.03))
    sb = {(BASE_BUILD + i, j, e) for i in range(N_BUILD) for j in range(63) for e in range(1, 5)}
    sv = {(BASE_VERIF + i, j, e) for i in range(N_VERIF) for j in range(63) for e in range(1, 5)}
    st = {(BASE_TIMING + i, j, e) for i in range(100) for j in range(63) for e in range(1, 5)}
    rep["seeds"] = bool(len(sb) == 63 * 4 * N_BUILD and len(sv) == 63 * 4 * N_VERIF and not sb & sv and not sb & st
                        and not sv & st and BASE_BUILD + N_BUILD <= BASE_VERIF and BASE_VERIF + N_VERIF <= BASE_TIMING
                        and BASE_TIMING + 100 <= 47_840_000)
    rep["data_access"] = bool(not FORBIDDEN & set(D.r1.columns) and not FORBIDDEN & set(D.c2.columns))
    rep["ok"] = bool(rep["sg_weights"] and all(tests.values()) and man["ok"] and rep["truths_63"]
                     and rep["truth_derivative_max_rel_err"] < 1e-5 and rep["noise_check"]["ok"] and rep["seeds"]
                     and rep["data_access"])
    rep["seconds"] = time.time() - t0
    print(json.dumps(rep, indent=1, ensure_ascii=False, default=float))
    return rep


def atomic_npz(path, arrays):
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def expected_seeds(j, e, nb, nv, shift, timing):
    if e == 0:
        return None
    if timing:
        return dict(build=[BASE_TIMING, BASE_TIMING + nb - 1], verif=[BASE_TIMING + nb, BASE_TIMING + nb + nv - 1], j=j, e=e)
    return dict(build=[BASE_BUILD + shift, BASE_BUILD + shift + nb - 1], verif=[BASE_VERIF + shift, BASE_VERIF + shift + nv - 1],
                j=j, e=e)


def load_blocks(path, ex_dir, mode, nb, nv, shift, timing):
    """Verified resume: a truncated last line is dropped; every block must match mode, seeds, counts and npz digest."""
    blocks = {}
    if not path.exists():
        return blocks
    lines = path.read_text().splitlines(keepends=True)
    good = []
    for i, line in enumerate(lines):
        if not line.endswith("\n"):
            if i == len(lines) - 1:
                break                      # last line without terminator: dropped and recomputed, even if valid JSON
            raise SystemExit(f"corrupted block line {i}")
        try:
            b = json.loads(line)
        except json.JSONDecodeError:
            raise SystemExit(f"corrupted block line {i}")
        npz = ex_dir / b["npz"]
        exp_counts = (0, 1) if b["e"] == 0 else (nb, nv)
        if (b.get("mode") != mode or b["seeds"] != expected_seeds(b["j"], b["e"], nb, nv, shift, timing)
                or (b["n_build"], b["n_verif"]) != exp_counts or b["npz"] != f"arr_j{b['j']:02d}_e{b['e']}.npz"
                or not npz.exists() or sha(npz) != b["npz_sha256"] or (b["j"], b["e"]) in blocks):
            raise SystemExit(f"block {b['j']},{b['e']} does not match the run (mode, seeds, npz or duplicate)")
        blocks[(b["j"], b["e"])] = b
        good.append(line)
    if len(good) != len(lines):
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text("".join(good))
        os.replace(tmp, path)
    return blocks


def run(out, dry=False, only=None, timing=False):
    out.mkdir(parents=True, exist_ok=True)
    mode = "timing" if timing else ("dry" if dry else "run")
    if mode == "run":
        rec = json.loads((OUT / "FREEZE_P10A.json").read_text())
        for f, h in rec["files"].items():
            if sha(f) != h:
                raise SystemExit(f"frozen file changed: {f}")
        if not (out / "RUN_STARTED").exists():
            (out / "RUN_STARTED").write_text(time.strftime("%Y-%m-%dT%H:%M:%S"))
    D = Design()
    G = Grid(D)
    T = truth_table(D)
    shift = DRY_SHIFT if dry else 0
    nb, nv = (50, 50) if timing else ((20, 40) if dry else (N_BUILD, N_VERIF))
    path = out / "BLOCKS_P10A.jsonl"
    ex_dir = out / "ARRAYS"
    ex_dir.mkdir(exist_ok=True)
    blocks = load_blocks(path, ex_dir, mode, nb, nv, shift, timing)
    js = list(range(63)) if only is None else only
    t0 = time.time()
    for j in js:
        row = T.iloc[j].to_dict()
        for e in (0, 1, 2, 3, 4):
            if (j, e) in blocks:
                continue
            sd = expected_seeds(j, e, nb, nv, shift, timing)
            if e == 0:
                res, arr = scenario_block(D, G, row, 0, 0, 0, 0, 0)
            else:
                res, arr = scenario_block(D, G, row, e, nb, nv, sd["build"][0], sd["verif"][0])
            name = f"arr_j{j:02d}_e{e}.npz"
            atomic_npz(ex_dir / name, arr)
            res.update(mode=mode, seeds=sd, npz=name, npz_sha256=sha(ex_dir / name))
            with open(path, "a") as f:
                f.write(json.dumps(res, allow_nan=False, default=float) + "\n")
                f.flush()
                os.fsync(f.fileno())
            blocks[(j, e)] = res
            print(f"j={j} e={e} {time.time() - t0:.1f} s", flush=True)
    if timing:
        return time.time() - t0
    complete = len(blocks) == 315 and all((j, e) in blocks for j in range(63) for e in range(5))
    v = verdict(blocks) if all((j, e) in blocks for j in PRIMARY for e in (0, 2)) else None
    if complete or dry:
        summ = dict(stage="P10a", mode=mode, n_blocks=len(blocks), complete=complete, verdict=v, noise_scale=noise_scale(D),
                    spline_lambda=LAM, products={"BLOCKS_P10A.jsonl": sha(path)})
        jdump(json.loads(json.dumps(summ, default=float)), out / "SUMMARY_P10A.json")
        if mode == "run" and complete:
            prods = {"BLOCKS_P10A.jsonl": sha(path), "SUMMARY_P10A.json": sha(out / "SUMMARY_P10A.json")}
            prods.update({f"ARRAYS/{b['npz']}": b["npz_sha256"] for b in blocks.values()})
            jdump(dict(freeze_receipt_sha256=sha(OUT / "FREEZE_P10A.json"), n_blocks=len(blocks), products=prods),
                  out / "RUN_RECEIPT_P10A.json")
        print(json.dumps(v["summary"] if v else {}, indent=1, ensure_ascii=False))


def freeze():
    if not PROTOCOL.exists():
        raise SystemExit("frozen protocol copy missing")
    D = Design()
    man = design_manifest(D)
    if not man["ok"]:
        raise SystemExit("design differs from step A: freeze refused")
    OUT.mkdir(parents=True, exist_ok=True)
    T = truth_table(D)
    T.to_csv(OUT / "TRUTHS_P10A.csv", index=False)
    man["noise_diagnostics"] = noise_diagnostics(D)
    jdump(json.loads(json.dumps(man, default=float)), OUT / "DESIGN_P10A.json")
    sup = [dict(hemisphere=h, cr=D.ops[h]["cr0"] + k, valid=bool(D.ops[h]["valid"][k]), sg7_centre=bool(D.ops[h]["ok"][k]))
           for h in ("N", "S") for k in range(D.ops[h]["n"])]
    pd.DataFrame(sup).to_csv(OUT / "SUPPORT_P10A.csv", index=False)
    files = [PROTOCOL, PROPOSAL, Path("scripts/eq8_p10a.py"), Path("scripts/eq8_hmi_r1.py"), Path("scripts/eq8_hmi_r1_prechecks.py"),
             Path(PC.MASKED), ROWS_R1, ROWS_C2, OUT / "TRUTHS_P10A.csv", OUT / "DESIGN_P10A.json", OUT / "SUPPORT_P10A.csv"]
    rec = dict(stage="P10a", frozen=time.strftime("%Y-%m-%dT%H:%M:%S"), files={str(f): sha(f) for f in files},
               seeds=dict(range="47_830_000-47_839_999", build=[BASE_BUILD, BASE_BUILD + N_BUILD - 1],
                          verif=[BASE_VERIF, BASE_VERIF + N_VERIF - 1], timing=[BASE_TIMING, BASE_TIMING + 99]),
               tolerances=TOL, primary=PRIMARY, lambda_spline=LAM)
    jdump(rec, OUT / "FREEZE_P10A.json")
    print(json.dumps(rec, indent=1))


def safe_out(path, must_not_exist=False):
    p = path.resolve()
    repo_results = (Path.cwd() / "results").resolve()
    if p == repo_results or repo_results in p.parents:
        raise SystemExit("--out must be outside results/")
    if must_not_exist and p.exists():
        raise SystemExit(f"{p} exists: choose a new directory")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "design", "timing", "freeze", "run"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--only", type=int, nargs="*")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(0 if selftest()["ok"] else 1)
    if a.cmd == "design":
        out = safe_out(a.out or Path("/tmp/p10a_design"))
        out.mkdir(parents=True, exist_ok=True)
        D = Design()
        man = design_manifest(D)
        man["noise_diagnostics"] = noise_diagnostics(D)
        truth_table(D).to_csv(out / "TRUTHS_P10A.csv", index=False)
        jdump(json.loads(json.dumps(man, default=float)), out / "DESIGN_P10A.json")
        print(json.dumps(man, indent=1, default=float))
    elif a.cmd == "timing":
        out = safe_out(a.out or Path(f"/tmp/p10a_timing_{os.getpid()}"), must_not_exist=True)
        sec = run(out, timing=True, only=[2])
        print(f"timing: truth j=2, E0 + E1-E4 with 50+50 replicates each (seeds {BASE_TIMING}-{BASE_TIMING + 99}, j=2): {sec:.1f} s")
    elif a.cmd == "freeze":
        freeze()
    elif a.cmd == "run":
        if a.dry:
            if a.out is None:
                raise SystemExit("--dry needs --out outside results/")
            run(safe_out(a.out), dry=True, only=a.only)
        else:
            run(OUT)


if __name__ == "__main__":
    main()
