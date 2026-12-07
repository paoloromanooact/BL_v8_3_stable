"""BT-HMI rev. 2 on the 48 SFT verification pairs: one computation, after the BT freeze and BEFORE the SFT verification summary.

Gates (all before any verification product is read):
- BT receipt docs/PROTOCOL_BT_HMI_FREEZE.json: sha256 of docs/PROTOCOL_BT_HMI.md, code_sha256 (bt_hmi.py, this script),
  development products (MAIN.csv, CONVERGENCE.csv), SFT sample META, seed, approval (non-empty), freeze_commit (full SHA,
  ancestor of HEAD, holding the BT text); tracked tree clean;
- SFT verification run complete (META: set verification, 48 pairs) and no SFT summary product yet in its folder (the BT
  computation precedes the SFT reading).
Then: development calibration (bt_hmi.fit_dev), primary and secondary scores on the verification pairs, verdicts with a
bootstrap over the sample components (SAMPLE.csv `component`), the three secondary transports scored separately, adequacy
(coverage of the 50 % and 90 % predictive regions of the quadratic form), sensitivity of the variance growth (dt^0, dt^2).
Output: RESULT.json (scores, verdicts, coverage, lost pairs per model, sensitivities) and PAIRS.csv (per pair and
candidate: predictive log density and PIT, primary and secondary). The SFT verification summary must be written under
reviews/SFT_VERIFY_SUMMARY* and only after this computation (the gate refuses if such a folder exists).

    .venv/bin/python scripts/bt_hmi_verify.py --selftest
    .venv/bin/python scripts/bt_hmi_verify.py --run --verify-dir reviews/SFT_VERIFY_RUN_20261207 --out reviews/BT_HMI_RESULT_<date>
(the seed is read from the receipt; no command-line seed)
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
DEV_PRODUCTS = ("MAIN.csv", "CONVERGENCE.csv")
SUMMARY_DIR_GLOB = "SFT_VERIFY_SUMMARY*"
ALLOWED_STATUS = {"ok", "not_evaluable", "balance_unavailable", "deposition_out_of_range"}                         # the SFT verification summary must be written there (BT §7)                 # every development product read by bt_hmi
SFT_REGISTER_RECEIPT = ROOT / "docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json"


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
    if set(fz["development_sha256"]) != set(DEV_PRODUCTS) or any(sha(BT.DEV / n) != h for n, h in fz["development_sha256"].items()):
        iss.append("development products differ from the receipt (all products read by BT are required)")
    if not isinstance(fz["seed"], int):
        iss.append("seed missing or not an integer")
    if fz["sample_meta_sha256"] != sha(SAMPLE / "META.json"):
        iss.append("SFT sample META differs from the receipt")
    if not (isinstance(fz["approval"], str) and fz["approval"].strip()):
        iss.append("approval missing")
    vd = Path(verify_dir)
    meta = json.loads((vd / "META.json").read_text()) if (vd / "META.json").exists() else {}
    if meta.get("set") != "verification" or meta.get("status") != "complete" or meta.get("pairs_done") != 48:
        iss.append("SFT verification run not complete (48 pairs)")
    if any(any(vd.glob(g)) for g in SUMMARY_GLOBS) or any((ROOT / "reviews").glob(SUMMARY_DIR_GLOB)):
        iss.append("an SFT verification summary already exists: BT must run before the SFT reading")
    iss += verification_identity_issues(vd, meta)
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor, or without the BT text")
        hist = git("log", "--all", "--format=%H", "--", "reviews/SFT_VERIFY_SUMMARY*")
        if hist.returncode != 0 or hist.stdout.strip():
            iss.append("an SFT verification summary appears in the git history: BT must precede the SFT reading")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0 or st.stdout.strip():
            iss.append("tracked tree not clean or git status failed")
    return iss


def authorized_verification_harps():
    sys.path.insert(0, str(ROOT / "scripts"))
    import sft_observed_dev_run as D
    from sft_observed_verify_sample import verification_rows
    return {int(r["HARPNUM"]) for r in verification_rows(D.SAMPLE_DIR, D.P.FREEZE)}


def verification_identity_issues(vd, meta):
    """Before reading any measurement: the run is the authorized one (SFT register receipt), MAIN.csv has the SHA recorded
    in its META, and its HARP IDs (only that column is read) are exactly the 48 authorized verification HARPs."""
    iss = []
    if not meta:
        return iss
    if meta.get("register_receipt_sha256") != sha(SFT_REGISTER_RECEIPT):
        iss.append("verification run not tied to the frozen SFT register receipt")
    main = vd / "MAIN.csv"
    if not main.exists() or meta.get("products_sha256", {}).get("MAIN.csv") != sha(main):
        iss.append("verification MAIN.csv missing or different from its META")
        return iss
    rows = pd.read_csv(main, usecols=["HARPNUM", "kind", "status"])        # identifiers and statuses only, no measurement
    raw = rows[rows.kind == "raw"]
    ids = raw.HARPNUM.astype(int)
    if ids.duplicated().any():
        iss.append("duplicate raw rows in the verification MAIN.csv")
    if set(ids) != authorized_verification_harps() or len(ids) != 48:
        iss.append("verification raw rows differ from the 48 authorized HARPs")
    if not set(raw.status) <= ALLOWED_STATUS:
        iss.append(f"unknown raw status in the verification MAIN.csv: {sorted(set(raw.status) - ALLOWED_STATUS)}")
    return iss


def admitted_ids(verify_dir):
    """Rule fixed before the freeze (Codex, 7/12): BT scores the raw rows with status 'ok'; raw rows with another known
    status (not_evaluable, balance_unavailable, deposition_out_of_range) are not evaluable for BT and are counted, for all
    candidates. Read from identifiers and statuses only, before any measurement is loaded."""
    rows = pd.read_csv(Path(verify_dir) / "MAIN.csv", usecols=["HARPNUM", "kind", "status"])
    raw = rows[rows.kind == "raw"]
    return sorted(raw.loc[raw.status == "ok", "HARPNUM"].astype(int)), raw.loc[raw.status != "ok"].set_index("HARPNUM").status.to_dict()


def groups_for(harps):
    s = pd.read_csv(SAMPLE / "SAMPLE.csv", usecols=["HARPNUM", "component"]).set_index("HARPNUM").component
    return s.reindex(harps).to_numpy()


PIT_SEED, PIT_DRAWS = 36_845_001, 4000


def radius_pit(x, dt, nn, logw, seed, i):
    """PIT of a COMMON radius (Euclidean norm of the residual, degrees or G) under the predictive mixture (Codex, 7/12):
    simulate the predictive (s drawn from the posterior grid, Student t4 with variance s^2 dt + num), fraction of simulated
    radii below the observed one. Deterministic: default_rng((seed, i))."""
    rng = np.random.default_rng((seed, i))
    s = rng.choice(BT.GRID, size=PIT_DRAWS, p=np.exp(logw - logsumexp(logw)))
    var = (s[:, None] ** 2) * dt + nn[None, :]
    z = rng.standard_normal((PIT_DRAWS, len(nn))) * np.sqrt(var) / np.sqrt(rng.chisquare(BT.NU, PIT_DRAWS) / BT.NU)[:, None]
    return float(np.mean(np.linalg.norm(z, axis=1) <= np.linalg.norm(x)))


def coverage(post, ver, num, which, levels=(0.5, 0.9)):
    """Share of pairs whose radius PIT is within the central predictive region of each level (PIT <= level)."""
    out = {}
    for m in ver[which]:
        x = ver[which][m] if which == "pos" else ver[which][m][:, None]
        nn = num if which == "pos" else np.zeros(1)
        pit = [radius_pit(x[i], ver["dt"][i], nn, post[m][which], PIT_SEED, i) for i in range(len(x)) if np.isfinite(x[i]).all()]
        out[m] = {str(l): float(np.mean(np.asarray(pit) <= l)) if pit else None for l in levels}
    return out


def with_dt_power(d, p):
    """Copy of a pair set with dt replaced by dt**p (variance s^2 dt^p): p = 1 main, 0 and 2 sensitivities."""
    return dict(d, dt=np.asarray(d["dt"], float) ** p)


def pair_table(post, ver, num, models=BT.MODELS):
    """Per verification pair and candidate: predictive log density and PIT of the quadratic form (primary and secondary)."""
    rows = []
    for i in range(len(ver["dt"])):
        r = dict(HARPNUM=int(ver["harp"][i]), dt_days=float(ver["dt"][i]))
        for which in ("pos", "D"):
            nn = num if which == "pos" else np.zeros(1)
            for m in models:
                x = (ver[which][m][i:i + 1] if which == "pos" else ver[which][m][i:i + 1, None])
                if not np.isfinite(x).all():
                    continue
                dt = ver["dt"][i:i + 1]
                r[f"{which}_logp_{m}"] = float(BT.predictive_logpdf(x, dt, nn, post[m][which])[0])
                r[f"{which}_pit_{m}"] = radius_pit(x[0], dt[0], nn, post[m][which], PIT_SEED, i)
        rows.append(r)
    return pd.DataFrame(rows)


def add_covariates(tab, verify_dir):
    """Covariates of the residual diagnostics (BT §5): Δt, USFLUX ratio and stratum from the sample, distance of the patch centre
    from the central meridian at t1 (keys.json, as the SFT summary), P1-flux ratio from the run (p1_phi_t1 / p1_phi_t0)."""
    import sft_observed_summary as SS
    smp = pd.read_csv(SAMPLE / "SAMPLE.csv", usecols=["HARPNUM", "usflux_ratio", "cell", "keys_c"])
    smp["meridian_dist_t1"] = [SS.meridian_distance(k, ROOT) for k in smp.keys_c]
    m = pd.read_csv(Path(verify_dir) / "MAIN.csv", usecols=["HARPNUM", "kind", "p1_phi_t0", "p1_phi_t1"])
    m = m[m.kind == "raw"].assign(p1_ratio=lambda d: d.p1_phi_t1 / d.p1_phi_t0)[["HARPNUM", "p1_ratio"]]
    return tab.merge(smp.drop(columns="keys_c"), on="HARPNUM", how="left").merge(m, on="HARPNUM", how="left")


def diagnostics(tab, models=BT.MODELS, covs=("dt_days", "usflux_ratio", "p1_ratio", "meridian_dist_t1")):
    """Descriptive residual diagnostics: Spearman of the PIT of the predictive radius and of the log density with each
    covariate, per candidate (primary), and the mean log density per stratum. No threshold."""
    out = dict(spearman={}, by_stratum={})
    for m in models:
        for col in (f"pos_pit_{m}", f"pos_logp_{m}"):
            if col not in tab:
                continue
            out["spearman"][col] = {c: (float(tab[[col, c]].dropna().corr(method="spearman").iloc[0, 1])
                                        if tab[[col, c]].dropna().shape[0] >= 3 else None) for c in covs}
        if f"pos_logp_{m}" in tab:
            out["by_stratum"][m] = tab.groupby("cell")[f"pos_logp_{m}"].agg(["count", "mean"]).round(6).to_dict(orient="index")
    return out


def compute(ver, rng, models=BT.MODELS, dt_power=1.0, table=False):
    dev = with_dt_power(BT.load_pairs(models=models), dt_power)
    ver = with_dt_power(ver, dt_power)
    num = BT.sigma_num()
    post = BT.fit_dev(dev, num)
    res = dict(n_pairs=int(len(ver["dt"])), sigma_num_sqrt=np.sqrt(num).tolist(),
               dev_scales={m: dict(pos=BT.posterior_summary(post[m]["pos"]), D=BT.posterior_summary(post[m]["D"])) for m in models})
    for which in ("pos", "D"):
        lp, keep = BT.score(post, ver, num, which)
        g = groups_for(ver["harp"][keep])
        pairs = [(a, b) for a in models for b in models if a < b] if set(models) != set(BT.MODELS) else (("MS", "MP"), ("MS", "MR"), ("MR", "MP"))
        x = {m: (ver[which][m] if which == "pos" else ver[which][m][:, None]) for m in models}
        lost = {m: int((~np.isfinite(x[m]).all(axis=1)).sum()) for m in models}
        res[which] = dict(n_scored=int(keep.sum()), undefined=int((~keep).sum()), lost_by_model=lost, score={m: float(v.sum()) for m, v in lp.items()},
                          verdicts=BT.verdicts(lp, g, rng, pairs=pairs), coverage=coverage(post, ver, num, which))
    if table:
        res["_table"] = pair_table(post, ver, num, models)
    return res


def run(verify_dir, out):
    iss = gate_issues(verify_dir)
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    rng_seed = int(json.loads(FREEZE.read_text())["seed"])                # the seed comes from the receipt only
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    admitted, not_ok = admitted_ids(verify_dir)
    if not set(admitted) <= authorized_verification_harps():
        sys.exit("admitted HARPs outside the authorized set")
    ver = BT.load_pairs(verify_dir)
    if sorted(int(h) for h in ver["harp"]) != admitted:
        sys.exit("loaded pairs differ from the admitted raw/ok rows")
    rng = np.random.default_rng(rng_seed)
    main = compute(ver, rng, table=True)
    tab = add_covariates(main.pop("_table"), verify_dir)
    tab.to_csv(out / "PAIRS.csv", index=False)
    main["diagnostics"] = diagnostics(tab)
    res = dict(main=main, dt_power_sensitivity={str(p): compute(ver, rng, dt_power=p) for p in (0.0, 2.0)})
    sec_models = {"MP": BT.MODELS["MP"], **{t: t for t in BT.SECONDARY_TRANSPORTS}}
    ver2 = BT.load_pairs(verify_dir, models=sec_models)
    res["secondary_transports"] = compute(ver2, rng, models=sec_models)
    res.update(head=git("rev-parse", "HEAD").stdout.strip(), seed=rng_seed, verify_main_sha256=sha(Path(verify_dir) / "MAIN.csv"),
               raw_not_ok=not_ok, n_admitted=len(admitted))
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
        auth = sorted(authorized_verification_harps())
        pd.DataFrame(dict(HARPNUM=auth, kind="raw", status="ok")).to_csv(t / "MAIN.csv", index=False)
        meta_ok = dict(set="verification", status="complete", pairs_done=48, register_receipt_sha256=sha(SFT_REGISTER_RECEIPT),
                       products_sha256={"MAIN.csv": sha(t / "MAIN.csv")})
        (t / "META.json").write_text(json.dumps(meta_ok))
        fz = dict(sha256=sha(t / "T.md"), code_sha256={c: sha(ROOT / c) for c in CODE},
                  development_sha256={n: sha(BT.DEV / n) for n in ("MAIN.csv", "CONVERGENCE.csv")}, sample_meta_sha256=sha(SAMPLE / "META.json"),
                  seed=1, approval="x", freeze_commit="0" * 40)
        (t / "R.json").write_text(json.dumps(fz))
        g_ok = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        pd.DataFrame(dict(HARPNUM=auth[:-1] + [999999], kind="raw", status="ok")).to_csv(t / "MAIN.csv", index=False)
        (t / "META.json").write_text(json.dumps(dict(meta_ok, products_sha256={"MAIN.csv": sha(t / "MAIN.csv")})))
        g_ids = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "META.json").write_text(json.dumps(dict(meta_ok, products_sha256={"MAIN.csv": "0" * 64})))
        g_sha = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "R.json").write_text(json.dumps(dict(fz, seed="1", development_sha256={"MAIN.csv": fz["development_sha256"]["MAIN.csv"]})))
        g_seed = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "R.json").write_text(json.dumps(fz))
        pd.DataFrame(dict(HARPNUM=auth[:-1] + [auth[0]], kind="raw", status="ok")).to_csv(t / "MAIN.csv", index=False)
        (t / "META.json").write_text(json.dumps(dict(meta_ok, products_sha256={"MAIN.csv": sha(t / "MAIN.csv")})))
        g_dup = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        pd.DataFrame(dict(HARPNUM=auth, kind="raw", status="ok")).to_csv(t / "MAIN.csv", index=False)
        (t / "META.json").write_text(json.dumps(dict(meta_ok, register_receipt_sha256="0" * 64)))
        g_reg = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "R.json").write_text(json.dumps(fz))
        (t / "META.json").write_text(json.dumps(meta_ok))
        (t / "SUMMARY.csv").write_text("x")
        g_sum = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
        (t / "META.json").write_text(json.dumps(dict(meta_ok, status="partial", pairs_done=30)))
        g_part = gate_issues(t, receipt=t / "R.json", text=t / "T.md", check_git=False)
    ok("gate: complete receipt and run pass; existing SFT summary, incomplete run, foreign HARP IDs, MAIN.csv SHA different from "
       "its META, non-integer seed and missing development products all refuse",
       g_ok == [] and any("summary" in i for i in g_sum) and any("not complete" in i for i in g_part)
       and any("48 authorized" in i for i in g_ids) and any("MAIN.csv" in i for i in g_sha)
       and any("seed" in i for i in g_seed) and any("development products" in i for i in g_seed), (g_ok, g_ids, g_sha, g_seed))
    ok("gate: a duplicated raw row compensating a missing HARP refuses; a run tied to a different SFT register receipt refuses",
       any("duplicate" in i for i in g_dup) and any("register receipt" in i for i in g_reg)
       and not any("development" in i for i in g_dup + g_reg), (g_dup, g_reg))
    dev = BT.load_pairs()
    g = groups_for(dev["harp"])
    ok("components available for every development pair (bootstrap groups)", not pd.isna(g).any(), f"{len(np.unique(g))} components")
    r = compute(dev, np.random.default_rng(5), table=True)
    tab = r.pop("_table")
    ok("pair table: one row per pair, log density and PIT per candidate (MS missing exactly where its residual is undefined)",
       len(tab) == 24 and tab["pos_logp_MS"].notna().sum() == 22 and tab["pos_pit_MP"].between(0, 1).all(), list(tab.columns)[:6])
    r0 = compute(dev, np.random.default_rng(5), dt_power=0.0)
    ok("variance-growth sensitivity (dt^0) runs and changes the scores", r0["pos"]["score"] != r["pos"]["score"])
    tab_dev = add_covariates(tab, BT.DEV)
    dg = diagnostics(tab_dev)
    ok("residual diagnostics: covariates attached (Δt, USFLUX ratio, P1 ratio, meridian distance, stratum) and Spearman per candidate",
       tab_dev[["usflux_ratio", "p1_ratio", "meridian_dist_t1", "cell"]].notna().all().all() and "pos_pit_MS" in dg["spearman"],
       {k: round(v["meridian_dist_t1"], 2) for k, v in dg["spearman"].items() if k.startswith("pos_pit")})
    num = BT.sigma_num()
    lw = BT.fit_dev(dev, num)["MR"]["pos"]
    rng = np.random.default_rng(11)
    pits = []
    for i in range(300):                                  # residuals drawn from the predictive itself -> PIT ~ uniform
        s = rng.choice(BT.GRID, p=np.exp(lw))
        z = rng.standard_normal(4) * np.sqrt(s ** 2 * 2.0 + num) / np.sqrt(rng.chisquare(BT.NU) / BT.NU)
        pits.append(radius_pit(z, 2.0, num, lw, 99, i))
    pits = np.asarray(pits)
    ok("radius PIT is calibrated on draws from the predictive (common radius): coverage at 50 % and 90 % within 0.07",
       abs(np.mean(pits <= 0.5) - 0.5) < 0.07 and abs(np.mean(pits <= 0.9) - 0.9) < 0.05, (round(float(np.mean(pits <= 0.5)), 3), round(float(np.mean(pits <= 0.9)), 3)))
    adm, nok = admitted_ids(BT.DEV)
    ok("admitted ids from statuses only: development raw/ok = 24, none excluded", len(adm) == 24 and nok == {}, (len(adm), nok))
    ok("end to end on the development pairs as a stand-in (not a result): scores, verdicts, coverage finite; lost pairs per model",
       all(np.isfinite(v) for v in r["pos"]["score"].values()) and set(r["pos"]["verdicts"]) == {"MS-MP", "MS-MR", "MR-MP"}
       and r["pos"]["lost_by_model"] == {"MP": 0, "MR": 0, "MS": 2},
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
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not (a.verify_dir and a.out):
        sys.exit("--verify-dir and --out required")
    run(a.verify_dir, a.out)
