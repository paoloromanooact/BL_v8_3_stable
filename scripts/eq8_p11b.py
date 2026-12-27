#!/usr/bin/env python3
"""Equation (8), step P11b-1: choice of the second catalogue next to HMI 03 (Mount Wilson up to 31/12/2009 or MDI of
ARISE v4.0), on metadata and predictors only.

Protocol docs/PROTOCOL_EQ8_P11B_DRAFT.md rev. 3 (Codex ACCETTO at round 3), sections 2 (catalogues, windows, families,
deduplication, R1/C2), 3 (irrevocable choice on the predictors) and 7 (outputs). Note: sections 3, 7.1, 8.1, 9.2-9.7
and 12; eq. (8) in its two forms, (13), (15)-(19), (24). Sections 4-6 (noise diagnosis, synthetic pilot) are NOT
implemented here.

Blindness: every table is opened through an explicit positive list of columns (pandas usecols, or the column letters
A, B, G, H, K, L of the ARISE sheets via eq8_e_power.read_arise); an audit hook refuses to open any data file that is
not in the positive list of inputs (no response, efficiency, dipole, tilt, separate polarity position, individual
sign, residual, response-derived generator or power result is ever opened). The E-b generator (GENERATOR_E_B.json,
derived from responses) is NOT opened by the selector: the P11a native-weight HMI row is left to the separate,
explicitly authorised sub-command `p11a-native-hmi`.

Writes only below /tmp/claude-p11b (dry runs). The frozen modules are imported unchanged.

Run from the BL repository root, with PYTHONDONTWRITEBYTECODE=1 and OPENBLAS_NUM_THREADS=1.
  selftest                                   synthetic checks only (no data file is opened)
  dry1 --out /tmp/claude-p11b/DIR            full P11b-1 design, audit, folds, scores and rule into DIR (no receipt;
                                             adds the counterfactual "MDI physically admissible", dry run only)
  freeze1 --approval TEXT [--out DIR] [--protocol P]
                                             write-once products + FREEZE_P11B1.json into results/EQ8_P11B (default;
                                             protocol docs/PROTOCOL_EQ8_P11B.md) or a test folder below /tmp/claude-p11b
  choose [--out DIR]                         verify the receipt and print the recorded choice (blocking on any
                                             control_match = False and on the fingerprinted E1/H6 proof)
  p11a-native-hmi [--out DIR]                after the freeze, separate process: P11a HMI 03 row at native weights
                                             (opens the E-b generator, checked against the P11a receipt and compared
                                             with results/EQ8_P11A/DESIGN_P11A.csv; mismatch -> stop)

mdi_physically_admissible comes only from the verdict of reviews/AUTONOMA_20261227_P11/P11B1_EQUIVALENZA_E1_H6.md
(fingerprinted); R1 trainings follow rule a of the Codex code review (round 1), to be written in protocol rev. 4.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import sys  # noqa: E402

sys.dont_write_bytecode = True

# ---------------------------------------------------------------------------- read guard (positive list of inputs)
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_GUARD_ROOTS = (_REPO + os.sep, "/storage" + os.sep, "/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots" + os.sep)
_DATA_SUFFIXES = (".csv", ".json", ".jsonl", ".npz", ".npy", ".txt", ".xlsx", ".gz", ".pkl", ".fits", ".parquet", ".h5",
                  ".dat", ".zip")
_ALLOWED_READ = set()                                # absolute paths of the positive input list (filled per sub-command)
OPENED = []                                          # data files actually opened (provenance)


def _read_guard(event, args):
    if event != "open" or not args or isinstance(args[0], int):
        return
    s = os.path.abspath(os.fsdecode(args[0]))
    base = os.path.basename(s).lower()
    if "signed" in base:
        raise PermissionError(f"P11b read guard: no SIGNED file may be opened ({s})")
    if not s.startswith(_GUARD_ROOTS) or not base.endswith(_DATA_SUFFIXES):
        return
    mode = args[1] if len(args) > 1 else "r"
    flags = args[2] if len(args) > 2 else 0
    writing = (isinstance(mode, str) and any(ch in mode for ch in "wax+")) or (isinstance(flags, int) and flags & (
        os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
    if writing:
        return                                       # writes inside the repository are refused by the P11a write guard
    if s not in _ALLOWED_READ:
        raise PermissionError(f"P11b read guard: {s} is not in the positive list of inputs")
    if s not in OPENED:
        OPENED.append(s)


sys.addaudithook(_read_guard)

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import resource  # noqa: E402
import time  # noqa: E402
import unicodedata  # noqa: E402
import zipfile  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_p11a as P11A  # noqa: E402  (write guard; blind_hmi_setup, name_columns, gls_diag, b1_truncated, CUT_2009)
import eq8_arise_match_p0 as M0  # noqa: E402  (HARP P1 primary/both -> P0 coordinates)
import eq8_hmi_r1_prechecks as PC  # noqa: E402  (series, sg, MASKED, CARRINGTON_DAYS)

A = P11A.A                                           # eq8_a_bayes (ROWS_R1, ROWS_C2, aggregation, RESPONSE_COLUMNS)
E = A.E                                              # frozen runner eq8_hmi_r1 (scale sqrt set by eq8_a_bayes)
EB = A.EB                                            # eq8_e_power (read_arise, assign_cycles, ea_series, PREDICTORS)

# ---------------------------------------------------------------------------- constants (protocol sections 2, 3, 7)
PROTOCOL = Path("docs/PROTOCOL_EQ8_P11B_DRAFT.md")
SCRIPT = Path("scripts/eq8_p11b.py")
OUT_ROOT = Path("/tmp/claude-p11b")
MWO_CAT = Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ALL_1974_2012.csv")
MWO_META = ["noaa", "mwo_time_utc", "epoch", "cycle", "lat_flux_weighted_deg", "dpd_lat_deg", "dpd_carrington_lon_deg",
            "dpd_area_msh", "flux_window_mx"]                     # = eq8_b1_mwo.META_COLS (checked)
AREAS = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/SUNSPOT_AREA_HEMI/daily_area.txt")
P10B_FREEZE = Path("results/EQ8_P10B/FREEZE_P10B.json")         # only the key "ref" is used (predictor reference)
P1_NOAA_COLS = ["HARPNUM", "T_REC", "role", "NOAA_ARS"]
MASKED_COLS = ["cr", "hemisphere", "method", "status", "raw_activity_g"]
EA2_COLS = ["cr", "hemisphere", "instrument", "status", "coverage", "T_raw", "T", "Tdot_per_day"]
ARISE_LETTERS = {"A": "CR", "B": "Label", "G": "Lat(whole)", "H": "Lon(whole)", "K": "Flux(pos, Mx)", "L": "Flux(neg, Mx)"}
ARISE_FULL_HEADER = ["CR", "Label", "Lat(pos)", "Lon(pos)", "Lat(neg)", "Lon(neg)", "Lat(whole)", "Lon(whole)",
                     "Area(pos, μHem)", "Area(neg, μHem)", "Flux(pos, Mx)", "Flux(neg, Mx)", "Bmax(G)", "Di (G)", "Df(G)",
                     "Di_bmr(G)", "Df_bmr(G)"]
GENERATOR_EB = Path("results/EQ8_E/POWER_E_B/GENERATOR_E_B.json")  # opened ONLY by p11a-native-hmi

CUT_2009 = P11A.CUT_2009                             # 31/12/2009 included, UTC, on mwo_time_utc
AREA_END_2009 = P11A.AREA_END_2009                   # H6 rule: only CR entirely before 1 Jan 2010
MDI_CR = (1909, 2096)
SWITCH_CR = 2097
MWO_CYCLES = (21, 22, 23, 24)
MDI_CYCLES = (23, 24)
B0_DLAT, B0_DLON = 5.0, 15.0                         # B0 tolerances (deg)
SG_W = 7
SERIES = {"HMI": "HMI:MASKED_ACTIVITY.source_mask.raw_activity_g", "MWO": "MWO:H6_daily_area.cut_2010-01-01",
          "MDI": "MDI:E-a2.T_raw.MDI_rows"}                # series identifier of every SG support (point 5)
SG_HALF = SG_W // 2
BLOCK_LEN, BLOCK_MIN_REM = 12, 6
GUARD_CR = 7
RANK_TOL = 1e-10
MIN_CELLS, MIN_BLOCKS, MIN_CELLS_HEMI = 100, 8, 30
Q_REL_TOL = 1e-12                                    # Q > 0 means Q > 1e-12 * z'z (numerical zero of an exact fit)
MARGIN = 1.20
YEAR = 365.25
# P11a section 6 values of the Mount Wilson cut: results/EQ8_P11A/DESIGN_P11A.csv of the frozen P11a run (27/12/2026,
# identical to the dry run /tmp/claude-p11a/dry_r2); written here as constants so that the selector does not open it
P11A_CTRL = {"(i)": dict(n=519, Q=1.4420998975970585e-08, Q0=1.4620650784057103e-08),
             "(ii)": dict(n=519, Q=1.4420998975970585e-08, Q0=1.4620650784057103e-08)}

COLUMNS_READ = {}                                    # file -> dict(read=[...], header=[...], not_read=[...])
NOTES = []


def stop(msg):
    raise SystemExit(f"P11b stopped: {msg}")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def rss_mib():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def allow(*paths):
    for p in paths:
        _ALLOWED_READ.add(os.path.abspath(str(p)))


# ============================================================================ blind readers

def header_csv(path):
    return list(pd.read_csv(path, nrows=0).columns)


def read_cols(path, cols, **kw):
    """Positive column list: the header is checked first (nrows=0), then only `cols` are parsed."""
    hdr = header_csv(path)
    miss = [c for c in cols if c not in hdr]
    if miss:
        stop(f"{path}: columns {miss} absent from the header")
    COLUMNS_READ[str(path)] = dict(read=list(cols), not_read=[c for c in hdr if c not in cols], n_header=len(hdr))
    return pd.read_csv(path, usecols=list(cols), **kw)


def xlsx_header(path):
    """Column letters and names of the header row (row 2) of the first worksheet; no value row is parsed."""
    with zipfile.ZipFile(path) as z:
        strings = [re.sub(r"<[^>]+>", "", s) for s in
                   re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    rows = re.findall(r"<row [^>]*>(.*?)</row>", sheet, re.S, )[:2]
    out = {}
    for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', rows[1], re.S):
        v = re.search(r"<v>(.*?)</v>", body or "")
        v = v.group(1) if v else None
        out[ref] = strings[int(v)] if v is not None and 't="s"' in attrs else v
    return out


def read_arise_blind(path):
    """eq8_e_power.read_arise (columns A, B, G, H, K, L only; (CR, Label) unique within the sheet; X = CR + 1 - lon/360;
    date >= 01/08/1996; Phi = (F_pos + |F_neg|) / 1.36 for CR <= 2096) after checking the header letters."""
    hdr = xlsx_header(path)
    names = [unicodedata.normalize("NFKC", hdr.get(k) or "") for k in sorted(hdr, key=lambda s: (len(s), s))]
    if names != [unicodedata.normalize("NFKC", h) for h in ARISE_FULL_HEADER]:
        stop(f"{path}: unexpected ARISE header {names}")
    if EB.ARISE_COLUMNS != {k: v for k, v in zip(ARISE_LETTERS, ["CR", "Label", "lat", "lon", "fpos", "fneg"])} or \
            [hdr[k] for k in ARISE_LETTERS] != EB.ARISE_HEADER:
        stop("eq8_e_power.read_arise columns differ from the positive list A, B, G, H, K, L")
    COLUMNS_READ[str(path)] = dict(read=[f"{k}:{v}" for k, v in ARISE_LETTERS.items()],
                                   not_read=[f"{k}:{v}" for k, v in hdr.items() if k not in ARISE_LETTERS], n_header=len(hdr),
                                   reader="eq8_e_power.read_arise (regex on sheet1.xml, only the six letters)")
    f = EB.read_arise(path)
    if f.duplicated(["CR", "Label"]).any():
        stop(f"{path}: (CR, Label) not unique")
    f["phi_native_mx"] = f.fpos + f.fneg.abs()
    return f


# ============================================================================ generic tools (also used by the selftest)

class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, i):
        p = self.p
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i

    def union(self, i, j):
        a, b = self.find(i), self.find(j)
        if a != b:
            self.p[max(a, b)] = min(a, b)

    def labels(self):
        return np.array([self.find(i) for i in range(len(self.p))], dtype=int)


def b0_pairs(a, b, dcrs, same=False):
    """Pairs (i, j): same hemisphere, cr_b - cr_a in dcrs, |dlat| <= 5 deg and circular |dlon| <= 15 deg (B0 rule of
    eq8_b1_mwo.families, same arithmetic). a, b: frames with columns cr, hemisphere, lat, lon."""
    by = {}
    bc, bh = b.cr.to_numpy().astype(int), b.hemisphere.to_numpy()
    for j in range(len(b)):
        by.setdefault((int(bc[j]), bh[j]), []).append(j)
    by = {k: np.asarray(v) for k, v in by.items()}
    blat, blon = b.lat.to_numpy(float), b.lon.to_numpy(float)
    ac, ah = a.cr.to_numpy().astype(int), a.hemisphere.to_numpy()
    alat, alon = a.lat.to_numpy(float), a.lon.to_numpy(float)
    I, J = [], []
    for i in range(len(a)):
        for d in dcrs:
            js = by.get((int(ac[i]) + d, ah[i]))
            if js is None:
                continue
            dl = np.abs((alon[i] - blon[js] + 180) % 360 - 180)
            ok = (np.abs(alat[i] - blat[js]) <= B0_DLAT) & (dl <= B0_DLON)
            for j in js[ok]:
                if same and int(j) == i:
                    continue
                I.append(i)
                J.append(int(j))
    return np.asarray(I, int), np.asarray(J, int)


def chain_labels(frame):
    """B0 recurrence chains: connected components over consecutive CR (chains continue across cycle changes)."""
    d = DSU(len(frame))
    i, j = b0_pairs(frame, frame, [-1], same=True)
    for a, b in zip(i, j):
        d.union(a, b)
    return d.labels()


def same_partition(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return len(a) == len(b) and len(set(zip(a.tolist(), b.tolist()))) == len(set(a.tolist())) == len(set(b.tolist()))


def make_blocks(cr_first, cr_last):
    """Consecutive blocks of 12 CR from the first CR; a last remainder shorter than 6 CR is merged with the previous."""
    edges = list(range(int(cr_first), int(cr_last) + 1, BLOCK_LEN))
    rows = [[lo, min(lo + BLOCK_LEN - 1, int(cr_last))] for lo in edges]
    if len(rows) > 1 and rows[-1][1] - rows[-1][0] + 1 < BLOCK_MIN_REM:
        rows[-2][1] = rows[-1][1]
        rows.pop()
    return pd.DataFrame(rows, columns=["lo", "hi"]).rename_axis("block").reset_index()


def block_of(cr, blocks):
    cr = np.asarray(cr)
    out = np.full(len(cr), -1)
    for b, lo, hi in blocks[["block", "lo", "hi"]].itertuples(index=False):
        out[(cr >= lo) & (cr <= hi)] = b
    if (out < 0).any():
        stop("unit outside every block")
    return out


def support_windows(x):
    """The SG(7) windows of the linear interpolation between CR centres n + 0.5 (one window if x is a centre)."""
    x = np.asarray(x, float)
    n0 = np.floor(x - 0.5).astype(int)
    f = x - 0.5 - n0
    two = f != 0
    w1_lo, w1_hi = n0 - SG_HALF, n0 + SG_HALF
    w2_lo = np.where(two, n0 + 1 - SG_HALF, -1)
    w2_hi = np.where(two, n0 + 1 + SG_HALF, -1)
    return dict(w1_lo=w1_lo, w1_hi=w1_hi, w2_lo=w2_lo, w2_hi=w2_hi, sup_lo=w1_lo, sup_hi=np.where(two, w2_hi, w1_hi))


def sg_predictors(src, hemisphere, x):
    """T (SG7 quadratic value) and Tdot (SG7 derivative per day) at fractional CR x with the runner's interpolation
    (eq8_hmi_r1.interp_at) of eq8_hmi_r1_prechecks.sg on the source series `src[h]` (already on the analysis scale,
    consecutive CR, NaN where invalid); support windows and validity of the whole support."""
    n = len(x)
    T, Td, ok = np.full(n, np.nan), np.full(n, np.nan), np.zeros(n, bool)
    sw = support_windows(x)
    for h in ("N", "S"):
        m = np.asarray(hemisphere) == h
        if not m.any():
            continue
        s = src[h]
        T7, R7 = PC.sg(s, SG_W, 0), PC.sg(s, SG_W, 1)
        T[m] = E.interp_at(T7, np.asarray(x)[m])
        Td[m] = E.interp_at(R7, np.asarray(x)[m])
        valid = s.notna()
        for k in np.flatnonzero(m):
            crs = list(range(sw["w1_lo"][k], sw["w1_hi"][k] + 1))
            if sw["w2_lo"][k] >= 0:
                crs += list(range(sw["w2_lo"][k], sw["w2_hi"][k] + 1))
            ok[k] = bool(valid.reindex(crs, fill_value=False).all())
    if not np.array_equal(ok, np.isfinite(T) & np.isfinite(Td)):
        stop("support validity differs from the finiteness of T and Tdot")
    return pd.DataFrame(dict(T=T, Tdot=Td, sup_ok=ok, **sw))


def rank_info(M, names):
    """Rank after normalising the columns to unit Euclidean norm; relative singular values > 1e-10."""
    M = np.asarray(M, float)
    p = M.shape[1]
    if M.shape[0] == 0:
        return dict(rank=0, p=p, full=False, involved=list(names), zero=list(names))
    nrm = np.linalg.norm(M, axis=0)
    zero = [nm for nm, v in zip(names, nrm) if v == 0]
    Mn = M / np.where(nrm > 0, nrm, 1.0)
    s = np.linalg.svd(Mn, compute_uv=False)
    r = int(np.sum(s > RANK_TOL * s[0])) if s.size and s[0] > 0 else 0
    inv = []
    if r < p:
        tol = RANK_TOL * s[0] if s.size and s[0] > 0 else 0
        inv = [nm for j, nm in enumerate(names) if np.linalg.matrix_rank(np.delete(Mn, j, axis=1), tol=tol) == r]
    return dict(rank=r, p=p, full=r == p, involved=inv, zero=zero)


def projection(C, names, t2, z):
    """Q = residual sum of squares of z projected on X = [C, t2] (W = I); Q0 on the cycle x hemisphere intercepts only."""
    X = np.column_stack([C, t2])
    beta = np.linalg.lstsq(X, z, rcond=None)[0]
    r = z - X @ beta
    gi = [j for j, nm in enumerate(names) if nm.startswith("g")]
    G = C[:, gi]
    r0 = z - G @ np.linalg.lstsq(G, z, rcond=None)[0] if gi else z
    return float(r @ r), float(r0 @ r0), r


def q_positive(Q, z):
    return Q > Q_REL_TOL * float(z @ z)


# ============================================================================ composition and levels (section 2)

def composition(cycle, hemisphere, lat_abs, logphi_rel, cycles):
    cols, names = [], []
    for c in cycles:
        for h in ("N", "S"):
            cols.append(((cycle == c) & (hemisphere == h)).astype(float))
            names.append(f"g{c}{h}")
    for c in cycles:
        cols.append((lat_abs - 15.0) * (cycle == c))
        names.append(f"joy{c}")
    cols.append(logphi_rel)
    names.append("logphi")
    C = np.column_stack(cols)
    keep = np.abs(C).sum(axis=0) > 0                 # only categories structurally absent from the whole design
    return C[:, keep], [n for n, k in zip(names, keep) if k], [n for n, k in zip(names, keep) if not k]


def build_c2(reg, cycles, phi_med):
    """C2 = CR x hemisphere cells with >= 3 members; flux weights normalised per cell (A); cycle of maximum flux (tie:
    older cycle, as B1); flux-weighted |lat|; log(mean Phi / Phi_med); regional T^2 and Tdot^2 aggregated with A."""
    key = reg.cr.astype(str) + reg.hemisphere
    memb = reg[key.map(key.value_counts()).to_numpy() >= 3]
    g = memb.assign(wl=memb.phi * memb.lat.abs()).groupby(["cr", "hemisphere"], sort=True)
    cells = g.agg(phi=("phi", "sum"), wl=("wl", "sum"), n=("phi", "size"), mphi=("phi", "mean")).reset_index()
    cyc = memb.groupby(["cr", "hemisphere", "cycle"]).phi.sum().reset_index()
    cyc = cyc.sort_values(["cr", "hemisphere", "phi", "cycle"], ascending=[True, True, False, True])
    cyc = cyc.drop_duplicates(["cr", "hemisphere"]).set_index(["cr", "hemisphere"]).cycle
    cells["cycle"] = cyc.loc[list(zip(cells.cr, cells.hemisphere))].to_numpy()
    cells["lat_w"] = cells.wl / cells.phi
    member = np.full(len(reg), -1)
    ckey = pd.Index(cells.cr.astype(str) + cells.hemisphere)
    member[reg.index.get_indexer(memb.index)] = ckey.get_indexer(memb.cr.astype(str) + memb.hemisphere)
    cells, w = aggregate_cells(cells, reg, member)
    C, names, dropped = composition(cells.cycle.to_numpy(), cells.hemisphere.to_numpy(), cells.lat_w.to_numpy(),
                                    np.log(cells.mphi.to_numpy() / phi_med), cycles)
    return cells, member, C, names, dropped, w


def aggregate_cells(cells, reg, member):
    m = member >= 0
    n = len(cells)
    phi = reg.phi.to_numpy()
    tot = np.bincount(member[m], weights=phi[m], minlength=n)
    w = np.zeros(len(reg))
    w[m] = phi[m] / tot[member[m]]
    cells = cells.copy()
    cells["AT2"] = np.bincount(member[m], weights=w[m] * reg["T"].to_numpy()[m] ** 2, minlength=n)
    cells["ATd2"] = np.bincount(member[m], weights=w[m] * reg["Tdot"].to_numpy()[m] ** 2, minlength=n)
    lo = pd.Series(reg.sup_lo.to_numpy()[m]).groupby(member[m]).min()
    hi = pd.Series(reg.sup_hi.to_numpy()[m]).groupby(member[m]).max()
    if len(lo) != n:
        stop("a C2 cell without members")
    cells["sup_lo"], cells["sup_hi"] = lo.to_numpy().astype(int), hi.to_numpy().astype(int)
    fams = [set() for _ in range(n)]
    for f, k in zip(reg.family.to_numpy()[m], member[m]):
        fams[k].add(f)
    cells["fams"] = [frozenset(f) for f in fams]
    return cells, w


# ============================================================================ folds and admissibility (section 3)

def q_reason(label, Q, z):
    """'' if Q > 1e-12 z'z; otherwise distinguishes an exact zero from a value below the relative threshold."""
    if q_positive(Q, z):
        return ""
    if Q == 0.0:
        return f"{label} = 0 esatto"
    return f"{label} sotto soglia ({label} = {Q:.3e} <= {Q_REL_TOL:g} z'z = {Q_REL_TOL * float(z @ z):.3e})"


