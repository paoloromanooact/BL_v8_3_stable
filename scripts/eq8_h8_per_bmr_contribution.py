#!/usr/bin/env python3
"""Equation (8), step H8: prediction 3 of the note -- signed dipole contribution per BMR (Phi d cos(lambda) sin(alpha) H,
not normalised by flux) at fixed T, in phases of rapid rise and rapid decline. HMI R1 sample, variant A predictors.
Post hoc and descriptive, no SSN.

Rules: docs/PROTOCOL_EQ8_H8_PER_BMR_CONTRIBUTION.md (frozen copy of the reviewed draft).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the freeze receipt
  run                            the single run
  dryrun --out DIR               synthetic response (observed contribution column not read), new directory outside results/
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_c_test5 as C  # noqa: E402
import eq8_h1_h7_reversal_quadrature as H17  # noqa: E402  (activity with signed rate, JSON cleaning)
import eq8_h2_cumulative_source as H2  # noqa: E402  (provenance, fingerprints, exclusive publication)

PROTOCOL = Path("docs/PROTOCOL_EQ8_H8_PER_BMR_CONTRIBUTION.md")
OUT = Path("results/EQ8_HMI/H8_PER_BMR")
RECEIPT_NAME, RUN_NAME = "FREEZE_H8.json", "RUN_RECEIPT_H8.json"
SCALE = 1e30
BLOCK, BLOCK_SENS = 26, (13, 39)
N_BOOT = 2000
SEED = 37_730_000
GROUPS = [(c, h) for c in (24, 25) for h in "NS"]


def sha(path):
    return H2.sha(path)


def provenance():
    """Catalogue, common sample, masked activity and C script as fixed in the C freeze receipt (no polar products)."""
    fixed = json.loads(H2.C_FREEZE.read_text())["sha256"]
    for p in (H2.CATALOG, H2.COMMON, C.MASKED, H2.C_SCRIPT):
        if fixed.get(str(p)) != sha(p):
            raise SystemExit(f"H8 refused: {p} differs from the one fixed in the C receipt")


# ----------------------------------------------------------------------------- data

def synthetic_y(seed=777):
    """Dry run: one heavy-tailed synthetic contribution per HARPNUM (no dependence on Tdot), reused by every variant."""
    h = pd.read_csv(H2.CATALOG, usecols=["HARPNUM"]).HARPNUM.to_numpy()
    rng = np.random.default_rng(seed)
    return pd.Series(SCALE * (0.4 + rng.standard_t(3, len(h)) * 2.0), index=h)


def regions(full=False, synthetic=None, act=None):
    """R1 sample (or full SOURCES catalogue) with variant A T and signed Tdot at the region CR and hemisphere.
    synthetic: Series of synthetic contributions by HARPNUM (dry run; the observed column is then not read)."""
    cols = ["HARPNUM", "role", "phi_mx", "cr", "hemisphere", "cycle", "valid_bl"]
    if synthetic is None:
        cols.append("source_flux_mx_cm")
    cat = pd.read_csv(H2.CATALOG, usecols=cols)
    common = pd.read_csv(H2.COMMON)
    if not (cat.HARPNUM.to_numpy() == common.HARPNUM.to_numpy()).all():
        raise ValueError("catalogue and common sample are not aligned by HARPNUM")
    if not full:
        cat = cat[common.common_integral.to_numpy() & cat.role.isin(["primary", "both"]).to_numpy()]
    cat = cat.copy()
    if synthetic is not None:
        cat["source_flux_mx_cm"] = synthetic.reindex(cat.HARPNUM).to_numpy()
    act = H17.activity("unmasked") if act is None else act
    rows = []
    for h in "NS":
        a = act[h]
        r = cat[cat.hemisphere == h].copy()
        r["T"] = a["T"].reindex(r.cr).to_numpy()
        r["Tdot"] = a["rate_signed"].reindex(r.cr).to_numpy()
        rows.append(r)
    r = pd.concat(rows).sort_values(["cr", "HARPNUM"]).reset_index(drop=True)
    n0 = len(r)
    r = r[np.isfinite(r["T"]) & np.isfinite(r.Tdot)]
    n_undef = n0 - len(r)
    n_zero = int((r.Tdot == 0).sum())
    r = r[r.Tdot != 0].reset_index(drop=True)
    r["y"] = r.source_flux_mx_cm / SCALE
    r.attrs["counts"] = dict(rows=n0, excluded_undefined_predictor=n_undef, excluded_zero_rate=n_zero, used=len(r))
    return r


def design(r, quadratic=True, log_phi=False, phase_intercept=False):
    cols = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c, h in GROUPS]
    names = [f"a_{c}{h}" for c, h in GROUPS]
    cols += [r["T"].to_numpy()]
    names += ["beta_T"]
    if quadratic:
        cols.append(r["T"].to_numpy() ** 2)
        names.append("beta_T2")
    if log_phi:
        cols.append(np.log10(r.phi_mx.to_numpy()))
        names.append("beta_logphi")
    if phase_intercept:
        cols.append((r.Tdot.to_numpy() > 0).astype(float))
        names.append("delta_growth")
    rate = np.abs(r.Tdot.to_numpy())
    cols += [rate * (r.Tdot.to_numpy() > 0), rate * (r.Tdot.to_numpy() < 0)]
    names += ["gamma_g", "gamma_d"]
    X = np.column_stack(cols)
    keep = np.abs(X).sum(axis=0) > 0
    return X[:, keep], [n for n, k in zip(names, keep) if k]


def fit(r, y=None, **kw):
    X, names = design(r, **kw)
    y = r.y.to_numpy() if y is None else y
    beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
    out = dict(zip(names, map(float, beta)))
    out["_rank_deficient"] = bool(rank < X.shape[1])
    out["_groups_present"] = sum(n.startswith("a_") for n in names)
    return out


def boot_index(cr, block, n, seed):
    """Calendar moving blocks of `block` CR (gaps included), N and S together, truncated to the calendar length."""
    rng = np.random.default_rng(seed)
    lo, hi = int(cr.min()), int(cr.max())
    span = hi - lo + 1
    starts = np.arange(lo, hi - block + 2)
    by_cr = {c: np.flatnonzero(cr == c) for c in range(lo, hi + 1)}
    out = []
    for _ in range(n):
        crs = []
        while len(crs) < span:
            s = int(rng.choice(starts))
            crs.extend(range(s, s + block))
        out.append(np.concatenate([by_cr[c] for c in crs[:span]]))
    return out


def reading_phase(ci):
    """Descriptive label of a block-bootstrap interval (not calibrated: no verdict)."""
    if ci[0] is None:
        return "n.d."
    return ("intervallo descrittivo interamente negativo" if ci[1] < 0 else
            "intervallo descrittivo interamente positivo" if ci[0] > 0 else "intervallo descrittivo con lo zero")


def reading_phases(rg, rd):
    """Descriptive joint label (no verdict on prediction 3: the intervals are not calibrated)."""
    neg = [x.endswith("negativo") for x in (rg, rd)]
    pos = [x.endswith("positivo") for x in (rg, rd)]
    if all(neg):
        return "entrambe le fasi con intervallo negativo (nel verso della previsione 3, descrittivo)"
    if any(neg) and any(pos):
        return "fasi discordanti"
    if any(pos) and not any(neg):
        return "almeno una fase con intervallo positivo, nessuna negativa (verso opposto, descrittivo)"
    if any(neg):
        return "una sola fase con intervallo negativo, l'altra con lo zero"
    return "entrambe le fasi con lo zero"


def analyse(r, seed, block=BLOCK, n_boot=N_BOOT, y=None, **kw):
    y = r.y.to_numpy() if y is None else y
    est = fit(r, y, **kw)
    n_groups = est["_groups_present"]
    draws = {"gamma_g": [], "gamma_d": []}
    missing_group = rank_def = 0
    for idx in boot_index(r.cr.to_numpy(), block, n_boot, seed) if n_boot else []:
        b = fit(r.iloc[idx], y[idx], **kw)
        missing_group += b["_groups_present"] < n_groups
        rank_def += b["_rank_deficient"]
        for k in draws:
            draws[k].append(b.get(k, np.nan))
    ci = {k: [float(v) for v in np.nanpercentile(d, [2.5, 97.5])] if d else [None, None] for k, d in draws.items()}
    rate = np.abs(r.Tdot.to_numpy())
    iqr = {}
    for p, sel in (("g", r.Tdot.to_numpy() > 0), ("d", r.Tdot.to_numpy() < 0)):
        q25, q75 = np.percentile(rate[sel], [25, 75])
        iqr[p] = float(q75 - q25)
    eff = {p: est[f"gamma_{p}"] * iqr[p] for p in "gd"}
    eff_ci = {p: [v * iqr[p] for v in ci[f"gamma_{p}"]] if ci[f"gamma_{p}"][0] is not None else [None, None]
              for p in "gd"}
    rg, rd = reading_phase(ci["gamma_g"]), reading_phase(ci["gamma_d"])
    support = {f"{c}{h}": [float(r["T"][(r.cycle == c) & (r.hemisphere == h)].min()),
                           float(r["T"][(r.cycle == c) & (r.hemisphere == h)].max())]
               for c, h in GROUPS if ((r.cycle == c) & (r.hemisphere == h)).any()}
    return dict(n=len(r), n_growth=int((r.Tdot > 0).sum()), n_decline=int((r.Tdot < 0).sum()), ybar=float(np.mean(y)),
                iqr_rate_growth=iqr["g"], iqr_rate_decline=iqr["d"],
                coefficients={k: v for k, v in est.items() if not k.startswith("_")},
                gamma_g=est["gamma_g"], gamma_g_ci=ci["gamma_g"], gamma_d=est["gamma_d"], gamma_d_ci=ci["gamma_d"],
                effect_iqr_g=eff["g"], effect_iqr_g_ci=eff_ci["g"], effect_iqr_d=eff["d"], effect_iqr_d_ci=eff_ci["d"],
                seed=seed if n_boot else None, block=block, n_boot_missing_group=int(missing_group),
                n_boot_rank_deficient=int(rank_def), T_support_by_group=support,
                reading_growth=rg, reading_decline=rd, reading_phases=reading_phases(rg, rd))


def bins(r):
    t = r["T"].to_numpy()
    edges = np.percentile(t, [100 / 3, 200 / 3])
    terc = np.digitize(t, edges)
    rows = []
    for k in range(3):
        for p, sel in (("crescita", r.Tdot > 0), ("declino", r.Tdot < 0)):
            g = r[(terc == k) & sel.to_numpy()]
            if g.empty:
                continue
            q = np.percentile(np.abs(r.Tdot[sel]), 75)
            fast = np.abs(g.Tdot) >= q
            rows.append(dict(T_tercile=k + 1, phase=p, n_fast=int(fast.sum()), n_rest=int((~fast).sum()),
                             n_cr_fast=int(g.cr[fast].nunique()), n_cr_rest=int(g.cr[~fast].nunique()),
                             mean_y_fast=float(g.y[fast].mean()) if fast.any() else None,
                             mean_y_rest=float(g.y[~fast].mean()) if (~fast).any() else None))
    return pd.DataFrame(rows)


def support(r):
    """Support at fixed T: for each phase x cycle x hemisphere, T range, regions and distinct CR in the low (<= q25) and
    high (>= q75) quartiles of |Tdot| of the phase (quartiles computed on the whole phase)."""
    rows = []
    for p, sel in (("crescita", r.Tdot > 0), ("declino", r.Tdot < 0)):
        rate = np.abs(r.Tdot[sel])
        q25, q75 = np.percentile(rate, [25, 75])
        for c, h in GROUPS:
            g = r[sel & (r.cycle == c) & (r.hemisphere == h)]
            for name, m in (("basso", np.abs(g.Tdot) <= q25), ("alto", np.abs(g.Tdot) >= q75)):
                gg = g[m]
                rows.append(dict(phase=p, cycle=c, hemisphere=h, rate_quartile=name, n=len(gg), n_cr=int(gg.cr.nunique()),
                                 T_min=float(gg["T"].min()) if len(gg) else None,
                                 T_max=float(gg["T"].max()) if len(gg) else None))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- run

def analysis(synthetic=None):
    act, act_m = H17.activity("unmasked"), H17.activity("source_mask")
    r = regions(synthetic=synthetic, act=act)
    seeds = iter(SEED + 100 * k for k in range(100))
    table = []

    def add(variant, res):
        table.append(dict(variant=variant, **{k: (json.dumps(v) if isinstance(v, (list, dict)) else v)
                                              for k, v in res.items()}))
        return res

    prim = add("primary", analyse(r, next(seeds)))
    add("phase_intercept", analyse(r, next(seeds), phase_intercept=True))
    add("log_phi", analyse(r, next(seeds), log_phi=True))
    lo, hi = np.percentile(r.y, [1, 99])
    add("y_winsorized_1_99", analyse(r, next(seeds), y=np.clip(r.y.to_numpy(), lo, hi)))
    rf = regions(full=True, synthetic=synthetic, act=act)
    add("sources_catalogue_full", analyse(rf, next(seeds)))
    rm = regions(synthetic=synthetic, act=act_m)
    add("T_source_mask", analyse(rm, next(seeds)))
    add("primary_on_mask_rows", analyse(r[r.HARPNUM.isin(rm.HARPNUM)].reset_index(drop=True), next(seeds)))
    for L in BLOCK_SENS:
        add(f"block_{L}", analyse(r, next(seeds), block=L))
    add("linear_T", analyse(r, next(seeds), quadratic=False))
    summary = dict(counts=r.attrs["counts"], counts_full=rf.attrs["counts"], counts_mask=rm.attrs["counts"],
                   primary=prim,
                   by_cycle_phase=r.assign(phase=np.where(r.Tdot > 0, "crescita", "declino")).groupby(["cycle", "phase"])
                   .size().rename("n").reset_index().to_dict("records"),
                   note=("post hoc, descrittivo: unità = HARP (proxy della BMR); contributo non normalizzato in 1e30 Mx cm, "
                         "OLS a pesi uguali; effetto = γ·(q75 − q25) di |Ṫ| nella fase, in 1e30 Mx cm per HARP; intervalli "
                         "bootstrap a blocchi di calendario descrittivi e non calibrati (nessun verdetto sulla previsione 3); "
                         "nessuna SSN, nessuna stima di τ"))
    summary["cr_range_by_cycle"] = {str(c): [int(g.cr.min()), int(g.cr.max())] for c, g in r.groupby("cycle")}
    return pd.DataFrame(table), bins(r), summary, support(r)


def claim_run(out):
    if (out / RUN_NAME).exists():
        raise SystemExit("H8 refused: a run was already completed")
    try:
        with (out / "RUN_STARTED").open("x") as f:
            f.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("H8 refused: an interrupted attempt exists (RUN_STARTED without run receipt)") from None


def run(dry_out=None):
    if dry_out is None:
        verify_receipt()
        claim_run(OUT)
        out_dir, rng = OUT, None
    else:
        provenance()
        out_dir = Path(dry_out)
        out_dir.mkdir(parents=True, exist_ok=False)
        rng = synthetic_y()
    tab, bn, summary, sup = analysis(rng)
    if dry_out is not None:
        summary["dry_run"] = "PROVA A SECCO: contributo per BMR sintetico (t di Student, nessuna dipendenza da Ṫ)"
        for df in (tab, bn, sup):
            df["synthetic_dry_run"] = True
    tab.to_csv(out_dir / "H8_TABLE.csv", index=False)
    bn.to_csv(out_dir / "H8_BINS.csv", index=False)
    sup.to_csv(out_dir / "H8_SUPPORT.csv", index=False)
    H17.write_json(out_dir / "H8_SUMMARY.json", summary)
    if dry_out is None:
        products = ["H8_TABLE.csv", "H8_BINS.csv", "H8_SUPPORT.csv", "H8_SUMMARY.json"]
        H2.publish_exclusive(OUT / RUN_NAME, json.dumps(dict(
            freeze_receipt_sha256=sha(OUT / RECEIPT_NAME), products={p: sha(OUT / p) for p in products}), indent=2) + "\n")
    pd.set_option("display.width", 250)
    print(tab[["variant", "n", "gamma_g", "gamma_g_ci", "effect_iqr_g", "reading_growth", "gamma_d", "gamma_d_ci",
               "effect_iqr_d", "reading_decline", "reading_phases", "n_boot_missing_group"]].to_string(index=False))
    print(bn.to_string(index=False))


# ----------------------------------------------------------------------------- freeze

def inputs(protocol=PROTOCOL):
    paths = (protocol, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_h1_h7_reversal_quadrature.py"),
             Path("scripts/eq8_h2_cumulative_source.py"), H2.C_SCRIPT, H2.CATALOG, H2.COMMON, C.MASKED, H2.C_FREEZE)
    # no polar products: H8 uses only the catalogue, the common sample and the masked activity
    return {str(p): sha(p) for p in paths}


def freeze(approval, out=OUT, protocol=PROTOCOL):
    if not approval.strip() or not protocol.is_file():
        raise SystemExit("H8 freeze requires the final protocol and the written approval")
    provenance()
    receipt = dict(stage="EQ8_H8", approval=approval, seed_base=SEED, sha256=inputs(protocol))
    out.mkdir(parents=True, exist_ok=True)
    H2.publish_exclusive(out / RECEIPT_NAME, json.dumps(receipt, indent=2) + "\n")


def verify_receipt(out=OUT, protocol=PROTOCOL):
    if not (out / RECEIPT_NAME).is_file():
        raise SystemExit("H8 refused: no freeze receipt")
    r = json.loads((out / RECEIPT_NAME).read_text())
    if r.get("stage") != "EQ8_H8" or not r.get("approval", "").strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != inputs(protocol):
        raise SystemExit("H8 refused: receipt or fingerprints differ")
    provenance()


# ----------------------------------------------------------------------------- selftest

def synthetic(rng, n=2000, gamma_g=-150.0, gamma_d=0.0):
    cr = np.sort(rng.integers(2100, 2310, n))
    hemi = rng.choice(["N", "S"], n)
    cycle = np.where(cr < 2225, 24, 25)
    T = 1.5 + np.sin(2 * np.pi * (cr - 2100) / 147.0) ** 2
    Tdot = 0.004 * np.cos(2 * np.pi * (cr - 2100) / 73.5) + rng.normal(0, 0.0005, n)
    r = pd.DataFrame(dict(cr=cr, hemisphere=hemi, cycle=cycle, T=T, Tdot=Tdot, phi_mx=10 ** rng.uniform(21, 22.5, n)))
    rate = np.abs(Tdot)
    r["y"] = 0.5 + 0.2 * T + gamma_g * rate * (Tdot > 0) + gamma_d * rate * (Tdot < 0) + rng.normal(0, 0.3, n)
    return r


def selftest():
    rng = np.random.default_rng(11)
    # 1. a known gamma is recovered; reduction in growth only: growth "minore", decline undecided
    r = synthetic(rng)
    res = analyse(r, 1, n_boot=300)
    assert abs(res["gamma_g"] + 150) < 20 and abs(res["gamma_d"]) < 20, res["coefficients"]
    assert res["reading_growth"].endswith("negativo") and res["reading_decline"].endswith("con lo zero")
    assert res["reading_phases"].startswith("una sola fase") and res["n_boot_missing_group"] >= 0
    r2 = synthetic(rng, gamma_g=-150.0, gamma_d=-150.0)
    assert analyse(r2, 2, n_boot=300)["reading_phases"].startswith("entrambe le fasi con intervallo negativo")
    r3 = synthetic(rng, gamma_g=150.0, gamma_d=0.0)
    assert analyse(r3, 3, n_boot=300)["reading_phases"].startswith("almeno una fase con intervallo positivo")
    r4 = synthetic(rng, gamma_g=150.0, gamma_d=-150.0)
    assert analyse(r4, 4, n_boot=300)["reading_phases"] == "fasi discordanti"
    assert abs(res["effect_iqr_g"] - res["gamma_g"] * res["iqr_rate_growth"]) < 1e-12
    assert "delta_growth" in design(r, phase_intercept=True)[1]
    # 2. calendar blocks keep N and S of a CR together and have the calendar length
    idx = boot_index(r.cr.to_numpy(), BLOCK, 20, 4)
    for ix in idx:
        crs = r.cr.to_numpy()[ix]
        assert all((r.hemisphere.to_numpy()[ix][crs == c] == "N").sum() == (r.cr.to_numpy() == c)[r.hemisphere == "N"]
                   .sum() * (crs == c).sum() / max((r.cr.to_numpy() == c).sum(), 1) for c in np.unique(crs)[:5])
    # 3. design: groups absent are dropped; log phi adds a column
    assert len(design(r)[1]) == 4 + 2 + 2 and "beta_logphi" in design(r, log_phi=True)[1]
    assert "beta_T2" not in design(r, quadratic=False)[1]
    # 4. bins have both phases and three terciles
    b = bins(r)
    assert set(b.phase) == {"crescita", "declino"} and set(b.T_tercile) == {1, 2, 3}
    sp = support(r)
    assert len(sp) == 2 * len(GROUPS) * 2 and (sp.n_cr <= sp.n).all()
    # 5. receipts and run claims (temporary directory)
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
    assert all(SEED <= SEED + 100 * k <= 37_739_999 for k in range(100))
    print("H8 self-test passed (synthetic only)")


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
