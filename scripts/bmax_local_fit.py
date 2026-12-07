"""Local-field quenching: the observed fit of docs/PROTOCOL_BMAX_LOCAL_QUENCHING.md (one run, after its freeze).

Reuses UNCHANGED the calibrated pieces of scripts/bmax_a4_calibration.py (support rule, profile L1 fit with BQ covariance,
GLS coefficients). Gates before the observed tilt is read: freeze receipt docs/PROTOCOL_BMAX_LOCAL_QUENCHING_FREEZE.json
(sha256 of the text, code_sha256 of every loaded repository module, inputs_sha256 of the effective inputs — start file, field tables, calibration summary, P1 catalogue, SILSO —,
start_vector (clipped D3 start), design_sha256 (support, field, base0/base/alt matrices), sample keys of the design frame, approval,
freeze_commit full SHA ancestor of HEAD holding the text); tracked tree clean.

Main (protocol §4): start of the calibration (observed D3 parameters), so that the calibrated error rates apply; a 20-start
search is reported as a diagnostic only. Jha-inspired radial proxy, node 2 kG, support sample; base0 = D3; base = base0 + s (B - node);
alt = base + s max(B - node, 0). R3: LR(base vs base0) > 3.84 and c < 0; R4: LR(alt vs base0) > 5.99 and slope change at
node + 1.5 kG < 0; R1 (hinge) descriptive. Reported: c with GLS SE, tilt change at 16 deg between 2 and 3.5 kG, LRs, verdicts.
Sensitivities (§6, descriptive): node 2.5 kG; raw radial maximum (Codex scan) at 2.5 kG; 99.9th percentile at 1.995 kG; |LON|
and log number of pixels as extra covariates; whole sample S without the support cut.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bmax_local_fit.py --selftest      # synthetic responses only
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bmax_local_fit.py --fit --out reviews/BMAX_LOCAL_FIT_<date>
"""
from __future__ import annotations

import argparse
import copy
import dataclasses
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bmax_a4_calibration as A  # noqa: E402  (calibrated pieces, unchanged)
import bq_bic_l1 as L1  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
from sharpbl import bq_cv as CV, bq_design as W  # noqa: E402

THIS = "scripts/bmax_local_fit.py"
TEXT = ROOT / "docs/PROTOCOL_BMAX_LOCAL_QUENCHING.md"
FREEZE = ROOT / "docs/PROTOCOL_BMAX_LOCAL_QUENCHING_FREEZE.json"
RAW = ROOT / "reviews/CODEX_TMP_20261207_bmax_a1_a3/DISEGNO_CAMPO.csv"
CAL_V2 = ROOT / "reviews/BMAX_A4_CALIBRATION_20261207_node20_v2/SUMMARY.json"
SILSO_FILE = ROOT / "ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv"
# truth file (start), field tables, calibration summary, P1 catalogue (flux, latitude, CR, families) and SILSO (activity)
INPUTS = (A.TRUTH, A.FIELD, RAW, CAL_V2, W.CATALOG, SILSO_FILE)
from sharpbl import bq_observed as OBS  # noqa: E402  (imported here so that its code is fingerprinted by the gate)
# operational dependencies otherwise imported lazily during the design and the fits: loaded here, before the gate
from sharpbl import p2d, p2f_pilot, provenance, run_p2  # noqa: E402,F401
import bq_smc_stability, bq_woodbury_benchmark  # noqa: E402,F401


def local_modules():
    """Every repository module loaded in this process (operational dependencies included: run_p2, bq_smc_stability, ...)."""
    out = {str(Path(m.__file__).resolve().relative_to(ROOT)) for m in list(sys.modules.values())
           if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)
           and not Path(m.__file__).resolve().relative_to(ROOT).parts[0].startswith(".")}
    return sorted(out | {THIS})
