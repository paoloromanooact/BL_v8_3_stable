"""SFT observed pilot (point 3): run on the DEVELOPMENT HARPs only (§11.4, implementation checks), after the freeze of §4.

Frozen inputs: receipt docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json (text at 7babff4), sample and split
reviews/SFT_OBSERVED_SAMPLE_20261130 (24 development, 48 verification). This command never reads a verification map: it
admits only the HARPs with set == "development" and refuses any other HARPNUM. It does not change the frozen sampling
code (scripts/sft_observed_sample.py, sft_observed_pilot.py): it imports run_pair and its helpers.

Per development pair:
1. main: sft_observed_pilot.run_pair with the 2 x 2 transport grid, rotation and persistence, kinds raw, p1_source and
   balanced, boundary test (extra_checks) - unchanged code;
2. convergence (§5; Codex 30 Nov: all three kinds, reference transport only): grid 0.06 deg against 0.03 deg with the
   time step halved (dt of the 0.03 deg box from the scheme's own limits, then halved); same pixels, same domain C (the
   0.03 deg grid shares the edges of the 0.06 deg grid; C is refined 2 x 2). Scales of §5: D with
   D_scale = 3 phibar0 / (4 pi R^2), phibar0 = half the unsigned flux of the initial field on C; fluxes with the
   unsigned initial flux on C; centroids, separation and tilt in degrees (circular / axial differences); L2 norm of the
   difference field on C (0.03 deg field aggregated conservatively to 0.06 deg) relative to the initial L2 norm on C.
   Criterion: residual <= 1e-3 of each scale; residuals and non-evaluable cases kept. Declared implementation choices:
   phibar0 and the flux scale on C (where the observables are measured); a NaN observable (one polarity) is not
   evaluable, not a failure.
3. the 0.06 deg reference-transport measures of step 2 must equal those of step 1 (same box, same field): checked.
Each pair is saved atomically (PAIRS/<HARPNUM>.json) with the hash of the configuration; a rerun skips the pairs already
saved with the same configuration and refuses a saved pair with another one (resume across night windows).
--deadline: a pair starts only if its estimated cost (work = cells x gap, rate measured on the completed pairs, or the
--rate of the cost pilot) ends before the deadline. --workers: pairs in parallel processes (one numeric thread each).
At the end: MAIN.csv, CONVERGENCE.csv, TIMING.csv, META.json (complete or partial).

--cost-pilot reads only SAMPLE.csv and FOOTPRINTS.csv (no map): times a fixed number of steps of every box type on the
smallest, median and largest development domain (synthetic Gaussian field) and extrapolates every pair (COST_PILOT.csv).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/sft_observed_dev_run.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/sft_observed_dev_run.py --cost-pilot --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/sft_observed_dev_run.py --run --out <dir> [--workers N] [--deadline ISO]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import resource
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import sft_observed_pilot as P  # noqa: E402
import sft_observed_sample as SMP  # noqa: E402
from sharpbl import sft_core as C, sft_local as L  # noqa: E402
from sharpbl.download_records import file_stem, record_dir  # noqa: E402

SAMPLE_DIR = ROOT / "reviews/SFT_OBSERVED_SAMPLE_20261130"
POOL_DIR = ROOT / "reviews/SFT_OBSERVED_TOBS_ALLCELLS_20261130"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
FITS = ROOT / "data/sharp/fits"
KINDS = ("raw", "p1_source", "balanced")
FINE, TOL = 0.03, 1e-3
EXPECTED_DEV = 24
MB_PER_FINE_CELL, MB_BASE = 2.7e-3, 400.0      # peak RSS of the cost pilot: 7758 MB for 2.89 M cells at 0.03 deg
CODE = ("scripts/sft_observed_dev_run.py", "scripts/sft_observed_pilot.py", "python/sharpbl/sft_local.py", "python/sharpbl/sft_core.py",
        "python/sharpbl/geometry.py", "python/sharpbl/measure.py")
ANG = ("lon_pos", "lat_pos", "lon_neg", "lat_neg", "lat_mean", "sep_deg", "tilt_deg")
FLUX = ("phi_pos", "phi_neg", "phi_net")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def config(transports, kinds, conv_kinds):
    c = dict(step=P.STEP, fine=FINE, tol=TOL, transports=sorted(transports), kinds=list(kinds), conv_kinds=list(conv_kinds),
             reference=C.REFERENCE, code={rel: sha(ROOT / rel) for rel in CODE})
    return c, hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()


# ---------------------------------------------------------------- gate (metadata only)

def gate(sample_dir=SAMPLE_DIR, pool_dir=POOL_DIR, root=ROOT, check_git=True):
    """(development rows, problems). Receipt valid (sampling code, pool, keys manifest, protocol SHA, freeze commit), sample
    products equal to their META hashes and produced under this receipt, 24 development HARPs."""
    sample_dir, pool_dir = Path(sample_dir), Path(pool_dir)
    probs = SMP.receipt_problems(P.FREEZE, P.PROTOCOL_DRAFT, pool_dir / "ELIGIBLE_POOL.csv", pool_dir / "KEYS_MANIFEST.csv", CATALOG,
                                 root=root, check_git=check_git)
    meta = json.loads((sample_dir / "META.json").read_text())
    if meta.get("receipt_sha256") != sha(P.FREEZE):
        probs.append("sample not produced under the current receipt")
    for f, h in meta["products_sha256"].items():
        if sha(sample_dir / f) != h:
            probs.append(f"sample product differs from META: {f}")
    S = pd.read_csv(sample_dir / "SAMPLE.csv")
    dev = S[S["set"] == "development"].reset_index(drop=True)
    if len(dev) != EXPECTED_DEV:
        probs.append(f"{len(dev)} development HARPs, expected {EXPECTED_DEV}")
    return dev, probs


def work_units(dev, footprints):
    """cells of the 0.06 deg simulation box x gap (s), from the saved footprints and the pilot margins (no map)."""
    F = footprints.set_index("HARPNUM")
    out = {}
    for _, r in dev.iterrows():
        f = F.loc[r.HARPNUM]
        gap = (pd.Timestamp(r.T_OBS_c) - pd.Timestamp(r.T_OBS_p)).total_seconds()
        ml, mo = P.margins(gap / C.DAY, (f.lat_lo, f.lat_hi))
        lat = (max(-89.0, f.lat_lo - 2 * ml), min(89.0, f.lat_hi + 2 * ml))
        lon = (f.lon_lo - 2 * mo, f.lon_hi + 2 * mo)
        out[int(r.HARPNUM)] = dict(gap=gap, lat=lat, lon=lon, cells=int(round((lat[1] - lat[0]) / P.STEP) * round((lon[1] - lon[0]) / P.STEP)))
        out[int(r.HARPNUM)]["work"] = out[int(r.HARPNUM)]["cells"] * gap
    return out


# ---------------------------------------------------------------- convergence

def cached_reader(base):
    read, cache = P.reader(base), {}

    def r(harp, t_rec):
        k = (int(harp), t_rec)
        if k not in cache:
            cache[k] = read(harp, t_rec)
        return cache[k]
    return r


def setup(row, read):
    """Same geometry as run_pair: gap, branch, margins, box ranges, the rotation box used for coverage and domain."""
    br0, bm0, h0 = read(row["HARPNUM"], row["T_REC_p"])
    br1, bm1, h1 = read(row["HARPNUM"], row["T_REC_c"])
    gap_s = (P.t_obs(h1) - P.t_obs(h0)).total_seconds()
    branch = float(h0["CRVAL1"])
    lon0, lat0 = P.geo.lonlat_maps(h0, br0.shape)
    lon0 = (lon0 - branch + 180.0) % 360.0 - 180.0 + branch
    m_lat, m_lon = P.margins(gap_s / C.DAY, (np.nanmin(lat0), np.nanmax(lat0)))
    lat_rng = (max(-89.0, np.nanmin(lat0) - 2 * m_lat), min(89.0, np.nanmax(lat0) + 2 * m_lat))
    lon_rng = (np.nanmin(lon0) - 2 * m_lon, np.nanmax(lon0) + 2 * m_lon)
    return (br0, bm0, h0), (br1, bm1, h1), gap_s, branch, m_lat, m_lon, lat_rng, lon_rng


def residuals(mc, mf, m0, Bc, agg, box, Cm, B0):
    phibar0 = 0.5 * (m0["phi_pos"] + m0["phi_neg"])
    d_scale = 3.0 * phibar0 / (4 * math.pi * box.r ** 2)
    flux_scale = m0["phi_pos"] + m0["phi_neg"]
    l2_0 = math.sqrt(float((B0[Cm] ** 2 * box.A[Cm]).sum()))
    res = {}
    res["D_g"] = abs(mc["D_g"] - mf["D_g"]) / d_scale if d_scale > 0 else np.nan
    for k in FLUX:
        res[k] = abs(mc[k] - mf[k]) / flux_scale if flux_scale > 0 else np.nan
    for k in ANG:
        res[k] = abs(P.axial(mc[k], mf[k]) if k == "tilt_deg" else P.circ(mc[k], mf[k]) if k.startswith("lon_") else mc[k] - mf[k])
    res["L2"] = math.sqrt(float(((Bc - agg)[Cm] ** 2 * box.A[Cm]).sum())) / l2_0 if l2_0 > 0 else np.nan
    return res, dict(D_scale=d_scale, flux_scale=flux_scale, L2_initial=l2_0)


def convergence(row, read, kind):
    """0.06 deg vs 0.03 deg with the time step halved, reference transport, one field kind."""
    (br0, bm0, h0), (br1, bm1, h1), gap_s, branch, m_lat, m_lon, lat_rng, lon_rng = setup(row, read)
    base = dict(HARPNUM=int(row["HARPNUM"]), kind=kind, gap_s=gap_s)
    try:
        la0, lo0, F0, LAT0, LON0, fin0 = P.pixels(br0, bm0, h0, branch, kind)
        la1, lo1, F1, LAT1, LON1, fin1 = P.pixels(br1, bm1, h1, branch, kind)
    except P.BalanceUnavailable:
        return dict(base, status="balance_unavailable")
    rot_box = L.LocalBox(lat_rng, lon_rng, P.STEP, meridional=False, diffusion=False)
    P0, P1 = P.coverage(rot_box, LAT0[fin0], LON0[fin0]), P.coverage(rot_box, LAT1[fin1], LON1[fin1])
    Cm, area = P.domain(rot_box, P0, P1, m_lat, m_lon)
    base["area_C"] = area
    if area < P.AREA_MIN:
        return dict(base, status="not_evaluable")
    coarse = L.LocalBox(lat_rng, lon_rng, P.STEP, **C.REFERENCE)
    fine = L.LocalBox((coarse.lat_e[0], coarse.lat_e[-1]), (coarse.lon_e[0], coarse.lon_e[-1]), FINE, **C.REFERENCE)
    if (fine.ny, fine.nx) != (2 * coarse.ny, 2 * coarse.nx):
        return dict(base, status="grid_misaligned")
    fine.dt = 0.5 * fine.dt
    B0c, _ = coarse.deposit(la0, lo0, F0)
    B0f, _ = fine.deposit(la0, lo0, F0)
    if B0c is None or B0f is None:
        return dict(base, status="deposition_out_of_range")
    t = time.time()
    Bc = coarse.evolve(B0c, gap_s)
    t_c = time.time() - t
    t = time.time()
    Bf = fine.evolve(B0f, gap_s)
    t_f = time.time() - t
    Cf = np.kron(Cm, np.ones((2, 2), bool))
    mc, mf, m0 = coarse.measures(Bc, Cm), fine.measures(Bf, Cf), coarse.measures(B0c, Cm)
    agg = (Bf * fine.A).reshape(coarse.ny, 2, coarse.nx, 2).sum(axis=(1, 3)) / coarse.A
    res, sc = residuals(mc, mf, m0, Bc, agg, coarse, Cm, B0c)
    ev = {k: v for k, v in res.items() if np.isfinite(v)}
    rec = dict(base, status="ok", dt_coarse=coarse.dt, dt_fine=fine.dt, steps_coarse=math.ceil(gap_s / coarse.dt),
               steps_fine=math.ceil(gap_s / fine.dt), seconds_coarse=t_c, seconds_fine=t_f, C_cells=int(Cm.sum()),
               area_C_fine_rel=float((Cf * fine.A).sum() / (Cm * coarse.A).sum()) - 1.0,
               flux_aggregation_rel=float(abs((agg * coarse.A).sum() - (Bf * fine.A).sum()) / max(np.abs(Bf * fine.A).sum(), 1e-300)),
               **sc, **{f"coarse_{k}": mc[k] for k in P.OBS}, **{f"fine_{k}": mf[k] for k in P.OBS},
               **{f"res_{k}": v for k, v in res.items()}, n_evaluable=len(ev), n_not_evaluable=len(res) - len(ev),
               worst=max(ev, key=ev.get) if ev else "", worst_value=max(ev.values()) if ev else np.nan,
               passes=bool(ev) and all(v <= TOL for v in ev.values()))
    return rec


# ---------------------------------------------------------------- one pair, saved atomically

def pair_job(row, base, out_dir, cfg_hash, transports, kinds, conv_kinds):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    read = cached_reader(base)
    t0 = time.time()
    main = P.run_pair(row, read, transports=transports, kinds=kinds, extra_checks=True)
    t_main = time.time() - t0
    conv, t_conv = [], {}
    for kind in conv_kinds:
        t = time.time()
        conv.append(convergence(row, read, kind))
        t_conv[kind] = time.time() - t
    # step 3: the 0.06 deg reference measures of the convergence equal those of run_pair (same box, same field)
    for c in conv:
        m = next((r for r in main if r["kind"] == c["kind"]), None)
        if c.get("status") == "ok" and m is not None and m.get("status") == "ok":
            ks = [k for k in P.OBS if np.isfinite(c[f"coarse_{k}"])]
            c["same_as_main"] = bool(all(abs(c[f"coarse_{k}"] - m[f"{P.REF}_{k}"]) <= 1e-9 * max(1.0, abs(m[f"{P.REF}_{k}"])) for k in ks))
    rec = dict(HARPNUM=int(row["HARPNUM"]), config_sha256=cfg_hash, main=main, convergence=conv,
               timing=dict(seconds_main=t_main, seconds_convergence=t_conv, seconds_total=time.time() - t0,
                           max_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0),
               finished=datetime.now().isoformat(timespec="seconds"))
    tmp = Path(out_dir) / "PAIRS" / f".{int(row['HARPNUM'])}.json.tmp"
    tmp.write_text(json.dumps(rec, default=float) + "\n")
    os.replace(tmp, Path(out_dir) / "PAIRS" / f"{int(row['HARPNUM'])}.json")
    return rec


def assemble(out, dev, cfg, cfg_hash, extra_meta):
    out = Path(out)
    done = {int(p.stem): json.loads(p.read_text()) for p in (out / "PAIRS").glob("*.json")}
    rows_m, rows_c, rows_t = [], [], []
    for h, r in sorted(done.items()):
        rows_m += r["main"]
        rows_c += r["convergence"]
        rows_t.append(dict(HARPNUM=h, seconds_main=r["timing"]["seconds_main"], seconds_total=r["timing"]["seconds_total"],
                           max_rss_mb=r["timing"]["max_rss_mb"], **{f"seconds_conv_{k}": v for k, v in r["timing"]["seconds_convergence"].items()}))
    prods = {}
    for name, rows in (("MAIN.csv", rows_m), ("CONVERGENCE.csv", rows_c), ("TIMING.csv", rows_t)):
        pd.DataFrame(rows).to_csv(out / name, index=False, lineterminator="\n")
        prods[name] = sha(out / name)
    missing = sorted(set(int(h) for h in dev.HARPNUM) - set(done))
    conv = pd.DataFrame(rows_c)
    meta = dict(status="complete" if not missing else "partial", pairs_done=len(done), pairs_missing=missing, config=cfg,
                config_sha256=cfg_hash, products_sha256=prods, pairs_sha256={str(h): sha(out / "PAIRS" / f"{h}.json") for h in sorted(done)},
                convergence_ok=int((conv.get("status") == "ok").sum()) if len(conv) else 0,
                convergence_passes=int(conv.get("passes", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()) if len(conv) else 0,
                **extra_meta)
    tmp = out / ".META.json.tmp"
    tmp.write_text(json.dumps(meta, indent=2, default=float) + "\n")
    os.replace(tmp, out / "META.json")
    return meta


def est_mb(cells):
    return MB_BASE + MB_PER_FINE_CELL * 4 * cells


def run_pairs(dev, base, out, transports, kinds, conv_kinds, workers=1, deadline=None, rate=None, units=None, extra_meta=None, only=None,
              mem_mb=None):
    out = Path(out)
    (out / "PAIRS").mkdir(parents=True, exist_ok=True)
    cfg, cfg_hash = config(transports, kinds, conv_kinds)
    devset = set(int(h) for h in dev.HARPNUM)
    if only is not None:
        bad = sorted(set(only) - devset)
        if bad:
            raise PermissionError(f"refused: HARPNUM not in the development set: {bad}")
    done = {}
    for p in (out / "PAIRS").glob("*.json"):
        r = json.loads(p.read_text())
        if r["config_sha256"] != cfg_hash:
            raise PermissionError(f"refused: saved pair {p.name} has another configuration")
        done[int(p.stem)] = r
    todo = [r for _, r in dev.iterrows() if int(r.HARPNUM) not in done and (only is None or int(r.HARPNUM) in only)]
    if units:
        todo.sort(key=lambda r: -units[int(r.HARPNUM)]["work"])          # largest first
    log = out / "progress.log"

    def note(s):
        with log.open("a") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {s}\n")

    def cur_rate():
        rs = [d["timing"]["seconds_total"] / units[h]["work"] for h, d in done.items() if units and h in units]
        return float(np.median(rs)) if rs else rate

    def admissible(r):
        if deadline is None or not units or cur_rate() is None:
            return True
        return time.time() + 1.1 * cur_rate() * units[int(r.HARPNUM)]["work"] <= deadline

    note(f"start: {len(done)} saved, {len(todo)} to do, workers {workers}")
    with ProcessPoolExecutor(max_workers=workers) as ex:
        running = {}
        while todo or running:
            while todo and len(running) < workers:
                # memory budget: the largest pair that fits next to the running ones (estimated peak RSS of the 0.03 deg box)
                used = sum(est_mb(units[h]["cells"]) for h in running.values()) if units and mem_mb else 0.0
                fit = [r for r in todo if not (units and mem_mb) or used + est_mb(units[int(r.HARPNUM)]["cells"]) <= mem_mb or not running]
                if not fit:
                    break
                r = fit[0]
                todo = [x for x in todo if int(x.HARPNUM) != int(r.HARPNUM)]
                if not admissible(r):
                    note(f"skip_time {int(r.HARPNUM)}")
                    continue
                running[ex.submit(pair_job, r.to_dict(), base, out, cfg_hash, transports, kinds, conv_kinds)] = int(r.HARPNUM)
                note(f"started {int(r.HARPNUM)} running {sorted(running.values())}")
            if not running:
                break
            fin, _ = wait(running, return_when=FIRST_COMPLETED)
            for f in fin:
                h = running.pop(f)
                rec = f.result()
                done[h] = rec
                note(f"done {h} {rec['timing']['seconds_total']:.0f} s, rss {rec['timing']['max_rss_mb']:.0f} MB")
    return assemble(out, dev, cfg, cfg_hash, extra_meta or {})


# ---------------------------------------------------------------- cost pilot (no map)

def cost_pilot(out, steps=8):
    out = Path(out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    S = pd.read_csv(SAMPLE_DIR / "SAMPLE.csv")
    dev = S[S["set"] == "development"]
    U = work_units(dev, pd.read_csv(SAMPLE_DIR / "FOOTPRINTS.csv"))
    order = sorted(U, key=lambda h: U[h]["work"])
    probe = [order[0], order[len(order) // 2], order[-1]]
    per_step = {}
    for h in probe:
        u = U[h]
        boxes = dict(rotation=L.LocalBox(u["lat"], u["lon"], P.STEP, meridional=False, diffusion=False),
                     ref=L.LocalBox(u["lat"], u["lon"], P.STEP, **C.REFERENCE))
        ref = boxes["ref"]
        boxes["fine"] = L.LocalBox((ref.lat_e[0], ref.lat_e[-1]), (ref.lon_e[0], ref.lon_e[-1]), FINE, **C.REFERENCE)
        boxes["fine"].dt *= 0.5
        for name, bx in boxes.items():
            B = L.gaussian_field(bx, 0.5 * sum(u["lat"]), 0.5 * sum(u["lon"]), 2.0)
            t = time.time()
            bx.evolve(B, 0.0)
            bx._cn(0.5 * bx.dt)
            t_fact = time.time() - t
            t = time.time()
            bx.evolve(B, steps * bx.dt)
            per_step[(h, name)] = dict(HARPNUM=h, box=name, cells=bx.ny * bx.nx, dt=bx.dt, factor_s=t_fact, step_s=(time.time() - t) / steps,
                                       max_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
            print(json.dumps(per_step[(h, name)]), flush=True)
    T = pd.DataFrame(per_step.values())
    T.to_csv(out / "STEP_TIMES.csv", index=False, lineterminator="\n")
    # per cell-step cost per box type (median of the probes), then every pair
    k = {b: float(np.median([(r.step_s / r.cells) for r in T[T.box == b].itertuples()])) for b in ("rotation", "ref", "fine")}
    rows = []
    for h, u in U.items():
        cells = u["cells"]
        st = {b: math.ceil(u["gap"] / float(T[(T.box == b)].dt.median())) for b in ("rotation", "ref")}
        st["fine"] = math.ceil(u["gap"] / float(T[T.box == "fine"].dt.median()))
        evo_rot, evo_ref = k["rotation"] * cells * st["rotation"], k["ref"] * cells * st["ref"]
        evo_fine = k["fine"] * 4 * cells * st["fine"]
        main = 3 * (evo_rot + 4 * evo_ref) + 2 * 1.3 * evo_ref
        conv_kind = evo_ref + evo_fine
        rows.append(dict(HARPNUM=h, cells=cells, gap_d=u["gap"] / C.DAY, work=u["work"], est_main_s=main, est_conv_per_kind_s=conv_kind,
                         est_total_s=main + 3 * conv_kind))
    E = pd.DataFrame(rows).sort_values("work")
    E.to_csv(out / "COST_PILOT.csv", index=False, lineterminator="\n")
    summ = dict(pairs=len(E), total_hours_one_process=float(E.est_total_s.sum() / 3600), main_hours=float(E.est_main_s.sum() / 3600),
                convergence_hours=float(3 * E.est_conv_per_kind_s.sum() / 3600), largest_pair_hours=float(E.est_total_s.max() / 3600),
                rate_s_per_work=float((E.est_total_s / E.work).median()), max_rss_mb=float(T.max_rss_mb.max()),
                note="estimate from timed steps on synthetic fields over the development domains; no map read")
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=2) + "\n")
    print(json.dumps(summ))
    return 0


# ---------------------------------------------------------------- selftest (synthetic)

def synthetic_short(td, harps=(11, 12), gap_h=(6.0, 3.0)):
    """Small primary/control pairs (6 h and 3 h): bipole moved by the rotation relative to Carrington, second pair with a
    small emergence. Written with the FITS layout of the reader."""
    from astropy.io import fits
    rows = []
    for i, (h, gh) in enumerate(zip(harps, gap_h)):
        lat0, lon0 = 14.0 * (1 if i % 2 == 0 else -1), 120.0 + 40 * i
        t0 = pd.Timestamp("2015-05-01 00:00:00") + pd.Timedelta(days=5 * i)
        tr = []
        for role, t in (("p", t0), ("c", t0 + pd.Timedelta(hours=gh))):
            trec = t.strftime("%Y.%m.%d_%H:%M:%S") + "_TAI"
            hd = dict(CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA", CUNIT1="degree", CUNIT2="degree", CRPIX1=150.5, CRPIX2=100.5, CRVAL1=lon0,
                      CRVAL2=lat0, CDELT1=0.03, CDELT2=0.03, CROTA2=0.0, RSUN_REF=696000000, T_REC=trec, T_OBS=trec, CRLN_OBS=lon0, CRLT_OBS=0.0)
            hdr = fits.Header()
            for k, v in hd.items():
                hdr[k] = v
            lon, lat = P.geo.lonlat_maps(hdr, (199, 299))
            dl = (lon - lon0 - (C.omega_rel_deg_day(lat0) * gh / 24 if role == "c" else 0) + 180) % 360 - 180
            br = 900 * np.exp(-((dl - 0.8) ** 2 + (lat - lat0 + 0.3) ** 2) / (2 * 0.4 ** 2)) - 800 * np.exp(-((dl + 0.8) ** 2 + (lat - lat0 - 0.3) ** 2) / (2 * 0.4 ** 2))
            if role == "c" and i == 1:
                br += 300 * np.exp(-((dl - 2.0) ** 2 + (lat - lat0) ** 2) / (2 * 0.25 ** 2)) - 300 * np.exp(-((dl - 1.4) ** 2 + (lat - lat0) ** 2) / (2 * 0.25 ** 2))
            bm = np.where(np.abs(br) > 50, 34.0, 1.0)
            folder = record_dir(Path(td) / "fits", trec)
            folder.mkdir(parents=True, exist_ok=True)
            stem = file_stem(h, trec)
            fits.HDUList([fits.PrimaryHDU(), fits.CompImageHDU(br.astype(np.float64))]).writeto(folder / f"{stem}.Br.fits", overwrite=True)
            fits.HDUList([fits.PrimaryHDU(), fits.CompImageHDU(bm.astype(np.float32))]).writeto(folder / f"{stem}.bitmap.fits", overwrite=True)
            (folder / f"{stem}.keys.json").write_text(json.dumps(hd))
            tr.append(trec)
        rows.append(dict(HARPNUM=h, T_REC_p=tr[0], T_REC_c=tr[1], set="development"))
    return pd.DataFrame(rows)


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    small = {P.REF: C.REFERENCE}
    with tempfile.TemporaryDirectory() as td:
        dev = synthetic_short(td)
        base = Path(td) / "fits"
        out = Path(td) / "OUT"
        t = time.time()
        meta = run_pairs(dev, base, out, small, ("raw", "balanced"), ("raw", "balanced"), workers=2)
        el = time.time() - t
        Cv = pd.read_csv(out / "CONVERGENCE.csv")
        M = pd.read_csv(out / "MAIN.csv")
        ok("run: both synthetic pairs saved, tables and META written (complete)", meta["status"] == "complete" and meta["pairs_done"] == 2
           and len(M) == 4 and len(Cv) == 4, f"{el:.0f} s")
        okc = Cv[Cv.status == "ok"]
        ok("convergence: 0.03 deg grid aligned with 0.06 deg (2 x 2), C refined with the same area, conservative aggregation",
           len(okc) == 4 and (okc.area_C_fine_rel.abs() < 1e-12).all() and (okc.flux_aggregation_rel < 1e-12).all() and (okc.dt_fine < okc.dt_coarse).all(),
           f"dt {okc.dt_coarse.iloc[0]:.0f} -> {okc.dt_fine.iloc[0]:.0f} s")
        ok("convergence: 0.06 deg reference measures equal those of run_pair (same box, same field)", okc.same_as_main.astype(bool).all())
        rc = [c for c in Cv.columns if c.startswith("res_")]
        ok("convergence: residuals recorded (finite) for D, fluxes, centroids, tilt, L2 with their scales; pass/fail is an outcome, "
           "recorded and not required here", {"res_D_g", "res_phi_pos", "res_tilt_deg", "res_L2", "D_scale", "flux_scale", "L2_initial"} <= set(Cv.columns)
           and np.isfinite(okc[rc].to_numpy()).all() and (okc.passes == (okc[rc].max(axis=1) <= TOL)).all(),
           "; ".join(f"{r.HARPNUM}/{r.kind}: " + ", ".join(f"{c[4:]} {r[c]:.1e}" for c in rc) for _, r in okc.iterrows()))
        stamp = {p.name: p.stat().st_mtime_ns for p in (out / "PAIRS").glob("*.json")}
        m2 = run_pairs(dev, base, out, small, ("raw", "balanced"), ("raw", "balanced"), workers=1)
        ok("resume: a rerun skips the saved pairs (files untouched) and rebuilds the same tables",
           stamp == {p.name: p.stat().st_mtime_ns for p in (out / "PAIRS").glob("*.json")} and m2["products_sha256"] == meta["products_sha256"])
        try:
            run_pairs(dev, base, out, small, ("raw",), ("raw",))
            refused = False
        except PermissionError:
            refused = True
        ok("a saved pair with another configuration is refused", refused)
        try:
            run_pairs(dev, base, Path(td) / "OUT2", small, ("raw",), ("raw",), only=[11, 999])
            refused = False
        except PermissionError as exc:
            refused = "999" in str(exc)
        ok("a HARPNUM outside the development set is refused before any map is read", refused and not list((Path(td) / "OUT2/PAIRS").glob("*.json")))
        units = {11: dict(work=1e30), 12: dict(work=1e30)}
        m3 = run_pairs(dev, base, Path(td) / "OUT3", small, ("raw",), ("raw",), deadline=time.time() + 3600, rate=1.0, units=units)
        um = {11: dict(work=1.0, cells=1e6), 12: dict(work=2.0, cells=1e6)}
        run_pairs(dev, base, Path(td) / "OUT4", small, ("raw",), ("raw",), workers=2, units=um, mem_mb=1.5 * est_mb(1e6))
        lg = (Path(td) / "OUT4/progress.log").read_text()
        ok("memory budget: with room for one pair, two workers run the pairs one at a time (largest first)",
           "running [12]" in lg and "running [11]" in lg and "running [11, 12]" not in lg and lg.index("started 12") < lg.index("started 11"))
        ok("deadline: a pair whose estimated cost passes the deadline does not start (partial, resumable)",
           m3["status"] == "partial" and m3["pairs_done"] == 0 and "skip_time" in (Path(td) / "OUT3/progress.log").read_text())
    # gate on the real frozen metadata (no map): passes; a modified sample copy refused
    devr, pr = gate(check_git=False)
    ok("gate: receipt, sampling code, pool and sample products valid; 24 development HARPs (metadata only)", not pr and len(devr) == EXPECTED_DEV, str(pr))
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "S"
        cp.mkdir()
        for f in SAMPLE_DIR.iterdir():
            (cp / f.name).write_bytes(f.read_bytes())
        s = pd.read_csv(cp / "SAMPLE.csv")
        s.loc[s["set"] == "verification", "set"] = "development"
        s.to_csv(cp / "SAMPLE.csv", index=False, lineterminator="\n")
        _, pr2 = gate(cp, check_git=False)
        ok("gate: a sample with verification HARPs moved to development is refused", any("SAMPLE.csv" in x for x in pr2) and any("72 development" in x for x in pr2), str(pr2))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--cost-pilot", action="store_true")
    g.add_argument("--run", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--deadline", help="ISO time: a pair starts only if its estimated cost ends before it")
    ap.add_argument("--rate", type=float, help="seconds per work unit (cells x gap s) before any pair is done (cost pilot)")
    ap.add_argument("--harp", type=int, nargs="*", help="only these development HARPNUMs (others refused)")
    ap.add_argument("--mem-gb", type=float, help="memory budget: a pair starts only if the estimated peak RSS of the running pairs fits")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.cost_pilot:
        return cost_pilot(a.out)
    dev, probs = gate()
    if probs:
        sys.exit("refused: " + "; ".join(probs))
    units = work_units(dev, pd.read_csv(SAMPLE_DIR / "FOOTPRINTS.csv"))
    dl = datetime.fromisoformat(a.deadline).timestamp() if a.deadline else None
    meta = run_pairs(dev, FITS, a.out, P.TRANSPORTS, KINDS, KINDS, workers=a.workers, deadline=dl, rate=a.rate, units=units, only=a.harp,
                     mem_mb=1024 * a.mem_gb if a.mem_gb else None,
                     extra_meta=dict(receipt_sha256=sha(P.FREEZE), sample_meta_sha256=sha(SAMPLE_DIR / "META.json"), set="development"))
    print(json.dumps({k: meta[k] for k in ("status", "pairs_done", "pairs_missing", "convergence_ok", "convergence_passes")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
