"""Selftest of the observed branch (python/sharpbl/bq_observed.py; driver and full-sample fit with --response observed).
Synthetic tables and receipts only: the observed HMI response is never read here.

1. align(): identical ordered keys (HARPNUM, T_REC) -> gamma in design order; a permuted, shorter or duplicated
   sequence, a changed T_REC with the same HARPNUM and a non-finite gamma are refused.
2. freeze_problems() on a synthetic root (no git checks): complete receipt -> no problem; missing receipt, missing field,
   changed protocol, changed input, missing manifest META, empty non-blindness text -> each reported.
3. Driver and full-sample fit with --response observed and no BQ-HMI receipt: refused before any output (no directory).
4. authorize_job() on a synthetic manifest: the authorized CV and full-sample rows pass; a different seed, mask,
   variant or model, a different computational setting (chains, warm-up, thinning, particles, checkpoints), a changed
   manifest product and different design keys are each refused.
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
    trec = ["2012.01.01_00:00:00_TAI", "2012.02.01_00:00:00_TAI", "2013.03.01_12:00:00_TAI", "2014.04.01_00:00:00_TAI"]
    keys = list(zip(harps, trec))
    tab = pd.DataFrame(dict(HARPNUM=harps, T_REC=trec, gamma=[1.0, -2.0, 3.0, 4.0]))
    g = OBS.align(keys, tab)
    moved = tab.assign(T_REC=[trec[0], "2012.02.01_01:00:00_TAI", trec[2], trec[3]])
    ok("1. align on (HARPNUM, T_REC): same keys -> gamma in design order; permuted, shorter, duplicated, changed T_REC with the "
       "same HARPNUM and NaN refused", np.array_equal(g, [1.0, -2.0, 3.0, 4.0]) and refused(lambda: OBS.align(keys, tab.iloc[[1, 0, 2, 3]]))
       and refused(lambda: OBS.align(keys, tab.iloc[:3])) and refused(lambda: OBS.align(keys, tab.iloc[[0, 0, 2, 3]]))
       and refused(lambda: OBS.align(keys, moved)) and refused(lambda: OBS.align(keys, tab.assign(gamma=[1.0, np.nan, 3.0, 4.0]))))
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
        md = td / "manifest"
        md.mkdir()
        conf = dict(chains=4, warm=300, keep=1500, thin=6, particles=500, smc_reps=1, repeat_every=10, extra_reps=1, checkpoints="240,320,400",
                    budget_draws=400, stop_when_established=240)
        cv = dict(kind="cv", variant=0, block_id=5, likelihood="L2", model="MQ", v="none", buffer_cr=11, n_train=10, n_verify=2,
                  mask_sha256="m" * 64, response="observed", seed_smc=36_429_000, smc_stride=1000, seed_chain=36_444_050, chain_stride=1, **conf)
        full = dict(kind="full_sample", variant=0, block_id="", likelihood="L2", model="MQ", v="none", buffer_cr="", n_train=12, n_verify=0,
                    mask_sha256="", response="observed", seed_smc="", smc_stride="", seed_chain=36_445_000, chain_stride=1,
                    **{**{k: "" for k in conf}, **dict(chains=4, warm=300, keep=1500, thin=6)})
        pd.DataFrame([cv, full]).to_csv(md / "JOBS_OBSERVED.csv", index=False, lineterminator="\n")
        (md / "META.json").write_text(json.dumps(dict(keys_sha256="K", products_sha256={"JOBS_OBSERVED.csv": sha(md / "JOBS_OBSERVED.csv")})))
        req_cv = {k: cv[k] for k in ("kind", "variant", "block_id", "likelihood", "model", "v", "buffer_cr", "mask_sha256", "seed_smc", "smc_stride",
                                     "seed_chain", "chain_stride") + tuple(conf)}
        req_full = {k: full[k] for k in ("kind", "variant", "likelihood", "model", "v", "seed_chain", "chain_stride", "chains", "warm", "keep", "thin")}
        good_a = OBS.authorize_job(md, req_cv, "K") == [] and OBS.authorize_job(md, req_full, "K") == []
        bad = {lab: OBS.authorize_job(md, dict(req_cv, **chg), "K") for lab, chg in
               (("seed", dict(seed_smc=36_430_000)), ("mask", dict(mask_sha256="x" * 64)), ("variant", dict(variant=1)), ("model", dict(model="M0")),
                ("chains", dict(chains=2)), ("warm-up", dict(warm=1000)), ("thinning", dict(thin=3)), ("particles", dict(particles=1000)),
                ("checkpoints", dict(checkpoints="120,240")))}
        bad["full: warm-up"] = OBS.authorize_job(md, dict(req_full, warm=1000), "K")
        bad["keys"] = OBS.authorize_job(md, req_cv, "other")
        (md / "JOBS_OBSERVED.csv").write_text((md / "JOBS_OBSERVED.csv").read_text() + "\n")
        bad["product changed"] = OBS.authorize_job(md, req_cv, "K")
        ok("4. job authorization: authorized CV and full-sample rows pass; different seed, mask, variant, model, chains, warm-up, "
           "thinning, particles, checkpoints, design keys and a changed manifest product refused", good_a and all(bad.values()), str({k: v[:1] for k, v in bad.items()}))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
