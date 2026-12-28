"""Programme L, steps L1-L4: SYNTHETIC PART ONLY (pre-freeze draft, cost pilot of L2 section 2b).

Status: DRAFT. Implements the synthetic machinery of docs/PROTOCOL_LOCAL_DQ_L1_DRAFT.md (rev. 2) and
docs/PROTOCOL_LOCAL_DQ_L2_DRAFT.md (rev. 2): synthetic bipole sequences on a CEA grid that follow the real L0 daily design,
measurement with the SAME routines used on observed maps (T, T' from scripts/local_dq_l0.py::field_proxies; d, sin(gamma),
lat, Hale sign, validity from python/sharpbl/measure.py::measure_v84), joint map perturbations, the multiplicative L1 model
y = e_ir q(T, Tdot) G(x, B0) with e_ir profiled per HARP-branch (variable projection), the response injection of L2 section 2,
a self-test and a cost pilot. Every numeric choice in CONFIG is PROVISIONAL (for Codex review) and NOT frozen.

Blindness: no observed response of the daily L sample is read. Allowed inputs (column-whitelist reader, logged with SHA-256):
L0 predictor products (results/LOCAL_DQ_L0: T, T', Tdot, branches, LON, LAT_FWT, ages, NPIX, noise scales), hourly metadata
keywords CRLT_OBS (B0), CRPIX1/2 and CDELT1/2 (grid size, pixel), and, for the level distribution mu, only the column
response_e_mm of the 1,938 regional R1 efficiencies (aggregate signed distribution; no HARP matching).
Seeds: SCRATCH band 962 099 000+ (pilot only; the final band is to be registered before the freeze).

    .venv/bin/python scripts/local_dq_l14.py --selftest
    .venv/bin/python scripts/local_dq_l14.py --pilot-cost --grid compact --tasks 12 --workers 12 --out /tmp/claude-1004/l2_pilot
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per worker process
    os.environ[_v] = "1"

import argparse  # noqa: E402
import copy  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from astropy.io import fits  # noqa: E402
from astropy.wcs import WCS, FITSFixedWarning  # noqa: E402
from scipy.ndimage import gaussian_filter, zoom  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import local_dq_l0 as L0  # noqa: E402  (field_proxies, centred_derivatives, branch_of, SIGMA_PX; no file read at import)
from sharpbl import cycle as cyc  # noqa: E402
from sharpbl import cycle_boundary  # noqa: E402
from sharpbl import geometry as geo  # noqa: E402
from sharpbl import measure  # noqa: E402

L0_DIR = ROOT / "results/LOCAL_DQ_L0"
R1_ROWS = ROOT / "results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv"
META_GLOB = str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")
SEED_SCRATCH = 962_099_000                     # scratch band, pilot and self-test only (final band: addendum before freeze)
RSUN_REF_M = 6.96e8                            # RSUN_REF of the SHARP maps (geo.RSUN_CM_DEFAULT)
PIX_DEG = 0.03                                 # CDELT1 = CDELT2 of hmi.sharp_cea_720s (checked in the metadata)
MM_PX = RSUN_REF_M / 1e6 * np.radians(PIX_DEG)  # 0.3644 Mm per pixel
T_SCALE, TDOT_SCALE, LON_SCALE, B0_SCALE = 2000.0, 2000.0, 50.0, 7.25
MIN_POL_PX = 20

# ------------------------------------------------------------------ PROVISIONAL configuration (for Codex review)
CONFIG = {
    "status": "PROVISIONAL, pilot only, not frozen",
    # evolution law: branch age tau = t - t_max(USFLUX, L0); emergence onset at t_max - t_em; values at f_size = 1
    "evolution": {
        "nominal": dict(t_em_d=2.0, d0_Mm=20.0, d1_Mm=45.0, v_decay_Mm_d=1.5, d_cap_Mm=80.0,
                        sc0_Mm=2.0, sc1_Mm=3.5, sc_rate_Mm_d=0.25, sc_cap_Mm=6.0,
                        sd0_Mm=6.0, sd1_Mm=10.0, sd_rate_Mm_d=1.0, sd_cap_Mm=20.0),
        "half_time": "t_em x 0.5, decay rates x 2",
        "double_time": "t_em x 2, decay rates x 0.5",
        "constant": "geometry frozen at its value at t_max (tau = 0); within-HARP jitter kept",
        "tilt_ramp": "gamma(tau) = gamma_inf * clip((tau + t_em)/t_em, 0, 1): ~0 at onset, gamma_inf from t_max on; no drift in decay",
    },
    # levels: mu drawn from the aggregate R1 distribution; gamma_inf = asin(mu / (H d(t_max) cos lat)), |sin| <= 0.95
    "levels": dict(source="R1 response_e_mm (1,938 regions), resampled with replacement", max_abs_sin=0.95,
                   p_antihale=0.08, joy_check="gamma_Joy = 32.1 deg sin|lat| reported as realism check only"),
    "size": dict(npix_ref=80000.0, f_lo=0.5, f_hi=1.6, note="f_size = clip(sqrt(median NPIX_mask(L0)/npix_ref))"),
    "cores": dict(sigma_follow_over_lead=1.3, p_unbalanced=0.5, kappa_lo=0.6, kappa_hi=1.4),
    "diffuse": dict(B_lo_G=50.0, B_hi_G=200.0, sigma_follow_over_lead=1.2, along_axis_frac=0.35, perp_frac=0.15,
                    p_mirror=0.5),
    "bitmap": dict(axis_ratio=1.6, ew_offset_lo=-0.25, ew_offset_hi=0.25, p_edge_cut=0.10, edge_cut_offset=0.6,
                   daily_centre_jitter=0.05, inside_value=33, outside_value=1),
    "within_harp": dict(tilt_sd_deg=(5.0, 10.0, 15.0), tau_corr_d=2.0, sep_sd_frac=0.05),
    "perturbation": dict(gain_var_share=0.5, corr_length_Mm=2.0, coarse=4, k_eps=0.75,
                         edge_harmonics=(2, 3, 4), edge_sd=0.0025, edge_clip_sd=2.0, edge_shift_sd=0.02,
                         lon_double_deg=20.0),
    "grid": dict(pad_px=8, full_from="nx = 2 round(CRPIX1) - 1, ny = 2 round(CRPIX2) - 1 (metadata), enlarged if needed"),
    "fit": dict(eps_pos=0.01, max_iter=200, tol=1e-12),
}
LAWS = {
    "constant": None,
    "nominal": dict(CONFIG["evolution"]["nominal"]),
    "half": {**CONFIG["evolution"]["nominal"], "t_em_d": 1.0, "v_decay_Mm_d": 3.0, "sc_rate_Mm_d": 0.5, "sd_rate_Mm_d": 2.0},
    "double": {**CONFIG["evolution"]["nominal"], "t_em_d": 4.0, "v_decay_Mm_d": 0.75, "sc_rate_Mm_d": 0.125,
               "sd_rate_Mm_d": 0.5},
}

# ------------------------------------------------------------------ blindness: column-whitelist reader
FORBIDDEN_TOKENS = ("tilt", "d_cm", "s_bl", "phi_mx", "npos", "nneg", "hale", "lat_mean", "valid_bl", "fwtpos", "fwtneg",
                    "efficien")
ALLOWED = {
    "TDOT_BY_EPOCH.csv": ("proxy", "HARPNUM", "T_REC", "t_h", "LON", "npix", "hemisphere", "age_d", "T_value_G",
                          "T_REC_tmax", "tmax_edge", "has_centred", "T_REC_minus", "T_REC_plus", "dt_d", "Tdot_G_per_day",
                          "branch", "primary"),
    "T_BY_MAP.csv": ("role", "HARPNUM", "T_REC", "valid_map", "T_G", "Tp_G", "LAT", "sigma_ln_T", "sigma_ln_alt_T"),
    "PAIRS.csv": ("proxy", "noise_scale", "category", "HARPNUM", "T_REC_a", "T_REC_b", "branch"),
    "sharp_meta": ("HARPNUM", "T_REC", "CRLT_OBS", "CRPIX1", "CRPIX2", "CDELT1", "CDELT2"),
    "ROWS_R1_sqrt_masked.csv": ("response_e_mm",),            # aggregate distribution only (L2 giro 2, B2)
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class Access:
    def __init__(self):
        self.log = []

    def read(self, path, cols, key):
        path = Path(path)
        if "EPOCHS" in path.name:
            raise RuntimeError(f"blindness: {path.name} is forbidden")
        allowed = ALLOWED[key]
        for c in cols:
            if c not in allowed:
                raise RuntimeError(f"blindness: column {c} not whitelisted for {key}")
            if key != "ROWS_R1_sqrt_masked.csv" and any(t in c.lower() for t in FORBIDDEN_TOKENS):
                raise RuntimeError(f"blindness: forbidden column {c}")
        df = pd.read_csv(path, usecols=list(cols))
        self.log.append(dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                             columns=list(cols), sha256=sha(path), rows=len(df)))
        return df


# ------------------------------------------------------------------ design from L0
def load_design(access, need_meta=True):
    """Daily maps of the HARPs with >= 1 primary L0 epoch in N or S (predictor side only), the primary epochs with their
    derivative windows, B0 and grid size from the hourly metadata, the L0 references and the R1 level pool."""
    E = access.read(L0_DIR / "TDOT_BY_EPOCH.csv", ALLOWED["TDOT_BY_EPOCH.csv"], "TDOT_BY_EPOCH.csv")
    E = E[E.proxy == "T"].copy()
    prim = E.primary.astype(bool) & E.hemisphere.isin(["N", "S"])
    harps = np.sort(E.loc[prim, "HARPNUM"].unique())
    M = E[E.HARPNUM.isin(harps)].sort_values(["HARPNUM", "t_h"]).reset_index(drop=True)
    TM = access.read(L0_DIR / "T_BY_MAP.csv", ALLOWED["T_BY_MAP.csv"], "T_BY_MAP.csv")
    TM = TM[TM.role == "daily"].set_index(["HARPNUM", "T_REC"])
    key = pd.MultiIndex.from_arrays([M.HARPNUM, M.T_REC])
    for c in ("T_G", "Tp_G", "LAT", "sigma_ln_T", "sigma_ln_alt_T"):
        M[c] = TM[c].reindex(key).to_numpy()
    assert np.allclose(M.T_G, M.T_value_G)
    M["tmax_h"] = L0.t_hours(M.T_REC_tmax.fillna("1970.01.01_00:00:00_TAI")) if len(M) else []
    M.loc[M.T_REC_tmax.isna(), "tmax_h"] = np.nan
    if need_meta:
        want = set(zip(M.HARPNUM, M.T_REC))
        parts = []
        for f in sorted(glob.glob(META_GLOB)):
            m = access.read(f, ALLOWED["sharp_meta"], "sharp_meta")
            m = m[[k in want for k in zip(m.HARPNUM, m.T_REC)]]
            parts.append(m)
        meta = pd.concat(parts).drop_duplicates(["HARPNUM", "T_REC"]).set_index(["HARPNUM", "T_REC"])
        for c in ("CRLT_OBS", "CRPIX1", "CRPIX2", "CDELT1", "CDELT2"):
            M[c] = meta[c].reindex(key).to_numpy()
    idx = {k: i for i, k in enumerate(zip(M.HARPNUM, M.T_REC))}
    P = M[M.primary.astype(bool) & M.hemisphere.isin(["N", "S"])]
    ep = dict(i=P.index.to_numpy(), im=np.array([idx[(h, t)] for h, t in zip(P.HARPNUM, P.T_REC_minus)]),
              ip=np.array([idx[(h, t)] for h, t in zip(P.HARPNUM, P.T_REC_plus)]), dt_d=P.dt_d.to_numpy(float),
              tdot_l0=P.Tdot_G_per_day.to_numpy(float), branch=(P.branch == "decay").to_numpy(int),
              hemi=(P.hemisphere == "S").to_numpy(int), harp=P.HARPNUM.to_numpy())
    PR = access.read(L0_DIR / "PAIRS.csv", ALLOWED["PAIRS.csv"], "PAIRS.csv")
    PR = PR[(PR.proxy == "T") & (PR.noise_scale == "primary") & (PR.category == "intensity")]
    ends = set(zip(PR.HARPNUM, PR.T_REC_a)) | set(zip(PR.HARPNUM, PR.T_REC_b))
    EI = E.drop_duplicates(["HARPNUM", "T_REC"]).set_index(["HARPNUM", "T_REC"])
    ends_ix = pd.MultiIndex.from_tuples(sorted(ends))
    ns = EI.hemisphere.reindex(ends_ix).isin(["N", "S"]).to_numpy()          # PILOTA_R1 P5: ends in N or S only
    t_ends = EI.T_value_G.reindex(ends_ix).to_numpy(float)[ns]
    R1 = access.read(R1_ROWS, ALLOWED["ROWS_R1_sqrt_masked.csv"], "ROWS_R1_sqrt_masked.csv")
    mu_pool = np.sort(R1.response_e_mm.to_numpy(float))
    mu_pool = mu_pool[np.isfinite(mu_pool)]
    D = dict(maps=M, ep=ep, t_pair_ends=t_ends, mu_pool=mu_pool)
    D["refs"] = references(D)
    return D


def references(D):
    """L1 section 4 references, from L0 only: T_ref = median T over distinct ends of the primary intensity pairs; within
    |ln(T/T_ref)| <= 0.10 the intersection of the per-branch P10-P90 ranges of |Tdot|, then P25/P75 of |Tdot| over the
    distinct epochs in that support. Also P25/P75 of T over the primary epochs (L2 section 4, a for a 20 % static drop)."""
    M, ep = D["maps"], D["ep"]
    T = M.T_value_G.to_numpy(float)[ep["i"]]
    v = np.abs(ep["tdot_l0"])
    t_ref = float(np.nanmedian(D["t_pair_ends"]))
    band = np.abs(np.log(T / t_ref)) <= 0.10
    lo = max(np.percentile(v[band & (ep["branch"] == b)], 10) for b in (0, 1))
    hi = min(np.percentile(v[band & (ep["branch"] == b)], 90) for b in (0, 1))
    sup = band & (v >= lo) & (v <= hi)
    v25, v75 = np.percentile(v[sup], [25, 75])
    t25, t75 = np.percentile(T, [25, 75])
    return dict(T_ref=t_ref, v_lo=float(lo), v_hi=float(hi), v25=float(v25), v75=float(v75), n_support=int(sup.sum()),
                T25=float(t25), T75=float(t75))


def a_static20(refs):
    x25, x75 = refs["T25"] / T_SCALE, refs["T75"] / T_SCALE
    den = 0.80 * x75 ** 2 - x25 ** 2
    return np.nan if den <= 0 else 0.20 / den


def b_for_delta(a, refs, delta=0.20):
    """b giving Delta = 100(1 - q(T_ref, v75)/q(T_ref, v25)) = 100 delta at the references."""
    A = a * (refs["T_ref"] / T_SCALE) ** 2
    u25, u75 = (refs["v25"] / TDOT_SCALE) ** 2, (refs["v75"] / TDOT_SCALE) ** 2
    return delta * (1 + A) / ((1 - delta) * u75 - u25)


# ------------------------------------------------------------------ cycle rule (P1c) with a memoised table lookup
def fast_boundary():
    """Same function as cycle_boundary.load_boundary(), with the table row memoised per date (exactly equal values)."""
    tab = pd.read_csv(cycle_boundary.OUT)
    tab["s"], tab["e"] = pd.to_datetime(tab["start"]), pd.to_datetime(tab["end"])
    memo = {}

    def boundary(t, lat_abs):
        if t not in memo:
            tt = pd.Timestamp(t)
            m = tab[(tab.s <= tt) & (tt < tab.e)]
            memo[t] = None if (m.empty or m.iloc[0]["state"] != "LATITUDE") else m.iloc[0].to_dict()
        row = memo[t]
        return np.nan if row is None else cycle_boundary.p_new(lat_abs, row)
    return boundary


# ------------------------------------------------------------------ geometry / WCS
class SynthHeader(dict):
    """Header for measure_v84 on a synthetic map; lon/lat of the pixels are supplied (computed with the same WCS)."""
    lonlat = None


_ORIG_LONLAT = geo.lonlat_maps


def _lonlat_patched(header, shape):
    if isinstance(header, SynthHeader) and header.lonlat is not None:
        lon, lat = header.lonlat
        assert lon.shape == tuple(shape)
        return lon, lat
    return _ORIG_LONLAT(header, shape)


geo.lonlat_maps = _lonlat_patched


def seq_wcs(lon_c, lat_c):
    """CEA WCS (CRLN-CEA / CRLT-CEA, CDELT 0.03 deg) whose 0-based pixel (0, 0) is the region centre (frame origin)."""
    h = fits.Header()
    for k, v in dict(NAXIS=2, NAXIS1=1, NAXIS2=1, CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA", CUNIT1="deg", CUNIT2="deg",
                     CRVAL1=float(lon_c), CRVAL2=float(lat_c), CDELT1=PIX_DEG, CDELT2=PIX_DEG, CRPIX1=1.0, CRPIX2=1.0).items():
        h[k] = v
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(h), h


def map_header(h_seq, x0, y0, nx, ny, t_rec):
    """Full FITS-like header of a map whose 0-based pixel (i, j) has frame coordinates (x0 + i, y0 + j)."""
    h = fits.Header()
    for k in h_seq:
        h[k] = h_seq[k]
    h["NAXIS1"], h["NAXIS2"] = nx, ny
    h["CRPIX1"], h["CRPIX2"] = 1.0 - x0, 1.0 - y0
    h["RSUN_REF"], h["T_REC"] = RSUN_REF_M, t_rec
    return h


# ------------------------------------------------------------------ synthetic sequences
def ar1(rng, t_d, sd, tau):
    out = np.empty(len(t_d))
    out[0] = rng.normal(0, sd)
    for k in range(1, len(t_d)):
        r = np.exp(-(t_d[k] - t_d[k - 1]) / tau)
        out[k] = r * out[k - 1] + np.sqrt(1 - r * r) * rng.normal(0, sd)
    return out


def law_at(tau, law, f):
    L = LAWS["nominal"] if law is None else law
    if law is None:
        tau = np.zeros_like(tau)
    te = L["t_em_d"]
    u = np.clip((tau + te) / te, 0, 1)
    post = np.maximum(tau, 0)
    d = np.minimum(L["d0_Mm"] + (L["d1_Mm"] - L["d0_Mm"]) * u + L["v_decay_Mm_d"] * post, L["d_cap_Mm"])
    sc = np.minimum(L["sc0_Mm"] + (L["sc1_Mm"] - L["sc0_Mm"]) * u + L["sc_rate_Mm_d"] * post, L["sc_cap_Mm"])
    sd = np.minimum(L["sd0_Mm"] + (L["sd1_Mm"] - L["sd0_Mm"]) * u + L["sd_rate_Mm_d"] * post, L["sd_cap_Mm"])
    return f * d, u, f * sc, f * sd


def draw_sequence(rng, seq, scen, mu_pool, boundary):
    """Per-sequence parameters and per-map geometry (Mm, deg) for the clean synthetic sequence."""
    C = CONFIG
    n = len(seq["t_h"])
    lat = float(np.median(seq["lat"]))
    s_h = 1.0 if lat >= 0 else -1.0
    H = -1 if rng.random() < C["levels"]["p_antihale"] else 1
    if "force_hale" in scen:
        H = scen["force_hale"]
    mu = float(rng.choice(mu_pool)) if "force_mu" not in scen else scen["force_mu"]
    f = float(np.clip(np.sqrt(np.median(seq["npix"]) / C["size"]["npix_ref"]), C["size"]["f_lo"], C["size"]["f_hi"]))
    law = LAWS[scen.get("law", "nominal")]
    d_ref = law_at(np.array([0.0]), law, f)[0][0]
    sg = np.clip(mu / (H * d_ref * np.cos(np.radians(lat))), -C["levels"]["max_abs_sin"], C["levels"]["max_abs_sin"])
    gamma_inf = float(np.degrees(np.arcsin(sg)))
    kappa = 1.0 if rng.random() >= C["cores"]["p_unbalanced"] else float(rng.uniform(C["cores"]["kappa_lo"], C["cores"]["kappa_hi"]))
    if "force_kappa" in scen:
        kappa = scen["force_kappa"]
    B_D = float(rng.uniform(C["diffuse"]["B_lo_G"], C["diffuse"]["B_hi_G"]))
    mirror = -1.0 if rng.random() < C["diffuse"]["p_mirror"] else 1.0
    bm = C["bitmap"]
    edge_cut = rng.random() < bm["p_edge_cut"]
    ew = (rng.choice([-1, 1]) * bm["edge_cut_offset"]) if edge_cut else float(rng.uniform(bm["ew_offset_lo"], bm["ew_offset_hi"]))
    t_d = seq["t_h"] / 24.0
    wh = C["within_harp"]
    tilt_j = ar1(rng, t_d, scen.get("tilt_sd", 10.0), wh["tau_corr_d"])
    sep_j = ar1(rng, t_d, wh["sep_sd_frac"], wh["tau_corr_d"])
    cj = rng.normal(0, bm["daily_centre_jitter"], size=(n, 2))
    tmid = measure.parse_trec(seq["trec"][n // 2])
    cycle_true = cyc.assign_cycle(tmid, lat, boundary)[0]
    if "force_cycle" in scen:
        cycle_true = scen["force_cycle"]
    lead_sign = H * cyc.expected_leading_sign(int(cycle_true), lat)
    tau = (seq["t_h"] - seq["tmax_h"]) / 24.0
    d, u, sc, sd = law_at(tau, law, f)
    if "force_sep_Mm" in scen:
        d = np.full(n, scen["force_sep_Mm"])
    gamma = gamma_inf * u + tilt_j
    if "force_gamma" in scen:
        gamma = np.full(n, scen["force_gamma"])
    gamma = np.clip(gamma, -80, 80)
    d = d * (1 + sep_j) if "force_sep_Mm" not in scen else d
    return dict(lon_double=bool(scen.get("lon_double")), lat=lat, s_h=s_h, H=H, mu=mu, f=f, gamma_inf=gamma_inf, kappa=kappa, B_D=B_D, mirror=mirror, ew=ew,
                edge_cut=edge_cut, cycle_true=int(cycle_true), lead_sign=lead_sign, d=d, gamma=gamma, sc=sc, sd=sd, cj=cj,
                tau=tau, axis_ratio=bm["axis_ratio"])


def components(g, k, T_target):
    """(x_px, y_px, sigma_px, amplitude_G) of the four Gaussian concentrations of map k (frame coords, west/north)."""
    d, gam = g["d"][k] / MM_PX, np.radians(g["gamma"][k])
    uh = np.array([-np.cos(gam), g["s_h"] * np.sin(gam)])          # lead -> follow, (west, north)
    nh = np.array([-uh[1], uh[0]])
    lead, foll = -0.5 * d * uh, 0.5 * d * uh
    sL = g["sc"][k] / MM_PX
    sF = CONFIG["cores"]["sigma_follow_over_lead"] * sL
    sD = g["sd"][k] / MM_PX
    df = CONFIG["diffuse"]
    pL = g["lead_sign"]
    sp2 = L0.SIGMA_PX ** 2
    A = T_target / L0.T_FACTOR * (sL ** 2 + sp2) / sL ** 2
    dl = lead - df["along_axis_frac"] * d * uh + g["mirror"] * df["perp_frac"] * d * nh
    dF = foll + df["along_axis_frac"] * d * uh + g["mirror"] * df["perp_frac"] * d * nh
    return [(lead[0], lead[1], sL, pL * A),
            (foll[0], foll[1], sF, -pL * g["kappa"] * A * (sL / sF) ** 2),
            (dl[0], dl[1], sD, pL * g["B_D"]),
            (dF[0], dF[1], df["sigma_follow_over_lead"] * sD, -pL * g["B_D"])]


def ellipse_axes(npix, ratio):
    b = np.sqrt(npix / (np.pi * ratio))
    return ratio * b, b


def bitmap_on(X, Y, cx, cy, a, b, harm=None):
    """Elliptical HARP bitmap (inside_value inside, outside_value outside); with 'harm' the radius is modulated by low-order
    harmonics r(theta) = 1 + sum c_k cos(k theta + phi_k) (trigonometry evaluated only in the band the edge can reach)."""
    xn, yn = (X - cx) / a, (Y - cy) / b
    r2 = xn * xn + yn * yn
    if harm is None:
        inside = r2 <= 1.0
    else:
        amax = sum(abs(c) for _, c, _ in harm)
        inside = r2 <= (1 - amax) ** 2
        band = np.nonzero((r2 > (1 - amax) ** 2) & (r2 <= (1 + amax) ** 2))
        th = np.arctan2(np.broadcast_to(yn, r2.shape)[band], np.broadcast_to(xn, r2.shape)[band])
        rho = 1.0 + sum(c * np.cos(k * th + ph) for k, c, ph in harm)
        inside[band] = r2[band] <= rho * rho
    pv = CONFIG["bitmap"]
    return np.where(inside, float(pv["inside_value"]), float(pv["outside_value"]))


def field_on(xs, ys, comps):
    br = np.zeros((len(ys), len(xs)))
    for x0, y0, s, A in comps:
        br += A * np.outer(np.exp(-0.5 * ((ys - y0) / s) ** 2), np.exp(-0.5 * ((xs - x0) / s) ** 2))
    return br


def map_boxes(seq, g, grid):
    """Per map: frame x/y ranges of the grid (compact = smallest box holding the bitmap at its largest perturbed extent plus
    the smoothing pad; full = metadata size, centred on the region, enlarged if the compact box does not fit)."""
    pc = CONFIG["perturbation"]
    fe = 2.0 if g.get("lon_double") else 1.0          # largest edge ratio of the scenario (PILOTA_R3); alternative scale <= 1
    rmax = 1.0 + len(pc["edge_harmonics"]) * pc["edge_clip_sd"] * pc["edge_sd"] * fe
    pad = CONFIG["grid"]["pad_px"]
    out, n_enlarged = [], 0
    for k in range(len(seq["t_h"])):
        a, b = ellipse_axes(seq["npix"][k], g["axis_ratio"])
        cx = (g["ew"] + g["cj"][k, 0]) * a
        cy = g["cj"][k, 1] * b
        sx, sy = fe * pc["edge_shift_sd"] * pc["edge_clip_sd"] * a, fe * pc["edge_shift_sd"] * pc["edge_clip_sd"] * b
        x_lo, x_hi = int(np.floor(cx - rmax * a - sx)) - pad, int(np.ceil(cx + rmax * a + sx)) + pad
        y_lo, y_hi = int(np.floor(cy - rmax * b - sy)) - pad, int(np.ceil(cy + rmax * b + sy)) + pad
        compact = (x_lo, x_hi, y_lo, y_hi)
        if grid == "full":
            hx, hy = int(round(seq["crpix1"][k])) - 1, int(round(seq["crpix2"][k])) - 1
            fx_lo, fx_hi, fy_lo, fy_hi = -hx, hx, -hy, hy
            if fx_lo > x_lo or fx_hi < x_hi or fy_lo > y_lo or fy_hi < y_hi:
                n_enlarged += 1
            x_lo, x_hi, y_lo, y_hi = min(fx_lo, x_lo), max(fx_hi, x_hi), min(fy_lo, y_lo), max(fy_hi, y_hi)
        out.append(dict(a=a, b=b, cx=cx, cy=cy, x_lo=x_lo, x_hi=x_hi, y_lo=y_lo, y_hi=y_hi, compact=compact))
    return out, n_enlarged


def lonlat_union(wcs, boxes, grid):
    """lon/lat of the union of the compact (mask-holding) boxes; with the full grid, pixels outside are NaN (they are
    never strong pixels: the mask lies inside the compact box)."""
    xl, xh = min(b["compact"][0] for b in boxes), max(b["compact"][1] for b in boxes)
    yl, yh = min(b["compact"][2] for b in boxes), max(b["compact"][3] for b in boxes)
    yy, xx = np.mgrid[yl:yh + 1, xl:xh + 1]
    lon, lat = wcs.wcs_pix2world(xx, yy, 0)
    return dict(x_lo=xl, y_lo=yl, lon=np.asarray(lon, float), lat=np.asarray(lat, float))


def lonlat_for(U, bx):
    nx, ny = bx["x_hi"] - bx["x_lo"] + 1, bx["y_hi"] - bx["y_lo"] + 1
    ox, oy = bx["x_lo"] - U["x_lo"], bx["y_lo"] - U["y_lo"]
    uy, ux = U["lon"].shape
    if ox >= 0 and oy >= 0 and ox + nx <= ux and oy + ny <= uy:
        return U["lon"][oy:oy + ny, ox:ox + nx], U["lat"][oy:oy + ny, ox:ox + nx]
    lon, lat = np.full((ny, nx), np.nan), np.full((ny, nx), np.nan)
    sx0, sy0 = max(0, -ox), max(0, -oy)
    sx1, sy1 = min(nx, ux - ox), min(ny, uy - oy)
    lon[sy0:sy1, sx0:sx1] = U["lon"][oy + sy0:oy + sy1, ox + sx0:ox + sx1]
    lat[sy0:sy1, sx0:sx1] = U["lat"][oy + sy0:oy + sy1, ox + sx0:ox + sx1]
    return lon, lat


def perturb_draw(rng, sigma_t, edge_ratio=1.0):
    """Joint perturbation of one map: gain, correlated multiplicative field on the concentrations, bitmap-edge harmonics.
    PILOTA_R3 (P3, option A): edge_sd and edge_shift_sd are multiplied by edge_ratio = noise scale used / primary scale of the
    same map (1 on the primary scale, <= 1 on the alternative scale, 2 at |LON| >= 20 deg in the LONx2 scenario)."""
    pc = CONFIG["perturbation"]
    sg = np.sqrt(pc["gain_var_share"]) * sigma_t
    se = pc["k_eps"] * np.sqrt(1 - pc["gain_var_share"]) * sigma_t
    clip = pc["edge_clip_sd"]
    esd, ssd = pc["edge_sd"] * edge_ratio, pc["edge_shift_sd"] * edge_ratio
    harm = [(k, float(np.clip(rng.normal(0, esd), -clip * esd, clip * esd)), float(rng.uniform(0, 2 * np.pi)))
            for k in pc["edge_harmonics"]]
    shift = np.clip(rng.normal(0, ssd, 2), -clip * ssd, clip * ssd)
    return dict(gain=float(np.exp(rng.normal(0, sg))), sig_eps=se, harm=harm, shift=shift, seed=int(rng.integers(2 ** 62)))


def sigma_used(seq, k, col, scen):
    """Noise scale used for map k and its ratio to the primary scale of the same map (edge amplitudes, PILOTA_R3)."""
    s = seq[col][k] * (2.0 if (scen.get("lon_double") and abs(seq["lon"][k]) >= CONFIG["perturbation"]["lon_double_deg"]) else 1.0)
    return s, s / seq["sig"][k]


def corr_field_on(bx, seed):
    """The correlated field is drawn on the compact box (frame-anchored) and is zero outside it, so compact and full grids
    see the same perturbation on every pixel that can influence the mask (pad >= smoothing radius)."""
    cx0, cx1, cy0, cy1 = bx["compact"]
    z = corr_field((cy1 - cy0 + 1, cx1 - cx0 + 1), seed)
    if (bx["x_lo"], bx["x_hi"], bx["y_lo"], bx["y_hi"]) == bx["compact"]:
        return z
    out = np.zeros((bx["y_hi"] - bx["y_lo"] + 1, bx["x_hi"] - bx["x_lo"] + 1))
    out[cy0 - bx["y_lo"]:cy1 - bx["y_lo"] + 1, cx0 - bx["x_lo"]:cx1 - bx["x_lo"] + 1] = z
    return out


def corr_field(shape, seed):
    """Unit-variance Gaussian random field with correlation length corr_length_Mm: white noise on a grid coarser by
    'coarse', Gaussian-smoothed there, separable bilinear interpolation to the map grid, standardised on the map."""
    pc = CONFIG["perturbation"]
    c = pc["coarse"]
    ny, nx = shape
    rng = np.random.default_rng(seed)
    w = gaussian_filter(rng.normal(size=(ny // c + 3, nx // c + 3)), pc["corr_length_Mm"] / MM_PX / c, mode="wrap")
    yi = np.arange(ny) / c
    i0 = yi.astype(int)
    fy = (yi - i0)[:, None]
    z1 = w[i0] * (1 - fy) + w[i0 + 1] * fy
    xi = np.arange(nx) / c
    j0 = xi.astype(int)
    fx = xi - j0
    z = z1[:, j0] * (1 - fx) + z1[:, j0 + 1] * fx
    return (z - z.mean()) / z.std()


def measure_map(br, bm, hdr, proxies=None):
    """T, T' (L0 routine) and the v84 measurement (P1 routine) + e, e_pix, e_pix_bal (L1 section 2), in Mm. 'proxies' lets
    the clean map reuse field_proxies of the unscaled map times the exact normalisation factor (linear in Br)."""
    npix, T, Tp = L0.field_proxies(br, bm) if proxies is None else proxies
    v = measure.measure_v84(br, bm, hdr, boundary=hdr["_boundary"])
    lat = v["lat_mean_deg"]
    out = dict(npix=npix, T=T, Tp=Tp, valid_bl=v["valid_bl"], npos=v["npos"], nneg=v["nneg"], d_Mm=v["d_cm"] / 1e8,
               sintilt=v["sintilt"], lat=lat, hale=v["hale_sign"], phi=v["phi_mx"], cycle=v["cycle"],
               e=np.nan, e_pix=np.nan, e_pix_bal=np.nan, d_axial=v["d_axial_g"])
    if v["valid_bl"] == 1 and np.isfinite(lat) and v["phi_mx"] > 0:
        s = np.sign(lat) if lat != 0 else 1.0
        out["e"] = float(s * v["s_bl"] / v["phi_mx"] / 1e8)
        r_mm = geo.rsun_cm(hdr) / 1e8
        L = v["expected_leading_sign"]
        lon_, lat_ = hdr.lonlat
        m = measure.base_mask(br, bm, 33, measure.MAX_ABS_BR_G)
        st = m & (np.abs(br) >= measure.THRESHOLD_G) & np.isfinite(lon_) & np.isfinite(lat_)
        sl = np.sin(np.radians(lat_[st]))
        b = br[st]
        out["e_pix"] = float(-s * L * 2 * r_mm * (b * sl).sum() / np.abs(b).sum())
        pos, neg = b >= measure.THRESHOLD_G, b <= -measure.THRESHOLD_G
        msp = (b[pos] * sl[pos]).sum() / b[pos].sum()
        msn = (b[neg] * sl[neg]).sum() / b[neg].sum()
        out["e_pix_bal"] = float(-s * L * 2 * r_mm * 0.5 * (msp - msn))
    return out


FIELDS = ("npix", "T", "Tp", "valid_bl", "npos", "nneg", "d_Mm", "sintilt", "lat", "hale", "cycle", "phi", "e", "e_pix", "e_pix_bal")


def run_sequence(seq, scen, rng_geom, pert_rngs, mu_pool, boundary, grid, sigma_col="sig", T_design=None, timers=None,
                 keep_maps=False):
    """Clean + perturbed measurements of one synthetic sequence. Returns arrays (n_versions, n_maps) per field."""
    tm = timers if timers is not None else {}
    t0 = time.perf_counter()
    g = draw_sequence(rng_geom, seq, scen, mu_pool, boundary)
    boxes, n_enl = map_boxes(seq, g, grid)
    wcs, h_seq = seq_wcs(seq["lon_c"], g["lat"])
    U = lonlat_union(wcs, boxes, grid)
    tm["geometry+wcs"] = tm.get("geometry+wcs", 0) + time.perf_counter() - t0
    n = len(seq["t_h"])
    nv = 1 + len(pert_rngs)
    res = {k: np.full((nv, n), np.nan) for k in FIELDS}
    res["scale_capped"] = np.zeros(n, bool)
    kept = []
    T_design = seq["T"] if T_design is None else T_design
    for k in range(n):
        t1 = time.perf_counter()
        bx = boxes[k]
        xs = np.arange(bx["x_lo"], bx["x_hi"] + 1, dtype=float)
        ys = np.arange(bx["y_lo"], bx["y_hi"] + 1, dtype=float)
        comps = components(g, k, T_design[k])
        br = field_on(xs, ys, comps)
        bm = bitmap_on(xs[None, :], ys[:, None], bx["cx"], bx["cy"], bx["a"], bx["b"])
        hdr = SynthHeader(T_REC=seq["trec"][k], RSUN_REF=RSUN_REF_M, CDELT1=PIX_DEG, CDELT2=PIX_DEG)
        hdr["_boundary"] = boundary
        hdr["_x0"], hdr["_y0"] = bx["x_lo"], bx["y_lo"]
        hdr.lonlat = lonlat_for(U, bx)
        tm["generate"] = tm.get("generate", 0) + time.perf_counter() - t1
        t1 = time.perf_counter()
        npx0, T0, Tp0 = L0.field_proxies(br, bm)                     # exact normalisation of the clean T to the design T
        c = T_design[k] / T0 if np.isfinite(T0) and T0 > 0 else 1.0
        if np.abs(br).max() * c > 0.9 * measure.MAX_ABS_BR_G:
            c = 0.9 * measure.MAX_ABS_BR_G / np.abs(br).max()
            res["scale_capped"][k] = True
        br *= c
        mc = measure_map(br, bm, hdr, proxies=(npx0, T0 * c, Tp0 * c))
        for f in FIELDS:
            res[f][0, k] = mc[f]
        tm["measure_clean"] = tm.get("measure_clean", 0) + time.perf_counter() - t1
        if keep_maps:
            kept.append((br.copy(), bm.copy(), hdr))
        for p, prng in enumerate(pert_rngs):
            t1 = time.perf_counter()
            pd_ = perturb_draw(prng, *sigma_used(seq, k, sigma_col, scen))
            brp = br * pd_["gain"] * (1 + pd_["sig_eps"] * corr_field_on(bx, pd_["seed"]))
            bmp = bitmap_on(xs[None, :], ys[:, None], bx["cx"] + pd_["shift"][0] * bx["a"], bx["cy"] + pd_["shift"][1] * bx["b"],
                            bx["a"], bx["b"], pd_["harm"])
            tm["perturb"] = tm.get("perturb", 0) + time.perf_counter() - t1
            t1 = time.perf_counter()
            mp_ = measure_map(brp, bmp, hdr)
            for f in FIELDS:
                res[f][1 + p, k] = mp_[f]
            tm["measure_pert"] = tm.get("measure_pert", 0) + time.perf_counter() - t1
        tm["n_maps"] = tm.get("n_maps", 0) + 1
        tm["pixels"] = tm.get("pixels", 0) + br.size
    res["geom"] = dict(mu=g["mu"], H=g["H"], gamma_inf=g["gamma_inf"], kappa=g["kappa"], f=g["f"], edge_cut=g["edge_cut"],
                       lat=g["lat"], cycle_true=g["cycle_true"], n_enlarged=n_enl)
    if keep_maps:
        res["maps"] = kept
    return res


# ------------------------------------------------------------------ fast pixel path (PILOTA_R1, P1)
# Same generator and the same measurement definitions as run_sequence / measure_map (field_proxies of L0, measure_v84 of P1),
# rewritten so that every map is measured once per version: the mask, the strong pixels and the per-pixel unit vectors are
# computed once and the sums are dot products on the strong pixels. Accepted only if it matches the reference path within
# |x_fast - x_ref| <= 1e-8 + 1e-6 |x_ref| (integers and missing values identical): check_equivalence() and the self-test.
def inside_on(X, Y, cx, cy, a, b, harm=None):
    """Boolean form of bitmap_on (inside <=> bitmap >= 33). The edge harmonics use cos(k theta + phi) = Re(z^k e^{i phi})
    with z = (xn + i yn)/r instead of arctan2 and cos (same value up to rounding; checked by check_equivalence)."""
    xn, yn = (X - cx) / a, (Y - cy) / b
    r2 = xn * xn + yn * yn
    if harm is None:
        return r2 <= 1.0
    amax = sum(abs(c) for _, c, _ in harm)
    lo2, hi2 = (1 - amax) ** 2, (1 + amax) ** 2
    inside = r2 <= lo2
    band = np.nonzero((r2 > lo2) & (r2 <= hi2))
    rb = r2[band]
    z = (np.broadcast_to(xn, r2.shape)[band] + 1j * np.broadcast_to(yn, r2.shape)[band]) / np.sqrt(rb)
    rho = np.ones(rb.size)
    zk = z
    for k in range(1, max(k for k, _, _ in harm) + 1):
        if k > 1:
            zk = zk * z
        for kk, c, ph in harm:
            if kk == k:
                rho += c * (zk * complex(np.cos(ph), np.sin(ph))).real
    inside[band] = rb <= rho * rho
    return inside


def union_cache(U, r_cm, area):
    """Per-pixel unit vectors on the union box of a sequence, computed once and exactly as geometry.unit_vectors and
    measure_v84 do (sin(lat) is the z component); pixels without lon/lat are flagged."""
    la, lo = np.radians(U["lat"]), np.radians(U["lon"])
    c = np.cos(la)
    U.update(ux=c * np.cos(lo), uy=c * np.sin(lo), uz=np.sin(la), fin=np.isfinite(U["lon"]) & np.isfinite(U["lat"]),
             r_cm=r_cm, area=area)
    return U


def cache_for(U, bx):
    """Views (or NaN/False-padded copies outside the union) of the per-pixel cache for the box of one map."""
    nx, ny = bx["x_hi"] - bx["x_lo"] + 1, bx["y_hi"] - bx["y_lo"] + 1
    ox, oy = bx["x_lo"] - U["x_lo"], bx["y_lo"] - U["y_lo"]
    uy_, ux_ = U["lon"].shape
    P = dict(r_cm=U["r_cm"], area=U["area"])
    inside = ox >= 0 and oy >= 0 and ox + nx <= ux_ and oy + ny <= uy_
    for key in ("ux", "uy", "uz", "fin"):
        if inside:
            P[key] = U[key][oy:oy + ny, ox:ox + nx]
            continue
        a = np.zeros((ny, nx), bool) if key == "fin" else np.full((ny, nx), np.nan)
        sx0, sy0 = max(0, -ox), max(0, -oy)
        sx1, sy1 = min(nx, ux_ - ox), min(ny, uy_ - oy)
        a[sy0:sy1, sx0:sx1] = U[key][oy + sy0:oy + sy1, ox + sx0:ox + sx1]
        P[key] = a
    return P


def fast_proxies(br, mask):
    """field_proxies of L0 with the mask given (mask = bitmap >= 33 and |Br| <= MAX_ABS_BR_G; Br finite by construction)."""
    npix = int(np.count_nonzero(mask))
    if npix == 0:
        return 0, np.nan, np.nan
    v = np.abs(gaussian_filter(br, L0.SIGMA_PX))[mask]
    return npix, L0.T_FACTOR * float(v.max()), L0.T_FACTOR * float(np.percentile(v, L0.PCTL))


def _centroid(ux, uy, uz, w):
    if w.size == 0 or not np.isfinite(w).all() or w.sum() <= 0:
        return np.nan, np.nan
    v = np.array([ux @ w, uy @ w, uz @ w])
    if np.linalg.norm(v) == 0:
        return np.nan, np.nan
    return geo.to_lonlat(v)


def fast_measure(br, mask, P, t_rec, boundary, proxies=None, bl=True):
    """measure_map(br, bitmap, hdr) for a synthetic map: same outputs (FIELDS), same validity rules (measure.finish)."""
    npix, T, Tp = fast_proxies(br, mask) if proxies is None else proxies
    out = dict(npix=npix, T=T, Tp=Tp, valid_bl=0, npos=0, nneg=0, d_Mm=np.nan, sintilt=np.nan, lat=np.nan, hale=0,
               phi=0.0, cycle=np.nan, e=np.nan, e_pix=np.nan, e_pix_bal=np.nan)
    if not bl:
        return out
    st = mask & (np.abs(br) >= measure.THRESHOLD_G) & P["fin"]
    b = br[st]
    ux, uy, uz = P["ux"][st], P["uy"][st], P["uz"][st]
    pos = b >= measure.THRESHOLD_G
    neg = ~pos
    bp, bn = b[pos], b[neg]
    npos, nneg = int(bp.size), int(bn.size)
    phi_pos, phi_neg = float(bp.sum() * P["area"]), float(-bn.sum() * P["area"])
    phi = phi_pos + phi_neg
    out.update(npos=npos, nneg=nneg, phi=phi)
    if b.size == 0 or npix == 0:
        return out
    lat_m = _centroid(ux, uy, uz, np.abs(b))[1]
    c, _, _ = cyc.assign_cycle(measure.parse_trec(t_rec), lat_m, boundary)
    out.update(lat=lat_m, cycle=c)
    if npos == 0 or nneg == 0 or not np.isfinite(phi):
        return out
    lp = _centroid(ux[pos], uy[pos], uz[pos], bp)
    ln = _centroid(ux[neg], uy[neg], uz[neg], -bn)
    d_cm = float(np.radians(geo.great_circle_deg(*lp, *ln)) * P["r_cm"])
    leading = 1 if abs(geo.tilt_deg(ln, lp)) < 90.0 else -1
    lead, follow = (lp, ln) if leading == 1 else (ln, lp)
    sintilt = float(np.sin(np.radians(geo.tilt_deg(lead, follow))))
    exp_lead = cyc.expected_leading_sign(int(c), lat_m)
    hale = 1 if leading == exp_lead else -1
    coslat = float(np.cos(np.radians(lat_m)))
    s_bl = hale * phi * d_cm * coslat * sintilt
    out.update(d_Mm=d_cm / 1e8, sintilt=sintilt, hale=hale)
    if all(np.isfinite(x) for x in (d_cm, lat_m, coslat, sintilt, s_bl)):
        out["valid_bl"] = 1
        s = np.sign(lat_m) if lat_m != 0 else 1.0
        out["e"] = float(s * s_bl / phi / 1e8)
        sl = uz
        rmm = P["r_cm"] / 1e8
        out["e_pix"] = float(-s * exp_lead * 2 * rmm * (b @ sl) / np.abs(b).sum())
        msp = (bp @ sl[pos]) / bp.sum()
        msn = (bn @ sl[neg]) / bn.sum()
        out["e_pix_bal"] = float(-s * exp_lead * 2 * rmm * 0.5 * (msp - msn))
    return out


def run_sequence_fast(seq, scen, rng_geom, pert_rngs, mu_pool, boundary, grid, sigma_col="sig", T_design=None, timers=None,
                      measure_clean=True):
    """Fast equivalent of run_sequence (same random draws in the same order). With measure_clean=False the clean map is
    generated and normalised (field proxies) but its BL measurement is skipped (geometric calibration, PILOTA_R1 P1)."""
    tm = timers if timers is not None else {}
    t0 = time.perf_counter()
    g = draw_sequence(rng_geom, seq, scen, mu_pool, boundary)
    boxes, n_enl = map_boxes(seq, g, grid)
    wcs, h_seq = seq_wcs(seq["lon_c"], g["lat"])
    U = union_cache(lonlat_union(wcs, boxes, grid), RSUN_REF_M * 100.0, (RSUN_REF_M * 100.0) ** 2 * np.radians(PIX_DEG) ** 2)
    tm["geometry+wcs"] = tm.get("geometry+wcs", 0) + time.perf_counter() - t0
    n = len(seq["t_h"])
    nv = 1 + len(pert_rngs)
    res = {k: np.full((nv, n), np.nan) for k in FIELDS}
    res["scale_capped"] = np.zeros(n, bool)
    res["truth_e"] = np.full(n, np.nan)
    T_design = seq["T"] if T_design is None else T_design
    for k in range(n):
        t1 = time.perf_counter()
        bx = boxes[k]
        xs = np.arange(bx["x_lo"], bx["x_hi"] + 1, dtype=float)
        ys = np.arange(bx["y_lo"], bx["y_hi"] + 1, dtype=float)
        br = field_on(xs, ys, comps := components(g, k, T_design[k]))
        ins = inside_on(xs[None, :], ys[:, None], bx["cx"], bx["cy"], bx["a"], bx["b"])
        P = cache_for(U, bx)
        tm["generate"] = tm.get("generate", 0) + time.perf_counter() - t1
        t1 = time.perf_counter()
        npx0, T0, Tp0 = fast_proxies(br, ins & (np.abs(br) <= measure.MAX_ABS_BR_G))
        c = T_design[k] / T0 if np.isfinite(T0) and T0 > 0 else 1.0
        if np.abs(br).max() * c > 0.9 * measure.MAX_ABS_BR_G:
            c = 0.9 * measure.MAX_ABS_BR_G / np.abs(br).max()
            res["scale_capped"][k] = True
        br *= c
        mc = fast_measure(br, ins & (np.abs(br) <= measure.MAX_ABS_BR_G), P, seq["trec"][k], boundary,
                          proxies=(npx0, T0 * c, Tp0 * c), bl=measure_clean)
        for f in FIELDS:
            res[f][0, k] = mc[f]
        # synthetic dipole before thresholds (L2 section 2): H d cos(lat) sin(gamma) of the input geometry, in Mm
        res["truth_e"][k] = g["H"] * g["d"][k] * np.cos(np.radians(g["lat"])) * np.sin(np.radians(g["gamma"][k]))
        tm["measure_clean"] = tm.get("measure_clean", 0) + time.perf_counter() - t1
        for p, prng in enumerate(pert_rngs):
            t1 = time.perf_counter()
            pd_ = perturb_draw(prng, *sigma_used(seq, k, sigma_col, scen))
            brp = br * pd_["gain"] * (1 + pd_["sig_eps"] * corr_field_on(bx, pd_["seed"]))
            insp = inside_on(xs[None, :], ys[:, None], bx["cx"] + pd_["shift"][0] * bx["a"], bx["cy"] + pd_["shift"][1] * bx["b"],
                             bx["a"], bx["b"], pd_["harm"])
            tm["perturb"] = tm.get("perturb", 0) + time.perf_counter() - t1
            t1 = time.perf_counter()
            mp_ = fast_measure(brp, insp & (np.abs(brp) <= measure.MAX_ABS_BR_G), P, seq["trec"][k], boundary)
            for f in FIELDS:
                res[f][1 + p, k] = mp_[f]
            tm["measure_pert"] = tm.get("measure_pert", 0) + time.perf_counter() - t1
        tm["n_maps"] = tm.get("n_maps", 0) + 1
        tm["pixels"] = tm.get("pixels", 0) + br.size
    res["geom"] = dict(mu=g["mu"], H=g["H"], gamma_inf=g["gamma_inf"], kappa=g["kappa"], f=g["f"], edge_cut=g["edge_cut"],
                       lat=g["lat"], cycle_true=g["cycle_true"], n_enlarged=n_enl)
    return res


EQUIV_CASES = (                                 # prefixed cases of the equivalence check (PILOTA_R1, P1)
    dict(name="nominal_sd10_compact", scen=dict(law="nominal", tilt_sd=10.0), grid="compact", t_scale=1.0),
    dict(name="half_sd15_compact", scen=dict(law="half", tilt_sd=15.0), grid="compact", t_scale=1.0),
    dict(name="double_sd5_londouble", scen=dict(law="double", tilt_sd=5.0, lon_double=True), grid="compact", t_scale=1.0),
    dict(name="weak_T_x0.06_near_thresholds", scen=dict(law="nominal", tilt_sd=10.0), grid="compact", t_scale=0.06),
    dict(name="weak_T_x0.12_near_thresholds", scen=dict(law="constant", tilt_sd=10.0), grid="compact", t_scale=0.12),
    dict(name="nominal_sd10_full", scen=dict(law="nominal", tilt_sd=10.0), grid="full", t_scale=1.0),
)


def check_equivalence(design_path, n_seq=40, n_pert=2, seed=SEED_SCRATCH + 17):
    """Reference path (run_sequence + measure_map with measure_v84 and field_proxies) against the numpy fast path and the
    numba path, on prefixed sequences and cases (PILOTA_R1 P1): same draws, Codex tolerance."""
    import pickle
    with open(design_path, "rb") as f:
        Dg = pickle.load(f)
    seqs, B = seq_list(Dg), fast_boundary()
    pick = np.random.default_rng(seed).choice(len(seqs), n_seq, replace=False)
    if K is None:
        raise SystemExit("check_equivalence requires numba (PILOTA_R2, Q1): the numba path must be compared explicitly")
    paths = {"np": run_sequence_fast, "nb": run_sequence_nb}
    report, ok_all = [], True
    for case in EQUIV_CASES:
        tt = {k: 0.0 for k in ["ref", *paths]}
        acc = {k: {f: [] for f in FIELDS} for k in tt}
        n_cap = n_maps = 0
        for j in pick:
            s = seqs[j]
            Td = s["T"] * case["t_scale"]

            def args(v):
                return (np.random.default_rng([seed, v, s["harp"]]),
                        [np.random.default_rng([seed, v + 1 + p, s["harp"]]) for p in range(n_pert)])
            for name, fn in [("ref", run_sequence), *paths.items()]:
                t0 = time.perf_counter()
                r = fn(s, case["scen"], *args(0), Dg["mu_pool"], B, case["grid"], T_design=Td)
                tt[name] += time.perf_counter() - t0
                for f in FIELDS:
                    acc[name][f].append(r[f].ravel())
                if name == "ref":
                    n_cap += int(r["scale_capped"].sum())
            n_maps += len(s["t_h"])
        acc = {k: {f: np.concatenate(v) for f, v in d.items()} for k, d in acc.items()}
        ref = acc["ref"]
        npol = np.minimum(ref["npos"], ref["nneg"])
        row = dict(case=case["name"], maps=n_maps, versions=1 + n_pert, valid_frac=float(np.mean(ref["valid_bl"] == 1)),
                   n_npol_10_40=int(np.sum((npol >= 10) & (npol < 40))), n_npol_lt20=int(np.sum((npol > 0) & (npol < MIN_POL_PX))),
                   capped=n_cap, ms_per_map_version={k: 1e3 * v / n_maps / (1 + n_pert) for k, v in tt.items()})
        for name in paths:
            bad, worst = compare_fields(ref, acc[name])
            if not np.array_equal(response_ok(ref), response_ok(acc[name])):   # L1 section 1 selection, map by map
                bad.append("selection")
            row[f"n_selected_{name}"] = int(response_ok(acc[name]).sum())
            row[f"mismatches_{name}"], row[f"worst_excess_{name}"] = bad, worst
            ok_all &= not bad
        report.append(row)
        print(json.dumps(row, default=float))
    return ok_all, report


def response_ok(m):
    """Per-map L1 section 1 response filter and derivative admissibility (T finite and > 0), as in epochs_from."""
    T = np.asarray(m["T"], float)
    return ((np.asarray(m["valid_bl"]) == 1) & (np.asarray(m["npos"]) >= MIN_POL_PX) & (np.asarray(m["nneg"]) >= MIN_POL_PX)
            & np.isfinite(m["d_Mm"]) & (np.nan_to_num(m["d_Mm"]) > 0) & np.isfinite(m["lat"]) & np.isfinite(m["sintilt"])
            & np.isin(m["hale"], (-1, 1)) & np.isfinite(T) & (np.nan_to_num(T) > 0))


def compare_fields(ref, fast, tol_abs=1e-8, tol_rel=1e-6):
    """Codex tolerance (PILOTA_R1, P1): integers and missing values identical; floats within tol_abs + tol_rel |ref|."""
    bad = []
    for f in ("npix", "npos", "nneg", "valid_bl", "hale", "cycle"):
        a, b = np.asarray(ref[f], float), np.asarray(fast[f], float)
        if not np.array_equal(np.isnan(a), np.isnan(b)) or not np.array_equal(a[~np.isnan(a)], b[~np.isnan(b)]):
            bad.append(f)
    worst = {}
    for f in ("T", "Tp", "e", "e_pix", "e_pix_bal", "d_Mm", "sintilt", "lat"):
        a, b = np.asarray(ref[f], float), np.asarray(fast[f], float)
        if not np.array_equal(np.isnan(a), np.isnan(b)):
            bad.append(f + ":nan")
            continue
        m = ~np.isnan(a)
        exc = np.abs(a[m] - b[m]) - (tol_abs + tol_rel * np.abs(a[m]))
        worst[f] = float(exc.max()) if exc.size else -np.inf
        if exc.size and exc.max() > 0:
            bad.append(f)
    return bad, worst


# ------------------------------------------------------------------ numba pixel path (PILOTA_R2): same draws, fused kernels
try:
    import local_dq_l14_kernels as K  # noqa: E402
    assert K.THR == measure.THRESHOLD_G and K.MAXB == measure.MAX_ABS_BR_G
except ImportError:                      # the reference and numpy paths stay usable without numba
    K = None
from scipy.ndimage._filters import _gaussian_kernel1d  # noqa: E402

_RAD = int(4.0 * L0.SIGMA_PX + 0.5)
W_GAUSS = _gaussian_kernel1d(L0.SIGMA_PX, 0, _RAD)[::-1].copy()
_E = np.zeros(0)

def proxies_nb(brp, mask, npix):
    if npix == 0:
        return 0, np.nan, np.nan
    if min(brp.shape) <= 2 * _RAD:      # single reflection in the kernel: tiny boxes go through scipy (never in the design)
        return fast_proxies(brp, mask)
    v = K.smooth_abs_on_mask(brp, W_GAUSS, mask)
    return npix, L0.T_FACTOR * float(v.max()), L0.T_FACTOR * float(np.percentile(v, L0.PCTL))

def _c(V):
    if np.linalg.norm(V) == 0:
        return np.nan, np.nan
    return geo.to_lonlat(V)

def from_sums(npix, T, Tp, npos, nneg, Sp, Sn, Vp, Vn, P, t_rec, boundary):
    out = dict(npix=npix, T=T, Tp=Tp, valid_bl=0, npos=npos, nneg=nneg, d_Mm=np.nan, sintilt=np.nan, lat=np.nan, hale=0,
               phi=0.0, cycle=np.nan, e=np.nan, e_pix=np.nan, e_pix_bal=np.nan)
    phi_pos, phi_neg = float(Sp * P["area"]), float(-Sn * P["area"])
    phi = phi_pos + phi_neg
    out["phi"] = phi
    if npos + nneg == 0 or npix == 0:
        return out
    lat_m = _c(Vp + Vn)[1]
    c, _, _ = cyc.assign_cycle(measure.parse_trec(t_rec), lat_m, boundary)
    out.update(lat=lat_m, cycle=c)
    if npos == 0 or nneg == 0 or not np.isfinite(phi):
        return out
    lp, ln = _c(Vp), _c(Vn)
    d_cm = float(np.radians(geo.great_circle_deg(*lp, *ln)) * P["r_cm"])
    leading = 1 if abs(geo.tilt_deg(ln, lp)) < 90.0 else -1
    lead, follow = (lp, ln) if leading == 1 else (ln, lp)
    sintilt = float(np.sin(np.radians(geo.tilt_deg(lead, follow))))
    exp_lead = cyc.expected_leading_sign(int(c), lat_m)
    hale = 1 if leading == exp_lead else -1
    coslat = float(np.cos(np.radians(lat_m)))
    s_bl = hale * phi * d_cm * coslat * sintilt
    out.update(d_Mm=d_cm / 1e8, sintilt=sintilt, hale=hale)
    if all(np.isfinite(x) for x in (d_cm, lat_m, coslat, sintilt, s_bl)):
        out["valid_bl"] = 1
        s = np.sign(lat_m) if lat_m != 0 else 1.0
        out["e"] = float(s * s_bl / phi / 1e8)
        rmm = P["r_cm"] / 1e8
        out["e_pix"] = float(-s * exp_lead * 2 * rmm * (Vp[2] - Vn[2]) / (Sp - Sn))
        out["e_pix_bal"] = float(-s * exp_lead * 2 * rmm * 0.5 * (Vp[2] / Sp - Vn[2] / (-Sn)))
    return out

def run_sequence_nb(seq, scen, rng_geom, pert_rngs, mu_pool, boundary, grid, sigma_col="sig", T_design=None, timers=None,
                    measure_clean=True, sigma_cols=None):
    """Numba path; sigma_cols (optional) gives the noise-scale column of each perturbation (both L0 scales on the same
    clean maps, PILOTA_R2)."""
    tm = timers if timers is not None else {}
    t0 = time.perf_counter()
    g = draw_sequence(rng_geom, seq, scen, mu_pool, boundary)
    boxes, n_enl = map_boxes(seq, g, grid)
    wcs, h_seq = seq_wcs(seq["lon_c"], g["lat"])
    U = union_cache(lonlat_union(wcs, boxes, grid), RSUN_REF_M * 100.0, (RSUN_REF_M * 100.0) ** 2 * np.radians(PIX_DEG) ** 2)
    tm["geometry+wcs"] = tm.get("geometry+wcs", 0) + time.perf_counter() - t0
    n = len(seq["t_h"]); nv = 1 + len(pert_rngs)
    res = {k: np.full((nv, n), np.nan) for k in FIELDS}
    res["scale_capped"] = np.zeros(n, bool); res["truth_e"] = np.full(n, np.nan); res["flux_mask"] = np.full(n, np.nan)
    T_design = seq["T"] if T_design is None else T_design
    pc = CONFIG["perturbation"]
    E1 = np.zeros((1, 1))
    for k in range(n):
        t1 = time.perf_counter()
        bx = boxes[k]
        xs = np.arange(bx["x_lo"], bx["x_hi"] + 1, dtype=float)
        ys = np.arange(bx["y_lo"], bx["y_hi"] + 1, dtype=float)
        br = field_on(xs, ys, components(g, k, T_design[k]))
        P = cache_for(U, bx)
        brp = np.empty_like(br); mask = np.empty(br.shape, bool)
        tm["generate"] = tm.get("generate", 0) + time.perf_counter() - t1
        t1 = time.perf_counter()
        npx0 = K.perturb_mask_sums(br, 1.0, 0.0, False, E1, 4, 0.0, 1.0, 0, 0, 0, 0, xs, ys, bx["cx"], bx["cy"], bx["a"], bx["b"],
                                      _E, _E, _E, False, P["fin"], P["ux"], P["uy"], P["uz"], brp, mask)[0]
        _, T0, Tp0 = proxies_nb(br, mask, npx0)
        c = T_design[k] / T0 if np.isfinite(T0) and T0 > 0 else 1.0
        mx = np.abs(br).max()
        if mx * c > 0.9 * measure.MAX_ABS_BR_G:
            c = 0.9 * measure.MAX_ABS_BR_G / mx
            res["scale_capped"][k] = True
        br *= c
        res["flux_mask"][k] = float(np.abs(br)[mask & (np.abs(br) <= measure.MAX_ABS_BR_G)].sum())   # P7, descriptive
        if measure_clean:
            r = K.perturb_mask_sums(br, 1.0, 0.0, False, E1, 4, 0.0, 1.0, 0, 0, 0, 0, xs, ys, bx["cx"], bx["cy"], bx["a"], bx["b"],
                                       _E, _E, _E, False, P["fin"], P["ux"], P["uy"], P["uz"], brp, mask)
            mc = from_sums(npx0, T0 * c, Tp0 * c, *r[1:], P, seq["trec"][k], boundary)
        else:
            mc = dict(npix=npx0, T=T0 * c, Tp=Tp0 * c)
        for f in FIELDS:
            res[f][0, k] = mc.get(f, np.nan)
        res["truth_e"][k] = g["H"] * g["d"][k] * np.cos(np.radians(g["lat"])) * np.sin(np.radians(g["gamma"][k]))
        tm["measure_clean"] = tm.get("measure_clean", 0) + time.perf_counter() - t1
        cx0, cx1, cy0, cy1 = bx["compact"]
        cny, cnx = cy1 - cy0 + 1, cx1 - cx0 + 1
        oy, ox = cy0 - bx["y_lo"], cx0 - bx["x_lo"]
        for p, prng in enumerate(pert_rngs):
            t1 = time.perf_counter()
            scol = sigma_col if sigma_cols is None else sigma_cols[p]
            pd_ = perturb_draw(prng, *sigma_used(seq, k, scol, scen))
            rng = np.random.default_rng(pd_["seed"])
            cc = pc["coarse"]
            wco = gaussian_filter(rng.normal(size=(cny // cc + 3, cnx // cc + 3)), pc["corr_length_Mm"] / MM_PX / cc, mode="wrap")
            zm, zs = K.zfield_stats(wco, cc, cny, cnx)
            hk = np.array([h[0] for h in pd_["harm"]], float); hcf = np.array([h[1] for h in pd_["harm"]]); hph = np.array([h[2] for h in pd_["harm"]])
            r = K.perturb_mask_sums(br, pd_["gain"], pd_["sig_eps"], True, wco, cc, zm, zs, oy, ox, cny, cnx, xs, ys,
                                       bx["cx"] + pd_["shift"][0] * bx["a"], bx["cy"] + pd_["shift"][1] * bx["b"], bx["a"], bx["b"],
                                       hk, hcf, hph, True, P["fin"], P["ux"], P["uy"], P["uz"], brp, mask)
            tm["perturb"] = tm.get("perturb", 0) + time.perf_counter() - t1
            t1 = time.perf_counter()
            npx, T, Tp = proxies_nb(brp, mask, r[0])
            mp_ = from_sums(npx, T, Tp, *r[1:], P, seq["trec"][k], boundary)
            for f in FIELDS:
                res[f][1 + p, k] = mp_[f]
            tm["measure_pert"] = tm.get("measure_pert", 0) + time.perf_counter() - t1
        tm["n_maps"] = tm.get("n_maps", 0) + 1
        tm["pixels"] = tm.get("pixels", 0) + br.size
    res["geom"] = dict(mu=g["mu"], H=g["H"], gamma_inf=g["gamma_inf"], kappa=g["kappa"], f=g["f"], edge_cut=g["edge_cut"],
                       lat=g["lat"], cycle_true=g["cycle_true"], n_enlarged=n_enl)
    return res


# ------------------------------------------------------------------ levels with Joy's law (PILOTA_R1, P4)
JOY = dict(target_slope_deg=16.05, rho_grid=tuple(np.round(np.arange(0.0, 0.2001, 0.005), 3)), seed=SEED_SCRATCH + 41,
           n_geom_tune=20, n_geom_confirm=20, rho=0.040)   # tuned 28/12 (TUNE_JOY.json): slope 15.80 deg, confirmation 16.97 deg


def assign_levels(rng, seqs, mu_pool, rho):
    """Gaussian-copula rank coupling of the R1 levels with sin|lat| of the sequences: the multiset of the drawn levels is kept
    (sorted levels assigned in the order of rho * Phi^-1(rank of sin|lat|) + sqrt(1 - rho^2) * N(0, 1)). Returns {HARP: mu}."""
    from scipy.special import ndtri
    n = len(seqs)
    mu = np.sort(rng.choice(mu_pool, n))
    s = np.array([np.sin(np.radians(abs(np.median(q["lat"])))) for q in seqs])
    zl = ndtri((np.argsort(np.argsort(s, kind="stable"), kind="stable") + 0.5) / n)
    t = rho * zl + np.sqrt(max(1 - rho * rho, 0.0)) * rng.normal(size=n)
    out = np.empty(n)
    out[np.argsort(t, kind="stable")] = mu
    return {int(q["harp"]): float(m) for q, m in zip(seqs, out)}


def joy_stats(Dg, seqs, rho, seed, n_geom, scen=None):
    """OLS slope (deg) of the final signed tilt gamma_inf (after conversion and clipping) on sin|lat|, and clipping fraction,
    pooled over n_geom geometries (no pixels: draw_sequence only)."""
    scen = dict(law="nominal", tilt_sd=10.0) if scen is None else scen
    B = fast_boundary()
    xs, gs, clip = [], [], []
    for g in range(n_geom):
        lv = assign_levels(np.random.default_rng([seed, g, 0]), seqs, Dg["mu_pool"], rho)
        for q in seqs:
            G = draw_sequence(np.random.default_rng([seed, g, 1, q["harp"]]), q, {**scen, "force_mu": lv[q["harp"]]}, Dg["mu_pool"], B)
            xs.append(np.sin(np.radians(abs(G["lat"]))))
            gs.append(G["gamma_inf"])
            clip.append(abs(np.sin(np.radians(G["gamma_inf"]))) >= CONFIG["levels"]["max_abs_sin"] - 1e-12)
    x, y = np.array(xs), np.array(gs)
    slope = float(np.polyfit(x, y, 1)[0])
    return dict(rho=rho, slope_deg=slope, clip_frac=float(np.mean(clip)), mean_gamma=float(y.mean()), n=int(x.size))


def tune_joy(design_path):
    import pickle
    with open(design_path, "rb") as f:
        Dg = pickle.load(f)
    seqs = seq_list(Dg)
    rows = [joy_stats(Dg, seqs, r, JOY["seed"], JOY["n_geom_tune"]) for r in JOY["rho_grid"]]
    for r in rows:
        print(json.dumps(r), flush=True)
    best = min(rows, key=lambda r: (abs(r["slope_deg"] - JOY["target_slope_deg"]), r["rho"]))
    conf = joy_stats(Dg, seqs, best["rho"], JOY["seed"] + 1, JOY["n_geom_confirm"])
    return dict(joy=JOY, grid=rows, chosen_rho=best["rho"], confirmation=conf)


# ------------------------------------------------------------------ noise tuning (PILOTA_R1, P3)
TUNE = dict(seed=SEED_SCRATCH + 31, n_tune=500, n_confirm=500, n_pert=3, k_eps=(0.50, 0.625, 0.75, 0.875, 1.00),
            edge_sd=(0.0025, 0.005, 0.01, 0.02), band=(0.90, 1.10),
            tie_break="min max|SD(z)-1| over the two scales, then smaller edge_sd, then smaller k_eps")


_TW = {}


def _tune_init(design_path):
    import pickle
    with open(design_path, "rb") as f:
        _TW["Dg"] = pickle.load(f)
    _TW["seqs"] = seq_list(_TW["Dg"])
    _TW["B"] = fast_boundary()


def _tune_one(args):
    """z of one sequence for one (k_eps, edge_sd) and one noise scale (numba path); edge-cut flag for the breakdown."""
    j, seed, sigma_col, ke, es = args
    pc = CONFIG["perturbation"]
    pc["k_eps"], pc["edge_sd"] = ke, es
    s = _TW["seqs"][j]
    r = run_sequence_nb(s, dict(law="nominal", tilt_sd=10.0), np.random.default_rng([seed, 0, s["harp"]]),
                        [np.random.default_rng([seed, 1 + p, s["harp"]]) for p in range(TUNE["n_pert"])], _TW["Dg"]["mu_pool"],
                        _TW["B"], "compact", sigma_col=sigma_col, measure_clean=False)
    z = ((np.log(r["T"][1:]) - np.log(r["T"][0])) / s[sigma_col][None, :]).ravel()
    return z, bool(r["geom"]["edge_cut"])


def _zsum(z):
    z = z[np.isfinite(z)]
    if z.size == 0:
        return dict(n=0)
    return dict(n=int(z.size), mean=float(z.mean()), sd=float(z.std()), mad_sd=float(1.4826 * np.median(np.abs(z - np.median(z)))),
                frac_abs_gt4=float(np.mean(np.abs(z) > 4)), max_abs=float(np.abs(z).max()))


def _z_stats(pool, which, seed, sigma_col, ke, es):
    out = pool.map(_tune_one, [(j, seed, sigma_col, ke, es) for j in which], chunksize=4)
    z = np.concatenate([o[0] for o in out])
    ze = np.concatenate([o[0] for o in out if o[1]] or [np.zeros(0)])
    zo = np.concatenate([o[0] for o in out if not o[1]] or [np.zeros(0)])
    return dict(**_zsum(z), edge_cut=_zsum(ze), other=_zsum(zo))


def tune_noise(design_path, workers=8):
    """PILOTA_R3 (P3, option A): grid over (k_eps, edge_sd) on 500 prefixed HARPs, common pair for the two L0 noise scales, edge
    amplitudes proportional to scale used / primary scale; confirmation on the next 500 HARPs with distinct seeds (SD in
    [0.90, 1.10] for both scales, tails and edge-cut sequences kept; breakdown edge-cut / other reported)."""
    import pickle
    with open(design_path, "rb") as f:
        Dg = pickle.load(f)
    seqs = seq_list(Dg)
    perm = np.random.default_rng(TUNE["seed"]).permutation(len(seqs))
    tune_idx, conf_idx = perm[:TUNE["n_tune"]], perm[TUNE["n_tune"]:TUNE["n_tune"] + TUNE["n_confirm"]]
    rows = []
    with mp.get_context("fork").Pool(workers, initializer=_tune_init, initargs=(design_path,)) as pool:
        for ke in TUNE["k_eps"]:
            for es in TUNE["edge_sd"]:
                st = {sc: _z_stats(pool, tune_idx, TUNE["seed"], sc, ke, es) for sc in ("sig", "sig_alt")}
                obj = max(abs(st["sig"]["sd"] - 1), abs(st["sig_alt"]["sd"] - 1))
                rows.append(dict(k_eps=ke, edge_sd=es, objective=obj, stats=st))
                print(json.dumps(dict(k_eps=ke, edge_sd=es, objective=obj, sd=st["sig"]["sd"], sd_alt=st["sig_alt"]["sd"])), flush=True)
        best = sorted(rows, key=lambda r: (round(r["objective"], 12), r["edge_sd"], r["k_eps"]))[0]
        conf = {sc: _z_stats(pool, conf_idx, TUNE["seed"] + 1, sc, best["k_eps"], best["edge_sd"]) for sc in ("sig", "sig_alt")}
    ok = all(TUNE["band"][0] <= conf[sc]["sd"] <= TUNE["band"][1] for sc in conf)
    return dict(tune=TUNE, grid=rows, chosen=dict(k_eps=best["k_eps"], edge_sd=best["edge_sd"]), confirmation=conf, passed=ok,
                tune_harps=[int(seqs[j]["harp"]) for j in tune_idx], confirm_harps=[int(seqs[j]["harp"]) for j in conf_idx])


# ------------------------------------------------------------------ full-design equivalence (PILOTA_R2 Q1, before the freeze)
def _equiv_one(args):
    j, seed, mu = args
    q = _TW["seqs"][j]
    scen = dict(law="nominal", tilt_sd=10.0, force_mu=mu)
    rg = lambda: (np.random.default_rng([seed, 0, q["harp"]]), [np.random.default_rng([seed, 1, q["harp"]])])  # noqa: E731
    r_ref = run_sequence(q, scen, *rg(), _TW["Dg"]["mu_pool"], _TW["B"], "compact")
    r_nb = run_sequence_nb(q, scen, *rg(), _TW["Dg"]["mu_pool"], _TW["B"], "compact", measure_clean=True)
    return j, {f: r_ref[f] for f in FIELDS}, {f: r_nb[f] for f in FIELDS}


def equiv_full(design_path, rho, seed=SEED_SCRATCH + 61, workers=8):
    """Reference path against the numba path on the WHOLE design (one nominal geometry, clean + one perturbation): every map
    field within the Codex tolerance, identical L1 selection of the epochs and the same fits (statistic, a, b, Delta)."""
    import pickle
    with open(design_path, "rb") as f:
        Dg = pickle.load(f)
    seqs = seq_list(Dg)
    lv = assign_levels(np.random.default_rng([seed, 9]), seqs, Dg["mu_pool"], rho)
    nm = len(Dg["maps"])
    A = {f: np.full((2, nm), np.nan) for f in FIELDS}
    Bm = {f: np.full((2, nm), np.nan) for f in FIELDS}
    with mp.get_context("fork").Pool(workers, initializer=_tune_init, initargs=(design_path,)) as pool:
        for j, ra, rb in pool.imap_unordered(_equiv_one, [(j, seed, lv[q["harp"]]) for j, q in enumerate(seqs)], chunksize=8):
            for f in FIELDS:
                A[f][:, seqs[j]["idx"]] = ra[f]
                Bm[f][:, seqs[j]["idx"]] = rb[f]
    bad, worst = compare_fields({f: A[f].ravel() for f in FIELDS}, {f: Bm[f].ravel() for f in FIELDS})
    out = dict(maps=nm, mismatches=bad, worst_excess=worst)
    for v in (0, 1):
        Xa, Xb = epochs_from(A, Dg, v), epochs_from(Bm, Dg, v)
        out[f"v{v}_selection_identical"] = bool(np.array_equal(Xa["sel"], Xb["sel"]))
        out[f"v{v}_n_selected"] = int(Xa["sel"].sum())
        fa = fit_m1_m2(FitData(Xa["e"][Xa["sel"]], Xa["T"][Xa["sel"]], Xa["Tdot"][Xa["sel"]], Xa["x"][Xa["sel"]], Xa["b0"][Xa["sel"]],
                               Xa["key"][Xa["sel"]], Xa["harp"][Xa["sel"]], refs=Dg["refs"]))
        fb = fit_m1_m2(FitData(Xb["e"][Xb["sel"]], Xb["T"][Xb["sel"]], Xb["Tdot"][Xb["sel"]], Xb["x"][Xb["sel"]], Xb["b0"][Xb["sel"]],
                               Xb["key"][Xb["sel"]], Xb["harp"][Xb["sel"]], refs=Dg["refs"]))
        out[f"v{v}_fit"] = {k: [fa[k] if not isinstance(fa[k], list) else fa[k][0], fb[k] if not isinstance(fb[k], list) else fb[k][0]]
                            for k in ("stat", "a", "b", "delta")}
        out[f"v{v}_fit_flags_equal"] = bool(fa["conv"] == fb["conv"] and fa["at_bound"] == fb["at_bound"])
        out[f"v{v}_fit_within_tol"] = bool(all(abs(x - y) <= 1e-8 + 1e-6 * abs(x) for x, y in out[f"v{v}_fit"].values()))
    out["passed"] = bool((not bad) and all(out[f"v{v}_{k}"] for v in (0, 1)
                                           for k in ("selection_identical", "fit_flags_equal", "fit_within_tol")))
    return out


# ------------------------------------------------------------------ realism vs L0-A1 (PILOTA_R1, P7; descriptive)
REALISM = dict(seed=SEED_SCRATCH + 51, n_geom=3, laws=("nominal", "half", "double", "constant"), M=44)


def _flux_one(args):
    j, law, g, rho_lv = args
    q = _TW["seqs"][j]
    r = run_sequence_nb(q, dict(law=law, tilt_sd=10.0, force_mu=rho_lv), np.random.default_rng([REALISM["seed"], g, q["harp"]]),
                        [], _TW["Dg"]["mu_pool"], _TW["B"], "compact", measure_clean=False)
    return j, r["flux_mask"]


def l0a1_windows(meta, harps, tmax, M):
    """Per HARP and branch: start hours of the admissible 48-h windows starting at 12 TAI (L0-A1 sections 3-4 rules)."""
    import local_dq_l0a1 as A1
    out = {}
    for h, g in meta[meta.HARPNUM.isin(harps)].groupby("HARPNUM"):
        tm = tmax.get(h, np.nan)
        if not np.isfinite(tm):
            continue
        t0, n, present, a = A1.hourly_grid(g)
        lon = a["LON_FWT"]
        off = present & np.isfinite(lon) & (np.abs(lon) > A1.LON_DISK)
        ok = np.isin(a["QUALITY"], L0.QUAL_OK) & (a["USFLUX"] > 0) & np.isfinite(lon) & (np.abs(lon) <= A1.LON_DISK) & np.isfinite(a["USFLUX"])
        st = np.arange(max(n - A1.WIN, 0))
        cs_off, cs = np.concatenate([[0], np.cumsum(off)]), np.concatenate([[0], np.cumsum(ok)])
        adm = ok[st] & ok[st + A1.WIN] & ((cs_off[st + A1.WIN + 1] - cs_off[st]) == 0) & ((cs[st + A1.WIN + 1] - cs[st]) >= M)
        hours = np.arange(t0, t0 + n)
        tmi = int(np.rint(tm)) - t0
        for br, inb in (("growth", st + A1.WIN < tmi), ("decay", st > tmi)):
            w = st[adm & inb & ((hours[st] % 24) == 12)]
            out[(int(h), br)] = (hours[w], a["USFLUX"][w], a["USFLUX"][w + A1.WIN])
    return out


def realism_l0a1(design_path, rho, workers=8):
    """P7: same 12-TAI 48-h windows, admissible on the observed side (L0-A1) and with both synthetic ends available; max
    directional slope and its relative value (100 x 24 h x slope / X(s)) for USFLUX and for the clean synthetic sum of |Br|
    over the mask; coverage and per HARP-branch differences by branch. Descriptive, not a threshold."""
    import glob as _glob
    import pickle
    with open(design_path, "rb") as f:
        Dg = pickle.load(f)
    seqs = seq_list(Dg)
    acc = L0.Access()
    meta = pd.concat([acc.read_csv(f, "metadata", ("HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"))
                      for f in sorted(_glob.glob(L0.META_GLOB))], ignore_index=True)
    harps = [q["harp"] for q in seqs]
    meta, _, _ = L0.dedup_metadata(meta[meta.HARPNUM.isin(harps)])
    meta = meta.copy()
    meta["t_h"] = L0.t_hours(meta.T_REC)
    meta["AREA_ACR"] = np.nan
    tmax, _ = L0.flux_max(meta)
    W = l0a1_windows(meta, harps, tmax, REALISM["M"])
    tmap = {q["harp"]: {int(round(t)): i for i, t in enumerate(q["t_h"])} for q in seqs}

    def best(starts, x0, x1, sgn):
        if len(starts) == 0:
            return np.nan
        sl = sgn * (x1 - x0) / 48.0
        k = int(np.argmax(sl))
        return 100.0 * 24.0 * sl[k] / x0[k] if x0[k] > 0 else np.nan
    rows = []
    with mp.get_context("fork").Pool(workers, initializer=_tune_init, initargs=(design_path,)) as pool:
        for law in REALISM["laws"]:
            for g in range(REALISM["n_geom"]):
                lv = assign_levels(np.random.default_rng([REALISM["seed"], g, 0]), seqs, Dg["mu_pool"], rho)
                F = dict(pool.map(_flux_one, [(j, law, g, lv[q["harp"]]) for j, q in enumerate(seqs)], chunksize=8))
                for j, q in enumerate(seqs):
                    for br, sgn in (("growth", 1.0), ("decay", -1.0)):
                        st, u0, u1 = W.get((q["harp"], br), (np.zeros(0), np.zeros(0), np.zeros(0)))
                        keep = [k for k, s0 in enumerate(st) if int(s0) in tmap[q["harp"]] and int(s0) + 48 in tmap[q["harp"]]]
                        if not keep:
                            continue
                        i0 = np.array([tmap[q["harp"]][int(st[k])] for k in keep])
                        i1 = np.array([tmap[q["harp"]][int(st[k]) + 48] for k in keep])
                        rows.append(dict(law=law, g=g, harp=q["harp"], branch=br, n_windows=len(keep),
                                         obs_rel=best(st[keep], u0[keep], u1[keep], sgn),
                                         syn_rel=best(st[keep], F[j][i0], F[j][i1], sgn)))
    R = pd.DataFrame(rows)
    R["diff"] = R.syn_rel - R.obs_rel
    summ = {}
    for (law, br), q in R.groupby(["law", "branch"]):
        summ[f"{law}/{br}"] = dict(n_harp_branch=int(q[q.g == 0].shape[0]), obs_median=float(q.obs_rel.median()),
                                   syn_median=float(q.syn_rel.median()), diff_median=float(q["diff"].median()),
                                   obs_q25_75=[float(q.obs_rel.quantile(.25)), float(q.obs_rel.quantile(.75))],
                                   syn_q25_75=[float(q.syn_rel.quantile(.25)), float(q.syn_rel.quantile(.75))])
    return dict(realism=REALISM, rho=rho, coverage_harp_branch={br: int(sum(1 for k in W if k[1] == br and len(W[k][0])))
                                                                 for br in ("growth", "decay")},
                summary=summ, access=acc.tables), R


# ------------------------------------------------------------------ L1 model fit (variable projection, LM)
class FitData:
    def __init__(self, y, T, Tdot, x, b0, grp, harp, bcode=None, nb=1, refs=None):
        self.y = np.asarray(y, float)
        self.u = (np.asarray(T, float) / T_SCALE) ** 2
        self.v = (np.asarray(Tdot, float) / TDOT_SCALE) ** 2
        x = np.asarray(x, float)
        self.X = np.column_stack([x, x * x, np.asarray(b0, float) / B0_SCALE])
        _, self.grp = np.unique(grp, return_inverse=True)
        self.ng = int(self.grp.max()) + 1
        _, self.harp = np.unique(harp, return_inverse=True)
        self.nh = int(self.harp.max()) + 1
        self.bcode = np.zeros(len(self.y), int) if bcode is None else np.asarray(bcode, int)
        self.nb = nb
        self.refs = refs
        ref_u = [] if refs is None else [(refs["T_ref"] / T_SCALE) ** 2] * 2
        ref_v = [] if refs is None else [(refs["v25"] / TDOT_SCALE) ** 2, (refs["v75"] / TDOT_SCALE) ** 2]
        self.ref_u, self.ref_v = np.array(ref_u), np.array(ref_v)


def _parts(th, D):
    a, b, c = th[0], th[1:1 + D.nb], th[1 + D.nb:]
    den = 1 + a * D.u + b[D.bcode] * D.v
    G = 1 + D.X @ c
    return den, G


def _feasible(th, D, eps, w=None):
    """Positivity of q's denominator and of G on the rows with positive weight (a HARP not drawn by the bootstrap does not
    constrain, as with materialised resampling; CODICE_L3_R1) and at the references."""
    den, G = _parts(th, D)
    if w is not None:
        pos = w > 0
        den, G = den[pos], G[pos]
    m = min(den.min(), G.min())
    if len(D.ref_u):
        for j in range(D.nb):
            m = min(m, (1 + th[0] * D.ref_u + th[1 + j] * D.ref_v).min())
    return m > eps, m


def _sse(th, D, w):
    den, G = _parts(th, D)
    f = G / den
    Sff = np.bincount(D.grp, w * f * f, D.ng)
    Sfy = np.bincount(D.grp, w * f * D.y, D.ng)
    e = np.where(Sff > 0, Sfy / np.where(Sff > 0, Sff, 1), 0.0)
    r = D.y - e[D.grp] * f
    return float((w * r * r).sum()), r, e, f, den, G, Sff


def fit(D, free, th0, w=None):
    """LM with variable projection (Kaufman Jacobian); theta = [a, b_1..b_nb, c1, c2, c3]; 'free' boolean mask.
    Positivity of q's denominator and of G on the data and at the references (margin eps_pos) is kept by step control."""
    cf = CONFIG["fit"]
    w = np.ones(len(D.y)) if w is None else np.asarray(w, float)
    th = np.array(th0, float)
    ok, _ = _feasible(th, D, cf["eps_pos"], w)
    if not ok:
        th[:] = 0.0
    sse, r, e, f, den, G, Sff = _sse(th, D, w)
    lam, it, conv = 1e-3, 0, False
    idx = np.flatnonzero(free)
    for it in range(cf["max_iter"]):
        E = e[D.grp]
        cols = []
        for j in idx:
            if j == 0:
                df = -G * D.u / den ** 2
            elif j <= D.nb:
                df = -G * D.v * (D.bcode == j - 1) / den ** 2
            else:
                df = D.X[:, j - 1 - D.nb] / den
            v = E * df
            proj = np.bincount(D.grp, w * f * v, D.ng) / np.where(Sff > 0, Sff, 1)
            cols.append(-(v - f * proj[D.grp]))
        J = np.column_stack(cols)
        JW = J * w[:, None]
        A = J.T @ JW
        g = JW.T @ r
        improved = False
        for _ in range(30):
            step = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), g)
            tn = th.copy()
            tn[idx] += step
            if _feasible(tn, D, cf["eps_pos"], w)[0]:
                sn = _sse(tn, D, w)
                if sn[0] < sse:
                    rel = (sse - sn[0]) / max(sse, 1e-300)
                    th, (sse, r, e, f, den, G, Sff) = tn, sn
                    lam = max(lam / 10, 1e-12)
                    improved = True
                    break
            lam *= 10
        if not improved or rel < cf["tol"]:
            conv = True
            break
    margin = _feasible(th, D, -np.inf, w)[1]
    return dict(theta=th, sse=sse, e=e, iters=it + 1, converged=conv, at_bound=bool(margin < 2 * cf["eps_pos"]))


