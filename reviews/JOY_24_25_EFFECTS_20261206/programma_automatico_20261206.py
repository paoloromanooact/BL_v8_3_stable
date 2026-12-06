"""Run the frozen Joy effects after the A2 services finish, up to 09:00 CET."""

import argparse
from contextlib import contextmanager
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

BL = Path("/home/gianluca/BL_v8_3_stable")
REVIEWS = BL / "reviews"
OUTPUT = REVIEWS / "JOY_24_25_EFFECTS_20261206"
DEADLINE = datetime(2026, 12, 7, 9, tzinfo=ZoneInfo("Europe/Rome"))
UNITS = ("bl-mapbip-a2-20261206.service", "bl-mapbip-a2-recount-20261206.service")
SCENARIOS = ("q1s2_eff24", "q1s2_eff48")
BUSY = {"active", "activating", "deactivating", "reloading", "refreshing"}

sys.path.insert(0, str(BL / "scripts"))
import joy_24_25 as joy


def now():
    return datetime.now(DEADLINE.tzinfo)


def log(message):
    print(now().isoformat(timespec="seconds"), message, flush=True)


def write_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def count(directory, scenario, replicas):
    expected = joy.manifest(scenario, replicas, "sym", 399, 0)
    manifest = directory / f"MANIFEST_{scenario}.json"
    records = directory / f"REPS_{scenario}.jsonl"
    if not manifest.exists() and not records.exists():
        return {"complete": False, "n": 0, "expected": replicas}
    if json.loads(manifest.read_text()) != expected:
        raise ValueError(f"Manifest incoerente: {manifest}")
    if not records.exists():
        return {"complete": False, "n": 0, "expected": replicas}
    return joy.summarize(records, expected)