def r1_reduction(C, names, train, cycles_present):
    """Rule a (Codex, P11b-1 code review round 1; protocol rev. 4): in an R1 training remove ONLY the cycle x hemisphere
    intercepts of categories absent from the training and the latitude slope of cycles entirely absent."""
    removed = []
    for j, nm in enumerate(names):
        if nm.startswith("g") and not np.any(C[train, j] != 0):
            removed.append(nm)
        elif nm.startswith("joy") and int(nm[3:]) not in cycles_present:
            removed.append(nm)
    return removed


def folds(units, C, names, t2, z, blocks, level, check_counts, reduce_absent=False):
    """Training sets of every block: drop the 7 CR on each side of the test block, every unit whose SG support shares a
    (series, hemisphere, CR) source point with the test supports, every unit sharing a family with the test (C2: whole
    cell). Test units are all kept. Checks in every training with test units: composition and X full rank (relative
    singular values > 1e-10 after normalising the columns); for C2 also >= 100 cells, >= 8 blocks with cells, >= 30 cells
    per hemisphere, Q0 > 0 and Q > 0. R1 (reduce_absent): rule a, i.e. only intercepts of absent categories and slopes of
    absent cycles are removed; any other rank loss is a stop for review; test rows of an absent category are marked
    unpredictable (before any response). Returns the fold rows and, per unit, (predictable, reason) in its test block."""
    cr = units.cr.to_numpy()
    hemi = units.hemisphere.to_numpy()
    cyc = units.cycle.to_numpy()
    blk = units.block.to_numpy()
    slo, shi = units.sup_lo.to_numpy(), units.sup_hi.to_numpy()
    fams = list(units.fams)
    grid0 = int(min(slo.min(), cr.min())) - 1
    grid1 = int(max(shi.max(), cr.max())) + 2
    pred = np.ones(len(units), bool)
    why = np.full(len(units), "", dtype=object)
    rows = []
    for b, lo, hi in blocks[["block", "lo", "hi"]].itertuples(index=False):
        test = blk == b
        base = dict(level=level, block=int(b), cr_lo=int(lo), cr_hi=int(hi), n_test=int(test.sum()))
        if not test.any():
            rows.append(dict(base, n_train=0, evaluable=False, admissible=None, stop_review=False, n_predictable=0,
                             n_unpredictable=0, reason="blocco senza unità di test: escluso dai denominatori"))
            continue
        guard = (cr >= lo - GUARD_CR) & (cr <= hi + GUARD_CR) & ~test
        cover = {}
        for h in ("N", "S"):
            mark = np.zeros(grid1 - grid0 + 1, int)
            for a, e in zip(slo[test & (hemi == h)], shi[test & (hemi == h)]):
                mark[a - grid0:e - grid0 + 1] = 1
            cover[h] = np.concatenate([[0], np.cumsum(mark)])
        shared_sup = np.array([cover[h][e - grid0 + 1] - cover[h][a - grid0] > 0 for h, a, e in zip(hemi, slo, shi)]) & ~test
        tf = frozenset().union(*[fams[i] for i in np.flatnonzero(test)])
        shared_fam = np.array([bool(f & tf) for f in fams]) & ~test
        train = ~test & ~guard & ~shared_sup & ~shared_fam
        r = dict(base, evaluable=True, n_train=int(train.sum()), n_excl_guard=int(guard.sum()),
                 n_excl_support=int(shared_sup.sum()), n_excl_family=int(shared_fam.sum()),
                 n_excl_total=int((guard | shared_sup | shared_fam).sum()),
                 n_excl_support_only=int((shared_sup & ~guard & ~shared_fam).sum()),
                 n_excl_family_only=int((shared_fam & ~guard & ~shared_sup).sum()))
        rc = rank_info(C[train], names)
        rx = rank_info(np.column_stack([C[train], t2[train]]), list(names) + ["T2"])
        r.update(rank_C=rc["rank"], p_C=rc["p"], rank_X=rx["rank"], p_X=rx["p"],
                 rank_involved=" ".join(rx["involved"]), zero_columns=" ".join(rx["zero"]),
                 strict_full_rank=bool(rc["full"] and rx["full"]),
                 n_train_N=int((train & (hemi == "N")).sum()), n_train_S=int((train & (hemi == "S")).sum()),
                 blocks_with_train=int(len(np.unique(blk[train]))))
        # categories (cycle x hemisphere) absent from the training: test units without prediction
        present = set(zip(cyc[train].tolist(), hemi[train].tolist()))
        absent_t = np.array([(c, h) not in present for c, h in zip(cyc, hemi)]) & test
        for i in np.flatnonzero(absent_t):
            pred[i] = False
            why[i] = f"categoria g{cyc[i]}{hemi[i]} assente dall'addestramento del blocco {int(b)}"
        r.update(n_predictable=int((test & ~absent_t).sum()), n_unpredictable=int(absent_t.sum()))
        reasons, stop_review = [], False
        if reduce_absent:
            removed = r1_reduction(C, names, train, set(cyc[train].tolist()))
            keep = [j for j, nm in enumerate(names) if nm not in removed]
            kn = [names[j] for j in keep]
            rcr = rank_info(C[train][:, keep], kn)
            rxr = rank_info(np.column_stack([C[train][:, keep], t2[train]]), kn + ["T2"])
            r.update(removed_columns=" ".join(removed), rank_C_reduced=rcr["rank"], p_C_reduced=rcr["p"],
                     rank_X_reduced=rxr["rank"], p_X_reduced=rxr["p"])
            if not (rcr["full"] and rxr["full"]):
                stop_review = True
                reasons.append(f"arresto per revisione: rango ridotto C {rcr['rank']}/{rcr['p']}, X {rxr['rank']}/{rxr['p']} "
                               f"dopo la rimozione di [{' '.join(removed)}] (colonne: {' '.join(rxr['involved'])})")
        else:
            r.update(removed_columns="", rank_C_reduced=rc["rank"], p_C_reduced=rc["p"], rank_X_reduced=rx["rank"],
                     p_X_reduced=rx["p"])
            if not rc["full"]:
                reasons.append(f"rango composizione {rc['rank']} < {rc['p']} (colonne: {' '.join(rc['involved'])})")
            if not rx["full"]:
                reasons.append(f"rango X {rx['rank']} < {rx['p']}")
        if check_counts:
            if train.sum() < MIN_CELLS:
                reasons.append(f"{int(train.sum())} celle < {MIN_CELLS}")
            if r["blocks_with_train"] < MIN_BLOCKS:
                reasons.append(f"{r['blocks_with_train']} blocchi con celle < {MIN_BLOCKS}")
            for h in ("N", "S"):
                if r[f"n_train_{h}"] < MIN_CELLS_HEMI:
                    reasons.append(f"{r[f'n_train_{h}']} celle {h} < {MIN_CELLS_HEMI}")
            if train.sum() > 0 and rx["full"]:
                Q, Q0, _ = projection(C[train], names, t2[train], z[train])
                r.update(Q_train=Q, Q0_train=Q0)
                reasons += [x for x in (q_reason("Q0", Q0, z[train]), q_reason("Q", Q, z[train])) if x]
        r.update(admissible=not reasons, stop_review=stop_review, reason="; ".join(reasons))
        rows.append(r)
    return rows, pred, why


