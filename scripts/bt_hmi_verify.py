"""BT-HMI rev. 2 on the 48 SFT verification pairs: one computation, after the BT freeze and BEFORE the SFT verification summary.

Gates (all before any verification product is read):
- BT receipt docs/PROTOCOL_BT_HMI_FREEZE.json: sha256 of docs/PROTOCOL_BT_HMI.md, code_sha256 (bt_hmi.py, this script),
  development products (MAIN.csv, CONVERGENCE.csv), SFT sample META, seed, approval (non-empty), freeze_commit (full SHA,
  ancestor of HEAD, holding the BT text); tracked tree clean;
- SFT verification run complete (META: set verification, 48 pairs) and no SFT summary product yet in its folder (the BT
  computation precedes the SFT reading).
Then: development calibration (bt_hmi.fit_dev), primary and secondary scores on the verification pairs, verdicts with a
bootstrap over the sample components (SAMPLE.csv `component`), the three secondary transports scored separately, adequacy
(coverage of the 50 % and 90 % predictive regions of the quadratic form). Output: RESULT.json, PAIRS.csv.

    .venv/bin/python scripts/bt_hmi_verify.py --selftest
    .venv/bin/python scripts/bt_hmi_verify.py --run --verify-dir reviews/SFT_VERIFY_RUN_20261207 --out reviews/BT_HMI_RESULT_<date>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import f as fdist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bt_hmi as BT  # noqa: E402

TEXT = ROOT / "docs/PROTOCOL_BT_HMI.md"
FREEZE = ROOT / "docs/PROTOCOL_BT_HMI_FREEZE.json"
SAMPLE = ROOT / "reviews/SFT_OBSERVED_SAMPLE_20261130"
CODE = ("scripts/bt_hmi.py", "scripts/bt_hmi_verify.py")
SUMMARY_GLOBS = ("SUMMARY*", "*_SUMMARY*", "RECOUNT*")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def gate_issues(verify_dir, receipt=FREEZE, text=TEXT, check_git=True):
    if not (Path(receipt).exists() and Path(text).exists()):
        return ["BT not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "code_sha256", "development_sha256", "sample_meta_sha256", "seed", "approval", "freeze_commit")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    if fz["sha256"] != sha(text):
        iss.append("BT text differs from the receipt")
    if set(fz["code_sha256"]) != set(CODE) or any(sha(ROOT / c) != h for c, h in fz["code_sha256"].items()):
        iss.append("BT code differs from the receipt")
    if any(sha(BT.DEV / n) != h for n, h in fz["development_sha256"].items()):
        iss.append("development products differ from the receipt")
    if fz["sample_meta_sha256"] != sha(SAMPLE / "META.json"):
        iss.append("SFT sample META differs from the receipt")
    if not (isinstance(fz["approval"], str) and fz["approval"].strip()):
        iss.append("approval missing")
    vd = Path(verify_dir)
    meta = json.loads((vd / "META.json").read_text()) if (vd / "META.json").exists() else {}
    if meta.get("set") != "verification" or meta.get("status") != "complete" or meta.get("pairs_done") != 48:
        iss.append("SFT verification run not complete (48 pairs)")
    if any(any(vd.glob(g)) for g in SUMMARY_GLOBS):
        iss.append("an SFT verification summary already exists: BT must run before the SFT reading")
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor, or without the BT text")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0 or st.stdout.strip():
            iss.append("tracked tree not clean or git status failed")
    return iss


def groups_for(harps):
    s = pd.read_csv(SAMPLE / "SAMPLE.csv", usecols=["HARPNUM", "component"]).set_index("HARPNUM").component
    return s.reindex(harps).to_numpy()


def coverage(post, ver, num, which, levels=(0.5, 0.9)):
    """Share of pairs whose quadratic form falls inside the central predictive region of each level (mixture over s)."""
    out = {}
    for m in ver[which]:
        x = ver[which][m] if which == "pos" else ver[which][m][:, None]
        nn = num if which == "pos" else np.zeros(1)
        fin = np.isfinite(x).all(axis=1)
        x, dt = x[fin], ver["dt"][fin]
        k = x.shape[1]
        var = BT.scale_matrix(dt, BT.GRID, nn)                                    # (n, G, k)
        q = np.sum(x[:, None, :] ** 2 / var, axis=-1) / k                         # ~ F(k, nu) for each s
        w = np.exp(post[m][which])
        pit = (fdist.cdf(q, k, BT.NU) * w[None, :]).sum(1)
        out[m] = {str(l): float(np.mean(pit <= l)) for l in levels}
    return out


def compute(ver, rng, models=BT.MODELS):
    dev = BT.load_pairs(models=models)
    num = BT.sigma_num()
    post = BT.fit_dev(dev, num)
    res = dict(n_pairs=int(len(ver["dt"])), sigma_num_sqrt=np.sqrt(num).tolist(),
               dev_scales={m: dict(pos=BT.posterior_summary(post[m]["pos"]), D=BT.posterior_summary(post[m]["D"])) for m in models})
    for which in ("pos", "D"):
        lp, keep = BT.score(post, ver, num, which)
        g = groups_for(ver["harp"][keep])
        pairs = [(a, b) for a in models for b in models if a < b] if set(models) != set(BT.MODELS) else (("MS", "MP"), ("MS", "MR"), ("MR", "MP"))
        res[which] = dict(n_scored=int(keep.sum()), undefined=int((~keep).sum()), score={m: float(v.sum()) for m, v in lp.items()},
                          verdicts=BT.verdicts(lp, g, rng, pairs=pairs), coverage=coverage(post, ver, num, which))
    return res


def run(verify_dir, out, rng_seed):
    iss = gate_issues(verify_dir)
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    ver = BT.load_pairs(verify_dir)
    if len(ver["dt"]) != 48:
        sys.exit("verification pairs are not 48")
    rng = np.random.default_rng(rng_seed)
    res = dict(main=compute(ver, rng))
    sec_models = {"MP": BT.MODELS["MP"], **{t: t for t in BT.SECONDARY_TRANSPORTS}}
    ver2 = BT.load_pairs(verify_dir, models=sec_models)
    res["secondary_transports"] = compute(ver2, rng, models=sec_models)
    res.update(head=git("rev-parse", "HEAD").stdout.strip(), seed=rng_seed, verify_main_sha256=sha(Path(verify_dir) / "MAIN.csv"))
    (out / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res["main"]["pos"]["verdicts"], indent=1, ensure_ascii=False))


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    iss = gate_issues(BT.DEV, receipt=ROOT / "nonexistent.json", check_git=False)
    ok("gate refuses without the BT receipt", iss == ["BT not frozen (text or receipt missing)"], iss)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        (t / "T.md").write_text("x")
        (t / "META.json").write_text(json.dumps(dict(set="verification", status="complete", pairs_done=48)))
        fz = dict(sha256=sha(t / "T.md"), code_sha256={c: sha(ROOT / c) for c in CODE},
                  development_sha256={n: sha(BT.DEV / n) for n in ("MAIN.csv", "CONVERGENCE.csv")}, sample_meta_sha256=sha(SAMPLE / "META.json"),
                  seed=1, approval="x", freeze_commit="0" * 40)
        (t / "R.json").write_text(json.dumps(fz))
        g_ok = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "SUMMARY.csv").write_text("x")
        g_sum = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "META.json").write_text(json.dumps(dict(set="verification", status="partial", pairs_done=30)))
        g_part = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
    ok("gate: complete receipt and run pass; an existing SFT summary refuses; an incomplete run refuses",
       g_ok == [] and any("summary" in i for i in g_sum) and any("not complete" in i for i in g_part), (g_ok, g_sum, g_part))
    dev = BT.load_pairs()
    g = groups_for(dev["harp"])
    ok("components available for every development pair (bootstrap groups)", not pd.isna(g).any(), f"{len(np.unique(g))} components")
    r = compute(dev, np.random.default_rng(5))
    ok("end to end on the development pairs as a stand-in (not a result): scores, verdicts and coverage finite",
       all(np.isfinite(v) for v in r["pos"]["score"].values()) and set(r["pos"]["verdicts"]) == {"MS-MP", "MS-MR", "MR-MP"},
       {k: v["verdict"] for k, v in r["pos"]["verdicts"].items()})
    sec = {"MP": BT.MODELS["MP"], **{t: t for t in BT.SECONDARY_TRANSPORTS}}
    r2 = compute(BT.load_pairs(models=sec), np.random.default_rng(5), models=sec)
    ok("secondary transports scored separately, every pair of candidates compared", len(r2["pos"]["verdicts"]) == 6, list(r2["pos"]["verdicts"]))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    gr = ap.add_mutually_exclusive_group(required=True)
    gr.add_argument("--selftest", action="store_true")
    gr.add_argument("--run", action="store_true")
    ap.add_argument("--verify-dir")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not (a.verify_dir and a.out and a.seed is not None):
        sys.exit("--verify-dir, --out and --seed required")
    run(a.verify_dir, a.out, a.seed)
