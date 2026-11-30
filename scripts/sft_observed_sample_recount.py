"""Independent recount of the SFT observed-pilot sampling (draft §4; checklist docs/SFT_OBSERVED_FREEZE_CHECKLIST_20261130.md).

Own code; it imports neither scripts/sft_observed_sample.py nor sft_observed_pilot.py nor sft_observed_feasibility.py.
From the eligible pool and the keys.json only it rebuilds:
- the draw: canonical order by HARPNUM, numpy default_rng(36_200_000).permutation of the whole pool, the first 18 per
  cell (dt 1-3 if dt < 3 else 3-4.5, x "un NOAA" if NOAA_NUM = 1 else "altro/ignoto"), weights N/n;
- the footprints at t0: extent of the pixel centres of the primary CEA patch (declared dependency: the WCS of
  python/sharpbl/geometry.lonlat_maps), longitude on the patch's own branch, size NAXIS = 2 CRPIX - 1;
- the edges: same family_id, or overlapping time windows [t0, t1] AND overlapping latitude ranges AND longitude ranges
  overlapping on the circle (own arithmetic on the centres and half-widths); the reason of every edge;
- the components (breadth-first search), the provisional split (ONE default_rng(36_200_001).permutation over the whole
  drawn sample in HARPNUM order; in each cell the first floor(n/3) by that rank go to development), the final side
  (side of the smallest HARPNUM of the component) and the assignment probability floor(n/3)/n of the leader's cell;
- CELLS.csv recomputed: N, n, development, verification and taken_whole per cell.
Compares every value with the products (SAMPLE, FOOTPRINTS, EDGES, COMPONENTS, CELLS, META hashes).

    .venv/bin/python scripts/sft_observed_sample_recount.py <products dir> --pool <ELIGIBLE_POOL.csv> [--root <repo>]
Exit 0 and "recount: all checks passed" only if every check holds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import geometry as geo  # noqa: E402  (declared dependency: WCS)

SEED_DRAW, SEED_SPLIT, PER_CELL = 36_200_000, 36_200_001, 18


def own_footprint(k):
    from astropy.io import fits
    h = fits.Header()
    for x in ("CTYPE1", "CTYPE2", "CUNIT1", "CUNIT2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CDELT1", "CDELT2", "CROTA2"):
        h[x] = k[x]
    nx, ny = int(round(2 * k["CRPIX1"] - 1)), int(round(2 * k["CRPIX2"] - 1))
    lon, lat = geo.lonlat_maps(h, (ny, nx))
    br = float(k["CRVAL1"])
    lon = br + ((lon - br + 180.0) % 360.0 - 180.0)
    return float(np.min(lat)), float(np.max(lat)), float(np.min(lon)), float(np.max(lon))


def own_draw(pool):
    p = pool.sort_values("HARPNUM").reset_index(drop=True)
    rank = np.empty(len(p), int)
    rank[np.random.default_rng(SEED_DRAW).permutation(len(p))] = np.arange(len(p))
    p["rank"] = rank
    p["cell"] = [("1-3" if g < 3 else "3-4.5") + " | " + ("un NOAA" if n == 1 else "altro/ignoto") for g, n in zip(p.gap_d, p.NOAA_NUM)]
    N = p.groupby("cell").size()
    s = p.sort_values("rank").groupby("cell").head(PER_CELL).copy()
    n = s.groupby("cell").size()
    s["weight"] = [N[c] / n[c] for c in s.cell]
    return s.sort_values("HARPNUM").reset_index(drop=True), N, n


def overlap_lon(a, b):
    ca, cb = 0.5 * (a[0] + a[1]), 0.5 * (b[0] + b[1])
    d = abs(((ca - cb) + 540.0) % 360.0 - 180.0)
    return d <= 0.5 * (a[1] - a[0]) + 0.5 * (b[1] - b[0])


def recount(prod, pool_csv, root=ROOT):
    prod, problems = Path(prod), []
    pool = pd.read_csv(pool_csv)
    S = pd.read_csv(prod / "SAMPLE.csv")
    s, N, n = own_draw(pool)
    if list(s.HARPNUM) != list(S.HARPNUM):
        problems.append("drawn HARPs differ")
        return problems
    if not np.allclose(s.weight.to_numpy(), S.weight.to_numpy(), rtol=0, atol=1e-12):
        problems.append("weights differ")
    fp = {}
    for h, kp, t0, t1 in zip(s.HARPNUM, s.keys_p, s.t0_days, s.t1_days):
        fp[h] = (t0, t1) + own_footprint(json.loads((Path(root) / kp).read_text()))
    F = pd.read_csv(prod / "FOOTPRINTS.csv").set_index("HARPNUM")
    for h, v in fp.items():
        got = F.loc[h, ["t0_days", "t1_days", "lat_lo", "lat_hi", "lon_lo", "lon_hi"]].to_numpy(float)
        if not np.allclose(got, np.array(v), rtol=0, atol=1e-9):
            problems.append(f"footprint of {h} differs")
            break
    fam = dict(zip(s.HARPNUM, s.family_id))
    hs = list(s.HARPNUM)
    own_e = {}
    for i, a in enumerate(hs):
        for b in hs[i + 1:]:
            A, B = fp[a], fp[b]
            r = []
            if pd.notna(fam[a]) and pd.notna(fam[b]) and fam[a] == fam[b]:
                r.append("family")
            if A[0] <= B[1] and B[0] <= A[1] and A[2] <= B[3] and B[2] <= A[3] and overlap_lon(A[4:], B[4:]):
                r.append("time_space")
            if r:
                own_e[(a, b)] = "+".join(r)
    E = pd.read_csv(prod / "EDGES.csv")
    if dict(zip(zip(E.HARPNUM_a, E.HARPNUM_b), E.reason)) != own_e:
        problems.append(f"edges differ ({len(own_e)} own, {len(E)} saved)")
    adj = {h: set() for h in hs}
    for a, b in own_e:
        adj[a].add(b)
        adj[b].add(a)
    comp, k = {}, 0
    for h in hs:
        if h in comp:
            continue
        q = deque([h])
        comp[h] = k
        while q:
            x = q.popleft()
            for y in adj[x]:
                if y not in comp:
                    comp[y] = k
                    q.append(y)
        k += 1
    srank = np.empty(len(s), int)
    srank[np.random.default_rng(SEED_SPLIT).permutation(len(s))] = np.arange(len(s))
    s["srank"] = srank
    prov = {}
    for _, g in s.groupby("cell"):
        g = g.sort_values("srank")
        for j, h in enumerate(g.HARPNUM):
            prov[h] = "development" if j < len(g) // 3 else "verification"
    lead = {}
    for h in hs:
        lead[comp[h]] = min(lead.get(comp[h], h), h)
    final = {h: prov[lead[comp[h]]] for h in hs}
    # assignment probabilities and CELLS.csv recounted from own values (Codex, 30 Nov)
    ncell = s.groupby("cell").size()
    own_p = {h: (ncell[s.set_index("HARPNUM").loc[lead[comp[h]], "cell"]] // 3) / ncell[s.set_index("HARPNUM").loc[lead[comp[h]], "cell"]] for h in hs}
    if "p_development" not in S or any(abs(float(pv) - own_p[h]) > 1e-12 for h, pv in zip(S.HARPNUM, S.p_development)):
        problems.append("assignment probabilities differ")
    CE = pd.read_csv(prod / "CELLS.csv")
    for _, r in CE.iterrows():
        lab = f"{r.dt_class} | {r.multiplicity}"
        hc = [h for h in hs if s.set_index("HARPNUM").loc[h, "cell"] == lab]
        own = dict(n=len(hc), N=int(N[lab]), development=sum(final[h] == "development" for h in hc),
                   verification=sum(final[h] == "verification" for h in hc), taken_whole=len(hc) == int(N[lab]))
        got = dict(n=int(r.n), N=int(r.N), development=int(r.development), verification=int(r.verification), taken_whole=bool(r.taken_whole))
        if abs(r.p_development_cell - (own["n"] // 3) / own["n"]) > 1e-12 or abs(r.share_development - own["development"] / own["n"]) > 1e-12:
            problems.append(f"CELLS.csv probabilities differ for {lab}")
        if got != own:
            problems.append(f"CELLS.csv differs for {lab}: {got} vs {own}")
    if sorted(f"{a} | {b}" for a, b in zip(CE.dt_class, CE.multiplicity)) != sorted(ncell.index):
        problems.append("CELLS.csv cells differ")
    if dict(zip(S.HARPNUM, S.provisional)) != prov:
        problems.append("provisional split differs")
    if dict(zip(S.HARPNUM, S["set"])) != final:
        problems.append("final split differs")
    sc = dict(zip(S.HARPNUM, S.component))
    if any((comp[a] == comp[b]) != (sc[a] == sc[b]) for a in hs for b in hs):
        problems.append("components differ")
    C = pd.read_csv(prod / "COMPONENTS.csv")
    if len(C) != k or sorted(C["size"]) != sorted(pd.Series(comp).value_counts().tolist()):
        problems.append("component table differs")
    meta = json.loads((prod / "META.json").read_text())
    for f, h in meta["products_sha256"].items():
        if hashlib.sha256((prod / f).read_bytes()).hexdigest() != h:
            problems.append(f"product hash differs: {f}")
    if meta.get("eligible_pool_sha256") != hashlib.sha256(Path(pool_csv).read_bytes()).hexdigest():
        problems.append("eligible pool differs from META")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prod")
    ap.add_argument("--pool", required=True)
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args()
    pr = recount(a.prod, a.pool, a.root)
    print("recount: all checks passed" if not pr else "recount: " + "; ".join(pr))
    return 0 if not pr else 1


if __name__ == "__main__":
    sys.exit(main())
