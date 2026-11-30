"""Sequential BQ follow-up after the existing 27 November pilot."""
import csv
from datetime import datetime
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path("/home/gianluca/BL_v8_3_stable")
WEEKEND = ROOT / "reviews/BQ_WEEKEND_20261127"
PILOT = WEEKEND / "RUNS"
MANIFEST = WEEKEND / "preflight_lf"
OUT = Path(__file__).resolve().parent
PYTHON = str(ROOT / ".venv/bin/python")
LAST_START = datetime.fromisoformat("2026-11-30T06:00:00").timestamp()
# The extension queue's kill grace still ends before the user's 09:00 limit.
STOP = datetime.fromisoformat("2026-11-30T08:58:00").timestamp()
THREADS = dict(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")


def record(event, **fields):
    row = dict(time=datetime.now().isoformat(timespec="seconds"), event=event, **fields)
    with (OUT / "RESOCONTO.jsonl").open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps(row, ensure_ascii=False, allow_nan=False), flush=True)


def execute(cmd, label):
    if time.time() >= LAST_START:
        raise RuntimeError("superato il limite per nuovi avvii")
    with (OUT / (label + ".log")).open("w") as log:
        with subprocess.Popen(cmd, cwd=ROOT, env=dict(os.environ, **THREADS),
                              stdout=log, stderr=subprocess.STDOUT, start_new_session=True) as proc:
            try:
                return proc.wait(timeout=max(1, STOP - time.time()))
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
                return 124


def gate(kind):
    path = PILOT / f"GATE_{kind}.json"
    result = json.loads(path.read_text())
    if type(result.get("ready")) is not bool or result.get("kind") != kind:
        raise ValueError(f"esito del pilota malformato: {path.name}")
    return result


def route(gates, l2):
    admitted = [k for k, v in gates.items() if v["ready"]]
    if admitted:
        return "extension", admitted
    # The diagnostic requires completed, traceable runs with sound training
    # and an actual precision failure at the cap in at least one model.
    if len(l2) == 2 and all(row["usable"] for row in l2) and any(row["precision_failure"] for row in l2):
        return "diagnostic", []
    return "stop", []


