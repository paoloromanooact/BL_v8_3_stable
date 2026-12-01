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
and in the summary a file produced with different code is refused (round 5). Every replicate file stores a fit summary
per candidate (loglik, k, optimum_confirmed, beta_l, beta_a, sigma_a, at_bound); the summary recomputes the flags with
bq_d_l1.compare, refuses a file whose stored flags or values contradict them and counts the recomputed values (round 6);
the stored k must equal the structural k of the candidate on the design (bq_d_l1.k_of), and phase 2 uses the summary
returned by summarise, not SUMMARY.json read back (round 7).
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
FIT_KEYS = ("loglik", "k", "optimum_confirmed", "beta_l", "beta_a", "sigma_a", "at_bound")
DERIVED = ("conclusive", "flux_detected", "activity_detected", "main", "confirmed", "beta_l", "beta_a", "d6_gain", "sigma_a")


def fit_summary(fits):
    """Per-candidate summary stored in every replicate file (enough to recompute the comparisons)."""
    return {c: {k: fits[c].get(k) for k in FIT_KEYS} for c in Q.CANDIDATES}


def derived(fs, n_pen=None):
    """Flags and values of a replicate recomputed from its fit summary with bq_d_l1.compare (Codex review of 1 Dec, round 6)."""
    c = Q.compare(fs, L1.N_PENALTY if n_pen is None else n_pen)
    act_ok = all(fs[k]["optimum_confirmed"] and math.isfinite(fs[k]["loglik"]) for k in ("D0", "D1"))
    ba = fs["D1"]["beta_a"]
    return dict(conclusive=c["conclusive"], flux_detected=c["flux_detected"],
                activity_detected=bool(act_ok and all(v < 0 for v in c["D1_vs_D0"].values()) and ba is not None and ba < 0),
                main=c["main_D3_vs_D1"], confirmed=c["optima_confirmed"], beta_l=fs["D3"]["beta_l"], beta_a=ba,
                d6_gain=c["D6_vs_D1_delta_loglik"], sigma_a=c["sigma_a"])


def fit_types(f):
    """Strict types of a candidate's fit summary: loglik a float (NaN allowed), optimum_confirmed a boolean, beta_l, beta_a
    and sigma_a a float or null, at_bound a list of parameter names (round 8)."""
    def num(v, null_ok):
        return (v is None and null_ok) or (type(v) in (int, float))
    return dict(loglik=num(f["loglik"], False), optimum_confirmed=type(f["optimum_confirmed"]) is bool,
                beta_l=num(f["beta_l"], True), beta_a=num(f["beta_a"], True), sigma_a=num(f["sigma_a"], True),
                at_bound=type(f["at_bound"]) is list and all(type(s) is str for s in f["at_bound"]))


def recomputed(r, name, k_expected):
    """Recomputed values of a replicate file; refused if the fit summary is missing, a number of parameters differs from
    the structural one of the candidate (bq_d_l1.k_of; round 7) or a stored value contradicts the recomputation."""
    fs = r.get("fits")
    if not (isinstance(fs, dict) and all(isinstance(fs.get(c), dict) and set(FIT_KEYS) <= set(fs[c]) for c in Q.CANDIDATES)):
        sys.exit(f"refused: {name} has no complete fit summary per candidate")
    if any(type(fs[c]["k"]) is not int or fs[c]["k"] != k_expected[c] for c in Q.CANDIDATES):
        sys.exit(f"refused: {name} has a number of parameters different from the structural one of the candidate")
    bad = [f"{c}.{k}" for c in Q.CANDIDATES for k, ok in fit_types(fs[c]).items() if not ok]
    if bad:                                                    # e.g. optimum_confirmed "false" read as true (round 8)
        sys.exit(f"refused: {name} has fit summary values of the wrong type ({', '.join(bad)})")
    try:
        v = derived(fs)
    except (TypeError, KeyError, ValueError) as exc:
        sys.exit(f"refused: {name} has a fit summary that cannot be recomputed ({exc})")
    bad = [k for k in DERIVED if not Q.same(r.get(k), v[k])]
    if bad:
        sys.exit(f"refused: {name} stores values that contradict the recomputation from its fits ({', '.join(bad)})")
    return v


def seed_of(g, rep):
    """Registered response seed of generator g, replicate rep (as bq_d_l1.simulate)."""
    return Q.SEED_RESP_D + 100 * list(Q.GENERATORS).index(g) + rep


def response_sha(y):
    return hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest()


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else float(beta_dist.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - a / 2, k + 1, n - k))
    return [lo, hi]


