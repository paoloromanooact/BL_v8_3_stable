"""Joy 24-25 (filone 1): contrast of the mean Joy slopes, cycle 25 minus 24, on the symmetric phase window, with the
plug-in BQ L1 fit and a parametric bootstrap-t (draft protocol docs/PROTOCOL_JOY_24_25_DRAFT.md, not frozen).

Procedure (§3): BQ L1 working model M0 (cell slopes k for 24N, 24S, 25N, 25S; bivariate AR(1) u by CR; families;
sigma_i = sigma0 exp(q log10(Phi/1e21))). psi at the posterior mode (bq_core.log_post, L-BFGS-B), k | psi-hat Gaussian
(flat prior on k, as in the archived fits). Delta = [(k25N - k24N) + (k25S - k24S)] / 2 and its analytic SE.
Bootstrap-t: B valid replicates simulated from (psi-hat, k-hat) with psi re-estimated; a replicate is valid if the fit
converges (success, finite psi) and the SE is finite and positive, after up to 2 retries from fixed starts; a replicate
still failing is a definitive failure and is replaced by a new draw; at the 9th definitive failure the interval is
invalid (as when the fit on the data fails). With B = 399 valid values, t*(5) and t*(395): interval
[Delta - t*(395) se, Delta - t*(5) se]. Verdicts at 97.5 % two-sided: "supportato" (cycle 25 less steep, upper < 0),
"opposto" (lower > 0), otherwise "non_distinguibile"; "non_valido" without verdict (counted as non-covering).

Generators: Q1 scenario 2 in full (p2f_validation.responses, AR(1) phi 0.9, kappa 0, normal noise, gamma0 24) plus the
Q1 effect term; the Gaussian working model at given parameters (used by the bootstrap).

    .venv/bin/python scripts/joy_24_25.py --selftest
    .venv/bin/python scripts/joy_24_25.py --calibrate q1s2 --reps 1000 --workers 6 --out <dir>   # resumable per outer replicate
No observed tilt is read here (the observed mode is written after the freeze).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_core as B, bq_design as W, p2f_validation as V  # noqa: E402
from sharpbl.run_p2 import T_MIN  # noqa: E402

PHASE_WINDOW = (0.12892788, 0.61999876)          # symmetric window (Codex census, 4 Dec)
C = np.array([-0.5, -0.5, 0.5, 0.5])             # cells 0 = 24N, 1 = 24S, 2 = 25N, 3 = 25S
SIN16 = math.sin(math.radians(16.0))
X_REF = np.array([math.log(12.0), 0.0, math.log(2.0), 0.5, 0.5, math.log(2.0)])
B_VALID, MAX_FAIL, ALPHA_HALF = 399, 8, 0.0125
SEED_BASE = 36_700_000                           # to be registered in docs/SEED_REGISTRY.md before the freeze
SCEN = {"q1s2": dict(kind="q1", s=2, effect=0.0), "q1s2_eff24": dict(kind="q1", s=2, effect=-2.4),
        "q1s2_eff48": dict(kind="q1", s=2, effect=-4.8), "q1s8": dict(kind="q1", s=8, effect=0.0),
        "q1s5": dict(kind="q1", s=5, effect=0.0)}
SCEN_INDEX = {k: i for i, k in enumerate(SCEN)}


# ---------------------------------------------------------------- design

def frame(window="sym"):
    d = W.design_frame()
    if window == "all":
        return d
    phase = (pd.to_datetime(d["T_REC"], format="%Y.%m.%d_%H:%M:%S_TAI") - d["cyc"].map(T_MIN)).dt.days / (365.25 * 11)
    if window == "sym":
        keep = phase.between(*PHASE_WINDOW)
    elif window == "t2":
        keep = (d["cyc"] == 25) | (phase <= PHASE_WINDOW[1])
    else:
        raise ValueError(window)
    return d[keep.to_numpy()].reset_index(drop=True)


def bq_design(d):
    t_ = d.CR.to_numpy() - d.CR.min()
    hem = (d.hemisphere.to_numpy() == "S").astype(int)
    _, fam = np.unique(d.family_id.to_numpy(), return_inverse=True)
    return B.Design(t=t_, h=hem, s=d.sinlat.to_numpy(), a=d.A_monthly.to_numpy() - 1.0, lphi=np.log10(d.phi.to_numpy() / 1e21),
                    cell=(d.cyc.to_numpy() == 25).astype(int) * 2 + hem, fam=fam, n_t=int(t_.max()) + 1, n_cell=4, with_beta=False)


# ---------------------------------------------------------------- fit and interval

def fit_once(dsg, y, x0):
    try:
        r = minimize(lambda x: -B.log_post(dsg, x, y), x0, method="L-BFGS-B")
        if not (r.success and np.isfinite(r.x).all()):
            return None
        _, st, cov = B.loglik(dsg, r.x, y, return_post=True)
        delta, var = float(C @ st[:4]), float(C @ cov[:4, :4] @ C)
        if not (math.isfinite(delta) and math.isfinite(var) and var > 0):
            return None
        return dict(x=r.x, k=np.asarray(st[:4], float), delta=delta, se=math.sqrt(var))
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        return None


def fit(dsg, y, start, retry_seed):
    """Up to 3 attempts from fixed starts: start, X_REF (or X_REF + 0.5 if start is X_REF), start + N(0, 0.3^2)."""
    alt = X_REF + 0.5 if np.array_equal(start, X_REF) else X_REF
    perturbed = start + 0.3 * np.random.default_rng(retry_seed).standard_normal(len(start))
    for x0 in (start, alt, perturbed):
        f = fit_once(dsg, y, np.asarray(x0, float))
        if f is not None:
            return f
    return None


def simulate_model(dsg, x, k, rng):
    """Gaussian working model (M0) at sampling coordinates x and cell slopes k."""
    p = B.unpack(dsg, x)
    L = np.linalg.cholesky(np.array([[1.0, p["kappa"]], [p["kappa"], 1.0]]) * p["sigma_x"] ** 2)
    u = np.zeros((dsg.n_t, 2))
    u[0] = L @ rng.standard_normal(2)
    a = math.sqrt(1.0 - p["phi"] ** 2)
    for t in range(1, dsg.n_t):
        u[t] = p["phi"] * u[t - 1] + a * (L @ rng.standard_normal(2))
    b = p["sigma_f"] * rng.standard_normal(int(dsg.fam.max()) + 1)
    return k[dsg.cell] * dsg.s + u[dsg.t, dsg.h] + b[dsg.fam] + p["sigma0"] * np.exp(p["q"] * dsg.lphi) * rng.standard_normal(dsg.n)


def order_indices(b_valid=B_VALID, alpha_half=ALPHA_HALF):
    k = (b_valid + 1) * alpha_half
    if abs(k - round(k)) > 1e-9 or round(k) < 1:
        raise ValueError("(B + 1) * alpha/2 must be a positive integer")
    k = int(round(k))
    return k - 1, b_valid - k                          # 0-based: t*(k) and t*(B + 1 - k)


def interval(dsg, y, seed, b_valid=B_VALID, max_fail=MAX_FAIL, fit_fn=None, sim_fn=None):
    """Procedure of §3 on response y. seed fixes all bootstrap draws (SeedSequence((seed, 1)))."""
    fit_fn = fit_fn or fit
    sim_fn = sim_fn or simulate_model
    f0 = fit_fn(dsg, y, X_REF, seed * 7 + 3)
    if f0 is None:
        return dict(status="non_valido", reason="fit_on_data", verdict="non_valido")
    rng = np.random.default_rng(np.random.SeedSequence((seed, 1)))
    ts, fails, draws = [], 0, 0
    while len(ts) < b_valid:
        yb = sim_fn(dsg, f0["x"], f0["k"], rng)
        draws += 1
        fb = fit_fn(dsg, yb, f0["x"], seed * 7 + 5 + draws)
        if fb is None:
            fails += 1
            if fails > max_fail:
                return dict(status="non_valido", reason="bootstrap_failures", verdict="non_valido", delta=f0["delta"],
                            se=f0["se"], fails=fails, valid=len(ts))
            continue
        ts.append((fb["delta"] - f0["delta"]) / fb["se"])
    ts = np.sort(ts)
    i_lo, i_hi = order_indices(b_valid)
    lo, hi = f0["delta"] - ts[i_hi] * f0["se"], f0["delta"] - ts[i_lo] * f0["se"]
    verdict = "supportato" if hi < 0 else "opposto" if lo > 0 else "non_distinguibile"
    return dict(status="valido", verdict=verdict, delta=f0["delta"], se=f0["se"], lo=float(lo), hi=float(hi), fails=fails,
                valid=len(ts), psi=[float(v) for v in f0["x"]], k=[float(v) for v in f0["k"]])


# ---------------------------------------------------------------- generators and calibration

def generate(d, scen, rng):
    spec = SCEN[scen]
    if spec["kind"] == "q1":                          # = hmi_followups.gen_q1(d, s, rng, effect)
        g = V.responses(d, spec["s"], rng, 0.0)["gamma"].to_numpy()
        return g + spec["effect"] * d["sinlat"].to_numpy() * (d["cyc"].to_numpy() == 25)
    raise ValueError(scen)


def true_delta(scen):
    """True contrast of the generator: the Q1 effect acts on both cycle-25 cells, so Delta = effect."""
    return SCEN[scen]["effect"]


_G = {}


def _init(window):
    _G["d"] = frame(window)
    _G["dsg"] = bq_design(_G["d"])


def outer(args):
    scen, k, b_valid = args
    seed = SEED_BASE + 10_000 * SCEN_INDEX[scen] + k
    y = generate(_G["d"], scen, np.random.default_rng(seed))
    t0 = time.time()
    res = interval(_G["dsg"], y, seed, b_valid=b_valid)
    res.update(scen=scen, rep=k, seed=seed, true=true_delta(scen), seconds=time.time() - t0)
    if res["status"] == "valido":
        res["covers"] = bool(res["lo"] <= res["true"] <= res["hi"])
    else:
        res["covers"] = False
    return res


CODE = ("scripts/joy_24_25.py", "python/sharpbl/bq_core.py", "python/sharpbl/bq_design.py", "python/sharpbl/p2f_validation.py",
        "python/sharpbl/run_p2.py")


def manifest(scen, reps, window, b_valid, rep0):
    """Everything that defines a calibration series; a resume is accepted only with an identical manifest (Codex review)."""
    return dict(scen=scen, spec=SCEN[scen], reps=reps, rep0=rep0, window=window, phase_window=list(PHASE_WINDOW),
                b_valid=b_valid, max_fail=MAX_FAIL, alpha_half=ALPHA_HALF, seed_base=SEED_BASE, scen_index=SCEN_INDEX[scen],
                code_sha256={c: hashlib.sha256((ROOT / c).read_bytes()).hexdigest() for c in CODE},
                sample_keys_sha256=W.keys_sha256(frame(window)), sample_n=int(len(frame(window))))


def row_problems(r, man):
    """Per-replicate checks against the manifest (Codex re-check): ID in range, scenario, expected seed, window, declared B,
    and internal consistency (a valid interval holds exactly B valid statistics and <= MAX_FAIL failures; an invalid one
    has a known reason)."""
    probs = []
    k = r.get("rep")
    if not (isinstance(k, int) and man["rep0"] <= k < man["rep0"] + man["reps"]):
        return ["id"]
    if r.get("scen") != man["scen"]:
        probs.append("scen")
    if r.get("seed") != man["seed_base"] + 10_000 * man["scen_index"] + k:
        probs.append("seed")
    if r.get("window") != man["window"] or r.get("b_valid") != man["b_valid"]:
        probs.append("config")
    if r.get("status") == "valido":
        if not (r.get("valid") == man["b_valid"] and isinstance(r.get("fails"), int) and 0 <= r["fails"] <= man["max_fail"]
                and r.get("verdict") in ("supportato", "opposto", "non_distinguibile")):
            probs.append("valid_interval")
    elif r.get("status") == "non_valido":
        if not (r.get("reason") in ("fit_on_data", "bootstrap_failures") and r.get("verdict") == "non_valido"):
            probs.append("invalid_interval")
    else:
        probs.append("status")
    return probs


def calibrate(scen, reps, workers, out, window="sym", b_valid=B_VALID, rep0=0):
    import multiprocessing as mp
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    man, mpath, path = manifest(scen, reps, window, b_valid, rep0), out / f"MANIFEST_{scen}.json", out / f"REPS_{scen}.jsonl"
    if mpath.exists():
        if json.loads(mpath.read_text()) != man:
            raise SystemExit(f"resume refused: {mpath} differs from this configuration/code (new output folder needed)")
    elif path.exists():
        raise SystemExit(f"resume refused: {path} exists without a manifest")
    else:
        mpath.write_text(json.dumps(man, indent=1) + "\n")
    expected = set(range(rep0, rep0 + reps))           # rep0 > 0 only for the cost test (seeds disjoint from 0-999)
    done = set()
    if path.exists():
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        done = {r["rep"] for r in rows if not row_problems(r, man)}
    todo = [(scen, k, b_valid) for k in sorted(expected - done)]
    print(f"{time.strftime('%F %T')} {scen}: {len(done)} done, {len(todo)} to do, workers {workers}", flush=True)
    with mp.get_context("fork").Pool(workers, initializer=_init, initargs=(window,)) as pool, path.open("a") as fh:
        for res in pool.imap_unordered(outer, todo):
            res.update(b_valid=b_valid, window=window)
            fh.write(json.dumps(res) + "\n")
            fh.flush()
    return summarize(path, man)


def summarize(path, man):
    """Verdict counts on EXACTLY the expected outer IDs: every ID once, same B and window; otherwise incomplete."""
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    expected = set(range(man["rep0"], man["rep0"] + man["reps"]))
    ids = [r.get("rep") for r in rows]
    bad = [r.get("rep") for r in rows if row_problems(r, man) and r.get("rep") in expected]
    complete = sorted(ids) == sorted(expected) and len(ids) == len(set(ids)) and not bad
    R = pd.DataFrame([r for r in rows if r.get("rep") in expected and not row_problems(r, man)])
    s = dict(complete=bool(complete), n=len(R), expected=len(expected), duplicates=len(ids) - len(set(ids)), foreign=len(set(ids) - expected),
             wrong_config=len(bad))
    if len(R):
        s.update(supportato=int((R.verdict == "supportato").sum()), opposto=int((R.verdict == "opposto").sum()),
                 non_valido=int((R.status == "non_valido").sum()), covers=int(R.covers.sum()), median_seconds=float(R.seconds.median()),
                 bootstrap_failures=int(R.get("fails", pd.Series(0)).fillna(0).sum()))
        s["false_total"] = s["supportato"] + s["opposto"] if float(R.true.iloc[0]) == 0.0 else None
    return s


# ---------------------------------------------------------------- selftest (synthetic only)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    d = frame("sym")
    cells = d.groupby(["cyc", "hemisphere"]).size().to_dict()
    ok("symmetric window = Codex census (2187 HARP; 24N 503, 24S 508, 25N 590, 25S 586)",
       len(d) == 2187 and cells == {(24, "N"): 503, (24, "S"): 508, (25, "N"): 590, (25, "S"): 586}, f"{len(d)} {cells}")
    dsg = bq_design(d)
    ok("cell index: 0 = 24N, 1 = 24S, 2 = 25N, 3 = 25S",
       np.array_equal(dsg.cell, 2 * (d.cyc.to_numpy() == 25) + (d.hemisphere.to_numpy() == "S")))
    ok("order statistics: B = 399 -> 5th and 395th (0-based 4, 394); B = 79 -> 1st and 79th", order_indices(399) == (4, 394)
       and order_indices(79) == (0, 78))
    # replacement rule with a fake fit: data fit ok, then a fixed pattern of bootstrap failures
    calls = {"n": 0}

    def fake_fit_factory(fail_set):
        def fake_fit(dsg_, y_, start, seed_):
            calls["n"] += 1
            i = calls["n"] - 1                         # 0 = data fit, then bootstrap draws 1, 2, ...
            if i in fail_set:
                return None
            return dict(x=X_REF, k=np.zeros(4), delta=0.0 if i == 0 else 0.01 * (i % 7 - 3), se=1.0)
        return fake_fit
    fake_sim = lambda dsg_, x, k, rng: np.zeros(1)  # noqa: E731
    calls["n"] = 0
    r8 = interval(dsg, None, 1, b_valid=79, fit_fn=fake_fit_factory(set(range(1, 9))), sim_fn=fake_sim)
    calls["n"] = 0
    r9 = interval(dsg, None, 1, b_valid=79, fit_fn=fake_fit_factory(set(range(1, 10))), sim_fn=fake_sim)
    calls["n"] = 0
    r0 = interval(dsg, None, 1, b_valid=79, fit_fn=fake_fit_factory({0}), sim_fn=fake_sim)
    ok("replacement: 8 definitive failures replaced (79 valid kept); the 9th makes the interval invalid; data-fit failure invalid",
       r8["status"] == "valido" and r8["valid"] == 79 and r8["fails"] == 8 and r9["status"] == "non_valido"
       and r9["reason"] == "bootstrap_failures" and r0["reason"] == "fit_on_data", f"{r8.get('fails')} {r9['status']} {r0['reason']}")
    # working-model simulator and fit: over 20 replicates (one replicate alone can be unusual: seed 11 gives phi-hat 0.74
    # at the same maximum from three starts) phi-hat and the standardised contrast behave as expected
    xt = np.array([math.log(15.0), -0.3, math.log(8.0), math.atanh(0.9), math.atanh(0.5), math.log(3.0)])
    kt = np.array([30.0, 30.0, 34.0, 34.0])
    fits = [fit(dsg, simulate_model(dsg, xt, kt, np.random.default_rng(100 + r)), X_REF, r) for r in range(20)]
    conv = all(f is not None for f in fits)
    ph = np.array([math.tanh(f["x"][3]) for f in fits]) if conv else np.array([np.nan])
    z = np.array([(f["delta"] - 4.0) / f["se"] for f in fits]) if conv else np.array([np.nan])
    ok("working model, 20 replicates: all converge; mean phi-hat within 0.05 of 0.9; standardised contrast mean within "
       "+-0.5 and SD in [0.6, 1.4]", conv and abs(ph.mean() - 0.9) < 0.05 and abs(z.mean()) < 0.5 and 0.6 <= z.std() <= 1.4,
       f"phi-hat mean {ph.mean():.3f} (min {ph.min():.3f}); z mean {z.mean():.2f}, SD {z.std():.2f}")
    # Q1 scenario 2 generator reproduces hmi_followups.gen_q1 exactly (same seed, same design)
    import importlib.util
    spec = importlib.util.spec_from_file_location("hf", ROOT / "scripts/hmi_followups.py")
    hf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hf)
    g1 = generate(d, "q1s2_eff24", np.random.default_rng(5))
    g2 = hf.gen_q1(d, 2, np.random.default_rng(5), effect=-2.4)
    ok("Q1 scenario 2 generator identical to hmi_followups.gen_q1 (with the -2.4 effect)", np.array_equal(g1, g2))
    # one full interval on a Q1 scenario 2 null replicate with B = 79 (timing and validity)
    t0 = time.time()
    y = generate(d, "q1s2", np.random.default_rng(SEED_BASE + 9_999))
    r = interval(dsg, y, SEED_BASE + 9_999, b_valid=79)
    ok("Q1 scenario 2 null replicate: valid interval with B = 79 (timing only)", r["status"] == "valido",
       f"Delta {r.get('delta', float('nan')):.2f} [{r.get('lo', float('nan')):.2f}, {r.get('hi', float('nan')):.2f}], "
       f"{r.get('verdict')}, failures {r.get('fails')}, {time.time() - t0:.1f} s")
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        m = manifest("q1s2", 3, "sym", 79, 7000)
        Path(td, "MANIFEST_q1s2.json").write_text(json.dumps(m))
        refused = False
        try:
            calibrate("q1s2", 3, 1, td, "sym", 399, 7000)               # same folder, different B
        except SystemExit:
            refused = True
        def row(k, b=79, w="sym", valid=None, scen="q1s2", seed=None):
            return dict(rep=k, scen=scen, seed=SEED_BASE + 10_000 * SCEN_INDEX["q1s2"] + k if seed is None else seed, status="valido",
                        verdict="non_distinguibile", covers=True, seconds=1.0, true=0.0, fails=0, valid=b if valid is None else valid,
                        b_valid=b, window=w)
        Path(td, "REPS_q1s2.jsonl").write_text("\n".join(json.dumps(r) for r in [row(7000), row(7001), row(7001), row(7002, 399), row(9999)]))
        s_bad = summarize(Path(td, "REPS_q1s2.jsonl"), m)
        m399 = dict(m, b_valid=399)                                         # Codex case: declares 399, holds 79, wrong scenario and seed
        codex_case = row_problems(row(7000, b=399, valid=79, scen="q1s8", seed=123), m399)
        Path(td, "REPS_q1s2.jsonl").write_text("\n".join(json.dumps(row(k)) for k in (7000, 7001, 7002)))
        s_ok = summarize(Path(td, "REPS_q1s2.jsonl"), m)
    ok("resume: a different configuration in the same folder is refused; verdicts only on exactly the expected IDs (duplicate, "
       "foreign ID and wrong B -> incomplete)", refused and not s_bad["complete"] and s_bad["duplicates"] == 1 and s_bad["foreign"] == 1
       and s_bad["wrong_config"] == 1 and s_ok["complete"] and s_ok["n"] == 3
       and set(codex_case) == {"scen", "seed", "valid_interval"} and "sample_keys_sha256" in m and m["sample_n"] == 2187,
       f"refused {refused}; bad {s_bad}; ok {s_ok['complete']}; Codex case {codex_case}")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--calibrate", choices=list(SCEN))
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--b-valid", type=int, default=B_VALID)
    ap.add_argument("--window", default="sym", choices=["sym", "t2"])
    ap.add_argument("--out")
    ap.add_argument("--rep0", type=int, default=0, help="first outer replicate (cost test only: 5000, disjoint from 0-999)")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    print(json.dumps(calibrate(a.calibrate, a.reps, a.workers, a.out, a.window, a.b_valid, a.rep0), indent=1))
