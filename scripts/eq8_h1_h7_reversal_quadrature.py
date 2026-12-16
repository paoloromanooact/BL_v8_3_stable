#!/usr/bin/env python3
"""Equation (8), steps H1 and H7: hemispheric polar reversal and build-up (test 4, prediction 4) and quadrature of the
signed activity T with the polar dipole (note section 6, eq. 15). Post hoc and descriptive, no simulation, no SSN.

Rules: docs/PROTOCOL_EQ8_H1_H7_REVERSAL_QUADRATURE.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only (including a fully synthetic quadrature case)
  freeze --approval "<text>"     write the freeze receipt
  run                            the single run
  dryrun --out DIR               synthetic polar moments (HMI and WSO) with the observed catalogue and activity
                                 (predictor side, already seen); new directory outside results/; the observed moment
                                 files are read as bytes for their fingerprints only
"""

import argparse
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_c_test5 as C  # noqa: E402
import eq8_h2_cumulative_source as H2  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_H1_H7_REVERSAL_QUADRATURE.md")
OUT = Path("results/EQ8_HMI/H1_H7_REVERSAL")
RECEIPT_NAME, RUN_NAME = "FREEZE_H1_H7.json", "RUN_RECEIPT_H1_H7.json"
MOMENTS = H2.MOMENTS
SMOOTH = {13: 10, 7: 5, 1: 1}          # width: minimum valid maps
W_PRIMARY = 13
PERSIST = (13, 7, 26)
P_PRIMARY = 13
MAX_GAP = 3                             # CR: largest gap across which a zero is interpolated
SIGN = {24: 1.0, 25: -1.0}
CYCLE24_START = 2099                    # first CR with T (SG over 7 CR from 2096)
EDGE = 6                                # CR: maximum "at the edge" / still growing
MULTI_PEAK = 0.9                        # second local maximum >= 90 % of the first, >= 13 CR apart: "multiple"
P_MAG = 294.0                           # nominal magnetic period (22 years) in CR; quarter = 73.5 CR
Q_TOL = P_MAG / 8                       # |t_r - k_max| <= 36.75 CR (within 45 degrees of quadrature)
LAGS = np.arange(-100, 101)
MIN_PAIRS = 100
JD0, SYNODIC = C.CR_EPOCH_JD, C.CR_SYNODIC
GRID = np.arange(C.CR_RANGE[0], C.CR_RANGE[1] + 1)


def sha(path):
    return H2.sha(path)


def finite(x):
    return x is not None and isinstance(x, (int, float, np.floating, np.integer)) and math.isfinite(float(x))


def clean(obj):
    """JSON-safe copy: NaN and infinities become None; numpy scalars become Python numbers."""
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        return float(obj) if math.isfinite(float(obj)) else None
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def cr_to_year(x):
    """Decimal year of fractional CR x (map k centred at k + 0.5)."""
    if not finite(x):
        return None
    t = pd.Timestamp("1970-01-01") + pd.Timedelta(days=JD0 + SYNODIC * (x + 0.5) - 2440587.5)
    start = pd.Timestamp(year=t.year, month=1, day=1)
    return float(t.year + (t - start) / (pd.Timestamp(year=t.year + 1, month=1, day=1) - start))


# ----------------------------------------------------------------------------- series

def smooth(moments, width):
    """Centred mean over `width` CR with at least SMOOTH[width] valid maps, per hemisphere and total (N + S)/2."""
    out = {}
    raw = {h: moments[moments.hemisphere == h].set_index("cr").D_g.reindex(GRID) for h in "NS"}
    for h in "NS":
        out[h] = raw[h].rolling(width, center=True, min_periods=SMOOTH[width]).mean()
    out["tot"] = (0.5 * (raw["N"] + raw["S"])).rolling(width, center=True, min_periods=SMOOTH[width]).mean()
    return out


def activity(method="unmasked"):
    """Variant A: T = SG7(sqrt(max(T_syn, 0))), |Tdot| and signed Tdot per hemisphere and for the total sqrt(T_N + T_S)."""
    a = pd.read_csv(C.MASKED)
    a = a[(a.method == method) & (a.status == "ok")]
    raw = {h: a[a.hemisphere == h].set_index("cr").raw_activity_g.reindex(GRID) for h in "NS"}
    raw["tot"] = raw["N"] + raw["S"]
    out = {}
    for key, s in raw.items():
        t = np.sqrt(s.clip(lower=0).to_numpy())
        d = C.sg(t, 1)
        out[key] = pd.DataFrame(dict(T=C.sg(t, 0), rate=np.abs(d), rate_signed=d), index=GRID)
    return out