def preflight():
    receipt = json.loads((BL / "docs/PROTOCOL_JOY_24_25_FREEZE.json").read_text())
    files = {
        "docs/PROTOCOL_JOY_24_25.md": receipt["sha256"],
        "docs/SEED_REGISTRY.md": receipt["seed_registry_sha256"],
        **receipt["code_sha256"],
    }
    for name, expected in files.items():
        if hashlib.sha256((BL / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Impronta inattesa: {name}")
    manifest = joy.manifest("q1s2", 1000, "sym", 399, 0)
    for field in ("sample_keys_sha256", "sample_n"):
        if manifest[field] != receipt[field]:
            raise ValueError(f"Campione diverso dalla ricevuta: {field}")
    critical = count(REVIEWS / "JOY_24_25_NULL_CRITICAL_20261204", "q1s2", 1000)
    if not (critical["complete"] and critical["false_total"] <= 30
            and max(critical["supportato"], critical["opposto"]) <= 17
            and critical["covers"] >= 965):
        raise ValueError(f"Nullo critico non superato: {critical}")
    robustness = REVIEWS / "JOY_24_25_ROBUSTNESS_20261205"
    for scenario in ("q1s8", "q1s5"):
        if not count(robustness, scenario, 500)["complete"]:
            raise ValueError(f"Scenario di robustezza incompleto: {scenario}")
    for scenario in SCENARIOS:
        existing = count(OUTPUT, scenario, 500)
        if any(existing.get(field, 0) for field in ("duplicates", "foreign", "wrong_config")):
            raise ValueError(f"Repliche incoerenti: {scenario}: {existing}")
    log("Controlli Joy superati: ricevuta, campione, nullo critico e robustezza.")


def a2_units():
    states = {}
    for unit in UNITS:
        result = subprocess.run(
            ["systemctl", "--user", "show", "-p", "LoadState", "-p", "ActiveState", unit],
            capture_output=True, text=True, timeout=10,
        )
        fields = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
        state = fields.get("ActiveState")
        if fields.get("LoadState") not in {"loaded", "not-found"} or state not in BUSY | {"inactive", "failed"}:
            raise RuntimeError(f"Stato systemd non verificabile per {unit}: {result.stderr.strip()}")
        states[unit] = state
    return states


def a2_products():
    report = {}
    for key, path in {
        "run": REVIEWS / "SFT_MAP_BIPOLE_A2_RUN_20261206.log",
        "recount": REVIEWS / "SFT_MAP_BIPOLE_A2_RECOUNT_20261206.log",
    }.items():
        if path.exists():
            report[key] = path.read_text(errors="replace").splitlines()[-12:]
    report["meta_present"] = (BL / "results/SFT_MAP_BIPOLE_PILOT_A2/META.json").is_file()
    return report


def wait_until_deadline():
    while (seconds := (DEADLINE - now()).total_seconds()) > 0:
        time.sleep(min(seconds, 30))


def wait_for_a2():
    previous = None
    while now() < DEADLINE:
        try:
            states = a2_units()
        except (RuntimeError, subprocess.SubprocessError) as error:
            states = {"errore": str(error)}
        if states != previous:
            log(f"Stato A2: {states}")
            previous = states
        if "errore" not in states and not BUSY.intersection(states.values()):
            log(f"A2 e servizio di riconteggio terminati: {a2_products()}")
            return True
        time.sleep(min(30, max(0, (DEADLINE - now()).total_seconds())))
    return False


@contextmanager
def scenario_lock():
    with (OUTPUT / "runner.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def run_scenario(scenario):
    if (seconds := (DEADLINE - now()).total_seconds()) <= 0:
        return False
    if count(OUTPUT, scenario, 500)["complete"]:
        log(f"{scenario} già completo.")
        return True
    log(f"Avvio {scenario} con sei processi.")
    child = subprocess.Popen([sys.executable, "-u", __file__, "--scenario", scenario], start_new_session=True)
    try:
        status = child.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        log(f"Scadenza raggiunta, arresto di {scenario} e conservazione delle repliche salvate.")
        child.send_signal(signal.SIGINT)
        try:
            child.wait(timeout=8)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            child.wait()
        return False
    if status != 0:
        raise RuntimeError(f"{scenario} è uscito con stato {status}.")
    return True


def write_report(status):
    result = {"ora": now().isoformat(timespec="seconds"), "stato_coda": status, "A2": a2_products(), "Joy": {}}
    for scenario in SCENARIOS:
        try:
            result["Joy"][scenario] = count(OUTPUT, scenario, 500)
        except (OSError, ValueError, KeyError) as error:
            result["Joy"][scenario] = {"errore": str(error)}
    sft = BL.parent / "BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json"
    if sft.exists():
        meta = json.loads(sft.read_text())
        result["SFT_sviluppo"] = {key: meta.get(key) for key in ("status", "pairs_done", "pairs_missing")}
    write_json(OUTPUT / "RENDICONTO_0900.json", result)
    log(f"Rendiconto salvato: {OUTPUT / 'RENDICONTO_0900.json'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--scenario", choices=SCENARIOS)
    args = parser.parse_args()
    if args.check:
        preflight()
        return
    if args.scenario:
        result = joy.calibrate(args.scenario, 500, 6, OUTPUT, "sym", 399, 0)
        if not result["complete"]:
            raise RuntimeError(f"Riconteggio incompleto: {result}")
        write_json(OUTPUT / f"SUMMARY_{args.scenario}.json", result)
        log(f"{args.scenario}: {result}")
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with scenario_lock():
        status = "A2 in corso alla scadenza"
        try:
            preflight()
            if wait_for_a2():
                preflight()
                status = "Entrambi gli scenari Joy completati"
                for scenario in SCENARIOS:
                    if not run_scenario(scenario):
                        status = f"Scadenza raggiunta durante o prima di {scenario}"
                        break
        except Exception as error:
            status = f"Coda interrotta: {error}"
            log(status)
        log(status)
        wait_until_deadline()
        write_report(status)


if __name__ == "__main__":
    main()
