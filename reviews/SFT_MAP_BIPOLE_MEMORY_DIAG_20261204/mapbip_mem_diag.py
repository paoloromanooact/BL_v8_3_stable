"""Memory diagnosis of the map-bipole pilot (read-only; imports the frozen runner, never calls gate/run/build).

Stage 1: for the 72 sampled HARPs (100 G ingredients) predict the cell counts of every Gaussian quadrature grid the
runner builds: per-component caps (8 sigma, step sigma/10) and the common bipole cap (half-separation + 8 sigma_max,
step sigma_min/10), for sigma = area-equivalent, 2 deg, 4 deg. Arithmetic only (same formulas as rotated_cap_grid).
Stage 2: measured peak RSS of C.gaussian_bipole on increasing synthetic grids -> bytes per cell.
"""
import importlib.util, math, resource, sys, json, time
from pathlib import Path
import numpy as np, pandas as pd

WT = Path("/home/gianluca/BL_wt_mapbip")
spec = importlib.util.spec_from_file_location("pilot", WT / "scripts/sft_map_bipole_pilot.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
C = P.C


def ncells(radius_rad, step_rad):
    nr = int(math.ceil(radius_rad / step_rad))
    nt = max(8, int(math.ceil(2 * math.pi * radius_rad / step_rad)))
    return nr * nt


def rss_gb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576


def stage1(out):
    cat = pd.read_csv(P.CATALOGUE, usecols=P.CAT_COLS, low_memory=False)
    pop, _ = P.population(cat)
    sample = P.draw(pop)
    read = P.fits_reader()
    rows = []
    for _, r in sample.iterrows():
        rec = dict(HARPNUM=int(r.HARPNUM), T_REC=r.T_REC, perm_rank=int(r.perm_rank))
        try:
            br, bm, h = read(r.HARPNUM, r.T_REC)
            ing = P.ingredients(br, bm, h, P.THRESHOLDS[0])
        except Exception as e:
            rows.append(dict(rec, status=f"err:{type(e).__name__}")); continue
        rec["status"] = ing["status"]
        if ing["status"] == "ok":
            rr = ing["r_cm"]
            sa = (math.degrees(math.sqrt(ing["area_pos"] / (2 * math.pi * rr * rr))),
                  math.degrees(math.sqrt(ing["area_neg"] / (2 * math.pi * rr * rr))))
            vp = C.geo.unit_vectors(ing["lon_pos"], ing["lat_pos"]); vn = C.geo.unit_vectors(ing["lon_neg"], ing["lat_neg"])
            half = 0.5 * math.acos(float(np.clip(vp @ vn, -1, 1)))
            rec.update(sig_area_pos=sa[0], sig_area_neg=sa[1], half_sep_deg=math.degrees(half))
            for name, (sp, sn) in (("area", sa), ("2deg", (2.0, 2.0)), ("4deg", (4.0, 4.0))):
                comp = max(ncells(math.radians(8 * s), math.radians(s / 10)) for s in (sp, sn))
                smin, smax = min(sp, sn), max(sp, sn)
                bip = ncells(half + math.radians(8 * smax), math.radians(smin / 10))
                rec[f"comp_cells_{name}"] = comp; rec[f"bip_cells_{name}"] = bip
        rows.append(rec)
    df = pd.DataFrame(rows).sort_values("perm_rank")
    df.to_csv(out / "STAGE1_CELLS.csv", index=False)
    return df


def stage2(out):
    res = []
    for half_deg, smin, smax in ((5, 1.0, 2.0), (8, 0.8, 3.0), (10, 0.7, 4.0)):
        n = ncells(math.radians(half_deg + 8 * smax), math.radians(smin / 10))
        base = rss_gb(); t = time.time()
        b = C.gaussian_bipole((10.0, 10.0 + half_deg), (10.0, 10.0 - half_deg), smax, smin, 1e22)
        peak = rss_gb()
        res.append(dict(cells=n, rss_before_gb=base, peak_gb=peak, seconds=time.time() - t))
        del b
    pd.DataFrame(res).to_csv(out / "STAGE2_BYTES_PER_CELL.csv", index=False)
    return pd.DataFrame(res)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    df = stage1(out)
    print("stage1 statuses:", df.status.value_counts().to_dict(), "rss", round(rss_gb(), 2), "GB", flush=True)
    cols = [c for c in df if c.startswith(("bip_cells", "comp_cells"))]
    print(df[["HARPNUM", "perm_rank", "sig_area_pos", "sig_area_neg", "half_sep_deg"] + cols]
          .sort_values("bip_cells_area", ascending=False).head(8).to_string(), flush=True)
    print("max per column:", {c: int(df[c].max()) for c in cols}, flush=True)
    print(stage2(out).to_string(), flush=True)