def fit_fast(D, free, th0, w=None):
    """Compiled version of fit (local_dq_l14_kernels.fit_nb, same algorithm and stopping rules); same returned fields."""
    cf = CONFIG["fit"]
    w = np.ones(len(D.y)) if w is None else np.asarray(w, float)
    if not hasattr(D, "_nb"):
        D._nb = (np.ascontiguousarray(D.y), np.ascontiguousarray(D.u), np.ascontiguousarray(D.v), np.ascontiguousarray(D.X),
                 D.grp.astype(np.int64), int(D.ng), D.bcode.astype(np.int64), int(D.nb),
                 np.asarray(D.ref_u, float).reshape(-1), np.asarray(D.ref_v, float).reshape(-1))
        if D.ref_u.size == 0:
            D._nb = D._nb[:8] + (np.zeros(0), np.zeros(0))
    y, u, v, X, grp, ng, bcode, nb, ru, rv = D._nb
    th, sse, e, iters, conv, margin = K.fit_nb(y, u, v, X, grp, ng, bcode, nb, np.ascontiguousarray(w), ru, rv,
                                               np.flatnonzero(free).astype(np.int64), np.asarray(th0, float), cf["eps_pos"],
                                               cf["max_iter"], cf["tol"])
    return dict(theta=th, sse=float(sse), e=e, iters=int(iters), converged=bool(conv), at_bound=bool(margin < 2 * cf["eps_pos"]))


