"""Joy 24-25, observed fit: the frozen procedure of docs/PROTOCOL_JOY_24_25.md §3 applied once to the observed HMI tilt.

The frozen code scripts/joy_24_25.py is imported UNCHANGED (fit, bootstrap-t, replacement rule, verdicts); this script
only supplies the observed response and writes the result. Gates before the response is read (--run):
- the Joy freeze receipt holds (protocol text, seed registry, frozen code, sample keys and size) and the tracked tree is
  clean (the HEAD commit is recorded);
- the critical null of §4 point 1 passed, recounted here from its replicate file (1000 distinct IDs 0-999, every row
  consistent with its manifest, false verdicts <= 30 in total and <= 17 per side, >= 965 valid covering intervals);
- the later validation series of §4 points 2-3 are complete (effects -2.4 and -4.8, D1 drift): they do not block the
  fit, the order of §4 asks that they run first.
Observed response: gamma = sign(lat) * degrees(arcsin(clip(sintilt, -1, 1))) of the P2 sample S with the activity
(sharpbl.bq_observed.observed_gamma), aligned record by record with the full design frame on (HARPNUM, T_REC) (refused
unless the ordered keys are identical), then restricted to the window by key.

Choices made after the freeze (not fixed by the protocol text, declared):
- bootstrap seeds 36_799_900 (symmetric window, main) and 36_799_901 (window T2, sensitivity of §2), registered in
  docs/SEED_REGISTRY_ADDENDUM_20261207.md; the retry seeds follow the frozen rule (seed * 7 + 3 + ...);
- per hemisphere (§1): k25 - k24 with its analytic SE at psi-hat, descriptive (the bootstrap interval is validated for
  the equal-weight Delta only);
- the concordance fits of §3 (L2 with 4 chains, MQ) are not run here: they need their own authorised jobs.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_observed.py --selftest    # synthetic only, reads no tilt
    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_observed.py --check       # gates only, reads no tilt
    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_observed.py --run --out reviews/JOY_24_25_OBSERVED_<date>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import joy_24_25 as J  # noqa: E402  (frozen code, imported unchanged)

JOY_FREEZE = ROOT / "docs/PROTOCOL_JOY_24_25_FREEZE.json"
SEED_ADDENDUM = ROOT / "docs/SEED_REGISTRY_ADDENDUM_20261207.md"
SEEDS = {"sym": 36_799_900, "t2": 36_799_901}
NULL_DIR = ROOT / "reviews/JOY_24_25_NULL_CRITICAL_20261204"
LATER = {"q1s2_eff24": ROOT / "reviews/JOY_24_25_EFFECTS_20261206/SUMMARY_q1s2_eff24.json",
         "q1s2_eff48": ROOT / "reviews/JOY_24_25_EFFECTS_20261206/SUMMARY_q1s2_eff48.json",
         "q1s2_drift24": ROOT / "reviews/JOY_24_25_DRIFT_20261206/SUMMARY_q1s2_drift24.json"}
HEMI = {"N": np.array([-1.0, 0.0, 1.0, 0.0]), "S": np.array([0.0, -1.0, 0.0, 1.0])}
THIS = "scripts/joy_24_25_observed.py"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def frozen_issues():
    """The Joy receipt still holds: protocol, seed registry, frozen code, sample keys and size."""
    rc = json.loads(JOY_FREEZE.read_text())
    files = {"docs/PROTOCOL_JOY_24_25.md": rc["sha256"], "docs/SEED_REGISTRY.md": rc["seed_registry_sha256"], **rc["code_sha256"]}
    iss = [f"frozen Joy file changed: {n}" for n, h in files.items() if sha(ROOT / n) != h]
    d = J.frame("sym")
    if J.W.keys_sha256(d) != rc["sample_keys_sha256"] or len(d) != rc["sample_n"]:
        iss.append("sample differs from the Joy receipt")
    if not SEED_ADDENDUM.exists() or not all(f"{s:_}" in SEED_ADDENDUM.read_text() for s in SEEDS.values()):
        iss.append("observed seeds not registered")
    return iss


def null_issues(null_dir=NULL_DIR):
    """Critical null of §4 point 1, recounted from its replicate file against its manifest."""
    man = json.loads((null_dir / "MANIFEST_q1s2.json").read_text())
    if not (man["scen"] == "q1s2" and man["reps"] == 1000 and man["rep0"] == 0 and man["window"] == "sym"
            and man["b_valid"] == J.B_VALID):
        return ["critical null: manifest is not q1s2, 1000 replicates from 0, symmetric window, B = 399"]
    s = J.summarize(null_dir / "REPS_q1s2.jsonl", man)
    iss = []
    if not s["complete"]:
        iss.append(f"critical null incomplete: {s}")
    elif not (s["false_total"] <= 30 and s["supportato"] <= 17 and s["opposto"] <= 17 and s["covers"] >= 965):
        iss.append(f"critical null failed: {s}")
    return iss


def later_issues(paths=LATER):
    iss = []
    for scen, p in paths.items():
        if not p.exists() or not json.loads(p.read_text()).get("complete"):
            iss.append(f"validation series not complete: {scen}")
    return iss


def tree_issues():
    st = git("status", "--porcelain", "--untracked-files=no")
    return ["tracked tree not clean"] if st.returncode or st.stdout.strip() else []


def gates():
    return frozen_issues() + null_issues() + later_issues() + tree_issues()


def window_response(full, g_full, d):
    """Observed response of the window frame d, taken by key from the full frame (full, g_full); refused unless every
    record of d is in full once and its design columns are identical."""
    idx = pd.Series(np.arange(len(full)), index=pd.MultiIndex.from_arrays([full.HARPNUM.astype(int), full.T_REC.astype(str)]))
    if not idx.index.is_unique:
        raise ValueError("duplicate keys in the full design")
    pos = idx.reindex(pd.MultiIndex.from_arrays([d.HARPNUM.astype(int), d.T_REC.astype(str)])).to_numpy()
    if np.isnan(pos).any():
        raise ValueError("window records missing from the full design")
    pos = pos.astype(int)
    cols = ["CR", "hemisphere", "sinlat", "phi", "cyc", "A_monthly", "family_id"]
    if not full.iloc[pos][cols].reset_index(drop=True).equals(d[cols].reset_index(drop=True)):
        raise ValueError("window design columns differ from the full design")
    return np.asarray(g_full, float)[pos]


def hemispheres(dsg, res, y):
    """k25 - k24 per hemisphere with its analytic SE at psi-hat (descriptive)."""
    _, st, cov = J.B.loglik(dsg, np.asarray(res["psi"]), y, return_post=True)
    out = {}
    for h, c in HEMI.items():
        est, se = float(c @ st[:4]), float(math.sqrt(c @ cov[:4, :4] @ c))
        out[h] = dict(estimate=est, se=se, at_16_deg=est * J.SIN16, se_at_16_deg=se * J.SIN16)
    return out


def analyse(window, y, d, seed, b_valid=J.B_VALID):
    dsg = J.bq_design(d)
    t0 = time.time()
    res = J.interval(dsg, y, seed, b_valid=b_valid)
    res.update(window=window, seed=seed, b_valid=b_valid, seconds=time.time() - t0, n=int(len(d)),
               cells={f"{c}{h}": int(n) for (c, h), n in d.groupby(["cyc", "hemisphere"]).size().items()},
               sample_keys_sha256=J.W.keys_sha256(d), response_sha256=hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest())
    if res["status"] == "valido":
        res["at_16_deg"] = {k: res[k] * J.SIN16 for k in ("delta", "lo", "hi")}
        res["hemispheres_descriptive"] = hemispheres(dsg, res, y)
        res["phi_hat"] = math.tanh(res["psi"][3])
    return res


def run(out):
    iss = gates()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    from sharpbl import bq_observed as OBS
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    meta = dict(head=git("rev-parse", "HEAD").stdout.strip(), started=time.strftime("%FT%T%z"), script_sha256=sha(ROOT / THIS),
                code_sha256={c: sha(ROOT / c) for c in J.CODE}, joy_receipt_sha256=sha(JOY_FREEZE), seeds=SEEDS,
                seed_addendum_sha256=sha(SEED_ADDENDUM), null=J.summarize(NULL_DIR / "REPS_q1s2.jsonl",
                json.loads((NULL_DIR / "MANIFEST_q1s2.json").read_text())),
                later={k: json.loads(p.read_text()) for k, p in LATER.items()})
    full = J.frame("all")
    g_full = OBS.observed_gamma(full)
    meta.update(full_n=int(len(full)), full_keys_sha256=J.W.keys_sha256(full),
                full_response_sha256=hashlib.sha256(np.ascontiguousarray(g_full).tobytes()).hexdigest())
    (out / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    results = {}
    for window in ("sym", "t2"):
        d = J.frame(window)
        res = analyse(window, window_response(full, g_full, d), d, SEEDS[window])
        results[window] = res
        (out / f"RESULT_{window}.json").write_text(json.dumps(res, indent=1) + "\n")
        print(f"{time.strftime('%F %T')} {window}: {res.get('status')} {res.get('verdict')} Delta {res.get('delta')} "
              f"[{res.get('lo')}, {res.get('hi')}] ({res['seconds']:.0f} s)", flush=True)
    meta["finished"] = time.strftime("%FT%T%z")
    (out / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    return all(r["status"] == "valido" for r in results.values())


# ---------------------------------------------------------------- selftest (synthetic only, reads no tilt)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    frozen = [i for i in frozen_issues() if i.startswith("frozen Joy") or i.startswith("sample")]
    ok("frozen Joy code, protocol, seed registry and sample = receipt", not frozen, frozen)
    ok("observed seeds registered in the addendum, disjoint from the Joy zones (36_700_000-36_759_999) and from 3a (36_800_000-)",
       "observed seeds not registered" not in frozen_issues() and all(36_759_999 < s < 36_800_000 for s in SEEDS.values()), SEEDS)
    ok("critical null recounted from its replicates: complete and within the §4 criteria", not null_issues(), null_issues())
    ok("validation series of §4 points 2-3 complete (effects -2.4, -4.8, D1)", not later_issues(), later_issues())
    full, sym, t2 = J.frame("all"), J.frame("sym"), J.frame("t2")
    ok("windows: symmetric 2187, T2 2238, both inside the full design", len(sym) == 2187 and len(t2) == 2238 and len(full) >= len(t2),
       f"full {len(full)}, sym {len(sym)}, t2 {len(t2)}")
    # window restriction by key: a synthetic response that encodes the row of the full frame comes back exactly
    code = np.arange(len(full), dtype=float)
    ys = window_response(full, code, sym)
    keys_full = list(zip(full.HARPNUM.astype(int), full.T_REC.astype(str)))
    back = [keys_full[int(i)] for i in ys]
    ok("window restriction by key returns the record of the same key (symmetric window)",
       back == list(zip(sym.HARPNUM.astype(int), sym.T_REC.astype(str))))
    bad = sym.copy()
    bad.loc[0, "CR"] += 1
    refused = []
    for name, dd in (("design column", bad), ("missing key", sym.assign(T_REC=sym.T_REC.where(sym.index != 0, "x")))):
        try:
            window_response(full, code, dd)
        except ValueError:
            refused.append(name)
    ok("window restriction refuses a changed design column and a key absent from the full design", len(refused) == 2, refused)
    from sharpbl import bq_observed as OBS
    k2 = list(zip(full.HARPNUM.head(3), full.T_REC.head(3)))
    smp = pd.DataFrame(dict(HARPNUM=[h for h, _ in k2], T_REC=[t for _, t in k2], gamma=[1.0, 2.0, 3.0]))
    al_ok = np.array_equal(OBS.align(k2, smp), [1.0, 2.0, 3.0])
    al_ref = 0
    for s_bad in (smp.iloc[[1, 0, 2]], smp.assign(gamma=[1.0, np.nan, 3.0]), smp.iloc[:2]):
        try:
            OBS.align(k2, s_bad)
        except ValueError:
            al_ref += 1
    ok("observed-response alignment (bq_observed.align): same keys accepted; order change, NaN, missing record refused",
       al_ok and al_ref == 3)
    # end to end on a synthetic response of the working model, B = 79, seed outside every registered zone
    dsg = J.bq_design(sym)
    xt = np.array([math.log(15.0), -0.3, math.log(8.0), math.atanh(0.9), math.atanh(0.5), math.log(3.0)])
    kt = np.array([30.0, 30.0, 26.0, 28.0])                                   # Delta = -3, N -4, S -2
    y = J.simulate_model(dsg, xt, kt, np.random.default_rng(7))
    r = analyse("sym", y, sym, 123, b_valid=79)
    hm = r.get("hemispheres_descriptive", {})
    ok("end to end (synthetic, B = 79): valid interval; Delta = mean of the hemisphere contrasts; degrees at 16 deg",
       r["status"] == "valido" and abs((hm["N"]["estimate"] + hm["S"]["estimate"]) / 2 - r["delta"]) < 1e-9
       and abs(r["at_16_deg"]["delta"] - r["delta"] * math.sin(math.radians(16))) < 1e-12 and r["lo"] < r["delta"] < r["hi"],
       f"Delta {r.get('delta', float('nan')):.2f} [{r.get('lo', float('nan')):.2f}, {r.get('hi', float('nan')):.2f}] (true -3), "
       f"N {hm.get('N', {}).get('estimate', float('nan')):.2f}, S {hm.get('S', {}).get('estimate', float('nan')):.2f}, "
       f"{r['seconds']:.0f} s")
    r2 = analyse("sym", y, sym, 123, b_valid=79)
    ok("same seed, same response -> identical result", {k: r2[k] for k in ("delta", "lo", "hi")} == {k: r[k] for k in ("delta", "lo", "hi")})
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--run", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.check:
        iss = gates()
        print("check:", "OK" if not iss else "; ".join(iss))
        sys.exit(0 if not iss else 1)
    if not a.out:
        sys.exit("--out required")
    sys.exit(0 if run(a.out) else 1)
