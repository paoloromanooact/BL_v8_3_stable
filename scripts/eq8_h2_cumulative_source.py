#!/usr/bin/env python3
"""Equation (8), step H2: cumulative signed BL source against the subsequent change of the polar moment (note 10.6, 8.4).

Per cycle c and hemisphere h: S(k) = sum_{j=k0..k} s(j), R(k; Delta) = s_c [Dbar(k + Delta) - Dbar(k0 - 1 + Delta)];
final cumulative yield Y = R(k_end)/S(k_end), slope through the origin of R on S, unsigned reference R/F, N - S.
Post hoc and descriptive. Rules: docs/PROTOCOL_EQ8_H2_CUMULATIVE_SOURCE.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the freeze receipt
  run                            the single run
  dryrun --out DIR               synthetic polar moment, new directory outside results/ (the observed moment file is
                                 read as bytes for its fingerprint only)
"""

import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_c_test5 as C  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_H2_CUMULATIVE_SOURCE.md")
OUT = Path("results/EQ8_HMI/H2_CUMULATIVE_SOURCE")
RECEIPT = OUT / "FREEZE_H2.json"
CATALOG = C.CATALOG
COMMON = C.COMMON
MOMENTS = C.OUT / "POLAR_MOMENT_BY_CR.csv"
C_FREEZE = C.RECEIPT
C_RUN = C.OUT / "RUN_RECEIPT_C_TEST5.json"
C_SCRIPT = Path("scripts/eq8_c_test5.py")
LAGS = (13, 26, 7)             # primary, control, descriptive (B0)
LAG_PRIMARY = 13
BLOCK = 26
BLOCK_SENS = (13, 39)
N_BOOT = 2000
SEED = 37_700_000
DBAR_MIN, DBAR_SENS = 5, 7
D_LAST = 2313                  # last CR with Dbar (5/7) in both hemispheres
SIGN = {24: 1.0, 25: -1.0}
SCALE_Y, SCALE_F = 1e33, 1e24  # Y in G per 1e33 Mx cm, Y_F in G per 1e24 Mx
OVERLAP_WINDOW = 7
RATIOS = ("Y", "YF")          # order-invariant: circular block bootstrap
TRAJ = ("b", "R2")             # trajectory statistics: point and leave-block-out range only


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seed_of(cycle, lag, block):
    return SEED + 10_000 * (cycle - 24) + 100 * lag + block


# ----------------------------------------------------------------------------- inputs

def catalog(common_only=False):
    cat = pd.read_csv(CATALOG, usecols=["HARPNUM", "role", "phi_mx", "cr", "hemisphere", "cycle", "valid_bl",
                                        "source_flux_mx_cm", "signed_tilt_source_mx_cm"])
    if cat.HARPNUM.duplicated().any() or not cat.cycle.isin([24, 25]).all() or not (cat.valid_bl == 1).all():
        raise ValueError("catalogue: duplicated HARP, cycle outside 24/25 or non-bipolar row")
    if common_only:
        common = pd.read_csv(COMMON)
        if not (cat.HARPNUM.to_numpy() == common.HARPNUM.to_numpy()).all():
            raise ValueError("catalogue and common sample are not aligned by HARPNUM")
        cat = cat[common.common_integral.to_numpy() & cat.role.isin(["primary", "both"]).to_numpy()]
    return cat


def overlap_end(cat, hemisphere):
    """First CR at which the centred 7-CR sum of Phi of cycle-25 regions exceeds that of cycle 24 (hemisphere h)."""
    ch = cat[cat.hemisphere == hemisphere]
    lo, hi = int(cat.cr.min()) - OVERLAP_WINDOW, int(cat.cr.max()) + OVERLAP_WINDOW
    p = ch.pivot_table(index="cr", columns="cycle", values="phi_mx", aggfunc="sum").reindex(range(lo, hi + 1))
    p = p.reindex(columns=[24, 25]).fillna(0.0)
    r = p.rolling(OVERLAP_WINDOW, center=True).sum()
    hit = r.index[(r[25] > r[24]).to_numpy()]
    return int(hit.min()) if len(hit) else None