def q_of(a, b, T, Tdot):
    return 1.0 / (1 + a * (T / T_SCALE) ** 2 + b * (Tdot / TDOT_SCALE) ** 2)


def delta_ref(a, b, refs):
    return 100.0 * (1 - q_of(a, b, refs["T_ref"], refs["v75"]) / q_of(a, b, refs["T_ref"], refs["v25"]))


USE_FAST_FIT = False      # the campaign switches to the compiled fit (fit_fast), checked equal to fit


def _subset(D, rows):
    """FitData restricted to 'rows' (groups and HARPs re-indexed): the bootstrap fits only the drawn rows, so rows of weight
    zero enter neither SSE, Jacobian, divisions nor positivity, exactly as with materialised resampling (CODICE_L3_R2)."""
    E = copy.copy(D)
    for k in ("y", "u", "v", "X", "bcode"):
        setattr(E, k, getattr(D, k)[rows])
    _, E.grp = np.unique(D.grp[rows], return_inverse=True)
    E.ng = int(E.grp.max()) + 1
    _, E.harp = np.unique(D.harp[rows], return_inverse=True)
    E.nh = int(E.harp.max()) + 1
    if hasattr(E, "_nb"):
        del E._nb
    return E


def _fit(D, free, th0, w=None):
    if w is not None and np.any(np.asarray(w) <= 0):
        rows = np.flatnonzero(np.asarray(w) > 0)
        D, w = _subset(D, rows), np.asarray(w, float)[rows]
    return fit_fast(D, free, th0, w) if (USE_FAST_FIT and K is not None) else fit(D, free, th0, w)