def design_checks(cat):
    """Full-design checks of section 3 on C2 (W = I, X = [C, A T^2], z = A Tdot^2) and score S = Q 365.25^4 / T*^4."""
    c2 = cat["c2"]
    C, names, cells = c2["C"], c2["names"], c2["cells"]
    t2, z = cells.AT2.to_numpy(), cells.ATd2.to_numpy()
    rc = rank_info(C, names)
    rx = rank_info(np.column_stack([C, t2]), list(names) + ["T2"])
    Q, Q0, r = projection(C, names, t2, z)
    cells["zres2"] = r ** 2
    reasons = []
    if not rc["full"]:
        reasons.append(f"rango composizione C2 {rc['rank']} < {rc['p']} ({' '.join(rc['involved'])})")
    if not rx["full"]:
        reasons.append(f"rango X C2 {rx['rank']} < {rx['p']}")
    if len(cells) < MIN_CELLS:
        reasons.append(f"{len(cells)} celle < {MIN_CELLS}")
    nb = int(cells.block.nunique())
    if nb < MIN_BLOCKS:
        reasons.append(f"{nb} blocchi con celle < {MIN_BLOCKS}")
    nh = cells.hemisphere.value_counts().reindex(["N", "S"], fill_value=0).to_dict()
    for h, v in nh.items():
        if v < MIN_CELLS_HEMI:
            reasons.append(f"{v} celle {h} < {MIN_CELLS_HEMI}")
    reasons += [x for x in (q_reason("Q0", Q0, z), q_reason("Q", Q, z)) if x]
    tstar = cat["ref"]["T_med"]
    S = Q * YEAR ** 4 / tstar ** 4
    share = lambda key: {str(k): float(v / Q) for k, v in cells.groupby(key).zres2.sum().items()} if Q > 0 else {}  # noqa
    fold_c2 = [f for f in cat["folds"] if f["level"] == "C2" and f["evaluable"]]
    fold_r1 = [f for f in cat["folds"] if f["level"] == "R1" and f["evaluable"]]
    bad_c2 = [f for f in fold_c2 if not f["admissible"]]
    stop_r1 = [f for f in fold_r1 if f["stop_review"]]
    strict_r1 = [f for f in fold_r1 if not f["strict_full_rank"]]
    for f in bad_c2:
        reasons.append(f"addestramento C2 blocco {f['block']} ({f['cr_lo']}-{f['cr_hi']}): {f['reason']}")
    reasons_r1 = [f"addestramento R1 blocco {f['block']} ({f['cr_lo']}-{f['cr_hi']}): {f['reason']}" for f in stop_r1]
    strict_r1_txt = [f"addestramento R1 blocco {f['block']} ({f['cr_lo']}-{f['cr_hi']}): rango C {f['rank_C']}/{f['p_C']}, "
                     f"X {f['rank_X']}/{f['p_X']} (colonne nulle: {f['zero_columns']})" for f in strict_r1]
    r1_reduced = [dict(block=f["block"], cr=[f["cr_lo"], f["cr_hi"]], removed=f["removed_columns"],
                       rank_C=[f["rank_C"], f["p_C"]], rank_C_reduced=[f["rank_C_reduced"], f["p_C_reduced"]],
                       rank_X=[f["rank_X"], f["p_X"]], rank_X_reduced=[f["rank_X_reduced"], f["p_X_reduced"]],
                       n_test=f["n_test"], n_predictable=f["n_predictable"], n_unpredictable=f["n_unpredictable"])
                  for f in fold_r1 if f["removed_columns"]]
    nz = np.linalg.norm(np.column_stack([C, t2]), axis=0)
    return dict(
        n_cells=len(cells), n_regions_C2=int((c2["member"] >= 0).sum()), cells_per_hemisphere=nh, blocks_with_cells=nb,
        p=rc["p"], rank_C=rc["rank"], rank_X=rx["rank"], columns=" ".join(names) + " T2", dropped_columns=c2["dropped"],
        Q=Q, Q0=Q0, Q_over_Q0=(Q / Q0 if Q0 > 0 else None), Q_over_n=Q / len(cells), T_star=tstar, S=S,
        S_formula="S = Q * 365.25^4 / T*^4 (Q in unità_T^4/giorno^4, T* in unità_T: S in anni^-4)",
        Q_share_by_cycle=share("cycle"), Q_share_by_block=share("block"), column_norms=nz.tolist(),
        admissible_C2=not reasons, reasons_C2=reasons,
        folds_C2_evaluable=len(fold_c2), folds_C2_admissible=len(fold_c2) - len(bad_c2),
        folds_R1_evaluable=len(fold_r1),
        r1_rule_a_ok=not stop_r1, r1_stop_review=bool(stop_r1), reasons_R1_stop=reasons_r1, r1_reduced_folds=r1_reduced,
        r1_predictable=[int(sum(f["n_predictable"] for f in fold_r1)), int(sum(f["n_test"] for f in fold_r1))],
        r1_strict_full_rank_rev3=not strict_r1, reasons_R1_strict_rev3=strict_r1_txt,
        admissible_strict_rev3=(not reasons) and not strict_r1)


# ============================================================================ choice rule (section 3)

def choice_with_r1(rule, r1_ok):
    """Rule a: a rank loss in an R1 training other than the absent categories stops for review (HMI or the chosen
    catalogue) before the diagnosis; the choice on C2 stays recorded."""
    if rule["choice"] is None:
        return dict(rule, stop_review_R1=False)
    bad = [k for k in ("HMI", rule["choice"]) if not r1_ok[k]]
    if bad:
        return dict(rule, stop_review_R1=True, stop=True,
                    rule=rule["rule"] + f"; arresto per revisione: rango R1 ridotto carente in {', '.join(bad)}")
    return dict(rule, stop_review_R1=False)


def choice_rule(hmi_ok, mwo_ok, mdi_design_ok, S_mwo, S_mdi, mdi_physically_admissible=False):
    """MWO is the default. MDI only if the only admissible candidate or if S_MDI > 1.20 S_MWO. MDI is admissible only with
    the algebraic proof of physical equivalence (parameter, default False). HMI inadmissible or no admissible candidate:
    stop before the responses."""
    mdi_ok = bool(mdi_design_ok and mdi_physically_admissible)
    if not hmi_ok:
        return dict(choice=None, stop=True, rule="HMI 03 inammissibile: arresto prima delle risposte")
    if mwo_ok and mdi_ok:
        if S_mdi > MARGIN * S_mwo:
            return dict(choice="MDI", stop=False, rule=f"entrambi ammissibili e S_MDI > {MARGIN} S_MWO")
        return dict(choice="MWO", stop=False, rule=f"entrambi ammissibili e S_MDI <= {MARGIN} S_MWO: MWO predefinito")
    if mwo_ok:
        return dict(choice="MWO", stop=False, rule="MWO ammissibile, MDI non ammissibile"
                    + ("" if mdi_physically_admissible else " (equivalenza fisica non dimostrata)"))
    if mdi_ok:
        return dict(choice="MDI", stop=False, rule="MDI unico ammissibile")
    return dict(choice=None, stop=True, rule="nessun candidato ammissibile: arresto prima delle risposte")


# ============================================================================ HARPs for the audits