def group_series(cat, cycle, hemisphere, column, lag, end_cap=None, start_cap=None):
    """Calendar arrays j = k0..k_end of s(j), phi(j) for one cycle and hemisphere (optional later start, earlier end)."""
    g = cat[(cat.cycle == cycle) & (cat.hemisphere == hemisphere)]
    if g.empty:
        raise ValueError(f"no regions for cycle {cycle} {hemisphere}")
    k0 = int(g.cr.min()) if start_cap is None else max(int(g.cr.min()), start_cap)
    k_end = min(int(g.cr.max()), D_LAST - lag)
    if end_cap is not None:
        k_end = min(k_end, end_cap)
    if k_end < k0:
        raise ValueError(f"empty calendar for cycle {cycle} {hemisphere}")
    j = np.arange(k0, k_end + 1)
    s = g.groupby("cr")[column].sum().reindex(j, fill_value=0.0).to_numpy()
    phi = g.groupby("cr").phi_mx.sum().reindex(j, fill_value=0.0).to_numpy()
    return j, s, phi


def increments(dbar_h, j, cycle, lag):
    """rho(j) = s_c [Dbar(j + lag) - Dbar(j + lag - 1)]: the one-CR increment shifted by lag, on the calendar j."""
    hi = dbar_h.reindex(j + lag).to_numpy()
    lo = dbar_h.reindex(j + lag - 1).to_numpy()
    return SIGN[cycle] * (hi - lo)


# ----------------------------------------------------------------------------- statistics

def ratio(num, den, scale):
    return None if den == 0 else float(num / den * scale)


def stats_from(s, rho, phi):
    """Sums and ratios (order-invariant) and the slope through the origin b with centred R^2 (pairs in their order).
    A net negative source keeps a signed ratio (flagged by S_end); a zero denominator gives None."""
    S, R, F = np.cumsum(s), np.cumsum(rho), np.cumsum(phi)
    out = dict(Y=ratio(R[-1], S[-1], SCALE_Y), YF=ratio(R[-1], F[-1], SCALE_F), b=None, R2=None,
               R_end=float(R[-1]), S_end=float(S[-1]), F_end=float(F[-1]), n=len(s))
    ss = float(np.sum(S * S))
    if ss > 0:
        b = float(np.sum(R * S) / ss)
        ss_tot = float(np.sum((R - R.mean()) ** 2))
        out["b"] = b * SCALE_Y
        out["R2"] = 1 - float(np.sum((R - b * S) ** 2)) / ss_tot if ss_tot > 0 else None
    return out


def stats_gappy(dbar_h, j, s, phi, cycle, lag):
    """Sensitivity with gaps in Dbar: R(k) = s_c [Dbar(k + lag) - Dbar(k0 - 1 + lag)] where both are defined;
    b and R^2 on the defined points; final yields only when the final endpoint is defined."""
    base = dbar_h.get(j[0] - 1 + lag, np.nan)
    R = SIGN[cycle] * (dbar_h.reindex(j + lag).to_numpy() - base)
    S, F = np.cumsum(s), np.cumsum(phi)
    ok = np.isfinite(R)
    out = dict(Y=None, YF=None, b=None, R2=None, n_defined=int(ok.sum()), final_defined=bool(ok[-1]))
    out.update(S_end=float(S[-1]), F_end=float(F[-1]))
    if ok.sum() >= 2 and np.sum(S[ok] ** 2) > 0:
        Rk, Sk = R[ok], S[ok]
        b = float(np.sum(Rk * Sk) / np.sum(Sk * Sk))
        ss_tot = float(np.sum((Rk - Rk.mean()) ** 2))
        out["b"] = b * SCALE_Y
        out["R2"] = 1 - float(np.sum((Rk - b * Sk) ** 2)) / ss_tot if ss_tot > 0 else None
    if ok[-1]:
        out["Y"], out["YF"] = ratio(R[-1], S[-1], SCALE_Y), ratio(R[-1], F[-1], SCALE_F)
        out["R_end"] = float(R[-1])
    return out


