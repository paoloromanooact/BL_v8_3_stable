"""SFT observed-evolution pilot, draft §4: draw of 18 pairs per cell and development/verification split with the
connected components. PREPARED (Codex, 30 Nov 2026): on the HMI pool it runs only after the freeze of the §4 rules
and of the input manifest (receipt docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json); before that only --selftest
(synthetic) runs.

Steps, reusing the definitions of scripts/sft_observed_pilot.py (draw, split):
1. Eligible pool: the pairs of the T_OBS pool that are geometrically feasible (C >= 25 deg^2 with the margin at their
   own T_OBS interval; reviews/SFT_OBSERVED_TOBS_20261130, --all-cells-geometry), with gap_d = dt(T_OBS) in days.
2. Draw (draw): canonical order by HARPNUM, permutation default_rng(36_200_000) of the whole pool, the first 18 per
   cell (dt 1-3 / 3-4.5 x "un NOAA" / "altro/ignoto"); a cell with fewer than 18 is taken whole and declared; weights
   N/n.
3. Footprints at t0: the Carrington extent of the primary CEA patch from its keys.json only (WCS of the header; the CEA
   grid is a rectangle in longitude and latitude, so the extent of the pixel centres is the footprint), longitude on the
   patch's own branch; time window [T_OBS(primary), T_OBS(control)].
4. Split (split): provisional default_rng(36_200_001) per cell (first floor(n/3) development); edges for the same P1e
   family or for intersecting time windows AND intersecting t0 footprints (longitudes with the 0/360 wrap); each
   connected component goes to the provisional side of its smallest HARPNUM.
5. Products, written before any map of the sample is opened: SAMPLE.csv (IDs, cell, weights, ranks, provisional and
   final side, component), FOOTPRINTS.csv, COMPONENTS.csv, META.json (SHA of the inputs, of this script and of the
   pilot runner, seeds, counts per cell and side, cells taken whole).

    .venv/bin/python scripts/sft_observed_sample.py --selftest
    .venv/bin/python scripts/sft_observed_sample.py --pool <ELIGIBLE_POOL.csv> --out <dir>      (refused before the freeze)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import sft_observed_pilot as P  # noqa: E402  (draw, split, seeds, PER_CELL, FREEZE)
import sft_observed_feasibility as F  # noqa: E402  (header-only pixel centres)


def footprint(k):
    """(lat_lo, lat_hi, lon_lo, lon_hi) of the pixel centres of a CEA patch, longitude on the patch's own branch."""
    la, lo = F.pixel_centres(k, float(k["CRVAL1"]))
    return float(la.min()), float(la.max()), float(lo.min()), float(lo.max())


def boxes_for(sample, keys_p):
    """HARPNUM -> (t0, t1, lat_lo, lat_hi, lon_lo, lon_hi); t in days (TAI) from the T_OBS of primary and control."""
    out = {}
    for r in sample.itertuples():
        fp = footprint(keys_p[r.HARPNUM])
        out[r.HARPNUM] = (r.t0_days, r.t1_days) + fp
    return out


