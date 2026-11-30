"""BQ L2 comparison by block (Codex, 30 Nov 2026): synthetic responses G0 and G1, models M0 and MQ, cap 400 psi draws
with checkpoints 240, 320, 400 and early stop at the first established checkpoint >= 240; one SMC run at a time.
Block 5 first; block 6 only if the four runs of block 5 pass every check (training diagnostics, driver status ok,
weights ESS >= 100, MCSE <= 0.1, recount by the manifest's check_run.py). The rule never looks at which model scores
better. Every run is recounted right after it ends; the report is REPORT.jsonl.

    OMP_NUM_THREADS=1 setsid nohup .venv/bin/python -u reviews/BQ_BLOCKS_L2_20261130/run_blocks.py &
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = Path(__file__).resolve().parent
MANIFEST = ROOT / "reviews/BQ_WEEKEND_20261127/preflight_lf"
PY = str(ROOT / ".venv/bin/python")
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
COMMON = ["--kind", "L2", "--v", "none", "--response-rep", "0", "--chains", "4", "--warm", "300", "--keep", "1500", "--thin", "6",
          "--particles", "1000", "--smc-reps", "1", "--repeat-every", "10", "--extra-reps", "1", "--checkpoints", "240,320,400",
          "--budget-draws", "400", "--budget-hours", "40", "--stop-when-established", "240"]
BLOCKS = (5, 6)


def report(event, **kw):
    row = dict(time=datetime.now().isoformat(timespec="seconds"), event=event, **kw)
    with (OUT / "REPORT.jsonl").open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def run(block, gen, model):
    name = f"b{block}_{gen}_r0_L2_{model}_none"
    d = OUT / name
    if d.exists():
        report("skip_exists", run=name)
    else:
        t0 = time.time()
        with (OUT / f"{name}.log").open("w") as log:
            code = subprocess.run([PY, "-u", str(ROOT / "scripts/bq_cv_psi_smc.py"), "--block-id", str(block), "--response", gen,
                                   "--model", model, "--out", str(d)] + COMMON, cwd=ROOT, env=ENV, stdout=log, stderr=subprocess.STDOUT).returncode
        report("run_end", run=name, exit=code, hours=round((time.time() - t0) / 3600, 3))
    chk = subprocess.run([PY, str(MANIFEST / "check_run.py"), str(d)], cwd=ROOT, env=ENV, capture_output=True, text=True)
    ok = False
    info = dict(check_exit=chk.returncode, check=(chk.stdout or chk.stderr).strip()[:600])
    if chk.returncode == 0:
        c = json.loads(chk.stdout)
        ok = (c.get("driver_status") == "ok" and c.get("psi_coordinates_pass") == c.get("psi_coordinates_total") and c.get("weight_ess", 0) >= 100
              and c.get("mcse") is not None and c["mcse"] <= 0.1)
        info.update(draws=c.get("draws"), weight_ess=c.get("weight_ess"), mcse=c.get("mcse"), training=f"{c.get('psi_coordinates_pass')}/{c.get('psi_coordinates_total')}")
    report("run_check", run=name, passes=ok, **info)
    return ok


def main():
    report("start", head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip())
    for block in BLOCKS:
        results = [run(block, g, m) for g in ("G0", "G1") for m in ("M0", "MQ")]
        report("block_end", block=block, all_pass=all(results))
        if not all(results):
            report("stop", reason=f"block {block}: not every run passed the checks")
            break
    report("finished")


if __name__ == "__main__":
    main()