def circular_positions(lo, hi, block, n, seed):
    """Circular block bootstrap over the calendar [lo, hi]: uniform starts, blocks of `block` CR wrapped around the
    calendar, concatenated and truncated to the calendar length (every CR equally likely to be drawn)."""
    rng = np.random.default_rng(seed)
    span = hi - lo + 1
    nb = -(-span // block)
    out = []
    for _ in range(n):
        starts = rng.integers(0, span, nb)
        off = (starts[:, None] + np.arange(block)[None, :]) % span
        out.append(lo + off.ravel()[:span])
    return out


def interval(values):
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return [None, None]
    lo, hi = np.percentile(v, [2.5, 97.5])
    return [float(lo), float(hi)]


def finite_count(values):
    return int(sum(1 for x in values if x is not None and np.isfinite(x)))


def pair_stats(series, keep):
    """Statistics of both hemispheres on the calendar positions `keep` (array of CR, any order for ratios; the
    trajectory statistic uses the given order). None for a hemisphere with no position."""
    res = {}
    for h in "NS":
        j, s, rho, phi = series[h]
        idx = keep[(keep >= j[0]) & (keep <= j[-1])] - j[0]
        res[h] = stats_from(s[idx], rho[idx], phi[idx]) if len(idx) else None
    return res


def combined(res):
    """N + S total yield and N - S differences from per-hemisphere statistics."""
    if res["N"] is None or res["S"] is None:
        return None, {}
    tot = ratio(res["N"]["R_end"] + res["S"]["R_end"], res["N"]["S_end"] + res["S"]["S_end"], SCALE_Y)
    diff = {k: (res["N"][k] - res["S"][k]) if res["N"][k] is not None and res["S"][k] is not None else None
            for k in RATIOS + TRAJ}
    return tot, diff


def analyse_cycle(series, cycle, lag, block, n_boot):
    """Point statistics, N + S, N - S; circular-block-bootstrap intervals of the ratios (descriptive, not calibrated);
    range of every statistic when one block of `block` contiguous CR is omitted, order kept."""
    lo = min(series[h][0][0] for h in series)
    hi = max(series[h][0][-1] for h in series)
    cal = np.arange(lo, hi + 1)
    point = pair_stats(series, cal)
    tot, diff = combined(point)
    out = dict(point=point, total_Y=tot, diff_NS=diff, calendar=[int(lo), int(hi)], block=block, seed=None,
               n_boot=0, n_boot_valid=0, nonpositive_source={"N": 0, "S": 0}, ci={}, leave_block_out={},
               k0={h: int(series[h][0][0]) for h in series}, k_end={h: int(series[h][0][-1]) for h in series},
               short_calendar=bool(len(cal) < 2 * block), n_finite={})
    if len(cal) <= block:
        return out                                     # nothing left after omitting one block
    keys = [f"{h}_{k}" for h in "NS" for k in RATIOS] + [f"diff_{k}" for k in RATIOS] + ["tot_Y"]
    draws = {k: [] for k in keys}
    if n_boot and not out["short_calendar"]:            # no resampling on a calendar shorter than two blocks
        out["seed"] = seed_of(cycle, lag, block)
        for p in circular_positions(lo, hi, block, n_boot, out["seed"]):
            res = pair_stats(series, p)
            if res["N"] is None or res["S"] is None:
                continue
            out["n_boot_valid"] += 1
            for h in "NS":
                out["nonpositive_source"][h] += int(res[h]["S_end"] <= 0)
                for k in RATIOS:
                    draws[f"{h}_{k}"].append(res[h][k])
            t, d = combined(res)
            draws["tot_Y"].append(t)
            for k in RATIOS:
                draws[f"diff_{k}"].append(d[k])
        out["n_boot"] = n_boot
        out["ci"] = {k: interval(v) for k, v in draws.items()}
        out["n_finite"] = {k: finite_count(v) for k, v in draws.items()}
    lbo = {k: [] for k in [f"{h}_{k}" for h in "NS" for k in RATIOS + TRAJ] + [f"diff_{k}" for k in RATIOS + TRAJ]
           + ["tot_Y"]}
    for a in range(lo, hi - block + 2):
        res = pair_stats(series, cal[(cal < a) | (cal >= a + block)])
        if res["N"] is None or res["S"] is None:
            continue
        for h in "NS":
            for k in RATIOS + TRAJ:
                lbo[f"{h}_{k}"].append(res[h][k])
        t, d = combined(res)
        lbo["tot_Y"].append(t)
        for k in RATIOS + TRAJ:
            lbo[f"diff_{k}"].append(d[k])
    out["leave_block_out"] = {k: [float(min(x for x in v if x is not None)), float(max(x for x in v if x is not None))]
                              if any(x is not None for x in v) else [None, None] for k, v in lbo.items()}
    return out


def build(cat, dbar, cycle, lag, column="source_flux_mx_cm", end_caps=None, start_caps=None, same_crs=False):
    spans = {}
    for h in "NS":
        j, _, _ = group_series(cat, cycle, h, column, lag, (end_caps or {}).get(h), (start_caps or {}).get(h))
        spans[h] = (int(j[0]), int(j[-1]))
    if same_crs:                                       # both hemispheres on the same CR: [max k0, min k_end]
        a, z = max(v[0] for v in spans.values()), min(v[1] for v in spans.values())
        spans = {h: (a, z) for h in "NS"}
    series = {}
    for h in "NS":
        j, s, phi = group_series(cat, cycle, h, column, lag, spans[h][1], spans[h][0])
        rho = increments(dbar[h], j, cycle, lag)
        if not np.isfinite(rho).all():
            raise ValueError(f"Dbar increments undefined for cycle {cycle} {h} lag {lag}")
        D = dbar[h]
        R_direct = SIGN[cycle] * (D.reindex(j + lag).to_numpy() - D[j[0] - 1 + lag])
        if not np.allclose(np.cumsum(rho), R_direct, rtol=0, atol=1e-9 * max(1.0, np.abs(R_direct).max())):
            raise ValueError("telescoping identity failed")
        series[h] = (j, s, rho, phi)
    return series


# ----------------------------------------------------------------------------- run

def provenance():
    """Catalogue, common sample and C script as fixed in the C freeze receipt; polar moments as the product of the
    frozen C run (the moment file is read as bytes here, also in the dry run)."""
    fixed = json.loads(C_FREEZE.read_text())["sha256"]
    for p in (CATALOG, COMMON, C_SCRIPT):
        if fixed.get(str(p)) != sha(p):
            raise SystemExit(f"H2 refused: {p} differs from the one fixed in the C receipt")
    run_c = json.loads(C_RUN.read_text())
    if run_c.get("freeze_receipt_sha256") != sha(C_FREEZE) or run_c["products"]["POLAR_MOMENT_BY_CR.csv"] != sha(MOMENTS):
        raise SystemExit("H2 refused: POLAR_MOMENT_BY_CR.csv is not the product of the frozen C run")


def synthetic_moments(cat, rng, gain=0.15, lag=LAG_PRIMARY):
    """Dry run: D(k) = random walk + gain x lagged cumulative signed source (per 1e33 Mx cm); observed D not used."""
    grid = np.arange(C.CR_RANGE[0], C.CR_RANGE[1] + 1)
    rows = []
    for h in "NS":
        s = np.zeros(len(grid))
        for c in (24, 25):
            g = cat[(cat.cycle == c) & (cat.hemisphere == h)].groupby("cr").source_flux_mx_cm.sum()
            s += SIGN[c] * g.reindex(grid, fill_value=0.0).to_numpy()
        drive = np.concatenate([np.zeros(lag), np.cumsum(s)[:-lag]]) * gain / SCALE_Y
        d = -0.3 + drive + np.cumsum(rng.normal(0, 0.02, len(grid)))
        d[grid == 2204] = np.nan
        rows += [dict(cr=int(k), hemisphere=h, D_g=float(v)) for k, v in zip(grid, d)]
    return pd.DataFrame(rows)


def table_rows(variant, cycle, lag, res):
    rows = []
    common = dict(variant=variant, cycle=cycle, lag_cr=lag, block_cr=res["block"], seed=res["seed"],
                  n_boot=res["n_boot"], n_boot_valid=res["n_boot_valid"], short_calendar=res["short_calendar"],
                  calendar_lo=res["calendar"][0], calendar_hi=res["calendar"][1])
    for h in "NS":
        pt = res["point"][h]
        row = dict(common, hemisphere=h, k0=res["k0"][h], k_end=res["k_end"][h],
                   nonpositive_source_draws=res["nonpositive_source"][h],
                   **{k: pt.get(k) for k in ("Y", "YF", "b", "R2", "R_end", "S_end", "F_end", "n")})
        for k in RATIOS:
            row[f"{k}_ci_lo"], row[f"{k}_ci_hi"] = res["ci"].get(f"{h}_{k}", [None, None])
            row[f"{k}_n_finite"] = res["n_finite"].get(f"{h}_{k}")
        for k in RATIOS + TRAJ:
            row[f"{k}_lbo_min"], row[f"{k}_lbo_max"] = res["leave_block_out"].get(f"{h}_{k}", [None, None])
        rows.append(row)
    row = dict(common, hemisphere="N-S (rispettivi tratti)" if res["k0"]["N"] != res["k0"]["S"]
               or res["k_end"]["N"] != res["k_end"]["S"] else "N-S", **res["diff_NS"])
    for k in RATIOS:
        row[f"{k}_ci_lo"], row[f"{k}_ci_hi"] = res["ci"].get(f"diff_{k}", [None, None])
        row[f"{k}_n_finite"] = res["n_finite"].get(f"diff_{k}")
    for k in RATIOS + TRAJ:
        row[f"{k}_lbo_min"], row[f"{k}_lbo_max"] = res["leave_block_out"].get(f"diff_{k}", [None, None])
    rows.append(row)
    row = dict(common, hemisphere="N+S (rispettivi tratti)" if row["hemisphere"] != "N-S" else "N+S", Y=res["total_Y"])
    row["Y_ci_lo"], row["Y_ci_hi"] = res["ci"].get("tot_Y", [None, None])
    row["Y_n_finite"] = res["n_finite"].get("tot_Y")
    row["Y_lbo_min"], row["Y_lbo_max"] = res["leave_block_out"].get("tot_Y", [None, None])
    rows.append(row)
    return rows


def analysis(moments, dry=False):
    cat, cat_c = catalog(), catalog(common_only=True)
    db = C.dbar(moments, DBAR_MIN)
    db7 = C.dbar(moments, DBAR_SENS)
    ends = {h: overlap_end(cat, h) for h in "NS"}
    table, runs = [], {}

    def go(variant, cycle, lag, block=BLOCK, **kw):
        c = kw.pop("cat", cat)
        res = analyse_cycle(build(c, db, cycle, lag, **kw), cycle, lag, block, N_BOOT)
        runs[f"{variant}_c{cycle}_lag{lag}_L{block}"] = res
        table.extend(table_rows(variant, cycle, lag, res))

    for cycle in (24, 25):
        for lag in LAGS:
            go("primary", cycle, lag)
            go("same_crs", cycle, lag, same_crs=True)
            go("no_cos_lambda", cycle, lag, column="signed_tilt_source_mx_cm")
            go("common_sample_C", cycle, lag, cat=cat_c)
            starts = {h: int(cat_c[(cat_c.cycle == cycle) & (cat_c.hemisphere == h)].cr.min()) for h in "NS"}
            go("full_catalogue_from_common_start", cycle, lag, start_caps=starts)
        for L in BLOCK_SENS:
            go(f"block_{L}", cycle, LAG_PRIMARY, block=L)
    for lag in LAGS:
        go("cycle24_overlap_end", 24, lag, end_caps=ends)
    gappy = {}
    for cycle in (24, 25):
        for lag in LAGS:
            for h in "NS":
                j, s, phi = group_series(cat, cycle, h, "source_flux_mx_cm", lag)
                g = stats_gappy(db7[h], j, s, phi, cycle, lag)
                gappy[f"c{cycle}_{h}_lag{lag}"] = g
                table.append(dict(variant="dbar_seven_valid", cycle=cycle, hemisphere=h, lag_cr=lag, k0=int(j[0]),
                                  k_end=int(j[-1]), n=g["n_defined"],
                                  **{k: g.get(k) for k in ("Y", "YF", "b", "R2", "R_end", "S_end", "F_end")}))
    cum = []
    for cycle in (24, 25):
        series = build(cat, db, cycle, LAG_PRIMARY)
        for h in "NS":
            j, s, rho, phi = series[h]
            cum += [dict(cycle=cycle, hemisphere=h, k=int(k), S_mx_cm=float(a), F_mx=float(f), R_g=float(r))
                    for k, a, f, r in zip(j, np.cumsum(s), np.cumsum(phi), np.cumsum(rho))]
    p = runs[f"primary_c24_lag{LAG_PRIMARY}_L{BLOCK}"]
    summary = dict(dry_run=dry, overlap_end=ends, dbar_seven_valid=gappy, runs=runs,
                   reading=reading(p, runs[f"same_crs_c24_lag{LAG_PRIMARY}_L{BLOCK}"]),
                   units=dict(Y="G per 1e33 Mx cm", YF="G per 1e24 Mx", b="G per 1e33 Mx cm", R_end="G",
                              S_end="Mx cm", F_end="Mx"),
                   interval="bootstrap a blocchi circolari di calendario, percentili 2,5–97,5: descrittivo, non calibrato; "
                            "limite: l'avvolgimento può accostare in un blocco fasi lontane del ciclo (fine e inizio del "
                            "calendario)")
    return pd.DataFrame(table), summary, pd.DataFrame(cum)


def fmt(x):
    return "n.d." if x is None else f"{x:.4g}"


def diff_text(res, label):
    ci, lb = res["ci"].get("diff_Y", [None, None]), res["leave_block_out"].get("diff_Y", [None, None])
    z = "n.d." if ci[0] is None else ("contiene lo zero" if ci[0] <= 0 <= ci[1] else "non contiene lo zero")
    return (f"post hoc, descrittivo, {label}: Y_N - Y_S = {fmt(res['diff_NS'].get('Y'))} "
            f"[{fmt(ci[0])}; {fmt(ci[1])}] ({z}); omissione [{fmt(lb[0])}; {fmt(lb[1])}]")


def reading(res, same=None):
    out = {}
    for h in "NS":
        pt, ci, lb = res["point"][h], res["ci"].get(f"{h}_Y", [None, None]), res["leave_block_out"].get(f"{h}_Y",
                                                                                                    [None, None])
        z = "n.d." if ci[0] is None else ("contiene lo zero" if ci[0] <= 0 <= ci[1] else "non contiene lo zero")
        out[h] = (f"post hoc, descrittivo: Y_{h} = {fmt(pt['Y'])} G per 1e33 Mx cm (ΔD̄ firmato = {fmt(pt['R_end'])} G, "
                  f"S = {fmt(pt['S_end'])} Mx cm, F = {fmt(pt['F_end'])} Mx); intervallo bootstrap circolare non calibrato "
                  f"[{fmt(ci[0])}; {fmt(ci[1])}] ({z}); omissione di 26 CR contigue [{fmt(lb[0])}; {fmt(lb[1])}]")
    out["N-S"] = diff_text(res, "sui rispettivi tratti")
    out["avvertenza"] = ("intervalli bootstrap a blocchi circolari, descrittivi e non calibrati: l'avvolgimento può accostare "
                         "in un blocco fasi lontane del ciclo (fine e inizio del calendario)")
    if same is not None:
        out["N-S stesse CR"] = diff_text(same, f"sulle stesse CR {same['calendar'][0]}–{same['calendar'][1]}")
    return out


def publish_exclusive(path, text):
    """Write to a temporary file in the same directory, then link it to `path` (fails if `path` exists)."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.link(tmp, path)
    finally:
        os.unlink(tmp)


def run(dry_out=None):
    if dry_out is None:
        verify_receipt()
        if (OUT / "RUN_RECEIPT_H2.json").exists():
            raise SystemExit("H2 refused: a run was already completed")
        try:
            with (OUT / "RUN_STARTED").open("x") as f:
                f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
        except FileExistsError:
            raise SystemExit("H2 refused: an interrupted attempt exists (RUN_STARTED without RUN_RECEIPT_H2.json)") \
                from None
        moments, out_dir = pd.read_csv(MOMENTS), OUT
    else:
        provenance()
        out_dir = Path(dry_out)
        out_dir.mkdir(parents=True, exist_ok=False)
        moments = synthetic_moments(catalog(), np.random.default_rng(12345))
    table, summary, cum = analysis(moments, dry=dry_out is not None)
    if dry_out is not None:
        summary["note"] = ("PROVA A SECCO: momento polare sintetico (passeggiata casuale + resa 0,15); il file del momento "
                           "osservato è letto solo come byte per l'impronta")
        table["synthetic_dry_run"] = True
        cum["synthetic_dry_run"] = True
    table.to_csv(out_dir / "H2_TABLE.csv", index=False)
    cum.to_csv(out_dir / "H2_CUMULATIVE_SERIES.csv", index=False)
    (out_dir / "H2_SUMMARY.json").write_text(json.dumps(summary, indent=2, default=float, ensure_ascii=False) + "\n")
    if dry_out is None:
        products = ["H2_TABLE.csv", "H2_CUMULATIVE_SERIES.csv", "H2_SUMMARY.json"]
        publish_exclusive(OUT / "RUN_RECEIPT_H2.json", json.dumps(dict(
            freeze_receipt_sha256=sha(RECEIPT), products={p: sha(OUT / p) for p in products}), indent=2) + "\n")
    print(json.dumps(summary["reading"], indent=1, ensure_ascii=False))
    print("rows", len(table), "overlap_end", summary["overlap_end"])


# ----------------------------------------------------------------------------- freeze

def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), C_SCRIPT, CATALOG, COMMON, MOMENTS, C_FREEZE,
             C_RUN)
    return {str(p): sha(p) for p in paths}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("H2 freeze requires the final protocol and the written approval")
    provenance()
    receipt = dict(stage="EQ8_H2", approval=approval, seed_base=SEED, sha256=inputs())   # fingerprints before opening
    OUT.mkdir(parents=True, exist_ok=True)
    publish_exclusive(RECEIPT, json.dumps(receipt, indent=2) + "\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("H2 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_H2" or not r.get("approval", "").strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != inputs():
        raise SystemExit("H2 refused: receipt or fingerprints differ")
    provenance()


# ----------------------------------------------------------------------------- selftest

def selftest():
    rng = np.random.default_rng(7)
    # 1. a known yield is recovered by Y and b; the telescoping identity holds; s_c flips the sign
    for cycle in (24, 25):
        grid = np.arange(C.CR_RANGE[0], C.CR_RANGE[1] + 1)
        rows, moms = [], []
        k0, k1 = (2100, 2230) if cycle == 24 else (2225, 2290)
        for h in "NS":
            src = np.where((grid >= k0) & (grid <= k1), rng.gamma(2.0, 2.5e31, len(grid)), 0.0)
            for k, v in zip(grid, src):
                if v > 0:
                    rows.append(dict(HARPNUM=len(rows) + 1, cr=k, hemisphere=h, cycle=cycle, phi_mx=1e22,
                                     source_flux_mx_cm=v, signed_tilt_source_mx_cm=v))
            lagged = np.concatenate([np.zeros(LAG_PRIMARY), src[:-LAG_PRIMARY]])
            d = SIGN[cycle] * np.cumsum(lagged) * 0.2 / SCALE_Y + rng.normal(0, 1e-4, len(grid))
            moms += [dict(cr=k, hemisphere=h, D_g=v) for k, v in zip(grid, d)]
        cat, moments = pd.DataFrame(rows), pd.DataFrame(moms)
        db = C.dbar(moments, DBAR_MIN)
        res = analyse_cycle(build(cat, db, cycle, LAG_PRIMARY), cycle, LAG_PRIMARY, BLOCK, 200)
        for h in "NS":
            assert abs(res["point"][h]["Y"] - 0.2) < 0.02, res["point"][h]
            assert abs(res["point"][h]["b"] - 0.2) < 0.02, res["point"][h]
            assert res["ci"][f"{h}_Y"][0] < 0.2 < res["ci"][f"{h}_Y"][1] + 0.01
            lb = res["leave_block_out"][f"{h}_b"]
            assert lb[0] <= res["point"][h]["b"] <= lb[1]
            assert res["k0"][h] == k0
        assert abs(res["diff_NS"]["Y"]) < 0.03 and res["n_boot_valid"] == 200
        same = build(cat, db, cycle, LAG_PRIMARY, same_crs=True)
        assert same["N"][0][0] == same["S"][0][0] and same["N"][0][-1] == same["S"][0][-1]
        late = build(cat, db, cycle, LAG_PRIMARY, start_caps={"N": k0 + 10, "S": k0 + 10})
        assert late["N"][0][0] == k0 + 10
    # 2. circular blocks: calendar length, every CR (edges included) drawn about equally often
    pos = circular_positions(2096, 2230, BLOCK, 4000, 1)
    assert all(len(p) == 2230 - 2096 + 1 and p.min() >= 2096 and p.max() <= 2230 for p in pos)
    hits = np.array([[np.any(p == c) for c in (2096, 2163, 2230)] for p in pos]).mean(axis=0)
    assert hits.max() - hits.min() < 0.05, hits
    # 3. k_end is capped at 2313 - lag; overlap rule; empty calendar refused
    cat = pd.DataFrame(dict(cr=[2200] * 3 + [2210] * 1 + [2212] * 4 + [2300], hemisphere="S",
                            cycle=[24] * 3 + [24] + [25] * 4 + [25], phi_mx=1.0, source_flux_mx_cm=1.0))
    assert overlap_end(cat, "S") == 2209, overlap_end(cat, "S")
    j, _, _ = group_series(cat, 25, "S", "source_flux_mx_cm", 26)
    assert j[-1] == D_LAST - 26 and j[0] == 2212
    try:
        group_series(cat, 25, "S", "source_flux_mx_cm", 13, end_cap=2205)
        raise AssertionError("empty calendar accepted")
    except ValueError:
        pass
    # 4. gappy sensitivity: equal to the full statistic without gaps; b on defined points when the end is missing
    d = pd.Series(np.linspace(0, 1, 300), index=np.arange(2050, 2350))
    j = np.arange(2100, 2200)
    s, phi = np.full(len(j), 1e31), np.full(len(j), 1e22)
    full = stats_from(s, increments(d, j, 24, 13), phi)
    g = stats_gappy(d, j, s, phi, 24, 13)
    assert abs(full["Y"] - g["Y"]) < 1e-9 and abs(full["b"] - g["b"]) < 1e-9
    d2 = d.copy()
    d2.loc[2150:2155] = np.nan
    assert stats_gappy(d2, j, s, phi, 24, 13)["n_defined"] == len(j) - 6
    d2.loc[2210:2215] = np.nan
    g2 = stats_gappy(d2, j, s, phi, 24, 13)
    assert g2["Y"] is None and g2["b"] is not None and not g2["final_defined"]
    # 5. signed ratio with a net negative source; zero denominator gives None; short calendar: no resampling
    neg = stats_from(np.array([-2.0, 1.0]), np.array([1.0, 1.0]), np.array([1.0, 1.0]))
    assert neg["Y"] < 0 and stats_from(np.array([1.0, -1.0]), np.ones(2), np.ones(2))["Y"] is None
    short = {h: (np.arange(2100, 2140), np.ones(40), np.ones(40), np.ones(40)) for h in "NS"}
    r = analyse_cycle(short, 24, 13, BLOCK, 50)
    assert r["short_calendar"] and r["ci"] == {} and r["n_boot"] == 0
    assert r["leave_block_out"]["N_b"][0] is not None and "R2" in TRAJ    # omissions kept for L < |J| < 2L
    assert "n.d." in reading(r)["N"]
    zero = {h: (np.arange(2100, 2160), np.zeros(60), np.ones(60), np.ones(60)) for h in "NS"}
    rz = analyse_cycle(zero, 24, 13, BLOCK, 100)
    assert rz["n_boot_valid"] == 100 and rz["n_finite"]["N_Y"] == 0 and rz["point"]["N"]["b"] is None
    gz = stats_gappy(d, j, np.zeros(len(j)), phi, 24, 13)
    assert gz["b"] is None and gz["R2"] is None and gz["S_end"] == 0
    # 6. seeds stay inside the registered interval
    assert all(SEED <= seed_of(c, lag, L) <= 37_719_999 for c in (24, 25) for lag in LAGS for L in (13, 26, 39))
    print("H2 self-test passed (synthetic only)")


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
