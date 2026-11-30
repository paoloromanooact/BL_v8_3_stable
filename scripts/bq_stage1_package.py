"""BQ-HMI stage 1, synthetic package P1 (draft §00, decisions of Codex on 30 Nov 2026): executor.

Five cases, 20 replicates each (replicates 0-19, seeds fixed in docs/SEED_REGISTRY.md), MQ in L2 on the whole HMI
design with the stage-1 configuration (4 chains, warm-up 300, 3000 iterations, thinning 6, prior SD of beta 10):

| case | response | fit | criterion |
|---|---|---|---|
| 0 | G0t4 (beta 0, t4 noise), seeds 36_467_000 + rep | no v | at most 3 of 20 with P(beta < 0) > 0.95 |
| 1 | G1 (beta -5), driver seeds | no v | at least 17 of 20 95 % intervals contain -5 |
| 2 | G1, same responses as case 1 | v HN20 | at least 17 of 20 contain -5; change of estimate and width vs case 1 |
| 3 | G2 (beta 0, AR(1) Joy), driver seeds | no v | descriptive: count with P(beta < 0) > 0.95 |
| 4 | G2, same responses as case 3 | v HN20 | at most 3 of 20 with P(beta < 0) > 0.95 |

Every case needs at least 18 technically valid fits of 20 (status completed: R-hat <= 1.01 and ESS bulk/tail >= 400 on
every psi coordinate, sources unchanged). Failures are reported apart and the planned denominator 20 is kept: a failed
fit is neither a flag nor a covering interval. Cases with |P(beta < 0) - 0.95| <= 2 MCSE are reported apart as
uncertain (the flag stays as computed). The posterior predictive check P2 runs in every fit; on cases 0 and 1 the
frequency of warnings per statistic and of "at least one warning" is reported.

Chains: 36_462_000 + 1000 case + 10 rep + c. One process per fit (scripts/bq_full_posterior.py); --workers N in
parallel only after a contention check; saved fits with the expected arguments are reused (resume), a directory with
other arguments or an incomplete one is refused. --deadline: a fit starts only if its estimated duration (longest
fit of the same v so far x 1.1, or --est-min before any) ends before it.

--synthetic-design: trial of the executor on the small synthetic design (does not count; seeds 36_461_300 + 100 case
+ 10 rep, replicates 0-4 only; --warm/--keep allowed).

    .venv/bin/python scripts/bq_stage1_package.py --out <dir> [--reps 0-4] [--cases 0,1,2,3,4] [--workers 1] [--deadline ISO]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CASES = (dict(case=0, response="G0t4", v="none", beta_true=0.0, rule="false_negative_max"),
         dict(case=1, response="G1", v="none", beta_true=-5.0, rule="coverage_min"),
         dict(case=2, response="G1", v="hn20", beta_true=-5.0, rule="coverage_min"),
         dict(case=3, response="G2", v="none", beta_true=0.0, rule="descriptive"),
         dict(case=4, response="G2", v="hn20", beta_true=0.0, rule="false_negative_max"))
PLANNED, MIN_VALID, MAX_FLAGS, MIN_COVER = 20, 18, 3, 17
CONFIG = dict(kind="L2", model="MQ", chains=4, warm=300, keep=3000, thin=6, beta_sd=10.0)
SEED_CHAIN, SEED_TRIAL = 36_462_000, 36_461_300
STATS = ("variance", "persistence", "tails")


def seed_base(case, rep, trial):
    if trial:
        if rep >= 10:
            raise ValueError("trial replicates 0-9 only")
        return SEED_TRIAL + 100 * case + 10 * rep
    return SEED_CHAIN + 1000 * case + 10 * rep


def expected_args(c, rep, trial, warm, keep):
    return dict(kind=CONFIG["kind"], model=CONFIG["model"], v=c["v"], response=c["response"], response_rep=rep, synthetic_design=trial,
                chains=CONFIG["chains"], warm=warm, keep=keep, thin=CONFIG["thin"], variant=0, seed_base=seed_base(c["case"], rep, trial),
                beta_sd=CONFIG["beta_sd"], no_ppc=False)


def fit_dir(out, case, rep):
    return Path(out) / f"case{case}_rep{rep:02d}"


def state(d, want):
    """'done' (completed or technical_failure with the expected arguments), 'todo', or raises on a mismatch."""
    m = d / "META.json"
    if not d.exists():
        return "todo"
    if not m.exists():
        raise PermissionError(f"refused: {d} exists without META.json")
    meta = json.loads(m.read_text())
    got = {k: meta["args"].get(k) for k in want}
    if got != want:
        raise PermissionError(f"refused: {d} has other arguments: {got} vs {want}")
    if meta["status"] not in ("completed", "technical_failure"):
        raise PermissionError(f"refused: {d} is incomplete (status {meta['status']}); move it away to rerun")
    return "done"


def command(d, want):
    a = ["--kind", want["kind"], "--model", want["model"], "--v", want["v"], "--response", want["response"], "--response-rep", str(want["response_rep"]),
         "--chains", str(want["chains"]), "--warm", str(want["warm"]), "--keep", str(want["keep"]), "--thin", str(want["thin"]),
         "--seed-base", str(want["seed_base"]), "--beta-sd", str(want["beta_sd"]), "--out", str(d)]
    return [sys.executable, str(ROOT / "scripts/bq_full_posterior.py")] + a + (["--synthetic-design"] if want["synthetic_design"] else [])


def row_of(d, c, rep):
    meta = json.loads((d / "META.json").read_text())
    s = json.loads((d / "SUMMARY.json").read_text())
    valid = meta["status"] == "completed" and meta.get("sources_unchanged") is True
    r = dict(case=c["case"], response=c["response"], v=c["v"], rep=rep, status=meta["status"], valid=valid, fit_seconds=s.get("fit_seconds"),
             beta_mean=s.get("beta_mean"), ci_lo=s["beta_ci95"][0], ci_hi=s["beta_ci95"][1], p_neg=s.get("p_beta_negative"),
             p_neg_mcse=s.get("p_beta_negative_mcse"))
    r["width"] = r["ci_hi"] - r["ci_lo"]
    r["covers"] = bool(valid and r["ci_lo"] <= c["beta_true"] <= r["ci_hi"])
    r["flag_negative"] = bool(valid and r["p_neg"] > 0.95)
    r["mcse_uncertain"] = bool(valid and abs(r["p_neg"] - 0.95) <= 2 * r["p_neg_mcse"])
    ppc = s.get("ppc", {})
    for k in STATS:
        r[f"ppc_p_{k}"] = ppc.get(f"p_{k}")
        r[f"ppc_warning_{k}"] = bool(ppc.get(f"warning_{k}", False))
    r["ppc_any_warning"] = bool(ppc.get("any_warning", False))
    return r


def criteria(T, reps):
    out = {}
    for c in CASES:
        g = T[T.case == c["case"]]
        planned = len(reps)
        complete = planned == PLANNED and len(g) == PLANNED
        e = dict(planned=planned, fits=int(len(g)), valid=int(g.valid.sum()), technical_failures=int((~g.valid).sum()),
                 flags_negative=int(g.flag_negative.sum()), covers=int(g.covers.sum()), mcse_uncertain=int(g.mcse_uncertain.sum()), rule=c["rule"])
        ok_valid = e["valid"] >= MIN_VALID
        if c["rule"] == "false_negative_max":
            ok_rule = e["flags_negative"] <= MAX_FLAGS
        elif c["rule"] == "coverage_min":
            ok_rule = e["covers"] >= MIN_COVER
        else:
            ok_rule = None
        e["passes"] = None if not complete or ok_rule is None else bool(ok_valid and ok_rule)
        e["verdict"] = "descriptive" if ok_rule is None else ("incomplete (trial or subset)" if not complete else ("pass" if e["passes"] else "fail"))
        if c["case"] in (0, 1):
            v = g[g.valid]
            e["ppc_warning_freq"] = {k: float(v[f"ppc_warning_{k}"].mean()) if len(v) else None for k in STATS}
            e["ppc_any_warning_freq"] = float(v.ppc_any_warning.mean()) if len(v) else None
        out[f"case{c['case']}"] = e
    a, b = T[(T.case == 1) & T.valid].set_index("rep"), T[(T.case == 2) & T.valid].set_index("rep")
    j = a.join(b, lsuffix="_nov", rsuffix="_v", how="inner")
    out["case2_vs_case1"] = dict(pairs=int(len(j)), median_change_beta_mean=float((j.beta_mean_v - j.beta_mean_nov).median()) if len(j) else None,
                                 median_width_ratio=float((j.width_v / j.width_nov).median()) if len(j) else None)
    out["unlocks_stage1"] = bool(all(out[f"case{c['case']}"]["passes"] for c in CASES if c["rule"] != "descriptive")) \
        if all(out[f"case{c['case']}"]["passes"] is not None for c in CASES if c["rule"] != "descriptive") else None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", default="0-19")
    ap.add_argument("--cases", default="0,1,2,3,4")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--deadline")
    ap.add_argument("--est-min", type=float, default=16.0, help="estimated minutes per fit before any is done")
    ap.add_argument("--synthetic-design", action="store_true", help="trial on the small synthetic design (does not count)")
    ap.add_argument("--warm", type=int, default=CONFIG["warm"])
    ap.add_argument("--keep", type=int, default=CONFIG["keep"])
    a = ap.parse_args(argv)
    lo, _, hi = a.reps.partition("-")
    reps = list(range(int(lo), int(hi or lo) + 1))
    cases = [c for c in CASES if c["case"] in {int(x) for x in a.cases.split(",")}]
    if not a.synthetic_design and (a.warm, a.keep) != (CONFIG["warm"], CONFIG["keep"]):
        sys.exit("refused: warm-up and iterations are fixed for the HMI design (300, 3000)")
    if min(reps) < 0 or max(reps) >= PLANNED:
        sys.exit("refused: replicates 0-19")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    deadline = datetime.fromisoformat(a.deadline).timestamp() if a.deadline else None
    jobs = []
    for c in cases:
        for r in reps:
            want = expected_args(c, r, a.synthetic_design, a.warm, a.keep)
            if state(fit_dir(out, c["case"], r), want) == "todo":
                jobs.append((c, r, want))
    longest = {}
    log = out / "progress.log"

    def note(s):
        with log.open("a") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {s}\n")

    def run(job):
        c, r, want = job
        est = 1.1 * longest.get(c["v"], 60 * a.est_min)
        if deadline is not None and time.time() + est > deadline:
            note(f"skip_time case{c['case']} rep{r}")
            return
        d = fit_dir(out, c["case"], r)
        t = time.time()
        with (out / f"case{c['case']}_rep{r:02d}.log").open("w") as f:
            code = subprocess.run(command(d, want), cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                                  env=dict(__import__("os").environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")).returncode
        longest[c["v"]] = max(longest.get(c["v"], 0.0), time.time() - t)
        note(f"done case{c['case']} rep{r} exit {code} {time.time() - t:.0f} s")

    note(f"start: {len(jobs)} fits to do, workers {a.workers}")
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(run, jobs))
    rows = [row_of(fit_dir(out, c["case"], r), c, r) for c in cases for r in reps if (fit_dir(out, c["case"], r) / "SUMMARY.json").exists()]
    T = pd.DataFrame(rows)
    T.to_csv(out / "TABLE.csv", index=False, lineterminator="\n")
    crit = criteria(T, reps) if len(T) else {}
    (out / "CRITERIA.json").write_text(json.dumps(crit, indent=2) + "\n")
    code = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in ("scripts/bq_stage1_package.py", "scripts/bq_full_posterior.py",
                                                                          "python/sharpbl/bq_ppc.py", "scripts/bq_stage1_generators.py")}
    meta = dict(config=CONFIG, cases=CASES, reps=reps, synthetic_design=a.synthetic_design, warm=a.warm, keep=a.keep, code_sha256=code,
                table_sha256=hashlib.sha256((out / "TABLE.csv").read_bytes()).hexdigest(), fits=len(T))
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({k: (v.get("verdict") if isinstance(v, dict) and "verdict" in v else v) for k, v in crit.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
