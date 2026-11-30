"""Selftest of the rev. 5.1 changes (tests 11-12, --buffer, added on 30 Nov afternoon) (§6quater.6): driver bq_cv_psi_smc.py, recount bq_cv_check_run.py, gate
bq_cv_gate.py. Synthetic design only (small, seconds per run); no observed data.

 1. establishes(): 236 draws with ESS >= 100 and MCSE <= 0.1 -> not established (off the grid); 240 -> established.
 2. Run stopped at 236 draws (budget of draws off the grid 240): ESS >= 100 and MCSE <= 0.1 there, yet diagnostic only.
 3. Same run with the checkpoint 240 completed within the cap: established; recount agrees.
 4. Hour cap on the whole run: a cap shorter than the fit stops the fit (deadline_in_fit, stop_reason budget_hours).
 5. Seeds as parameters (chain base + stride, SMC base + stride * r + i), refusal when the stride is too small.
 6. L3: the tail ratio T/S of every SMC estimate saved in DRAWS.csv and its maximum in META.
 7. META hashes of the mask and of the response equal to a recomputation from the same setup.
 8. Recount refuses: an off-grid prefix declared ok; a contribution that includes a control replicate.
 9. Manifest checks on a synthetic manifest: pass; a flipped mask entry and a changed record ID refused.
10. Gate over 10 synthetic blocks, M0 and MQ: full; one model missing in one block -> partial (9), reason and records
    reported; three blocks missing -> comparison_not_established.
Seeds (docs/SEED_REGISTRY.md, selftest zone 36_458_000-36_460_999): test 5 chains 36_458_000 + c, SMC 36_459_000 +
1000 r + i.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_cv_psi_smc_selftest.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_cv_psi_smc as DV  # noqa: E402
import bq_cv_check_run as CHK  # noqa: E402
import bq_cv_gate as GATE  # noqa: E402

res = []


def ok(name, cond, info=""):
    res.append(bool(cond))
    print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:300]}", flush=True)


def drive(out, *args):
    cmd = [sys.executable, str(ROOT / "scripts/bq_cv_psi_smc.py"), "--synthetic-design", "--out", str(out), "--deadline-margin-min", "0"] + [str(x) for x in args]
    return subprocess.run(cmd, capture_output=True, text=True)


def meta(d):
    return json.loads((Path(d) / "META.json").read_text())


def main():
    td = Path(tempfile.mkdtemp(prefix="bq_cv_selftest_"))
    try:
        # 1
        ok("1. establishes(): 236 with ESS 150, MCSE 0.05 -> False (off grid); 240 -> True; 240 with MCSE 0.2 -> False",
           not DV.establishes(236, [240, 320, 400], 0.05, 150.0) and DV.establishes(240, [240, 320, 400], 0.05, 150.0)
           and not DV.establishes(240, [240, 320, 400], 0.2, 150.0))
        base = ["--kind", "L1", "--block-id", "4", "--response", "G1", "--chains", "4", "--warm", "50", "--keep", "1000", "--thin", "2",
                "--checkpoints", "240", "--budget-hours", "2"]
        # 2
        r2 = drive(td / "stop236", *base, "--budget-draws", "236")
        m2 = meta(td / "stop236")
        c2 = CHK.check(td / "stop236")
        ok("2. stop at 236 (off the grid) with ESS >= 100 and MCSE <= 0.1 there: score_not_established, prefix diagnostic only",
           r2.returncode == 0 and m2["draws_scored"] == 236 and m2["score_status"] == "score_not_established" and m2["final_prefix_on_grid"] is False
           and c2["weight_ess"] >= 100 and c2["mcse"] is not None and c2["mcse"] <= 0.1 and not c2["established"],
           f"ESS {c2['weight_ess']:.1f} MCSE {c2['mcse']} status {m2['score_status']} {r2.stderr[-200:]}")
        # 3
        r3 = drive(td / "stop240", *base, "--budget-draws", "240")
        m3 = meta(td / "stop240")
        c3 = CHK.check(td / "stop240")
        ok("3. checkpoint 240 completed within the cap: score ok, on the grid, recount established (training included)",
           r3.returncode == 0 and m3["score_status"] == "ok" and m3["final_prefix_on_grid"] is True and c3["established"]
           and m3["seconds_total"] < 2 * 3600, f"{c3}")
        # 4
        r4 = drive(td / "capfit", "--kind", "L1", "--block-id", "4", "--chains", "4", "--warm", "50", "--keep", "3000", "--thin", "2",
                   "--checkpoints", "240", "--budget-draws", "240", "--budget-hours", "0.0006")
        m4 = meta(td / "capfit")
        ok("4. hour cap on the whole run shorter than the fit: deadline_in_fit with stop_reason budget_hours, no SMC",
           r4.returncode == 4 and m4["status"] == "deadline_in_fit" and m4["stop_reason"] == "budget_hours" and m4["chains_done"] < 4
           and not (td / "capfit/DRAWS.csv").exists(), f"rc {r4.returncode} chains_done {m4.get('chains_done')} {m4.get('fit_seconds_per_chain')}")
        # 5
        s5 = ["--kind", "L2", "--block-id", "4", "--chains", "2", "--warm", "10", "--keep", "40", "--thin", "4", "--checkpoints", "10,20",
              "--budget-draws", "20", "--particles", "100", "--repeat-every", "5", "--extra-reps", "1", "--seed-chain", "36458000",
              "--chain-stride", "1", "--seed-smc", "36459000", "--smc-stride", "1000"]
        r5 = drive(td / "seeds", *s5)
        d5 = pd.read_csv(td / "seeds/DRAWS.csv")
        exp_ok = all(row.chain_seed == 36_458_000 + row.chain and json.loads(row.smc_seeds) == [36_459_000 + 1000 * k + row.draw for k in
                                                                                               range(row.n_main + row.n_extra)] for row in d5.itertuples())
        r5b = drive(td / "seeds_bad", *[x if x != "1000" else "10" for x in s5])
        ok("5. seeds as parameters: chain 36_458_000 + c, SMC 36_459_000 + 1000 r + i (controls at r = 1); stride smaller than the saved "
           "draws refused", r5.returncode == 0 and exp_ok and (d5.n_extra > 0).any() and r5b.returncode != 0 and "refused" in (r5b.stderr + r5b.stdout),
           f"{r5.stderr[-200:]} | {r5b.stderr[-120:]}")
        # 6
        r6 = drive(td / "l3", "--kind", "L3", "--block-id", "4", "--chains", "2", "--warm", "10", "--keep", "20", "--thin", "2",
                   "--checkpoints", "10,20", "--budget-draws", "20", "--particles", "100", "--repeat-every", "5", "--extra-reps", "1")
        d6, m6 = pd.read_csv(td / "l3/DRAWS.csv"), meta(td / "l3")
        tails = [t for v in d6.max_tail_ratio for t in json.loads(v)]
        ok("6. L3: T/S of every SMC estimate in DRAWS.csv (main and control), maximum in META",
           r6.returncode == 0 and len(tails) == int((d6.n_main + d6.n_extra).sum()) and all(math.isfinite(t) for t in tails)
           and m6["max_tail_ratio"] is not None and abs(m6["max_tail_ratio"] - max(tails)) < 1e-15, f"max {m6.get('max_tail_ratio')}")
        # 7
        d, blk, tr, ve, y = DV.setup(argparse.Namespace(synthetic_design=True, model="MQ", v="none", block_id=4, size=0, response="G1",
                                                        response_rep=0, kind="L1"))
        ok("7. META hashes of mask, response and record IDs equal to a recomputation from the same setup",
           m3["mask_sha256"] == hashlib.sha256(np.column_stack((tr, ve)).astype("uint8").tobytes()).hexdigest()
           and m3["response_sha256"] == hashlib.sha256(np.asarray(y, dtype="<f8").tobytes()).hexdigest()
           and m3["record_ids_sha256"] == hashlib.sha256(np.arange(d.n, dtype="<i8").tobytes()).hexdigest())
        # 8
        bad = td / "bad_ok"
        shutil.copytree(td / "stop236", bad)
        mb = meta(bad)
        mb["score_status"] = "ok"
        (bad / "META.json").write_text(json.dumps(mb))
        bad2 = td / "bad_control"
        shutil.copytree(td / "seeds", bad2)
        rows = list(csv.DictReader((bad2 / "DRAWS.csv").open()))
        j = next(k for k, r in enumerate(rows) if int(r["n_extra"]) > 0)
        rows[j]["log_density"] = repr(CHK.lme(json.loads(rows[j]["log_density_all"])))
        with (bad2 / "DRAWS.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        refused = []
        for dd in (bad, bad2):
            try:
                CHK.check(dd)
                refused.append(False)
            except CHK.CheckError as exc:
                refused.append(str(exc))
        ok("8. recount refuses an off-grid prefix declared ok and a contribution that includes a control replicate", all(refused), str(refused))
        # 9
        man = td / "manifest"
        man.mkdir()
        job = dict(block_order=1, stage="test", block_id=4, calendar_index_min=blk[0], calendar_index_max=blk[1], buffer_cr=2,
                   n_train=int(tr.sum()), n_verify=int(ve.sum()), generator="G1", response_rep=0, response_seed=m3["response_seed"],
                   likelihood="L1", model="MQ", v="none", mask_sha256=m3["mask_sha256"], response_sha256=m3["response_sha256"])
        pd.DataFrame([job]).to_csv(man / "JOBS.csv", index=False, lineterminator="\n")
        masks = pd.DataFrame(dict(block_id=4, HARPNUM=np.arange(d.n), CR=d.t, training=tr.astype(int), verification=ve.astype(int)))
        masks.to_csv(man / "MASKS_BY_HARP.csv", index=False, lineterminator="\n")
        c9 = CHK.check(td / "stop240", man)
        m_flip = masks.copy()
        k = int(np.flatnonzero(m_flip.training)[0])
        m_flip.loc[k, "training"] = 0
        m_flip.loc[k, "verification"] = 1
        man2 = td / "manifest_flip"
        shutil.copytree(man, man2)
        m_flip.to_csv(man2 / "MASKS_BY_HARP.csv", index=False, lineterminator="\n")
        m_ids = masks.copy()
        m_ids.loc[0, "HARPNUM"] = 999_999
        man3 = td / "manifest_ids"
        shutil.copytree(man, man3)
        m_ids.to_csv(man3 / "MASKS_BY_HARP.csv", index=False, lineterminator="\n")
        ref9 = []
        for mm in (man2, man3):
            try:
                CHK.check(td / "stop240", mm)
                ref9.append(False)
            except CHK.CheckError as exc:
                ref9.append(str(exc))
        ok("9. manifest: run matches (counts, seeds, mask, response, record IDs); a flipped mask entry and a changed record ID refused",
           c9["established"] and c9["job"]["block_id"] == "4" and all(ref9), str(ref9))
        # 11 (--buffer, 30 Nov): HMI design, synthetic response, design only (no SMC): buffer 22 against the manifest
        sens = ROOT / "reviews/BQ_SENSITIVITY_MANIFESTS_20261130"
        if (sens / "JOBS_BUFFER22.csv").exists():
            j22 = pd.read_csv(sens / "JOBS_BUFFER22.csv")
            sup = pd.read_csv(sens / "BUFFER22_SUPPORT.csv").set_index("block")
            okb = []
            for b in (5, 8):
                ns = dict(synthetic_design=False, model="MQ", v="none", block_id=b, size=0, response="G1", response_rep=0, kind="L2")
                _, _, t11, v11, y11 = DV.setup(argparse.Namespace(buffer=11, **ns))
                _, _, t22, v22, y22 = DV.setup(argparse.Namespace(buffer=22, **ns))
                row = j22[(j22.block_id == b) & (j22.generator == "G1") & (j22.model == "MQ")].iloc[0]
                okb.append(np.array_equal(v11, v22) and not np.any(t22 & ~t11) and int(t11.sum() - t22.sum()) == int(sup.loc[b, "lost"])
                           and hashlib.sha256(np.column_stack((t22, v22)).astype("uint8").tobytes()).hexdigest() == row.mask_sha256
                           and np.array_equal(y11, y22))
            _, _, tdef, vdef, _ = DV.setup(argparse.Namespace(synthetic_design=False, model="MQ", v="none", block_id=8, size=0, response="G1",
                                                             response_rep=0, kind="L2"))
            okb.append(int(tdef.sum()) == 1673)
            ok("11. --buffer: on the HMI design (synthetic G1, design only) buffer 22 keeps the verification IDs and the response, loses "
               "only the expected training records (BUFFER22_SUPPORT), mask hash = JOBS_BUFFER22; default 11 (block 8: 1673 training)", all(okb), str(okb))
        else:
            ok("11. --buffer: sensitivity manifest missing", False)
        job_b = pd.read_csv(man / "JOBS.csv").assign(buffer_cr=22)
        man4 = td / "manifest_buffer"
        shutil.copytree(man, man4)
        job_b.to_csv(man4 / "JOBS.csv", index=False, lineterminator="\n")
        try:
            CHK.check(td / "stop240", man4)
            refb = False
        except CHK.CheckError as exc:
            refb = "buffer" in str(exc)
        ok("12. recount refuses a run whose buffer differs from the manifest row", refb)
        # 10
        runs = td / "runs"
        runs.mkdir()
        for b in range(10):
            for model in ("M0", "MQ"):
                rr = drive(runs / f"b{b}_G1_r0_L1_{model}_none", "--kind", "L1", "--model", model, "--block-id", b, "--response", "G1",
                           "--chains", "4", "--warm", "50", "--keep", "1000", "--thin", "2", "--checkpoints", "240,320,400",
                           "--budget-draws", "400", "--stop-when-established", "240", "--budget-hours", "2")
                if rr.returncode:
                    print(rr.stderr[-300:])
        g_full = GATE.evaluate(runs, "L1", "G1", blocks=list(range(10)))
        shutil.move(str(runs / "b3_G1_r0_L1_MQ_none"), str(td / "aside_b3"))
        g_part = GATE.evaluate(runs, "L1", "G1", blocks=list(range(10)))
        for b in (5, 6):
            shutil.move(str(runs / f"b{b}_G1_r0_L1_M0_none"), str(td / f"aside_b{b}"))
        g_none = GATE.evaluate(runs, "L1", "G1", blocks=list(range(10)))
        ok("10. gate: 10 blocks full; MQ missing in block 3 -> partial (9), reason and records reported; 3 blocks missing -> "
           "comparison_not_established", g_full["status"] == "full" and g_full["n_valid"] == 10 and g_part["status"] == "partial"
           and g_part["n_valid"] == 9 and g_part["missing"][0]["block"] == 3 and g_part["missing"][0]["reasons"] == {"MQ": "run missing"}
           and g_part["missing"][0]["records"] is not None and g_none["status"] == "comparison_not_established" and g_none["n_valid"] == 7,
           f"{g_full['status']} {g_full['n_valid']} | {g_part['status']} {g_part['missing']} | {g_none['status']} {g_none['n_valid']}")
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