def read_harps():
    """HARP P1 primary/both in P0 coordinates (eq8_arise_match_p0.read_ours, columns OUR_COLUMNS) and their NOAA list."""
    allow(M0.CATALOG)
    hdr = header_csv(M0.CATALOG)
    cols = list(dict.fromkeys(M0.OUR_COLUMNS + P1_NOAA_COLS))
    COLUMNS_READ[str(M0.CATALOG)] = dict(read=cols, not_read=[c for c in hdr if c not in cols], n_header=len(hdr),
                                         reader="eq8_arise_match_p0.read_ours (OUR_COLUMNS) + NOAA_ARS")
    h = M0.read_ours()
    nz = pd.read_csv(M0.CATALOG, usecols=P1_NOAA_COLS)
    nz = nz[nz.role.isin(["primary", "both"])].drop(columns="role")
    h = h.merge(nz, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    h["cr"] = h.CR_syn.astype(int)
    h["hemisphere"] = np.where(h.lat >= 0, "N", "S")
    h["noaa_set"] = [frozenset(int(t) for t in re.findall(r"\d+", str(s))) if str(s) != "MISSING" else frozenset()
                     for s in h.NOAA_ARS]
    return h.reset_index(drop=True)


def noaa_hits(cr, noaa, harps, max_dcr=2):
    """For every row with a numeric NOAA (leading digits), the HARPs carrying that NOAA within +-2 CR."""
    idx = {}
    for k, (s, c) in enumerate(zip(harps.noaa_set, harps.cr)):
        for n in s:
            idx.setdefault(n, []).append((k, int(c)))
    out = []
    for c, s in zip(cr, noaa):
        m = re.match(r"\d+", str(s)) if s is not None else None
        hits = [] if m is None else [k for k, hc in idx.get(int(m.group(0)), []) if abs(hc - int(c)) <= max_dcr]
        out.append(hits)
    return out


# ============================================================================ HMI 03

def hmi_design():
    allow(A.ROWS_R1, A.ROWS_C2, PC.MASKED, P10B_FREEZE)
    hdr = header_csv(A.ROWS_R1)
    if set(P11A.R1_ALLOWED) & (set(A.RESPONSE_COLUMNS) | set(E.RESPONSE_COLUMNS)) or not set(P11A.R1_ALLOWED) <= set(hdr):
        stop("HMI: allowed R1 columns inconsistent")
    r1 = read_cols(A.ROWS_R1, P11A.R1_ALLOWED)
    if r1.duplicated(["HARPNUM", "T_REC"]).any():
        stop("HMI: (HARPNUM, T_REC) not unique")
    lv1, lv2 = E.Level("R1", r1, None), E.Level("C2", r1, None)
    c2 = read_cols(A.ROWS_C2, P11A.C2_ALLOWED)
    if not (np.array_equal(c2.cr.to_numpy(), lv2.cr) and np.array_equal(c2.hemisphere.to_numpy(), lv2.hemisphere)):
        stop("HMI: C2 cells differ from the frozen ROWS_C2 keys")
    ref = E.reference(lv1, r1[["T0", "R7"]])
    p10b = json.loads(P10B_FREEZE.read_text())["ref"]
    if not all(abs(ref[k] - p10b[k]) <= 1e-12 * abs(p10b[k]) for k in p10b):
        stop("HMI: reference differs from P10b")
    # regions in the common frame
    reg = pd.DataFrame(dict(key=r1.HARPNUM.astype(str) + "|" + r1.T_REC, cr=r1.cr, x=r1.x, hemisphere=r1.hemisphere,
                            cycle=r1.cycle, family=r1.family_id, phi=r1.phi_mx, phi_native=r1.phi_mx, lat=r1.lat_mean_deg,
                            T=r1.T0, Tdot=r1.R7))
    # audit of the original SG support with the masked activity series (predictor file)
    act = read_cols(PC.MASKED, MASKED_COLS)
    act = act[act.status == "ok"]
    raw = PC.series(act[act.method == "source_mask"], "raw_activity_g")
    src = {h: E.transform(raw[h]) for h in "NS"}
    P = sg_predictors(src, reg.hemisphere.to_numpy(), reg.x.to_numpy())
    dT = float(np.nanmax(np.abs(P["T"].to_numpy() - reg["T"].to_numpy())))
    dR = float(np.nanmax(np.abs(P["Tdot"].to_numpy() - reg["Tdot"].to_numpy())))
    if not P.sup_ok.all() or dT > 1e-10 or dR > 1e-12:
        stop(f"HMI: frozen T0/R7 not reproduced on a complete support (dT {dT}, dR {dR}, incomplete {int((~P.sup_ok).sum())})")
    for k in ("w1_lo", "w1_hi", "w2_lo", "w2_hi", "sup_lo", "sup_hi", "sup_ok"):
        reg[k] = P[k].to_numpy()
    reg["in_design"] = True
    reg["excluded"] = ""
    reg["sup_series"] = SERIES["HMI"]
    # composition (original HMI: groups 24/25 x N/S, Joy per cycle, log Phi, age), C2 cells of A
    lat1 = r1.lat_mean_deg.abs().to_numpy()
    C1 = lv1.C[:, np.abs(lv1.C).sum(axis=0) > 0]
    n1 = P11A.name_columns(C1, r1, (24, 25), lat1, np.log(r1.phi_mx.to_numpy()), r1.age_days.to_numpy())
    rows2 = lv2.rows
    keep2 = np.abs(lv2.C).sum(axis=0) > 0
    C2 = lv2.C[:, keep2]
    n2 = P11A.name_columns(C2, rows2, (24, 25), (rows2.wl / rows2.phi).to_numpy(), np.log(rows2.mphi.to_numpy()),
                           rows2.age.to_numpy())
    member = np.full(len(reg), -1)
    member[lv2.reg_index] = lv2.member
    cells = pd.DataFrame(dict(cr=rows2.cr, hemisphere=rows2.hemisphere, phi=rows2.phi, n=rows2.n, mphi=rows2.mphi,
                              cycle=rows2.cycle, lat_w=(rows2.wl / rows2.phi)))
    cells, wcell = aggregate_cells(cells, reg, member)
    cells["T2_centre"], cells["Td2_centre"] = c2.T0.to_numpy() ** 2, c2.R7.to_numpy() ** 2   # P11a native cell centre
    cells["sup_series"] = SERIES["HMI"]
    Ad = A.aggregation(lv2, r1.phi_mx.to_numpy())
    W = np.zeros_like(Ad)
    m = member >= 0
    W[member[m], np.flatnonzero(m)] = wcell[m]
    if np.max(np.abs(Ad - W)) > 1e-14 or np.max(np.abs(Ad @ reg["T"].to_numpy() ** 2 - cells.AT2.to_numpy())) > 1e-12:
        stop("HMI: members or flux weights differ from eq8_a_bayes.aggregation")
    return dict(name="HMI", regions=reg, ref=ref, phi_med=float(reg.phi.median()),
                r1=dict(C=C1, names=n1, dropped=[]),
                c2=dict(cells=cells, member=member, C=C2, names=n2, dropped=[], weights=wcell),
                cycles=(24, 25), units=dict(T="√G (T0 del disegno congelato)", Tdot="√G al giorno", phi="Mx (HMI)"),
                info=dict(regions=len(reg), cells_rows_c2=len(c2), max_dT_recomputed=dT, max_dTdot_recomputed=dR,
                          p10b_freeze=dict(path=str(P10B_FREEZE), sha256=sha(P10B_FREEZE),
                                           note="json.loads deserializza l'intero documento; il selettore usa solo la "
                                                "chiave 'ref' (T_med, q1, q3) per il controllo del riferimento"),
                          support="T0/R7 congelati riprodotti da MASKED_ACTIVITY (source_mask) su supporto SG7 completo",
                          cell_cycle="ciclo 'first' della composizione HMI originale (A/P10b)"))


# ============================================================================ Mount Wilson <= 2009

def mwo_frame(c):
    t = pd.to_datetime(c.mwo_time_utc, format="ISO8601")
    c = c[(t >= E_START()) & c.cycle.isin(MWO_CYCLES)].copy()
    t = pd.to_datetime(c.mwo_time_utc, format="ISO8601")
    c["time"] = t.to_numpy()
    c["x"] = ((t.map(pd.Timestamp.to_julian_date) - E.CR_EPOCH_JD) / E.CR_SYNODIC).to_numpy()
    c["cr"] = np.floor(c.x).astype(int)
    c["hemisphere"] = np.where(c.lat_flux_weighted_deg >= 0, "N", "S")
    c["lat"], c["lon"] = c.dpd_lat_deg, c.dpd_carrington_lon_deg
    return c.sort_values(["cr", "noaa"]).reset_index(drop=True)


_B = {}


def B_mod():
    if "B" not in _B:
        import eq8_b1_mwo as B                       # sets runner attributes (scale sqrt, block origin, fast fitting)
        if list(B.META_COLS) != MWO_META or str(B.CAT) != str(MWO_CAT) or B.H.AREAS != AREAS:
            stop("eq8_b1_mwo inputs differ from the P11b positive list")
        _B["B"] = B
    return _B["B"]


def E_START():
    return B_mod().START


def mwo_design(harps):
    B = B_mod()
    allow(MWO_CAT, AREAS)
    raw_cat = read_cols(MWO_CAT, MWO_META, dtype={"noaa": str})
    if raw_cat.noaa.duplicated().any():
        stop("MWO: noaa not unique")
    full = mwo_frame(raw_cat)
    full["chain_full"] = B.families(full)            # B0 on the whole sample: audit of the families across the cut
    cut = full[(full.time <= CUT_2009).to_numpy()].sort_values(["cr", "noaa"]).reset_index(drop=True)
    fam = B.families(cut)                            # B0 rebuilt AFTER the cut (protocol section 2)
    if not same_partition(fam, chain_labels(cut)):
        stop("MWO: B0 chains of eq8_b1_mwo.families and of b0_pairs differ")
    cut["family"] = fam
    # audit against HMI: geometric (same hemisphere, +-1 CR, B0 tolerances) and NOAA (+-2 CR) on the whole chains
    gi, gj = b0_pairs(full, harps, [-1, 0, 1])
    geo = pd.Series(gj, index=gi).groupby(level=0).agg(list)
    nh = noaa_hits(full.cr, full.noaa, harps)
    full["harp_geo"] = [geo.get(i, []) for i in range(len(full))]
    full["harp_noaa"] = nh
    full["post_cut"] = (full.time > CUT_2009).to_numpy()
    comp = []
    for ch, g in full.groupby("chain_full"):
        hg = sorted({harps.HARPNUM.iat[k] for ks in g.harp_geo for k in ks})
        hn = sorted({harps.HARPNUM.iat[k] for ks in g.harp_noaa for k in ks})
        pre = int((~g.post_cut).sum())
        comp.append(dict(catalogue="MWO", component=f"MWO-{ch}", n_nodes=len(g), n_design_candidates=pre,
                         n_post_cut=int(g.post_cut.sum()), cr_min=int(g.cr.min()), cr_max=int(g.cr.max()),
                         hemispheres="".join(sorted(set(g.hemisphere))), cycles=" ".join(map(str, sorted(set(g.cycle)))),
                         contains_hmi_row=False, n_harp_geo=len(hg), harps_geo=" ".join(map(str, hg[:8])),
                         noaa_applicable=True, n_harp_noaa=len(hn), harps_noaa=" ".join(map(str, hn[:8])), n_ambiguous_links=0,
                         excluded=bool(pre and (hg or hn)),
                         reason=("; ".join(x for x in ("HARP entro ±1 CR e tolleranze B0" if hg else "",
                                                        "NOAA comune entro ±2 CR" if hn else "") if x)
                                 if pre and (hg or hn) else "")))
    comp = pd.DataFrame(comp)
    bad = set(comp.loc[comp.excluded, "component"].str.slice(4).astype(int))
    chain_of_cut = full.set_index("noaa").chain_full.reindex(cut.noaa).to_numpy()
    cut["excluded"] = np.where(np.isin(chain_of_cut, list(bad)), "audit HMI (famiglia condivisa)", "")
    # predictors on the area series cut at the H6 rule (only CR entirely before 1 Jan 2010)
    old = B.H.END_DATE
    B.H.END_DATE = AREA_END_2009
    try:
        raw = B.area_raw()
    finally:
        B.H.END_DATE = old
    last = {h: int(s.dropna().index.max()) for h, s in raw.items()}
    first = {h: int(s.dropna().index.min()) for h, s in raw.items()}
    src = {h: E.transform(raw[h]) for h in "NS"}
    P = sg_predictors(src, cut.hemisphere.to_numpy(), cut.x.to_numpy())
    for k in P.columns:
        cut[k] = P[k].to_numpy()
    # native P11a mask (all predictor columns of the runner finite) for the comparison
    Pn = B.Level("R1", cut).predictors(raw)
    native_ok = Pn.notna().all(axis=1).to_numpy()
    if np.nanmax(np.abs(Pn.T0.to_numpy() - cut["T"].to_numpy())) > 1e-12 or \
            np.nanmax(np.abs(Pn[f"R{E.W}"].to_numpy() - cut["Tdot"].to_numpy())) > 1e-14:
        stop("MWO: T0/R7 of the runner not reproduced")
    lost = (cut.excluded == "") & ~cut.sup_ok
    last_h = np.array([last[h] for h in cut.hemisphere])
    first_h = np.array([first[h] for h in cut.hemisphere])
    cut.loc[lost, "excluded"] = np.where((cut.sup_hi > last_h)[lost], "supporto SG7 oltre il taglio",
                                         np.where((cut.sup_lo < first_h)[lost], "supporto SG7 prima della serie",
                                                  "supporto SG7 incompleto (lacuna)"))
    cut["in_design"] = cut.excluded == ""
    reg = cut[cut.in_design].reset_index(drop=True)
    reg = pd.DataFrame(dict(key=reg.noaa, cr=reg.cr, x=reg.x, hemisphere=reg.hemisphere, cycle=reg.cycle.astype(int),
                            family=reg.family, phi=reg.flux_window_mx, phi_native=reg.flux_window_mx,
                            lat=reg.lat_flux_weighted_deg, T=reg["T"], Tdot=reg["Tdot"],
                            **{k: reg[k] for k in ("w1_lo", "w1_hi", "w2_lo", "w2_hi", "sup_lo", "sup_hi", "sup_ok")},
                            time=reg.time, lat_dpd_or_whole=reg.lat, lon_dpd_or_whole=reg.lon))
    reg["sup_series"] = SERIES["MWO"]
    info = dict(rows_from_1976_cycles_21_24=len(full), rows_to_2009=len(cut), rows_post_cut=int(full.post_cut.sum()),
                excluded_audit=int((cut.excluded == "audit HMI (famiglia condivisa)").sum()),
                lost_sg_cut_edge=int((cut.excluded == "supporto SG7 oltre il taglio").sum()),
                lost_sg_gap=int((cut.excluded == "supporto SG7 incompleto (lacuna)").sum()),
                lost_sg_start=int((cut.excluded == "supporto SG7 prima della serie").sum()),
                regions=len(reg), area_series_first_valid_cr=first, area_series_last_valid_cr=last,
                p11a_native_mask_differences=dict(
                    valid_P11b_not_native=int((cut.sup_ok & ~native_ok).sum()),
                    valid_native_not_P11b=int((~cut.sup_ok & native_ok).sum())))
    members = cut.assign(key=cut.noaa, phi=cut.flux_window_mx, phi_native=cut.flux_window_mx,
                         lat=cut.lat_flux_weighted_deg, lat_dpd_or_whole=cut.dpd_lat_deg, lon_dpd_or_whole=cut.dpd_carrington_lon_deg)
    members["sup_series"] = SERIES["MWO"]
    noaa = dict(applicable=True, reason="cifre iniziali di noaa MWO contro NOAA_ARS delle HARP P1, ±2 CR",
                rows_with_numeric_noaa=int(full.noaa.str.match(r"\d").sum()), rows=len(full))
    return reg, members, comp, full, dict(info, noaa=noaa), src


# ============================================================================ MDI of ARISE v4.0

def ea2_mdi():
    allow(EB.PREDICTORS)
    p = read_cols(EB.PREDICTORS, EA2_COLS)
    m = p[p.instrument == "MDI"]
    if m.cr.max() >= SWITCH_CR or (p[p.instrument == "HMI"].cr.min() < SWITCH_CR):
        stop("E-a2: instrument switch not at CR 2097")
    grid = np.arange(MDI_CR[0], MDI_CR[1] + 1)
    src, ref = {}, {}
    for h in "NS":
        g = m[m.hemisphere == h].set_index("cr")
        src[h] = g.T_raw.where(g.status == "ok").reindex(grid)
        ref[h] = g[["T", "Tdot_per_day"]].reindex(grid)
    # reconcile the interior with the local E-a2 series (SG7 recomputed on T_raw within the MDI rows)
    dmax = 0.0
    for h in "NS":
        T7, R7 = PC.sg(src[h], SG_W, 0), PC.sg(src[h], SG_W, 1)
        for mine, theirs in ((T7, ref[h]["T"]), (R7, ref[h]["Tdot_per_day"])):
            if not np.array_equal(np.isfinite(mine.to_numpy()), np.isfinite(theirs.to_numpy())):
                stop(f"E-a2 MDI {h}: finite pattern of the recomputed SG7 differs from the local series")
            ok = np.isfinite(mine.to_numpy())
            dmax = max(dmax, float(np.max(np.abs(mine.to_numpy()[ok] - theirs.to_numpy()[ok]))))
    if dmax > 1e-12:
        stop(f"E-a2 MDI: recomputed SG7 differs from the local series by {dmax}")
    eb_series = {}
    gridb = np.arange(EB.GRID_CR[0], EB.GRID_CR[1] + 1)
    for h in "NS":                                    # = eq8_e_power.ea_series, from the positive-list read
        g = p[p.hemisphere == h].set_index("cr")
        eb_series[h] = dict(T7=g["T"].reindex(gridb), R7=g["Tdot_per_day"].reindex(gridb), raw=g["T_raw"].reindex(gridb))
    return src, eb_series, dict(max_abs_diff_vs_Ea2=dmax, grid=list(MDI_CR),
                     status=m.status.value_counts().to_dict(), unit="T_raw = √A_hmi_g (√G, scala HMI, k = 1,367 di E-a2)")


def mdi_components(prim, allars, harps):
    """Graph of section 2: B0 chains on allARs, links primary <-> allARs (same CR, hemisphere, B0 tolerances, all
    candidates kept), B0 among primaries. Components are flagged if they contain an ARISE HMI row (CR >= 2097) or touch
    a HARP (same hemisphere, +-1 CR, B0 tolerances). ARISE has no NOAA: the NOAA rule is not applicable."""
    nP, nA = len(prim), len(allars)
    d = DSU(nP + nA)
    ia, ja = b0_pairs(allars, allars, [-1], same=True)
    for a, b in zip(ia, ja):
        d.union(nP + a, nP + b)
    ip, jp = b0_pairs(prim, allars, [0])
    for a, b in zip(ip, jp):
        d.union(a, nP + b)
    iq, jq = b0_pairs(prim, prim, [-1], same=True)
    for a, b in zip(iq, jq):
        d.union(a, b)
    lab = d.labels()
    nodes = pd.concat([prim[["CR", "Label", "lat", "lon", "hemisphere"]].assign(sheet="primary"),
                       allars[["CR", "Label", "lat", "lon", "hemisphere"]].assign(sheet="allARs")], ignore_index=True)
    nodes["cr"] = nodes.CR
    nodes["comp"] = lab
    hi, hj = b0_pairs(nodes, harps, [-1, 0, 1])
    geo = pd.Series(hj, index=hi).groupby(level=0).agg(list)
    nodes["harps"] = [geo.get(i, []) for i in range(len(nodes))]
    n_all_of_prim = np.bincount(ip, minlength=nP)
    n_prim_of_all = np.bincount(jp, minlength=nA)
    nodes["n_links"] = np.concatenate([n_all_of_prim, n_prim_of_all])
    comp = []
    for c, g in nodes.groupby("comp"):
        hs = sorted({harps.HARPNUM.iat[k] for ks in g.harps for k in ks})
        hmi_row = bool((g.cr >= SWITCH_CR).any())
        pm = g[(g.sheet == "primary") & (g.cr <= MDI_CR[1]) & (g.cr >= MDI_CR[0])]
        amb = int((g.n_links >= 2).sum())
        exc = bool(len(pm) and (hmi_row or hs))
        comp.append(dict(catalogue="MDI", component=f"MDI-{c}", n_nodes=len(g), n_design_candidates=len(pm),
                         n_post_cut=int((g.cr >= SWITCH_CR).sum()), cr_min=int(g.cr.min()), cr_max=int(g.cr.max()),
                         hemispheres="".join(sorted(set(g.hemisphere))), cycles="",
                         contains_hmi_row=hmi_row, n_harp_geo=len(hs), harps_geo=" ".join(map(str, hs[:8])),
                         noaa_applicable=False, n_harp_noaa=None, harps_noaa="non applicabile (ARISE senza NOAA)",
                         n_ambiguous_links=amb,
                         n_primary=int((g.sheet == "primary").sum()), n_allARs=int((g.sheet == "allARs").sum()),
                         excluded=exc, reason=("; ".join(x for x in ("contiene righe ARISE HMI (CR ≥ 2097)" if hmi_row else "",
                                                                     "HARP entro ±1 CR e tolleranze B0" if hs else "")
                                                         if x) if exc else "")))
    counts = dict(primary_rows=nP, allARs_rows=nA, links_primary_allARs=int(len(ip)), chain_edges_allARs=int(len(ia)),
                  chain_edges_primary=int(len(iq)), primary_without_allARs=int((n_all_of_prim == 0).sum()),
                  primary_with_2plus_allARs=int((n_all_of_prim >= 2).sum()),
                  allARs_with_2plus_primary=int((n_prim_of_all >= 2).sum()),
                  allARs_without_primary=int((n_prim_of_all == 0).sum()), components=int(len(comp)))
    return lab[:nP], pd.DataFrame(comp), counts


def mdi_design(harps, src_info):
    allow(M0.ARISE_MAIN, M0.ARISE_ALL)
    src, eb_series, ea_info = src_info
    prim = read_arise_blind(M0.ARISE_MAIN)
    allars = read_arise_blind(M0.ARISE_ALL)
    mdi_only = prim[prim.CR <= MDI_CR[1]].copy()
    cyc_m, groups = EB.assign_cycles(mdi_only)       # E-b rule on the MDI metadata only (point 12); HMI rows: audit only
    cyc_full, _ = EB.assign_cycles(prim)             # diagnostic: the same rule on the whole primary sheet
    diff = int((~(cyc_m.fillna(-1).to_numpy() == cyc_full.loc[mdi_only.index].fillna(-1).to_numpy())).sum())
    prim["cycle"] = cyc_m.reindex(prim.index)        # NaN for the ARISE HMI rows (CR >= 2097), never in the design
    for f in (prim, allars):
        f["cr"] = f.CR
    comp_of_prim, comp, counts = mdi_components(prim, allars, harps)
    prim["family"] = comp_of_prim
    bad = set(comp.loc[comp.excluded, "component"].str.slice(4).astype(int))
    mdi = prim[(prim.CR >= MDI_CR[0]) & (prim.CR <= MDI_CR[1])].copy()
    mdi["excluded"] = ""
    mdi.loc[mdi.cycle.isna(), "excluded"] = "ciclo ambiguo (E-b)"
    mdi.loc[(mdi.excluded == "") & ~mdi.cycle.isin(MDI_CYCLES), "excluded"] = "ciclo fuori da 23-24"
    mdi.loc[(mdi.excluded == "") & ~(mdi.phi > 0), "excluded"] = "flusso non positivo"
    mdi.loc[(mdi.excluded == "") & mdi.family.isin(bad), "excluded"] = "audit HMI (componente condivisa)"
    P = sg_predictors(src, mdi.hemisphere.to_numpy(), mdi.X.to_numpy())
    for k in P.columns:
        mdi[k] = P[k].to_numpy()
    lost = (mdi.excluded == "") & ~mdi.sup_ok
    mdi.loc[lost, "excluded"] = np.where(mdi.sup_hi[lost] > MDI_CR[1], "supporto SG7 oltre la CR 2096",
                                         np.where(mdi.sup_lo[lost] < MDI_CR[0], "supporto SG7 prima della CR 1909",
                                                  "supporto SG7 incompleto (lacuna)"))
    mdi["in_design"] = mdi.excluded == ""
    # native E-b mask (all runner columns finite with the E-a2 series) for the comparison
    Pn = EB.predictor_table(eb_series, mdi.hemisphere.to_numpy(), mdi.X.to_numpy())
    native_ok = Pn.notna().all(axis=1).to_numpy()
    reg = mdi[mdi.in_design].reset_index(drop=True)
    if len(reg) and int(reg.sup_hi.max()) >= SWITCH_CR:
        stop("MDI: an SG window of the design crosses CR 2097")
    reg = pd.DataFrame(dict(key=reg.CR.astype(str) + "|" + reg.Label.astype(str), cr=reg.CR, x=reg.X,
                            hemisphere=reg.hemisphere, cycle=reg.cycle.astype(int), family=reg.family, phi=reg.phi,
                            phi_native=reg.phi_native_mx, lat=reg.lat, T=reg["T"], Tdot=reg["Tdot"],
                            **{k: reg[k] for k in ("w1_lo", "w1_hi", "w2_lo", "w2_hi", "sup_lo", "sup_hi", "sup_ok")},
                            time=reg.date, lat_dpd_or_whole=reg.lat, lon_dpd_or_whole=reg.lon))
    reg["sup_series"] = SERIES["MDI"]
    ex = mdi.excluded.value_counts().to_dict()
    info = dict(primary_rows_read=len(prim), allARs_rows_read=len(allars), mdi_rows_cr_1909_2096=len(mdi),
                excluded=ex, regions=len(reg),
                phi_nonpositive=int((mdi.excluded == "flusso non positivo").sum()),
                cycle_assignment="E-b assign_cycles sui soli metadati MDI (CR ≤ 2096); righe HMI solo per l'audit",
                cycle_differences_vs_full_sheet=diff, cycle_groups=groups, graph=counts, ea2=ea_info,
                max_support_cr=int(reg.sup_hi.max()) if len(reg) else None,
                eb_native_mask_differences=dict(valid_P11b_not_native=int((mdi.sup_ok & ~native_ok).sum()),
                                                valid_native_not_P11b=int((~mdi.sup_ok & native_ok).sum())),
                flux="Φ = (F_pos + |F_neg|)/1,36 (scala E-b, HMI); unità native Mx MDI in phi_native")
    members = mdi.assign(key=mdi.CR.astype(str) + "|" + mdi.Label.astype(str), cr=mdi.CR, x=mdi.X,
                         phi_native=mdi.phi_native_mx, time=mdi.date, lat_dpd_or_whole=mdi.lat, lon_dpd_or_whole=mdi.lon,
                         sup_series=SERIES["MDI"])
    reason = "ARISE v4.0 non ha colonna NOAA (intestazione A-Q verificata): controllo non applicabile, non eseguito"
    noaa = dict(applicable=False, executed=False, reason=reason,
                sheets={str(M0.ARISE_MAIN.name): dict(applicable=False, reason=reason),
                        str(M0.ARISE_ALL.name): dict(applicable=False, reason=reason)})
    return reg, members, comp, dict(info, noaa=noaa)


# ============================================================================ assembling a candidate

def candidate(name, reg, cycles, units, info, src):
    phi_med = float(reg.phi.median())
    C1, n1, d1 = composition(reg.cycle.to_numpy(), reg.hemisphere.to_numpy(), reg.lat.abs().to_numpy(),
                             np.log(reg.phi.to_numpy() / phi_med), cycles)
    cells, member, C2, n2, d2, wcell = build_c2(reg, cycles, phi_med)
    cen = sg_predictors(src, cells.hemisphere.to_numpy(), cells.cr.to_numpy() + 0.5)   # cell centre (P11a native check)
    cells["T2_centre"], cells["Td2_centre"] = cen["T"].to_numpy() ** 2, cen["Tdot"].to_numpy() ** 2
    cells["sup_series"] = SERIES[name]
    ref = E.reference(SimpleNamespace(cr=reg.cr.to_numpy(), hemisphere=reg.hemisphere.to_numpy()),
                      pd.DataFrame({"T0": reg["T"].to_numpy(), f"R{E.W}": reg["Tdot"].to_numpy()}))
    info = dict(info, cells_without_centre_support=int((~cen.sup_ok).sum()))
    return dict(name=name, regions=reg, ref=ref, phi_med=phi_med, r1=dict(C=C1, names=n1, dropped=d1),
                c2=dict(cells=cells, member=member, C=C2, names=n2, dropped=d2, weights=wcell), cycles=cycles,
                units=units, info=info)


def finish(cat):
    """Blocks, folds (R1 with rule a, C2 strict) and full-design checks."""
    reg, c2 = cat["regions"], cat["c2"]
    blocks = make_blocks(reg.cr.min(), reg.cr.max())
    reg["block"] = block_of(reg.cr, blocks)
    cells = c2["cells"]
    cells["block"] = block_of(cells.cr, blocks)
    reg["fams"] = [frozenset([f]) for f in reg.family]
    rows1, p1, w1 = folds(reg, cat["r1"]["C"], cat["r1"]["names"], reg["T"].to_numpy() ** 2, reg["Tdot"].to_numpy() ** 2,
                          blocks, "R1", check_counts=False, reduce_absent=True)
    rows2, p2, w2 = folds(cells, c2["C"], c2["names"], cells.AT2.to_numpy(), cells.ATd2.to_numpy(), blocks, "C2",
                          check_counts=True)
    reg["r1_predictable"], reg["r1_unpredictable_reason"] = p1, w1
    cells["c2_predictable"], cells["c2_unpredictable_reason"] = p2, w2
    cat.update(blocks=blocks, folds=rows1 + rows2)
    cat["checks"] = design_checks(cat)
    fam = reg.groupby("family")
    cat["family_stats"] = dict(families=int(reg.family.nunique()), families_2plus=int((fam.size() >= 2).sum()),
                               families_cross_cycle=int((fam.cycle.nunique() >= 2).sum()),
                               families_cross_block=int((fam.block.nunique() >= 2).sum()),
                               largest_family=int(fam.size().max()))
    return cat


def cycle24_partial(cat):
    reg, cells = cat["regions"], cat["c2"]["cells"]
    m = reg.cycle == 24
    ch = cat["checks"]
    return dict(regions=int(m.sum()), families=int(reg.family[m].nunique()), cells=int((cells.cycle == 24).sum()),
                regions_in_C2=int(((cat["c2"]["member"] >= 0) & m.to_numpy()).sum()),
                regions_R1_unpredictable=int((m & ~reg.r1_predictable).sum()),
                cr_range=[int(reg.cr[m].min()), int(reg.cr[m].max())] if m.any() else None,
                Q_share_C2=ch["Q_share_by_cycle"].get("24", 0.0))


# ============================================================================ MDI x MWO overlap (tabulated only)

def overlap(mdi, mwo):
    a = mdi.assign(lat=mdi.lat_dpd_or_whole, lon=mdi.lon_dpd_or_whole)
    b = mwo.assign(lat=mwo.lat_dpd_or_whole, lon=mwo.lon_dpd_or_whole)
    i, j = b0_pairs(a, b, [-1, 0, 1])
    t0, t1 = max(a.time.min(), b.time.min()), min(a.time.max(), b.time.max())
    k1 = set(zip(a.cr, a.hemisphere)) & set(zip(b.cr, b.hemisphere))
    d = DSU(len(a) + len(b))
    for p, q in zip(i, j):
        d.union(p, len(a) + q)
    fa = pd.factorize(a.family)[0]
    fb = pd.factorize(b.family)[0]
    for arr, off in ((fa, 0), (fb, len(a))):
        first = {}
        for k, f in enumerate(arr):
            if f in first:
                d.union(first[f], off + k)
            else:
                first[f] = off + k
    lab = d.labels()
    side = np.r_[np.zeros(len(a), int), np.ones(len(b), int)]
    joint = pd.DataFrame(dict(lab=lab, side=side)).groupby("lab").side.agg(["min", "max"])
    both = joint[(joint["min"] == 0) & (joint["max"] == 1)]
    na = np.bincount(i, minlength=len(a))
    nb = np.bincount(j, minlength=len(b))
    return dict(time_intersection=[str(t0), str(t1)] if t0 <= t1 else None,
                cr_intersection=[int(max(a.cr.min(), b.cr.min())), int(min(a.cr.max(), b.cr.max()))],
                cr_hemisphere_common_R1=len(k1), geometric_pairs=int(len(i)), mdi_rows_matched=int((na > 0).sum()),
                mwo_rows_matched=int((nb > 0).sum()), mdi_rows_ambiguous=int((na >= 2).sum()),
                mwo_rows_ambiguous=int((nb >= 2).sum()), joint_components_with_both=int(len(both)),
                rule="stesso emisfero, |ΔCR| ≤ 1, |Δlat| ≤ 5°, |Δlon| circolare ≤ 15° (lat/lon ARISE whole, DPD per MWO); "
                     "componenti = famiglie MDI ∪ famiglie MWO ∪ abbinamenti")


def overlap_cells(mdi_cat, mwo_cat):
    a = set(zip(mdi_cat["c2"]["cells"].cr, mdi_cat["c2"]["cells"].hemisphere))
    b = set(zip(mwo_cat["c2"]["cells"].cr, mwo_cat["c2"]["cells"].hemisphere))
    return len(a & b)


# ============================================================================ P11a reproduction (section 3, MWO cut)

def p11a_mwo_rows():
    B = B_mod()
    E_ = E
    u = "T² = (T/√10)², Ṫ² = (Ṫ/√10)², cella al centro; W = I"

    def names(lv):
        r = lv.rows
        return P11A.name_columns(lv.C, r, B.CYCLES, (r.wl / r.phi).to_numpy(), np.log(r.mphi.to_numpy()))
    lvt, Pt, info = P11A.b1_truncated(B)
    out = [P11A.gls_diag("Mount Wilson C2 ≤ 2009, (i) principale", lvt.C, names(lvt), (Pt.T0.to_numpy() / E_.T_SCALE) ** 2,
                         (Pt[f"R{E_.W}"].to_numpy() / E_.T_SCALE) ** 2, None, str(info), u, "W = I")]
    SB = B.setup()
    lvb, Pb = SB["lv"]["C2"], SB["P"]["C2"]
    t2b, zb = (Pb.T0.to_numpy() / E_.T_SCALE) ** 2, (Pb[f"R{E_.W}"].to_numpy() / E_.T_SCALE) ** 2
    jd = E_.CR_EPOCH_JD + (lvb.rows.cr.to_numpy() + 0.5) * E_.CR_SYNODIC
    m = np.asarray(pd.to_datetime(jd - 2440587.5, unit="D") <= CUT_2009)
    Cm = lvb.C[m]
    keep = np.abs(Cm).sum(axis=0) > 0
    nmb = names(lvb)
    out.append(P11A.gls_diag("Mount Wilson C2 ≤ 2009, (ii) seconda", Cm[:, keep], [n for n, k in zip(nmb, keep) if k],
                             t2b[m], zb[m], None, f"{int(m.sum())} di {len(m)} celle", u, "W = I"))
    for row, key in zip(out, ("(i)", "(ii)")):
        c = P11A_CTRL[key]
        row["control_dry_r2"] = c
        row["control_match"] = bool(row["n"] == c["n"] and abs(row["Q"] - c["Q"]) <= 1e-9 * c["Q"]
                                    and abs(row["Q0"] - c["Q0"]) <= 1e-9 * c["Q0"])
    return out


# ============================================================================ outputs

MEMBER_COLS = ["catalogue", "key", "cr", "x", "hemisphere", "cycle", "family", "phi", "phi_native", "lat",
               "lat_dpd_or_whole", "lon_dpd_or_whole", "T", "Tdot", "sup_series", "w1_lo", "w1_hi", "w2_lo", "w2_hi",
               "sup_lo", "sup_hi", "sup_ok", "in_design", "excluded", "block", "r1_predictable", "r1_unpredictable_reason",
               "c2_cell", "c2_weight"]
DESIGN_COLS = ["catalogue", "level", "cell", "cr", "hemisphere", "cycle", "n", "phi", "mphi", "lat_w", "AT2", "ATd2",
               "T2_centre", "Td2_centre", "block", "sup_series", "sup_lo", "sup_hi", "n_families", "families", "zres2",
               "c2_predictable", "c2_unpredictable_reason"]
AUDIT_COLS = ["catalogue", "component", "n_nodes", "n_primary", "n_allARs", "n_design_candidates", "n_post_cut", "cr_min",
              "cr_max", "hemispheres", "cycles", "contains_hmi_row", "n_harp_geo", "harps_geo", "noaa_applicable",
              "n_harp_noaa", "harps_noaa", "n_ambiguous_links", "excluded", "reason"]
FOLD_COLS = ["catalogue", "level", "block", "cr_lo", "cr_hi", "evaluable", "n_test", "n_predictable", "n_unpredictable",
             "n_train", "n_excl_guard", "n_excl_support", "n_excl_family", "n_excl_total", "n_excl_support_only",
             "n_excl_family_only", "rank_C", "p_C", "rank_X", "p_X", "strict_full_rank", "removed_columns",
             "rank_C_reduced", "p_C_reduced", "rank_X_reduced", "p_X_reduced", "rank_involved", "zero_columns",
             "n_train_N", "n_train_S", "blocks_with_train", "Q_train", "Q0_train", "admissible", "stop_review", "reason"]
PRODUCTS = ("CHOICE.json", "DESIGN.csv", "MEMBERS.csv", "MATCH_AUDIT.csv", "FOLDS.csv")
S_DECLARATION = ("S = Q·365,25⁴/T*⁴ confronta proxy diversi (HMI: campo magnetico; MWO: aree emisferiche; MDI: campo "
                 "magnetico E-a2). È invariante a un cambio di scala moltiplicativo di T, ma la trasformazione da area a "
                 "campo può cambiare forma temporale e derivata: il rapporto misura la leva dei disegni alle rispettive "
                 "scale di riferimento, non la precisione di τ.")
RANK_DECLARATION = ("rango: valori singolari relativi > 1e-10 dopo normalizzazione delle colonne a norma euclidea "
                    "unitaria, per C e per X = [C, A T²], sul disegno completo e in ogni addestramento con test; "
                    "Q > 0 e Q0 > 0 significano > 1e-12 zᵀz (il motivo distingue «zero esatto» da «sotto soglia»)")
R1_RULE = ("regola a (Codex, revisione del codice P11b-1, giro 1; protocollo rev. 4): l'ammissibilità per la scelta si "
           "valuta su C2. In R1, per ogni addestramento, si eliminano esclusivamente le intercette ciclo×emisfero delle "
           "categorie assenti e la pendenza di latitudine dei cicli interamente assenti; rango pieno sulle colonne "
           "residue; ogni altra perdita di rango comporta arresto per revisione. Le righe di test con categoria assente "
           "sono marcate prima delle risposte (r1_predictable = False) e sono escluse da residui, coppie, score e "
           "denominatori fuori blocco; un blocco senza test valutabile non contribuisce allo score del livello; la "
           "stessa maschera vale per entrambi i rumori, tutte le repliche e la procedura selezionata.")


def members_table(cat, members=None):
    reg = cat["regions"]
    w = cat["c2"]["weights"]
    mem = cat["c2"]["member"]
    cells = cat["c2"]["cells"]
    cid = np.where(mem >= 0, [f"{cells.cr.iat[k]}{cells.hemisphere.iat[k]}" if k >= 0 else "" for k in mem], "")
    d = reg.assign(catalogue=cat["name"], c2_cell=cid, c2_weight=np.where(mem >= 0, w, np.nan), in_design=True,
                   excluded="")
    if members is not None:
        rest = members[~members.in_design].assign(catalogue=cat["name"], block=-1, c2_cell="", c2_weight=np.nan,
                                                  r1_predictable=False, r1_unpredictable_reason="fuori dal disegno")
        d = pd.concat([d, rest], ignore_index=True)
    for c in MEMBER_COLS:
        if c not in d.columns:
            d[c] = np.nan
    return d[MEMBER_COLS]


def design_table(cat):
    c = cat["c2"]["cells"]
    return pd.DataFrame(dict(catalogue=cat["name"], level="C2", cell=c.cr.astype(str) + c.hemisphere, cr=c.cr,
                             hemisphere=c.hemisphere, cycle=c.cycle, n=c.n, phi=c.phi, mphi=c.mphi, lat_w=c.lat_w,
                             AT2=c.AT2, ATd2=c.ATd2, T2_centre=c.T2_centre, Td2_centre=c.Td2_centre, block=c.block,
                             sup_series=c.sup_series, sup_lo=c.sup_lo, sup_hi=c.sup_hi,
                             n_families=[len(f) for f in c.fams], families=[" ".join(map(str, sorted(f))) for f in c.fams],
                             zres2=c.zres2, c2_predictable=c.c2_predictable,
                             c2_unpredictable_reason=c.c2_unpredictable_reason))[DESIGN_COLS]


def summary(cat):
    ch = cat["checks"]
    ev = [f for f in cat["folds"] if f["evaluable"]]
    return dict(regions=len(cat["regions"]), cells=ch["n_cells"], regions_in_C2=ch["n_regions_C2"],
                blocks=len(cat["blocks"]), blocks_with_cells=ch["blocks_with_cells"],
                block_table=cat["blocks"].to_dict("records"), families=cat["family_stats"],
                composition_R1=cat["r1"]["names"], composition_R1_dropped=cat["r1"]["dropped"],
                composition_C2=cat["c2"]["names"], composition_C2_dropped=cat["c2"]["dropped"],
                reference=cat["ref"], phi_med=cat["phi_med"], units=cat["units"], checks=ch, info=cat["info"],
                blocks_without_test={lv: [f["block"] for f in cat["folds"] if f["level"] == lv and not f["evaluable"]]
                                     for lv in ("R1", "C2")},
                folds_C2_inadmissible=[f["block"] for f in ev if f["level"] == "C2" and not f["admissible"]],
                folds_R1_stop_review=[f["block"] for f in ev if f["level"] == "R1" and f["stop_review"]],
                folds_R1_not_strict_rev3=[f["block"] for f in ev if f["level"] == "R1" and not f["strict_full_rank"]])


def write_outputs(out, cats, members, audits, choice):
    P11A.write_csv(out / "MEMBERS.csv", pd.concat([members_table(c, m) for c, m in zip(cats, members)],
                                                    ignore_index=True).to_dict("records"), MEMBER_COLS)
    P11A.write_csv(out / "DESIGN.csv", pd.concat([design_table(c) for c in cats], ignore_index=True).to_dict("records"),
                   DESIGN_COLS)
    au = pd.concat(audits, ignore_index=True)
    for c in AUDIT_COLS:
        if c not in au.columns:
            au[c] = np.nan
    P11A.write_csv(out / "MATCH_AUDIT.csv", au[AUDIT_COLS].to_dict("records"), AUDIT_COLS)
    fr = [dict(f, catalogue=c["name"]) for c in cats for f in c["folds"]]
    P11A.write_csv(out / "FOLDS.csv", fr, FOLD_COLS)
    P11A.write_atomic(out / "CHOICE.json", P11A.dumps(choice) + "\n")


# ============================================================================ E1/H6 proof (section 2) and provenance

E1H6_DOC = Path("reviews/AUTONOMA_20261227_P11/P11B1_EQUIVALENZA_E1_H6.md")
PROTOCOL_FROZEN = Path("docs/PROTOCOL_EQ8_P11B.md")
FREEZE_DIR = Path("results/EQ8_P11B")
RECEIPT_NAME = "FREEZE_P11B1.json"
STARTED_NAME = "FREEZE_STARTED_P11B1"
P11A_FREEZE = Path("results/EQ8_P11A/FREEZE_P11A.json")
P11A_DESIGN = Path("results/EQ8_P11A/DESIGN_P11A.csv")
P11A_DESIGN_COLS = ["design", "n", "Q", "Q0", "Q_over_Q0"]


def e1h6_verdict():
    """mdi_physically_admissible from the fingerprinted E1/H6 document: first non-empty line of section '0. Verdetto'.
    'non dimostrata' -> False; 'Equivalenza dimostrata' -> True; anything else stops."""
    text = (Path(_REPO) / E1H6_DOC).read_text()
    if "## 0. Verdetto" not in text:
        stop(f"{E1H6_DOC}: section '0. Verdetto' not found")
    sec = text.split("## 0. Verdetto", 1)[1].split("\n## ", 1)[0]
    first = next((ln.strip() for ln in sec.splitlines() if ln.strip()), "")
    low = first.lower()
    if "non dimostrata" in low:
        ok = False
    elif re.match(r"\*\*equivalenza dimostrata", low):
        ok = True
    else:
        stop(f"{E1H6_DOC}: verdict line not recognised: {first!r}")
    return dict(path=str(E1H6_DOC), sha256=sha(Path(_REPO) / E1H6_DOC), verdict_line=first, mdi_physically_admissible=ok)


def loaded_modules():
    out = {}
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if f and os.path.abspath(f).startswith(_REPO + os.sep):
            out[os.path.relpath(os.path.abspath(f), _REPO)] = sha(f)
    return dict(sorted(out.items()))


def environment():
    import platform
    import scipy
    return dict(python=sys.version, platform=platform.platform(), numpy=np.__version__, pandas=pd.__version__,
                scipy=scipy.__version__, env={k: os.environ.get(k) for k in ("PYTHONDONTWRITEBYTECODE",
                                                                             "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                                                                             "MKL_NUM_THREADS")}, cwd=os.getcwd())


# ============================================================================ the P11b-1 computation (dry1 and freeze1)

def compute(protocol, mode):
    """Design, audit, folds, scores and rule. mode 'dry' adds the counterfactual 'MDI physically admissible' (dry run
    only); mode 'freeze' does not."""
    t_start = time.perf_counter()
    os.chdir(_REPO)
    timings = {}
    t = time.perf_counter()
    hmi = hmi_design()
    timings["hmi"] = time.perf_counter() - t
    t = time.perf_counter()
    harps = read_harps()
    timings["harps"] = time.perf_counter() - t
    t = time.perf_counter()
    mwo_reg, mwo_members, mwo_audit, mwo_full, mwo_info, mwo_src = mwo_design(harps)
    mwo = candidate("MWO", mwo_reg, MWO_CYCLES,
                    dict(T="√(A/100 µhem) (aree emisferiche giornaliere H6, SG7 quadratico)", Tdot="stessa unità al giorno",
                         phi="Mx (flux_window_mx)"), mwo_info, mwo_src)
    timings["mwo"] = time.perf_counter() - t
    t = time.perf_counter()
    src = ea2_mdi()
    mdi_reg, mdi_members, mdi_audit, mdi_info = mdi_design(harps, src)
    mdi = candidate("MDI", mdi_reg, MDI_CYCLES,
                    dict(T="√G scala HMI (E-a2 T_raw = √A_hmi_g, SG7 ricalcolato sulle sole righe MDI)",
                         Tdot="√G al giorno", phi="Mx scala HMI (nativo / 1,36)"), mdi_info, src[0])
    timings["mdi"] = time.perf_counter() - t
    t = time.perf_counter()
    cats = [finish(hmi), finish(mwo), finish(mdi)]
    timings["folds_scores"] = time.perf_counter() - t
    t = time.perf_counter()
    rep = p11a_mwo_rows()
    timings["p11a_reproduction"] = time.perf_counter() - t
    ov = overlap(mdi["regions"], mwo["regions"])
    ov["cr_hemisphere_common_C2"] = overlap_cells(mdi, mwo)
    ov["support_series"] = dict(MDI=SERIES["MDI"], MWO=SERIES["MWO"], shared=False,
                                note="le due serie sorgente dei supporti SG sono distinte (aree H6 contro E-a2 MDI)")
    ch = {c["name"]: c["checks"] for c in cats}
    proof = e1h6_verdict()
    phys = proof["mdi_physically_admissible"]
    r1_ok = {k: ch[k]["r1_rule_a_ok"] for k in ch}
    rule = choice_with_r1(choice_rule(ch["HMI"]["admissible_C2"], ch["MWO"]["admissible_C2"], ch["MDI"]["admissible_C2"],
                                      ch["MWO"]["S"], ch["MDI"]["S"], phys), r1_ok)
    strict = choice_rule(ch["HMI"]["admissible_strict_rev3"], ch["MWO"]["admissible_strict_rev3"],
                         ch["MDI"]["admissible_strict_rev3"], ch["MWO"]["S"], ch["MDI"]["S"], phys)
    rule_rec = dict(rule, mdi_physically_admissible=phys, e1h6_proof=proof, margin=MARGIN,
                    S_ratio_MDI_over_MWO=(ch["MDI"]["S"] / ch["MWO"]["S"] if ch["MWO"]["S"] > 0 else None),
                    strict_reading_rev3=dict(strict, note="lettura letterale della rev. 3 (rango pieno originale anche "
                                                          "negli addestramenti R1): esito registrato, sostituito dalla "
                                                          "regola a"),
                    r1_rule=R1_RULE, rank_declaration=RANK_DECLARATION)
    if mode == "dry":
        rule_rec["counterfactual_dry_only"] = dict(
            choice_rule(ch["HMI"]["admissible_C2"], ch["MWO"]["admissible_C2"], ch["MDI"]["admissible_C2"],
                        ch["MWO"]["S"], ch["MDI"]["S"], True),
            note="ipotesi «MDI fisicamente ammissibile»: solo confronto controfattuale della prova a secco")
    inputs = {os.path.relpath(p, _REPO) if p.startswith(_REPO + os.sep) else p: sha(p) for p in sorted(_ALLOWED_READ)}
    choice = dict(
        step=("P11b-1, prova a secco (solo predittori)" if mode == "dry" else "P11b-1, congelamento (solo predittori)"),
        protocol=str(protocol), protocol_sha256=sha(Path(_REPO) / protocol), script_sha256=sha(Path(__file__)),
        date=time.strftime("%Y-%m-%d %H:%M:%S %Z"), rule=rule_rec, S_declaration=S_DECLARATION,
        catalogues={c["name"]: summary(c) for c in cats},
        cycle24_partial={"MWO": cycle24_partial(mwo), "MDI": cycle24_partial(mdi)},
        overlap_MDI_MWO=ov,
        audit=dict(MWO=dict(components=len(mwo_audit), excluded_components=int(mwo_audit.excluded.sum()),
                            excluded_geo=int((mwo_audit.excluded & (mwo_audit.n_harp_geo > 0)).sum()),
                            excluded_noaa=int((mwo_audit.excluded & (mwo_audit.n_harp_noaa > 0)).sum()),
                            chains_crossing_cut=int(((mwo_audit.n_post_cut > 0) & (mwo_audit.n_design_candidates > 0)).sum()),
                            noaa=mwo_info["noaa"]),
                   MDI=dict(components=len(mdi_audit), excluded_components=int(mdi_audit.excluded.sum()),
                            excluded_hmi_row=int((mdi_audit.excluded & mdi_audit.contains_hmi_row).sum()),
                            excluded_harp=int((mdi_audit.excluded & (mdi_audit.n_harp_geo > 0)).sum()),
                            components_with_ambiguous_links=int((mdi_audit.n_ambiguous_links > 0).sum()),
                            graph=mdi_info["graph"], noaa=mdi_info["noaa"])),
        p11a_reproduction=dict(rows=rep, all_control_match=all(r["control_match"] for r in rep),
                               hmi_native="non eseguito nel selettore: richiede GENERATOR_E_B.json (derivato dalle "
                                          "risposte); sottocomando separato p11a-native-hmi dopo il congelamento"),
        external_calibrations=dict(arise_flux_factor=EB.FACTOR_ARISE, ea2_k_mdi_to_hmi=1.367,
                                   areas="H6: daily_area.txt (SHA registrato in eq8_h6_areas)",
                                   carrington_days_sg=PC.CARRINGTON_DAYS, year_days=YEAR),
        columns_read=COLUMNS_READ, inputs_sha256=inputs, opened=list(OPENED),
        run=dict(seconds=time.perf_counter() - t_start, parts=timings, max_rss_mib=rss_mib()), notes=NOTES)
    return dict(cats=cats, members=[None, mwo_members, mdi_members], audits=[mwo_audit, mdi_audit], choice=choice,
                rule=rule, strict=strict, rep=rep, ov=ov)


def print_summary(res):
    choice = res["choice"]
    for c in res["cats"]:
        ch = c["checks"]
        print(f"{c['name']}: regioni {len(c['regions'])}, famiglie {c['family_stats']['families']}, celle {ch['n_cells']}, "
              f"blocchi {len(c['blocks'])} (con celle {ch['blocks_with_cells']}), p {ch['p']}, rango X {ch['rank_X']}; "
              f"Q {ch['Q']:.6g}, Q0 {ch['Q0']:.6g}, Q/Q0 {ch['Q_over_Q0']:.4f}, T* {ch['T_star']:.6g}, S {ch['S']:.6g}; "
              f"C2 ammissibile {ch['admissible_C2']} ({ch['folds_C2_admissible']}/{ch['folds_C2_evaluable']} "
              f"addestramenti valutabili); R1 regola a {ch['r1_rule_a_ok']}, predizioni R1 potenziali "
              f"{ch['r1_predictable'][0]}/{ch['r1_predictable'][1]}; lettura stretta rev. 3 {ch['admissible_strict_rev3']}")
        for r in ch["reasons_C2"] + ch["reasons_R1_stop"]:
            print("   -", r)
        for r in ch["r1_reduced_folds"]:
            print("   R1 ridotto:", r)
    print("scelta:", res["rule"])
    print("lettura stretta rev. 3:", res["strict"])
    if "counterfactual_dry_only" in choice["rule"]:
        print("controfattuale (solo prova a secco):", choice["rule"]["counterfactual_dry_only"])
    for r in res["rep"]:
        print(f"P11a {r['design']}: n {r['n']}, Q {r['Q']:.10g}, Q0 {r['Q0']:.10g}, Q/Q0 {r['Q_over_Q0']:.6f}, "
              f"riscontro {r['control_match']}")
    print("sovrapposizione MDI-MWO:", {k: v for k, v in res["ov"].items() if k != "rule"})
    print(f"tempo {choice['run']['seconds']:.1f} s, RSS massimo {choice['run']['max_rss_mib']:.0f} MiB")


def check_out(out):
    out = Path(out).resolve()
    if not (out == OUT_ROOT or str(out).startswith(str(OUT_ROOT) + os.sep)):
        stop(f"outputs only below {OUT_ROOT} (got {out})")
    out.mkdir(parents=True, exist_ok=True)
    return out


def dry1(out):
    out = check_out(out)
    res = compute(PROTOCOL, "dry")
    write_outputs(out, res["cats"], res["members"], res["audits"], res["choice"])
    print_summary(res)
    return res


# ============================================================================ freeze1, choose (write-once receipt)

def freeze_target(out):
    """results/EQ8_P11B in the repository (opened for writing only here), or a test folder below /tmp/claude-p11b."""
    out = Path(out) if Path(out).is_absolute() else Path(_REPO) / out
    out = out.resolve()
    if str(out).startswith(_REPO + os.sep):
        if out != (Path(_REPO) / FREEZE_DIR).resolve():
            stop(f"inside the repository the receipt goes only to {FREEZE_DIR}")
        return out, True
    if not (out == OUT_ROOT or str(out).startswith(str(OUT_ROOT) + os.sep)):
        stop(f"test receipts only below {OUT_ROOT}")
    return out, False


def freeze1(approval, out=FREEZE_DIR, protocol=PROTOCOL_FROZEN):
    if not approval or not approval.strip():
        stop("freeze1 requires Gianluca's written approval (--approval)")
    out, in_repo = freeze_target(out)
    protocol = Path(protocol)
    if in_repo and protocol != PROTOCOL_FROZEN:
        stop(f"the repository receipt requires the frozen protocol {PROTOCOL_FROZEN}")
    if not (Path(_REPO) / protocol).is_file():
        stop(f"protocol {protocol} not found")
    if in_repo:
        P11A._WRITE_OK.append(str(out))
    existing = [k for k in (*PRODUCTS, RECEIPT_NAME, STARTED_NAME) if (out / k).exists()]
    if existing:
        stop(f"write-once: {out} already contains {existing}")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / STARTED_NAME, "x") as fh:     # exclusive start marker: two runs cannot both pass
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S %Z") + "\n")
    res = compute(protocol, "freeze")
    if not res["choice"]["p11a_reproduction"]["all_control_match"]:
        stop("P11a reproduction differs from the control values: no freeze")
    write_outputs(out, res["cats"], res["members"], res["audits"], res["choice"])
    allow(*[out / k for k in PRODUCTS])           # the products just written are hashed (read guard inside the repository)
    receipt = dict(
        stage="EQ8_P11B1", approval=approval.strip(), date=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        protocol=dict(path=str(protocol), sha256=sha(Path(_REPO) / protocol)),
        script=dict(path=str(SCRIPT), sha256=sha(Path(__file__))), modules=loaded_modules(),
        inputs_sha256=res["choice"]["inputs_sha256"], columns_read=COLUMNS_READ, environment=environment(),
        products={k: sha(out / k) for k in PRODUCTS}, e1h6_proof=res["choice"]["rule"]["e1h6_proof"],
        choice={k: res["choice"]["rule"][k] for k in ("choice", "stop", "rule", "stop_review_R1",
                                                       "mdi_physically_admissible", "S_ratio_MDI_over_MWO")},
        strict_reading_rev3=res["choice"]["rule"]["strict_reading_rev3"],
        p11a_control_match=[r["control_match"] for r in res["rep"]],
        p10b_freeze_note=res["choice"]["catalogues"]["HMI"]["info"]["p10b_freeze"],
        read_guard="positive list of inputs; data files opened: " + ", ".join(OPENED))
    with open(out / RECEIPT_NAME, "x") as fh:
        fh.write(P11A.dumps(receipt) + "\n")
    print_summary(res)
    print(f"ricevuta scritta: {out / RECEIPT_NAME}")
    return receipt


def verify_receipt(out):
    """Products, script, protocol, inputs and the E1/H6 proof must match the receipt; every P11a control must match."""
    out, _ = freeze_target(out)
    rp = out / RECEIPT_NAME
    allow(rp, *[out / k for k in PRODUCTS])
    if not rp.is_file():
        stop(f"no receipt {rp}")
    r = json.loads(rp.read_text())
    bad = []
    if r.get("stage") != "EQ8_P11B1" or not str(r.get("approval", "")).strip():
        bad.append("stage or approval")
    bad += [f"product {k}" for k, v in r["products"].items() if sha(out / k) != v]
    if sha(Path(__file__)) != r["script"]["sha256"]:
        bad.append("script")
    if sha(Path(_REPO) / r["protocol"]["path"]) != r["protocol"]["sha256"]:
        bad.append("protocol")
    for p, v in r["inputs_sha256"].items():
        q = p if os.path.isabs(p) else os.path.join(_REPO, p)
        allow(q)
        if sha(q) != v:
            bad.append(f"input {p}")
    proof = e1h6_verdict()
    if proof["sha256"] != r["e1h6_proof"]["sha256"] or \
            proof["mdi_physically_admissible"] != r["choice"]["mdi_physically_admissible"]:
        bad.append("E1/H6 proof (fingerprint or verdict)")
    choice = json.loads((out / "CHOICE.json").read_text())
    if not all(r["p11a_control_match"]) or not choice["p11a_reproduction"]["all_control_match"]:
        bad.append("P11a control_match = False")
    if bad:
        stop(f"receipt {rp} not verified: {bad}")
    return r, choice


def choose(out=FREEZE_DIR):
    os.chdir(_REPO)
    r, choice = verify_receipt(out)
    ru = choice["rule"]
    print(P11A.dumps(dict(choice=ru["choice"], stop=ru["stop"], rule=ru["rule"], stop_review_R1=ru["stop_review_R1"],
                          mdi_physically_admissible=ru["mdi_physically_admissible"],
                          e1h6_verdict=ru["e1h6_proof"]["verdict_line"], S_ratio_MDI_over_MWO=ru["S_ratio_MDI_over_MWO"],
                          strict_reading_rev3=ru["strict_reading_rev3"], receipt_date=r["date"])))
    return ru


# ============================================================================ P11a native HMI row (after the freeze)

def p11a_native_hmi(out=FREEZE_DIR):
    """P11a section 6 HMI 03 C2 row at native weights, in a separate process AFTER the irrevocable freeze of the choice:
    the receipt is verified, the E-b generator (derived from responses) must match the P11a receipt, and n, Q, Q0, Q/Q0
    must match results/EQ8_P11A/DESIGN_P11A.csv; a mismatch stops (the choice stays recorded)."""
    os.chdir(_REPO)
    verify_receipt(out)
    out, in_repo = freeze_target(out)
    if in_repo:
        P11A._WRITE_OK.append(str(out))
    if (out / "P11A_NATIVE_HMI.json").exists():
        stop("write-once: P11A_NATIVE_HMI.json exists")
    allow(P11A_FREEZE, P11A_DESIGN)
    f11 = json.loads(P11A_FREEZE.read_text())["sha256"]
    gkey = str(GENERATOR_EB)
    if gkey not in f11 or sha(GENERATOR_EB) != f11[gkey]:
        stop("E-b generator differs from the P11a receipt")
    allow(A.ROWS_R1, A.ROWS_C2, GENERATOR_EB)
    S = P11A.blind_hmi_setup()
    lv2, d2 = S["lv"]["C2"], S["data"]["C2"]
    rows2 = lv2.rows
    keep0 = np.abs(lv2.C).sum(axis=0) > 0
    nm = [n for n, k in zip(P11A.name_columns(lv2.C, rows2, (24, 25), (rows2.wl / rows2.phi).to_numpy(),
                                              np.log(rows2.mphi.to_numpy()), rows2.age.to_numpy()), keep0) if k]
    row = P11A.gls_diag("HMI 03 C2 (celle A/P10b)", d2.C, nm, d2.t2, d2.r ** 2, d2.cov(S["theta"]), "celle C2 di A",
                        "come P11a", "GLS fixed_theta('hmi')")
    ref = read_cols(P11A_DESIGN, P11A_DESIGN_COLS)
    ref = ref[ref.design == row["design"]]
    if len(ref) != 1:
        stop("DESIGN_P11A.csv: HMI 03 row not unique")
    ref = ref.iloc[0]
    match = bool(int(ref.n) == row["n"] and all(abs(float(ref[k]) - row[k]) <= 1e-9 * abs(float(ref[k]))
                                                for k in ("Q", "Q0", "Q_over_Q0")))
    with open(out / "P11A_NATIVE_HMI.json", "x") as fh:
        fh.write(P11A.dumps(dict(row=row, reference={k: (float(ref[k]) if k != "design" else ref[k])
                                                     for k in P11A_DESIGN_COLS}, match=match,
                                 generator_sha256=f11[gkey], opened=OPENED)) + "\n")
    print(row)
    if not match:
        stop("P11a HMI native row not reproduced: the diagnosis is suspended (the choice stays recorded)")


# ============================================================================ selftest (synthetic only)

def selftest():
    _ALLOWED_READ.clear()                            # nothing may be opened
    # 1. blocks: remainder < 6 merged, >= 6 kept
    b = make_blocks(100, 100 + 12 * 3 + 4)
    assert b[["lo", "hi"]].values.tolist() == [[100, 111], [112, 123], [124, 140]], b
    b = make_blocks(100, 100 + 12 * 3 + 5)
    assert b[["lo", "hi"]].values.tolist() == [[100, 111], [112, 123], [124, 135], [136, 141]], b
    assert make_blocks(5, 9)[["lo", "hi"]].values.tolist() == [[5, 9]]
    # 2. support windows: centre -> one window; elsewhere two
    s = support_windows([10.5, 10.7, 10.2])
    assert (s["w1_lo"][0], s["w1_hi"][0], s["w2_lo"][0], s["sup_hi"][0]) == (7, 13, -1, 13)
    assert (s["w1_lo"][1], s["w1_hi"][1], s["w2_lo"][1], s["w2_hi"][1]) == (7, 13, 8, 14)
    assert (s["w1_lo"][2], s["w2_hi"][2]) == (6, 13)
    # 3. SG with a gap and an edge: validity == finiteness; T of a quadratic reproduced exactly; rate per day
    grid = np.arange(0, 31)
    v = pd.Series(1.0 + 0.01 * grid + 0.001 * grid ** 2, index=grid, dtype=float)
    v[20] = np.nan
    src = {"N": v, "S": v}
    x = np.array([5.5, 10.3, 16.4, 17.4, 23.6, 26.4, 27.6, 4.4])
    P = sg_predictors(src, np.array(["N"] * len(x)), x)
    assert P.sup_ok.tolist() == [True, True, True, False, False, True, False, True], P.sup_ok.tolist()
    assert abs(P["T"][1] - (0.2 * v[9] + 0.8 * v[10])) < 1e-12
    assert abs(P["Tdot"][0] - (0.01 + 0.002 * 5.0) / PC.CARRINGTON_DAYS) < 1e-14
    # 4. B0 chains across a cycle change and longitude wrap; eq.-to eq8_b1_mwo.families partition
    f = pd.DataFrame(dict(cr=[100, 101, 102, 103, 103, 101], hemisphere=["N", "N", "N", "N", "S", "N"],
                          lat=[10, 12, 14.5, 18, -10, 10], lon=[359, 3, 10, 12, 359, 200], cycle=[23, 23, 24, 24, 24, 23]))
    lab = chain_labels(f)
    assert lab[0] == lab[1] == lab[2] == lab[3] and len({lab[0], lab[4], lab[5]}) == 3, lab
    B = B_mod()
    g = f.rename(columns={"lat": "dpd_lat_deg", "lon": "dpd_carrington_lon_deg"})
    assert same_partition(B.families(g), lab)
    # 5. duplicated keys are refused by the readers' rule; cycle of maximum flux in C2 (tie: older cycle)
    dup = pd.DataFrame(dict(CR=[1, 1], Label=[3, 3]))
    assert dup.duplicated(["CR", "Label"]).any()
    reg = pd.DataFrame(dict(cr=[50] * 4 + [51] * 3, hemisphere=["N"] * 7, cycle=[23, 23, 24, 24, 23, 24, 24],
                            phi=[1.0, 1.0, 1.5, 0.5, 1.0, 1.5, 1.0], lat=[20, 20, 30, 30, 10, 12, 14], family=range(7),
                            T=np.arange(7.0), Tdot=np.arange(7.0) / 10, sup_lo=[40] * 7, sup_hi=[60] * 7))
    cells, mem, C2, n2, d2, _w = build_c2(reg, (23, 24), 1.0)
    assert cells.cycle.tolist() == [23, 24] and mem.tolist() == [0, 0, 0, 0, 1, 1, 1]
    assert abs(cells.AT2[0] - (1 * 0 + 1 * 1 + 1.5 * 4 + 0.5 * 9) / 4) < 1e-12
    # 6. MDI graph: ambiguous link, unlinked primary, component reaching CR 2097, HARP at +1 CR, HARP at +2 CR
    prim = pd.DataFrame(dict(CR=[2000, 2001, 2095, 2096, 2050, 2060], Label=[1, 1, 1, 1, 1, 1],
                             lat=[10, 11, -20, -21, 15, 25], lon=[100, 102, 50, 52, 200, 300]))
    allars = pd.DataFrame(dict(CR=[2000, 2000, 2001, 2097, 2096], Label=[1, 2, 1, 1, 1],
                               lat=[10, 12, 11, -21, -21], lon=[101, 99, 103, 53, 52]))
    for fr in (prim, allars):
        fr["hemisphere"] = np.where(fr.lat >= 0, "N", "S")
        fr["cr"] = fr.CR
    harps = pd.DataFrame(dict(cr=[2051, 2062], hemisphere=["N", "N"], lat=[16, 25], lon=[205, 300], HARPNUM=[7, 8]))
    comp_of, comp, counts = mdi_components(prim, allars, harps)
    assert counts["primary_with_2plus_allARs"] == 1 and counts["primary_without_allARs"] == 3, counts
    assert comp_of[0] == comp_of[1] and comp_of[2] == comp_of[3]
    exc = {int(k.split("-")[1]): e for k, e in zip(comp.component, comp.excluded)}
    assert exc[comp_of[2]] and exc[comp_of[4]] and not exc[comp_of[0]] and not exc[comp_of[5]], comp
    # 7. NOAA rule: +-2 CR in, 3 CR out; suffix letters ignored
    hn = pd.DataFrame(dict(noaa_set=[frozenset([11100])], cr=[2100]))
    assert noaa_hits([2098, 2097, 2101], ["11100a", "11100", "x"], hn) == [[0], [], []]
    # 8. folds: guard, shared SG support beyond the guard, shared family; rank loss of a cycle present in one block
    n = 160
    rng = np.random.default_rng(0)
    cr = np.repeat(np.arange(1000, 1080), 2)
    units = pd.DataFrame(dict(cr=cr, hemisphere=np.tile(["N", "S"], 80), cycle=np.where(cr >= 1070, 24, 23)))
    units["sup_lo"], units["sup_hi"] = cr - 3, cr + 3
    units.loc[(units.cr == 1004) & (units.hemisphere == "N"), "sup_hi"] = 1009   # support reaching block 1 below its guard
    units["fams"] = [frozenset([i]) for i in range(n)]
    units.at[0, "fams"] = frozenset([999])
    units.at[n - 1, "fams"] = frozenset([999])                  # family shared by the first and the last cell
    blocks = make_blocks(1000, 1079)
    units["block"] = block_of(units.cr, blocks)
    C, names, _ = composition(units.cycle.to_numpy(), units.hemisphere.to_numpy(), 15 + rng.normal(0, 3, n),
                              rng.normal(0, 1, n), (23, 24))
    t2, z = rng.uniform(1, 2, n), rng.uniform(0, 1, n)
    rows, _, _ = folds(units, C, names, t2, z, blocks, "C2", check_counts=True)
    r1 = [r for r in rows if r["block"] == 1][0]
    assert r1["n_excl_guard"] == 28 and r1["n_excl_support_only"] == 1, r1
    r0 = [r for r in rows if r["block"] == 0][0]
    assert r0["n_excl_family_only"] == 1, r0
    last = [r for r in rows if r["block"] == blocks.block.max()][0]
    assert not last["admissible"] and "rango composizione" in last["reason"] and "g24N" in last["reason"], last
    # 8b. rule a on R1: absent category -> columns removed, test rows unpredictable, training passes
    rows, pr, wy = folds(units, C, names, t2, z, blocks, "R1", check_counts=False, reduce_absent=True)
    lastr = [r for r in rows if r["block"] == blocks.block.max()][0]
    assert lastr["admissible"] and not lastr["stop_review"] and not lastr["strict_full_rank"], lastr
    assert set(lastr["removed_columns"].split()) == {"g24N", "g24S", "joy24"}, lastr
    assert lastr["n_predictable"] == 0 and lastr["n_unpredictable"] == lastr["n_test"] == 16, lastr
    assert (~pr).sum() == 16 and "g24S" in wy[-1], (~pr).sum()     # block 5 keeps cycle 24 through CR 1079 (training)
    # 8c. rule a: collinearity between PRESENT columns still stops for review
    lat_c = 15 + rng.normal(0, 3, n)
    Cc, nc, _ = composition(units.cycle.to_numpy(), units.hemisphere.to_numpy(), lat_c,
                            np.where(units.cycle.to_numpy() == 23, lat_c - 15, rng.normal(0, 1, n)), (23, 24))
    rows, _, _ = folds(units, Cc, nc, t2, z, blocks, "R1", check_counts=False, reduce_absent=True)
    lastc = [r for r in rows if r["block"] == blocks.block.max()][0]
    assert lastc["stop_review"] and not lastc["admissible"] and "arresto per revisione" in lastc["reason"], lastc
    assert all(not r["stop_review"] for r in rows if r["evaluable"] and r["block"] < blocks.block.max() - 1), rows
    # 8d. Q reasons: exact zero distinguished from below threshold
    assert q_reason("Q", 0.0, np.ones(3)) == "Q = 0 esatto" and "sotto soglia" in q_reason("Q", 1e-20, np.ones(3))
    # 9. projection: z in the span of X gives Q = 0 (inadmissible); S formula
    zz = C @ rng.normal(size=C.shape[1]) + 0.3 * t2
    Q, Q0, _ = projection(C, names, t2, zz)
    assert not q_positive(Q, zz) and q_positive(Q0, zz)
    assert abs(2.0 * YEAR ** 4 / 3.0 ** 4 - 2.0 * (YEAR / 3.0) ** 4) < 1e-6
    # 10. choice rule
    assert choice_rule(True, True, True, 1.0, 1.3, False)["choice"] == "MWO"
    assert choice_rule(True, True, True, 1.0, 1.3, True)["choice"] == "MDI"
    assert choice_rule(True, True, True, 1.0, 1.2, True)["choice"] == "MWO"
    assert choice_rule(True, False, True, 1.0, 0.1, True)["choice"] == "MDI"
    assert choice_rule(True, False, True, 1.0, 0.1, False)["stop"]
    assert choice_rule(False, True, True, 1.0, 9.0, True)["stop"]
    # 10b. rule a stops for review on HMI or on the chosen catalogue only
    r0 = choice_rule(True, True, False, 1.0, 0.1)
    assert choice_with_r1(r0, {"HMI": True, "MWO": True, "MDI": False})["stop"] is False
    assert choice_with_r1(r0, {"HMI": True, "MWO": False, "MDI": True})["stop_review_R1"]
    # 11. rank helper names the zero column
    ri = rank_info(np.column_stack([np.ones(5), np.zeros(5), np.arange(5.0)]), ["a", "b", "c"])
    assert ri["rank"] == 2 and ri["zero"] == ["b"] and "b" in ri["involved"]
    # 12. read guard: a data file outside the positive list is refused before the operating system is asked
    for probe in (Path(_REPO) / "results/EQ8_P11B_PROBE/REPLICATES_X.csv", Path(_REPO) / "results/x/ROWS_signed.csv"):
        try:
            open(probe)
        except PermissionError:
            pass
        else:
            stop(f"read guard did not refuse {probe}")
    if OPENED:
        stop(f"selftest opened data files {OPENED}")
    print("P11b self-test passed (synthetic only, no data file opened)")


# ============================================================================ command line

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("selftest", "dry1", "freeze1", "choose", "p11a-native-hmi"))
    ap.add_argument("--out", default=None, help="dry1: below /tmp/claude-p11b; freeze1/choose/p11a-native-hmi: "
                                                "results/EQ8_P11B (default) or a test folder below /tmp/claude-p11b")
    ap.add_argument("--approval", default="", help="freeze1: Gianluca's written approval (mandatory)")
    ap.add_argument("--protocol", default=str(PROTOCOL_FROZEN),
                    help="freeze1: frozen protocol (in the repository only docs/PROTOCOL_EQ8_P11B.md)")
    a = ap.parse_args()
    if os.path.abspath(os.getcwd()) != _REPO:
        stop("run from the BL repository root")
    if a.mode == "selftest":
        selftest()
    elif a.mode == "dry1":
        if not a.out:
            stop("dry1 needs --out below /tmp/claude-p11b")
        dry1(a.out)
    elif a.mode == "freeze1":
        freeze1(a.approval, a.out or FREEZE_DIR, a.protocol)
    elif a.mode == "choose":
        choose(a.out or FREEZE_DIR)
    else:
        p11a_native_hmi(a.out or FREEZE_DIR)


if __name__ == "__main__":
    main()
