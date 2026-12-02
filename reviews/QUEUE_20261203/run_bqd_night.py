"""Run the frozen BQ-D synthetic campaign in its assigned overnight window."""

from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

ROOT = Path("/home/gianluca/BL_v8_3_stable")
QUEUE = Path(__file__).resolve().parent
RECEIPT = ROOT / "docs/PROTOCOL_BQ_D_HMI_FREEZE.json"
ZONE = ZoneInfo("Europe/Rome")
START = datetime(2026, 12, 3, 18, tzinfo=ZONE)
END = datetime(2026, 12, 4, 9, tzinfo=ZONE)
OUT = ROOT / "reviews/BQ_D_SYNTH_20261203"
COMPUTE = {
    "sft_observed_dev_run.py", "sft_observed_pilot.py",
    "bq_cv_psi_smc.py", "bq_full_posterior.py", "bq_sizing_pilot.py",
    "bq_smc_stability.py", "bq_power_l1.py", "bq_d_synth.py", "bq_d_l1.py",
}


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_freeze():
    receipt = json.loads(RECEIPT.read_text())
    manifest_path = ROOT / receipt["manifest"]
    if manifest_path.is_dir():
        manifest_path /= "META.json"
    frozen = {
        ROOT / "docs/PROTOCOL_BQ_D_HMI_DRAFT.md": receipt["sha256"],
        manifest_path: receipt["manifest_sha256"],
        **{ROOT / path: value for group in ("code_sha256", "inputs_sha256")
           for path, value in receipt[group].items()},
    }
    meta = json.loads(manifest_path.read_text())
    frozen.update({manifest_path.parent / path: value for path, value in meta["products_sha256"].items()})
    if any(sha(p) != expected for p, expected in frozen.items()):
        raise RuntimeError("Una o più impronte differiscono dalla ricevuta o dal manifest BQ-D.")
    if "scripts/bq_d_synth.py" not in receipt["code_sha256"]:
        raise RuntimeError("Il runner sintetico manca dalla ricevuta BQ-D.")


def compute_active():
    for proc in Path("/proc").iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            cmd = (proc / "cmdline").read_bytes().split(b"\0")
            if not cmd or b"python" not in cmd[0].rsplit(b"/", 1)[-1]:
                continue
            args = cmd[1:]
            while args and args[0] in (b"-u", b"-B"):
                args = args[1:]
            if not args or args[0].rsplit(b"/", 1)[-1].decode(errors="replace") not in COMPUTE:
                continue
            stat = (proc / "stat").read_text().rsplit(")", 1)[1].split()
            if stat[0] not in ("T", "t", "Z", "X"):
                return True
        except (OSError, IndexError):
            continue
    return False


def main():
    if sys.argv[1:] == ["--check"]:
        check_freeze()
        print("Impronte del protocollo, manifest, input e codice verificate.")
        return 0
    with (QUEUE / "bqd.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        while datetime.now(ZONE) < START:
            time.sleep(min(60, max(1, (START - datetime.now(ZONE)).total_seconds())))
        while compute_active():
            if (END - datetime.now(ZONE)).total_seconds() <= 120:
                print("Finestra esaurita durante l'attesa della macchina.", flush=True)
                return 0
            time.sleep(60)
        if (END - datetime.now(ZONE)).total_seconds() <= 120:
            print("Finestra esaurita.", flush=True)
            return 0
        check_freeze()
        remaining = int((END - datetime.now(ZONE)).total_seconds())
        if remaining <= 120:
            return 0
        env = dict(os.environ, TZ="Europe/Rome", PYTHONDONTWRITEBYTECODE="1",
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        deadline = str(END.isoformat(timespec="minutes"))
        cmd = ["/usr/bin/timeout", "--kill-after=5", str(remaining - 10),
               str(ROOT / ".venv/bin/python"), "-u", "scripts/bq_d_synth.py",
               "--out", str(OUT), "--reps", "20", "--deadline", deadline]
        print(f"Avvio BQ-D §5 {datetime.now(ZONE).isoformat(timespec='seconds')}", flush=True)
        with (QUEUE / "bqd_synth.log").open("a") as log:
            result = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        print(f"BQ-D terminato con stato {result.returncode} alle {datetime.now(ZONE).isoformat(timespec='seconds')}", flush=True)
        return result.returncode


if __name__ == "__main__":
    sys.exit(main())