def boundaries(cat):
    """Magnetic cycle boundary k* per hemisphere (H2 overlap rule) and for the total (same rule on N + S)."""
    b = {h: H2.overlap_end(cat, h) for h in "NS"}
    b["tot"] = H2.overlap_end(cat.assign(hemisphere="T"), "T")
    return b


def windows(bound, last):
    """Search windows common to N, S and to HMI and WSO: cycle 24 [2099, k_b - 1] (closed by the cycle boundary), cycle 25
    [k_b, last HMI CR] (closed by the end of the common coverage). Values: (lo, hi, hi_is_data_end)."""
    k_b = max(bound["N"], bound["S"])
    return {24: (CYCLE24_START, k_b - 1, False), 25: (k_b, last, True)}


# ----------------------------------------------------------------------------- H1

def crossings(x, lo, hi):
    """Sign changes between consecutive defined values in [lo, hi]: fractional zero (None if the gap > MAX_GAP) and
    the bracketing CRs."""
    v = x.loc[lo:hi].dropna()
    k, y = v.index.to_numpy(), v.to_numpy()
    out = []
    for i in range(1, len(y)):
        if (y[i - 1] <= 0 < y[i]) or (y[i - 1] > 0 >= y[i]):
            gap = int(k[i] - k[i - 1])
            t = float(k[i - 1] + (0 - y[i - 1]) / (y[i] - y[i - 1]) * gap) if gap <= MAX_GAP else None
            out.append(dict(t=t, k_before=int(k[i - 1]), k_after=int(k[i]), up=bool(y[i] > 0)))
    return out


def reversal(x, lo, hi, persist, data_end=False):
    """First persistent negative-to-positive passage of x inside [lo, hi] (protocol section 2).

    Outcomes: 'ok' (or 'ok (zero non interpolato ...)'); 'invertita prima della copertura' (the first `persist` CR of
    the window lie in it and have at least persist - 1 defined values, all positive); 'indeterminata (fine dei dati)'
    (a candidate not refuted up to the end of the data, which cannot complete the persistence); 'nessuna inversione
    confermata entro la chiusura della finestra' (a candidate not refuted up to the end of a window that closes before
    the data end); 'indeterminata (copertura insufficiente)' (fewer than `persist` defined values in the window, or a
    candidate lacking coverage and no later confirmation); 'nessuna inversione con copertura sufficiente'; 'nessun dato'.
    data_end=True declares that hi is the end of the common coverage (not a cycle boundary): a candidate not refuted up
    to hi is then 'indeterminata (fine dei dati)' even if this series continues beyond hi."""
    v = x.loc[lo:hi]
    n_def = int(v.notna().sum())
    if n_def == 0:
        return dict(status="nessun dato", k_r=None, t_r=None)
    if n_def < persist:
        return dict(status="indeterminata (copertura insufficiente)", k_r=None, t_r=None)
    last_data = x.last_valid_index()
    head = v.iloc[:persist]
    if len(head) == persist and head.notna().sum() >= persist - 1 and (head.dropna() > 0).all():
        return dict(status="invertita prima della copertura", k_r=None, t_r=None)
    defined = v.dropna()
    last_in_window = int(defined.index[-1])
    short = None
    for k in defined.index:
        if defined[k] <= 0:
            continue
        prev = defined.loc[:k - 1]
        if prev.empty or prev.iloc[-1] > 0:
            continue
        end = k + persist - 1
        avail = x.loc[k:min(end, hi)]
        if (avail.dropna() <= 0).any():
            continue                                   # refuted inside the window
        if end <= hi and avail.notna().sum() >= persist - 1:
            kp, yp, y = int(prev.index[-1]), float(prev.iloc[-1]), float(defined[k])
            gap = int(k - kp)
            t = kp + (0 - yp) / (y - yp) * gap if gap <= MAX_GAP else None
            return dict(status="ok" if t is not None else "ok (zero non interpolato: lacuna > 3 CR)", k_r=int(k),
                        t_r=None if t is None else float(t), k_before=kp)
        if last_in_window <= int(avail.dropna().index[-1]):          # not refuted up to the last defined value
            if last_in_window >= last_data or data_end:
                return dict(status="indeterminata (fine dei dati)", k_r=None, t_r=None, candidate=int(k))
            if end > hi:
                return dict(status="nessuna inversione confermata entro la chiusura della finestra", k_r=None,
                            t_r=None, candidate=int(k))
        short = short or int(k)                        # lacks coverage; a later candidate may still confirm
    if short is not None:
        return dict(status="indeterminata (copertura insufficiente)", k_r=None, t_r=None, candidate=short)
    return dict(status="nessuna inversione con copertura sufficiente", k_r=None, t_r=None)


