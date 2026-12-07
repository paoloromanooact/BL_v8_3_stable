"""3e production calibration: every scenario of tilt_3e_prepost.SCENARIOS x R replicates, resumable per replicate.

tilt_3e_prepost.py is imported UNCHANGED (data without tilt, perturbation, pairing, simulation, bootstrap); this script
only runs replicate() over a fixed grid, checkpoints each replicate and summarises. No observed tilt is read.

- Grid: the 23 scenarios in the order of SCENARIOS, replicates 0..R-1 (R = 2500 in production), B = B_CAL = 399.
- Seeds: common random numbers, default_rng(SEED_3E + r) for replicate r in EVERY scenario (as in the 3a), so the
  scenarios are paired by r (the draws align only partly: their number depends on the scenario and the support);
  production 36_820_000-36_822_499; the selftest of this runner uses 36_829_500 + r (the dry run of tilt_3e_prepost now
  uses 36_829_000 + r; before the move it used 36_779_000 + r; Codex's resume test 2026120701 + 100 i + r).
- Manifest (MANIFEST.json): code SHA-256 (tilt_3e_prepost, tilt_within_harp, this runner), epoch table SHA, census
  identity, noise parameters, USFLUX/P1 jitter, design hash, B, R, scenarios with their specs, seed rule. A resume with a
  different manifest is refused (new output folder needed).
- Checkpoint: one JSON line per replicate in REPS.jsonl, written with flush + fsync. On resume an incomplete last line
  (no newline: interrupted write) is cut and logged; every other line must parse and match the manifest (scenario in the
  grid, replicate in range, seed = SEED_3E + r, no duplicate), otherwise the resume is refused.
- Summary (SUMMARY.json, SUMMARY.csv), per scenario and per interval level (family, cluster, and the wide-support
  subsets): replicates done and expected, invalid share (with reasons); zero excluded (lo > 0 or hi < 0, per side) kept
  apart from the coverage of the structural target struct_perturbed (lo <= target <= hi); bias of the estimate against
  that target in degrees with its Monte Carlo SE; mean structural target; Wilson 95 % interval for every proportion;
  seconds per replicate. Counts only on exactly the expected (scenario, replicate) IDs; complete = every ID once.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_calibrate.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_calibrate.py --run --reps 2500 --workers 4 --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_calibrate.py --summarize --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import resource
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tilt_3e_prepost as T  # noqa: E402  (imported unchanged)

THIS = "scripts/tilt_3e_calibrate.py"
CODE = ("scripts/tilt_3e_prepost.py", "scripts/tilt_within_harp.py", THIS)
SEED_SELFTEST = T.SEED_3E + 9_500
ST_REPS = 40                                      # selftest grid: 3 scenarios x 40 replicates
LEVELS = ("family", "cluster", "family_wide", "cluster_wide")
_G = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def setup():
    """Design without tilt, census identity, noise and jitter (once per process)."""
    if _G:
        return _G
    if sha(T.EPOCHS) != T.EPOCHS_SHA:
        raise SystemExit("epoch table differs from its SHA")
    e, hourly, tm = T.build()
    c, _, _ = T.census(e, tm)
    if any(c[k] != v for k, v in T.EXPECTED.items()):
        raise SystemExit(f"census identity failed: {c}")
    npar, jit = T.noise_params(), T.flux_noise(hourly)
    design = hashlib.sha256(e.to_csv(index=False).encode() + hourly.to_csv(index=False).encode()).hexdigest()
    clean = {s: T.struct_clean(e, tm, npar, s) for s in T.SCENARIOS}
    _G.update(e=e, hourly=hourly, tm=tm, npar=npar, jit=jit, census=c, design=design, struct_clean=clean)
    return _G


def plain(o):
    """JSON-plain copy (numpy scalars -> Python)."""
    return json.loads(json.dumps(o, default=lambda v: v.item() if hasattr(v, "item") else str(v)))


def manifest(reps, seed_base, scenarios, b):
    g = setup()
    return plain(dict(code_sha256={c: sha(ROOT / c) for c in CODE}, epochs_sha256=T.EPOCHS_SHA,
                inputs_sha256={str(p.relative_to(ROOT)): sha(p) for p in (T.ANCHORS_3A, T.RESULT)}, census=g["census"], noise=g["npar"],
                jitter_usflux_dex=g["jit"], jitter_p1_dex=g["jit"], design_sha256=g["design"], B=b, reps=reps,
                seed_rule="default_rng(seed_base + r), common to all scenarios", seed_base=seed_base,
                scenarios={s: T.SCENARIOS[s] for s in scenarios}, struct_clean={s: g["struct_clean"][s] for s in scenarios}))


def one(task):
    scen, r, seed_base, b = task
    g = setup()
    o = T.replicate(g["e"], g["hourly"], g["tm"], g["npar"], g["jit"], g["jit"], scen, seed_base + r, B=b)
    o["rep"] = r
    return o


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _interval_ok(b, est=None):
    """An interval dict: finite est, lo <= est <= hi, finite percentile bounds and SE >= 0, at least one group."""
    return (isinstance(b, dict) and all(_num(b.get(k)) for k in ("est", "lo", "hi", "plo", "phi", "se")) and b["lo"] <= b["est"] <= b["hi"]
            and b["se"] >= 0 and isinstance(b.get("groups"), int) and b["groups"] >= 1 and (est is None or b["est"] == est))


def row_problems(o, man, expected):
    p = []
    if (o.get("scen"), o.get("rep")) not in expected:
        return ["id"]
    if o.get("seed") != man["seed_base"] + o["rep"]:
        p.append("seed")
    if o.get("status") == "non_valido":
        if not (isinstance(o.get("reason"), str) and o["reason"]):
            p.append("reason")
    elif o.get("status") == "valido":
        if not (_num(o.get("est")) and _num(o.get("struct_perturbed")) and isinstance(o.get("n_wide"), int)):
            p.append("fields")
        for lev in ("family", "cluster"):
            if not _interval_ok(o.get(lev), o.get("est")):
                p.append(lev)
            w = f"{lev}_wide"
            u = o.get(f"{w}_unavailable")
            if w in o:
                if f"{w}_unavailable" in o or not (_interval_ok(o[w]) and _num(o.get("struct_perturbed_wide"))):
                    p.append(w)
            elif not (isinstance(u, str) and u.strip()):
                p.append(w)
    else:
        p.append("status")
    return p


def read_rows(path, man, expected, log=print, repair=False):
    """Rows of REPS.jsonl. An incomplete last line (interrupted write) is cut only when repair=True (the resume, the only
    writer); otherwise (summaries, possibly while the run writes) it is ignored and the file is not touched. Anything
    else wrong refuses."""
    if not path.exists():
        return []
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        cut = raw.rfind(b"\n") + 1
        if repair:
            log(f"incomplete last line ({len(raw) - cut} bytes) cut")
            with path.open("r+b") as fh:
                fh.truncate(cut)
        raw = raw[:cut]
    rows, seen = [], set()
    for i, line in enumerate(raw.decode().splitlines()):
        o = json.loads(line)
        p = row_problems(o, man, expected)
        key = (o.get("scen"), o.get("rep"))
        if p or key in seen:
            raise SystemExit(f"resume refused: line {i + 1} {key} {p or 'duplicate'}")
        seen.add(key)
        rows.append(o)
    return rows


def run(out, reps, workers, seed_base=T.SEED_3E, scenarios=None, b=T.B_CAL, log=print):
    import multiprocessing as mp
    scenarios = list(scenarios or T.SCENARIOS)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    man = manifest(reps, seed_base, scenarios, b)
    mpath, path = out / "MANIFEST.json", out / "REPS.jsonl"
    if mpath.exists():
        if json.loads(mpath.read_text()) != man:
            raise SystemExit(f"resume refused: {mpath} differs from this configuration/code (new output folder needed)")
    elif path.exists():
        raise SystemExit(f"resume refused: {path} exists without a manifest")
    else:
        mpath.write_text(json.dumps(man, indent=1) + "\n")
    expected = {(s, r) for s in scenarios for r in range(reps)}
    done = {(o["scen"], o["rep"]) for o in read_rows(path, man, expected, log, repair=True)}
    todo = [(s, r, seed_base, b) for s in scenarios for r in range(reps) if (s, r) not in done]
    log(f"{time.strftime('%F %T')} {len(done)} done, {len(todo)} to do, workers {workers}")
    t0, n = time.time(), 0
    with mp.get_context("fork").Pool(workers, initializer=setup) as pool, path.open("a") as fh:
        for o in pool.imap(one, todo, chunksize=4):
            fh.write(json.dumps(plain(o), allow_nan=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
            n += 1
            if n % 2500 == 0:
                log(f"{time.strftime('%F %T')} {len(done) + n}/{len(expected)} ({(time.time() - t0) / n:.3f} s per replicate)")
    s = summarize(out)
    log(f"{time.strftime('%F %T')} complete {s['complete']}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20:.2f} GiB")
    return s


def wilson(k, n):
    if n == 0:
        return [float("nan")] * 2
    z, p = 1.959963984540054, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


def _mean_se(v):
    v = np.asarray(v, float)
    return (float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else None) if len(v) else (None, None)


def summarize(out):
    """Per scenario and interval level. Target = struct_perturbed (struct_perturbed_wide for the *_wide levels). Zero
    exclusions per side (rates, Wilson) kept apart from target coverage; power in the expected side for level != 0;
    estimate, target and bias (= geometric/measurement distortion when the level is 0) with Monte Carlo SE; struct_clean
    from the manifest; unavailability of each level with reasons (also when no interval exists)."""
    out = Path(out)
    man = json.loads((out / "MANIFEST.json").read_text())
    scenarios, reps = list(man["scenarios"]), man["reps"]
    expected = {(s, r) for s in scenarios for r in range(reps)}
    rows = read_rows(out / "REPS.jsonl", man, expected, log=lambda m: None, repair=False)
    by = {s: [o for o in rows if o["scen"] == s] for s in scenarios}
    res, flat = dict(complete=len(rows) == len(expected), done=len(rows), expected=len(expected), scenarios={}), []
    for s in scenarios:
        R = by[s]
        val = [o for o in R if o["status"] == "valido"]
        level = man["scenarios"][s].get("level", 0.0)
        reasons = pd.Series([o["reason"] for o in R if o["status"] != "valido"], dtype=object).value_counts().to_dict()
        sc = dict(level=level, struct_clean=man["struct_clean"][s], done=len(R), expected=reps, invalid=len(R) - len(val),
                  invalid_reasons=reasons, invalid_share_ci95=wilson(len(R) - len(val), len(R)),
                  seconds_mean=float(np.mean([sum(v for k, v in o.items() if k.startswith("sec_")) for o in R])) if R else None,
                  usable_mean=float(np.mean([o["usable"] for o in R])) if R else None, levels={})
        for lev in LEVELS:
            wide = lev.endswith("_wide")
            tkey = "struct_perturbed_wide" if wide else "struct_perturbed"
            V = [(o, o[lev]) for o in val if lev in o]
            unav = pd.Series([o.get(f"{lev}_unavailable") for o in val if lev not in o], dtype=object).value_counts().to_dict()
            n = len(V)
            L = dict(valid_replicates=len(val), n=n, unavailable=len(val) - n, unavailable_reasons=unav)
            if n:
                lo, hi = np.array([b["lo"] for _, b in V]), np.array([b["hi"] for _, b in V])
                est = np.array([b["est"] for _, b in V])
                t = np.array([o[tkey] for o, _ in V])
                up, down, cov = int((lo > 0).sum()), int((hi < 0).sum()), int(((lo <= t) & (t <= hi)).sum())
                (em, ese), (tm_, tse), (bm, bse) = _mean_se(est), _mean_se(t), _mean_se(est - t)
                L.update(target=tkey, zero_excluded_pos=up, zero_excluded_pos_share=up / n, zero_excluded_pos_ci95=wilson(up, n),
                         zero_excluded_neg=down, zero_excluded_neg_share=down / n, zero_excluded_neg_ci95=wilson(down, n),
                         zero_excluded=up + down, zero_excluded_share=(up + down) / n, zero_excluded_ci95=wilson(up + down, n),
                         power_expected_side=(up / n if level > 0 else down / n) if level != 0 else None,
                         covers_target=cov, coverage=cov / n, coverage_ci95=wilson(cov, n),
                         est_mean=em, est_mcse=ese, target_mean=tm_, target_mcse=tse, bias_deg=bm, bias_mcse=bse,
                         est_sd=float(est.std(ddof=1)) if n > 1 else None)
            sc["levels"][lev] = L
            row = dict(scenario=s, level_deg=level, struct_clean=sc["struct_clean"], interval=lev, done=len(R), invalid=sc["invalid"])
            for k, v in L.items():
                if isinstance(v, list):
                    row[k + "_lo"], row[k + "_hi"] = v
                elif not isinstance(v, dict):
                    row[k] = v
            row["unavailable_reasons"] = json.dumps(unav)
            flat.append(row)
        res["scenarios"][s] = sc
    (out / "SUMMARY.json").write_text(json.dumps(res, indent=1) + "\n")
    pd.DataFrame(flat).to_csv(out / "SUMMARY.csv", index=False)
    return res


# ---------------------------------------------------------------- selftest (synthetic, no tilt)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    ok("23 scenarios in the grid; seeds common to all scenarios; production 36_820_000-36_822_499 disjoint from the selftest "
       "(36_829_500-36_829_539), the dry run (36_829_000+), P1-activity (36_770_000-36_799_999), 3a (36_800_000-36_800_999) and "
       "the flux-LON draft (36_810_000-36_810_999)", len(T.SCENARIOS) == 23 and T.SEED_3E == 36_820_000
       and T.SEED_3E + 2499 < T.SEED_3E + 9_000 < SEED_SELFTEST < 36_830_000, len(T.SCENARIOS))
    ok("Wilson interval: 50/100 -> [0.404, 0.596]", np.allclose(wilson(50, 100), [0.4038, 0.5962], atol=1e-4), wilson(50, 100))
    scen = ["N0", "G_FB_TOp", "A6"]
    with tempfile.TemporaryDirectory(dir=ROOT / "reviews") as td:
        td = Path(td)
        resumed, clean = td / "resumed", td / "clean"
        cmd = [sys.executable, "-u", __file__, "--_worker"]
        # real interruption: SIGTERM to the whole runner after the 4th replicate line is on disk
        with subprocess.Popen(cmd + [str(resumed)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True) as p:
            path = resumed / "REPS.jsonl"
            t0 = time.time()
            while time.time() - t0 < 600 and not (path.exists() and path.read_text().count("\n") >= 4):
                time.sleep(0.2)
            os.killpg(p.pid, signal.SIGTERM)
            rc = p.wait(timeout=60)
        n_before = path.read_text().count("\n")
        with path.open("a") as fh:                       # an interrupted write: half a line without newline
            fh.write('{"scen": "A6", "rep": 2, "seed"')
        before = path.read_bytes()[: path.read_bytes().rfind(b"\n") + 1]
        out2 = subprocess.run(cmd + [str(resumed)], capture_output=True, text=True)
        after = path.read_bytes()
        out3 = subprocess.run(cmd + [str(clean)], capture_output=True, text=True)
        strip = lambda o: {k: v for k, v in o.items() if not k.startswith("sec_")}  # noqa: E731
        A = {(o["scen"], o["rep"]): strip(o) for o in map(json.loads, (resumed / "REPS.jsonl").read_text().splitlines())}
        Bc = {(o["scen"], o["rep"]): strip(o) for o in map(json.loads, (clean / "REPS.jsonl").read_text().splitlines())}
        ok("real SIGTERM to the runner mid-run (>= 4 and fewer than all replicates on disk); restart cuts the half line, keeps the saved lines byte "
           "for byte and completes", rc != 0 and n_before >= 4 and after.startswith(before) and "cut" in out2.stdout
           and n_before < 3 * ST_REPS and out2.returncode == 0 and len(A) == 3 * ST_REPS,
           f"rc {rc}, saved {n_before} of {3 * ST_REPS}, restart rc {out2.returncode}, rows {len(A)}")
        ok("resumed run = uninterrupted run, every replicate (times excluded)", out3.returncode == 0 and A == Bc,
           f"{sum(A.get(k) == v for k, v in Bc.items())}/{len(Bc)}")
        refused = subprocess.run(cmd + [str(resumed), "--_b", "199"], capture_output=True, text=True)
        ok("resume with a different manifest (B) refused", refused.returncode != 0 and "resume refused" in (refused.stdout + refused.stderr))
        s = summarize(clean)
        ok("summary: complete, 3 scenarios x 40 replicates, coverage and zero exclusions counted on valid replicates",
           s["complete"] and s["done"] == 3 * ST_REPS and all(s["scenarios"][x]["done"] == ST_REPS for x in scen)
           and all(0 <= L.get("covers_target", 0) <= L["n"] and L["n"] + L["unavailable"] == L["valid_replicates"]
                   for x in scen for L in s["scenarios"][x]["levels"].values()),
           {x: {k: s["scenarios"][x]["levels"]["family"].get(k) for k in ("n", "zero_excluded", "covers_target")} for x in scen})
        man = json.loads((clean / "MANIFEST.json").read_text())
        rows = [json.loads(line) for line in (clean / "REPS.jsonl").read_text().splitlines()]
        w = [o for o in rows if "family_wide" in o]
        tw = s["scenarios"]["A6"]["levels"]["family_wide"]
        ok("manifest pins ANCORE.json and the noise RESULT.json and holds struct_clean; *_wide levels use the wide-subset target",
           set(man["inputs_sha256"]) == {str(T.ANCHORS_3A.relative_to(ROOT)), str(T.RESULT.relative_to(ROOT))}
           and set(man["struct_clean"]) == set(scen) and tw.get("target") == "struct_perturbed_wide" and len(w) > 0
           and abs(tw["target_mean"] - np.mean([o["struct_perturbed_wide"] for o in w if o["scen"] == "A6"])) < 1e-12,
           f"A6 wide target {tw.get('target_mean')}, all-pairs target {s['scenarios']['A6']['levels']['family'].get('target_mean')}; "
           f"struct_clean {man['struct_clean']}")
        bad_rows = {"lo > est": dict(rows[0], family=dict(rows[0]["family"], lo=rows[0]["est"] + 1)),
                    "string bound": dict(rows[0], cluster=dict(rows[0]["cluster"], hi="x")),
                    "wide and unavailable": dict(rows[0], family_wide_unavailable="x", family_wide=rows[0].get("family_wide", rows[0]["family"])),
                    "unavailable null": dict({k: v for k, v in rows[0].items() if k != "family_wide"}, family_wide_unavailable=None),
                    "unavailable empty": dict({k: v for k, v in rows[0].items() if k != "family_wide"}, family_wide_unavailable=" "),
                    "non_valido without reason": dict(rows[0], status="non_valido", reason=""),
                    "est missing": {k: v for k, v in rows[0].items() if k != "est"}}
        exp = {(o["scen"], o["rep"]) for o in rows}
        caught = [k for k, o in bad_rows.items() if row_problems(o, man, exp)]
        ok("malformed rows refused (bound above the estimate, non-numeric bound, interval and unavailability together, "
           "unavailability null or empty, invalid without reason, missing estimate)", caught == list(bad_rows) and not row_problems(rows[0], man, exp), caught)
        path_c = clean / "REPS.jsonl"
        with path_c.open("a") as fh:
            fh.write('{"scen": "N0", "rep"')
        b0 = path_c.read_bytes()
        s2 = summarize(clean)
        ok("summary while a line is being written: the half line is ignored and the checkpoint is NOT modified",
           path_c.read_bytes() == b0 and s2["done"] == 3 * ST_REPS)
        path_c.write_bytes(b0[: b0.rfind(b"\n") + 1])
        dup = clean / "REPS.jsonl"
        dup.write_text(dup.read_text() + dup.read_text().splitlines()[0] + "\n")
        try:
            summarize(clean)
            dup_ok = False
        except SystemExit:
            dup_ok = True
        ok("a duplicate replicate line is refused", dup_ok)
        secs = [s["scenarios"][x]["seconds_mean"] for x in scen]
        print("seconds per replicate (N0, G_FB_TOp, A6):", [round(v, 3) for v in secs])
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def _worker(out, b):
    s = run(out, ST_REPS, 2, SEED_SELFTEST, ["N0", "G_FB_TOp", "A6"], b, log=lambda m: print(m, flush=True))
    sys.exit(0 if s["complete"] else 1)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--_worker":
        _worker(sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[3] == "--_b" else T.B_CAL)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true")
    g.add_argument("--summarize", action="store_true")
    ap.add_argument("--reps", type=int, default=2500)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.out:
        sys.exit("--out required")
    if a.summarize:
        print(json.dumps(summarize(a.out)["complete"]))
        sys.exit(0)
    s = run(a.out, a.reps, a.workers, log=lambda m: print(m, flush=True))
    sys.exit(0 if s["complete"] else 1)
