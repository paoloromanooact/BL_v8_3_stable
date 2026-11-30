"""BQ-HMI design from the P1 catalogue WITHOUT reading any response column (Codex, 30 Nov 2026).

sharpbl.p2f_pilot.build_design passes through run_p2.prepare, which computes gamma (from sintilt) in memory before the
response columns are dropped. design_frame() reads only the selection and design columns of the catalogue and
reproduces the sample S of P2 §2 (cycles 24/25, valid_bl = 1, npos and nneg >= 20, primary records, Phi >= 1e21 Mx,
cycle_state not AMBIGUOUS) with the hemispheric monthly activity (run_p2.load_silso; finite activity required), in the
catalogue order, plus family_id and the full record key (HARPNUM, T_REC). Its equivalence with the old path is checked
by recomputing the masks and the synthetic responses (which use every design array) against the hashes of the LF
manifest (scripts/bq_design_check.py).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
USECOLS = ["HARPNUM", "T_REC", "CR", "role", "lat_mean_deg", "phi_mx", "cycle", "valid_bl", "npos", "nneg", "cycle_state", "family_id"]
FORBIDDEN = ("sintilt", "gamma", "s_bl", "d_axial_bal_g", "leg_sintilt", "leg_s_bl")


def design_frame(catalog=CATALOG):
    from sharpbl import run_p2
    assert not set(USECOLS) & set(FORBIDDEN)
    c = pd.read_csv(catalog, usecols=USECOLS, low_memory=False)
    c["t"] = pd.to_datetime(c["T_REC"].str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    c["lat"], c["phi"], c["cyc"] = c["lat_mean_deg"], c["phi_mx"], c["cycle"]
    c["hemisphere"] = np.where(c["lat"] >= 0, "N", "S")
    c["sinlat"] = np.sin(np.radians(c["lat"].abs()))
    c = c[c["cyc"].isin([24, 25])]
    keep = ((c["valid_bl"] == 1) & (c["npos"] >= run_p2.NPIX_MIN) & (c["nneg"] >= run_p2.NPIX_MIN) & (c["role"] != "control")
            & (c["phi"] >= run_p2.PHI_MIN) & (c["cycle_state"] != "AMBIGUOUS"))
    s = run_p2.add_activity(c[keep], run_p2.load_silso())
    s = s[np.isfinite(s["A_monthly"])].reset_index(drop=True)
    d = s[["HARPNUM", "T_REC", "CR", "hemisphere", "lat", "sinlat", "phi", "cyc", "A_monthly", "family_id"]].copy()
    d["CR"] = d["CR"].astype(int)
    return d


def keys_sha256(d):
    """SHA-256 of the ordered record keys 'HARPNUM|T_REC' (one per line)."""
    return hashlib.sha256("".join(f"{int(h)}|{t}\n" for h, t in zip(d["HARPNUM"], d["T_REC"])).encode()).hexdigest()
