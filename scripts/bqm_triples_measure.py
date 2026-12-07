"""BQ-M triples, measurement (frozen protocol docs/PROTOCOL_BQM_TERNE.md §3-§5).

1. HMI/MDI branches and comparisons A1, A2, B with the functions of scripts/mdi_hmi_comparison_run.py (imported unchanged),
   the sample pointed at by mdi_hmi_patch_io.use_sample (receipt checked as in bqm_triples_fetch.py).
2. Identity check FIRST: NOAA 11068 (TARP 13402, HARP 12) must reproduce the second MDI-HMI sample (slot 12 of
   results/MDI_HMI_SECOND_SAMPLE/run_be1b49e/PAIR_ROWS.csv): tilts, fluxes and dipoles within 1e-8 relative (1e-8 deg for
   tilts); otherwise stop before any other pair is measured.
3. MWO: scripts/mwo_pilot_tilt.measure (unchanged) on the same-day Fe I magnetogram of MWO_2010.tar.gz closest to the HMI
   time that passes the ephemeris checks; window centre = DPD group if present, else the HMI region centre (P1 latitude and
   Carrington longitude of the HMI LOS/mu branch).
4. Per triple: d_ax for MDI-HMI, MWO-HMI, MWO-MDI; d_gamma = sign(lat_HMI) d_ax; leading agreement; flux ratios; MWO balance.
   Summary: all evaluable triples (main) and MWO-balanced (0.5-2) triples (sensitivity).

    .venv/bin/python scripts/bqm_triples_measure.py --out results/BQM_TRIPLES/run_<commit>
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import bqm_triples_fetch as F  # noqa: E402  (receipt check and sample pointer)
import mdi_hmi_comparison_run as CR  # noqa: E402
import mdi_hmi_patch_io as io  # noqa: E402
import mwo_pilot_tilt as M  # noqa: E402

SECOND = ROOT / "results/MDI_HMI_SECOND_SAMPLE/run_be1b49e/PAIR_ROWS.csv"
IDENT_COLS_REL = ("ref_phi_mx", "cand_phi_mx", "ref_d_axial_g", "cand_d_axial_g", "ref_d_axial_bal_g", "cand_d_axial_bal_g")
IDENT_COLS_DEG = ("ref_tilt_deg", "cand_tilt_deg")


def pair_rows(p, D):
    s = int(p["slot"])
    loaded = {}
    for series, segs in ((io.HMI, ["bitmap", "Br", "Bt", "Bp", "magnetogram"]), (io.MDI, ["bitmap", "magnetogram"])):
        try:
            loaded[series] = io.load_selected(s, series, segs, directory=D)
        except ValueError as exc:
            loaded[series] = dict(error=f"adapter_refused: {exc}")
    h, m = loaded[io.HMI], loaded[io.MDI]
    bad = lambda r: dict(status=r["error"])  # noqa: E731
    ref_br = bad(h) if "error" in h else CR.branch(h, h["arrays"]["Br"], divide_by_mu=False)
    if "error" in h:
        a1 = a2 = hl = bad(h)
    else:
        with np.errstate(divide="ignore", invalid="ignore"):
            los_vec = CR.K.vector_to_los(h["arrays"]["Br"], h["arrays"]["Bt"], h["arrays"]["Bp"], h["geometry"])
        a1, a2 = CR.branch(h, los_vec), CR.branch(h, h["arrays"]["magnetogram"])
        hl = a2
    return [CR.row("A1", p, ref_br, a1), CR.row("A2", p, ref_br, a2),
            CR.row("B", p, hl, bad(m) if "error" in m else CR.branch(m, m["arrays"]["magnetogram"]))]


def identity(rows):
    sec = pd.read_csv(SECOND)
    ref = sec[sec.TARPNUM == 13402].set_index("comparison")
    new = pd.DataFrame(rows).set_index("comparison")
    worst = 0.0
    for comp in ("A1", "A2", "B"):
        for c in IDENT_COLS_REL:
            a, b = float(new.loc[comp, c]), float(ref.loc[comp, c])
            worst = max(worst, abs(a - b) / max(abs(b), 1e-300))
        for c in IDENT_COLS_DEG:
            if abs(float(new.loc[comp, c]) - float(ref.loc[comp, c])) > 1e-8:
                return False, f"{comp} {c} differs"
    return worst <= 1e-8, f"max relative difference {worst:.2e}"


def mwo_measure(triples, b_rows):
    years = [2010]
    dpd = M.dpd_rows(years)
    names = M.fe_members(2010)
    by_day = {}
    for n in names:
        d = M.MP.filename_date(n, 2010)
        if d is not None:
            by_day.setdefault(d.date(), []).append(n)
    need = {n for t in triples.itertuples() for n in by_day.get(pd.Timestamp(t.mwo_time_utc).date(), [])}
    blobs = M.read_members(2010, need, M.MWO_DATA)
    out = []
    for t in triples.itertuples():
        b = b_rows.loc[int(t.slot)]
        t_hmi = datetime.strptime(t.T_REC_hmi.replace("_TAI", ""), "%Y.%m.%d_%H:%M:%S") - timedelta(seconds=34)   # TAI - UTC in 2010
        row = dict(slot=int(t.slot), noaa=int(t.noaa))
        opts = []
        for n in by_day.get(t_hmi.date(), []):
            h, B = M.MP.parse_fits_bytes(blobs[n])
            ot = M.obs_time(h, n, 2010)
            if ot is not None:
                opts.append((abs((ot - t_hmi).total_seconds()), n, h, B, ot))
        chosen = None
        for dt_s, n, h, B, ot in sorted(opts, key=lambda x: (x[0], x[1])):
            good, dcen, db0 = M.ephemeris_ok(h, ot)
            if good:
                chosen = (dt_s, n, h, B, ot)
                break
        if chosen is None:
            out.append(dict(row, mwo_status="no_mwo_magnetogram" if not opts else "ephemeris_check_failed"))
            continue
        dt_s, n, h, B, ot = chosen
        key = (t_hmi.strftime("%Y-%m-%d"), str(int(t.noaa)))      # DPD keys hold the NOAA number as a string
        if key in dpd:
            lat0, lon0, _ = dpd[key]
            centre = "DPD"
        else:
            lat0, lon0, centre = float(b.ref_lat_mean_deg), float(b.ref_lon_mean_deg), "HMI"
        m = M.measure(h, B, lat0, lon0)
        out.append(dict(row, mwo_member=n, mwo_time=ot.isoformat(), mwo_dt_hmi_min=dt_s / 60.0, centre=centre, centre_lat=lat0, centre_lon=lon0,
                        mwo_status=m["status"], **{f"mwo_{k}": v for k, v in m.items() if k != "status"}))
    return pd.DataFrame(out)


def triple_rows(b_rows, mwo):
    ax = lambda d: (d + 90.0) % 180.0 - 90.0  # noqa: E731
    rows = []
    for w in mwo.itertuples():
        b = b_rows.loc[w.slot]
        r = dict(slot=w.slot, noaa=w.noaa, hemisphere="N" if b.ref_lat_mean_deg >= 0 else "S", lat_hmi=float(b.ref_lat_mean_deg),
                 hmi_tilt=float(b.ref_tilt_deg), mdi_tilt=float(b.cand_tilt_deg), hmi_phi=float(b.ref_phi_mx), mdi_phi=float(b.cand_phi_mx),
                 hmi_leading=b.ref_leading_sign, mdi_leading=b.cand_leading_sign, b_status=b.diff_status, mwo_status=w.mwo_status)
        sgn = math.copysign(1.0, b.ref_lat_mean_deg)
        if b.diff_status == "ok":
            r["d_ax_mdi_hmi"] = ax(b.cand_tilt_deg - b.ref_tilt_deg)
            r["d_gamma_mdi_hmi"] = sgn * r["d_ax_mdi_hmi"]
        if w.mwo_status == "ok":
            mt = float(w.mwo_tilt_deg)
            flux = float(w.mwo_flux_pos_mx) + float(w.mwo_flux_neg_mx)
            r.update(mwo_tilt=mt, mwo_leading=int(w.mwo_leading_sign), mwo_balance=float(w.mwo_flux_pos_mx) / float(w.mwo_flux_neg_mx),
                     flux_ratio_mwo_hmi=flux / float(b.ref_phi_mx))
            if b.ref_status == "ok":
                r["d_ax_mwo_hmi"] = ax(mt - b.ref_tilt_deg)
                r["d_gamma_mwo_hmi"] = sgn * r["d_ax_mwo_hmi"]
            if b.cand_status == "ok":
                r["d_ax_mwo_mdi"] = ax(mt - b.cand_tilt_deg)
                r["d_gamma_mwo_mdi"] = sgn * r["d_ax_mwo_mdi"]
        rows.append(r)
    return pd.DataFrame(rows)


def summary(t):
    out = {}
    for name, sub in (("main", t), ("mwo_balanced", t[(t.get("mwo_balance", pd.Series(dtype=float)) >= 0.5) & (t.get("mwo_balance", pd.Series(dtype=float)) <= 2.0)])):
        res = {}
        for pair in ("mdi_hmi", "mwo_hmi", "mwo_mdi"):
            c = f"d_gamma_{pair}"
            if c not in sub:
                continue
            v = sub[c].dropna().to_numpy()
            if not len(v):
                continue
            res[pair] = dict(n=int(len(v)), median_d_gamma=float(np.median(v)), mean_d_gamma=float(v.mean()),
                             se=float(v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else None,
                             median_abs_d_ax=float(np.median(np.abs(sub[f"d_ax_{pair}"].dropna()))))
        out[name] = res
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("refusing to overwrite")
    F.use()
    D = F.BASE / "patch_download"
    pairs, _ = io.plan()
    triples = pd.read_csv(F.BASE / "selection/TRIPLES.csv").query("status == 'selected'")
    slot_11068 = int(triples.loc[triples.noaa == 11068, "slot"].iloc[0])
    p68 = [p for p in pairs if int(p["slot"]) == slot_11068][0]
    r68 = pair_rows(p68, D)
    ok, info = identity(r68)
    print("identity NOAA 11068 vs second sample:", ok, info, flush=True)
    a.out.mkdir(parents=True)
    (a.out / "IDENTITY.json").write_text(json.dumps(dict(ok=ok, info=info), indent=1) + "\n")
    if not ok:
        raise SystemExit("identity check failed: stop before measuring the other triples")
    rows = list(r68)
    for p in pairs:
        if int(p["slot"]) != slot_11068:
            rows.extend(pair_rows(p, D))
    df = pd.DataFrame(rows).sort_values(["slot", "comparison"])
    df.to_csv(a.out / "PAIR_ROWS.csv", index=False)
    b_rows = df[df.comparison == "B"].set_index("slot")
    mwo = mwo_measure(triples, b_rows)
    mwo.to_csv(a.out / "MWO_ROWS.csv", index=False)
    t = triple_rows(b_rows, mwo)
    t.to_csv(a.out / "TRIPLE_ROWS.csv", index=False)
    s = summary(t)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    meta = dict(protocol_sha256=io.PROTOCOL_HASH, git_commit=commit, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                manifest_sha256=io.sha(D / "MANIFEST.json"), identity=info, summary=s)
    (a.out / "SUMMARY.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    print(json.dumps(s, indent=1, default=float))


if __name__ == "__main__":
    main()
