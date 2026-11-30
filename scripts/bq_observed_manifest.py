"""BQ-HMI observed fit: manifest of the inputs (draft rev. 5.1, §1, §6quater), prepared BEFORE the freeze.

The observed response is NOT read here: the design comes from sharpbl.bq_design.design_frame, which reads only the
selection and design columns of the catalogue (no response column, not even in memory); the response is fixed by the
hashes of its sources (P1 catalogue, SILSO file) and of the code that computes it (run_p2: gamma = sign(lat) *
degrees(arcsin(clip(sintilt, -1, 1))), §1). The record key is (HARPNUM, T_REC).

Writes:
- INPUTS.csv: data files with SHA-256 (P1 catalogue, hemispheric SILSO);
- CODE.csv: code files with SHA-256 (design, response, model, CV driver, recount, gate, full-sample fit);
- RECORDS.csv: the design order (HARPNUM, T_REC, CR, hemisphere, cycle, family_id, cycle-hemisphere cell); META keeps
  the SHA of the ordered keys HARPNUM|T_REC;
- COUNTS.json: the §1 counts recomputed (records, CR calendar, CR/hemisphere cells with records and singleton cells,
  families: all, singleton, replicated and records in replicated families), compared with the expected ones;
- JOBS_OBSERVED.csv: the funded main design (L2, no v, buffer 11, M0 and MQ, ten blocks) and the v HN20 sensitivity,
  with masks (hashes of the LF manifest), counts and the seeds of §6quater.3 (SMC 36_414_000 + 3000 b with stride
  1000; chains 36_444_000 + 100 variant + 10 b with stride 1), plus the full-sample fits (36_445_000 + 10 variant);
- META.json: SHA of every product.

    .venv/bin/python scripts/bq_observed_manifest.py --masks reviews/BQ_WEEKEND_20261127/preflight_lf --out <dir>
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))

# Computational configuration of the observed jobs (Codex, 30 Nov): every value is part of the authorized row and checked
# by the driver before the response is read. PREPARATORY until fixed by the pending tests (500/1000 particles on block 8;
# warm-up 300/1000); the manifest is regenerated when they are fixed.
CONFIG_CV = dict(chains=4, warm=300, keep=1500, thin=6, particles=500, smc_reps=1, repeat_every=10, extra_reps=1,
                 checkpoints="240,320,400", budget_draws=400, stop_when_established=240)
CONFIG_FULL = dict(chains=4, warm=300, keep=3000, thin=6)
BETA_SD_STAGE1 = (10.0, 2.5, 5.0, 20.0, 40.0)                  # main prior first, then the stage-1 prior sensitivity      # fixed 30 Nov: q of MQ fails at 1500 (R-hat 1.011), passes at 3000
CONFIG_STATUS = ("for the freeze of 30 Nov: stage-1 fits fixed (BIC L1: 20 starts from 36_468_000; L2 full sample warm 300, keep 3000, "
                 "thin 6, prior SD of beta 10 and sensitivities); CV particles by the outcome-independent rule of §00 point 6")
EXPECTED = dict(records=2485, cr_calendar=221, cells_with_records=394, singleton_cells=42, families=2149, families_singleton=1862,
                families_replicated=287, records_in_replicated=623)
CODE = ("python/sharpbl/bq_design.py", "python/sharpbl/bq_observed.py", "python/sharpbl/p2f_pilot.py", "python/sharpbl/run_p2.py", "python/sharpbl/bq_core.py", "python/sharpbl/bq_robust.py",
        "python/sharpbl/bq_cv.py", "python/sharpbl/bq_smc.py", "python/sharpbl/bq_diag.py", "scripts/bq_woodbury_benchmark.py",
        "scripts/bq_smc_stability.py", "scripts/bq_cv_psi_smc.py", "scripts/bq_cv_check_run.py", "scripts/bq_cv_gate.py",
        "scripts/bq_full_posterior.py", "scripts/bq_observed_manifest.py", "scripts/bq_design_check.py", "scripts/bq_bic_l1.py",
        "scripts/bq_l1_profile.py", "python/sharpbl/bq_ppc.py", "scripts/bq_stage1_generators.py", "scripts/bq_identifiability_pilot.py")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--masks", required=True, help="LF manifest of the synthetic jobs (JOBS.csv): same design masks")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    from sharpbl import bq_design, run_p2
    inputs = [ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", Path(run_p2.SILSO)]
    pd.DataFrame([dict(path=str(p.resolve().relative_to(ROOT.resolve())) if str(p.resolve()).startswith(str(ROOT.resolve())) else str(p),
                       sha256=sha(p)) for p in inputs]).to_csv(out / "INPUTS.csv", index=False, lineterminator="\n")
    pd.DataFrame([dict(path=c, sha256=sha(ROOT / c)) for c in CODE]).to_csv(out / "CODE.csv", index=False, lineterminator="\n")
    d = bq_design.design_frame()                      # selection and design columns only (bq_design.USECOLS)
    assert not set(d.columns) & set(bq_design.FORBIDDEN) and "gamma" not in d.columns
    cell = np.where(d.cyc.to_numpy() == 25, 2, 0) + (d.hemisphere.to_numpy() == "S")
    rec = pd.DataFrame(dict(HARPNUM=d.HARPNUM, T_REC=d.T_REC, CR=d.CR, hemisphere=d.hemisphere, cycle=d.cyc, family_id=d.family_id, cell=cell))
    rec.to_csv(out / "RECORDS.csv", index=False, lineterminator="\n")
    fs = d.groupby("family_id").size()
    cells = d.groupby(["CR", "hemisphere"]).size()
    counts = dict(records=int(len(d)), cr_calendar=int(d.CR.max() - d.CR.min() + 1), cells_with_records=int(len(cells)),
                  singleton_cells=int((cells == 1).sum()), families=int(len(fs)), families_singleton=int((fs == 1).sum()),
                  families_replicated=int((fs >= 2).sum()), records_in_replicated=int(fs[fs >= 2].sum()))
    counts_ok = {k: counts[k] == v for k, v in EXPECTED.items()}
    (out / "COUNTS.json").write_text(json.dumps(dict(counts=counts, expected=EXPECTED, equal=counts_ok), indent=2) + "\n")
    jobs = [r for r in csv.DictReader((Path(a.masks) / "JOBS.csv").open()) if r["likelihood"] == "L2" and r["generator"] == "G0"]
    rows = []
    for variant, v in ((0, "none"), (1, "hn20")):
        for r in jobs:
            b = int(r["block_id"])
            rows.append(dict(kind="cv", variant=variant, block_id=b, likelihood="L2", model=r["model"], v=v, buffer_cr=11,
                             n_train=int(r["n_train"]), n_verify=int(r["n_verify"]), mask_sha256=r["mask_sha256"], response="observed",
                             seed_smc=36_414_000 + 3000 * b, smc_stride=1000, seed_chain=36_444_000 + 100 * variant + 10 * b, chain_stride=1,
                             **CONFIG_CV))
    # stage 1 (draft §00): main M0/MQ and v HN20 with the main prior of beta (SD 10), and the prior sensitivity of MQ
    # (SD 2.5/5/20/40) on the chain seeds of the main fit (common random numbers across priors, declared); the prior SD is
    # part of the authorized row, checked before the response is read
    for variant, v in ((0, "none"), (1, "hn20")):
        for model in ("M0", "MQ"):
            for bsd in ((10.0,) if model == "M0" or variant == 1 else BETA_SD_STAGE1):
                rows.append(dict(kind="full_sample", variant=variant, block_id="", likelihood="L2", model=model, v=v, buffer_cr="",
                                 n_train=int(len(d)), n_verify=0, mask_sha256="", response="observed", seed_smc="", smc_stride="",
                                 seed_chain=36_445_000 + 10 * variant, chain_stride=1, **{**{k: "" for k in CONFIG_CV}, **CONFIG_FULL},
                                 beta_sd=bsd))
    # the BIC L1 comparison (§00 point 1): one job for both models, 20 starts from default_rng(36_468_000)
    rows.append(dict(kind="bic_l1", variant=0, block_id="", likelihood="L1", model="M0+MQ", v="none", buffer_cr="", n_train=int(len(d)),
                     n_verify=0, mask_sha256="", response="observed", seed_smc="", smc_stride="", seed_chain=36_468_000, chain_stride=20,
                     **{k: "" for k in CONFIG_CV}, beta_sd=""))
    J = pd.DataFrame(rows)
    J.to_csv(out / "JOBS_OBSERVED.csv", index=False, lineterminator="\n")
    prods = ("INPUTS.csv", "CODE.csv", "RECORDS.csv", "COUNTS.json", "JOBS_OBSERVED.csv")
    meta = dict(response_read=False, config_status=CONFIG_STATUS, config_cv=CONFIG_CV, config_full=CONFIG_FULL, catalogue_columns_read=bq_design.USECOLS, keys_sha256=bq_design.keys_sha256(d),
                record_ids_sha256=hashlib.sha256(np.asarray(d.HARPNUM.to_numpy(), dtype="<i8").tobytes()).hexdigest(),
                masks_manifest_sha256={f: sha(Path(a.masks) / f) for f in ("JOBS.csv", "MASKS_BY_HARP.csv", "META.json")},
                products_sha256={f: sha(out / f) for f in prods}, counts_equal_expected=all(counts_ok.values()),
                note="prepared before the BQ-HMI freeze; the observed response is fixed by the input and code hashes, not read")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(dict(counts=counts, all_equal=all(counts_ok.values()), jobs=len(J))))
    return 0 if all(counts_ok.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