def build(pool, keys_p):
    s = P.draw(pool)
    sp = P.split(s, boxes_for(s, keys_p))
    comps = sp.groupby("component").agg(members=("HARPNUM", lambda x: ";".join(map(str, sorted(x)))), size=("HARPNUM", "size"),
                                        leader=("HARPNUM", "min"), side=("set", "first")).reset_index()
    cells = sp.groupby(["dt_class", "multiplicity"]).agg(n=("HARPNUM", "size"), N=("N_cell", "first"),
                                                         development=("set", lambda x: int((x == "development").sum())),
                                                         verification=("set", lambda x: int((x == "verification").sum()))).reset_index()
    cells["taken_whole"] = cells.n == cells.N
    return sp, comps, cells


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def synth_keys(lat0, lon0, nx=101, ny=51):
    return dict(CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA", CUNIT1="degree", CUNIT2="degree", CRPIX1=(nx + 1) / 2, CRPIX2=(ny + 1) / 2,
                CRVAL1=lon0, CRVAL2=lat0, CDELT1=0.03, CDELT2=0.03, CROTA2=0.0)


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")
    rng = np.random.default_rng(7)
    n = 140
    harps = np.arange(1001, 1001 + n)
    gap = np.r_[rng.uniform(1, 2.99, 30), rng.uniform(3, 4.5, n - 30)]
    noaa = np.r_[np.ones(12), np.zeros(18), rng.choice([0, 1, 2], n - 30)]
    t0 = np.arange(n) * 10.0                                   # far apart in time: no time edge unless set below
    pool = pd.DataFrame(dict(HARPNUM=harps, gap_d=gap, NOAA_NUM=noaa, family_id=np.nan, usflux_ratio=1.0, t0_days=t0, t1_days=t0 + gap))
    lon = (np.arange(n) * 23.0) % 360
    keys_p = {h: synth_keys(10.0, lo) for h, lo in zip(harps, lon)}
    # designed relations among the first pairs of the pool
    pool.loc[pool.HARPNUM == 1002, ["t0_days", "t1_days"]] = [pool.t0_days[0] + 0.5, pool.t0_days[0] + 2.5]   # time overlap with 1001
    keys_p[1002] = synth_keys(10.5, float(lon[0]) + 1.0)                                                       # and space overlap -> edge
    pool.loc[pool.HARPNUM == 1004, ["t0_days", "t1_days"]] = [pool.t0_days[2] + 0.5, pool.t0_days[2] + 2.5]   # time overlap with 1003
    keys_p[1004] = synth_keys(-30.0, float(lon[2]))                                                            # no space overlap -> no edge
    keys_p[1006] = synth_keys(10.0, float(lon[4]) + 0.5)                                                       # space overlap with 1005, no time
    keys_p[1007], keys_p[1008] = synth_keys(10.0, 359.5), synth_keys(10.0, 0.5)                                # wrap 0/360
    pool.loc[pool.HARPNUM == 1008, ["t0_days", "t1_days"]] = [pool.t0_days[6] + 0.2, pool.t0_days[6] + 2.0]
    pool.loc[pool.HARPNUM.isin([1010, 1020]), "family_id"] = 77                                                # same P1e family
    for h in (1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1010, 1020):
        pool.loc[pool.HARPNUM == h, ["gap_d", "NOAA_NUM"]] = [1.5, 1.0]                                         # one small cell, drawn whole
    sp, comps, cells = build(pool, keys_p)
    sp2, _, _ = build(pool.sample(frac=1.0, random_state=3), keys_p)
    ok("draw: same sample and split whatever the input order (canonical HARPNUM order, seeds 36_200_000/001)",
       sp[["HARPNUM", "set", "component"]].equals(sp2[["HARPNUM", "set", "component"]]))
    ok("draw: at most 18 per cell; a cell with fewer than 18 taken whole and declared; weights N/n",
       (cells.n <= P.PER_CELL).all() and bool(cells.loc[cells.n < P.PER_CELL, "taken_whole"].all()) and np.allclose(sp.weight, sp.N_cell / sp.n_cell))
    comp = dict(zip(sp.HARPNUM, sp.component))
    inn = set(sp.HARPNUM)
    rel = lambda a, b: a in inn and b in inn and comp[a] == comp[b]  # noqa: E731
    ok("graph: time AND space overlap -> same component (1001, 1002); time only (1003, 1004) and space only (1005, 1006) -> "
       "no edge; 0/360 wrap with time overlap (1007, 1008) -> edge; same P1e family (1010, 1020) -> same component",
       rel(1001, 1002) and not rel(1003, 1004) and not rel(1005, 1006) and rel(1007, 1008) and rel(1010, 1020),
       f"in sample: {sorted(inn & {1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1010, 1020})}")
    lead = sp.groupby("component").HARPNUM.min()
    prov = dict(zip(sp.HARPNUM, sp.provisional))
    ok("split: every component on the provisional side of its smallest HARPNUM; provisional development = floor(n/3) per cell",
       all(sp.loc[sp.component == c, "set"].eq(prov[lead[c]]).all() for c in lead.index)
       and all((g.provisional == "development").sum() == len(g) // 3 for _, g in sp.groupby(["dt_class", "multiplicity"])))
    kk = synth_keys(10.0, 200.0, nx=101, ny=51)
    fp = footprint(kk)
    la, lo = F.pixel_centres(kk, 200.0)
    ok("footprint from the header only: extent of the pixel centres given by the shared WCS adapter (as the feasibility), "
       "symmetric in longitude around CRVAL1, containing CRVAL2",
       fp == (float(la.min()), float(la.max()), float(lo.min()), float(lo.max())) and abs(0.5 * (fp[2] + fp[3]) - 200.0) < 1e-9
       and fp[0] < 10.0 < fp[1], str(fp))
    r = __import__("subprocess").run([sys.executable, __file__, "--pool", "x.csv", "--out", "y"], capture_output=True, text=True)
    ok("HMI pool refused before the freeze of §4 and of the input manifest", r.returncode != 0 and "freeze" in (r.stderr + r.stdout))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--pool")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if not P.FREEZE.exists():
        sys.exit("refused: the §4 rules and the input manifest are not frozen (no freeze receipt); synthetic --selftest only")
    sys.exit("run path to be completed with the freeze receipt checks (manifest of the eligible pool and of the keys.json)")


if __name__ == "__main__":
    sys.exit(main())
