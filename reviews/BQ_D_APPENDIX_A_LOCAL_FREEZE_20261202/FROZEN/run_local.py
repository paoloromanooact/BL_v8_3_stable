"""Access guard and runner for the local A1/A2 freeze."""

from datetime import datetime
import argparse
import fcntl
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT.parent
MANIFEST = ROOT / "MANIFEST"
RECEIPT = ROOT / "LOCAL_RECEIPT.json"
PARTS = ("A1", "A2a", "A2b")
ZONE = ZoneInfo("Europe/Rome")


def stamp():
    return datetime.now(ZONE).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def software():
    return {"python": sys.version.split()[0], **{name: version(name) for name in ("numpy", "scipy", "pandas")}}


def verify(expected_receipt):
    receipt_sha = sha(RECEIPT)
    if receipt_sha != expected_receipt:
        raise ValueError("Impronta della ricevuta locale diversa da quella autorizzata")
    receipt = json.loads(RECEIPT.read_text())
    if receipt["scope"] != list(PARTS) or receipt["environment"] != software():
        raise ValueError("Ambiente o perimetro diversi dalla ricevuta locale")
    expected = receipt["sha256"]
    found = {str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()} - {RECEIPT.name}
    if set(expected) != found or any(sha(ROOT / name) != checksum for name, checksum in expected.items()):
        raise ValueError("Il fascicolo locale ha file mancanti, in più o con impronte cambiate")
    return receipt_sha


def reject_processes(event, args):
    if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
        raise RuntimeError("Il percorso locale non ammette comandi esterni")


def write_result(path, value):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as out:
        json.dump(value, out, ensure_ascii=False, indent=2, default=float)
        out.write("\n")
        filename = out.name
    Path(filename).replace(path)


def load_design_and_authorize():
    sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
    import bq_d_appendix as a
    import bq_woodbury_benchmark as w
    from sharpbl import bq_design, bq_observed as obs

    keys = w.design()
    key_sha = bq_design.keys_sha256(keys)
    for part in PARTS:
        errors = obs.authorize_job(MANIFEST, a.JOBS[part], key_sha)
        if errors:
            raise ValueError("; ".join(errors))
    design = a.L1.design(False)
    dims = json.loads((MANIFEST / "META.json").read_text())["records"]
    sub = a.a2_designs(design, "A2b")[1]
    if design.n != len(keys) or design.n != dims or int(sub.sum()) != 1944:
        raise ValueError("Dimensioni del disegno A1/A2 diverse da quelle congelate")
    if len(a.JOBS) != len(PARTS):
        raise ValueError("Elenco dei lavori diverso dal perimetro congelato")
    return a, obs, design, keys


def run(expected_receipt, check):
    receipt_sha = verify(expected_receipt)
    sys.addaudithook(reject_processes)
    a, obs, design, keys = load_design_and_authorize()
    if check:
        print("Guardia locale e autorizzazioni A1/A2 verificate sui soli metadati.", flush=True)
        return
    import numpy as np

    result_dir = BUNDLE / "RESULTS"
    expected_results = [(part, result_dir / part / "RESULT.json") for part in PARTS]
    with (BUNDLE / "RUN.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for part, destination in expected_results:
            if destination.exists():
                raise FileExistsError(f"Risultato già presente: {part}")
        print(f"{stamp()} accesso alla risposta dopo guardia locale {receipt_sha}", flush=True)
        y = obs.observed_gamma(keys)
        response_sha = hashlib.sha256(np.asarray(y, dtype="<f8").tobytes()).hexdigest()
        for part, destination in expected_results:
            started = stamp()
            print(f"{started} avvio {part}", flush=True)
            if part == "A1":
                fit = {}
                config = {k: v for k, v in a.CONFIG_A1.items() if k != "beta_sd"}
                for candidate in ("D1", "D3"):
                    print(f"{stamp()} avvio A1 {candidate}", flush=True)
                    fit[candidate] = a.fit_a1(design, y, candidate, **config)
                    print(f"{stamp()} fine A1 {candidate} {fit[candidate]['status']}", flush=True)
            else:
                fit = a.fit_a2(design, y, part)
            destination.parent.mkdir(parents=True, exist_ok=True)
            meta = {"part": part, "response": "observed", "freeze_method": "local_sha256",
                    "receipt_sha256": receipt_sha, "response_sha256": response_sha,
                    "job": a.JOBS[part], "started": started, "finished": stamp()}
            write_result(destination, {"meta": meta, "result": fit})
            print(f"{stamp()} salvato {part}", flush=True)
    print(f"{stamp()} A1, A2a, A2b completati", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receipt-sha256", required=True)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.receipt_sha256, args.check)