def summarise(out, reps, expected_sha, code=None, *, k_expected):
    """expected_sha(g, rep): SHA-256 of the registered response (regenerated, no fit); code: expected code fingerprint
    (default: the current bq_d_l1.code_fingerprint()); k_expected: parameters per candidate (bq_d_l1.k_of on the design).
    Writes SUMMARY.json and returns the same summary (phase 2 uses the returned one, not the file)."""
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
        rows.append(dict(r, **recomputed(r, p.name, k_expected)))   # counts use the values recomputed from the fits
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
    return summ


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
                summarise(out, a.reps, expected, k_expected=Q.k_of(d0))
                return 0
            t = time.time()
            y = Q.simulate(d0, g, rep)
            res = Q.run(d0, y, L1.N_PENALTY, with_tails=False)
            fs = json.loads(json.dumps(fit_summary(res["fits"])))   # as read back by the summary
            r = dict(gen=g, rep=rep, seed=seed_of(g, rep), response_sha256=response_sha(y), code_sha256=code, fits=fs, **derived(fs),
                     seconds=time.time() - t)
            durs.append(r["seconds"])
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(r) + "\n")
            tmp.rename(f)
            (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} {g} rep{rep} flux={r['flux_detected']} {r['seconds']:.0f} s\n")
    summarise(out, a.reps, expected, k_expected=Q.k_of(d0))
    return 0


