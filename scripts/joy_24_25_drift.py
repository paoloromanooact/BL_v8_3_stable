"""Joy 24-25, amendment D1: slow drift of the Joy slope without a jump (§4 point 3 of docs/PROTOCOL_JOY_24_25.md).

The frozen code scripts/joy_24_25.py is imported UNCHANGED; this script only registers one more scenario in its tables,
in this process and its forked workers:
- generator: the Q1 scenario 2 null (p2f_validation.responses, s = 2, Delta = 0) plus a slope that drifts linearly with
  the Carrington rotation, identical in both hemispheres and continuous across the cycles (no jump):
  y = gamma + beta * (CR - CR_ref) * sin(lat);
- beta is fixed BEFORE any replicate so that the true mean contrast on the design is DRIFT_DELTA = -2.4 per unit sin(lat)
  (the smallest known effect of §4.2). True contrast: the slope of each cell is the sin^2-weighted mean of the drifting
  slope over the records of the cell (the no-intercept least-squares slope of the drift term on sin(lat)), and
  Delta_true = C @ (cell slopes); CR_ref is the sin^2-weighted mean CR of the design (no mean shift of the slope);
- seeds: scenario index 5 of the frozen formula, 36_700_000 + 10 000 * 5 + replicate = 36_750_000-36_750_499
  (outside the registered Joy zone 36_700_000-36_749_999; registered in docs/SEED_REGISTRY_ADDENDUM_20261206.md); the
  selftest uses replicates 5000-5001 (seeds 36_755_000-36_755_001), disjoint from the series;
- the manifest of the series also pins this script (added to the code fingerprints).
Interval, fit, bootstrap, verdicts, resume and counting are those of the frozen code.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_drift.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_drift.py --check
    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_drift.py --calibrate --reps 500 --workers 6 --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import joy_24_25 as J  # noqa: E402  (frozen code, imported unchanged)

SCEN_NAME, SCEN_IDX, DRIFT_DELTA, NULL_S = "q1s2_drift24", 5, -2.4, 2
JOY_FREEZE = ROOT / "docs/PROTOCOL_JOY_24_25_FREEZE.json"
D1, D1_FREEZE = ROOT / "docs/PROTOCOL_JOY_24_25_AMENDMENT_D1.md", ROOT / "docs/PROTOCOL_JOY_24_25_AMENDMENT_D1_FREEZE.json"
THIS = "scripts/joy_24_25_drift.py"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def drift_terms(d):
    """(drift per unit beta = (CR - CR_ref) * sin(lat), cell slopes per unit beta, CR_ref) on the design frame d."""
    s, cr = d["sinlat"].to_numpy(), d["CR"].to_numpy().astype(float)
    cell = (d["cyc"].to_numpy() == 25).astype(int) * 2 + (d["hemisphere"].to_numpy() == "S").astype(int)
    cr_ref = float((s * s * cr).sum() / (s * s).sum())
    x = (cr - cr_ref) * s
    k = np.array([(s[cell == c] * x[cell == c]).sum() / (s[cell == c] ** 2).sum() for c in range(4)])
    return x, k, cr_ref


def drift_beta(d):
    """beta (per unit sin(lat) per CR) giving the true mean contrast DRIFT_DELTA on the design."""
    _, k, _ = drift_terms(d)
    return DRIFT_DELTA / float(J.C @ k)


def register(window="sym"):
    """Add the drift scenario to the frozen tables of this process (inherited by forked workers)."""
    if SCEN_NAME in J.SCEN:
        return
    d = J.frame(window)
    beta = drift_beta(d)
    x, k, cr_ref = drift_terms(d)
    J.SCEN[SCEN_NAME] = dict(kind="drift", s=NULL_S, effect=DRIFT_DELTA, beta_per_cr=beta, cr_ref=cr_ref)
    J.SCEN_INDEX[SCEN_NAME] = SCEN_IDX
    J.CODE = tuple(J.CODE) + (THIS,)
    gen0, true0 = J.generate, J.true_delta

    def generate(d_, scen, rng):
        spec = J.SCEN[scen]
        if spec["kind"] != "drift":
            return gen0(d_, scen, rng)
        g = J.V.responses(d_, spec["s"], rng, 0.0)["gamma"].to_numpy()
        return g + spec["beta_per_cr"] * (d_["CR"].to_numpy().astype(float) - spec["cr_ref"]) * d_["sinlat"].to_numpy()

    def true_delta(scen):
        return J.SCEN[scen]["effect"] if J.SCEN[scen]["kind"] == "drift" else true0(scen)
    J.generate, J.true_delta = generate, true_delta


def frozen_issues():
    """The frozen Joy receipt still holds (protocol, seed registry, code) and the D1 receipt pins text and this script."""
    iss = []
    rc = json.loads(JOY_FREEZE.read_text())
    files = {"docs/PROTOCOL_JOY_24_25.md": rc["sha256"], "docs/SEED_REGISTRY.md": rc["seed_registry_sha256"], **rc["code_sha256"]}
    iss += [f"frozen Joy file changed: {n}" for n, h in files.items() if sha(ROOT / n) != h]
    d1 = json.loads(D1_FREEZE.read_text()) if D1_FREEZE.exists() and D1.exists() else {}
    if not d1:
        iss.append("amendment D1 not frozen")
    else:
        if sha(D1) != d1.get("sha256"):
            iss.append("D1 text differs from its receipt")
        if sha(ROOT / THIS) != d1.get("drift_sha256"):
            iss.append("drift script differs from the D1 receipt")
        if d1.get("parent_sha256") != rc["sha256"] or d1.get("parent_receipt_sha256") != sha(JOY_FREEZE):
            iss.append("D1 parent (Joy protocol or receipt)")
        if not (isinstance(d1.get("not_blind"), str) and d1["not_blind"].strip()):
            iss.append("non-blindness declaration missing")
    sample = J.manifest("q1s2", 1000, "sym", J.B_VALID, 0)
    if any(sample[f] != rc[f] for f in ("sample_keys_sha256", "sample_n")):
        iss.append("sample differs from the Joy receipt")
    return iss


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    frozen_before = {c: sha(ROOT / c) for c in J.CODE}
    register("sym")
    d = J.frame("sym")
    spec = J.SCEN[SCEN_NAME]
    x, k, cr_ref = drift_terms(d)
    ok("design = frozen symmetric window (2187 HARP)", len(d) == 2187, len(d))
    ok("true contrast on the design = -2.4 by construction", abs(spec["beta_per_cr"] * float(J.C @ k) - DRIFT_DELTA) < 1e-12,
       f"beta {spec['beta_per_cr']:.6g} per CR, CR_ref {cr_ref:.2f}, cell slopes per unit beta {np.round(k, 3).tolist()}")
    y_drift = spec["beta_per_cr"] * x
    ols = [float(np.linalg.lstsq(d["sinlat"].to_numpy()[m][:, None], y_drift[m], rcond=None)[0][0])
           for m in [((d["cyc"] == 25).astype(int) * 2 + (d["hemisphere"] == "S").astype(int)).to_numpy() == c for c in range(4)]]
    ok("cell slopes = no-intercept least squares of the drift term on sin(lat); contrast of these = -2.4",
       abs(float(J.C @ np.array(ols)) - DRIFT_DELTA) < 1e-9, np.round(ols, 4).tolist())
    s = d["sinlat"].to_numpy()
    ok("no mean shift: sin^2-weighted mean of the drift slope over the design = 0", abs(float((s * y_drift).sum() / (s * s).sum())) < 1e-9)
    ok("no jump: the drifting slope is continuous in CR (same linear function in both cycles and hemispheres)",
       spec["kind"] == "drift" and "beta_per_cr" in spec)
    g0 = J.V.responses(d, NULL_S, np.random.default_rng(123), 0.0)["gamma"].to_numpy()
    g1 = J.generate(d, SCEN_NAME, np.random.default_rng(123))
    ok("generator = Q1 scenario-2 null with the same draws + the drift term exactly", np.allclose(g1 - g0, y_drift, rtol=0, atol=1e-12))
    g2 = J.generate(d, "q1s2", np.random.default_rng(123))
    ok("frozen scenarios unchanged by the registration (q1s2 = the null draws)", np.array_equal(g2, g0))
    seeds = [J.SEED_BASE + 10_000 * J.SCEN_INDEX[SCEN_NAME] + r for r in (0, 499)]
    frozen_hi = J.SEED_BASE + 10_000 * max(i for n, i in J.SCEN_INDEX.items() if n != SCEN_NAME) + 9_999
    ok("seeds 36_750_000-36_750_499, disjoint from the frozen scenarios and outside the registered Joy zone",
       seeds == [36_750_000, 36_750_499] and seeds[0] > frozen_hi and seeds[0] > 36_749_999, seeds)
    man = J.manifest(SCEN_NAME, 500, "sym", J.B_VALID, 0)
    ok("manifest pins the drift scenario and this script besides the frozen code",
       man["spec"]["kind"] == "drift" and man["scen_index"] == 5 and THIS in man["code_sha256"]
       and all(man["code_sha256"][c] == h for c, h in frozen_before.items()))
    ok("frozen code files untouched (hashes = Joy receipt)", not [i for i in frozen_issues() if i.startswith("frozen Joy")],
       [i for i in frozen_issues() if i.startswith("frozen Joy")])
    # end to end, small: 2 outer replicates (5000-5001, seeds disjoint from the series 0-499) with B = 79 through the
    # frozen calibrate (forked workers inherit the scenario)
    with tempfile.TemporaryDirectory() as td:
        sm = J.calibrate(SCEN_NAME, 2, 2, td, "sym", 79, 5000)
        rows = [json.loads(line) for line in (Path(td) / f"REPS_{SCEN_NAME}.jsonl").read_text().splitlines()]
    ok("end to end through the frozen calibrate: replicates 5000-5001, B = 79, complete, true = -2.4, seeds disjoint from the series",
       sm["complete"] and sm["n"] == 2 and all(r["true"] == DRIFT_DELTA for r in rows)
       and sorted(r["seed"] for r in rows) == [36_755_000, 36_755_001], {k_: sm.get(k_) for k_ in ("complete", "n", "non_valido")})
    ok("sample keys and size = Joy receipt", "sample differs from the Joy receipt" not in frozen_issues())
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def check():
    iss = frozen_issues()
    print("check:", "OK" if not iss else "; ".join(iss))
    return not iss


def calibrate(reps, workers, out):
    iss = frozen_issues()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    register("sym")
    sm = J.calibrate(SCEN_NAME, reps, workers, out, "sym", J.B_VALID, 0)
    Path(out, f"SUMMARY_{SCEN_NAME}.json").write_text(json.dumps(sm, indent=2) + "\n")
    print(sm)
    return sm["complete"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--calibrate", action="store_true")
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.check:
        sys.exit(0 if check() else 1)
    if not a.out:
        sys.exit("--out required")
    sys.exit(0 if calibrate(a.reps, a.workers, a.out) else 1)
