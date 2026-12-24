#!/usr/bin/env python3
"""B_phi pilot R2 (note section 6, Eq. 15-17; protocol docs/PROTOCOL_EQ8_BPHI_GRID_R2.md, frozen 24/12/2026): effect of the
synoptic grid at fixed time on the B_phi sign along the 16 bipolar bridges of SHARP_SYNOPTIC.csv. Descriptive, not blind; no
access to the BL efficiency, no tau.

  A  native SHARP Bp, bilinear at the 11 bridge points (20-80 % between the polarity centroids);
  B  the same SHARP record regridded on the synoptic grid (exact overlap of WCS pixel footprints with the cells in Carrington
     longitude x sine latitude, edges refined 1, 2, 4, ..., 1024 segments per side until the summed absolute area change per
     cell < 1e-5 of the cell), bilinear on the synoptic stencil;
  C  the original synoptic map, bilinear on the synoptic stencil (periodic longitude).
Same mask for A, B, C; fewer than 9/11 common points: missing row.

  prechecks   byte reproduction of the historical CSV with the original driver, HARP 1028, units, shapes, quality
  manifest    frozen manifest (paths, ids, times, FITS hashes, metadata, geometries, code, protocol) -> reviews/PILOTA_BPHI_20261224/
  run         measures (refuses without the manifest or if any fingerprint differs)
  selftest    synthetic geometry checks
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import geometry  # noqa: E402

PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_BPHI_GRID_R2.md"
PROTOCOL_SHA = "e31ebfc894890d0b945d88987e04e2fb2287134d08729c3cee58a42038544385"
CSV = ROOT / "results/EQ8_HMI/VECTOR/ORIENTATION/SHARP_SYNOPTIC.csv"
CSV_SHA = "2b93ef7942a3379923497ac28bb0479014a51bad5b2a96ad91f0d7c01434e3d2"
RECEIPT_BRIDGES = ROOT / "docs/PROTOCOL_EQ8_HMI_VECTOR_BRIDGES_FREEZE.json"
BP_DIR = ROOT / "results/EQ8_HMI/VECTOR/ORIENTATION/SHARP_BP"
SHARP = ROOT / "data/sharp/fits"
MAPS = ROOT / "results/EQ8_HMI/VECTOR/PILOT/MAPS"
DRIVER = ROOT / "scripts/eq8_hmi_vector_bridge_check.py"
OUTDIR = ROOT / "reviews/PILOTA_BPHI_20261224"
MANIFEST = OUTDIR / "MANIFEST_BPHI_R2.json"
Q = np.linspace(0.2, 0.8, 11)
MIN_COMMON = 9
COVER_MIN, FINITE_MIN = 0.90, 0.90
REFINE_TOL, REFINE_MAX = 1e-5, 1024
SMALL = 0.1                                          # descriptive flag |median| < 0.1 G (already known)
CARR_EPOCH_JD, CARR_PERIOD = 2398167.4, 27.2753      # Carrington rotation start epoch (CR 1) and synodic period


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def selected():
    return json.loads(RECEIPT_BRIDGES.read_text())["selected"]


def stamp(t_rec):
    return t_rec.replace(".", "").replace(":", "")


def paths(row):
    s = stamp(row["T_REC"])
    base = SHARP / s[:4] / f"hmi.sharp_cea_720s.{row['HARPNUM']}.{s}"
    return dict(br=Path(f"{base}.Br.fits"), keys=Path(f"{base}.keys.json"), bp=BP_DIR / f"Bp_HARP{row['HARPNUM']}.fits",
                bp_meta=BP_DIR / f"Bp_HARP{row['HARPNUM']}_metadata.json", syn=MAPS / f"Bp_CR{row['cr']}.fits")


def synoptic_keys():
    doc = json.loads((MAPS / "BP_JSOC_KEYS.json").read_text())
    fields = [k["name"] for k in doc["keywords"]]
    return {int(r["CAR_ROT"]): r for r in (dict(zip(fields, v)) for v in zip(*(k["values"] for k in doc["keywords"])))}


def read_2d(path):
    with fits.open(path) as h:
        data, = [x.data for x in h if x.header.get("NAXIS") == 2]
    return data.astype(float)


# ----------------------------------------------------------------------------- bilinear with the positive-weight rule

def bilinear(img, x, y, periodic_x=False):
    """Bilinear value at 0-based pixel coordinates; NaN unless every neighbour with positive weight is finite."""
    ny, nx = img.shape
    out = np.full(len(x), np.nan)
    for i, (xx, yy) in enumerate(zip(x, y)):
        x0, y0 = int(np.floor(xx)), int(np.floor(yy))
        fx, fy = xx - x0, yy - y0
        acc, ok = 0.0, True
        for dx, wx in ((0, 1 - fx), (1, fx)):
            for dy, wy in ((0, 1 - fy), (1, fy)):
                w = wx * wy
                if w <= 0:
                    continue
                xi, yi = x0 + dx, y0 + dy
                if periodic_x:
                    xi %= nx
                if not (0 <= xi < nx and 0 <= yi < ny) or not np.isfinite(img[yi, xi]):
                    ok = False
                    break
                acc += w * img[yi, xi]
            if not ok:
                break
        if ok:
            out[i] = acc
    return out


def stencil(x, y, nx, periodic_x=True):
    """Cells with positive weight in the bilinear stencil of each point."""
    cells = []
    for xx, yy in zip(x, y):
        x0, y0 = int(np.floor(xx)), int(np.floor(yy))
        fx, fy = xx - x0, yy - y0
        c = set()
        for dx, wx in ((0, 1 - fx), (1, fx)):
            for dy, wy in ((0, 1 - fy), (1, fy)):
                if wx * wy > 0:
                    c.add(((x0 + dx) % nx if periodic_x else x0 + dx, y0 + dy))
        cells.append(c)
    return cells


# ----------------------------------------------------------------------------- geometry of the synoptic grid

class SynGrid:
    def __init__(self, keys, shape):
        self.ny, self.nx = shape
        self.crval1, self.crpix1, self.cdelt1 = float(keys["CRVAL1"]), float(keys["CRPIX1"]), float(keys["CDELT1"])
        self.crval2, self.crpix2, self.cdelt2 = float(keys["CRVAL2"]), float(keys["CRPIX2"]), float(keys["CDELT2"])
        if keys["CTYPE2"] != "CRLT-CEA" or keys["CUNIT2"] != "Sine Latitude" or keys["CUNIT1"] != "degree":
            raise SystemExit("B_phi stopped: unexpected synoptic geometry")

    def xy(self, lon, lat):
        """0-based pixel coordinates (as eq8_hmi_vector_orientation.bridges, before the halo shift)."""
        phi = (np.asarray(lon) - self.crval1 + 180) % 360 - 180
        x = (phi / self.cdelt1 + self.crpix1 - 1) % self.nx
        y = (np.sin(np.deg2rad(lat)) - self.crval2) / self.cdelt2 + self.crpix2 - 1
        return x, y

    def cell_box(self, i, j):
        """Cell (column i, row j): longitude centre (deg, mod 360), half width, sine-latitude edges."""
        lon_c = (self.crval1 + (i + 1 - self.crpix1) * self.cdelt1) % 360
        s_c = self.crval2 + (j + 1 - self.crpix2) * self.cdelt2
        return lon_c, abs(self.cdelt1) / 2, s_c - self.cdelt2 / 2, s_c + self.cdelt2 / 2


# ----------------------------------------------------------------------------- polygon clipping

def clip_rect(poly, x0, x1, y0, y1):
    """Sutherland-Hodgman clipping of a polygon (N x 2) by an axis-aligned rectangle."""
    def clip(p, inside, inter):
        out = []
        n = len(p)
        for k in range(n):
            cur, prev = p[k], p[k - 1]
            ci, pi = inside(cur), inside(prev)
            if ci:
                if not pi:
                    out.append(inter(prev, cur))
                out.append(cur)
            elif pi:
                out.append(inter(prev, cur))
        return out

    def ix(a, b, xc):
        t = (xc - a[0]) / (b[0] - a[0])
        return (xc, a[1] + t * (b[1] - a[1]))

    def iy(a, b, yc):
        t = (yc - a[1]) / (b[1] - a[1])
        return (a[0] + t * (b[0] - a[0]), yc)
    p = [tuple(v) for v in poly]
    for inside, inter in ((lambda v: v[0] >= x0, lambda a, b: ix(a, b, x0)), (lambda v: v[0] <= x1, lambda a, b: ix(a, b, x1)),
                          (lambda v: v[1] >= y0, lambda a, b: iy(a, b, y0)), (lambda v: v[1] <= y1, lambda a, b: iy(a, b, y1))):
        if not p:
            return 0.0
        p = clip(p, inside, inter)
    if len(p) < 3:
        return 0.0
    a = np.array(p)
    return float(0.5 * abs(np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1))))


def footprints(w, pix, nseg):
    """WCS footprints of SHARP pixels (list of (px, py)) with nseg segments per side, in (Carrington lon, sin lat)."""
    t = np.arange(nseg) / nseg
    side = [np.column_stack([-0.5 + t, np.full(nseg, -0.5)]), np.column_stack([np.full(nseg, 0.5), -0.5 + t]),
            np.column_stack([0.5 - t, np.full(nseg, 0.5)]), np.column_stack([np.full(nseg, -0.5), 0.5 - t])]
    ring = np.vstack(side)                                       # 4 nseg points around the unit pixel
    P = np.array(pix, float)
    pts = (P[:, None, :] + ring[None]).reshape(-1, 2)
    lon, lat = w.wcs_pix2world(pts[:, 0], pts[:, 1], 0)
    return np.stack([lon.reshape(len(P), -1), np.sin(np.deg2rad(lat)).reshape(len(P), -1)], axis=-1)


def cell_value(w, bp, grid, i, j):
    """Area-weighted mean of SHARP Bp over the synoptic cell (i, j) with the refinement rule; dict with value or reason."""
    lon_c, hw, s0, s1 = grid.cell_box(i, j)
    # candidate SHARP pixels: bounding box of the cell mapped to SHARP pixel space, with a margin
    lons = lon_c + np.array([-hw, hw, hw, -hw, 0, 0, -hw, hw])
    sins = np.array([s0, s0, s1, s1, s0, s1, 0.5 * (s0 + s1), 0.5 * (s0 + s1)])
    px, py = w.wcs_world2pix(lons, np.rad2deg(np.arcsin(np.clip(sins, -1, 1))), 0)
    ny, nx = bp.shape
    xa, xb = int(np.floor(np.nanmin(px))) - 2, int(np.ceil(np.nanmax(px))) + 2
    ya, yb = int(np.floor(np.nanmin(py))) - 2, int(np.ceil(np.nanmax(py))) + 2
    xa, xb, ya, yb = max(xa, 0), min(xb, nx - 1), max(ya, 0), min(yb, ny - 1)
    if xa > xb or ya > yb:
        return dict(value=np.nan, reason="cella fuori dal ritaglio SHARP", N=0, F=0, cover=0.0, finite=0.0, nseg=None)
    pix = [(x, y) for y in range(ya, yb + 1) for x in range(xa, xb + 1)]
    cell_area = 2 * hw * (s1 - s0)
    prev, nseg = None, 1
    while nseg <= REFINE_MAX:
        fp = footprints(w, pix, nseg)
        fp[..., 0] = (fp[..., 0] - lon_c + 180) % 360 - 180            # longitude relative to the cell centre (periodic)
        areas = np.array([clip_rect(f, -hw, hw, s0, s1) for f in fp])
        if prev is not None and np.abs(areas - prev).sum() / cell_area < REFINE_TOL:
            break
        prev, nseg = areas, nseg * 2
    else:
        return dict(value=np.nan, reason="raffinamento non convergente fino a 1024 segmenti", N=None, F=None, cover=None,
                    finite=None, nseg=REFINE_MAX)
    vals = np.array([bp[y, x] for x, y in pix])
    pos = areas > 0
    fin = pos & np.isfinite(vals)
    cover, finite = areas[pos].sum() / cell_area, areas[fin].sum() / cell_area
    rec = dict(N=int(pos.sum()), F=int(fin.sum()), cover=float(cover), finite=float(finite), nseg=int(nseg))
    if cover < COVER_MIN:
        return dict(value=np.nan, reason="area coperta < 90 %", **rec)
    if finite < FINITE_MIN:
        return dict(value=np.nan, reason="area finita < 90 %", **rec)
    return dict(value=float((areas[fin] * vals[fin]).sum() / areas[fin].sum()), reason=None, **rec)


# ----------------------------------------------------------------------------- times

def cm_time_jd(cr, lon):
    """Central-meridian passage of Carrington longitude lon during rotation cr (approximate effective synoptic time)."""
    return CARR_EPOCH_JD + (cr - 1) * CARR_PERIOD + (360.0 - lon % 360) / 360.0 * CARR_PERIOD


def trec_jd(t_rec):
    t = pd.Timestamp(t_rec.replace("_TAI", "").replace(".", "-", 2).replace("_", " "))
    return t.to_julian_date()                                    # TAI, about 37 s from UTC: negligible here


# ----------------------------------------------------------------------------- measures

def measure(row, skeys):
    p = paths(row)
    br, hdr = geometry.read_sharp(p["br"])
    bp = read_2d(p["bp"])
    if bp.shape != br.shape:
        raise SystemExit(f"B_phi stopped: SHARP Br and Bp grids disagree for HARP {row['HARPNUM']}")
    w = WCS(hdr)
    syn = read_2d(p["syn"])
    grid = SynGrid(skeys[row["cr"]], syn.shape)
    dx = (row["lon_neg"] - row["lon_pos"] + 180) % 360 - 180
    lon = row["lon_pos"] + Q * dx
    lat = row["lat_pos"] + Q * (row["lat_neg"] - row["lat_pos"])
    xa, ya = w.wcs_world2pix(lon, lat, 0)
    A = bilinear(bp, xa, ya)
    xs, ys = grid.xy(lon, lat)
    C = bilinear(syn, xs, ys, periodic_x=True)
    cells = stencil(xs, ys, grid.nx)
    need = sorted(set().union(*cells))
    cv = {c: cell_value(w, bp, grid, *c) for c in need}
    Bmap = np.full(syn.shape, np.nan)
    for (i, j), v in cv.items():
        if 0 <= j < grid.ny:
            Bmap[j, i] = v["value"]
    B = bilinear(Bmap, xs, ys, periodic_x=True)
    common = np.isfinite(A) & np.isfinite(B) & np.isfinite(C)
    exp = int(-row["leading_sign"])
    t_sharp = trec_jd(row["T_REC"])
    t_syn = [cm_time_jd(row["cr"], L) for L in lon]
    out = dict(HARPNUM=int(row["HARPNUM"]), cr=int(row["cr"]), cycle=int(row["cycle"]), hemisphere=row["hemisphere"],
               T_REC=row["T_REC"], expected_sign=exp, n_common=int(common.sum()),
               points=[dict(q=float(q), lon=float(lo), lat=float(la), A=_f(a), B=_f(b), C=_f(c), common=bool(m),
                            t_sharp_jd=t_sharp, t_synoptic_effective_jd=None, dt_C_minus_A_days=None,
                            time_reason=("tempi e pesi dei contributi della sinottica non disponibili nei metadati locali: tempo "
                                         "effettivo non documentabile"),
                            t_synoptic_cm_nominal_jd=float(ts), dt_C_minus_A_nominal_days=float(ts - t_sharp))
                       for q, lo, la, a, b, c, m, ts in zip(Q, lon, lat, A, B, C, common, t_syn)],
               cells={f"{i},{j}": dict(v, value=_f(v["value"])) for (i, j), v in cv.items()})
    if common.sum() < MIN_COMMON:
        out.update(missing=True, reason=f"{int(common.sum())}/11 punti comuni (< 9)")
        return out
    for nm, v in (("A", A), ("B", B), ("C", C)):
        med = float(np.median(v[common]))
        out[f"median_{nm}"] = med
        out[f"sign_{nm}"] = ("indeterminato" if med == 0 else ("corretto" if np.sign(med) == exp else "errato"))
        out[f"small_{nm}"] = bool(abs(med) < SMALL)
    out["missing"] = False
    return out


def _f(v):
    return None if not np.isfinite(v) else float(v)


def transitions(rows):
    out = {}
    for cyc in (24, 25):
        rs = [r for r in rows if r["cycle"] == cyc]
        rec = {}
        for a, b in (("A", "B"), ("B", "C")):
            tab = {}
            for r in rs:
                sa = "mancante" if r["missing"] else r[f"sign_{a}"]
                sb = "mancante" if r["missing"] else r[f"sign_{b}"]
                tab[f"{sa}→{sb}"] = tab.get(f"{sa}→{sb}", 0) + 1
            det = [r for r in rs if not r["missing"] and r[f"sign_{a}"] != "indeterminato" and r[f"sign_{b}"] != "indeterminato"]
            ce = sum(1 for r in det if r[f"sign_{a}"] == "corretto" and r[f"sign_{b}"] == "errato")
            ec = sum(1 for r in det if r[f"sign_{a}"] == "errato" and r[f"sign_{b}"] == "corretto")
            rec[f"{a}→{b}"] = dict(table=tab, corretto_to_errato=ce, errato_to_corretto=ec, determined_pairs=len(det),
                                   non_missing=len([r for r in rs if not r["missing"]]), missing=sum(1 for r in rs if r["missing"]))
        rec["counts"] = {m: {s: sum(1 for r in rs if not r["missing"] and r[f"sign_{m}"] == s)
                             for s in ("corretto", "errato", "indeterminato")} for m in "ABC"}
        rec["missing"] = sum(1 for r in rs if r["missing"])
        out[str(cyc)] = rec
    return out


# ----------------------------------------------------------------------------- prechecks, manifest, run, selftest

def prechecks():
    out = {}
    if sha(PROTOCOL) != PROTOCOL_SHA or sha(CSV) != CSV_SHA:
        raise SystemExit("B_phi stopped: protocol or reference CSV differ from the frozen fingerprints")
    tmp = Path("/tmp/bphi_r2_driver_reproduction.csv")
    if tmp.exists():
        tmp.unlink()
    r = subprocess.run([sys.executable, str(DRIVER), "run", "--data", str(BP_DIR), "--out", str(tmp)], cwd=ROOT / "scripts",
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"B_phi stopped: original driver failed: {r.stderr[-2000:]}")
    same = tmp.read_bytes() == CSV.read_bytes()
    out["driver_byte_reproduction"] = bool(same)
    if not same:
        raise SystemExit("B_phi stopped: the original driver does not reproduce SHARP_SYNOPTIC.csv byte by byte")
    ref = pd.read_csv(CSV)
    h = ref[ref.HARPNUM == 1028].iloc[0]
    ok1028 = bool(h.expected_sign == 1 and h.bp_sharp_g > 0 and h.bp_synoptic_g > 0)
    out["harp1028"] = dict(expected_sign=int(h.expected_sign), bp_sharp_g=float(h.bp_sharp_g),
                           bp_synoptic_g=float(h.bp_synoptic_g), ok=ok1028)
    if not ok1028:
        raise SystemExit("B_phi stopped: HARP 1028 check failed")
    skeys = synoptic_keys()
    checks = []
    for row in selected():
        p = paths(row)
        br, hdr = geometry.read_sharp(p["br"])
        bp = read_2d(p["bp"])
        meta = json.loads(p["bp_meta"].read_text())
        mk = {k["name"]: k["values"][0] for k in meta["keywords"]}
        bscale = [s["bscales"][0] for s in meta["segments"] if s["name"] == "Bp"][0]
        k = skeys[row["cr"]]
        rk = json.loads(p["keys"].read_text())
        dims = [sg["dims"][0] for sg in meta["segments"] if sg["name"] == "Bp"][0]
        wkeys = ("CTYPE1", "CTYPE2", "CUNIT1", "CUNIT2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CDELT1", "CDELT2")
        wcs_same = all(str(rk.get(kk)).strip() == str(hdr.get(kk)).strip() or
                       (_num(rk.get(kk)) is not None and _num(hdr.get(kk)) is not None
                        and abs(_num(rk.get(kk)) - _num(hdr.get(kk))) <= 1e-9 * max(1.0, abs(_num(hdr.get(kk)))))
                       for kk in wkeys)
        syn = read_2d(p["syn"])
        syn_geom = bool(syn.shape == (round(2 / float(k["CDELT2"])), round(360 / abs(float(k["CDELT1"]))))
                        and k["CTYPE1"] == "CRLN-CEA" and k["CTYPE2"] == "CRLT-CEA")
        c = dict(HARPNUM=row["HARPNUM"], shapes_equal=bool(bp.shape == br.shape),
                 record_keys_HARPNUM=rk.get("HARPNUM"),
                 bp_dims_metadata=dims, bp_dims_match=bool(dims == f"{br.shape[1]}x{br.shape[0]}"),
                 record_keys_T_REC=rk.get("T_REC"), record_keys_quality=rk.get("QUALITY"), record_keys_bunit=rk.get("BUNIT"),
                 wcs_record_keys_equal_br_header=bool(wcs_same), synoptic_shape=list(syn.shape), synoptic_geometry_ok=syn_geom,
                 bp_record_matches=bool(int(mk["HARPNUM"]) == row["HARPNUM"] and mk["T_REC"] == row["T_REC"]),
                 br_T_REC=hdr.get("T_REC"), br_quality=hdr.get("QUALITY"), bp_bscale=bscale,
                 synoptic_bunit=k["BUNIT"], synoptic_quality=k["QUALITY"], synoptic_cunit2=k["CUNIT2"],
                 sharp_wcs=dict((kk, hdr.get(kk)) for kk in ("CTYPE1", "CTYPE2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2",
                                                             "CDELT1", "CDELT2", "CUNIT1", "CUNIT2")))
        q_ok = (hdr.get("QUALITY") is not None and int(hdr["QUALITY"]) == 0 and rk.get("QUALITY") is not None
                and int(rk["QUALITY"]) == 0 and int(str(k["QUALITY"]), 16) == 0)
        c["quality_ok"] = bool(q_ok)
        c["ok"] = bool(c["shapes_equal"] and c["bp_dims_match"] and c["bp_record_matches"] and c["br_T_REC"] == row["T_REC"]
                       and rk.get("T_REC") == row["T_REC"] and rk.get("HARPNUM") is not None
                       and int(rk["HARPNUM"]) == int(row["HARPNUM"]) and wcs_same and syn_geom and q_ok
                       and k["BUNIT"] == "Mx/cm^2" and k["CUNIT2"] == "Sine Latitude" and hdr.get("CUNIT1") == "degree")
        checks.append(c)
    out["records"] = checks
    out["orientation_convention"] = ("Bp positivo verso ovest in SHARP e nella sinottica (convenzione documentata in "
                                     "docs/PROTOCOL_EQ8_HMI_VECTOR.md, già usata dal driver); atteso −leading_sign; il controllo "
                                     "storico del segno su HARP 1028 è una verifica di coerenza interna, non una verifica fisica "
                                     "indipendente dell'orientazione")
    out["units_note"] = ("SHARP Bp in G per la convenzione della serie hmi.sharp_cea_720s (componenti vettoriali in gauss) già "
                         "usata dal driver storico e da docs/PROTOCOL_EQ8_HMI_VECTOR.md (soglie |Bp| ≥ 25 e 50 G); localmente il "
                         "record non la documenta (BUNIT «Invalid KeyLink»; BSCALE 0,01 è solo un fattore di scala): limite "
                         "dichiarato della verifica. WCS condivisa dai segmenti dello stesso record, documentata con le chiavi del "
                         "record keys.json uguali all'intestazione del Br. Sinottica in Mx/cm² = G (BUNIT delle chiavi JSOC)")
    if not all(c["ok"] for c in checks):
        raise SystemExit("B_phi stopped: record checks failed (see the precheck output)")
    return out


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def census(row):
    """SHARP epochs of the same HARP available locally (metadata census only): primary epoch separated from the others, with
    the segments present locally (Br, Bp)."""
    prim = stamp(row["T_REC"])
    eps = sorted({f.name.split(".")[3] for f in SHARP.glob(f"*/hmi.sharp_cea_720s.{row['HARPNUM']}.*.fits")})
    out = []
    for e in eps:
        segs = [sg for sg in ("Br", "Bp") if (SHARP / e[:4] / f"hmi.sharp_cea_720s.{row['HARPNUM']}.{e}.{sg}.fits").exists()]
        if e == prim and (BP_DIR / f"Bp_HARP{row['HARPNUM']}.fits").exists():
            segs.append("Bp (copia del pilota)")
        out.append(dict(epoch=e, primary=bool(e == prim), segments=segs))
    return out


def manifest(pre):
    skeys = synoptic_keys()
    rows = []
    for row in selected():
        p = paths(row)
        _, hdr = geometry.read_sharp(p["br"])
        rows.append(dict(HARPNUM=row["HARPNUM"], cr=row["cr"], cycle=row["cycle"], hemisphere=row["hemisphere"],
                         T_REC=row["T_REC"], selected_row=row,
                         files={k: dict(path=str(v.relative_to(ROOT)), sha256=sha(v)) for k, v in p.items() if v.exists()},
                         sharp_wcs={k: hdr.get(k) for k in ("CTYPE1", "CTYPE2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2",
                                                            "CDELT1", "CDELT2", "NAXIS1", "NAXIS2", "CAR_ROT", "QUALITY")},
                         synoptic_keys=skeys[row["cr"]], other_local_sharp_epochs=census(row),
                         synoptic_time_note=("il passaggio al meridiano centrale della longitudine (effemeride di Carrington) "
                                             "è solo nominale; tempo effettivo sinottico e Δt C − A restano null perché i tempi e "
                                             "i pesi dei contributi della sinottica non sono nei metadati locali; T_OBS globale "
                                             "insufficiente")))
    m = dict(stage="B_phi R2 manifest", protocol=dict(path=str(PROTOCOL.relative_to(ROOT)), sha256=sha(PROTOCOL)),
             code=dict(path="scripts/eq8_bphi_grid_r2.py", sha256=sha(Path(__file__))),
             driver=dict(path=str(DRIVER.relative_to(ROOT)), sha256=sha(DRIVER)), reference_csv=CSV_SHA,
             synoptic_keys_sha256=sha(MAPS / "BP_JSOC_KEYS.json"), bridges_receipt_sha256=sha(RECEIPT_BRIDGES),
             dependencies=[dict(path=str(q.relative_to(ROOT)), sha256=sha(q)) for q in
                           (ROOT / "scripts/eq8_hmi_vector_orientation.py", ROOT / "python/sharpbl/geometry.py")],
             prechecks=pre, rows=rows)
    with MANIFEST.open("x") as fh:
        fh.write(json.dumps(m, indent=1, default=str, ensure_ascii=False, allow_nan=False) + "\n")
    print("manifest written:", sha(MANIFEST))


def run(out):
    m = json.loads(MANIFEST.read_text())
    if m["code"]["sha256"] != sha(Path(__file__)) or m["protocol"]["sha256"] != sha(PROTOCOL):
        raise SystemExit("B_phi refused: code or protocol differ from the manifest")
    if (m["driver"]["sha256"] != sha(DRIVER) or m["reference_csv"] != sha(CSV) or m["synoptic_keys_sha256"] != sha(MAPS / "BP_JSOC_KEYS.json")
            or m["bridges_receipt_sha256"] != sha(RECEIPT_BRIDGES)
            or any(sha(ROOT / d["path"]) != d["sha256"] for d in m["dependencies"])):
        raise SystemExit("B_phi refused: driver, reference CSV, synoptic keys, bridges receipt or dependencies differ")
    sel = selected()
    if [json.dumps(r, sort_keys=True, default=str) for r in sel] != \
            [json.dumps(r["selected_row"], sort_keys=True, default=str) for r in m["rows"]]:
        raise SystemExit("B_phi refused: the 16 selected rows differ from the manifest")
    for r, row in zip(m["rows"], sel):
        if {k: str(v.relative_to(ROOT)) for k, v in paths(row).items() if v.exists()} != {k: v["path"] for k, v in r["files"].items()}:
            raise SystemExit(f"B_phi refused: paths of HARP {row['HARPNUM']} differ from the manifest")
    for r in m["rows"]:
        for k, v in r["files"].items():
            if sha(ROOT / v["path"]) != v["sha256"]:
                raise SystemExit(f"B_phi refused: {v['path']} differs from the manifest")
    skeys = synoptic_keys()
    rows = [measure(row, skeys) for row in sel]
    res = dict(stage="B_phi R2", manifest_sha256=sha(MANIFEST), rows=rows, transitions=transitions(rows),
               coverage={str(c): dict(N=[int(v["N"]) for r in rows if r["cycle"] == c for v in r["cells"].values()
                                         if v["N"] is not None],
                                      F=[int(v["F"]) for r in rows if r["cycle"] == c for v in r["cells"].values()
                                         if v["F"] is not None],
                                      not_converged=sum(1 for r in rows if r["cycle"] == c for v in r["cells"].values()
                                                        if v["N"] is None),
                                      by_region={str(r["HARPNUM"]): dict(
                                          n_common=r["n_common"], cells=len(r["cells"]),
                                          cells_valid=sum(1 for v in r["cells"].values() if v["reason"] is None),
                                          N=[v["N"] for v in r["cells"].values() if v["N"] is not None],
                                          F=[v["F"] for v in r["cells"].values() if v["F"] is not None],
                                          not_converged=sum(1 for v in r["cells"].values() if v["N"] is None),
                                          losses={rs: sum(1 for v in r["cells"].values() if v["reason"] == rs)
                                                  for rs in sorted({v["reason"] for v in r["cells"].values() if v["reason"]})})
                                          for r in rows if r["cycle"] == c},
                                      reasons={rs: sum(1 for r in rows if r["cycle"] == c for v in r["cells"].values()
                                                       if v["reason"] == rs)
                                               for rs in sorted({v["reason"] for r in rows for v in r["cells"].values()
                                                                 if v["reason"]})})
                         for c in (24, 25)})
    Path(out).write_text(json.dumps(res, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps(res["coverage"], ensure_ascii=False))
    for r in rows:
        print(r["HARPNUM"], r["cycle"], r["n_common"], r.get("reason") or "", "mancante" if r["missing"] else
              " ".join(f"{k}={r['median_' + k]:+.3f} |{abs(r['median_' + k]):.3f}| {r['sign_' + k]}"
                       f"{' (<0,1 G)' if r['small_' + k] else ''}" for k in "ABC"))
    print(json.dumps(res["transitions"], indent=1, ensure_ascii=False))


def selftest():
    # clipping: unit square inside, half outside, rotated square
    sq = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    assert abs(clip_rect(sq, -1, 2, -1, 2) - 1) < 1e-12 and abs(clip_rect(sq, 0.5, 2, -1, 2) - 0.5) < 1e-12
    d = np.array([[0.5, -0.2], [1.2, 0.5], [0.5, 1.2], [-0.2, 0.5]])
    a_full = clip_rect(d, -5, 5, -5, 5)
    assert abs(a_full - 0.98) < 1e-12
    # bilinear positive-weight rule
    img = np.array([[1.0, 2.0], [3.0, np.nan]])
    assert bilinear(img, np.array([0.0]), np.array([0.0]))[0] == 1.0
    assert np.isnan(bilinear(img, np.array([0.5]), np.array([0.5]))[0])
    assert bilinear(img, np.array([0.5]), np.array([0.0]))[0] == 1.5
    # equal-area property: a CEA pixel covers 0.03 deg x 0.03 pi/180 in (lon, sin lat), also for an oblique patch (CRVAL2 != 0),
    # where the refined footprint must converge to the same area
    target = 0.03 * 0.03 * np.pi / 180
    for crval2 in (0.0, 21.741449, -35.0):
        w = WCS(naxis=2)
        w.wcs.ctype = ["CRLN-CEA", "CRLT-CEA"]
        w.wcs.cunit = ["deg", "deg"]
        w.wcs.crval = [97.243248, crval2]
        w.wcs.crpix = [666.5, 325.0]
        w.wcs.cdelt = [0.03, 0.03]
        for pix in ((10, 20), (666, 325), (1300, 640)):
            areas = []
            for nseg in (1, 2, 4, 8, 16):
                fp = footprints(w, [pix], nseg)[0]
                c = fp[:, 0].mean()
                fp[:, 0] = (fp[:, 0] - c + 180) % 360 - 180
                areas.append(clip_rect(fp, -5, 5, -2, 2))
            assert abs(areas[-1] - target) / target < 1e-6, (crval2, pix, areas[-1], target)
            assert abs(areas[-1] - areas[-2]) / target < 1e-5
    print("selftest OK: clipping, positive-weight bilinear, equal-area footprints (also oblique)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "prechecks", "manifest", "run"])
    ap.add_argument("--out", default=str(OUTDIR / "BPHI_R2_RESULTS.json"))
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "prechecks":
        print(json.dumps(prechecks(), indent=1, default=str, ensure_ascii=False))
    elif a.cmd == "manifest":
        manifest(prechecks())
    else:
        run(a.out)


if __name__ == "__main__":
    main()
