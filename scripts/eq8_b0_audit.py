#!/usr/bin/env python3
"""Equation (8), programme step P2 (B0): audit of the long-baseline sample for tau (docs/PROGRAMMA_EQ8_NOTA_20261215.md
section 16), WITHOUT reading the efficiency: no tilt, no polarity value, no e_i is used.

Inputs:
  - Mount Wilson magnetic tilt catalogue 1974-2012 (results/MWO_TILT_CATALOGUE_RELEASE, all and isolated tables):
    only day, latitude, DPD area, flux, separation and the AVAILABILITY of the polarity columns are read;
  - DPD group rows (gDPD 1974-2016): day, group number, corrected whole-spot area, latitude (geometric coverage);
  - daily hemispheric sunspot areas (as H6 areas): T = sqrt(A / 100) and Tdot from SG(7) per CR (no SSN).
Outputs (results/EQ8_B0_AUDIT/): coverage by cycle x hemisphere, measured fraction against DPD by activity and area,
DPD pre/post 1988, leverage of Tdot^2 at fixed T (block-equivalent counts), comparison with HMI R1 and ARISE predictors.
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_h6_areas as H  # noqa: E402  (frozen H6-areas code: area series, CR of day)

OUT = Path("results/EQ8_B0_AUDIT")
CAT = Path("results/MWO_TILT_CATALOGUE_RELEASE")
DPD = Path("/storage/shared/gianluca/SHARP_BL/external_DPD_20261118")
READ_COLS = ["noaa", "day_utc", "cycle", "hemisphere", "dpd_lat_deg", "dpd_carrington_lon_deg", "dpd_area_msh", "flux_window_mx",
             "separation_deg", "leading_polarity_sign", "hale_expected_sign"]
BLOCK = 12
CR_FIRST = 1590                              # before 1974 (CR ~1610) for the SG support


def area_predictors():
    """T and Tdot per CR x hemisphere from the frozen H6 code with an earlier first CR (audit only)."""
    H.CR_FIRST, H.GRID = CR_FIRST, (CR_FIRST, 2190)
    frame, _, last = H.area_series()
    return frame[["cr", "hemisphere", "T", "Tdot_per_day", "status"]], last


def catalogue(kind):
    c = pd.read_csv(CAT / f"MWO_TILT_CATALOGUE_{kind}_1974_2012.csv", usecols=READ_COLS, dtype={"noaa": str})
    c["date"] = pd.to_datetime(c.day_utc)
    c["cr"] = H.cr_of_day(c.date)
    c["h_available"] = c.leading_polarity_sign.notna() & c.hale_expected_sign.notna()   # availability only
    return c.drop(columns=["leading_polarity_sign", "hale_expected_sign"])


def dpd_groups():
    rows = []
    for f in sorted(DPD.glob("gDPD*.txt")):
        for line in f.read_text(errors="replace").splitlines():
            if not line.startswith("g "):
                continue
            p = line.split()
            rows.append(dict(date=f"{p[1]}-{p[2]}-{p[3]}", noaa=p[7], area=float(p[11]), lat=float(p[12])))
    d = pd.DataFrame(rows)
    d["date"] = pd.to_datetime(d.date)
    d = d[(d.area >= 1) & (d.lat.abs() <= 45)]
    d["hemisphere"] = np.where(d.lat >= 0, "N", "S")
    d["cr"] = H.cr_of_day(d.date)
    # one entry per group: day of maximum area (as a group-level count, not a measurement)
    g = d.sort_values("area").drop_duplicates("noaa", keep="last")
    return d, g


def leverage(rows, label, weight=None):
    """Share of the residual of Tdot^2 after cycle x hemisphere intercepts, T and T^2 (weighted least squares with the
    level's weights, Codex R1), by blocks of 12 CR; rows may be regions (own predictors) or cells."""
    c = rows.dropna(subset=["T", "Tdot_per_day"]).copy()
    if len(c) < 20:
        return dict(label=label, n=len(c))
    w = np.ones(len(c)) if weight is None else c[weight].to_numpy(float)
    w = w / w.mean()
    sw = np.sqrt(w)
    groups = [((c.cycle == k) & (c.hemisphere == h)).to_numpy(float) for k in sorted(c.cycle.unique()) for h in "NS"]
    X = np.column_stack(groups + [c["T"], c["T"] ** 2])
    X = X[:, np.abs(X).sum(0) > 0]
    y = c.Tdot_per_day.to_numpy() ** 2
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    r = y - X @ beta
    share = pd.Series(w * r ** 2).groupby(((c.cr - c.cr.min()) // BLOCK).to_numpy()).sum()
    share = share / share.sum()
    ybar = np.average(y, weights=w)
    frac = float(np.average(r ** 2, weights=w) / np.average((y - ybar) ** 2, weights=w))
    return dict(label=label, n=len(c), n_cr=int(c.cr.nunique()), cycles=sorted(map(int, c.cycle.unique())),
                block_equivalent=float(1 / (share @ share)), top_block_share=float(share.max()),
                residual_fraction_of_rate2_variance=frac)


def recurrences(c):
    """Possible recurrences with a new number: a region with another region in the previous CR, same hemisphere,
    |dlat| <= 5 deg and |dL| <= 15 deg (Carrington longitude of the DPD group). Metadata only."""
    prev = c[["cr", "hemisphere", "dpd_lat_deg", "dpd_carrington_lon_deg"]].assign(cr=lambda d: d.cr + 1)
    m = c.reset_index().merge(prev, on=["cr", "hemisphere"], suffixes=("", "_p"))
    dl = np.abs((m.dpd_carrington_lon_deg - m.dpd_carrington_lon_deg_p + 180) % 360 - 180)
    hit = m[(np.abs(m.dpd_lat_deg - m.dpd_lat_deg_p) <= 5) & (dl <= 15)]["index"].unique()
    return dict(regions=len(c), possible_recurrences=int(len(hit)), fraction=float(len(hit) / len(c)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pred, last = area_predictors()
    res = dict(area_series_last_cr=int(last))
    cov, cells_all = [], {}
    for kind in ("ALL", "ISOLATED"):
        c = catalogue(kind)
        res[f"duplicated_noaa_{kind}"] = int(c.noaa.duplicated().sum())
        m = c.merge(pred, on=["cr", "hemisphere"], how="left")
        for (cy, h), g in m.groupby(["cycle", "hemisphere"]):
            per_cr = g.groupby("cr").size()
            cov.append(dict(table=kind, cycle=int(cy), hemisphere=h, regions=len(g), h_available=int(g.h_available.sum()),
                            with_predictors=int(g[["T", "Tdot_per_day"]].notna().all(axis=1).sum()),
                            cr_with_regions=int(len(per_cr)), cr_with_3plus=int((per_cr >= 3).sum()),
                            first=str(g.date.min().date()), last=str(g.date.max().date())))
        cells = m.groupby(["cr", "hemisphere"]).agg(cycle=("cycle", lambda s: s.mode().iloc[0]), n=("noaa", "size"),
                                                    T=("T", "first"), Tdot_per_day=("Tdot_per_day", "first")).reset_index()
        cells_all[kind] = cells
        res[f"leverage_{kind}_R1_regions"] = leverage(m, f"MWO {kind}, regions, flux weights", "flux_window_mx")
        res[f"leverage_{kind}_C2_cells_3plus"] = leverage(cells[cells.n >= 3], f"MWO {kind}, cells >= 3 regions")
        res[f"recurrences_{kind}"] = recurrences(c)
    pd.DataFrame(cov).to_csv(OUT / "COVERAGE_BY_CYCLE_HEMISPHERE.csv", index=False)

    # selection: measured fraction of DPD groups by activity level (T quartile) and by area class; DPD before/after 1988
    d, g = dpd_groups()
    c = catalogue("ALL")
    g["measured"] = g.noaa.isin(set(c.noaa))
    g = g[g.date <= pd.Timestamp("2012-12-31")].merge(pred, on=["cr", "hemisphere"], how="left")
    g["T_quartile"] = pd.qcut(g["T"], 4, labels=["Q1", "Q2", "Q3", "Q4"])
    g["area_class"] = pd.cut(g.area, [0, 10, 50, 200, 1e9], labels=["<10", "10-50", "50-200", ">=200"], right=False)
    sel = []
    for key in ("T_quartile", "area_class"):
        for lev, gg in g.groupby(key, observed=True):
            sel.append(dict(by=key, level=str(lev), dpd_groups=len(gg), measured=int(gg.measured.sum()),
                            fraction=float(gg.measured.mean())))
    for per, gg in (("1974-1987", g[g.date.dt.year < 1988]), ("1988-2012", g[g.date.dt.year >= 1988])):
        sel.append(dict(by="period", level=per, dpd_groups=len(gg), measured=int(gg.measured.sum()),
                        fraction=float(gg.measured.mean()), median_dpd_area=float(gg.area.median())))
    pd.DataFrame(sel).to_csv(OUT / "SELECTION.csv", index=False)
    dd = d.assign(year=d.date.dt.year).groupby("year").agg(rows=("noaa", "size"), groups=("noaa", "nunique"),
                                                           median_area=("area", "median"))
    dd.to_csv(OUT / "DPD_BY_YEAR.csv")
    res["dpd_groups_1974_2016"] = int(d.noaa.nunique())
    res["dpd_group_years"] = [int(dd.index.min()), int(dd.index.max())]

    # comparison: HMI R1 and ARISE predictors (no response used)
    r1 = pd.read_csv("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv",
                     usecols=["cr", "hemisphere", "cycle", "weight", "T0", "R7"]).rename(columns={"T0": "T", "R7": "Tdot_per_day"})
    c2 = pd.read_csv("results/EQ8_HMI/R1/OBSERVED/CELLS_DETAIL_C2_sqrt_masked.csv",
                     usecols=["cr", "hemisphere", "cycle", "T0", "R7"]).rename(columns={"T0": "T", "R7": "Tdot_per_day"})
    res["leverage_HMI_R1_regions"] = leverage(r1, "HMI R1 (masked sqrt T_syn), regions, own predictors, flux weights", "weight")
    res["leverage_HMI_C2_cells"] = leverage(c2, "HMI C2 cells, own predictors")
    # geometric (white-light) tilt availability on the matched isolated sample: status only, no tilt value
    wl = pd.read_csv(CAT / "COMPARISONS/WL_TILTS.csv", usecols=["noaa", "day", "hemisphere", "wl_status"], dtype={"noaa": str})
    iso = catalogue("ISOLATED")[["noaa", "cycle"]]
    wl = wl.merge(iso, on="noaa", how="left")
    res["wl_tilt_availability_isolated"] = {f"{int(cy)}{h}": dict(rows=len(g), ok=int((g.wl_status == "ok").sum()))
                                            for (cy, h), g in wl.groupby(["cycle", "hemisphere"])}
    # same long-baseline cells restricted to the HMI-like span of two cycles, for a like-for-like scale
    allc = cells_all["ALL"]
    for cy in ((21, 22), (22, 23)):
        sub = allc[allc.cycle.isin(cy) & (allc.n >= 3)]
        res[f"leverage_MWO_ALL_C2_cycles_{cy[0]}_{cy[1]}"] = leverage(sub, f"MWO ALL cells >= 3, cycles {cy}")
    (OUT / "AUDIT_B0.json").write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