def build_up(x, rev, hi):
    """Own-peak build-up: x_max = first maximum of x over [k_r, hi]; t50 = first CR with x >= x_max / 2 (interpolated
    between consecutive defined values; k_r itself if already above). Undetermined when the maximum lies in the last
    EDGE CR of the window (field still growing) or the reversal is not determined."""
    if rev.get("k_r") is None:
        return dict(t50=None, x_max=None, k_max_polar=None, build_status="n.d. (inversione non determinata)")
    v = x.loc[rev["k_r"]:hi].dropna()
    k_max = int(v.idxmax())
    cover = dict(x_max=float(v.max()), k_max_polar=k_max, build_lo=int(v.index[0]), build_hi=int(v.index[-1]))
    if k_max > min(hi, int(v.index[-1])) - EDGE:          # window end or end of the effective coverage
        return dict(cover, t50=None, build_status="indeterminato (campo ancora in crescita)")
    half = 0.5 * float(v.max())
    k, y = v.index.to_numpy(), v.to_numpy()
    i = int(np.flatnonzero(y >= half)[0])
    t50 = float(k[0]) if i == 0 else float(k[i - 1] + (half - y[i - 1]) / (y[i] - y[i - 1]) * (k[i] - k[i - 1]))
    return dict(cover, t50=t50, build_status="ok")


def association(act, res, lo):
    """Means of T, |Tdot| and signed Tdot on the CR valid for both N and S, from the window start to the first of the
    determined reversals; parity and missing data explicit."""
    ends = [res[h]["t_r"] for h in "NS" if finite(res[h].get("t_r"))]
    if not ends:
        return dict(assoc_status="n.d. (nessuna inversione determinata)")
    top = int(np.floor(min(ends)))
    idx = np.arange(lo, top + 1)
    ok = np.ones(len(idx), bool)
    for h in "NS":
        ok &= np.isfinite(act[h]["rate"].reindex(idx).to_numpy()) & np.isfinite(act[h]["T"].reindex(idx).to_numpy())
    idx = idx[ok]
    if len(idx) == 0:
        return dict(assoc_status="n.d. (nessuna CR valida comune)")
    out = dict(assoc_status="ok", assoc_lo=int(idx[0]), assoc_hi=int(idx[-1]), assoc_n=int(len(idx)))
    for h in "NS":
        out[f"mean_abs_rate_{h}"] = float(act[h]["rate"].loc[idx].mean())
        out[f"mean_rate_signed_{h}"] = float(act[h]["rate_signed"].loc[idx].mean())
        out[f"mean_T_{h}"] = float(act[h]["T"].loc[idx].mean())
    a, b = out["mean_abs_rate_N"], out["mean_abs_rate_S"]
    out["faster"] = "pari" if a == b else ("N" if a > b else "S")
    for key, name in (("t_r", "reverses_later"), ("t50", "builds_later")):
        if out["faster"] == "pari" or not (finite(res["N"].get(key)) and finite(res["S"].get(key))):
            out[f"faster_{name}"] = "n.d."
            continue
        d = res["N"][key] - res["S"][key]
        out[f"faster_{name}"] = "pari" if d == 0 else ("sì" if (d > 0) == (out["faster"] == "N") else "no")
    return out


