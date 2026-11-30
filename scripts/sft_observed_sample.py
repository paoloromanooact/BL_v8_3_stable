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


def edges(sp, boxes):
    """Every edge of the split graph with its reason ("family", "time_space" or both), with the same predicate as
    sft_observed_pilot.split: same P1e family, or intersecting time windows AND intersecting t0 footprints."""
    h = list(sp.HARPNUM)
    fam = dict(zip(sp.HARPNUM, sp.family_id))
    rows = []
    for i, a in enumerate(h):
        for b in h[i + 1:]:
            ba, bb = boxes[a], boxes[b]
            time_ok = ba[0] <= bb[1] and bb[0] <= ba[1]
            lat_ok = ba[2] <= bb[3] and bb[2] <= ba[3]
            dl = P.circ(0.5 * (ba[4] + ba[5]), 0.5 * (bb[4] + bb[5]))
            lon_ok = abs(dl) <= 0.5 * (ba[5] - ba[4]) + 0.5 * (bb[5] - bb[4])
            reasons = [r for r, c in (("family", pd.notna(fam[a]) and fam[a] == fam[b]), ("time_space", time_ok and lat_ok and lon_ok)) if c]
            if reasons:
                rows.append(dict(HARPNUM_a=a, HARPNUM_b=b, reason="+".join(reasons)))
    return pd.DataFrame(rows, columns=["HARPNUM_a", "HARPNUM_b", "reason"])


def components_from_edges(harps, e):
    parent = {x: x for x in harps}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in zip(e.HARPNUM_a, e.HARPNUM_b):
        parent[find(a)] = find(b)
    return {x: find(x) for x in harps}


