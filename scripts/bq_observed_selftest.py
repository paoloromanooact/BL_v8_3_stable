"""Selftest of the observed branch (python/sharpbl/bq_observed.py; driver and full-sample fit with --response observed).
Synthetic tables and receipts only: the observed HMI response is never read here.

1. align(): identical HARPNUM sequence -> gamma in design order; a permuted, shorter or duplicated sequence and a
   non-finite gamma are refused.
2. freeze_problems() on a synthetic root (no git checks): complete receipt -> no problem; missing receipt, missing field,
   changed protocol, changed input, missing manifest META, empty non-blindness text -> each reported.
3. Driver and full-sample fit with --response observed and no BQ-HMI receipt: refused before any output (no directory).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_observed as OBS  # noqa: E402

res = []


def ok(name, cond, info=""):
    res.append(bool(cond))
    print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:250]}", flush=True)


def refused(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


def main():
    harps = np.array([11, 7, 3, 25])
    tab = pd.DataFrame(dict(HARPNUM=harps, gamma=[1.0, -2.0, 3.0, 4.0]))
    g = OBS.align(harps, tab)
    ok("1. align: same sequence -> gamma in design order; permuted, shorter, duplicated sequence and NaN refused",
       np.array_equal(g, [1.0, -2.0, 3.0, 4.0]) and refused(lambda: OBS.align(harps, tab.iloc[[1, 0, 2, 3]]))
       and refused(lambda: OBS.align(harps, tab.iloc[:3])) and refused(lambda: OBS.align(harps, tab.iloc[[0, 0, 2, 3]]))
       and refused(lambda: OBS.align(harps, tab.assign(gamma=[1.0, np.nan, 3.0, 4.0]))))
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        prot, meta, inp, code = td / "P.md", td / "META.json", td / "cat.csv", td / "code.py"
        for p_, t in ((prot, "protocol\n"), (meta, "{}\n"), (inp, "a,b\n"), (code, "x = 1\n")):
            p_.write_text(t)
        sha = lambda p_: __import__("hashlib").sha256(p_.read_bytes()).hexdigest()  # noqa: E731
        good = dict(sha256=sha(prot), manifest_sha256=sha(meta), inputs_sha256={"cat.csv": sha(inp)}, code_sha256={"code.py": sha(code)},
                    freeze_commit="none", not_blind="synthetic")
        rec = td / "FREEZE.json"
        rec.write_text(json.dumps(good))
        clean = OBS.freeze_problems(rec, prot, meta, td, check_git=False)
        cases = {}
        cases["missing receipt"] = OBS.freeze_problems(td / "none.json", prot, meta, td, check_git=False)
        rec.write_text(json.dumps({k: v for k, v in good.items() if k != "code_sha256"}))
        cases["missing field"] = OBS.freeze_problems(rec, prot, meta, td, check_git=False)
        rec.write_text(json.dumps(dict(good, not_blind=" ")))
        cases["empty non-blindness"] = OBS.freeze_problems(rec, prot, meta, td, check_git=False)
        rec.write_text(json.dumps(good))
        cases["missing manifest"] = OBS.freeze_problems(rec, prot, None, td, check_git=False)
        prot.write_text("protocol changed\n")
        cases["changed protocol"] = OBS.freeze_problems(rec, prot, meta, td, check_git=False)
        prot.write_text("protocol\n")
        inp.write_text("a,b,c\n")
        cases["changed input"] = OBS.freeze_problems(rec, prot, meta, td, check_git=False)
        ok("2. freeze gate: complete receipt clean; missing receipt, missing field, empty non-blindness, missing manifest, changed "
           "protocol and changed input each reported", clean == [] and all(cases.values()), str({k: v[:1] for k, v in cases.items()}))
        outs = []
        for script, extra in (("scripts/bq_cv_psi_smc.py", ["--kind", "L2", "--block-id", "5"]), ("scripts/bq_full_posterior.py", ["--kind", "L2", "--model", "MQ"])):
            o = td / Path(script).stem
            r = subprocess.run([sys.executable, str(ROOT / script), "--response", "observed", "--out", str(o)] + extra, capture_output=True, text=True)
            outs.append(r.returncode != 0 and "refused" in (r.stderr + r.stdout) and not o.exists())
        ok("3. driver and full-sample fit with --response observed and no BQ-HMI receipt: refused before any output", all(outs), str(outs))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