def h1(source, width, persist, sm, wins, act):
    rows, cross, res_all = [], [], {}
    for c, (lo, hi, data_end) in wins.items():
        res = {}
        for h in ("N", "S", "tot"):                      # total (N + S)/2 for the quadrature of H7
            x = SIGN[c] * sm[h]
            r = reversal(x, lo, hi, persist, data_end)
            b = build_up(x, r, hi)
            zc = crossings(x, lo, hi)
            cross += [dict(source=source, w=width, P=persist, cycle=c, hemisphere=h, **z, year=cr_to_year(z["t"]))
                      for z in zc]
            ups = [z for z in zc if z["up"]]
            first = ups[0]["t"] if ups else None           # first upward interval kept; n.d. if not interpolable
            res[h] = dict(r, **b)
            rows.append(dict(source=source, w=width, P=persist, cycle=c, hemisphere=h, window_lo=lo, window_hi=hi,
                             status=r["status"], k_r=r.get("k_r"), k_before=r.get("k_before"), t_r=r.get("t_r"),
                             year_r=cr_to_year(r.get("t_r")), n_crossings=len(zc), first_up_crossing=first,
                             separation_first_to_persistent=(r["t_r"] - first) if finite(r.get("t_r")) and finite(first)
                             else None, t50=b["t50"], year_50=cr_to_year(b["t50"]), build_status=b["build_status"],
                             x_max=b["x_max"], k_max_polar=b.get("k_max_polar"), build_lo=b.get("build_lo"),
                             build_hi=b.get("build_hi"), first_up_k_before=ups[0]["k_before"] if ups else None,
                             first_up_k_after=ups[0]["k_after"] if ups else None,
                             t50_minus_tr=(b["t50"] - r["t_r"]) if finite(b["t50"]) and finite(r.get("t_r")) else None,
                             t50_minus_start=(b["t50"] - lo) if finite(b["t50"]) else None))
        delay = res["N"]["t_r"] - res["S"]["t_r"] if finite(res["N"].get("t_r")) and finite(res["S"].get("t_r")) else None
        d50 = res["N"]["t50"] - res["S"]["t50"] if finite(res["N"]["t50"]) and finite(res["S"]["t50"]) else None
        assoc = association(act, res, lo)
        rows.append(dict(source=source, w=width, P=persist, cycle=c, hemisphere="N-S", window_lo=lo, window_hi=hi,
                         status="ok" if delay is not None else "n.d.", t_r=delay,
                         year_r=None if delay is None else delay * SYNODIC / 365.25, t50=d50,
                         year_50=None if d50 is None else d50 * SYNODIC / 365.25,
                         **{f"assoc_{k}": v for k, v in assoc.items()}))
        res_all[c] = res
    return rows, cross, res_all


# ----------------------------------------------------------------------------- H7

def signed_T(act, bound, key, shift=0):
    t = act[key]["T"]
    return t * np.where(t.index < bound[key] + shift, 1.0, -1.0)


def lagged(tt, d):
    """r(L) = corr(T(k), D(k + L)) on defined pairs (>= MIN_PAIRS); returns all lags and the argmax."""
    rows = []
    for L in LAGS:
        y = d.reindex(tt.index + L).to_numpy()
        ok = np.isfinite(tt.to_numpy()) & np.isfinite(y)
        n = int(ok.sum())
        if n < MIN_PAIRS or np.std(y[ok]) == 0 or np.std(tt.to_numpy()[ok]) == 0:
            rows.append(dict(L=int(L), r=None, n=n))
            continue
        rows.append(dict(L=int(L), r=float(np.corrcoef(tt.to_numpy()[ok], y[ok])[0, 1]), n=n))
    valid = [r for r in rows if r["r"] is not None]
    best = max(valid, key=lambda r: r["r"]) if valid else None
    r0 = next((r["r"] for r in rows if r["L"] == 0), None)
    return best, r0, rows


def t_maxima(t, lo, hi):
    """First maximum of T in [lo, hi]; 'at the edge' if within EDGE CR of the window bounds or of the bounds of the valid
    coverage of T (whichever is stricter); 'multiple' if another local maximum >= 90 % lies >= 13 CR away."""
    v = t.loc[lo:hi].dropna()
    if v.empty:
        return dict(k_max_T=None, k_max_T_edge=None, k_max_T_multiple=None, year_max_T=None)
    k_max = int(v.idxmax())
    edge = k_max < max(lo, int(v.index[0])) + EDGE or k_max > min(hi, int(v.index[-1])) - EDGE
    y = v.to_numpy()
    loc = [int(v.index[i]) for i in range(1, len(y) - 1) if y[i] >= y[i - 1] and y[i] >= y[i + 1]]
    multiple = any(abs(k - k_max) >= 13 and v[k] >= MULTI_PEAK * v[k_max] for k in loc)
    return dict(k_max_T=k_max, k_max_T_edge=bool(edge), k_max_T_multiple=bool(multiple), year_max_T=cr_to_year(k_max))


def quadrature_from_dq(dq, edge):
    if not finite(dq):
        return "n.d."
    if edge:
        return "n.d. (massimo di T al bordo)"
    return "approssimativamente in quadratura" if abs(dq) <= Q_TOL else "non in quadratura secondo la regola fissata"


