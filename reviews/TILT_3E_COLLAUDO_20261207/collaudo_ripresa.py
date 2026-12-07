"""Independent 3e checkpoint test, synthetic responses only."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile

import tilt_3e_prepost as t

SCENARIOS = ("N0", "N0_block", "G_FB_TOp", "A6")
B = 399
JOBS = [(f"{s}_{r}", s, 2026120701 + 100 * i + r)
        for i, s in enumerate(SCENARIOS) for r in range(3)]


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as stream:
        json.dump(data, stream, sort_keys=True, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def scientific(row):
    return {k: v for k, v in row.items() if not k.startswith("sec_")}


def worker(out, pause):
    e, hourly, tm = t.build()
    noise = t.noise_params()
    jitter = t.flux_noise(hourly)
    out.mkdir(exist_ok=True)
    manifest = dict(code=t.sha(t.__file__), epochs=t.EPOCHS_SHA, B=B,
                    jobs=[list(job) for job in JOBS], noise=noise, jitter=jitter,
                    design=hashlib.sha256(e.to_csv(index=False).encode()
                                          + hourly.to_csv(index=False).encode()).hexdigest())
    meta = out / "manifest.json"
    if meta.exists():
        if json.loads(meta.read_text()) != manifest:
            raise ValueError("manifest mismatch")
    else:
        write_json(meta, manifest)
    for idx, (name, scen, seed) in enumerate(JOBS):
        target = out / f"{name}.json"
        if target.exists():
            row = json.loads(target.read_text())
            if (row["scen"], row["seed"]) != (scen, seed):
                raise ValueError(f"checkpoint mismatch {name}")
            print(f"reuse {name}", flush=True)
            continue
        write_json(target, t.replicate(e, hourly, tm, noise, jitter, jitter, scen, seed, B=B))
        print(f"write {name}", flush=True)
        if pause and idx == 2:
            print("ready to interrupt", flush=True)
            signal.pause()
    print(f"peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20:.3f} GiB")


def main():
    scratch = Path(tempfile.mkdtemp(prefix="resume_", dir=Path(__file__).parent))
    resumed, clean = scratch / "resumed", scratch / "clean"
    cmd = [sys.executable, __file__, "--worker"]
    with subprocess.Popen(cmd + [str(resumed), "--pause"], stdout=subprocess.PIPE, text=True) as proc:
        for line in proc.stdout:
            if line.strip() == "ready to interrupt":
                proc.terminate()
                break
        assert proc.wait(timeout=10) == -signal.SIGTERM
    files = sorted(resumed.glob("N0_*.json"))
    assert len(files) == 3 and len(list(resumed.glob("*.json"))) == 4
    before = {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in files}
    restarted = subprocess.check_output(cmd + [str(resumed)], text=True).splitlines()
    assert restarted[:4] == [f"reuse N0_{i}" for i in range(3)] + ["write N0_block_0"]
    assert before == {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in files}
    uninterrupted = subprocess.check_output(cmd + [str(clean)], text=True).splitlines()
    for name, _, _ in JOBS:
        a, b = [json.loads((d / f"{name}.json").read_text()) for d in (resumed, clean)]
        assert scientific(a) == scientific(b), name
    print(scratch)
    print("SIGTERM reale; 3 checkpoint riusati; replica successiva e tutte le 12 identiche sui risultati")
    print(restarted[-1], "|", uninterrupted[-1])
    for scen in SCENARIOS:
        rows = [json.loads((clean / f"{scen}_{r}.json").read_text()) for r in range(3)]
        seconds = [sum(v for k, v in row.items() if k.startswith("sec_")) for row in rows]
        print(scen, "mean/max seconds", round(sum(seconds) / len(seconds), 3), round(max(seconds), 3))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        worker(Path(sys.argv[2]), "--pause" in sys.argv)
    else:
        main()
