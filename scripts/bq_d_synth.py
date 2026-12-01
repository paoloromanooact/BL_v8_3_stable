"""BQ-D on HMI: synthetic tests of draft §5 (one true term at a time) on the real HMI design. Synthetic only.

Generators (scripts/bq_d_l1.GENERATORS): G_none, G_a (beta_a = -5), G_l (beta_l = -5), G_l_small (beta_l = -2.5),
G_floor (dispersion floor sigma_a = 10); 20 replicates each; responses default_rng(36_472_000 + 100 g + rep) (new base:
36_471_000 rep 0 was read in the short trial of 1 Dec). Each replicate runs the full candidate set of scripts/bq_d_l1.py
(D0, D1, D2, D3, D6; 20 starts each). Run AFTER the freeze as a later verification (Codex review of 1 Dec).
Counts per generator over all planned replicates (Clopper-Pearson 95 %):
- flux detected (D3 vs D1 favoured with all three penalties, optima of D1 and D3 confirmed and finite) and its direction
  (negative / positive beta_l);
- flux comparison not conclusive (optimum of D1 or D3 unconfirmed or not finite): not a detection, counted separately;
- activity detected (D1 vs D0 favoured with all three penalties, beta_a < 0, optima of D0 and D1 confirmed and finite);
- replicates with all optima confirmed;
- for the floor: Delta loglik D6 - D1 and sigma_a (mean, SD over the replicates where they are finite).
Operational threshold (draft §5), worst case: false flux detections + not conclusive <= 3/20 under G_none, G_a and G_floor
(a non-conclusive replicate might hide a false detection). If a null generator exceeds it, the failure is reported next to
the observed fit and the observed comparison is not read as a detection (phase 2 stays closed).
The threshold is applied only to the registered run (20 replicates per generator, --reps 20): with other --reps the
summary is marked not registered and the threshold is not evaluated. Every replicate file records its seed and the SHA-256
of its response; on resume and in the summary (also at the deadline) a file whose name, seed or response SHA-256 differs
from the registered one is refused: the summary regenerates each registered response to check it (Codex review of 1 Dec,
rounds 2 and 3). Every replicate file also records the SHA-256 of the frozen code (bq_d_l1.code_fingerprint); on resume
and in the summary a file produced with different code is refused (round 5).
One process, per-replicate files (resume), --deadline stops starting replicates that would end after it.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_synth.py --out <dir> [--reps 20] [--deadline ISO]
    .venv/bin/python scripts/bq_d_synth.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.stats import beta as beta_dist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402
import bq_d_l1 as Q  # noqa: E402

MAX_FALSE = 3


def seed_of(g, rep):
    """Registered response seed of generator g, replicate rep (as bq_d_l1.simulate)."""
    return Q.SEED_RESP_D + 100 * list(Q.GENERATORS).index(g) + rep


def response_sha(y):
    return hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest()


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else float(beta_dist.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - a / 2, k + 1, n - k))
    return [lo, hi]


def summarise(out, reps, expected_sha, code=None):
    """expected_sha(g, rep): SHA-256 of the registered response (regenerated, no fit); code: expected code fingerprint
    (default: the current bq_d_l1.code_fingerprint())."""
    code = Q.code_fingerprint() if code is None else code
    rows = []
    for p in sorted(out.glob("*_rep*.json")):
        r = json.loads(p.read_text())
        rep = r.get("rep")
        if not (type(rep) is int and 0 <= rep < Q.REGISTERED_REPS):      # registered replicates are 0..19 only
            sys.exit(f"refused: {p.name} has a replicate index outside the registered range 0-{Q.REGISTERED_REPS - 1}")
        if (r.get("gen") not in Q.GENERATORS or p.name != f"{r.get('gen')}_rep{rep:02d}.json"
                or r.get("seed") != seed_of(r["gen"], r["rep"]) or r.get("response_sha256") != expected_sha(r["gen"], r["rep"])):
            sys.exit(f"refused: {p.name} has a name, seed or response different from the registered one")
        if r.get("code_sha256") != code:
            sys.exit(f"refused: {p.name} was produced with code different from the current (frozen) code")
        rows.append(r)
    registered = reps == Q.REGISTERED_REPS
    summ = {}
    for g in Q.GENERATORS:
        rr = [r for r in rows if r["gen"] == g and r["rep"] < reps]
        n = len(rr)
        flux = [r for r in rr if r["flux_detected"]]
        unc = sum(not r["conclusive"] for r in rr)
        act = sum(r["activity_detected"] for r in rr)

        def fin(key):
            return [r[key] for r in rr if r[key] is not None and math.isfinite(r[key])]
        conf = sum(r["confirmed"] for r in rr)
        e = dict(n=n, planned=reps, registered=registered, flux_detected=len(flux), flux_cp95=cp(len(flux), n) if n else None,
                 not_conclusive=unc, not_conclusive_cp95=cp(unc, n) if n else None,
                 flux_negative=sum(r["beta_l"] < 0 for r in flux), flux_positive=sum(r["beta_l"] > 0 for r in flux),
                 activity_detected=act, activity_cp95=cp(act, n) if n else None, all_confirmed=conf, all_confirmed_cp95=cp(conf, n) if n else None,
                 beta_l_mean=float(np.mean(fin("beta_l"))) if fin("beta_l") else None,
                 beta_l_sd=float(np.std(fin("beta_l"), ddof=1)) if len(fin("beta_l")) > 1 else None,
                 beta_a_mean=float(np.mean(fin("beta_a"))) if fin("beta_a") else None,
                 d6_gain_mean=float(np.mean(fin("d6_gain"))) if fin("d6_gain") else None,
                 d6_gain_sd=float(np.std(fin("d6_gain"), ddof=1)) if len(fin("d6_gain")) > 1 else None,
                 sigma_a_mean=float(np.mean(fin("sigma_a"))) if fin("sigma_a") else None,
                 sigma_a_sd=float(np.std(fin("sigma_a"), ddof=1)) if len(fin("sigma_a")) > 1 else None)
        if g in Q.NULLS:           # worst case: a non-conclusive replicate counts against the threshold; registered run only
            complete = sorted(r["rep"] for r in rr) == list(range(Q.REGISTERED_REPS))
            e["complete"] = complete
            e["false_flux_threshold_ok"] = (len(flux) + unc <= MAX_FALSE) if registered and complete else None
        summ[g] = e
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=2) + "\n")
    print(json.dumps({g: (e["flux_detected"], e["activity_detected"], e["n"]) for g, e in summ.items()}))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--reps", type=int, default=Q.REGISTERED_REPS)
    ap.add_argument("--deadline")
    ap.add_argument("--est-s", type=float, default=75.0)
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if not 1 <= a.reps <= Q.REGISTERED_REPS:
        sys.exit(f"refused: --reps must be between 1 and {Q.REGISTERED_REPS} (registered replicates 0-{Q.REGISTERED_REPS - 1})")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dl = datetime.fromisoformat(a.deadline).timestamp() if a.deadline else math.inf
    d0 = L1.design(False)

    code = Q.code_fingerprint()

    def expected(g, rep):
        return response_sha(Q.simulate(d0, g, rep))
    durs = []
    for rep in range(a.reps):                                  # interleaved: all generators advance together
        for g in Q.GENERATORS:
            f = out / f"{g}_rep{rep:02d}.json"
            if f.exists():                                     # resume: only a file of the registered seed and response
                old = json.loads(f.read_text())
                if old.get("seed") != seed_of(g, rep) or old.get("response_sha256") != expected(g, rep) or old.get("code_sha256") != code:
                    sys.exit(f"refused: {f.name} was not produced with the registered seed and response and the current code")
                continue
            if time.time() + 1.2 * (max(durs) if durs else a.est_s) > dl:
                (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} deadline before {g} rep{rep}\n")
                return summarise(out, a.reps, expected)
            t = time.time()
            y = Q.simulate(d0, g, rep)
            res = Q.run(d0, y, L1.N_PENALTY, with_tails=False)
            c, F = res["comparisons"], res["fits"]
            act_ok = all(F[k]["optimum_confirmed"] and math.isfinite(F[k]["loglik"]) for k in ("D0", "D1"))
            r = dict(gen=g, rep=rep, seed=seed_of(g, rep), response_sha256=response_sha(y), code_sha256=code, conclusive=c["conclusive"], flux_detected=c["flux_detected"], beta_l=F["D3"]["beta_l"], beta_a=F["D1"]["beta_a"],
                     activity_detected=bool(act_ok and all(v < 0 for v in c["D1_vs_D0"].values()) and F["D1"]["beta_a"] < 0),
                     main=c["main_D3_vs_D1"], d6_gain=c["D6_vs_D1_delta_loglik"], sigma_a=c["sigma_a"], confirmed=c["optima_confirmed"],
                     seconds=time.time() - t)
            durs.append(r["seconds"])
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(r) + "\n")
            tmp.rename(f)
            (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} {g} rep{rep} flux={r['flux_detected']} {r['seconds']:.0f} s\n")
    return summarise(out, a.reps, expected)


def selftest():
    """Summary rules on fake replicate files (no fit, no registered response is generated)."""
    res = []

    def ok(name, cond):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name}")

    def write(out, g, rep, det=False, conc=True, seed=None):
        r = dict(gen=g, rep=rep, seed=seed_of(g, rep) if seed is None else seed, response_sha256=fake_sha(g, rep), code_sha256=Q.code_fingerprint(), conclusive=conc,
                 flux_detected=det and conc, beta_l=-1.0 if conc else float("nan"), beta_a=-0.5, activity_detected=False, main={},
                 d6_gain=0.3 + 0.1 * rep, sigma_a=2.0, confirmed=conc, seconds=1.0)
        (out / f"{g}_rep{rep:02d}.json").write_text(json.dumps(r) + "\n")

    def fake_sha(g, rep):                                  # stands for the regenerated registered response
        return hashlib.sha256(f"{g}:{rep}".encode()).hexdigest()

    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        for g in Q.GENERATORS:
            for rep in range(20):
                write(out, g, rep, det=(g == "G_none" and rep < 3) or (g == "G_a" and rep < 2), conc=not (g == "G_a" and rep in (5, 6)))
        summarise(out, 20, fake_sha)
        s = json.loads((out / "SUMMARY.json").read_text())
        ok("registered run: worst case false + not conclusive <= 3/20 (G_none 3+0 passes, G_a 2+2 fails)",
           s["G_none"]["false_flux_threshold_ok"] is True and s["G_a"]["false_flux_threshold_ok"] is False and s["G_none"]["registered"])
        ok("summary has Clopper-Pearson of all-confirmed and SD of the D6 - D1 gain",
           s["G_a"]["all_confirmed"] == 18 and len(s["G_a"]["all_confirmed_cp95"]) == 2 and s["G_none"]["d6_gain_sd"] > 0)
        summarise(out, 1, fake_sha)
        s1 = json.loads((out / "SUMMARY.json").read_text())
        ok("--reps 1: not registered, threshold not evaluated", s1["G_none"]["registered"] is False and s1["G_none"]["false_flux_threshold_ok"] is None
           and s1["G_none"]["n"] == 1)
        refused = {}
        for case in ("seed", "response"):
            write(out, "G_floor", 3)
            r = json.loads((out / "G_floor_rep03.json").read_text())
            r.update(seed=36_471_303) if case == "seed" else r.update(response_sha256="0" * 64)
            (out / "G_floor_rep03.json").write_text(json.dumps(r) + "\n")
            try:
                summarise(out, 20, fake_sha)
                refused[case] = False
            except SystemExit as exc:
                refused[case] = "registered" in str(exc)
        write(out, "G_floor", 3)
        (out / "G_none_rep19.json").unlink()                    # a missing replicate cannot be replaced by rep -1 or 20
        for bad in (-1, 20):
            r = json.loads((out / "G_none_rep00.json").read_text())
            r.update(rep=bad, seed=seed_of("G_none", bad), response_sha256=fake_sha("G_none", bad))
            f = out / f"G_none_rep{bad:02d}.json"
            f.write_text(json.dumps(r) + "\n")
            try:
                summarise(out, 20, fake_sha)
                refused[f"rep{bad}"] = False
            except SystemExit as exc:
                refused[f"rep{bad}"] = "registered range" in str(exc)
            f.unlink()
        summarise(out, 20, fake_sha)
        s19 = json.loads((out / "SUMMARY.json").read_text())
        ok("summary (also at the deadline) refuses a seed or response SHA-256 different from the registered one and replicate indices outside 0-19",
           all(refused.values()) and len(refused) == 4)
        ok("threshold not evaluated unless replicates 0-19 are all present", s19["G_none"]["false_flux_threshold_ok"] is None
           and s19["G_none"]["complete"] is False and s19["G_a"]["false_flux_threshold_ok"] is False)
        try:
            summarise(out, 20, fake_sha, code=dict(Q.code_fingerprint(), **{"scripts/bq_d_l1.py": "0" * 64}))
            refused_code = False
        except SystemExit as exc:
            refused_code = "code" in str(exc)
        ok("a replicate file produced with code different from the frozen code is refused", refused_code)
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(main())
