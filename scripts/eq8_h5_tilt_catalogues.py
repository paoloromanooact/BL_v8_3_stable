#!/usr/bin/env python3
"""Equation (8), step H5: tilt catalogues of note section 8.2 (MWO magnetic and DPD white-light tilts of the project's
MWO catalogue R4) in test 3 of the note (eq. 21): are Joy residuals described better by T or by chi? E-a2 predictors
(MDI + HMI), 1996-2012. Post hoc and descriptive, no SSN.

Rules: docs/PROTOCOL_EQ8_H5_TILT_CATALOGUES.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the freeze receipt
  run                            the single run
  dryrun --out DIR               synthetic tilts (observed tilts not used), new directory outside results/
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_h1_h7_reversal_quadrature as H17  # noqa: E402  (JSON cleaning)
import eq8_h2_cumulative_source as H2  # noqa: E402  (fingerprints, exclusive publication)

PROTOCOL = Path("docs/PROTOCOL_EQ8_H5_TILT_CATALOGUES.md")
OUT = Path("results/EQ8_HMI/H5_TILT_CATALOGUES")
RECEIPT_NAME, RUN_NAME = "FREEZE_H5.json", "RUN_RECEIPT_H5.json"
REL = Path("results/MWO_TILT_CATALOGUE_RELEASE")
TABLES = {"ISOLATED": REL / "MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv", "ALL": REL / "MWO_TILT_CATALOGUE_ALL_1974_2012.csv"}
WL = REL / "COMPARISONS" / "WL_TILTS.csv"
REL_META = REL / "META.json"
E_DIR = Path("results/EQ8_E")
PRED, E_FREEZE, E_RUN = E_DIR / "PREDICTORS_MDI_HMI.csv", E_DIR / "FREEZE_E_A.json", E_DIR / "RUN_RECEIPT_E_A.json"
BLOCK, GUARD, BLOCK_SENS = 12, 3, 24
JOY_MIN = 10
MDI_LAST_CR = 2096
SIGN = {23: -1.0, 24: 1.0}
N_BOOT = 2000
SEED = 37_720_000


def sha(path):
    return H2.sha(path)


# ----------------------------------------------------------------------------- data

def provenance():
    meta = json.loads(REL_META.read_text())["products_sha256"]
    for name, p in [("MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv", TABLES["ISOLATED"]),
                    ("MWO_TILT_CATALOGUE_ALL_1974_2012.csv", TABLES["ALL"]), ("COMPARISONS/WL_TILTS.csv", WL)]:
        if meta.get(name) != sha(p):
            raise SystemExit(f"H5 refused: {p} differs from the MWO release META")
    run_e = json.loads(E_RUN.read_text())
    if json.loads(E_FREEZE.read_text()).get("stage") != "EQ8_E_A2" or run_e.get("freeze_receipt_sha256") != sha(E_FREEZE) \
            or run_e["products"]["PREDICTORS_MDI_HMI.csv"] != sha(PRED):
        raise SystemExit("H5 refused: PREDICTORS_MDI_HMI.csv is not the product of the frozen E-a2 run")


def predictors():
    p = pd.read_csv(PRED)
    p = p[(p.status == "ok") & np.isfinite(p["T"]) & np.isfinite(p.Tdot_per_day)]
    return p[["cr", "hemisphere", "T", "Tdot_per_day"]].rename(columns={"Tdot_per_day": "Tdot"})


TILT_COLUMNS = ("tilt_deg", "joy_gamma_deg")


def records(table="ISOLATED", pred=None, synthetic_rng=None):
    """Catalogue rows joined with the E-a2 predictors of their CR and hemisphere; MWO and (ISOLATED only) DPD tilts.
    In the dry run the observed tilt columns are never read (usecols) and synthetic tilts replace them."""
    cols = None
    if synthetic_rng is not None:
        cols = [c for c in pd.read_csv(TABLES[table], nrows=0).columns if c not in TILT_COLUMNS]
    c = pd.read_csv(TABLES[table], dtype={"noaa": str}, usecols=cols)
    if c.duplicated(["noaa", "day_utc"]).any():
        raise ValueError("duplicated (noaa, day) in the catalogue")
    if table == "ISOLATED":
        wl_cols = ["noaa", "day", "wl_status"] + ([] if synthetic_rng is not None else ["gamma_wl"])
        wl = pd.read_csv(WL, dtype={"noaa": str}, usecols=wl_cols).rename(columns={"day": "day_utc"})
        if len(wl) != len(c):
            raise ValueError("WL_TILTS and the isolated table differ in length")
        c = c.merge(wl, on=["noaa", "day_utc"], how="left", validate="1:1")
        if c.wl_status.isna().any():
            raise ValueError("isolated rows without a WL_TILTS row")
    pred = predictors() if pred is None else pred
    n0 = len(c)
    c = c.merge(pred, left_on=["carrington_rotation", "hemisphere"], right_on=["cr", "hemisphere"], how="inner",
                validate="m:1")
    c.attrs["join"] = dict(catalogue_rows=n0, joined_rows=len(c))
    c = c[c.cycle.isin([23, 24])].copy()
    c["hale"] = np.where(c.leading_polarity_sign == c.hale_expected_sign, 1.0, -1.0)
    c["chi"] = c.cycle.map(SIGN) * c.Tdot
    if synthetic_rng is not None:                       # dry run: Joy law plus noise, no dependence on T or chi
        rng = synthetic_rng
        c["joy_gamma_deg"] = 25 * np.sin(np.deg2rad(c.lat_flux_weighted_deg.abs())) + rng.normal(0, 18, len(c))
        if table == "ISOLATED":
            c["gamma_wl"] = 22 * np.sin(np.deg2rad(c.dpd_lat_deg.abs())) + rng.normal(0, 18, len(c))
    return c.sort_values(["carrington_rotation", "noaa"]).reset_index(drop=True)


def measure(c, name):
    """Arrays for one tilt measure: alpha, x = sin|lambda|, weight, Joy reference mask, and the response kind."""
    if name == "MWO":
        d = c
        return d, d.joy_gamma_deg.to_numpy(), np.sin(np.deg2rad(d.lat_flux_weighted_deg.abs())).to_numpy(), \
            d.flux_window_mx.to_numpy(), (d.hale == 1).to_numpy()
    if name == "DPD":
        d = c[c.wl_status == "ok"].reset_index(drop=True)
        return d, d.gamma_wl.to_numpy(), np.sin(np.deg2rad(d.dpd_lat_deg.abs())).to_numpy(), d.dpd_area_msh.to_numpy(), \
            np.ones(len(d), bool)
    if name == "MWO_dsinaH":                             # secondary branch: d sin(alpha) H per unit flux, flux as weight
        d = c
        y = d.separation_deg.to_numpy() * np.sin(np.deg2rad(d.joy_gamma_deg.to_numpy())) * d.hale.to_numpy()
        return d, y, None, d.flux_window_mx.to_numpy(), None
    if name == "MWO_PhidsinaH":                          # response of eq. 21: Phi d sin(alpha) H (scaled), equal weights
        d = c
        phi = d.flux_window_mx.to_numpy()
        y = phi / phi.mean() * d.separation_deg.to_numpy() * np.sin(np.deg2rad(d.joy_gamma_deg.to_numpy())) \
            * d.hale.to_numpy()
        return d, y, None, np.ones(len(d)), None
    raise ValueError(name)


# ----------------------------------------------------------------------------- statistic

def composition(d, epochs=False):
    cols = [((d.cycle == c) & (d.hemisphere == h)).to_numpy(float) for c in (23, 24) for h in "NS"]
    if epochs:
        for e in sorted(d.epoch.unique())[1:]:
            cols.append((d.epoch == e).to_numpy(float))
    return np.column_stack(cols)


def wls(X, y, w):
    sw = np.sqrt(w)
    return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]


def block_parts(d, alpha, x, ref, block, origin=None):
    """Per held-out block: test and training masks and the residuals w.r.t. the Joy law refitted on the training rows
    (per cycle x hemisphere, slope through the origin on sin|lambda|, reference rows only). x None: no Joy law."""
    cr = d.carrington_rotation.to_numpy()
    origin = int(cr.min()) if origin is None else origin
    blk = (cr - origin) // block
    groups = (d.cycle.astype(str) + d.hemisphere).to_numpy()
    parts = []
    for b in np.unique(blk):
        test = blk == b
        lo, hi = origin + block * b, origin + block * b + block - 1
        train = (cr < lo - GUARD) | (cr > hi + GUARD)
        if x is None:
            res = alpha.astype(float).copy()
        else:
            res = np.full(len(cr), np.nan)
            for g in np.unique(groups):
                gi = groups == g
                r = train & gi & ref
                if r.sum() >= JOY_MIN and np.dot(x[r], x[r]) > 0:
                    slope = np.dot(x[r], alpha[r]) / np.dot(x[r], x[r])
                    res[gi] = alpha[gi] - slope * x[gi]
        parts.append((int(b), test, train, res))
    return parts


def test3(d, alpha, x, w, ref, block=BLOCK, epochs=False, phase=None, rows=None, origin=None):
    """Out-of-block SSE per block of the residual models composition + T, + chi, + T + chi (WLS). Test rows whose
    cycle x hemisphere group has no training row are excluded from all three models and counted."""
    C = composition(d, epochs)
    T, chi = d["T"].to_numpy(), d.chi.to_numpy()
    designs = {"T": np.column_stack([C, T]), "chi": np.column_stack([C, chi]), "T_chi": np.column_stack([C, T, chi])}
    w = w / w.mean()
    sel = np.ones(len(d), bool) if rows is None else rows
    ph = np.ones(len(d), bool) if phase is None else phase
    groups = (d.cycle.astype(str) + d.hemisphere).to_numpy()
    out = []
    for b, test, train, res in block_parts(d, alpha, x, ref, block, origin):
        ok = np.isfinite(res) & sel
        ev, fit = test & ok & ph, train & ok & ph
        covered = np.isin(groups, np.unique(groups[fit]))
        n_uncovered = int((ev & ~covered).sum())
        ev = ev & covered
        if not ev.any() or fit.sum() < C.shape[1] + 3:
            if n_uncovered:                              # recorded, kept out of the statistic and of the bootstrap
                out.append(dict(block=b, n=0, n_excluded_uncovered_group=n_uncovered, skipped=True))
            continue
        sse = {}
        for k, X in designs.items():
            beta = wls(X[fit], res[fit], w[fit])
            sse[k] = float(np.sum(w[ev] * (res[ev] - X[ev] @ beta) ** 2))
        out.append(dict(block=b, n=int(ev.sum()), n_excluded_uncovered_group=n_uncovered, **sse))
    return out


def gains(blocks, rng=None, n_boot=0):
    excluded = int(sum(b.get("n_excluded_uncovered_group", 0) for b in blocks))
    blocks = [b for b in blocks if not b.get("skipped")]
    if not blocks:
        return dict(n_blocks=0, n_scored=0, n_excluded_uncovered_group=excluded, G3=None, G3p=None, G3_ci=[None, None],
                    G3p_ci=[None, None])
    s = {k: np.array([b[k] for b in blocks]) for k in ("T", "chi", "T_chi")}
    if s["T"].sum() <= 0:
        return dict(n_blocks=len(blocks), n_scored=int(sum(b["n"] for b in blocks)), n_excluded_uncovered_group=excluded,
                    G3=None, G3p=None, G3_ci=[None, None], G3p_ci=[None, None], status="SSE(T) nulla")
    g3 = 1 - s["chi"].sum() / s["T"].sum()
    g3p = 1 - s["T_chi"].sum() / s["T"].sum()
    out = dict(n_blocks=len(blocks), n_scored=int(sum(b["n"] for b in blocks)), n_excluded_uncovered_group=excluded,
               G3=float(g3), G3p=float(g3p), sse={k: float(v.sum()) for k, v in s.items()}, G3_ci=[None, None],
               G3p_ci=[None, None], n_boot_valid=0)
    if n_boot:
        idx = rng.integers(0, len(blocks), size=(n_boot, len(blocks)))
        t = s["T"][idx].sum(1)
        good = t > 0                                    # degenerate replicas (SSE(T) = 0) are dropped and counted
        b3 = 1 - s["chi"][idx].sum(1)[good] / t[good]
        b3p = 1 - s["T_chi"][idx].sum(1)[good] / t[good]
        out["n_boot_valid"] = int(good.sum())
        if good.any():
            out["G3_ci"] = [float(v) for v in np.percentile(b3, [2.5, 97.5])]
            out["G3p_ci"] = [float(v) for v in np.percentile(b3p, [2.5, 97.5])]
    return out


def reading(ci, primary=True):
    if ci[0] is None:
        return "n.d."
    if primary:
        return ("residui descritti meglio da χ che da T" if ci[0] > 0 else
                "residui descritti meglio da T che da χ" if ci[1] < 0 else "indeciso")
    return ("χ aggiunge capacità predittiva a T" if ci[0] > 0 else
            "SSE fuori blocco maggiore aggiungendo χ (perdita predittiva compatibile col nullo)" if ci[1] < 0
            else "indeciso")


def joy_full(d, alpha, x, w, ref):
    rows = []
    for c in (23, 24):
        for h in "NS":
            g = ((d.cycle == c) & (d.hemisphere == h)).to_numpy() & ref
            if g.sum() < JOY_MIN:
                continue
            rows.append(dict(cycle=c, hemisphere=h, n=int(g.sum()),
                             slope_weighted=float(np.sum(w[g] * x[g] * alpha[g]) / np.sum(w[g] * x[g] ** 2)),
                             slope_unweighted=float(np.dot(x[g], alpha[g]) / np.dot(x[g], x[g]))))
    return rows


def correlations(d, alpha, x, w, ref):
    """Residual from the full-sample Joy law (per cycle x hemisphere) against T and chi: Pearson and Spearman."""
    res = alpha.astype(float).copy()
    if x is not None:
        for r in joy_full(d, alpha, x, w, ref):
            g = ((d.cycle == r["cycle"]) & (d.hemisphere == r["hemisphere"])).to_numpy()
            res[g] = alpha[g] - r["slope_unweighted"] * x[g]
    out = {}
    for k in ("T", "chi"):
        v = d[k].to_numpy()
        out[f"pearson_{k}"] = float(np.corrcoef(res, v)[0, 1])
        out[f"spearman_{k}"] = float(pd.Series(res).rank().corr(pd.Series(v).rank()))
    return out


# ----------------------------------------------------------------------------- run

def analysis(rng_tilts=None):
    pred = predictors()
    iso = records("ISOLATED", pred, rng_tilts)
    allr = records("ALL", pred, rng_tilts)
    origin = int(iso.carrington_rotation.min())        # block origin common to every measure and variant
    table, joy, corr, blocks_out = [], [], {}, []
    k = 0

    def go(measure_name, variant, d, alpha, x, w, ref, **kw):
        nonlocal k
        for phase_name in ("all", "rise", "decline"):
            ph = None if phase_name == "all" else (d.Tdot.to_numpy() > 0 if phase_name == "rise"
                                                     else d.Tdot.to_numpy() < 0)
            seed = SEED + 100 * k if phase_name == "all" else None
            k += phase_name == "all"
            bl = test3(d, alpha, x, w, ref, phase=ph, origin=origin, **kw)
            blocks_out.extend(dict(measure=measure_name, variant=variant, phase=phase_name, **b) for b in bl)
            g = gains(bl, np.random.default_rng(seed) if seed else None, N_BOOT if seed else 0)
            table.append(dict(measure=measure_name, variant=variant, phase=phase_name, n_rows=len(d), seed=seed,
                              **{kk: v for kk, v in g.items() if kk != "sse"},
                              sse_T=g.get("sse", {}).get("T"), sse_chi=g.get("sse", {}).get("chi"),
                              sse_T_chi=g.get("sse", {}).get("T_chi"),
                              reading_G3=reading(g["G3_ci"]), reading_G3p=reading(g["G3p_ci"], False)))

    for name in ("MWO", "DPD", "MWO_dsinaH", "MWO_PhidsinaH"):
        d, alpha, x, w, ref = measure(iso, name)
        ref = np.ones(len(d), bool) if ref is None else ref
        go(name, "primary", d, alpha, x, w, ref)
        if name in ("MWO_PhidsinaH",):
            continue                                    # secondary response: primary configuration only
        go(name, "equal_weights", d, alpha, x, np.ones(len(d)), ref)
        mdi = (d.carrington_rotation <= MDI_LAST_CR).to_numpy()
        go(name, "mdi_era", d[mdi].reset_index(drop=True), alpha[mdi], None if x is None else x[mdi], w[mdi], ref[mdi])
        go(name, "block_24", d, alpha, x, w, ref, block=BLOCK_SENS)
        if name != "DPD":
            go(name, "hale_only", d, alpha, x, w, ref, rows=(d.hale == 1).to_numpy())
            da, aa, xa, wa, ra = measure(allr, name)
            go(name, "all_table", da, aa, xa, wa, np.ones(len(da), bool) if ra is None else ra)
        if x is not None:
            joy += [dict(measure=name, **r) for r in joy_full(d, alpha, x, w / w.mean(), ref)]
        corr[name] = correlations(d, alpha, x, w, ref)
    # same groups, equal weights: MWO and DPD on the rows where both tilts exist
    both = iso[iso.wl_status == "ok"].reset_index(drop=True)
    for name in ("MWO", "DPD"):
        d, alpha, x, w, ref = measure(both, name)
        go(name, "same_groups_equal_weights", d, alpha, x, np.ones(len(d)), ref)
    epochs = sorted(iso.epoch.unique())
    tab = pd.DataFrame(table)
    prim = tab[(tab.variant == "primary") & (tab.phase == "all")]
    summary = dict(n_records=dict(isolated=len(iso), all=len(allr), dpd_ok=int((iso.wl_status == "ok").sum())),
                   join=dict(isolated=iso.attrs.get("join"), all=allr.attrs.get("join")), block_origin_cr=origin,
                   cr_range=[int(iso.carrington_rotation.min()), int(iso.carrington_rotation.max())],
                   by_cycle=iso.cycle.value_counts().sort_index().to_dict(), correlations=corr, epochs=epochs,
                   epoch_sensitivity=("non valutabile: un'unica epoca strumentale MWO nel periodo comune" if len(epochs) == 1
                                      else "da calcolare"),
                   primary=prim.to_dict("records"),
                   note=("post hoc, descrittivo: tilt MWO e DPD già visti in T3 (contro l'ampiezza), predittori E-a2 già "
                         "visti; intervalli bootstrap sulle SSE dei blocchi a fit fissati; legge di Joy non pesata; "
                         "emisfero MWO anche per DPD; nessuna SSN"))
    return tab, pd.DataFrame(joy), summary, pd.DataFrame(blocks_out)


def claim_run(out):
    """Refuse a completed run; distinguish an interrupted attempt; otherwise create the exclusive start marker."""
    if (out / RUN_NAME).exists():
        raise SystemExit("H5 refused: a run was already completed")
    try:
        with (out / "RUN_STARTED").open("x") as f:
            f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("H5 refused: an interrupted attempt exists (RUN_STARTED without run receipt)") from None


def run(dry_out=None):
    if dry_out is None:
        verify_receipt()
        claim_run(OUT)
        out_dir, rng = OUT, None
    else:
        provenance()
        out_dir = Path(dry_out)
        out_dir.mkdir(parents=True, exist_ok=False)
        rng = np.random.default_rng(12345)
    tab, joy, summary, blocks = analysis(rng)
    if dry_out is not None:
        summary["dry_run"] = "PROVA A SECCO: tilt MWO e DPD sintetici (legge di Joy + rumore); predittori E-a2 osservati"
        for df in (tab, joy, blocks):
            df["synthetic_dry_run"] = True
    tab.to_csv(out_dir / "H5_TABLE.csv", index=False)
    joy.to_csv(out_dir / "H5_JOY.csv", index=False)
    blocks.to_csv(out_dir / "H5_BLOCKS.csv", index=False)
    H17.write_json(out_dir / "H5_SUMMARY.json", summary)
    if dry_out is None:
        products = ["H5_TABLE.csv", "H5_JOY.csv", "H5_BLOCKS.csv", "H5_SUMMARY.json"]
        H2.publish_exclusive(OUT / RUN_NAME, json.dumps(dict(
            freeze_receipt_sha256=sha(OUT / RECEIPT_NAME), products={p: sha(OUT / p) for p in products}), indent=2) + "\n")
    pd.set_option("display.width", 250)
    print(tab[tab.phase == "all"][["measure", "variant", "n_scored", "G3", "G3_ci", "reading_G3", "G3p", "G3p_ci",
                                   "reading_G3p"]].to_string(index=False))
    print(json.dumps(H17.clean(summary["correlations"]), indent=1))


# ----------------------------------------------------------------------------- freeze

def inputs(protocol=PROTOCOL):
    paths = (protocol, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_h1_h7_reversal_quadrature.py"),
             Path("scripts/eq8_h2_cumulative_source.py"), TABLES["ISOLATED"], TABLES["ALL"], WL, REL_META, PRED, E_FREEZE,
             E_RUN)
    return {str(p): sha(p) for p in paths}


def freeze(approval, out=OUT, protocol=PROTOCOL):
    if not approval.strip() or not protocol.is_file():
        raise SystemExit("H5 freeze requires the final protocol and the written approval")
    provenance()
    receipt = dict(stage="EQ8_H5", approval=approval, seed_base=SEED, sha256=inputs(protocol))
    out.mkdir(parents=True, exist_ok=True)
    H2.publish_exclusive(out / RECEIPT_NAME, json.dumps(receipt, indent=2) + "\n")


def verify_receipt(out=OUT, protocol=PROTOCOL):
    if not (out / RECEIPT_NAME).is_file():
        raise SystemExit("H5 refused: no freeze receipt")
    r = json.loads((out / RECEIPT_NAME).read_text())
    if r.get("stage") != "EQ8_H5" or not r.get("approval", "").strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != inputs(protocol):
        raise SystemExit("H5 refused: receipt or fingerprints differ")
    provenance()


# ----------------------------------------------------------------------------- selftest

def synthetic_frame(rng, n=1500, depend="chi"):
    cr = np.sort(rng.integers(1911, 2131, n))
    hemi = rng.choice(["N", "S"], n)
    cycle = np.where(cr < 2075, 23, 24)
    lat = rng.uniform(5, 35, n) * np.where(hemi == "N", 1, -1)
    T = 1 + np.sin(2 * np.pi * (cr - 1911) / 147.0) ** 2 + rng.normal(0, 0.05, n)
    Tdot = np.cos(2 * np.pi * (cr - 1911) / 73.5) * 0.01 + rng.normal(0, 0.001, n)
    d = pd.DataFrame(dict(carrington_rotation=cr, hemisphere=hemi, cycle=cycle, T=T, Tdot=Tdot,
                          epoch=np.where(cr < 2000, "E7", "E8")))
    d["chi"] = d.cycle.map(SIGN) * d.Tdot
    x = np.sin(np.deg2rad(np.abs(lat)))
    effect = {"chi": 800 * d.chi.to_numpy(), "T": 8 * (d["T"].to_numpy() - 1.5), "none": 0.0}[depend]
    alpha = 25 * x + effect + rng.normal(0, 3, n)
    return d, alpha, x


def selftest():
    rng = np.random.default_rng(3)
    # 1. chi explains the residuals: G3 > 0 with the interval above zero; T explains them: G3 < 0
    d, alpha, x = synthetic_frame(rng, depend="chi")
    w, ref = np.ones(len(d)), np.ones(len(d), bool)
    g = gains(test3(d, alpha, x, w, ref), np.random.default_rng(1), 500)
    assert g["G3"] > 0.2 and g["G3_ci"][0] > 0 and reading(g["G3_ci"]).startswith("residui descritti meglio da χ"), g
    d, alpha, x = synthetic_frame(rng, depend="T")
    g = gains(test3(d, alpha, x, w, ref), np.random.default_rng(1), 500)
    assert g["G3"] < 0 and g["G3_ci"][1] < 0 and reading(g["G3_ci"]).startswith("residui descritti meglio da T"), g
    d, alpha, x = synthetic_frame(rng, depend="none")
    g = gains(test3(d, alpha, x, w, ref), np.random.default_rng(1), 500)
    assert abs(g["G3"]) < 0.05, g
    # 2. the Joy law is refitted out of block: the slope of a pure Joy law is recovered and residuals vanish
    pure = 25 * x
    for b, test, train, res in block_parts(d, pure, x, ref, BLOCK):
        assert np.nanmax(np.abs(res)) < 1e-9
    # 3. reference mask: only Hale rows enter the Joy slope (an anti-Hale row with an extreme tilt does not move it)
    alpha2 = 25 * x
    alpha2[0] = 1000.0
    ref2 = np.ones(len(d), bool)
    ref2[0] = False
    res = block_parts(d, alpha2, x, ref2, BLOCK)[-1][3]
    assert np.nanmax(np.abs(np.delete(res, 0))) < 1e-9
    # 4. bootstrap of paired block SSE is reproducible with a fixed seed; empty input gives n.d.
    bl = test3(d, alpha, x, w, ref)
    assert gains(bl, np.random.default_rng(9), 100) == gains(bl, np.random.default_rng(9), 100)
    assert gains([], None, 0)["G3"] is None and reading([None, None]) == "n.d."
    zero = [dict(block=0, n=3, T=0.0, chi=0.0, T_chi=0.0)]
    assert gains(zero, np.random.default_rng(1), 10)["status"] == "SSE(T) nulla"
    lone = d.copy()
    lone.loc[lone.index[-1], ["cycle", "hemisphere"]] = [24, "N"]
    only = lone.index.to_numpy() == lone.index[-1]
    lone.loc[(lone.cycle == 24) & (lone.hemisphere == "N") & ~only, "hemisphere"] = "S"
    blk = test3(lone, alpha, None, w, ref)
    assert sum(b["n_excluded_uncovered_group"] for b in blk) == 1
    solo = lone.copy()                                  # the uncovered row alone in its block: recorded, not scored
    solo.loc[solo.index[-1], "carrington_rotation"] = int(solo.carrington_rotation.max()) + 40
    sb = test3(solo, alpha, None, w, ref)
    assert any(b.get("skipped") and b["n_excluded_uncovered_group"] == 1 for b in sb)
    gs = gains(sb, np.random.default_rng(2), 50)
    assert gs["n_excluded_uncovered_group"] == 1 and gs["n_blocks"] == sum(not b.get("skipped") for b in sb)
    # 5. alternative branch without Joy law; epochs add columns
    assert block_parts(d, alpha, None, ref, BLOCK)[0][3][0] == alpha[0]
    assert composition(d, epochs=True).shape[1] == 5
    # 6. receipts and run claims (temporary directory)
    with tempfile.TemporaryDirectory() as tmp:
        out, proto = Path(tmp) / "out", Path(tmp) / "proto.md"
        proto.write_text("protocol\n")
        assert H17.refused(lambda: verify_receipt(out, proto))
        freeze("test approval", out, proto)
        verify_receipt(out, proto)
        assert H17.refused(lambda: freeze("again", out, proto))
        proto.write_text("changed\n")
        assert H17.refused(lambda: verify_receipt(out, proto))
        claim_run(out)
        assert H17.refused(lambda: claim_run(out))
        (out / RUN_NAME).write_text("{}\n")
        assert H17.refused(lambda: claim_run(out))
    assert all(SEED <= SEED + 100 * k <= 37_729_999 for k in range(100))
    print("H5 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run", "dryrun"))
    parser.add_argument("--approval", default="")
    parser.add_argument("--out", default="", help="dryrun: output directory outside results/")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    elif args.mode == "dryrun":
        if not args.out or Path(args.out).resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dryrun needs --out outside results/")
        run(dry_out=args.out)
    else:
        run()


if __name__ == "__main__":
    main()