FIELDS = {"jha": (A.FIELD, "Bmax_jha_mdi_scale_G"), "raw": (RAW, "Bmax_G"), "p999": (RAW, "Bp999_G")}
SIN16 = math.sin(math.radians(16.0))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def gate_issues(receipt=FREEZE, text=TEXT, check_git=True):
    if not (Path(receipt).exists() and Path(text).exists()):
        return ["protocol not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "code_sha256", "inputs_sha256", "sample_keys_sha256", "start_vector", "design_sha256", "approval",
            "freeze_commit")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    if fz["sha256"] != sha(text):
        iss.append("protocol text differs from the receipt")
    if not set(local_modules()) <= set(fz["code_sha256"]) or any(sha(ROOT / c) != h for c, h in fz["code_sha256"].items()):
        iss.append("code differs from the receipt (or a loaded repository module is not fingerprinted)")
    if Path(run_p2.SILSO).resolve() != SILSO_FILE.resolve():
        iss.append("the design does not read the fingerprinted P1 catalogue / SILSO file")
    want = {str(p.relative_to(ROOT)) for p in INPUTS}
    if set(fz["inputs_sha256"]) != want or any(sha(ROOT / p) != h for p, h in fz["inputs_sha256"].items()):
        iss.append("effective inputs (start file, field tables, calibration summary, P1 catalogue, SILSO) differ from the receipt")
    if fz["sample_keys_sha256"] != W.keys_sha256(W.design_frame()):
        iss.append("design sample differs from the receipt")
    if not np.array_equal(np.array(fz["start_vector"], float), calibrated_starts()[0]):
        iss.append("calibrated D3 start vector differs from the receipt")
    if fz["design_sha256"] != design_sha256(build()):
        iss.append("main design covariates or field differ from the receipt")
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