def fit_m1_m2(D, w=None):
    """M1 (b = 0) and M2 (a, b free; two starts); statistic (SSE1 - SSE2)/SSE1, zero if b_hat <= 0 (L1 section 4)."""
    nb = D.nb
    free1 = np.ones(1 + nb + 3, bool)
    free1[1:1 + nb] = False
    r1 = _fit(D, free1, np.zeros(1 + nb + 3), w)
    best = None
    a1 = r1["theta"][0]
    for bstart in (0.0, max(a1, 0.05)):
        th0 = r1["theta"].copy()
        th0[1:1 + nb] = bstart
        r2 = _fit(D, np.ones(1 + nb + 3, bool), th0, w)
        if best is None or r2["sse"] < best["sse"]:
            best = r2
    th = best["theta"]
    stat = (r1["sse"] - best["sse"]) / r1["sse"] if nb == 1 and th[1] > 0 else 0.0
    out = dict(a=float(th[0]), b=[float(x) for x in th[1:1 + nb]], c=[float(x) for x in th[1 + nb:]], stat=float(stat),
               sse1=r1["sse"], sse2=best["sse"], a_m1=float(a1), conv=bool(r1["converged"] and best["converged"]),
               at_bound=bool(best["at_bound"]), iters=int(r1["iters"] + best["iters"]))
    if D.refs is not None:
        out["delta"] = [float(delta_ref(th[0], bj, D.refs)) for bj in th[1:1 + nb]]
    return out


