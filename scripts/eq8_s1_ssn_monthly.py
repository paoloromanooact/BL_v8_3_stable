#!/usr/bin/env python3
"""Equation (8), step S1: note sections 3, 6 and 10.1 (eq. 5, 15-17) with the note's own activity proxy, the monthly
hemispheric sunspot number: T = s(t) sqrt(SSN), its Savitzky-Golay derivative, chi = tau Tdot conditional on declared
tau, and the quadrature of T with the polar dipole (HMI 60-75 deg band; MWO composite H1 for 1992-2010).
Post hoc and descriptive, no simulation, no seed. SSN: declared exception authorised by Gianluca on 21 Dec 2026.

Rules: docs/PROTOCOL_EQ8_S1_SSN_MONTHLY.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the freeze receipt (requires reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO)
  run                            the single run
  dryrun --out DIR               synthetic polar series (HMI and composite) with the observed SSN (predictor side);
                                 new directory outside results/; the observed polar files are read as bytes only
"""

import argparse
import calendar
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_c_test5 as C  # noqa: E402
import eq8_h1_h7_reversal_quadrature as Q  # noqa: E402
import eq8_h2_cumulative_source as H2  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_S1_SSN_MONTHLY.md")
OUT = Path("results/EQ8_SSN/S1_MONTHLY")
RECEIPT_NAME, RUN_NAME = "FREEZE_S1.json", "RUN_RECEIPT_S1.json"
GATE = Path("reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO")
MWO = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots")
SILSO_DIR = MWO / "data/external/SILSO_HEMI"
MONTHLY, DAILY = SILSO_DIR / "SN_m_hem_V2.0.csv", SILSO_DIR / "SN_d_hem_V2.0.csv"
MINIMA = MWO / "results/sindy/external_checks/S34_minima/MINIMI_SILSO.csv"
COMPOSITE = MWO / "results/calibration/HEMISPHERIC_SERIES_BY_CR.csv"
COMPOSITE_COLS = ["cr", "a_N_1e22Mx", "a_N_source", "a_S_1e22Mx", "a_S_source"]
COMPOSITE_OK = {"composite", "interpolated"}
CODEX_CSV = Path("reviews/REVISIONE_MUTUA_EQ8_20261221/SILSO_MENSILE/SILSO_MENSILE_T_TDOT.csv")
CHANNELS = ("tot", "N", "S")
FIRST, LAST = (1992, 1), (2026, 9)
WINDOW, HALF = 7, 3
DAYS_PER_MONTH = 365.2425 / 12
SG0 = savgol_coeffs(WINDOW, 2, deriv=0, use="dot")
SG1 = savgol_coeffs(WINDOW, 2, deriv=1, delta=DAYS_PER_MONTH, use="dot")
W13 = np.r_[0.5, np.ones(11), 0.5] / 12.0          # SILSO 13-month tapered running mean
HEMI_SEARCH = 24                                    # months around the global minimum
TAUS_YR = (0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
PHASE_HALF = 12                                     # months: "minimum" / "maximum" phase half-width
RHO_T_MIN = 1.0                                     # rho_tau only where s * T_SG7 >= 1 sqrt(SSN)
EDGE_M, MULTI_SEP_M = 6, 12
P_MAG_YR = 22.0
Q_TOL_YR = P_MAG_YR / 8                             # 2.75 yr = 45 deg
LAGS_M = np.arange(-120, 121)
MIN_PAIRS = 100
MAX_GAP_CR = 3
H1_PERIOD = (pd.Timestamp("1992-01-01"), pd.Timestamp("2010-05-01"))
HMI_JD0, HMI_P = C.CR_EPOCH_JD, C.CR_SYNODIC        # centre of map k: JD0 + P (k + 0.5)
MWO_JD0, MWO_P = 2398167.329, 27.2753               # centre of CR k: JD0 + P (k - 0.5)


def sha(path):
    return H2.sha(path)


def month_index(y, m):
    return 12 * y + m - 1


def month_label(i):
    return f"{i // 12:04d}-{i % 12 + 1:02d}"


def month_centre(i):
    y, m = i // 12, i % 12 + 1
    start = pd.Timestamp(year=y, month=m, day=1)
    return start + pd.Timedelta(days=calendar.monthrange(y, m)[1] / 2)


def dec_year(ts):
    start = pd.Timestamp(year=ts.year, month=1, day=1)
    return float(ts.year + (ts - start) / (pd.Timestamp(year=ts.year + 1, month=1, day=1) - start))


def jd_to_ts(jd):
    return pd.Timestamp("1970-01-01") + pd.Timedelta(days=float(jd) - 2440587.5)


def cr_centre(k, conv):
    jd = HMI_JD0 + HMI_P * (k + 0.5) if conv == "hmi" else MWO_JD0 + MWO_P * (k - 0.5)
    return jd_to_ts(jd)


def frac_cr_year(x, conv):
    """Decimal year of a fractional CR index (centre convention of the source)."""
    if not Q.finite(x):
        return None
    return dec_year(cr_centre(x, conv))


GRID_M = np.arange(month_index(*FIRST), month_index(*LAST) + 1)
YEARS_M = np.array([dec_year(month_centre(i)) for i in GRID_M])


# ----------------------------------------------------------------------------- SILSO

def check_silso_sha():
    sums = dict((n, d) for d, n in (line.split() for line in (SILSO_DIR / "SHA256.txt").read_text().splitlines()))
    for p in (MONTHLY, DAILY):
        if sums.get(p.name) != sha(p):
            raise SystemExit(f"S1 refused: {p.name} differs from SHA256.txt")


def read_monthly():
    rows = []
    for line in MONTHLY.read_text().splitlines():
        r = [v.strip() for v in line.split(";")]
        i = month_index(int(r[0]), int(r[1]))
        if GRID_M[0] <= i <= GRID_M[-1]:
            rows.append(dict(i=i, tot=float(r[3]), N=float(r[4]), S=float(r[5]), definitive=int(r[-1])))
    df = pd.DataFrame(rows).set_index("i")
    if list(df.index) != list(GRID_M):
        raise SystemExit("S1 refused: monthly SILSO months are not consecutive 1992-01..2026-09")
    return df


def read_daily():
    rows = []
    for line in DAILY.read_text().splitlines():
        r = [v.strip() for v in line.split(";")]
        rows.append(dict(date=pd.Timestamp(year=int(r[0]), month=int(r[1]), day=int(r[2])), tot=float(r[4]),
                         N=float(r[5]), S=float(r[6])))
    return pd.DataFrame(rows)


def read_minima():
    m = pd.read_csv(MINIMA)
    return {int(r.cycle): month_index(int(r.year), int(r.month)) for r in m.itertuples()}


def sg_complete(values, coeffs):
    out = np.full(len(values), np.nan)
    for k in range(HALF, len(values) - HALF):
        w = values[k - HALF:k + HALF + 1]
        if np.isfinite(w).all():
            out[k] = coeffs @ w
    return out


def smooth13(values):
    out = np.full(len(values), np.nan)
    for k in range(6, len(values) - 6):
        w = values[k - 6:k + 7]
        if np.isfinite(w).all():
            out[k] = W13 @ w
    return out


def cycle_of(months, minima):
    starts = sorted(minima.items(), key=lambda kv: kv[1])
    out = np.zeros(len(months), int)
    for j, i in enumerate(months):
        out[j] = max(c for c, s in starts if s <= i)
    return out


def hemispheric_minima(ssn, minima):
    """First month of minimum of the 13-month SILSO mean within +-24 months of each global minimum inside the data;
    global minima outside the data are kept."""
    s13 = smooth13(ssn)
    out = {}
    for c, i0 in minima.items():
        sel = (GRID_M >= i0 - HEMI_SEARCH) & (GRID_M <= i0 + HEMI_SEARCH)
        if sel.sum() == 2 * HEMI_SEARCH + 1 and np.isfinite(s13[sel]).all():
            out[c] = int(GRID_M[sel][int(np.argmin(s13[sel]))])
        else:
            out[c] = i0
    return out


def build_series(mon, minima_by_channel, include_provisional=False):
    """Monthly T and Tdot per channel (protocol section 1). minima_by_channel: channel -> {cycle: month index}."""
    out = {}
    for ch in CHANNELS:
        ssn = mon[ch].to_numpy(float)
        ok = (ssn >= 0) & ((mon.definitive.to_numpy() == 1) | include_provisional)
        cyc = cycle_of(GRID_M, minima_by_channel[ch])
        s = np.where(cyc % 2 == 0, 1.0, -1.0)
        root = np.where(ok, np.sqrt(np.where(ssn >= 0, ssn, 0.0)), np.nan)
        traw = s * root
        cross = np.zeros(len(GRID_M), bool)
        cross[HALF:-HALF] = cyc[:-2 * HALF] != cyc[2 * HALF:]
        t_all, d_all = sg_complete(traw, SG0), sg_complete(traw, SG1)
        t_sg, d_sg = np.where(cross, np.nan, t_all), np.where(cross, np.nan, d_all)
        t_after, d_after = s * sg_complete(root, SG0), s * sg_complete(root, SG1)
        out[ch] = pd.DataFrame(dict(month=[month_label(i) for i in GRID_M], year=YEARS_M, cycle=cyc, sign=s,
                                    ssn=np.where(ssn >= 0, ssn, np.nan), definitive=mon.definitive.to_numpy(),
                                    T_raw=traw, crosses_minimum=cross, T_SG7=t_sg, Tdot_SG7_per_day=d_sg,
                                    Tdot_SG7_per_year=d_sg * 365.25, T_after=t_after, Tdot_after_per_day=d_after,
                                    T_SG7_codexrule=t_all, Tdot_SG7_codexrule=d_all,
                                    root13=smooth13(root), ssn13=smooth13(np.where(ok, ssn, np.nan))), index=GRID_M)
    return out


def silso_checks(mon, daily, minima, hemi):
    d = daily[(daily.date >= pd.Timestamp("1992-01-01")) & (daily.date <= pd.Timestamp("2026-09-30"))]
    ndays = (pd.Timestamp("2026-09-30") - pd.Timestamp("1992-01-01")).days + 1
    out = dict(months=int(len(mon)), provisional=[month_label(i) for i in mon.index[mon.definitive == 0]],
               max_abs_N_plus_S_minus_tot=float((mon.N + mon.S - mon.tot).abs().max()),
               daily_rows=int(len(d)), calendar_days=int(ndays), duplicate_days=int(d.date.duplicated().sum()))
    d = d.assign(i=[month_index(t.year, t.month) for t in d.date])
    for ch in CHANNELS:
        miss = d[ch] < 0
        mean = d[~miss].groupby("i")[ch].mean().reindex(mon.index)
        out[f"{ch}_missing_days"] = int(miss.sum())
        out[f"{ch}_max_abs_monthly_minus_daily_mean"] = float((mon[ch] - mean).abs().max())
        out[f"{ch}_months_zero"] = int((mon[ch] == 0).sum())
    out["global_minima"] = {str(c): month_label(i) for c, i in minima.items()}
    out["hemispheric_minima"] = {ch: {str(c): month_label(i) for c, i in m.items()} for ch, m in hemi.items()}
    return out


def codex_comparison(series):
    """Compare with Codex's delivery under Codex's rules (provisional included, windows at minima defined)."""
    if not CODEX_CSV.is_file():
        return dict(status="file di Codex assente")
    cx = pd.read_csv(CODEX_CSV)
    cx["ch"] = cx.emisfero.map({"totale": "tot", "N": "N", "S": "S"})
    out = {}
    for ch in CHANNELS:
        a = cx[cx.ch == ch].set_index("mese")
        b = series[ch].set_index("month")
        j = a.index.intersection(b.index)

        def mx(u, v):
            x = (a.loc[j, u].astype(float) - b.loc[j, v].astype(float)).abs()
            return float(x.max()) if x.notna().any() else None
        flag_a = a.loc[j, "finestra_attraversa_minimo"].map({True: True, False: False, "True": True, "False": False})
        flag_b = b.loc[j, "crosses_minimum"]
        both = flag_a.notna()
        out[ch] = dict(months=int(len(j)), max_abs_T_raw=mx("T_con_segno", "T_raw_codexrule"),
                       max_abs_T_SG7=mx("T_SG7", "T_SG7_codexrule"),
                       max_abs_Tdot=mx("Tdot_SG7_al_giorno", "Tdot_SG7_codexrule"),
                       crossing_flags_equal=bool((flag_a[both] == flag_b[both]).all()),
                       cycles_equal=bool((a.loc[j, "ciclo"].to_numpy() == b.loc[j, "cycle"].to_numpy()).all()))
    return out


# ----------------------------------------------------------------------------- phases and chi

def phases(ser, minima):
    """Phase label per month for one channel (protocol section 2), from the 13-month mean of sqrt(SSN)."""
    lab = np.array(["n.d."] * len(GRID_M), dtype=object)
    info = {}
    r13 = ser.root13.to_numpy()
    cyc = ser.cycle.to_numpy()
    for c in sorted(set(cyc)):
        sel = np.flatnonzero(cyc == c)
        v = r13[sel]
        if not np.isfinite(v).any():
            continue
        jmax = sel[int(np.nanargmax(v))]
        lo_def, hi_def = sel[np.isfinite(v)][[0, -1]]
        edge = jmax < lo_def + EDGE_M or jmax > hi_def - EDGE_M
        i_max = GRID_M[jmax]
        i_min0, i_min1 = minima.get(c), minima.get(c + 1)
        for j in sel:
            i = GRID_M[j]
            near_min = any(m is not None and abs(i - m) <= PHASE_HALF for m in (i_min0, i_min1))
            if near_min:
                lab[j] = "minimo"
            elif abs(i - i_max) <= PHASE_HALF:
                lab[j] = "massimo"
            else:
                lab[j] = "salita" if i < i_max else "declino"
        info[int(c)] = dict(max_month=month_label(i_max), max_at_edge=bool(edge),
                            complete=bool(sel[0] > 0 and sel[-1] < len(GRID_M) - 1 and not edge))
    return lab, info


def phase_table(series, minima_by_channel):
    rows, info = [], {}
    for ch in CHANNELS:
        ser = series[ch]
        lab, inf = phases(ser, minima_by_channel[ch])
        info[ch] = inf
        T, D = ser.T_SG7.to_numpy(), ser.Tdot_SG7_per_day.to_numpy()
        rho_ok = ser.sign.to_numpy() * T >= RHO_T_MIN
        for c in sorted(set(ser.cycle)):
            for ph in ("minimo", "salita", "massimo", "declino"):
                sel = (ser.cycle.to_numpy() == c) & (lab == ph) & np.isfinite(T) & np.isfinite(D)
                base = dict(channel=ch, cycle=int(c), phase=ph, n_months=int(sel.sum()),
                            cycle_complete=inf.get(int(c), {}).get("complete"),
                            median_abs_T=float(np.median(np.abs(T[sel]))) if sel.any() else None,
                            median_abs_Tdot_per_year=float(np.median(np.abs(D[sel]) * 365.25)) if sel.any() else None)
                selr = sel & rho_ok
                base["n_rho_excluded"] = int((sel & ~rho_ok).sum())
                for tau in TAUS_YR:
                    chi = tau * 365.25 * D[sel]
                    rho = (tau * 365.25 * D[selr] / T[selr]) ** 2
                    rows.append(dict(base, tau_yr=tau,
                                     median_abs_chi=float(np.median(np.abs(chi))) if sel.any() else None,
                                     median_rho=float(np.median(rho)) if selr.any() else None,
                                     frac_rho_ge_1=float(np.mean(rho >= 1)) if selr.any() else None))
        ser["phase"] = lab
    return pd.DataFrame(rows), info


# ----------------------------------------------------------------------------- polar series

def read_composite():
    d = pd.read_csv(COMPOSITE, usecols=COMPOSITE_COLS)
    rows = []
    for h in "NS":
        src = d[f"a_{h}_source"]
        ok = src.isin(COMPOSITE_OK) & d[f"a_{h}_1e22Mx"].notna()
        rows += [dict(cr=int(k), hemisphere=h, D_g=float(v), source=s)
                 for k, v, s in zip(d.cr[ok], d[f"a_{h}_1e22Mx"][ok], src[ok])]
    return pd.DataFrame(rows)


def smooth_cr(df, width):
    """Centred mean over `width` CR (minimum valid as H1/H7) per hemisphere and total (N + S)/2, on the full grid."""
    grid = np.arange(int(df.cr.min()), int(df.cr.max()) + 1)
    raw = {h: df[df.hemisphere == h].set_index("cr").D_g.reindex(grid) for h in "NS"}
    out = {h: raw[h].rolling(width, center=True, min_periods=Q.SMOOTH[width]).mean() for h in "NS"}
    out["tot"] = (0.5 * (raw["N"] + raw["S"])).rolling(width, center=True, min_periods=Q.SMOOTH[width]).mean()
    return out


def restrict(sm, conv, lo_ts, hi_ts):
    """Keep CR with centre in [lo_ts, hi_ts)."""
    out = {}
    for h, s in sm.items():
        keep = np.array([lo_ts <= cr_centre(k, conv) < hi_ts for k in s.index])
        out[h] = s.where(keep)
    return out


def cycle_windows_cr(sm, conv, minima, data_end_ts):
    """Cycle c: CR with centre in [minimum c, minimum c+1), truncated to the coverage of the smoothed series; the last
    covered cycle is closed by the end of the data."""
    idx = sm["N"].index
    valid = [k for k in idx if any(np.isfinite(sm[h].get(k, np.nan)) for h in ("N", "S", "tot"))]
    if not valid:
        return {}
    first, last = min(valid), max(valid)
    starts = sorted(minima.items(), key=lambda kv: kv[1])
    wins = {}
    for j, (c, i0) in enumerate(starts):
        lo_ts = pd.Timestamp(year=i0 // 12, month=i0 % 12 + 1, day=1)
        hi_ts = (pd.Timestamp(year=starts[j + 1][1] // 12, month=starts[j + 1][1] % 12 + 1, day=1)
                 if j + 1 < len(starts) else data_end_ts)
        ks = [k for k in idx if lo_ts <= cr_centre(k, conv) < hi_ts and first <= k <= last]
        if not ks:
            continue
        wins[c] = (min(ks), max(ks), max(ks) == last)
    return wins


def monthly_from_cr(s, conv):
    """Linear interpolation of a CR series to month centres between consecutive defined CR (gap <= 3 CR)."""
    v = s.dropna()
    k = v.index.to_numpy()
    tk = np.array([dec_year(cr_centre(x, conv)) for x in k])
    y = v.to_numpy()
    out = np.full(len(GRID_M), np.nan)
    for j, t in enumerate(YEARS_M):
        p = np.searchsorted(tk, t, side="right")
        if 0 < p < len(tk) and k[p] - k[p - 1] <= MAX_GAP_CR:
            out[j] = y[p - 1] + (y[p] - y[p - 1]) * (t - tk[p - 1]) / (tk[p] - tk[p - 1])
        elif p > 0 and tk[p - 1] == t:
            out[j] = y[p - 1]
    return out


def t_max_months(amp, cyc_months):
    """First maximum of `amp` (unsigned) over the given month positions; edge and multiple-maxima flags."""
    v = amp[cyc_months]
    okm = cyc_months[np.isfinite(v)]
    if len(okm) == 0:
        return dict(t_max=None, t_max_month=None, t_max_edge=None, t_max_multiple=None)
    vals = amp[okm]
    jm = okm[int(np.argmax(vals))]
    edge = jm < max(cyc_months[0], okm[0]) + EDGE_M or jm > min(cyc_months[-1], okm[-1]) - EDGE_M
    loc = [okm[i] for i in range(1, len(okm) - 1) if vals[i] >= vals[i - 1] and vals[i] >= vals[i + 1]]
    multiple = any(abs(j - jm) >= MULTI_SEP_M and amp[j] >= Q.MULTI_PEAK * amp[jm] for j in loc)
    return dict(t_max=float(YEARS_M[jm]), t_max_month=month_label(GRID_M[jm]), t_max_edge=bool(edge),
                t_max_multiple=bool(multiple))


def lagged_months(tt, d):
    rows = []
    for L in LAGS_M:
        y = np.full(len(tt), np.nan)
        if L >= 0:
            y[:len(tt) - L] = d[L:]
        else:
            y[-L:] = d[:len(tt) + L]
        ok = np.isfinite(tt) & np.isfinite(y)
        n = int(ok.sum())
        if n < MIN_PAIRS or np.std(tt[ok]) == 0 or np.std(y[ok]) == 0:
            rows.append(dict(L=int(L), r=None, n=n))
        else:
            rows.append(dict(L=int(L), r=float(np.corrcoef(tt[ok], y[ok])[0, 1]), n=n))
    valid = [r for r in rows if r["r"] is not None]
    best = max(valid, key=lambda r: r["r"]) if valid else None
    r0 = next((r["r"] for r in rows if r["L"] == 0), None)
    if best is not None:
        best = dict(best, L_valid_min=min(r["L"] for r in valid), L_valid_max=max(r["L"] for r in valid))
    return best, r0, rows


def reading(dq, edge):
    if not Q.finite(dq) or edge is None:
        return "n.d."
    if edge:
        return "n.d. (massimo di T al bordo)"
    return "approssimativamente in quadratura" if abs(dq) <= Q_TOL_YR else "non in quadratura secondo la regola fissata"


def quadrature(source, variant, sm, conv, period, series, minima_t, minima_polar, persist, tmax_from="root13",
               t_signed="T_SG7"):
    """Reversals per cycle window (H1/H7 rule), Delta_q against the activity maximum, lagged correlation."""
    lo_ts, hi_ts = period
    smr = restrict(sm, conv, lo_ts, hi_ts)
    wins = cycle_windows_cr(smr, conv, minima_polar, hi_ts)
    in_period = np.array([lo_ts <= month_centre(i) < hi_ts for i in GRID_M])
    rows, rev_rows, lag_rows = [], [], []
    for ch in CHANNELS:
        ser = series[ch]
        cyc_t = cycle_of(GRID_M, minima_t[ch])
        amp = {"root13": ser.root13, "ssn13": ser.ssn13, "sg7": ser.T_SG7.abs()}[tmax_from].to_numpy().copy()
        amp[~in_period] = np.nan
        tt = ser[t_signed].to_numpy().copy()
        tt[~in_period] = np.nan
        dm = monthly_from_cr(smr[ch], conv)
        best, r0, lr = lagged_months(tt, dm)
        lag_rows += [dict(source=source, variant=variant, channel=ch, **r) for r in lr]
        L = best["L"] if best else None
        base = dict(source=source, variant=variant, channel=ch, L_star=L,
                    L_star_at_grid_edge=None if L is None else abs(L) == int(LAGS_M.max()),
                    L_valid_min=best["L_valid_min"] if best else None, L_valid_max=best["L_valid_max"] if best else None,
                    L_star_at_effective_edge=None if L is None else L in (best["L_valid_min"], best["L_valid_max"]),
                    r_star=best["r"] if best else None, n_pairs=best["n"] if best else None, r0=r0,
                    phase_corr_deg=None if L is None else 360.0 * L / (12 * P_MAG_YR))
        for c, (lo, hi, data_end) in wins.items():
            x = (1.0 if c % 2 == 0 else -1.0) * smr[ch]
            r = Q.reversal(x, lo, hi, persist, data_end)
            t_r = frac_cr_year(r.get("t_r"), conv)
            rev_rows.append(dict(source=source, variant=variant, channel=ch, cycle=int(c), window_lo=lo, window_hi=hi,
                                 window_closed_by_data_end=bool(data_end), status=r["status"], k_r=r.get("k_r"),
                                 k_before=r.get("k_before"), t_r_cr=r.get("t_r"), t_r_year=t_r,
                                 n_crossings=len(Q.crossings(x, lo, hi))))
            months_c = np.flatnonzero((cyc_t == c) & in_period)
            m = t_max_months(amp, months_c) if len(months_c) else dict(t_max=None, t_max_month=None,
                                                                       t_max_edge=None, t_max_multiple=None)
            dq = (t_r - m["t_max"]) if Q.finite(t_r) and Q.finite(m["t_max"]) else None
            rows.append(dict(base, cycle=int(c), reversal_status=r["status"], t_r_year=t_r, **m, dq_yr=dq,
                             dq_deg=None if dq is None else 360.0 * dq / P_MAG_YR, reading=reading(dq, m["t_max_edge"])))
    return rows, rev_rows, lag_rows


# ----------------------------------------------------------------------------- analysis

def analysis(hmi_df, comp_df, mon, daily, minima):
    hemi = {ch: (hemispheric_minima(mon[ch].to_numpy(float), minima) if ch != "tot" else dict(minima))
            for ch in CHANNELS}
    tot_check = hemispheric_minima(mon["tot"].to_numpy(float), minima)
    glob = {ch: minima for ch in CHANNELS}
    series = build_series(mon, glob)
    series_hemi = build_series(mon, hemi)
    series_prov = build_series(mon, glob, include_provisional=True)
    for ch in CHANNELS:
        series[ch]["T_raw_codexrule"] = series_prov[ch]["T_raw"]
        series[ch]["T_SG7_codexrule"] = series_prov[ch]["T_SG7_codexrule"]
        series[ch]["Tdot_SG7_codexrule"] = series_prov[ch]["Tdot_SG7_codexrule"]
        out = (~series[ch].crosses_minimum) & series[ch].T_SG7.notna()
        diff = (series[ch].T_SG7 - series[ch].T_after)[out].abs().max()
        if not (np.isnan(diff) or diff < 1e-9):
            raise SystemExit(f"S1: signed and sign-after smoothing differ outside the minima windows ({ch}: {diff})")
    ptab, pinfo = phase_table(series, glob)
    hmi_end = pd.Timestamp("2026-10-01")
    sm_h = {w: smooth_cr(hmi_df, w) for w in (13, 7)}
    sm_c = {w: smooth_cr(comp_df, w) for w in (13, 7)}
    hmi_period = (pd.Timestamp("2010-05-01"), hmi_end)
    full = (pd.Timestamp("1992-01-01"), pd.Timestamp("2026-10-01"))
    variants = [  # name, minima for T, persist, width, tmax, T column, series set, composite period
        ("primary", glob, 13, 13, "root13", "T_SG7", series, H1_PERIOD),
        ("hemispheric_minima", hemi, 13, 13, "root13", "T_SG7", series_hemi, H1_PERIOD),
        ("tmax_SG7", glob, 13, 13, "sg7", "T_SG7", series, H1_PERIOD),
        ("tmax_SSN13", glob, 13, 13, "ssn13", "T_SG7", series, H1_PERIOD),
        ("P7", glob, 7, 13, "root13", "T_SG7", series, H1_PERIOD),
        ("P26", glob, 26, 13, "root13", "T_SG7", series, H1_PERIOD),
        ("w7", glob, 13, 7, "root13", "T_SG7", series, H1_PERIOD),
        ("sign_after_smoothing", glob, 13, 13, "root13", "T_after", series, H1_PERIOD),
        ("provisional_included", glob, 13, 13, "root13", "T_SG7", series_prov, H1_PERIOD),
        ("composite_1992_2026", glob, 13, 13, "root13", "T_SG7", series, full),
    ]
    q_rows, r_rows, l_rows = [], [], []
    for name, mins, P, w, tm, tcol, ser, cper in variants:
        for source, sm, conv, per in (("HMI", sm_h[w], "hmi", hmi_period), ("H1", sm_c[w], "mwo", cper)):
            if name == "composite_1992_2026" and source == "HMI":
                continue
            q, r, lg = quadrature(source, name, sm, conv, per, ser, mins, minima, P, tm, tcol)
            q_rows += q
            r_rows += r
            l_rows += lg
    overlap = {}
    per = (pd.Timestamp("2010-05-01"), hmi_end)
    for ch in CHANNELS:
        a = monthly_from_cr(restrict(sm_h[13], "hmi", *per)[ch], "hmi")
        b = monthly_from_cr(restrict(sm_c[13], "mwo", *per)[ch], "mwo")
        ok = np.isfinite(a) & np.isfinite(b)
        overlap[ch] = dict(n=int(ok.sum()), r=float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 2 else None)
    q = pd.DataFrame(q_rows)
    ser_rows = []
    for ch in CHANNELS:
        s = series[ch].copy()
        s.insert(0, "channel", ch)
        for tau in TAUS_YR:
            s[f"chi_tau_{tau:g}yr"] = tau * 365.25 * s.Tdot_SG7_per_day
        s["T_SG7_hemispheric_minima"] = series_hemi[ch].T_SG7
        s["Tdot_SG7_hemispheric_minima_per_day"] = series_hemi[ch].Tdot_SG7_per_day
        s["T_SG7_provisional_included"] = series_prov[ch].T_SG7
        s["Tdot_SG7_provisional_included_per_day"] = series_prov[ch].Tdot_SG7_per_day
        ser_rows.append(s)
    ser_out = pd.concat(ser_rows, ignore_index=True)
    stability = {}
    prim = q[q.variant == "primary"].set_index(["source", "channel", "cycle"]).reading
    for name in q.variant.unique():
        other = q[q.variant == name].set_index(["source", "channel", "cycle"]).reading
        j = prim.index.intersection(other.index)
        stability[name] = dict(compared=int(len(j)), reading_changed=int((prim[j] != other[j]).sum()))
    summary = dict(
        silso_checks=silso_checks(mon, daily, minima, hemi),
        total_13month_minimum_equals_global={str(c): tot_check[c] == minima[c] for c in minima},
        codex_comparison=codex_comparison(series),
        phase_info=pinfo,
        quadrature_primary=q[q.variant == "primary"].to_dict("records"),
        reading_stability_vs_primary=stability,
        hmi_vs_composite_2010_2026=overlap,
        tau_note=("τ indeterminato: χ = τṪ e ρ_τ = (τṪ/T)² solo per τ dichiarati (anni) " + str(list(TAUS_YR))),
        note=("post hoc, descrittivo; SSN per eccezione dichiarata (Gianluca, 21/12); nessuna inferenza, nessun "
              "intervallo, nessuna simulazione; SIGNED non usato"))
    return ser_out, ptab, pd.DataFrame(r_rows), q, pd.DataFrame(l_rows), summary


# ----------------------------------------------------------------------------- run

def provenance():
    check_silso_sha()
    H2.provenance()


def synthetic_polar(rng):
    """Dry run: 22-year sinusoidal dipoles lagging the observed cycle by a quarter, plus noise; observed polar files
    are not used."""
    rows, crows = [], []
    t0 = 2008.9                                          # cycle-24 minimum: x = s_c D crosses zero a quarter later
    for h, off in (("N", -0.4), ("S", 0.4)):
        for k in Q.GRID:
            t = dec_year(cr_centre(k, "hmi"))
            rows.append(dict(cr=int(k), hemisphere=h, D_g=float(-0.5 * np.cos(2 * np.pi * (t - t0 - off) / 22)
                                                            + rng.normal(0, 0.08))))
        for k in range(1516, 2313):
            t = dec_year(cr_centre(k, "mwo"))
            crows.append(dict(cr=int(k), hemisphere=h, D_g=float(-1.5 * np.cos(2 * np.pi * (t - t0 - off) / 22)
                                                                 + rng.normal(0, 0.2)), source="composite"))
    return pd.DataFrame(rows), pd.DataFrame(crows)


def write_json(path, obj):
    path.write_text(json.dumps(Q.clean(obj), indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def claim_run(out):
    if (out / RUN_NAME).exists():
        raise SystemExit("S1 refused: a run was already completed")
    try:
        with (out / "RUN_STARTED").open("x") as f:
            f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("S1 refused: an interrupted attempt exists (RUN_STARTED without run receipt)") from None


def run(dry_out=None):
    if dry_out is None:
        verify_receipt()
        claim_run(OUT)
        hmi, comp, out_dir = pd.read_csv(H2.MOMENTS), read_composite(), OUT
    else:
        provenance()
        sha(H2.MOMENTS), sha(COMPOSITE)
        out_dir = Path(dry_out)
        if out_dir.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("S1 dry run must write outside results/")
        out_dir.mkdir(parents=True, exist_ok=False)
        hmi, comp = synthetic_polar(np.random.default_rng(90_440_000))
    ser, ptab, rev, q, lags, summary = analysis(hmi, comp, read_monthly(), read_daily(), read_minima())
    if dry_out is not None:
        summary["dry_run"] = ("PROVA A SECCO: dipoli HMI e composito sintetici; SSN osservata (lato predittore); i file "
                              "polari osservati letti solo come byte")
        for df in (rev, q, lags):
            df["synthetic_dry_run"] = True
    names = {"S1_SERIES.csv": ser, "S1_PHASES.csv": ptab, "S1_REVERSALS.csv": rev, "S1_QUADRATURE.csv": q,
             "S1_LAGGED.csv": lags}
    for n, df in names.items():
        df.to_csv(out_dir / n, index=False)
    write_json(out_dir / "S1_SUMMARY.json", summary)
    if dry_out is None:
        products = list(names) + ["S1_SUMMARY.json"]
        H2.publish_exclusive(OUT / RUN_NAME, json.dumps(dict(
            freeze_receipt_sha256=sha(OUT / RECEIPT_NAME), products={p: sha(OUT / p) for p in products}), indent=2) + "\n")
    pd.set_option("display.width", 250)
    print(q[q.variant == "primary"][["source", "channel", "cycle", "reversal_status", "t_r_year", "t_max_month",
                                     "t_max_edge", "t_max_multiple", "dq_yr", "dq_deg", "reading", "L_star",
                                     "r_star"]].to_string(index=False))


# ----------------------------------------------------------------------------- freeze

def inputs(protocol=PROTOCOL):
    paths = (protocol, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_h1_h7_reversal_quadrature.py"),
             Path("scripts/eq8_h2_cumulative_source.py"), H2.C_SCRIPT, H2.MOMENTS, H2.C_FREEZE, H2.C_RUN, MONTHLY, DAILY,
             SILSO_DIR / "SHA256.txt", MINIMA, COMPOSITE, CODEX_CSV)
    return {str(p): sha(p) for p in paths}


def freeze(approval, out=OUT, protocol=PROTOCOL):
    if not GATE.is_file():
        raise SystemExit(f"S1 freeze refused: {GATE} missing (C long not closed)")
    if not approval.strip() or not protocol.is_file():
        raise SystemExit("S1 freeze requires the final protocol and the written approval")
    provenance()
    receipt = dict(stage="EQ8_S1_SSN_MONTHLY", approval=approval, sha256=inputs(protocol))
    out.mkdir(parents=True, exist_ok=True)
    H2.publish_exclusive(out / RECEIPT_NAME, json.dumps(receipt, indent=2) + "\n")


def verify_receipt(out=OUT, protocol=PROTOCOL):
    if not (out / RECEIPT_NAME).is_file():
        raise SystemExit("S1 refused: no freeze receipt")
    r = json.loads((out / RECEIPT_NAME).read_text())
    if r.get("stage") != "EQ8_S1_SSN_MONTHLY" or not r.get("approval", "").strip() or r.get("sha256") != inputs(protocol):
        raise SystemExit("S1 refused: receipt or fingerprints differ")
    provenance()


# ----------------------------------------------------------------------------- selftest

def selftest():
    global PROTOCOL, GATE
    # SG on an exact quadratic: smoothing reproduces it, derivative is exact (per day)
    t = np.arange(20, dtype=float) * DAYS_PER_MONTH
    q = 3 + 0.01 * t - 2e-5 * t ** 2
    assert np.allclose(sg_complete(q, SG0)[HALF:-HALF], q[HALF:-HALF])
    assert np.allclose(sg_complete(q, SG1)[HALF:-HALF], (0.01 - 4e-5 * t)[HALF:-HALF])
    assert np.isnan(sg_complete(np.r_[q[:5], np.nan, q[6:]], SG0)[5])
    assert np.isclose(W13.sum(), 1.0)
    # synthetic monthly SILSO: two cycles with a minimum at a known month; hemispheric minimum shifted by 5 months
    n = len(GRID_M)
    ph = 2 * np.pi * (GRID_M - month_index(2008, 12)) / 132.0
    base = np.maximum(0.0, 100 * np.sin(np.mod(ph, 2 * np.pi) / 2) ** 2)
    mins = {22: month_index(1986, 9), 23: month_index(1996, 8), 24: month_index(2008, 12), 25: month_index(2019, 12)}
    shifted = np.roll(base, 5)
    mon = pd.DataFrame(dict(tot=base + shifted, N=base, S=shifted, definitive=np.r_[np.ones(n - 3), np.zeros(3)]
                            .astype(int)), index=GRID_M)
    hm = hemispheric_minima(shifted, {24: month_index(2008, 12)})
    assert abs(hm[24] - (month_index(2008, 12) + 5)) <= 1, hm
    ser = build_series(mon, {ch: mins for ch in CHANNELS})
    s = ser["N"]
    assert s.crosses_minimum.sum() == 18, s.crosses_minimum.sum()
    out = (~s.crosses_minimum) & s.T_SG7.notna()
    assert np.allclose(s.T_SG7[out], s.T_after[out]) and np.allclose(s.Tdot_SG7_per_day[out], s.Tdot_after_per_day[out])
    assert s.T_SG7[s.crosses_minimum].isna().all()
    assert np.isnan(s.T_raw.to_numpy()[-1])                       # provisional excluded
    assert np.isfinite(build_series(mon, {ch: mins for ch in CHANNELS}, True)["N"].T_raw.to_numpy()[-1])
    assert (s.sign[s.cycle == 24] == 1).all() and (s.sign[s.cycle == 25] == -1).all()
    # t_max: edge and multiple maxima
    amp = np.zeros(n)
    amp[100], amp[130] = 10, 9.5
    m = t_max_months(amp, np.arange(80, 160))
    assert m["t_max_month"] == month_label(GRID_M[100]) and m["t_max_multiple"] and not m["t_max_edge"]
    assert t_max_months(amp, np.arange(98, 160))["t_max_edge"]
    # CR -> date conversions in the two conventions
    assert abs(dec_year(cr_centre(2096, "hmi")) - 2010.39) < 0.05
    assert abs(dec_year(cr_centre(2096, "mwo")) - 2010.343) < 0.01
    # fully synthetic quadrature: D lags signed T by a quarter of 22 yr -> Delta_q ~ 0, L* ~ 66, reading in quadrature
    rng = np.random.default_rng(1)
    hmi, comp = synthetic_polar(rng)
    yrs = YEARS_M
    cyc = cycle_of(GRID_M, mins)
    sgn = np.where(cyc % 2 == 0, 1.0, -1.0)
    ssn = 150 * np.sin(np.pi * np.clip((yrs - 2008.9) % 11 / 11, 0, 1)) ** 2
    # synthetic SSN aligned with t0 = 2008.9 and an 11-yr cycle: minima at 1997.9, 2008.9, 2019.9
    mins_syn = {22: month_index(1986, 12), 23: month_index(1997, 12), 24: month_index(2008, 12), 25: month_index(2019, 12)}
    mon2 = pd.DataFrame(dict(tot=2 * ssn, N=ssn, S=ssn, definitive=np.ones(n, int)), index=GRID_M)
    ser2 = build_series(mon2, {ch: mins_syn for ch in CHANNELS})
    sm = smooth_cr(hmi, 13)
    rows, revs, lags = quadrature("HMI", "selftest", sm, "hmi", (pd.Timestamp("2010-05-01"), pd.Timestamp("2026-10-01")),
                                  ser2, {ch: mins_syn for ch in CHANNELS}, mins_syn, 13)
    r24 = [r for r in rows if r["channel"] == "tot" and r["cycle"] == 24][0]
    assert r24["reading"] == "approssimativamente in quadratura", r24
    assert abs(r24["dq_yr"]) < 1.0, r24
    assert 50 <= r24["L_star"] <= 80, r24
    del sgn
    # JSON without non-finite values
    with tempfile.TemporaryDirectory() as d:
        write_json(Path(d) / "x.json", dict(a=float("nan"), b=np.float64(2.0), c=[np.inf]))
        assert json.loads((Path(d) / "x.json").read_text()) == dict(a=None, b=2.0, c=[None])
    # receipts: absent, exclusive, altered input, interrupted attempt and completed run refused; gate required
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        prot = d / "PROTOCOL.md"
        prot.write_text("x\n")
        saved_gate = GATE
        GATE = d / "C_LUNGO_CHIUSO"
        assert Q.refused(lambda: freeze("ok", d / "o", prot))            # gate missing
        GATE.write_text("chiuso\n")
        assert Q.refused(lambda: verify_receipt(d / "o", prot))          # no receipt
        freeze("ok", d / "o", prot)
        assert Q.refused(lambda: freeze("ok", d / "o", prot))            # exclusive
        verify_receipt(d / "o", prot)
        prot.write_text("y\n")
        assert Q.refused(lambda: verify_receipt(d / "o", prot))          # altered input
        (d / "o" / "RUN_STARTED").write_text("t\n")
        assert Q.refused(lambda: claim_run(d / "o"))                     # interrupted attempt
        (d / "o" / RUN_NAME).write_text("{}\n")
        assert Q.refused(lambda: claim_run(d / "o"))                     # completed run
        GATE = saved_gate
    print("S1 selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    f = sub.add_parser("freeze")
    f.add_argument("--approval", required=True)
    sub.add_parser("run")
    d = sub.add_parser("dryrun")
    d.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "freeze":
        freeze(a.approval)
    elif a.cmd == "run":
        run()
    else:
        run(dry_out=a.out)


if __name__ == "__main__":
    main()