def check_pilot(kind, model):
    directory = PILOT / f"b8_G1_r0_{kind}_{model}_none"
    proc = subprocess.run([PYTHON, str(MANIFEST / "check_run.py"), str(directory)], cwd=ROOT,
                          env=dict(os.environ, **THREADS), capture_output=True, text=True, timeout=60)
    if proc.returncode:
        raise ValueError(f"riconteggio {kind}/{model}: {proc.stderr or proc.stdout}")
    check = json.loads(proc.stdout)
    meta = json.loads((directory / "META.json").read_text())
    if meta["status"] != "completed" or meta.get("sources_unchanged") is not True:
        raise ValueError(f"pilota {kind}/{model} incompleto o sorgenti cambiati")
    for name, expected in meta["sources_sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"versione del sorgente cambiata: {name}")
    n = check["draws"]
    fit_ok = check["psi_coordinates_total"] > 0 and check["psi_coordinates_pass"] == check["psi_coordinates_total"]
    precision_failure = (n == 200 and check["driver_status"] == "score_not_established"
                         and (check["weight_ess"] < 100
                              or (check["mcse"] is not None and check["mcse"] > 0.1)))
    record("pilot", kind=kind, model=model, draws=n, fit_ok=fit_ok, weight_ess=check["weight_ess"],
           mcse=check["mcse"], smc_seconds=meta.get("smc_seconds"), fit_seconds=meta.get("fit_seconds"))
    return dict(model=model, usable=fit_ok and (n == 200 or check["driver_status"] == "ok"),
                precision_failure=precision_failure, meta=meta, path=directory)


def run_follow_up():
    if (WEEKEND / "queue_extension_stdout.log").exists():
        raise RuntimeError("lancio estensione già presente, evito duplicazioni")
    end_marker = "queue completed"
    while time.time() < LAST_START:
        if end_marker in (PILOT / "queue.log").read_text():
            break
        time.sleep(30)
    else:
        raise RuntimeError("pilota non completato entro l'ultimo avvio")
    for name, expected in json.loads((MANIFEST / "META.json").read_text())["products_sha256"].items():
        if hashlib.sha256((MANIFEST / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA del manifesto errato per {name}")
    gates = {}
    for kind in ("L2", "L3"):
        try:
            gates[kind] = gate(kind)
        except (OSError, ValueError, KeyError) as exc:
            gates[kind] = dict(ready=False, problems=[str(exc)])
        record("gate", kind=kind, **{k: gates[kind][k] for k in ("ready", "problems")})
    l2 = []
    for model in ("M0", "MQ"):
        try:
            l2.append(check_pilot("L2", model))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            record("pilot_check_error", kind="L2", model=model, reason=str(exc))
    decision, admitted = route(gates, l2)
    record("decision", action=decision, admitted=admitted)
    date = datetime.fromtimestamp
    deadline = date(STOP).strftime("%Y-%m-%dT%H:%M")
    last = date(LAST_START).strftime("%Y-%m-%dT%H:%M")
    if decision == "extension":
        command = [PYTHON, "-u", str(ROOT / "scripts/bq_weekend_queue.py"),
                   "--manifest", str(MANIFEST), "--out", str(PILOT), "--procs", "1",
                   "--hard-deadline", deadline, "--no-new-after", last,
                   "--extend", "--blocks", "5,6", "--next", "3", "--reserve", "4"]
        code = execute(command, "extension")
        record("extension_end", exit=code)
        return code
    if decision == "diagnostic":
        # Keep the same fit settings, seeds, and ψ ordering. Only the cap
        # changes. The current driver recomputes the first 200 contributions.
        costs = []
        for item in l2:
            meta = item["meta"]
            with (item["path"] / "DRAWS.csv").open() as f:
                n_evaluations = sum(int(r["n_main"]) + int(r["n_extra"]) for r in csv.DictReader(f))
            costs.append(meta["fit_seconds"] + 440 * meta["smc_seconds"] / n_evaluations)
        now = time.time()
        if now + sum(costs) + 1800 > STOP or now + costs[0] + 900 >= LAST_START:
            record("diagnostic_skipped", reason="la coppia M0/MQ non entra nel tempo residuo",
                   estimate_seconds=math.ceil(sum(costs)))
            return 0
        for item in l2:
            model = item["model"]
            a = item["meta"]["args"]
            target = OUT / f"L2_{model}_400"
            if target.exists():
                raise RuntimeError(f"output già presente: {target.name}")
            cmd = [PYTHON, "-u", str(ROOT / "scripts/bq_cv_psi_smc.py"), "--kind", "L2",
                   "--model", model, "--v", "none", "--response", "G1", "--response-rep", "0",
                   "--block-id", "8", "--out", str(target), "--checkpoints", "120,160,200,240,320,400",
                   "--budget-draws", "400", "--budget-hours", "40", "--deadline", deadline]
            for name in ("chains", "warm", "keep", "thin", "particles", "smc_reps", "repeat_every", "extra_reps"):
                cmd.extend(["--" + name.replace("_", "-"), str(a[name])])
            code = execute(cmd, f"L2_{model}_400")
            if code:
                record("diagnostic_failed", model=model, exit=code)
                return code
            with (target / "CHECKPOINTS.csv").open() as f:
                last_row = list(csv.DictReader(f))[-1]
            meta = json.loads((target / "META.json").read_text())
            record("diagnostic_check", model=model, state=meta["score_status"],
                   sources_unchanged=meta["sources_unchanged"], checkpoint=last_row)
    return 0


def main():
    with (OUT / "RUN.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (OUT / "RESOCONTO.jsonl").exists():
            raise RuntimeError("seguito automatico già avviato: consultare il resoconto")
        record("waiting_for_pilot")
        try:
            code = run_follow_up()
        except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
            record("stopped", reason=str(exc))
            return 1
        record("finished", exit=code)
        return code


if __name__ == "__main__":
    sys.exit(main())