def field_values(frame, field):
    path, col = FIELDS[field]
    f = pd.read_csv(path)
    m = frame[["HARPNUM", "T_REC"]].merge(f[["HARPNUM", "T_REC", col] + (["LON_FWT", "n_pixels"] if field == "raw" else [])],
                                          on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    if m[col].isna().any():
        raise SystemExit(f"field {field} does not cover the design")
    return m[col].to_numpy() / 1000.0


def build(node=2.0, field="jha", support=True, extra=False):
    """Designs base0 / base / alt on the sample (support rule of A1 or the whole S), as in the calibration."""
    d0 = L1.design(False)
    frame = W.design_frame()
    b = field_values(frame, field)
    keep = A.support(frame, b, node) if support else np.ones(d0.n, bool)
    sub = CV.subset(d0, keep)
    d3 = Q.design_for(sub, "D3")
    cols = [d3.X]
    if extra:                                                     # |LON| and log10 n_pixels x s (sensitivity)
        r = frame[["HARPNUM", "T_REC"]].merge(pd.read_csv(RAW)[["HARPNUM", "T_REC", "LON_FWT", "n_pixels"]], on=["HARPNUM", "T_REC"], how="left")
        cols += [(sub.s * np.abs(r.LON_FWT.to_numpy()[keep]) / 10.0)[:, None], (sub.s * np.log10(r.n_pixels.to_numpy()[keep]))[:, None]]
    X0 = np.hstack(cols)
    bs = b[keep]

    def mk(X):
        d = dataclasses.replace(d3)
        d.X, d.m = X, X.shape[1]
        d.vprior = np.full(d.m, np.inf)
        return d
    base0 = mk(X0)
    base = mk(np.hstack([X0, (sub.s * (bs - node))[:, None]]))
    alt = mk(np.hstack([base.X, (sub.s * np.maximum(bs - node, 0.0))[:, None]]))
    return dict(keep=keep, base0=base0, base=base, alt=alt, b=bs, node=node, n=int(sub.n), n_above=int((bs >= node).sum()))


def design_sha256(g):
    """Fingerprint of the main design (no tilt): support mask, field values, base0/base/alt matrices and the covariance
    structure (CR index, hemisphere, cell, family, sin latitude, activity, log flux)."""
    h = hashlib.sha256()
    d = g["base"]
    h.update(np.array([d.n_t, d.n_cell], np.int64).tobytes())
    for a in (g["keep"].astype(np.uint8), g["b"], g["base0"].X, g["base"].X, g["alt"].X, d.t, d.h, d.cell, d.fam, d.s, d.a, d.lphi):
        h.update(np.ascontiguousarray(a, dtype=np.uint8 if a.dtype == np.uint8 else np.int64 if a.dtype.kind in "iu" else float).tobytes())
    return h.hexdigest()


def calibrated_starts():
    """The start of the calibration (bmax_a4_calibration.one): the observed L1 D3 covariance parameters, clipped inside the
    bounds. The calibrated error rates hold for THIS procedure, so the main fit uses it (multistart only as a diagnostic)."""
    x = np.array(json.loads(A.TRUTH.read_text())["fits"]["D3"]["x_hat"])
    return [np.clip(x, [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS])]


def analyse(g, y, multistart=False):
    starts = Q.starts_for(False) if multistart else calibrated_starts()
    # exactly the starts of the calibration (bmax_a4_calibration.one): base0 and base from the same starts, alt also from
    # the base optimum (Codex, 7/12: no extra start for base, which could change the verdict)
    f0 = A.profile_fit(g["base0"], y, starts)
    fb = A.profile_fit(g["base"], y, starts)
    fa = A.profile_fit(g["alt"], y, [fb["x"]] + starts) if fb else None
    if not (f0 and fb and fa):
        return dict(status="non_valido")
    (c,), cc = A.last_coefs(g["base"], fb["x"], y, 1)
    (l2, h2), c2 = A.last_coefs(g["alt"], fa["x"], y, 2)
    lr_lin, lr_joint, lr_h = 2 * (fb["ll"] - f0["ll"]), 2 * (fa["ll"] - f0["ll"]), 2 * (fa["ll"] - fb["ll"])
    change = 1.5 * l2 + 1.5 * h2
    return dict(status="valido", n=g["n"], n_above=g["n_above"], node=g["node"],
                c=float(c), c_se=float(math.sqrt(cc[0, 0])), tilt_change_16deg_2_to_35kG=float(c * 1.5 * SIN16),
                tilt_change_16deg_se=float(math.sqrt(cc[0, 0]) * 1.5 * SIN16), lr_lin=float(lr_lin), lr_joint=float(lr_joint),
                lr_hinge=float(lr_h), hinge=float(h2), alt_change_15=float(change),
                R3="calo rilevato" if (lr_lin > 3.84 and c < 0) else "non rilevato",
                R4="calo rilevato" if (lr_joint > 5.99 and change < 0) else "non rilevato",
                converged=bool(f0["ok"] and fb["ok"] and fa["ok"]))


VARIANTS = {"main": dict(node=2.0, field="jha"), "node_2.5": dict(node=2.5, field="jha"), "raw_max_2.5": dict(node=2.5, field="raw"),
            "p999_1.995": dict(node=1.995, field="p999"), "covariates_lon_npix": dict(node=2.0, field="jha", extra=True),
            "whole_sample": dict(node=2.0, field="jha", support=False)}


def observed_y(keep):
    full = W.design_frame()
    return OBS.observed_gamma(full)[keep]


def summarise(name, r, ms):
    """Main: calibrated verdicts + 20-start diagnostic (verdict change only if both fits valid and converged).
    Sensitivities: estimates and diagnostics only, no verdict (protocol §6, §7)."""
    r = dict(r)
    r["multistart_diagnostic"] = {k: ms.get(k) for k in ("status", "lr_lin", "lr_joint", "c", "converged")}
    if name == "main":
        r["multistart_diagnostic"].update(R3=ms.get("R3"), R4=ms.get("R4"))
        both_ok = (ms["status"] == "valido" and r["status"] == "valido" and ms.get("converged") and r.get("converged"))
        r["multistart_changes_verdict"] = ({k: r.get(k) != ms.get(k) for k in ("R3", "R4")} if both_ok
                                           else "main or diagnostic fit not valid or not converged: no comparison")
    else:
        r.pop("R3", None), r.pop("R4", None)
    return r


def fit(out):
    iss = gate_issues()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    res = {}
    for name, kw in VARIANTS.items():
        g = build(**kw)
        y = observed_y(g["keep"])
        res[name] = summarise(name, analyse(g, y), analyse(g, y, multistart=True))   # diagnostic: 20-start search
        r = res[name]
        print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in ("n", "c", "c_se", "R3", "R4")}, flush=True)
    if not set(local_modules()) <= set(json.loads(FREEZE.read_text())["code_sha256"]):
        sys.exit("refused: a repository module loaded during the fit is not fingerprinted in the receipt (nothing written)")
    res["head"] = git("rev-parse", "HEAD").stdout.strip()
    (out / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")


def selftest():
    out = []

    def ok(name, cond, info=""):
        out.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    g0 = build()
    ok("design fingerprint deterministic and start vector finite", design_sha256(g0) == design_sha256(build())
       and np.isfinite(calibrated_starts()[0]).all(), design_sha256(g0)[:12])
    ok("gate refuses without a receipt", gate_issues(receipt=ROOT / "none.json", check_git=False) == ["protocol not frozen (text or receipt missing)"])
    g = build()
    A.setup(2.0)
    ok("main design identical to the calibration (same support, same columns)", g["n"] == A._G["sub"].n == 1603
       and np.array_equal(g["alt"].X, A._G["alt"].X) and np.array_equal(g["base0"].X, A._G["base0"].X), (g["n"], g["n_above"]))
    res = {}
    for scen in ("N0", "AJ"):
        y = A.simulate(A._G, scen, np.random.default_rng(A.SEED + 10_000 * A.SCEN.index(scen) + 0))
        res[scen] = analyse(g, y)
    A._G["v2"] = True
    r_cal = A.one(("AJ", 0, 2.0))
    ms = analyse(g, A.simulate(A._G, "AJ", np.random.default_rng(A.SEED + 10_000 * A.SCEN.index("AJ"))), multistart=True)
    print("diagnostic, 20 starts on AJ/0:", round(ms["lr_lin"], 3), "(calibrated start:", round(res["AJ"]["lr_lin"], 3), ")")
    ok("same synthetic response as calibration replicate AJ/0 gives the same LR and linear coefficient (calibrated start)",
       abs(res["AJ"]["lr_lin"] - r_cal["lr_lin"]) < 1e-6 and abs(res["AJ"]["c"] - r_cal["lin"]) < 1e-6,
       (round(res["AJ"]["lr_lin"], 3), round(r_cal["lr_lin"], 3)))
    ok("verdicts and reported quantities present; Jha replicate detected, null not", res["AJ"]["R3"] == "calo rilevato" and res["N0"]["R3"] == "non rilevato",
       {k: (res[k]["R3"], round(res[k]["c"], 2), round(res[k]["tilt_change_16deg_2_to_35kG"], 2)) for k in res})
    for name, kw in VARIANTS.items():
        gv = build(**kw)
        ok(f"variant {name}: design full rank", np.linalg.matrix_rank(gv["alt"].X) == gv["alt"].m, (gv["n"], gv["n_above"], gv["alt"].m))
    sm, sn = summarise("main", res["AJ"], dict(res["N0"], converged=False)), summarise("node_2.5", res["AJ"], res["N0"])
    ok("summary: verdicts only for main; no comparison when a fit is not converged; sensitivities without verdicts",
       "R3" in sm and isinstance(sm["multistart_changes_verdict"], str) and "R3" not in sn and "R4" not in sn
       and "R3" not in sn["multistart_diagnostic"] and summarise("main", res["AJ"], res["N0"])["multistart_changes_verdict"]["R3"] is True)
    ok("every repository module loaded by the analysis is already loaded before the gate (fingerprint complete)",
       set(local_modules()) == set(MODS_AT_IMPORT), [m for m in local_modules() if m not in MODS_AT_IMPORT])
    print(f"selftest: {sum(out)}/{len(out)}")
    return all(out)


MODS_AT_IMPORT = local_modules()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    gr = ap.add_mutually_exclusive_group(required=True)
    gr.add_argument("--selftest", action="store_true")
    gr.add_argument("--fit", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.out:
        sys.exit("--out required")
    fit(a.out)