def build(pool, keys_p):
    s = P.draw(pool)
    bx = boxes_for(s, keys_p)
    sp = P.split(s, bx)
    e = edges(sp, bx)
    ce = components_from_edges(list(sp.HARPNUM), e)
    same = all((ce[a] == ce[b]) == (ca == cb) for a, ca in zip(sp.HARPNUM, sp.component) for b, cb in zip(sp.HARPNUM, sp.component))
    if not same:
        raise RuntimeError("components from the saved edges differ from the split components")
    # assignment probability (draft §4, rev. 5): a component goes to development with probability floor(n/3)/n of the
    # cell of its smallest HARPNUM (one permutation of the whole drawn sample; the first floor(n/3) of each cell)
    sp["p_development_cell"] = (sp.n_cell // 3) / sp.n_cell
    lead = sp.groupby("component").HARPNUM.transform("min")
    p_lead = dict(zip(sp.HARPNUM, sp.p_development_cell))
    sp["p_development"] = lead.map(p_lead).to_numpy()
    comps = sp.groupby("component").agg(members=("HARPNUM", lambda x: ";".join(map(str, sorted(x)))), size=("HARPNUM", "size"),
                                        leader=("HARPNUM", "min"), side=("set", "first"), p_development=("p_development", "first")).reset_index()
    cells = sp.groupby(["dt_class", "multiplicity"]).agg(n=("HARPNUM", "size"), N=("N_cell", "first"),
                                                         development=("set", lambda x: int((x == "development").sum())),
                                                         verification=("set", lambda x: int((x == "verification").sum()))).reset_index()
    cells["taken_whole"] = cells.n == cells.N
    cells["p_development_cell"] = (cells.n // 3) / cells.n          # provisional probability of the cell
    cells["share_development"] = cells.development / cells.n        # realized share after the components
    fps = pd.DataFrame([dict(HARPNUM=h, t0_days=v[0], t1_days=v[1], lat_lo=v[2], lat_hi=v[3], lon_lo=v[4], lon_hi=v[5]) for h, v in bx.items()])
    return sp, comps, cells, e, fps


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
    sp, comps, cells, ed, fps = build(pool, keys_p)
    sp2, _, _, _, _ = build(pool.sample(frac=1.0, random_state=3), keys_p)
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
    ok("edges: saved with their reason; the components rebuilt from the saved edges equal the split components",
       set(ed.reason) <= {"family", "time_space", "family+time_space"} and len(ed) > 0
       and ((ed.HARPNUM_a == 1001) & (ed.HARPNUM_b == 1002) & (ed.reason == "time_space")).any()
       and ((ed.HARPNUM_a == 1010) & (ed.HARPNUM_b == 1020) & (ed.reason == "family")).any(), str(ed.head(4).to_dict("records")))
    # receipt-checked run path and independent recount, on a synthetic root (no git checks: the root is not a repository)
    import shutil
    import tempfile
    import sft_observed_sample_recount as RC
    td = Path(tempfile.mkdtemp(prefix="sft_sample_selftest_"))
    try:
        kp = []
        for h in pool.HARPNUM:
            f = td / f"keys/{h}.keys.json"
            f.parent.mkdir(exist_ok=True)
            f.write_text(json.dumps(keys_p[h]))
            kp.append(f"keys/{h}.keys.json")
        pc = pool.assign(keys_p=kp, keys_c=kp)
        pool_csv, man, prot, cat = td / "ELIGIBLE_POOL.csv", td / "KEYS_MANIFEST.csv", td / "PROTOCOL.md", td / "CATALOG.csv"
        pc.to_csv(pool_csv, index=False, lineterminator="\n")
        pd.DataFrame(dict(path=kp, sha256=[sha(td / x) for x in kp], role="used")).to_csv(man, index=False, lineterminator="\n")
        prot.write_text("synthetic protocol\n")
        cat.write_text("synthetic catalogue\n")
        rec = td / "FREEZE.json"
        good = dict(sha256=sha(prot), catalog_sha256=sha(cat), eligible_pool_sha256=sha(pool_csv), keys_manifest_sha256=sha(man),
                    code_sha256={}, freeze_commit="none", not_blind="synthetic test")
        rec.write_text(json.dumps(good))
        meta = run(pool_csv, td / "OUT", rec, prot, man, cat, root=td, check_git=False)
        rc = RC.recount(td / "OUT", pool_csv, root=td)
        refused = []
        for lab, mutate in (("pool changed", lambda: pool_csv.write_text(pool_csv.read_text() + "\n")),
                            ("keys.json changed", lambda: (td / kp[0]).write_text((td / kp[0]).read_text() + " ")),
                            ("receipt field missing", lambda: rec.write_text(json.dumps({k: v for k, v in good.items() if k != "not_blind"})))):
            snap = {pth: pth.read_bytes() for pth in (pool_csv, td / kp[0], rec)}
            mutate()
            try:
                run(pool_csv, td / f"OUT_{len(refused)}", rec, prot, man, cat, root=td, check_git=False)
                refused.append(False)
            except PermissionError as exc:
                refused.append(str(exc)[:60])
            for pth, b in snap.items():
                pth.write_bytes(b)
        try:
            run(pool_csv, td / "OUT", rec, prot, man, cat, root=td, check_git=False)
            again = False
        except FileExistsError:
            again = True
        ok("run path: products written atomically with the receipt hash; refused if the pool, a keys.json or a receipt field "
           "changes, and if the output exists; the independent recount passes",
           meta["counts"]["sample"] == len(sp) and all(refused) and again and rc == [], f"{refused} {rc}")
        edges_csv = td / "OUT/EDGES.csv"
        e0 = edges_csv.read_text()
        edges_csv.write_text("\n".join(e0.splitlines()[:-1]) + "\n")
        rc_e = RC.recount(td / "OUT", pool_csv, root=td)
        edges_csv.write_text(e0)
        smp = td / "OUT/SAMPLE.csv"
        s0 = smp.read_text()
        d0 = pd.read_csv(smp)
        j = int(np.flatnonzero(d0["set"] == "verification")[0])
        d0.loc[j, "set"] = "development"
        d0.to_csv(smp, index=False, lineterminator="\n")
        rc_s = RC.recount(td / "OUT", pool_csv, root=td)
        smp.write_text(s0)
        cel = td / "OUT/CELLS.csv"
        c0 = cel.read_text()
        dc = pd.read_csv(cel)
        dc.loc[0, "development"] = int(dc.loc[0, "development"]) + 1
        dc.to_csv(cel, index=False, lineterminator="\n")
        rc_c = RC.recount(td / "OUT", pool_csv, root=td)
        cel.write_text(c0)
        ok("recount: assignment probabilities floor(n/3)/n of the leader's cell saved and recounted; a changed CELLS.csv count refused",
           any("CELLS.csv differs" in x for x in rc_c) and "p_development" in pd.read_csv(smp).columns, str(rc_c))
        ok("recount refuses a dropped edge and a moved split side", any("edges differ" in x for x in rc_e) and any("final split" in x for x in rc_s),
           f"{rc_e} | {rc_s}")
    finally:
        shutil.rmtree(td, ignore_errors=True)
    r = __import__("subprocess").run([sys.executable, __file__, "--pool", "x.csv", "--out", "y"], capture_output=True, text=True)
    ok("HMI pool refused before the freeze of §4 and of the input manifest", r.returncode != 0 and "freeze" in (r.stderr + r.stdout))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


RECEIPT_FIELDS = ("sha256", "catalog_sha256", "eligible_pool_sha256", "keys_manifest_sha256", "code_sha256", "freeze_commit", "not_blind")
CODE = ("scripts/sft_observed_sample.py", "scripts/sft_observed_pilot.py", "scripts/sft_observed_feasibility.py",
        "scripts/sft_observed_tobs_check.py", "scripts/sft_observed_sample_recount.py", "python/sharpbl/geometry.py",
        "python/sharpbl/download_records.py", "python/sharpbl/sft_core.py")


def receipt_problems(receipt, protocol, pool_csv, keys_manifest, catalog, root=ROOT, check_git=True):
    """Problems (list) that forbid the draw: receipt fields; SHA of protocol, catalogue, eligible pool, keys manifest and
    code equal to the receipt; every keys.json of the pool listed in the manifest with its SHA; with check_git, freeze
    commit ancestor of HEAD holding the protocol with the same SHA and a clean tracked tree."""
    import subprocess
    if not Path(receipt).exists():
        return ["freeze receipt missing"]
    fz = json.loads(Path(receipt).read_text())
    probs = [f"receipt field missing: {k}" for k in RECEIPT_FIELDS if k not in fz]
    if probs:
        return probs
    for k, pth in (("sha256", protocol), ("catalog_sha256", catalog), ("eligible_pool_sha256", pool_csv), ("keys_manifest_sha256", keys_manifest)):
        if fz[k] != sha(pth):
            probs.append(f"{k} differs from {Path(pth).name}")
    for rel, h in fz["code_sha256"].items():
        if not (Path(root) / rel).exists() or sha(Path(root) / rel) != h:
            probs.append(f"code differs from the receipt: {rel}")
    man = pd.read_csv(keys_manifest)
    listed = dict(zip(man.path, man.sha256))
    pool = pd.read_csv(pool_csv)
    for pth in list(pool.keys_p) + list(pool.keys_c):
        if pth not in listed:
            probs.append(f"keys.json not in the manifest: {pth}")
        elif sha(Path(root) / pth) != listed[pth]:
            probs.append(f"keys.json changed: {pth}")
    if not (isinstance(fz["not_blind"], str) and fz["not_blind"].strip()):
        probs.append("non-blindness declaration missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        anc = subprocess.run(["git", "merge-base", "--is-ancestor", fc, "HEAD"], cwd=root, capture_output=True).returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(protocol).resolve().relative_to(Path(root).resolve())}"], cwd=root, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            probs.append("freeze commit missing, not an ancestor of HEAD, or without this protocol")
        if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, capture_output=True, text=True).stdout.strip():
            probs.append("tracked tree not clean")
    return probs


def run(pool_csv, out, receipt, protocol, keys_manifest, catalog, root=ROOT, check_git=True):
    """The draw on a frozen eligible pool: refused on any receipt problem or existing output; products written to a
    temporary sibling directory, then renamed (no partial output)."""
    import os
    import tempfile
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"{out} exists")
    probs = receipt_problems(receipt, protocol, pool_csv, keys_manifest, catalog, root, check_git)
    if probs:
        raise PermissionError("draw refused: " + "; ".join(probs))
    pool = pd.read_csv(pool_csv)
    keys_p = {int(h): json.loads((Path(root) / k).read_text()) for h, k in zip(pool.HARPNUM, pool.keys_p)}
    sp, comps, cells, e, fps = build(pool, keys_p)
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}.tmp-", dir=out.parent))
    prods = dict(SAMPLE=sp, COMPONENTS=comps, CELLS=cells, EDGES=e, FOOTPRINTS=fps)
    for k, df in prods.items():
        df.to_csv(tmp / f"{k}.csv", index=False, lineterminator="\n")
    meta = dict(receipt_sha256=sha(receipt), eligible_pool_sha256=sha(pool_csv), keys_manifest_sha256=sha(keys_manifest),
                seeds=dict(draw=P.SEED_DRAW, split=P.SEED_SPLIT), per_cell=P.PER_CELL,
                products_sha256={f"{k}.csv": sha(tmp / f"{k}.csv") for k in prods},
                counts=dict(sample=int(len(sp)), components=int(len(comps)), edges=int(len(e)),
                            development=int((sp.set == "development").sum()), verification=int((sp.set == "verification").sum())))
    (tmp / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    os.replace(tmp, out)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--pool")
    ap.add_argument("--keys-manifest")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if not P.FREEZE.exists():
        sys.exit("refused: the §4 rules and the input manifest are not frozen (no freeze receipt); synthetic --selftest only")
    try:
        meta = run(a.pool, a.out, P.FREEZE, P.PROTOCOL_DRAFT, a.keys_manifest, ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv")
    except (PermissionError, FileExistsError) as exc:
        sys.exit(str(exc))
    print(json.dumps(meta["counts"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
