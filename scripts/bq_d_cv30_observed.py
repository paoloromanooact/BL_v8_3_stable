"""Observed out-of-sample comparison D3 - D1 with 30 temporal blocks (docs/PROTOCOL_BQ_D_CV30_DRAFT.md). The observed tilt is
read ONLY inside --job, after every gate of the frozen receipt has passed; --plan, --summarize and --selftest never read it.

- Design and machinery of the B4-30 collaudo (scripts/bq_d_cv30_b4.py): BQ-D sample S (2485), 30 contiguous CR blocks,
  buffer 11 CR, families of the verification block excluded from its training; bq_d_a3.evaluate_block unchanged with
  Config(keep = 3000), 500 particles, checkpoints 240/320/400; criteria unchanged.
- Response: observed P2 tilt gamma of the design records (sharpbl.bq_observed.observed_gamma on bq_design.design_frame()).
- Seeds: 37_130_000 + 1000 * (2 * block + model) (model 0 = D1, 1 = D3); streams checked disjoint from B4-20, B4-30 and
  the power studies (--plan); zone 37_130_000-37_189_999 to be registered in a seed addendum at the freeze.
- Gates for --job (receipt docs/PROTOCOL_BQ_D_CV30_FREEZE.json): text SHA-256, code SHA-256 of every repository module
  loaded, seed base, threshold T (number), approval, full freeze commit that is an ancestor of HEAD and holds the text,
  clean tracked tree; observed jobs only in the window 18:00-09:00 Europe/Rome.
- Summary (protocol §4): G = sum over blocks of S(D3) - S(D1) (last checkpoint scores), MCSE_G = sqrt(sum of the 60 score
  MCSE^2); "D3 favorito" if G > T and G > 2 MCSE_G, "D1 favorito" if G < -T and G < -2 MCSE_G, otherwise "non
  distinguibile"; any incomplete pair (D1 or D3 not established in a block) -> "inconclusivo", no verdict.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_observed.py --plan
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_observed.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_observed.py --job BLOCK MODEL --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_observed.py --summarize --out <dir>
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bq_d_a3 as A3  # noqa: E402
import bq_d_cv20_b4 as B20  # noqa: E402
import bq_d_cv30_b4 as B30  # noqa: E402  (design, configuration and models of the B4-30 collaudo, unchanged)
# Dependencies of the observed reader, imported here (no data read) so that the receipt gate fingerprints them before any
# tilt is read; the reader module itself stays lazy and is forced into the fingerprint list (OBSERVED_READER).
from sharpbl import bq_design, p2d, p2f_pilot, provenance, run_p2  # noqa: E402,F401

THIS = "scripts/bq_d_cv30_observed.py"
OBSERVED_READER = "python/sharpbl/bq_observed.py"
# data files that build the design and the response (Codex 9/12): P1 catalogue and hemispheric SILSO
INPUTS = ("results/P1/P1_SBL_CATALOG_BY_HARP.csv", "ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv")
TEXT = ROOT / "docs/PROTOCOL_BQ_D_CV30.md"
FREEZE = ROOT / "docs/PROTOCOL_BQ_D_CV30_FREEZE.json"
SEED_JOBS = 37_130_000
N_BLOCKS, CONFIG, MODELS = B30.N_BLOCKS, B30.CONFIG, B30.MODELS
POWER_SEEDS = [(36_830_000, 36_833_199), (36_841_000, 36_844_199), (37_110_000, 37_120_999)]
ZONE = ZoneInfo("Europe/Rome")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def job_seed(block, model):
    return SEED_JOBS + 1000 * (2 * block + MODELS.index(model))


def streams(seed_of, n_blocks):
    return [A3.seed_stream(seed_of(b, m), CONFIG.checkpoints[-1], CONFIG.chains) for b in range(n_blocks) for m in MODELS]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def local_modules():
    out = {str(Path(m.__file__).resolve().relative_to(ROOT)) for m in list(sys.modules.values())
           if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)
           and not Path(m.__file__).resolve().relative_to(ROOT).parts[0].startswith(".")}
    # The observed reader is imported only after the receipt check.
    return sorted(out | {THIS, OBSERVED_READER})


def gate_issues(receipt=FREEZE, text=TEXT, check_git=True):
    if not (Path(receipt).exists() and Path(text).exists()):
        return ["protocol not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "code_sha256", "inputs_sha256", "seed_base", "threshold_T", "approval", "freeze_commit")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    if fz["sha256"] != sha(text):
        iss.append("protocol text differs from the receipt")
    if not set(local_modules()) <= set(fz["code_sha256"]) or any(
        not (ROOT / c).is_file() or sha(ROOT / c) != h for c, h in fz["code_sha256"].items()
    ):
        iss.append("code differs from the receipt (or a loaded repository module is not fingerprinted)")
    if set(fz["inputs_sha256"]) != set(INPUTS) or any(
        not (ROOT / f).is_file() or sha(ROOT / f) != h for f, h in fz["inputs_sha256"].items()
    ):
        iss.append("inputs differ from the receipt (P1 catalogue, SILSO)")
    if fz["seed_base"] != SEED_JOBS:
        iss.append("seed base differs from the receipt")
    if not (isinstance(fz["threshold_T"], (int, float)) and math.isfinite(fz["threshold_T"]) and fz["threshold_T"] > 0):
        iss.append("threshold T missing or not a positive number")
    if not (isinstance(fz["approval"], str) and fz["approval"].strip()):
        iss.append("approval missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor, or without the text")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0 or st.stdout.strip():
            iss.append("tracked tree not clean or git status failed")
    return iss


def in_night_window(now=None):
    h = (now or datetime.now(ZONE)).astimezone(ZONE).hour
    return h >= 18 or h < 9


def observed_response(d0):
    """Observed tilt of the design records; called only from run_job after the gates."""
    from sharpbl import bq_design, bq_observed
    keys = bq_design.design_frame()
    if len(keys) != d0.n:
        raise SystemExit("refused: design keys differ from the design")
    return np.asarray(bq_observed.observed_gamma(keys), float), bq_design.keys_sha256(keys)


def run_job(block, model, out, response=None):
    if response is None:
        iss = gate_issues()
        if iss:
            raise SystemExit("refused: " + "; ".join(iss))
        if not in_night_window():
            raise SystemExit("refused: observed jobs only from 18:00 to 09:00 Europe/Rome")
    d0, masks = B30.design()
    tr, ve = masks[block]
    if response is None:
        y, keys_sha = observed_response(d0)
        mode = "observed"
        late = set(local_modules()) - set(json.loads(FREEZE.read_text())["code_sha256"])
        if late:
            raise SystemExit(f"refused after reading: modules loaded by the reader are not fingerprinted {sorted(late)} (nothing written)")
    else:
        y, keys_sha, mode = np.asarray(response, float), None, "synthetic_selftest"
    out = Path(out) / f"block{block:02d}_{model}"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = A3.evaluate_block(d0, tr, ve, y, model, job_seed(block, model), config=CONFIG)
    meta = dict(block=block, model=model, mode=mode, seed=job_seed(block, model), n_train=int(tr.sum()), n_verify=int(ve.sum()),
                response_sha256=hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest(), keys_sha256=keys_sha,
                mask_sha256=A3.sha_array(np.column_stack((tr, ve)), "uint8"), config=dataclasses.asdict(CONFIG),
                seconds=time.time() - t0, status=res["status"], checkpoints=res["checkpoints"], diagnostics=res["diagnostics"],
                head=git("rev-parse", "HEAD").stdout.strip() if mode == "observed" else None)
    (out / "RESULT.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    print(f"block {block} {model}: {res['status']} in {meta['seconds']:.0f} s", flush=True)
    return res["status"]


def verdict(rows, T, n_blocks=N_BLOCKS):
    """rows: {block: {model: RESULT}}. Protocol §4."""
    complete = [b for b in range(n_blocks) if all(rows.get(b, {}).get(m, {}).get("status") == "established" for m in MODELS)]
    gains = {b: rows[b]["D3"]["checkpoints"][-1]["score"] - rows[b]["D1"]["checkpoints"][-1]["score"] for b in complete}
    if len(complete) != n_blocks:
        return dict(verdict="inconclusivo", n_complete=len(complete), gains_complete_descriptive=gains, G=None, MCSE_G=None, T=T)
    G = float(math.fsum(gains.values()))
    mc = math.sqrt(math.fsum(rows[b][m]["checkpoints"][-1]["mcse"] ** 2 for b in complete for m in MODELS))
    v = "D3 favorito" if (G > T and G > 2 * mc) else "D1 favorito" if (G < -T and G < -2 * mc) else "non distinguibile"
    return dict(verdict=v, n_complete=len(complete), gains=gains, G=G, MCSE_G=mc, T=T)


def summarize(out):
    fz = json.loads(FREEZE.read_text())
    rows = {}
    for f in sorted(Path(out).glob("block*_D*/RESULT.json")):
        r = json.loads(f.read_text())
        if r.get("mode") != "observed":
            raise SystemExit(f"refused: {f} is not an observed job")
        rows.setdefault(r["block"], {})[r["model"]] = r
    if len({r["response_sha256"] for p in rows.values() for r in p.values()}) > 1:
        raise SystemExit("refused: jobs used different responses")
    s = verdict(rows, float(fz["threshold_T"]))
    s["jobs"] = {f"{b}_{m}": dict(status=p[m]["status"], n_verify=p[m]["n_verify"], seconds=p[m]["seconds"],
                                   last_checkpoint=p[m]["checkpoints"][-1] if p[m]["checkpoints"] else None)
                 for b, p in rows.items() for m in MODELS if m in p}
    (Path(out) / "SUMMARY.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    print(json.dumps({k: s[k] for k in ("verdict", "n_complete", "G", "MCSE_G", "T")}, default=float))
    return s


def plan():
    d0, masks = B30.design()
    st = streams(job_seed, N_BLOCKS)
    disjoint = len(set.union(*st)) == sum(map(len, st))
    used = set.union(*streams(B30.job_seed, N_BLOCKS), *streams(B20.job_seed, B20.N_BLOCKS))
    lo, hi = min(min(s) for s in st), max(max(s) for s in st)
    apart = not (set.union(*st) & used) and all(hi < a or lo > b for a, b in POWER_SEEDS)
    print(dict(blocks=N_BLOCKS, verify_min_max=(min(int(v.sum()) for _, v in masks), max(int(v.sum()) for _, v in masks)),
               seed_range=(lo, hi), seeds_disjoint=disjoint, apart_from_B4_and_power=apart, keep=CONFIG.keep,
               particles=CONFIG.particles))
    return disjoint and apart and hi <= 37_189_999


def selftest():
    out = []

    def ok(name, cond, info=""):
        out.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    with tempfile.TemporaryDirectory() as td:
        rec = Path(td) / "receipt.json"
        txt = Path(td) / "protocol.md"
        txt.write_text("synthetic receipt test")
        code = {c: sha(ROOT / c) for c in local_modules() if c != OBSERVED_READER}
        receipt = dict(sha256=sha(txt), code_sha256=code, inputs_sha256={f: sha(ROOT / f) for f in INPUTS}, seed_base=SEED_JOBS,
                       threshold_T=3.0, approval="synthetic test", freeze_commit="0" * 40)
        rec.write_text(json.dumps(receipt))
        ok("gate requires the observed reader before importing it",
           "sharpbl.bq_observed" not in sys.modules
           and any("code differs" in issue for issue in gate_issues(receipt=rec, text=txt, check_git=False)))
        code[OBSERVED_READER] = "0" * 64
        rec.write_text(json.dumps(receipt))
        ok("gate refuses a wrong observed reader hash",
           any("code differs" in issue for issue in gate_issues(receipt=rec, text=txt, check_git=False)))
        code[OBSERVED_READER] = sha(ROOT / OBSERVED_READER)
        rec.write_text(json.dumps(receipt))
        ok("gate accepts the correct observed reader hash without importing the reader",
           not gate_issues(receipt=rec, text=txt, check_git=False) and "sharpbl.bq_observed" not in sys.modules)
        receipt["inputs_sha256"] = {INPUTS[0]: "0" * 64, INPUTS[1]: sha(ROOT / INPUTS[1])}
        rec.write_text(json.dumps(receipt))
        ok("gate refuses a changed input file (P1 catalogue)",
           any("inputs differ" in i for i in gate_issues(receipt=rec, text=txt, check_git=False)))

    ok("reader dependencies loaded before the gate (fingerprinted with the code)",
       {"python/sharpbl/bq_design.py", "python/sharpbl/p2f_pilot.py", "python/sharpbl/run_p2.py", "python/sharpbl/p2d.py",
        "python/sharpbl/provenance.py"} <= set(local_modules()))
    import sharpbl.bq_observed as OBS
    real = OBS.observed_gamma
    OBS.observed_gamma = lambda *a, **k: (_ for _ in ()).throw(AssertionError("observed tilt read in selftest"))
    try:
        ok("plan: seeds disjoint, apart from B4-20/B4-30/power, inside the zone", plan())
        ok("gate refuses without a receipt", gate_issues(receipt=ROOT / "none.json", check_git=False)
           == ["protocol not frozen (text or receipt missing)"])
        with tempfile.TemporaryDirectory() as td:
            rec = Path(td) / "r.json"
            txt = Path(td) / "t.md"
            txt.write_text("x")
            rec.write_text(json.dumps(dict(sha256=sha(txt), code_sha256={}, inputs_sha256={}, seed_base=SEED_JOBS, threshold_T=None, approval="",
                                           freeze_commit="0" * 40)))
            iss = gate_issues(receipt=rec, text=txt, check_git=False)
            ok("gate refuses missing T, empty approval and unfingerprinted code",
               any("threshold" in i for i in iss) and any("approval" in i for i in iss) and any("code" in i for i in iss), iss)
        try:
            run_job(0, "D1", tempfile.mkdtemp())
            ok("--job refuses without the frozen receipt (no tilt read)", False)
        except SystemExit as e:
            ok("--job refuses without the frozen receipt (no tilt read)", "refused" in str(e), str(e)[:60])
        ok("night window: 19:00 and 08:00 yes, 12:00 no", in_night_window(datetime(2026, 12, 10, 19, tzinfo=ZONE))
           and in_night_window(datetime(2026, 12, 11, 8, tzinfo=ZONE)) and not in_night_window(datetime(2026, 12, 10, 12, tzinfo=ZONE)))

        def fake(gain, mcse=0.05, missing=None):
            rows = {}
            for b in range(N_BLOCKS):
                for m in MODELS:
                    st = "not_established" if (missing == (b, m)) else "established"
                    sc = -100.0 + (gain / N_BLOCKS if m == "D3" else 0.0)
                    rows.setdefault(b, {})[m] = dict(status=st, checkpoints=[dict(score=sc, mcse=mcse)])
            return rows
        ok("verdict: G above T and 2 MCSE -> D3 favorito", verdict(fake(5.0), 3.0)["verdict"] == "D3 favorito")
        ok("verdict: G below -T -> D1 favorito", verdict(fake(-5.0), 3.0)["verdict"] == "D1 favorito")
        ok("verdict: |G| < T -> non distinguibile", verdict(fake(2.0), 3.0)["verdict"] == "non distinguibile")
        v = verdict(fake(5.0, mcse=0.5), 3.0)
        ok("verdict: G > T but G < 2 MCSE_G -> non distinguibile", v["verdict"] == "non distinguibile", round(v["MCSE_G"], 3))
        v = verdict(fake(5.0, missing=(12, "D3")), 3.0)
        ok("verdict: one incomplete pair -> inconclusivo, no G", v["verdict"] == "inconclusivo" and v["G"] is None and v["n_complete"] == 29)
        ok("G sums the per-block gains", abs(verdict(fake(4.5), 3.0)["G"] - 4.5) < 1e-9)
    finally:
        OBS.observed_gamma = real
    print(f"selftest: {sum(out)}/{len(out)}")
    return all(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--job", nargs=2, metavar=("BLOCK", "MODEL"))
    g.add_argument("--summarize", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.plan:
        sys.exit(0 if plan() else 1)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.summarize:
        summarize(a.out)
        sys.exit(0)
    if a.job[1] not in MODELS or not 0 <= int(a.job[0]) < N_BLOCKS:
        sys.exit("refused: block 0-29 and model D1 or D3")
    sys.exit(0 if run_job(int(a.job[0]), a.job[1], a.out) == "established" else 3)
