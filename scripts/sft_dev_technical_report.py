"""SFT observed evolution: technical report on the 24 development pairs, by the schema written before any map was opened
(docs/SFT_OBSERVED_DEV_REPORT_SCHEMA_20261130.md, A.1-A.5). Reads ONLY the implementation-check columns (explicit
lists below): no model error (err_*, corr_*) and no model prediction column is ever loaded.

    .venv/bin/python scripts/sft_dev_technical_report.py --dev /home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201 --out <dir>
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

MAIN_COLS = ["HARPNUM", "gap_s", "kind", "area_C", "status", "t1_pixels_outside_box", "C_cells", "C_flux_initial_out",
             "boundary_status", "boundary_worst", "boundary_worst_value", "boundary_passes", "band_flux_t0_rel", "band_flux_t1_rel",
             "unsigned_flux_outside_box_t1_rel", "weak_field_D_g", "weak_field_unsigned_rel"]
RES = ["res_D_g", "res_phi_pos", "res_phi_neg", "res_phi_net", "res_lon_pos", "res_lat_pos", "res_lon_neg", "res_lat_neg", "res_lat_mean",
       "res_sep_deg", "res_tilt_deg", "res_L2"]
CONV_COLS = ["HARPNUM", "kind", "status", "area_C", "n_evaluable", "n_not_evaluable", "worst", "worst_value", "passes", "same_as_main"] + RES
FORBIDDEN_PREFIX = ("err_", "corr_", "persistence_", "rotation_", "eta")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dev", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    assert not any(c.startswith(FORBIDDEN_PREFIX) for c in MAIN_COLS + CONV_COLS)
    meta = json.loads((a.dev / "META.json").read_text())
    if meta.get("status") != "complete" or meta.get("pairs_done") != 24 or meta.get("set") != "development":
        raise SystemExit("development run not complete")
    for name, h in meta["products_sha256"].items():
        if sha(a.dev / name) != h:
            raise SystemExit(f"{name} differs from META")
    main = pd.read_csv(a.dev / "MAIN.csv", usecols=MAIN_COLS)
    conv = pd.read_csv(a.dev / "CONVERGENCE.csv", usecols=CONV_COLS)
    timing = pd.read_csv(a.dev / "TIMING.csv")
    a.out.mkdir(parents=True, exist_ok=False)
    rep = dict(provenance=dict(dev_dir=str(a.dev), config_sha256=meta["config_sha256"], receipt_sha256=meta["receipt_sha256"],
                               sample_meta_sha256=meta["sample_meta_sha256"], products_sha256=meta["products_sha256"],
                               pairs=int(main.HARPNUM.nunique())))
    rep["status_by_kind"] = {k: g.status.value_counts().to_dict() for k, g in main.groupby("kind")}
    ok = main[main.status == "ok"]
    rep["domain"] = {k: dict(n_ok=int(len(g)), area_C_median=float(g.area_C.median()), area_C_min=float(g.area_C.min()),
                             C_flux_initial_out_max=float(g.C_flux_initial_out.max()), t1_pixels_outside_box_max=int(g.t1_pixels_outside_box.max()),
                             t1_pixels_outside_box_nonzero=int((g.t1_pixels_outside_box > 0).sum()))
                     for k, g in ok.groupby("kind")}
    rep["coverage_warning"] = {k: bool((main[main.kind == k].status != "ok").sum() > 12) for k in main.kind.unique()}
    rep["boundary"] = dict(passes=int(main.boundary_passes.fillna(False).astype(bool).sum()), evaluated=int(main.boundary_status.eq("ok").sum()),
                           worst_value_max=float(main.boundary_worst_value.max()), worst_counts=main.boundary_worst.value_counts().to_dict())
    rep["boundary_band"] = {k: dict(band_flux_t0_rel_median=float(g.band_flux_t0_rel.median()), band_flux_t1_rel_median=float(g.band_flux_t1_rel.median()),
                                    band_flux_t1_rel_max=float(g.band_flux_t1_rel.max()),
                                    unsigned_outside_t1_rel_median=float(g.unsigned_flux_outside_box_t1_rel.median()),
                                    unsigned_outside_t1_rel_max=float(g.unsigned_flux_outside_box_t1_rel.max()))
                            for k, g in ok.groupby("kind")}
    rep["convergence"] = dict(same_as_main_all=bool(conv.same_as_main.fillna(False).astype(bool).all()),
                              passes=int(conv.passes.fillna(False).astype(bool).sum()), evaluated=int(conv.status.eq("ok").sum()),
                              by_kind={k: dict(passes=int(g.passes.fillna(False).astype(bool).sum()), n=int(len(g)),
                                               worst=g.worst.value_counts().to_dict(), worst_value_median=float(g.worst_value.median()),
                                               worst_value_max=float(g.worst_value.max()), not_evaluable_total=int(g.n_not_evaluable.sum()))
                                       for k, g in conv.groupby("kind")})
    fails = conv[~conv.passes.fillna(False).astype(bool)]
    rep["convergence_failures_by_observable"] = {k: {r: int((g[r] > 1e-3).sum()) for r in RES} for k, g in fails.groupby("kind")}
    rep["weak_field"] = {k: dict(weak_field_unsigned_rel_median=float(g.weak_field_unsigned_rel.median()),
                                 weak_field_unsigned_rel_max=float(g.weak_field_unsigned_rel.max()))
                         for k, g in ok[ok.kind == "p1_source"].groupby("kind")}
    rep["resources"] = dict(cpu_hours_total=float(timing.seconds_total.sum() / 3600.0), seconds_per_pair_median=float(timing.seconds_total.median()),
                            seconds_per_pair_max=float(timing.seconds_total.max()), max_rss_gib=float(timing.max_rss_mb.max() / 1024.0),
                            estimate_cpu_hours=38.5, estimate_gib=8.0)
    (a.out / "REPORT.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    conv[CONV_COLS].to_csv(a.out / "CONVERGENCE_CHECKS.csv", index=False)
    main.to_csv(a.out / "DOMAIN_BOUNDARY_CHECKS.csv", index=False)
    print(json.dumps(rep, indent=1, default=float))


if __name__ == "__main__":
    main()