def h7(variant, sm, act, bound, wins, rev, shift=0):
    """Primary: Delta_q = t_r - k_max(T) per hemisphere and cycle; control: lagged correlation of signed T with D."""
    rows, lag_rows = [], []
    for key in ("N", "S", "tot"):
        best, r0, lr = lagged(signed_T(act, bound, key, shift), sm[key])
        lag_rows += [dict(variant=variant, series=key, **r) for r in lr]
        L = best["L"] if best else None
        edge = L is not None and abs(L) == int(LAGS.max())
        base = dict(variant=variant, series=key, L_star=L, L_star_at_grid_edge=edge,
                    r_star=best["r"] if best else None, n_pairs=best["n"] if best else None, r0=r0,
                    phase_corr_deg=None if L is None else 360.0 * L / P_MAG)
        for c, (lo, hi, _) in wins.items():
            row = dict(base, cycle=c)
            if rev is not None:
                m = t_maxima(act[key]["T"], lo, hi)
                tr = rev[c][key].get("t_r")
                dq = (tr - m["k_max_T"]) if finite(tr) and m["k_max_T"] is not None else None
                row.update(m, t_r=tr, dq_cr=dq, dq_deg=None if dq is None else 360.0 * dq / P_MAG,
                           reading=quadrature_from_dq(dq, m["k_max_T_edge"]))
            rows.append(row)
    return rows, lag_rows


# ----------------------------------------------------------------------------- run

def provenance():
    H2.provenance()
    fixed = json.loads(C.RECEIPT.read_text())["sha256"]
    for p in (C.MASKED, C.WSO):
        if fixed.get(str(p)) != sha(p):
            raise SystemExit(f"H1/H7 refused: {p} differs from the one fixed in the C receipt")


def synthetic(rng):
    """Dry run: 22-year sinusoidal polar moments (minimum at CR 2080) with hemispheric phase offsets plus noise (HMI and
    WSO); the observed moments are not used."""
    rows, wrows = [], []
    for h, off in (("N", -8.0), ("S", 6.0)):
        d = -0.5 * np.cos(2 * np.pi * (GRID - 2080 - off) / P_MAG) + rng.normal(0, 0.08, len(GRID))
        d[GRID == 2204] = np.nan
        rows += [dict(cr=int(k), hemisphere=h, D_g=float(v)) for k, v in zip(GRID, d)]
        wrows += [dict(cr=int(k), hemisphere=h, D_g=float(v + rng.normal(0, 0.1))) for k, v in zip(GRID, d)
                  if np.isfinite(v)]
    return pd.DataFrame(rows), pd.DataFrame(wrows)


def analysis(hmi, wso, act=None, act_m=None, cat=None):
    cat = H2.catalog() if cat is None else cat
    bound = boundaries(cat)
    act = activity("unmasked") if act is None else act
    act_m = activity("source_mask") if act_m is None else act_m
    sm_hmi = {w: smooth(hmi, w) for w in SMOOTH}
    sm_wso = {w: smooth(wso, w) for w in SMOOTH}
    last = int(max(sm_hmi[W_PRIMARY][h].last_valid_index() for h in "NS"))
    wins = windows(bound, last)                          # common to N, S, HMI and WSO
    rev_rows, cross_rows, revs = [], [], {}
    for source, sms in (("HMI", sm_hmi), ("WSO", sm_wso)):
        for width in SMOOTH:
            for persist in PERSIST:
                if width != W_PRIMARY and persist != P_PRIMARY:
                    continue                             # persistence varied only at the primary smoothing
                r, cr, res = h1(source, width, persist, sms[width], wins, act)
                rev_rows += r
                cross_rows += cr
                revs[(source, width, persist)] = res
    q_rows, lag_rows = [], []
    variants = [("primary", sm_hmi[13], act, revs[("HMI", 13, 13)], 0),
                ("D_w7", sm_hmi[7], act, revs[("HMI", 7, 13)], 0),
                ("D_w1", sm_hmi[1], act, revs[("HMI", 1, 13)], 0),
                ("P7", sm_hmi[13], act, revs[("HMI", 13, 7)], 0),
                ("P26", sm_hmi[13], act, revs[("HMI", 13, 26)], 0),
                ("WSO", sm_wso[13], act, revs[("WSO", 13, 13)], 0),
                ("T_source_mask", sm_hmi[13], act_m, revs[("HMI", 13, 13)], 0),
                ("boundary_minus13", sm_hmi[13], act, revs[("HMI", 13, 13)], -13),
                ("boundary_plus13", sm_hmi[13], act, revs[("HMI", 13, 13)], 13)]
    for name, sm, a, rv, shift in variants:
        q, lr = h7(name, sm, a, bound, wins, rv, shift)
        q_rows += q
        lag_rows += lr
    rev, q = pd.DataFrame(rev_rows), pd.DataFrame(q_rows)
    conc = {}
    ns = rev[rev.hemisphere == "N-S"]
    for (src, w, P), g in ns.groupby(["source", "w", "P"]):
        for col in ("assoc_faster_reverses_later", "assoc_faster_builds_later"):
            vals = g[col].dropna().tolist() if col in g else []
            conc[f"{src}_w{w}_P{P}_{col}"] = dict(concordi=vals.count("sì"), discordi=vals.count("no"),
                                                  pari=vals.count("pari"), valutabili=vals.count("sì") + vals.count("no")
                                                  + vals.count("pari"))
    summary = dict(concordance=conc, boundaries=bound, windows={str(k): dict(lo=v[0], hi=v[1], hi_is_data_end=v[2])
                                                                for k, v in wins.items()},
                   recomputed=("ogni variante ricalcola inversioni e t50 con la propria serie (w, P, sorgente); "
                               "la maschera di T e il confine ±13 cambiano solo T e T con segno; P_mag = 294 CR nominale"),
                   h1_primary=rev[(rev.source == "HMI") & (rev.w == W_PRIMARY) & (rev.P == P_PRIMARY)].to_dict("records"),
                   h7_primary=q[q.variant == "primary"].to_dict("records"),
                   note=("post hoc, descrittivo; pochi eventi indipendenti (due cicli per emisfero, il 25 forse "
                         "incompleto): nessuna inferenza, nessun intervallo, nessuna affermazione su quenching o τ"))
    return rev, pd.DataFrame(cross_rows), q, pd.DataFrame(lag_rows), summary


