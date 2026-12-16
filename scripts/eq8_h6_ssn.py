#!/usr/bin/env python3
"""Equation (8), step H6 with SSN (note section 8.3, declared exception authorised by Gianluca): T from the hemispheric
sunspot numbers of the MWO repository (b_N, b_S of results/calibration/HEMISPHERIC_SERIES_BY_CR.csv: |b_h| = sqrt of
the CR mean of the daily SILSO hemispheric number from CR 1850), ARISE efficiency on MDI + HMI over the full ARISE period
(CR 1909-2303, cycles 23-25), test 1 of the note (M0, M1, M2; Eq. 18 against Eq. 19). POST HOC: the ARISE MDI response
was opened in H6 with areas. Rules: docs/PROTOCOL_EQ8_H6_SSN.md (draft: ..._DRAFT.md).

The frozen H6-areas code (scripts/eq8_h6_areas.py) is imported unchanged; this script replaces only the activity series,
the designs (mdi = cycle 23, MDI era; both = ARISE cycles 23-25, MDI + HMI; r1_ours = our HMI R1, cycles 24-25), the seeds,
the paths and the inputs of the receipt. Run from the BL repository root; commands as eq8_h6_areas.py.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.signal import savgol_coeffs  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_h6_areas as H  # noqa: E402  (frozen H6-areas code, unchanged)

E, EB = H.E, H.EB
SSN = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv")
SSN_SHA = "6a1fc63fa866bb1f74652ce73e0e1cc4198b492e7b2706be5ff51ca98999aadb"
SSN_COLUMNS = ["cr", "b_N", "b_N_source", "b_S", "b_S_source"]
SSN_UNIT = 10.0                     # T = |b_h| / sqrt(10) = sqrt(SN_h / 10): the runner's fixed scales apply
CR_FIRST, CR_LAST = 1895, 2312      # file ends at CR 2312
ARISE_CR_MAX = 2303
CYCLES = (23, 24, 25)

H.PROTOCOL = Path("docs/PROTOCOL_EQ8_H6_SSN.md")
H.OUT = Path("results/EQ8_HMI/H6_SSN")
H.RECEIPT_NAME = "FREEZE_H6_SSN.json"
H.SEED = 37_750_000
H.DRY_SEED = 90_750_000
H.DESIGNS = ("mdi", "both", "r1_ours")
H.CYCLES_H6 = CYCLES
H.GRID = (CR_FIRST, 2320)
H.SIGMA_C = {23: -1.0, 24: 1.0, 25: -1.0}   # cycle sign of the efficiency (as E1 for 24-25, E-b for 23)


def ssn_series(path=SSN):
    """|b_h| per CR (SILSO only), T_raw = |b_h| / sqrt(10); SG(7, quadratic) value and derivative per day on complete
    windows of 7 consecutive CR with a SILSO value (as E-a and H6 areas); negative SG values of T set to 0."""
    if H.sha(path) != SSN_SHA:
        raise SystemExit("H6-SSN refused: HEMISPHERIC_SERIES_BY_CR.csv differs from the registered SHA-256")
    d = pd.read_csv(path, usecols=SSN_COLUMNS)
    d = d[(d.cr >= CR_FIRST) & (d.cr <= CR_LAST)]
    rows = []
    for h in "NS":
        ok = (d[f"b_{h}_source"] == "SILSO_hemispheric") & np.isfinite(d[f"b_{h}"])
        rows.append(pd.DataFrame(dict(cr=d.cr.to_numpy(), hemisphere=h, b=d[f"b_{h}"].to_numpy(),
                                      status=np.where(ok, "ok", "gap"))))
    frame = pd.concat(rows, ignore_index=True)
    c0 = savgol_coeffs(H.W, 2, use="dot")
    c1 = savgol_coeffs(H.W, 2, deriv=1, delta=H.CARRINGTON_DAYS, use="dot")
    half = H.W // 2
    frame["T_raw"] = np.abs(frame.b) / np.sqrt(SSN_UNIT)
    frame["T"] = np.nan
    frame["Tdot_per_day"] = np.nan
    for _, g in frame.groupby("hemisphere"):
        g = g.sort_values("cr")
        cr, t, ok = g.cr.to_numpy(), g.T_raw.to_numpy(), (g.status == "ok").to_numpy()
        for k in range(half, len(g) - half):
            w = slice(k - half, k + half + 1)
            if ok[w].all() and (np.diff(cr[w]) == 1).all():
                frame.loc[g.index[k], "T"] = c0 @ t[w]
                frame.loc[g.index[k], "Tdot_per_day"] = c1 @ t[w]
    frame["T_negative_clipped"] = frame["T"] < 0
    frame.loc[frame["T_negative_clipped"], "T"] = 0.0
    grid = np.arange(H.GRID[0], H.GRID[1] + 1)
    series = {}
    for h in "NS":
        g = frame[frame.hemisphere == h].set_index("cr")
        series[h] = dict(T7=g["T"].reindex(grid), R7=g["Tdot_per_day"].reindex(grid))
    return frame, series, CR_LAST


class LevelOurs2(H.LevelOurs):
    """Our R1 rows, cycles 24-25: as H.LevelOurs, with cycle x hemisphere intercepts and a Joy slope per cycle in C2."""

    def __init__(self, kind, rows):
        if kind == "R1":
            super().__init__(kind, rows)
            return
        self.kind, self.regions = kind, rows
        key = rows.cr.astype(str) + rows.hemisphere
        reg = rows[key.map(key.value_counts()).to_numpy() >= 3]
        self.reg_index = reg.index.to_numpy()
        tot = reg.groupby(["cr", "hemisphere", "cycle"]).phi_mx.sum().reset_index()
        tot = tot.sort_values(["cr", "hemisphere", "phi_mx", "cycle"], ascending=[True, True, False, True])
        cyc = tot.drop_duplicates(["cr", "hemisphere"]).set_index(["cr", "hemisphere"]).cycle   # tie: older cycle
        g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby(["cr", "hemisphere"], sort=True)
        cells = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), mphi=("phi_mx", "mean"),
                      age=("age_days", "mean")).reset_index()
        cells["cycle"] = cyc.loc[list(zip(cells.cr, cells.hemisphere))].to_numpy()
        self.rows, self.x = cells, cells.cr.to_numpy() + 0.5
        self.w = np.ones(len(cells))
        lat = (cells.wl / cells.phi).to_numpy()
        groups = [((cells.cycle == c) & (cells.hemisphere == h)).to_numpy(float) for c in (24, 25) for h in "NS"]
        joy = [((lat - 15) * (cells.cycle == c)).to_numpy(float) for c in (24, 25)]
        C = np.column_stack(groups + joy + [np.log(cells.mphi.to_numpy()), cells.age.to_numpy()])
        self.C = C[:, np.abs(C).sum(axis=0) > 0]
        self.member = pd.Index(cells.cr.astype(str) + cells.hemisphere).get_indexer(reg.cr.astype(str) + reg.hemisphere)
        self.cr = cells.cr.to_numpy()
        self.hemisphere = cells.hemisphere.to_numpy()
        self.cycle = cells.cycle.to_numpy()
        self.block = (self.cr - E.BLOCK_ORIGIN) // E.BLOCK
        self.sw = np.sqrt(self.w)


def ours_sample(series):
    r = pd.read_csv(H.ROWS_R1, usecols=H.OURS_COLUMNS)
    r = r[r.cycle.isin((24, 25))].reset_index(drop=True)     # explicit: our R1 rows of cycles 24-25
    P = H.predictors(series, r.hemisphere.to_numpy(), r.x.to_numpy())
    ok = P.notna().all(axis=1).to_numpy()
    r = r[ok].reset_index(drop=True)
    r["phi_tilde"] = r.phi_mx
    r["lat"] = r.lat_mean_deg
    return r


def setup(path=SSN):
    S = H.S
    frame, series, last = ssn_series(path)
    arise, counts = H.arise_sample(series)            # cycles 23-25 (H.CYCLES_H6), finite T0/R7, Phi~ within era
    arise = arise[arise.CR <= ARISE_CR_MAX].reset_index(drop=True)
    counts["sample"] = len(arise)
    ours = ours_sample(series)
    designs = {"mdi": arise[(arise.CR <= H.SWITCH_CR - 1) & (arise.cycle == 23)].reset_index(drop=True),
               "both": arise}
    lv, Pl, refs = {}, {}, {}
    for d, sub in designs.items():
        lv[(d, "R1")] = EB.LevelE("R1", sub)
        c2 = EB.LevelE("C2", sub)
        if len(c2.rows) >= H.C2_MIN_CELLS:
            lv[(d, "C2")] = c2
    lv[("r1_ours", "R1")] = LevelOurs2("R1", ours)
    c2 = LevelOurs2("C2", ours)
    if len(c2.rows) >= H.C2_MIN_CELLS:
        lv[("r1_ours", "C2")] = c2
    for key, L in lv.items():
        Pl[key] = H.predictors(series, L.hemisphere, L.x)
    for d in H.DESIGNS:
        refs[d] = E.reference(lv[(d, "R1")], Pl[(d, "R1")])
    a1 = {d: (1 / 0.9 - 1) / (refs[d]["T_med"] / E.T_SCALE) ** 2 for d in H.DESIGNS}
    taus = {d: {t["delta"]: E.tau_for(t["delta"], a1[d], refs[d]) for t in H.TRUTHS if t["kind"] == "M2"}
            for d in H.DESIGNS}
    for d in H.DESIGNS:
        for t in taus[d].values():
            if not (np.isfinite(t) and 0 <= t <= E.TAU_GRID[-1]):
                raise SystemExit(f"H6-SSN refused: true tau outside the grid ({d}: {taus[d]})")
    S.clear()
    S.update(frame=frame, series=series, last=last, arise=arise, counts=counts, ours=ours, designs=designs, lv=lv,
             Pl=Pl, refs=refs, a1=a1, taus=taus, gen=json.loads(H.GENERATOR.read_text()))
    return S


AREAS_PROTOCOL = Path("docs/PROTOCOL_EQ8_H6_AREAS.md")
AREAS_RECEIPT = Path("results/EQ8_HMI/H6_AREAS/FREEZE_H6_AREAS.json")


def inputs():
    return [H.PROTOCOL, AREAS_PROTOCOL, Path("scripts/eq8_h6_ssn.py"), Path("scripts/eq8_h6_areas.py"),
            Path("scripts/eq8_hmi_r1.py"),
            Path("scripts/eq8_e_power.py"), Path("scripts/eq8_arise_efficiency_e1.py"), Path("scripts/eq8_arise_match_p0.py"),
            SSN, H.GENERATOR, H.ROWS_R1, EB.ARISE, EB.CATALOG, EB.COMMON, Path("python/sharpbl/cycle_boundary.py")]


def freeze(approval, out=None):
    out = out or H.OUT
    out.mkdir(parents=True, exist_ok=True)
    if H.sha(H.GENERATOR) != H.GENERATOR_SHA:
        raise SystemExit("H6-SSN refused: E-b generator differs from its freeze receipt")
    eb = json.loads(EB.RECEIPT.read_text())["sha256"]
    if eb.get(str(EB.ARISE)) != H.sha(EB.ARISE) or eb.get(str(H.GENERATOR)) != H.sha(H.GENERATOR):
        raise SystemExit("H6-SSN refused: ARISE or the generator differ from the E-b freeze receipt")
    check_areas_receipt()
    rec = dict(stage="H6 SSN", approval=approval, seed_base=H.SEED, frozen=time.strftime("%Y-%m-%d %H:%M:%S"),
               sha256={str(p): H.sha(p) for p in inputs()})
    with open(out / H.RECEIPT_NAME, "x") as f:
        f.write(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


def check_areas_receipt():
    """The inherited rules: frozen H6-areas code and protocol equal to the H6-areas freeze receipt."""
    areas = json.loads(AREAS_RECEIPT.read_text())["sha256"]
    for p in (Path("scripts/eq8_h6_areas.py"), AREAS_PROTOCOL):
        if areas.get(str(p)) != H.sha(p):
            raise SystemExit(f"H6-SSN refused: {p} differs from the H6-areas freeze receipt")


_verify_frozen = H.verify_receipt


def verify_receipt(out=None):
    """Before RUN_STARTED: stage, approval, expected SHA of the SSN file and the H6-areas receipt, then the frozen checks
    (exact input list, seed base, every fingerprint, one run only, E-b generator)."""
    out = out or H.OUT
    rec = json.loads((out / H.RECEIPT_NAME).read_text())
    if rec.get("stage") != "H6 SSN" or not rec.get("approval"):
        raise SystemExit("H6-SSN refused: receipt stage or approval missing")
    if rec["sha256"].get(str(SSN)) != SSN_SHA or H.sha(SSN) != SSN_SHA:
        raise SystemExit("H6-SSN refused: SSN file differs from the expected SHA-256")
    check_areas_receipt()
    _verify_frozen(out)


def check_dry_keys(out, limit):
    """Dry run: the workers applied the SSN substitutions (design names, levels) and produced every expected key."""
    rows = [json.loads(x) for x in open(out / "REPLICATES_H6.jsonl")]
    got = {(r["phase"], r["r"], r["noise"], r["design"], r["level"], r["truth"]) for r in rows}
    want = {k for k in H.expected_keys() if k[1] < limit}
    if got != want or len(got) != len(rows):
        raise SystemExit(f"H6-SSN dry run: keys differ from the expected set ({len(got)} against {len(want)})")
    if {r["design"] for r in rows} != set(H.DESIGNS):
        raise SystemExit("H6-SSN dry run: designs of the workers differ from the SSN designs")
    print(f"dry keys ok: {len(got)} rows, designs {sorted({r['design'] for r in rows})}")


_sensitivity_frozen = H.sensitivity


def sensitivity(y, d, level, extra_column=None):
    """As the frozen sensitivity, except the era intercept: full-sample descriptive fit only, without out-of-block metrics
    (Codex H6S_R2: holding out CR 2088-2099 removes the only cycle-24 MDI-era cells, so the era intercept is not
    identified in that training)."""
    if extra_column is None:
        return _sensitivity_frozen(y, d, level)
    if not np.isfinite(y).all():
        return f"fermo: risposta non finita in {int((~np.isfinite(y)).sum())} righe"
    lv, P, ref = H.S["lv"][(d, level)], H.S["Pl"][(d, level)], H.S["refs"][d]
    C_old = lv.C
    lv.C = np.column_stack([C_old, extra_column(lv)])
    try:
        yy = lv.aggregate(y)
        fits = H.fit3(yy, lv, P, np.ones(len(yy), bool))
    finally:
        lv.C = C_old
    a1, a2, tau = float(fits["M1"][1][0]), float(fits["M2"][1][0]), fits["tau"]
    t2m = (ref["T_med"] / E.T_SCALE) ** 2
    return dict(descriptive_full_sample_only=True, sse={k: float(fits[k][0]) for k in ("M0", "M1", "M2")}, a_M1=a1,
                drop_M1=float(1 - 1 / (1 + a1 * t2m)), a_M2=a2, tau=tau, delta=float(E.delta_of(a2, tau, ref)),
                era_coefficient_M0=float(fits["M0"][2][-1]))


H.setup = setup
H.inputs = inputs
H.verify_receipt = verify_receipt
H.sensitivity = sensitivity
H.AREAS = SSN          # path handed to the worker initialiser (H._init -> setup(path))


def selftest():
    # LevelOurs2 C2 composition on a synthetic two-cycle sample; SG/clip on a synthetic series; seeds
    rng = np.random.default_rng(3)
    n = 400
    cr = np.sort(rng.integers(2200, 2260, n))
    rows = pd.DataFrame({"HARPNUM": np.arange(n), "T_REC": "x", "x": cr + 0.5, "phi_mx": rng.lognormal(50, .5, n),
                         "lat_mean_deg": rng.uniform(5, 30, n), "age_days": rng.uniform(0, 5, n), "cr": cr,
                         "hemisphere": rng.choice(["N", "S"], n), "cycle": np.where(cr < 2230, 24, 25)})
    for i in range(8):
        rows[f"C{i}"] = rng.normal(size=n)
    lv = LevelOurs2("C2", rows)
    assert np.linalg.matrix_rank(lv.C) == lv.C.shape[1] and set(lv.cycle) == {24, 25}
    assert H.seed_of("cal", 0) == 37_750_000 and H.seed_of("ver", 0, True) == 90_751_000
    tmp = Path("/tmp/h6_ssn_selftest.csv")
    crs = np.arange(1800, 2313)
    b = np.where(crs < 1900, 5.0, 2 + np.sin(crs / 20.0))
    pd.DataFrame(dict(cr=crs, b_N=b, b_N_source=np.where(crs < 1900, "sunspot_area_scaled", "SILSO_hemispheric"),
                      b_S=-b, b_S_source=np.where(crs < 1900, "sunspot_area_scaled", "SILSO_hemispheric"))).to_csv(tmp,
                                                                                                         index=False)
    global SSN_SHA
    keep = SSN_SHA
    SSN_SHA = H.sha(tmp)
    try:
        fr, series, last = ssn_series(tmp)
    finally:
        SSN_SHA = keep
    t = series["S"]["T7"]
    assert np.isfinite(t.loc[1903]) and np.isclose(series["N"]["T7"].loc[2000], series["S"]["T7"].loc[2000])
    assert series["N"]["T7"].loc[2000] > 0 and not np.isfinite(t.loc[2310])
    assert not np.isfinite(series["N"]["T7"].loc[1902]) and np.isfinite(series["N"]["T7"].loc[1903])
    assert H.SIGMA_C[25] == -1.0 and H.setup is setup and H.inputs is inputs and H.verify_receipt is verify_receipt
    assert H.sensitivity is sensitivity
    print("selftest (SSN) ok; the frozen H6-areas selftest runs with: scripts/eq8_h6_areas.py selftest")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "predictors", "timing", "freeze", "run"])
    ap.add_argument("--approval")
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--out")
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "predictors":
        frame, series, last = ssn_series()
        print("last CR", last, "rows", len(frame), "gaps", int((frame.status != "ok").sum()),
              "clipped", frame[frame.T_negative_clipped][["cr", "hemisphere"]].values.tolist())
    elif a.cmd == "timing":
        H.timing()
    elif a.cmd == "freeze":
        if not a.approval:
            raise SystemExit("--approval required")
        freeze(a.approval)
    elif a.cmd == "run":
        if a.dry_synthetic:
            out = Path(a.out or "/tmp/H6_SSN_DRY")
            if str(out.resolve()).startswith(str(Path("results").resolve())):
                raise SystemExit("dry run must write outside results/")
            H.run(a.procs, out, dry=True, limit=a.limit)
            if a.limit:
                check_dry_keys(out, a.limit)
        else:
            H.run(a.procs, H.OUT)


if __name__ == "__main__":
    main()
