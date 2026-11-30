"""Night of 30 Nov -> 1 Dec (Codex/user, 30 Nov): L2 block 3 with 500 particles ONLY if both block-8 verification runs
at 500 particles (M0, MQ) pass the recount and the thresholds; then block 4 ONLY if, with the costs measured on block
3, it can be completed (worst case: cap 400 draws + 10 % controls, fit included) before 09:00. Never before 18:00.
Day/night rule (user, 30 Nov): every run starts only if its worst case ends before 09:00 (costs measured on the
block-8 runs at 500 particles and on the block-3 runs already done).
One SMC run at a time; every run recounted against the LF manifest; decisions use validity, precision and time only,
never which model scores better. Report: REPORT_NIGHT.jsonl.
Waits on the "p500 queue completed" line of queue.log, never on pgrep.
"""
import csv
import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

ROOT = Path("/home/gianluca/BL_v8_3_stable")
Q = ROOT / "reviews/QUEUE_20261130"
P500 = ROOT / "reviews/BQ_L2_P500_B8_20261130"
OUT = ROOT / "reviews/BQ_BLOCKS_L2_P500_20261130"
MAN = ROOT / "reviews/BQ_WEEKEND_20261127/preflight_lf"
PY = str(ROOT / ".venv/bin/python")
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
NOT_BEFORE = datetime.fromisoformat("2026-11-30T18:00").timestamp()
END = datetime.fromisoformat("2026-12-01T09:00").timestamp()
COMMON = ["--kind", "L2", "--v", "none", "--response-rep", "0", "--chains", "4", "--warm", "300", "--keep", "1500", "--thin", "6",
          "--particles", "500", "--smc-reps", "1", "--repeat-every", "10", "--extra-reps", "1", "--checkpoints", "240,320,400",
          "--budget-draws", "400", "--budget-hours", "12", "--stop-when-established", "240", "--deadline", "2026-12-01T09:00",
          "--deadline-margin-min", "10"]


def report(event, **kw):
    with (OUT / "REPORT_NIGHT.jsonl").open("a") as f:
        f.write(json.dumps(dict(time=datetime.now().isoformat(timespec="seconds"), event=event, **kw)) + "\n")


def check(d):
    r = subprocess.run([PY, str(ROOT / "scripts/bq_cv_check_run.py"), str(d), "--manifest", str(MAN)], cwd=ROOT, env=ENV, capture_output=True, text=True)
    try:
        c = json.loads(r.stdout)
    except ValueError:
        c = dict(error=(r.stdout + r.stderr)[-300:])
    return r.returncode == 0 and bool(c.get("established")), c


def run_cost_hours(block):
    """Worst case of ONE run of `block` (cap 400 + 10 % controls, fit included) from every completed 500-particle run
    so far (block-8 verification and this night's runs)."""
    sec = ev = 0.0
    fits = []
    for d in list(P500.glob("b8_*_none")) + list(OUT.glob("b*_none")):
        m = d / "META.json"
        if not (d.is_dir() and m.exists()):
            continue
        meta = json.loads(m.read_text())
        if meta.get("status") != "completed":
            continue
        rows = list(csv.DictReader((d / "DRAWS.csv").open()))
        sec += float(meta["smc_seconds"])
        ev += sum(int(r["n_main"]) + int(r["n_extra"]) for r in rows) * int(meta["records"])
        fits.append(float(meta["fit_seconds"]))
    n_ver = {int(r["block_id"]): int(r["n_verify"]) for r in csv.DictReader((MAN / "JOBS.csv").open())}[block]
    return (1.1 * 400 * (sec / ev) * n_ver + max(fits)) / 3600


def run(block, gen, model):
    need, left = run_cost_hours(block), (END - time.time()) / 3600
    if need > left:
        report("skip_time", run=f"b{block}_{gen}_r0_L2_{model}_none", worst_case_hours=round(need, 2), hours_left=round(left, 2))
        return False
    d = OUT / f"b{block}_{gen}_r0_L2_{model}_none"
    t0 = time.time()
    with (OUT / f"{d.name}.log").open("w") as log:
        code = subprocess.run([PY, "-u", str(ROOT / "scripts/bq_cv_psi_smc.py"), "--block-id", str(block), "--response", gen, "--model", model,
                               "--out", str(d)] + COMMON, cwd=ROOT, env=ENV, stdout=log, stderr=subprocess.STDOUT).returncode
    passed, c = check(d)
    report("run", run=d.name, exit=code, hours=round((time.time() - t0) / 3600, 3), passes=passed,
           **{k: c.get(k) for k in ("draws", "weight_ess", "mcse", "training_pass", "training_total", "error")})
    return passed


def block_cost_hours(block):
    """Worst case for a whole block from the block-3 runs: seconds per SMC evaluation per verification record and fit
    seconds, cap 400 draws + 10 % controls, four runs."""
    sec = ev = 0.0
    fits = []
    for d in OUT.glob("b3_*_none"):
        m = json.loads((d / "META.json").read_text())
        if m.get("status") != "completed":
            continue
        rows = list(csv.DictReader((d / "DRAWS.csv").open()))
        sec += float(m["smc_seconds"])
        ev += sum(int(r["n_main"]) + int(r["n_extra"]) for r in rows) * int(m["records"])
        fits.append(float(m["fit_seconds"]))
    n_ver = {int(r["block_id"]): int(r["n_verify"]) for r in csv.DictReader((MAN / "JOBS.csv").open())}[block]
    return 4 * (1.1 * 400 * (sec / ev) * n_ver + max(fits)) / 3600


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report("waiting")
    while "p500 queue completed" not in (Q / "queue.log").read_text():
        time.sleep(30)
    gate = {m: check(P500 / f"b8_G1_r0_L2_{m}_none") for m in ("M0", "MQ")}
    report("gate_p500", **{m: dict(passes=v[0], draws=v[1].get("draws"), weight_ess=v[1].get("weight_ess"), mcse=v[1].get("mcse"),
                                   error=v[1].get("error")) for m, v in gate.items()})
    if not all(v[0] for v in gate.values()):
        report("stop", reason="block-8 verification at 500 particles not passed by both models")
        return
    while time.time() < NOT_BEFORE:
        time.sleep(60)
    res3 = [run(3, g, m) for g in ("G0", "G1") for m in ("M0", "MQ")]
    report("block_end", block=3, all_pass=all(res3))
    done3 = [d for d in OUT.glob("b3_*_none") if (d / "META.json").exists() and json.loads((d / "META.json").read_text()).get("status") == "completed"]
    if not done3:
        report("block4_decision", admitted=False, reason="no completed block-3 run: no measured cost for block 4")
        report("finished")
        return
    need = block_cost_hours(4)
    left = (END - time.time()) / 3600
    report("block4_decision", worst_case_hours=round(need, 2), hours_left=round(left, 2), admitted=need <= left)
    if need <= left:
        res4 = [run(4, g, m) for g in ("G0", "G1") for m in ("M0", "MQ")]
        report("block_end", block=4, all_pass=all(res4))
    report("finished")


if __name__ == "__main__":
    main()
