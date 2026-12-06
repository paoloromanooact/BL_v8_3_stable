"""Verifica la ricevuta Joy ed esegue i due scenari di robustezza già previsti."""
import fcntl
import hashlib
import json
from pathlib import Path
import sys

root = Path("/home/gianluca/BL_v8_3_stable")
out = Path(__file__).resolve().parent / "joy_robustezza"
out.mkdir(exist_ok=True)
sys.path.insert(0, str(root / "scripts"))
import joy_24_25 as joy

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

with (out / "runner.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    receipt = json.loads((root / "docs/PROTOCOL_JOY_24_25_FREEZE.json").read_text())
    for name, expected in {
        "docs/PROTOCOL_JOY_24_25.md": receipt["sha256"],
        "docs/SEED_REGISTRY.md": receipt["seed_registry_sha256"],
        **receipt["code_sha256"],
    }.items():
        if digest(root / name) != expected:
            raise SystemExit(f"Impronta inattesa per {name}")

    critical_dir = root / "reviews/JOY_24_25_NULL_CRITICAL_20261204"
    critical = joy.manifest("q1s2", 1000, "sym", 399, 0)
    if critical != json.loads((critical_dir / "MANIFEST_q1s2.json").read_text()):
        raise SystemExit("Manifest del nullo critico incoerente")
    if (critical["sample_keys_sha256"], critical["sample_n"]) != (
        receipt["sample_keys_sha256"], receipt["sample_n"]
    ):
        raise SystemExit("Campione diverso dalla ricevuta")
    result = joy.summarize(critical_dir / "REPS_q1s2.jsonl", critical)
    if not (result["complete"] and result["false_total"] <= 30
            and max(result["supportato"], result["opposto"]) <= 17 and result["covers"] >= 965):
        raise SystemExit(f"Nullo critico non superato: {result}")
    print(f"Nullo critico verificato: {result}", flush=True)

    for scenario in ("q1s8", "q1s5"):
        result = joy.calibrate(scenario, 500, 6, out, "sym", 399, 0)
        print(f"{scenario}: {json.dumps(result)}", flush=True)
        if not result["complete"]:
            raise SystemExit(f"Riconteggio incompleto per {scenario}")
        (out / f"SUMMARY_{scenario}.json").write_text(json.dumps(result, indent=2) + "\n")