def claim_run(out):
    """Refuse a completed run; distinguish an interrupted attempt; otherwise create the exclusive start marker."""
    if (out / RUN_NAME).exists():
        raise SystemExit("H1/H7 refused: a run was already completed")
    try:
        with (out / "RUN_STARTED").open("x") as f:
            f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("H1/H7 refused: an interrupted attempt exists (RUN_STARTED without run receipt)") from None


def write_json(path, obj):
    path.write_text(json.dumps(clean(obj), indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def run(dry_out=None):
    if dry_out is None:
        verify_receipt()
        claim_run(OUT)
        hmi, wso, out_dir = pd.read_csv(MOMENTS), C.wso_moments(), OUT
    else:
        provenance()
        out_dir = Path(dry_out)
        out_dir.mkdir(parents=True, exist_ok=False)
        hmi, wso = synthetic(np.random.default_rng(12345))
    rev, cross, q, lags, summary = analysis(hmi, wso)
    if dry_out is not None:
        summary["dry_run"] = ("PROVA A SECCO: momenti polari HMI e WSO sintetici; catalogo e attività osservati (lato "
                              "predittore); i file dei momenti osservati sono letti solo come byte per le impronte")
        for df in (rev, cross, q, lags):
            df["synthetic_dry_run"] = True
    names = {"H1_REVERSALS.csv": rev, "H1_ZERO_CROSSINGS.csv": cross, "H7_QUADRATURE.csv": q, "H7_LAGGED.csv": lags}
    for n, df in names.items():
        df.to_csv(out_dir / n, index=False)
    write_json(out_dir / "H1_H7_SUMMARY.json", summary)
    if dry_out is None:
        products = list(names) + ["H1_H7_SUMMARY.json"]
        H2.publish_exclusive(OUT / RUN_NAME, json.dumps(dict(
            freeze_receipt_sha256=sha(OUT / RECEIPT_NAME), products={p: sha(OUT / p) for p in products}), indent=2) + "\n")
    pd.set_option("display.width", 250)
    cols = ["source", "w", "P", "cycle", "hemisphere", "status", "t_r", "year_r", "n_crossings", "t50", "year_50",
            "build_status"]
    print(rev[(rev.w == W_PRIMARY) & (rev.P == P_PRIMARY)][cols].to_string(index=False))
    print(q[q.variant == "primary"][["series", "cycle", "k_max_T", "k_max_T_edge", "k_max_T_multiple", "t_r", "dq_cr",
                                     "reading", "L_star", "r_star", "r0"]].to_string(index=False))


# ----------------------------------------------------------------------------- freeze

def inputs(protocol=PROTOCOL):
    paths = (protocol, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_h2_cumulative_source.py"),
             H2.C_SCRIPT, H2.CATALOG, H2.COMMON, MOMENTS, C.MASKED, C.WSO, H2.C_FREEZE, H2.C_RUN)
    return {str(p): sha(p) for p in paths}


def freeze(approval, out=OUT, protocol=PROTOCOL):
    if not approval.strip() or not protocol.is_file():
        raise SystemExit("H1/H7 freeze requires the final protocol and the written approval")
    provenance()
    receipt = dict(stage="EQ8_H1_H7", approval=approval, sha256=inputs(protocol))   # fingerprints before opening
    out.mkdir(parents=True, exist_ok=True)
    H2.publish_exclusive(out / RECEIPT_NAME, json.dumps(receipt, indent=2) + "\n")


def verify_receipt(out=OUT, protocol=PROTOCOL):
    if not (out / RECEIPT_NAME).is_file():
        raise SystemExit("H1/H7 refused: no freeze receipt")
    r = json.loads((out / RECEIPT_NAME).read_text())
    if r.get("stage") != "EQ8_H1_H7" or not r.get("approval", "").strip() or r.get("sha256") != inputs(protocol):
        raise SystemExit("H1/H7 refused: receipt or fingerprints differ")
    provenance()


# ----------------------------------------------------------------------------- selftest

def refused(fn):
    try:
        fn()
    except (SystemExit, FileExistsError):
        return True
    return False


def selftest():
    k = pd.Index(np.arange(2100, 2200))
    # 1. a known crossing is recovered with interpolation; a short excursion is rejected by the persistence
    x = pd.Series((k.to_numpy() - 2140.25) * 0.01, index=k)
    r = reversal(x, 2100, 2199, 13)
    assert r["status"] == "ok" and r["k_r"] == 2141 and abs(r["t_r"] - 2140.25) < 1e-9, r
    x2 = x.copy()
    x2.loc[2120:2122] = 0.05
    assert reversal(x2, 2100, 2199, 13)["k_r"] == 2141 and len(crossings(x2, 2100, 2199)) == 3
    # 2. special outcomes: before coverage, none with coverage, insufficient data, refuted late candidate, window end
    assert reversal(x + 5, 2100, 2199, 13)["status"] == "invertita prima della copertura"
    one = x - 5
    one.loc[2100] = 1.0                                # a single positive value is not "already reversed"
    assert reversal(one, 2100, 2199, 13)["status"] == "nessuna inversione con copertura sufficiente"
    assert reversal(x - 5, 2100, 2199, 13)["status"] == "nessuna inversione con copertura sufficiente"
    x3 = pd.Series((k.to_numpy() - 2195.5) * 0.01, index=k)
    assert reversal(x3, 2100, 2199, 13)["status"].startswith("indeterminata")
    x5 = x3.copy()
    x5.loc[2198:2199] = -0.1                           # late candidate already refuted inside the data
    assert reversal(x5, 2100, 2199, 13)["status"] == "nessuna inversione con copertura sufficiente"
    assert reversal(x, 2100, 2145, 13)["status"] == "nessuna inversione confermata entro la chiusura della finestra"
    x4 = x.copy()
    x4.loc[2150] = np.nan
    assert reversal(x4, 2100, 2199, 13)["k_r"] == 2141
    xg = x.copy()
    xg.loc[2137:2140] = np.nan                         # gap of 5 CR around the zero: not interpolated
    rg = reversal(xg, 2100, 2199, 13)
    assert rg["k_r"] == 2141 and rg["t_r"] is None and rg["status"].startswith("ok (zero non")
    assert reversal(pd.Series(np.nan, index=k), 2100, 2199, 13)["status"] == "nessun dato"
    tail = pd.Series(np.nan, index=k)
    tail.loc[2100:2180] = -0.5
    tail.loc[2181:2182] = 0.5                          # candidate in the last two available CR, then missing data
    assert reversal(tail, 2100, 2199, 13)["status"] == "indeterminata (fine dei dati)"
    lone = pd.Series(np.nan, index=k)
    lone.loc[2150] = -1.0                              # a single negative value: coverage insufficient
    assert reversal(lone, 2100, 2199, 13)["status"] == "indeterminata (copertura insufficiente)"
    closed = pd.Series((k.to_numpy() - 2190.5) * 0.01, index=k)
    assert reversal(closed, 2100, 2195, 13)["status"] == "nessuna inversione confermata entro la chiusura della finestra"
    assert reversal(x + 5, 2100, 2110, 13)["status"] != "invertita prima della copertura"   # window shorter than P
    assert reversal(closed, 2100, 2195, 13, data_end=True)["status"] == "indeterminata (fine dei dati)"  # coverage end
    gapped = x.copy()
    gapped.loc[2136:2141] = np.nan                     # first upward interval across a gap > 3 CR
    zc = crossings(gapped, 2100, 2199)
    assert zc[0]["up"] and zc[0]["t"] is None
    assert reversal(pd.Series(0.0, index=k), 2100, 2199, 13)["status"] == "nessuna inversione con copertura sufficiente"
    # 3. build-up: linear rise saturating at 1 gives t50 = 2150; still growing gives n.d.; already above at k_r
    y = pd.Series(np.clip((k.to_numpy() - 2140) / 20.0, -1, 1), index=k)
    bb = build_up(y, reversal(y, 2100, 2199, 13), 2199)
    assert abs(bb["t50"] - 2150) < 1e-9 and bb["build_status"] == "ok", bb
    assert build_up(x, r, 2199)["build_status"].startswith("indeterminato")
    early_end = y.copy()
    early_end.loc[2161:] = np.nan                      # coverage ends at the peak, before the window end
    early_end.loc[2141:2160] = np.linspace(0.05, 1.0, 20)
    assert build_up(early_end, reversal(early_end, 2100, 2199, 13), 2199)["build_status"].startswith("indeterminato")
    step = pd.Series(np.where(k.to_numpy() < 2140, -1.0, 1.0), index=k)
    assert build_up(step, reversal(step, 2100, 2199, 13), 2199)["t50"] == 2140
    # 4. fully synthetic quadrature: D = -cos(2 pi (k - k0)/294), signed activity = sin (changes sign each cycle)
    g = pd.Index(np.arange(2000, 2400))
    d = pd.Series(-np.cos(2 * np.pi * (g.to_numpy() - 2080) / P_MAG), index=g)
    tt = pd.Series(np.sin(2 * np.pi * (g.to_numpy() - 2080) / P_MAG), index=g)        # leads D by a quarter
    best, r0, _ = lagged(tt, d)
    assert abs(best["L"] - 73.5) <= 1 and abs(r0) < 0.05 and abs(360 * best["L"] / P_MAG - 90) < 2, (best, r0)
    act_t = pd.Series(np.abs(tt.to_numpy()), index=g)
    m = t_maxima(act_t, 2080, 2226)                    # |T| peaks at 2080 + 73.5
    rv = reversal(d, 2080, 2226, 13)
    dq = rv["t_r"] - m["k_max_T"]
    assert abs(dq) <= 1.5 and quadrature_from_dq(dq, m["k_max_T_edge"]) == "approssimativamente in quadratura", (rv, m)
    assert quadrature_from_dq(60.0, False).startswith("non in quadratura") and quadrature_from_dq(None, False) == "n.d."
    best_c, _, _ = lagged(pd.Series(1.0, index=g), d)  # constant series: no correlation defined
    assert best_c is None
    two = pd.Series(np.concatenate([np.sin(np.linspace(0, np.pi, 50)), np.sin(np.linspace(0, np.pi, 50)) * 0.95]),
                    index=k)
    assert t_maxima(two, 2100, 2199)["k_max_T_multiple"]
    # 5. CR to date; JSON cleaning removes non-finite values
    assert 2010.30 < cr_to_year(2096) < 2010.40 and 2025.4 < cr_to_year(2300) < 2025.7
    assert clean({"a": float("nan"), "b": [np.float64(1.0), np.inf]}) == {"a": None, "b": [1.0, None]}
    # 6. smoothing keeps the minimum number of valid maps
    mm = pd.DataFrame([dict(cr=int(c), hemisphere=h, D_g=1.0) for c in GRID for h in "NS"])
    mm.loc[(mm.cr >= 2150) & (mm.cr <= 2152), "D_g"] = np.nan
    assert np.isfinite(smooth(mm, 13)["N"].loc[2151]) and not np.isfinite(smooth(mm, 7)["N"].loc[2151])
    # 7. receipts: refused without receipt, accepted after freeze, refused after an input changes; run claims
    with tempfile.TemporaryDirectory() as tmp:
        out, proto = Path(tmp) / "out", Path(tmp) / "proto.md"
        proto.write_text("protocol\n")
        assert refused(lambda: verify_receipt(out, proto))
        freeze("test approval", out, proto)
        verify_receipt(out, proto)
        assert refused(lambda: freeze("again", out, proto))           # the receipt is exclusive
        proto.write_text("protocol changed\n")
        assert refused(lambda: verify_receipt(out, proto))
        claim_run(out)
        assert refused(lambda: claim_run(out))                       # interrupted attempt
        (out / RUN_NAME).write_text("{}\n")
        assert refused(lambda: claim_run(out))                       # completed run
    print("H1/H7 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run", "dryrun"))
    parser.add_argument("--approval", default="")
    parser.add_argument("--out", default="", help="dryrun: output directory outside results/")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    elif args.mode == "dryrun":
        if not args.out or Path(args.out).resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dryrun needs --out outside results/")
        run(dry_out=args.out)
    else:
        run()


if __name__ == "__main__":
    main()