def harp_bootstrap(D, n_boot, seed, theta0=None):
    """HARP-block bootstrap (whole sequences; a copy drawn k times = integer weight k, its profiled level is common)."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_boot):
        wh = np.bincount(rng.integers(0, D.nh, D.nh), minlength=D.nh).astype(float)
        r = fit(D, np.ones(1 + D.nb + 3, bool), theta0 if theta0 is not None else np.zeros(1 + D.nb + 3), wh[D.harp])
        th = r["theta"]
        out.append([delta_ref(th[0], th[1 + j], D.refs) for j in range(D.nb)] + list(th))
    return np.array(out)


# ------------------------------------------------------------------ replica assembly
def seq_list(Dg):
    M = Dg["maps"]
    out = []
    lon_c_all = 0.0
    for h, g in M.groupby("HARPNUM", sort=True):
        ii = g.index.to_numpy()
        out.append(dict(harp=int(h), idx=ii, t_h=g.t_h.to_numpy(float), trec=g.T_REC.tolist(), lat=g.LAT.to_numpy(float),
                        lon=g.LON.to_numpy(float), npix=g.npix.to_numpy(float), T=g.T_value_G.to_numpy(float),
                        sig=g.sigma_ln_T.to_numpy(float), sig_alt=g.sigma_ln_alt_T.to_numpy(float),
                        tmax_h=float(g.tmax_h.iloc[0]), crpix1=g.CRPIX1.to_numpy(float) if "CRPIX1" in g else None,
                        crpix2=g.CRPIX2.to_numpy(float) if "CRPIX2" in g else None,
                        lon_c=(180.0 + lon_c_all + 37.0 * int(h)) % 360.0))
    return out


def epochs_from(meas, Dg, version):
    """Primary epochs: T, centred Tdot from the (re)measured maps over the L0 windows, response and L1 section 1 filters."""
    ep, M = Dg["ep"], Dg["maps"]
    T = meas["T"][version]
    tdot = (T[ep["ip"]] - T[ep["im"]]) / ep["dt_d"]
    i = ep["i"]
    ok = np.isfinite(T[ep["im"]]) & (T[ep["im"]] > 0) & np.isfinite(T[ep["ip"]]) & (T[ep["ip"]] > 0) & np.isfinite(T[i]) & (T[i] > 0)
    resp = ((meas["valid_bl"][version][i] == 1) & (meas["npos"][version][i] >= MIN_POL_PX) & (meas["nneg"][version][i] >= MIN_POL_PX)
            & np.isfinite(meas["d_Mm"][version][i]) & (meas["d_Mm"][version][i] > 0) & np.isfinite(meas["lat"][version][i])
            & np.isfinite(meas["sintilt"][version][i]) & np.isin(meas["hale"][version][i], (-1, 1)))
    sel = ok & resp
    key = ep["harp"] * 2 + ep["branch"]
    cnt = pd.Series(sel.astype(int)).groupby(key).transform("sum").to_numpy()
    sel &= cnt >= 2
    lon = M.LON.to_numpy(float)[i]
    b0 = M.CRLT_OBS.to_numpy(float)[i] if "CRLT_OBS" in M else np.zeros(len(i))
    return dict(sel=sel, T=T[i], Tdot=tdot, e=meas["e"][version][i], e_pix=meas["e_pix"][version][i], x=lon / LON_SCALE, b0=b0,
                key=key, harp=ep["harp"], branch=ep["branch"], hemi=ep["hemi"], n_ok=int(ok.sum()), n_resp=int((ok & resp).sum()))


def analyse(X, refs, n_boot, seed, y=None, contrasts=True):
    s = X["sel"]
    yy = (X["e"] if y is None else y)[s]
    D = FitData(yy, X["T"][s], X["Tdot"][s], X["x"][s], X["b0"][s], X["key"][s], X["harp"][s], refs=refs)
    out = dict(n=int(s.sum()), n_harp=int(D.nh), n_groups=int(D.ng))
    t0 = time.perf_counter()
    out["primary"] = fit_m1_m2(D)
    out["t_fit_primary"] = time.perf_counter() - t0
    if contrasts:
        for name, code in (("NS", X["hemi"][s]), ("branch", X["branch"][s])):
            t0 = time.perf_counter()
            Dc = FitData(yy, X["T"][s], X["Tdot"][s], X["x"][s], X["b0"][s], X["key"][s], X["harp"][s], bcode=code, nb=2, refs=refs)
            out[name] = fit_m1_m2(Dc)
            out[f"t_fit_{name}"] = time.perf_counter() - t0
    if n_boot:
        t0 = time.perf_counter()
        th0 = np.r_[out["primary"]["a"], out["primary"]["b"], out["primary"]["c"]]
        B = harp_bootstrap(D, n_boot, seed, th0)
        out["boot_delta_q"] = [float(x) for x in np.nanpercentile(B[:, 0], [2.5, 97.5])]
        out["t_boot_primary"] = time.perf_counter() - t0
        out["t_boot_primary_per_resample"] = out["t_boot_primary"] / n_boot
        if contrasts:
            t0 = time.perf_counter()
            Dc = FitData(yy, X["T"][s], X["Tdot"][s], X["x"][s], X["b0"][s], X["key"][s], X["harp"][s], bcode=X["hemi"][s], nb=2,
                         refs=refs)
            th0 = np.r_[out["NS"]["a"], out["NS"]["b"], out["NS"]["c"]]
            B2 = harp_bootstrap(Dc, n_boot, seed + 1, th0)
            out["boot_dNS_q"] = [float(x) for x in np.nanpercentile(B2[:, 0] - B2[:, 1], [2.5, 97.5])]
            out["t_boot_NS_per_resample"] = (time.perf_counter() - t0) / n_boot
    return out


def inject(X, mu_by_harp, a_inj, b_inj, a_null, T_clean, Tdot_clean, b_by_group=None, group=None):
    """L2 section 2: y_inj = y_null + mu_ir G [q_inj(T_clean, Tdot_clean) - q_null(T_clean)], G = 1 (no geometric control
    in the synthetic truth). Predictors and selection stay those of the perturbed maps."""
    mu = mu_by_harp[X["harp"]] if isinstance(mu_by_harp, np.ndarray) else np.array([mu_by_harp.get(h, np.nan) for h in X["harp"]])
    b = np.full(len(mu), b_inj) if b_by_group is None else np.asarray(b_by_group)[group]
    return X["e"] + mu * (q_of(a_inj, b, T_clean, Tdot_clean) - q_of(a_null, 0.0, T_clean, 0.0))


# ------------------------------------------------------------------ pilot worker
_W = {}


def _init_worker(design_path):
    import pickle
    with open(design_path, "rb") as f:
        _W["Dg"] = pickle.load(f)
    _W["seqs"] = seq_list(_W["Dg"])
    _W["boundary"] = fast_boundary()


def scen_code(name):
    return int(hashlib.sha256(name.encode()).hexdigest()[:6], 16)


def pilot_task(task):
    """One geometry: clean + n_pert perturbed versions of all sequences, derivatives, selection, fits (M1, M2, N-S, branch),
    small bootstrap, one injection (Delta = 20 %), I/O and resume marker. Every stage is timed in this process."""
    out_dir = Path(task["out"])
    done = out_dir / "DONE.json"
    if done.exists():
        return json.loads(done.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    Dg, seqs, boundary = _W["Dg"], _W["seqs"], _W["boundary"]
    if task.get("limit"):
        seqs = seqs[:task["limit"]]
    scen = task["scen"]
    sc = scen_code(scen["name"])
    tm = {}
    t_all = time.perf_counter()
    nm = len(Dg["maps"])
    nv = 1 + task["n_pert"]
    meas = {k: np.full((nv, nm), np.nan) for k in FIELDS}
    geoms = []
    for js, s in enumerate(seqs):
        if js % 100 == 0:
            (out_dir / "PROGRESS").write_text(f"{js}/{len(seqs)} sequences, {time.perf_counter() - t_all:.0f} s, "
                                              f"{tm.get('pixels', 0) / 1e6:.0f} Mpx\n")
        rg = np.random.default_rng([SEED_SCRATCH, sc, task["g"], 0, s["harp"]])
        prs = [np.random.default_rng([SEED_SCRATCH, sc, task["g"], 1 + p, s["harp"]]) for p in range(task["n_pert"])]
        r = run_sequence(s, scen, rg, prs, Dg["mu_pool"], boundary, task["grid"], sigma_col=task.get("sigma_col", "sig"), timers=tm)
        for k in FIELDS:
            meas[k][:, s["idx"]] = r[k]
        geoms.append(dict(harp=s["harp"], **r["geom"]))
    t_gen_meas = time.perf_counter() - t_all
    # I/O + resume bookkeeping
    t0 = time.perf_counter()
    np.savez_compressed(out_dir / "measurements.npz", **{k: v.astype(np.float32) for k, v in meas.items()})
    pd.DataFrame(geoms).to_csv(out_dir / "geometries.csv", index=False)
    tm["io_write"] = time.perf_counter() - t0
    # analysis per perturbed version
    refs = Dg["refs"]
    mu_by_harp = {g_["harp"]: g_["mu"] for g_ in geoms}
    per = []
    a20 = a_static20(refs)
    b20 = b_for_delta(0.0, refs)
    Xc = epochs_from(meas, Dg, 0)
    for p in range(1, nv):
        t0 = time.perf_counter()
        X = epochs_from(meas, Dg, p)
        tm["derivatives+selection"] = tm.get("derivatives+selection", 0) + time.perf_counter() - t0
        t0 = time.perf_counter()
        res = analyse(X, refs, task["n_boot"], SEED_SCRATCH + 500 + p)
        tm["fits+bootstrap"] = tm.get("fits+bootstrap", 0) + time.perf_counter() - t0
        t0 = time.perf_counter()
        yi = inject(X, mu_by_harp, 0.0, b20, 0.0, Xc["T"], Xc["Tdot"])
        rin = analyse(X, refs, 0, 0, y=yi, contrasts=False)
        tm["injection_fit"] = tm.get("injection_fit", 0) + time.perf_counter() - t0
        dl = np.log(meas["T"][p]) - np.log(meas["T"][0])
        sig = Dg["maps"]["sigma_ln_T" if task.get("sigma_col", "sig") == "sig" else "sigma_ln_alt_T"].to_numpy(float)
        per.append(dict(version=p, n_sel=int(X["sel"].sum()), n_ok=X["n_ok"], n_resp=X["n_resp"],
                        sd_dlnT=float(np.nanstd(dl)), sd_z=float(np.nanstd(dl / sig)),
                        sd_dlnTp=float(np.nanstd(np.log(meas["Tp"][p]) - np.log(meas["Tp"][0]))), null=res, inj_delta20=rin["primary"]))
    t0 = time.perf_counter()
    summ = dict(task={k: v for k, v in task.items() if k != "scen"}, scen=scen, timers=tm, n_maps=nm,
                wall_total_s=time.perf_counter() - t_all, wall_gen_meas_s=t_gen_meas, per_version=per,
                clean_check=dict(max_rel_T_vs_design=float(np.nanmax(np.abs(meas["T"][0] / Dg["maps"].T_value_G.to_numpy() - 1))),
                                 frac_valid_clean=float(np.mean(meas["valid_bl"][0][np.isfinite(meas["T"][0])] == 1)),
                                 frac_valid_pert=float(np.mean(meas["valid_bl"][1:][np.isfinite(meas["T"][1:])] == 1)) if nv > 1 else None),
                seeds=f"scratch band: default_rng([{SEED_SCRATCH}, scen_code, g, version, HARPNUM])")
    (out_dir / "result.json").write_text(json.dumps(summ, indent=1, default=float))
    tm["io_write"] += time.perf_counter() - t0
    summ["wall_total_s"] = time.perf_counter() - t_all
    done.write_text(json.dumps(summ, default=float))
    return summ


def prepare_design(out):
    import pickle
    acc = Access()
    t0 = time.perf_counter()
    Dg = load_design(acc)
    p = Path(out) / "design.pkl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "wb") as f:
        pickle.dump(Dg, f)
    (Path(out) / "ACCESS.json").write_text(json.dumps(acc.log, indent=1))
    print(f"design: {len(Dg['maps'])} maps, {Dg['maps'].HARPNUM.nunique()} HARPs, {len(Dg['ep']['i'])} primary N/S epochs, "
          f"refs {Dg['refs']}, mu pool n={len(Dg['mu_pool'])} median {np.median(Dg['mu_pool']):.2f}; {time.perf_counter() - t0:.1f}s")
    return p


def pilot(out, grid, n_tasks, workers, n_pert, n_boot, scen_names, limit=None, sigma_col="sig"):
    out = Path(out)
    dp = out / "design.pkl"
    if not dp.exists():
        prepare_design(out)
    tasks = []
    for sn in scen_names:
        scen = dict(SCENARIOS[sn], name=sn)
        for g in range(n_tasks):
            tasks.append(dict(out=str(out / grid / sn / f"g{g:04d}"), g=g, grid=grid, n_pert=n_pert, n_boot=n_boot, scen=scen,
                              limit=limit, sigma_col=sigma_col))
    t0 = time.perf_counter()
    with mp.get_context("fork").Pool(workers, initializer=_init_worker, initargs=(str(dp),)) as pool:
        res = list(pool.imap_unordered(pilot_task, tasks))
    wall = time.perf_counter() - t0
    summary = dict(grid=grid, n_tasks=len(tasks), workers=workers, n_pert=n_pert, n_boot=n_boot, wall_s=wall,
                   per_task_wall_s=[r["wall_total_s"] for r in res], nproc=os.cpu_count(),
                   loadavg_end=os.getloadavg())
    (out / f"PILOT_{grid}_{'_'.join(scen_names)}_{n_pert}p.json").write_text(json.dumps(dict(summary=summary, tasks=res), indent=1,
                                                                                     default=float))
    print(json.dumps(summary, indent=1, default=float))
    return summary, res


def unit_costs(files):
    """Per-unit costs (core-seconds measured inside the workers at the pilot concurrency) from pilot JSON files."""
    rows = []
    for f in files:
        J = json.loads(Path(f).read_text())
        S_ = J["summary"]
        for t in J["tasks"]:
            tm, npert = t["timers"], t["task"]["n_pert"]
            pv = t["per_version"]
            nb = t["task"]["n_boot"]
            rows.append(dict(file=Path(f).name, grid=S_["grid"], n_pert=npert, n_maps_meas=tm["n_maps"], pixels=tm["pixels"],
                             clean=tm["geometry+wcs"] + tm["generate"] + tm["measure_clean"],
                             pert=(tm.get("perturb", 0) + tm.get("measure_pert", 0)) / max(npert, 1),
                             sel=tm["derivatives+selection"] / npert,
                             fit3=np.mean([v["null"]["t_fit_primary"] + v["null"]["t_fit_NS"] + v["null"]["t_fit_branch"] for v in pv]),
                             boot1=np.mean([v["null"]["t_boot_primary_per_resample"] for v in pv]) if nb else np.nan,
                             bootNS=np.mean([v["null"]["t_boot_NS_per_resample"] for v in pv]) if nb else np.nan,
                             inj=tm["injection_fit"] / npert, io=tm["io_write"], wall_task=t["wall_total_s"],
                             pool_wall=S_["wall_s"], n_tasks=S_["n_tasks"], workers=S_["workers"]))
    return pd.DataFrame(rows)


def projection(U, workers=12, B_list=(200, 2000), n_cal_geom=200, n_cal_pert=5, n_ver=1000, n_geom_scen=7, n_stat_scen=8,
               n_inj_interval=6, n_inj_favour=2, n_tau=28):
    """Projected wall hours (core-seconds / workers) per scenario family; B = bootstrap resamples per replica where an
    interval is needed (Delta, N-S, branch: one primary + two two-group models)."""
    out = []
    for grid, u in U.groupby("grid"):
        c = u[["clean", "pert", "sel", "fit3", "boot1", "bootNS", "inj", "io"]].mean()
        io_v = c["io"] / 2
        for B in B_list:
            boot = B * (c["boot1"] + 2 * c["bootNS"])
            geo_cal = n_cal_geom * (c["clean"] + c["io"]) + n_cal_geom * n_cal_pert * (c["pert"] + c["sel"] + c["fit3"] + boot)
            geo_ver = n_ver * (c["clean"] + c["io"] + c["pert"] + c["sel"] + c["fit3"] + boot)
            alt_scale = n_cal_geom * n_cal_pert * (c["pert"] + c["sel"] + c["fit3"] + boot) + n_ver * (c["pert"] + c["sel"] + c["fit3"] + boot)
            stat = n_stat_scen * 2 * n_ver * (c["fit3"] + boot)
            inj = n_inj_interval * n_ver * (c["fit3"] + boot) + n_inj_favour * n_ver * c["inj"]
            tau = n_tau * n_ver * (c["inj"] + B * c["boot1"])
            fam = {"geometric null, calibration (200 geom x 5 pert), per scenario": geo_cal,
                   "geometric null, verification (1000 fresh geom), per scenario": geo_ver,
                   f"geometric nulls, all {n_geom_scen} scenarios (cal + ver)": n_geom_scen * (geo_cal + geo_ver),
                   "alternative noise scale, nominal geometry (cal + ver, clean reused)": alt_scale,
                   f"statistical nulls ({n_stat_scen} scenarios, cal + ver, model space)": stat,
                   f"injections ({n_inj_interval} with intervals + {n_inj_favour} favour-only, reuse ver.)": inj,
                   f"tau_loc grid ({n_tau} points x 1000, favour + joint (a,b) region)": tau}
            tot = n_geom_scen * (geo_cal + geo_ver) + alt_scale + stat + inj + tau
            for k, v in fam.items():
                out.append(dict(grid=grid, B=B, family=k, core_h=v / 3600, wall_h=v / 3600 / workers))
            out.append(dict(grid=grid, B=B, family="TOTAL", core_h=tot / 3600, wall_h=tot / 3600 / workers))
    return pd.DataFrame(out)


SCENARIOS = {
    "geom_nominal_sd10": dict(law="nominal", tilt_sd=10.0),
    "geom_constant_sd10": dict(law="constant", tilt_sd=10.0),
    "geom_half_sd10": dict(law="half", tilt_sd=10.0),
    "geom_double_sd10": dict(law="double", tilt_sd=10.0),
    "geom_nominal_sd5": dict(law="nominal", tilt_sd=5.0),
    "geom_nominal_sd15": dict(law="nominal", tilt_sd=15.0),
    "geom_nominal_sd10_londouble": dict(law="nominal", tilt_sd=10.0, lon_double=True),
}


# ------------------------------------------------------------------ self-test
def _synthetic_seq(n=7, lat=20.0, date="2014.03.10", tmax_offset_d=1.0, npix=90000.0, T=2500.0):
    t_h = np.arange(n) * 24.0 + 1000.0
    trec = [f"{date}_12:00:00_TAI"] * n
    return dict(harp=1, idx=np.arange(n), t_h=t_h, trec=trec, lat=np.full(n, lat), lon=np.linspace(-30, 30, n),
                npix=np.full(n, npix), T=np.full(n, T), sig=np.full(n, 0.025), sig_alt=np.full(n, 0.018),
                tmax_h=t_h[0] + 24 * tmax_offset_d, crpix1=np.full(n, 400.5), crpix2=np.full(n, 250.5), lon_c=150.0)


def selftest():
    ok_all = True
    rep = []

    def check(name, cond, detail=""):
        nonlocal ok_all
        ok_all &= bool(cond)
        rep.append(f"[{'OK' if cond else 'FAIL'}] {name} {detail}")
        print(rep[-1], flush=True)

    boundary = fast_boundary()
    slow = cycle_boundary.load_boundary()
    from datetime import datetime
    pts = [(datetime(2010, 6, 1), 12.0), (datetime(2011, 3, 1), 25.0), (datetime(2018, 5, 1), 8.0), (datetime(2020, 6, 1), 22.0),
           (datetime(2014, 1, 1), 15.0)]
    same = all((np.isnan(boundary(t, l)) and np.isnan(slow(t, l))) or boundary(t, l) == slow(t, l) for t, l in pts)
    check("fast_boundary == load_boundary (P1c rule)", same)

    # 1. e vs e_pix: sign and factor two; both hemispheres, even/odd cycles, Hale/anti-Hale, both tilt signs
    worst = 0.0
    sign_ok = True
    worst_e = 0.0
    for lat in (20.0, -20.0):
        for date, cyc_ in (("2014.03.10", 24), ("2023.03.10", 25)):
            for H in (1, -1):
                for gam in (10.0, -10.0):
                    scen = dict(law="constant", tilt_sd=0.0, force_hale=H, force_mu=1.0, force_kappa=1.0, force_cycle=cyc_,
                                force_gamma=gam, force_sep_Mm=12.0)
                    seq = _synthetic_seq(n=3, lat=lat, date=date)
                    CONFIG_bak = copy.deepcopy(CONFIG)
                    CONFIG["diffuse"]["B_lo_G"] = CONFIG["diffuse"]["B_hi_G"] = 0.0
                    CONFIG["within_harp"]["sep_sd_frac"] = 0.0
                    CONFIG["bitmap"]["daily_centre_jitter"] = 0.0
                    CONFIG["bitmap"]["p_edge_cut"] = 0.0
                    CONFIG["bitmap"]["ew_offset_lo"] = CONFIG["bitmap"]["ew_offset_hi"] = 0.0
                    CONFIG["cores"]["sigma_follow_over_lead"] = 1.0      # symmetric cores: balanced also after the 100 G cut
                    LAWS["nominal"]["sc0_Mm"] = LAWS["nominal"]["sc1_Mm"] = 1.0
                    r = run_sequence(seq, scen, np.random.default_rng(1), [], np.array([1.0]), boundary, "compact")
                    CONFIG.clear()
                    CONFIG.update(CONFIG_bak)
                    LAWS["nominal"].update(CONFIG["evolution"]["nominal"])
                    e, ep_ = r["e"][0, 1], r["e_pix"][0, 1]
                    truth = H * 12.0 * np.cos(np.radians(lat)) * np.sin(np.radians(gam))
                    sign_ok &= np.sign(e) == np.sign(ep_) == np.sign(truth) and r["hale"][0, 1] == H and r["cycle"][0, 1] == cyc_
                    worst = max(worst, abs(ep_ / e - 1))
                    worst_e = max(worst_e, abs(e / truth - 1))
    check("e and e_pix: same sign as the input H d cos(lat) sin(gamma), Hale sign and cycle recovered (N/S x cycle 24/25 x Hale/anti x +/- tilt)",
          sign_ok)
    check("e_pix / e - 1 (factor two, point-like balanced bipole, d = 12 Mm)", worst < 0.03, f"max |.| = {worst:.4f}")
    check("e vs input geometry", worst_e < 0.05, f"max |e/truth - 1| = {worst_e:.4f}")

    # 2. unbalanced flux: e_pix biased, balanced variant close to e
    CONFIG_bak = copy.deepcopy(CONFIG)
    CONFIG["diffuse"]["B_lo_G"] = CONFIG["diffuse"]["B_hi_G"] = 0.0
    CONFIG["within_harp"]["sep_sd_frac"] = 0.0
    CONFIG["bitmap"]["daily_centre_jitter"] = 0.0
    CONFIG["bitmap"]["p_edge_cut"] = 0.0
    LAWS["nominal"]["sc0_Mm"] = LAWS["nominal"]["sc1_Mm"] = 1.0
    seq = _synthetic_seq(n=3, lat=25.0)
    r = run_sequence(seq, dict(law="constant", tilt_sd=0.0, force_hale=1, force_mu=1.0, force_kappa=1.4, force_gamma=10.0,
                               force_sep_Mm=12.0), np.random.default_rng(2), [], np.array([1.0]), boundary, "compact")
    CONFIG.clear()
    CONFIG.update(CONFIG_bak)
    LAWS["nominal"].update(CONFIG["evolution"]["nominal"])
    e, epx, epb = r["e"][0, 1], r["e_pix"][0, 1], r["e_pix_bal"][0, 1]
    check("unbalanced flux (kappa = 1.4): balanced variant within 3 % of e, plain e_pix differs",
          abs(epb / e - 1) < 0.03 and abs(epx / e - 1) > 0.05, f"e={e:.3f} e_pix={epx:.3f} e_pix_bal={epb:.3f}")

    # 3. compact vs full grid; fast lon/lat vs astropy on the full grid via the original measure_v84 path
    seq = _synthetic_seq(n=5, lat=-18.0, npix=60000.0)
    scen = dict(law="nominal", tilt_sd=10.0)
    outs = {}
    for grid in ("compact", "full"):
        prs = [np.random.default_rng([SEED_SCRATCH, 7, 1, seq["harp"]])]
        outs[grid] = run_sequence(seq, scen, np.random.default_rng([SEED_SCRATCH, 7, 0]), prs, np.array([3.0, -1.0, 5.0]),
                                  boundary, grid, keep_maps=(grid == "full"))
    dmax = 0.0
    for f_ in ("T", "Tp", "e", "e_pix", "e_pix_bal", "d_Mm", "sintilt"):
        a_, b_ = outs["compact"][f_], outs["full"][f_]
        both = np.isfinite(a_) & np.isfinite(b_)
        same_nan = np.array_equal(np.isfinite(a_), np.isfinite(b_))
        dmax = max(dmax, float(np.max(np.abs(a_[both] - b_[both]) / np.maximum(np.abs(b_[both]), 1e-9))) if both.any() else 0.0)
        if not same_nan:
            dmax = np.inf
    vsame = np.array_equal(outs["compact"]["valid_bl"], outs["full"]["valid_bl"]) and np.array_equal(outs["compact"]["npos"],
                                                                                                    outs["full"]["npos"])
    check("compact vs full grid: T, T', e, e_pix(+bal), d, sin(gamma) and validity agree (clean + perturbed)",
          dmax < 1e-8 and vsame, f"max rel diff {dmax:.2e}")
    # full-grid map measured with the ORIGINAL geometry.lonlat_maps (astropy on every pixel) and measure_v84
    br, bm, hdr = outs["full"]["maps"][2]
    hfull = map_header(seq_wcs(seq["lon_c"], outs["full"]["geom"]["lat"])[1], *_frame_origin(hdr, br.shape), br.shape[1],
                       br.shape[0], hdr["T_REC"])
    v_ref = measure.measure_v84(br, bm, hfull, boundary=cycle_boundary.load_boundary())
    v_new = measure.measure_v84(br, bm, hdr, boundary=boundary)
    keys = ("d_cm", "sintilt", "lat_mean_deg", "s_bl", "phi_mx", "hale_sign", "valid_bl", "npos", "nneg", "cycle")
    dif = max(abs(float(v_ref[k]) - float(v_new[k])) / max(abs(float(v_ref[k])), 1e-12) for k in keys)
    check("measure_v84 with cached lon/lat == measure_v84 with astropy WCS on the full grid", dif < 1e-9, f"max rel {dif:.1e}")

    # 4. propagation: perturbing one map changes Tdot of every window that uses it and nothing else
    T = np.array([1000., 1100., 1300., 1250., 1200., 1150., 1100.])
    t_h = np.arange(7) * 24.0
    im, ii, ip, td, dt = L0.centred_derivatives(t_h, T, np.zeros(7))
    T2 = T.copy()
    T2[3] *= 1.05
    td2 = L0.centred_derivatives(t_h, T2, np.zeros(7))[3]
    changed = np.flatnonzero(np.abs(td2 - td) > 0)
    uses = np.flatnonzero((im == 3) | (ip == 3))
    check("perturbation of map 3 propagates to all windows sharing it, and only those", np.array_equal(changed, uses),
          f"changed windows at epochs {ii[changed].tolist()}")

    # 5. recovery of a, b, tau; profiling of e_ir; two branches with different levels and b = 0
    rng = np.random.default_rng(SEED_SCRATCH + 11)
    nh, ne = 600, 6
    harp = np.repeat(np.arange(nh), ne)
    branch = np.tile(np.r_[np.zeros(ne // 2, int), np.ones(ne // 2, int)], nh)
    Tv = rng.uniform(1000, 4500, nh * ne)
    Td = np.where(branch == 0, rng.gamma(2, 150, nh * ne), -rng.gamma(2, 60, nh * ne))
    x = rng.uniform(-1, 1, nh * ne)
    b0 = rng.uniform(-7.25, 7.25, nh * ne)
    lev = rng.normal(5, 3, (nh, 2))
    refs = dict(T_ref=2500.0, v25=50.0, v75=200.0)
    a_t, tau_t = 0.15, 2.0
    b_t = a_t * tau_t ** 2
    G = 1 + 0.05 * x - 0.04 * x * x + 0.03 * b0 / 7.25
    y = lev[harp, branch] * q_of(a_t, b_t, Tv, Td) * G + rng.normal(0, 0.3, nh * ne)
    D = FitData(y, Tv, Td, x, b0, harp * 2 + branch, harp, refs=refs)
    t0 = time.perf_counter()
    r = fit_m1_m2(D)
    tfit = time.perf_counter() - t0
    tau_hat = np.sqrt(r["b"][0] / r["a"]) if r["a"] > 0 and r["b"][0] > 0 else np.nan
    check("recovery of a, b, tau (a=0.15, tau=2 d, noise 0.3 Mm)",
          abs(r["a"] - a_t) < 0.03 and abs(r["b"][0] - b_t) < 0.15 and abs(tau_hat - tau_t) < 0.3,
          f"a={r['a']:.3f} b={r['b'][0]:.3f} tau={tau_hat:.2f} d, stat={r['stat']:.4f}, c={np.round(r['c'], 3).tolist()}, "
          f"fit {tfit * 1e3:.0f} ms, iters {r['iters']}")
    f_ = q_of(r["a"], r["b"][0], Tv, Td) * (1 + np.column_stack([x, x * x, b0 / 7.25]) @ np.array(r["c"]))
    e_hat = np.bincount(D.grp, f_ * y) / np.bincount(D.grp, f_ * f_)
    check("profiled e_ir recovers the per HARP-branch levels", np.corrcoef(e_hat, lev.ravel())[0, 1] > 0.99,
          f"corr {np.corrcoef(e_hat, lev.ravel())[0, 1]:.4f}")
    # two branches, very different levels, b = 0, growth with larger |Tdot|: no false b with per HARP-branch levels
    nfalse, nfalse_h = 0, 0
    for k in range(20):
        rng = np.random.default_rng(SEED_SCRATCH + 100 + k)
        lev2 = np.column_stack([rng.normal(2, 2, nh), rng.normal(8, 2, nh)])          # growth level << decay level
        y0 = lev2[harp, branch] * q_of(0.1, 0.0, Tv, Td) + rng.normal(0, 0.5, nh * ne)
        rr = fit_m1_m2(FitData(y0, Tv, Td, np.zeros_like(x), np.zeros_like(x), harp * 2 + branch, harp, refs=refs))
        rh = fit_m1_m2(FitData(y0, Tv, Td, np.zeros_like(x), np.zeros_like(x), harp, harp, refs=refs))
        nfalse += rr["b"][0] > 0 and rr["stat"] > 0.002
        nfalse_h += rh["b"][0] > 0 and rh["stat"] > 0.002
    check("two branches with different levels and b = 0: no false b with HARP-branch levels (stat > 0.002 counted)",
          nfalse <= 3, f"{nfalse}/20 (with one level per HARP instead: {nfalse_h}/20)")

    # 6. injection: on a zero-noise null the injected Delta is recovered
    mu = lev[:, 0]
    X = dict(e=lev[harp, branch] * 0 + mu[harp] * 1.0, harp=harp)
    a_i = 0.1
    b_i = b_for_delta(a_i, refs, 0.20)
    yi = inject(X, mu, a_i, b_i, 0.0, Tv, Td)
    ri = fit_m1_m2(FitData(yi, Tv, Td, x, b0, harp * 2 + branch, harp, refs=refs))
    check("injection mu [q_inj - q_null] recovers Delta = 20 %", abs(ri["delta"][0] - 20.0) < 0.5,
          f"Delta_hat={ri['delta'][0]:.2f} (a={ri['a']:.3f} vs {a_i}, b={ri['b'][0]:.3f} vs {b_i:.3f})")
    print("SELFTEST", "PASSED" if ok_all else "FAILED")
    return ok_all


def _frame_origin(hdr, shape):
    return hdr["_x0"], hdr["_y0"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--pilot-cost", action="store_true")
    g.add_argument("--prepare-design", action="store_true")
    g.add_argument("--project", nargs="+", metavar="PILOT_JSON")
    g.add_argument("--equiv", action="store_true", help="fast path vs reference path on prefixed cases (PILOTA_R1, P1)")
    g.add_argument("--tune-noise", action="store_true", help="noise amplitude tuning (PILOTA_R1, P3)")
    g.add_argument("--tune-joy", action="store_true", help="copula rho for Joy's law (PILOTA_R1, P4)")
    g.add_argument("--realism", type=float, metavar="RHO", help="descriptive comparison with L0-A1 (PILOTA_R1, P7)")
    g.add_argument("--equiv-full", type=float, metavar="RHO", help="reference vs numba on the whole design (before the freeze)")
    ap.add_argument("--out", default="/tmp/claude-1004/l2_pilot")
    ap.add_argument("--grid", choices=("compact", "full"), default="compact")
    ap.add_argument("--tasks", type=int, default=12)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--n-pert", type=int, default=1)
    ap.add_argument("--n-boot", type=int, default=20)
    ap.add_argument("--scen", nargs="+", default=["geom_nominal_sd10"])
    ap.add_argument("--limit-harps", type=int, default=None)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.equiv_full is not None:
        R = equiv_full(str(Path(a.out) / "design.pkl"), a.equiv_full)
        (Path(a.out) / "EQUIV_FULL.json").write_text(json.dumps(R, indent=1, default=float))
        print(json.dumps(R, indent=1, default=float))
        sys.exit(0 if R["passed"] else 1)
    if a.realism is not None:
        R, T = realism_l0a1(str(Path(a.out) / "design.pkl"), a.realism)
        (Path(a.out) / "REALISM_L0A1.json").write_text(json.dumps(R, indent=1, default=float))
        T.to_csv(Path(a.out) / "REALISM_L0A1_ROWS.csv", index=False)
        print(json.dumps(R["summary"], indent=1))
        return
    if a.tune_joy:
        R = tune_joy(str(Path(a.out) / "design.pkl"))
        (Path(a.out) / "TUNE_JOY.json").write_text(json.dumps(R, indent=1, default=float))
        print(json.dumps(dict(chosen_rho=R["chosen_rho"], confirmation=R["confirmation"]), indent=1))
        return
    if a.tune_noise:
        R = tune_noise(str(Path(a.out) / "design.pkl"))
        (Path(a.out) / "TUNE_NOISE.json").write_text(json.dumps(R, indent=1, default=float))
        print(json.dumps(dict(chosen=R["chosen"], confirmation=R["confirmation"], passed=R["passed"]), indent=1))
        return
    if a.equiv:
        ok, rep = check_equivalence(str(Path(a.out) / "design.pkl"))
        (Path(a.out) / "EQUIV.json").write_text(json.dumps(dict(ok=ok, cases=rep), indent=1, default=float))
        print("EQUIVALENCE", "PASSED" if ok else "FAILED")
        sys.exit(0 if ok else 1)
    if a.project:
        U = unit_costs(a.project)
        pd.set_option("display.width", 250)
        print(U.groupby(["file", "grid", "n_pert"]).mean(numeric_only=True).T.to_string(float_format=lambda v: f"{v:.4g}"))
        P = projection(U, workers=a.workers)
        print(P.to_string(index=False, float_format=lambda v: f"{v:.1f}"))
        P.to_csv(Path(a.out) / "PROJECTION.csv", index=False)
        U.to_csv(Path(a.out) / "UNIT_COSTS.csv", index=False)
        return
    if not str(Path(a.out).resolve()).startswith("/tmp/"):
        raise SystemExit("pilot outputs must stay under /tmp (pre-freeze)")
    if a.prepare_design:
        prepare_design(a.out)
        return
    pilot(a.out, a.grid, a.tasks, a.workers, a.n_pert, a.n_boot, a.scen, a.limit_harps)


if __name__ == "__main__":
    main()