def selftest():
    """Summary rules on fake replicate files (no fit, no registered response is generated)."""
    res = []

    def ok(name, cond):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name}")

    K_FAKE = {"D0": 10, "D1": 11, "D2": 11, "D3": 12, "D6": 12}       # structural k of the fake design (4 cells)

    def fake_fits(det, conc, rep, k3=12):
        """Fit summary coherent with the intended flags: D3 far above D1 if detected; D3 unconfirmed if not conclusive."""
        def f(ll, k, conf=True, **kw):
            return dict(dict(loglik=ll, k=k, optimum_confirmed=conf, beta_l=None, beta_a=None, sigma_a=None, at_bound=[]), **kw)
        return {"D0": f(-1000.0, 10), "D1": f(-1000.0, 11, beta_a=-0.5), "D2": f(-1000.0, 11, beta_l=-1.0),
                "D3": f(-950.0 if det else -1000.0, k3, conf=conc, beta_a=-0.5, beta_l=-1.0),
                "D6": f(-1000.0 + 0.3 + 0.1 * rep, 12, beta_a=-0.5, sigma_a=2.0)}

    def write(out, g, rep, det=False, conc=True, seed=None):
        fs = fake_fits(det, conc, rep)
        r = dict(gen=g, rep=rep, seed=seed_of(g, rep) if seed is None else seed, response_sha256=fake_sha(g, rep), code_sha256=Q.code_fingerprint(),
                 fits=fs, **derived(fs), seconds=1.0)
        (out / f"{g}_rep{rep:02d}.json").write_text(json.dumps(r) + "\n")

    def fake_sha(g, rep):                                  # stands for the regenerated registered response
        return hashlib.sha256(f"{g}:{rep}".encode()).hexdigest()

    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        for g in Q.GENERATORS:
            for rep in range(20):
                write(out, g, rep, det=(g == "G_none" and rep < 3) or (g == "G_a" and rep < 2), conc=not (g == "G_a" and rep in (5, 6)))
        summarise(out, 20, fake_sha, k_expected=K_FAKE)
        s = json.loads((out / "SUMMARY.json").read_text())
        ok("registered run: worst case false + not conclusive <= 3/20 (G_none 3+0 passes, G_a 2+2 fails)",
           s["G_none"]["false_flux_threshold_ok"] is True and s["G_a"]["false_flux_threshold_ok"] is False and s["G_none"]["registered"])
        ok("summary has Clopper-Pearson of all-confirmed and SD of the D6 - D1 gain",
           s["G_a"]["all_confirmed"] == 18 and len(s["G_a"]["all_confirmed_cp95"]) == 2 and s["G_none"]["d6_gain_sd"] > 0)
        summarise(out, 1, fake_sha, k_expected=K_FAKE)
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
                summarise(out, 20, fake_sha, k_expected=K_FAKE)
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
                summarise(out, 20, fake_sha, k_expected=K_FAKE)
                refused[f"rep{bad}"] = False
            except SystemExit as exc:
                refused[f"rep{bad}"] = "registered range" in str(exc)
            f.unlink()
        summarise(out, 20, fake_sha, k_expected=K_FAKE)
        s19 = json.loads((out / "SUMMARY.json").read_text())
        ok("summary (also at the deadline) refuses a seed or response SHA-256 different from the registered one and replicate indices outside 0-19",
           all(refused.values()) and len(refused) == 4)
        ok("threshold not evaluated unless replicates 0-19 are all present", s19["G_none"]["false_flux_threshold_ok"] is None
           and s19["G_none"]["complete"] is False and s19["G_a"]["false_flux_threshold_ok"] is False)
        try:
            summarise(out, 20, fake_sha, k_expected=K_FAKE, code=dict(Q.code_fingerprint(), **{"scripts/bq_d_l1.py": "0" * 64}))
            refused_code = False
        except SystemExit as exc:
            refused_code = "code" in str(exc)
        ok("a replicate file produced with code different from the frozen code is refused", refused_code)
        # round 6: flags recomputed from the stored fits; a null replicate whose Delta BIC favour D3 but whose stored flags say
        # "not detected" is refused, as is a file without the fit summary; counts use the recomputed values
        refused6 = {}
        for case in ("false_flags", "no_fits", "main"):
            r = json.loads((out / "G_none_rep04.json").read_text())
            if case == "false_flags":
                r["fits"] = fake_fits(True, True, 4)                     # Delta BIC favour D3, stored flags still False
            elif case == "no_fits":
                del r["fits"]
            else:
                r["main"] = {k: -1.0 for k in L1.N_PENALTY}
            (out / "G_none_rep04.json").write_text(json.dumps(r) + "\n")
            try:
                summarise(out, 20, fake_sha, k_expected=K_FAKE)
                refused6[case] = False
            except SystemExit as exc:
                refused6[case] = "refused" in str(exc) and ("contradict" in str(exc) or "fit summary" in str(exc))
            write(out, "G_none", 4)
        summarise(out, 20, fake_sha, k_expected=K_FAKE)
        s6 = json.loads((out / "SUMMARY.json").read_text())
        ok("stored flags recomputed from the fit summary: contradictory flags (D3 favoured, flags false), missing fits or a "
           "different main Delta BIC refused; coherent files accepted with recomputed counts",
           all(refused6.values()) and len(refused6) == 3 and s6["G_none"]["flux_detected"] == 3 and s6["G_a"]["not_conclusive"] == 2)
        # round 7: an impossible k (here D3 with k = 1000, which hides a D3 favoured by the log-likelihood, stored flags made
        # coherent with it) is refused; the returned summary is the one written (phase 2 uses the returned one)
        fk = fake_fits(True, True, 4, k3=1000)
        r = json.loads((out / "G_none_rep04.json").read_text())
        r.update(fits=fk, **derived(fk))
        (out / "G_none_rep04.json").write_text(json.dumps(r) + "\n")
        try:
            summarise(out, 20, fake_sha, k_expected=K_FAKE)
            refused_k = False
        except SystemExit as exc:
            refused_k = "number of parameters" in str(exc)
        write(out, "G_none", 4)
        s7 = summarise(out, 20, fake_sha, k_expected=K_FAKE)
        ok("an impossible number of parameters (D3 k = 1000 masking a detection) is refused; the summary returned is the one written",
           refused_k and not derived(fk)["flux_detected"] and s7 == json.loads((out / "SUMMARY.json").read_text()))
        # round 8: wrong types (optimum_confirmed "false" on a not-conclusive replicate, loglik as a string) refused, flags
        # stored coherent with what the recomputation gives for those values
        refused8 = {}
        for case in ("conf_str", "loglik_str"):
            fw = fake_fits(False, False, 5)
            if case == "conf_str":
                fw["D3"]["optimum_confirmed"] = "false"
            else:
                fw["D0"]["loglik"] = "-1000"
            r = json.loads((out / "G_none_rep05.json").read_text())
            r["fits"] = fw
            try:
                r.update(**derived(fw))
            except TypeError:
                pass
            (out / "G_none_rep05.json").write_text(json.dumps(r) + "\n")
            try:
                summarise(out, 20, fake_sha, k_expected=K_FAKE)
                refused8[case] = False
            except SystemExit as exc:
                refused8[case] = "wrong type" in str(exc)
            write(out, "G_none", 5)
        ok("fit summary values of the wrong type (optimum_confirmed \"false\", loglik as a string) refused; compare reads only "
           "the boolean True as a confirmed optimum", all(refused8.values()) and len(refused8) == 2
           and not Q.compare(fake_fits(True, True, 0) | {"D3": dict(fake_fits(True, True, 0)["D3"], optimum_confirmed="false")},
                             L1.N_PENALTY)["conclusive"])
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(main())
