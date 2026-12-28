"""Programme L, step L4 (DRAFT of step L-3, pre-freeze): opening of the observed daily response, ONLY for the contrasts that
passed L2 (calibrated and with power), per docs/PROTOCOL_LOCAL_DQ_L1_DRAFT.md and L2 section 7.

Pillar: quenching HMI; eq. (1)-(2), the two forms of eq. (8) at the scale of a single region, prediction 3 of section 11.
Associations only, no causal reading; tau_loc is regional, distinct from the hemispheric tau.

Gate (checked before ANY access to the response, in this order): (1) freeze receipts of L1+L2, code, configuration and seeds
exist and every recorded SHA-256 matches the files; (2) L2_RESULT.json exists, its SHA-256 matches the one recorded in the L2
outcome acceptance file, and the list of contrasts 'calibrato e con potenza' is not empty. With an empty list access stays
closed. The reader then applies the column whitelist below and logs every access (path, columns, SHA-256, rows) in ACCESS.json.

    .venv/bin/python scripts/local_dq_l14_l4.py --check-gate          (no response access)
    .venv/bin/python scripts/local_dq_l14_l4.py --open                (only after the L2 outcome is accepted)
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local_dq_l14 as S  # noqa: E402
import local_dq_l14_campaign as C  # noqa: E402

ROOT = S.ROOT
EPOCHS = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/risultati/EPOCHS.csv"
L2_OUT = ROOT / "results/LOCAL_DQ_L1L4"
L4_OUT = L2_OUT / "L4"
FREEZE_RECEIPTS = (ROOT / "docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json", ROOT / "docs/LOCAL_DQ_L14_CODE_FREEZE.json")
L2_ACCEPT = ROOT / "reviews/QUENCHING_LOCALE_20261228/ESITO_L2_ACCETTATO.json"   # {"L2_RESULT_sha256": ..., "codex": "ACCETTO"}
# response columns admitted per contrast family (L1 sections 1-2); nothing else of EPOCHS.csv is ever read
RESPONSE_COLS = ("HARPNUM", "T_REC", "status", "valid_bl", "npos", "nneg", "d_cm", "lat_mean_deg", "sintilt", "hale_sign")
FAMILY_OF = {"primario": "P", "nord_sud": "NS", "rami": "BR"}
# fingerprints that the receipts must carry (CODICE_L3_R1): protocols, code, configuration, seeds and the design opened here
REQUIRED_FILES = ("docs/PROTOCOL_LOCAL_DQ_L1.md", "docs/PROTOCOL_LOCAL_DQ_L2.md", "scripts/local_dq_l14.py",
                  "scripts/local_dq_l14_kernels.py", "scripts/local_dq_l14_campaign.py", "scripts/local_dq_l14_l4.py",
                  "scripts/local_dq_l0.py", "results/LOCAL_DQ_L1L4/design.pkl", "results/LOCAL_DQ_L1L4/CONFIG.json")
N_BOOT_L4 = 2000


class GateError(RuntimeError):
    pass


def gate():
    """Returns the list of contrasts allowed to open; raises GateError otherwise (no response read)."""
    for rp in FREEZE_RECEIPTS:
        if not rp.exists():
            raise GateError(f"freeze receipt missing: {rp.relative_to(ROOT)}")
        rec = json.loads(rp.read_text())
        if not rec.get("files"):
            raise GateError(f"freeze receipt without file fingerprints: {rp.relative_to(ROOT)}")
        for rel, h in rec["files"].items():
            p = ROOT / rel
            if not p.exists() or S.sha(p) != h:
                raise GateError(f"frozen file changed or missing: {rel}")
    listed = set()
    for rp in FREEZE_RECEIPTS:
        listed |= set(json.loads(rp.read_text())["files"])
    absent = [f for f in REQUIRED_FILES if f not in listed]
    if absent or not any(f.startswith("docs/SEED_REGISTRY_ADDENDUM_") for f in listed):
        raise GateError(f"receipts without the mandatory fingerprints: {absent or 'seed addendum'}")
    res_p = L2_OUT / "L2_RESULT.json"
    if not res_p.exists() or not L2_ACCEPT.exists():
        raise GateError("L2 outcome not available or not accepted")
    acc = json.loads(L2_ACCEPT.read_text())
    if acc.get("codex") != "ACCETTO" or acc.get("L2_RESULT_sha256") != S.sha(res_p):
        raise GateError("L2 outcome acceptance missing or L2_RESULT.json changed")
    res = json.loads(res_p.read_text())
    passed = [k for k, v in res["outcomes"].items() if k in FAMILY_OF and v == "calibrato e con potenza"]
    if not passed:
        raise GateError("no contrast passed L2: access to the response stays closed")
    return passed, res


class ResponseReader:
    """Whitelist reader of the observed response with an access log (ACCESS.json)."""

    def __init__(self, passed, res_sha):
        self.log = dict(passed_contrasts=passed, L2_RESULT_sha256=res_sha, reads=[])

    def read_epochs(self):
        df = pd.read_csv(EPOCHS, usecols=list(RESPONSE_COLS))
        self.log["reads"].append(dict(path=str(EPOCHS.relative_to(ROOT)), columns=list(RESPONSE_COLS), sha256=S.sha(EPOCHS),
                                      rows=len(df)))
        return df

    def save(self):
        L4_OUT.mkdir(parents=True, exist_ok=True)
        (L4_OUT / "ACCESS.json").write_text(json.dumps(self.log, indent=1))


def observed_epochs(Dg, E):
    """L0 primary epochs with L0 predictors (T, Tdot) and the observed response e = H d cos(lat) sin(gamma) (Mm), with
    gamma = sign(lat) asin(sin alpha) (R1/C2 convention); L1 section 1 filters; at least two epochs per HARP-branch."""
    ep, M = Dg["ep"], Dg["maps"]
    P = M.iloc[ep["i"]][["HARPNUM", "T_REC"]].reset_index(drop=True)
    R = P.merge(E, on=["HARPNUM", "T_REC"], how="left")
    lat, d, st, H = (R[c].to_numpy(float) for c in ("lat_mean_deg", "d_cm", "sintilt", "hale_sign"))
    resp = ((R.status == "ok").to_numpy() & (R.valid_bl.to_numpy(float) == 1) & (R.npos.to_numpy(float) >= S.MIN_POL_PX)
            & (R.nneg.to_numpy(float) >= S.MIN_POL_PX) & np.isfinite(d) & (np.nan_to_num(d) > 0) & np.isfinite(lat)
            & np.isfinite(st) & np.isin(H, (-1, 1)))
    T = M.T_value_G.to_numpy(float)[ep["i"]]
    tdot = ep["tdot_l0"].astype(float)
    ok = np.isfinite(T) & (T > 0) & np.isfinite(tdot)
    sel = ok & resp
    key = ep["harp"] * 2 + ep["branch"]
    sel &= pd.Series(sel.astype(int)).groupby(key).transform("sum").to_numpy() >= 2
    e = H * (d / 1e8) * np.cos(np.radians(lat)) * np.sign(lat) * st
    comp = dict(d=d / 1e8, sing_H=H * np.sign(lat) * st, coslat=np.cos(np.radians(lat)))
    lon = M.LON.to_numpy(float)[ep["i"]]
    b0 = M.CRLT_OBS.to_numpy(float)[ep["i"]]
    X = dict(sel=sel, T=T, Tdot=tdot, e=e, x=lon / S.LON_SCALE, b0=b0, key=key, harp=ep["harp"], branch=ep["branch"],
             hemi=ep["hemi"])
    return X, comp, dict(n_primary=int(len(sel)), n_ok=int(ok.sum()), n_resp=int((ok & resp).sum()), n_sel=int(sel.sum()))


def signed_contrast_mm(X, y, refs, th, levels):
    """Median over HARPs of e_ir (q_high - q_low) at G = 1, each HARP with the same total weight (L1 section 4)."""
    a, b = th[0], th[1]
    dq = S.q_of(a, b, refs["T_ref"], refs["v75"]) - S.q_of(a, b, refs["T_ref"], refs["v25"])
    s = X["sel"]
    df = pd.DataFrame(dict(h=X["harp"][s], k=X["key"][s]))
    lv = pd.Series(levels, index=np.unique(X["key"][s]))
    per_h = df.drop_duplicates("k").assign(c=lambda q: lv.reindex(q.k).to_numpy() * dq).groupby("h").c.mean()
    return float(np.median(per_h))


def open_response(workers=1):
    passed, res = gate()
    rd = ResponseReader(passed, S.sha(L2_OUT / "L2_RESULT.json"))
    import pickle
    with open(L2_OUT / "design.pkl", "rb") as f:
        Dg = pickle.load(f)
    refs = Dg["refs"]
    E = rd.read_epochs()
    rd.save()
    X, comp, counts = observed_epochs(Dg, E)
    S.USE_FAST_FIT = True
    al = res["alpha"]
    sup = C.supports(X, refs)
    out = dict(counts=counts, passed=passed, alpha=al, S_star=res["S_star"], d2_star=res["d2_star"], support=sup,
               support_counts={f: C.support(X, refs, group=g)["counts"] for f, g in (("P", None), ("NS", X["hemi"]),
                                                                                     ("BR", X["branch"]))})
    nh = len(np.unique(X["harp"][X["sel"]]))
    W = C._boot_weights(np.random.default_rng(C.key(C.SEED_BAND, 99, 2, 0, 0, C.STREAM["BOOT"])), nh, N_BOOT_L4)
    fams = tuple(FAMILY_OF[p] for p in passed)          # only the admitted families are fitted (CODICE_L3_R1)
    r = C.analyse(X, X["e"], refs, W, families=fams, sup=sup)
    if "P" in fams:
        D = C._fitdata(X, X["e"], refs=refs)
        free0 = np.ones(5, bool)
        free0[:2] = False
        m0 = S._fit(D, free0, np.zeros(5))
        m = S.fit_m1_m2(D)
        P = r["P"]
        out["models"] = dict(M0_sse=m0["sse"], M1_sse=m["sse1"], M2_sse=m["sse2"], stat=m["stat"], a=m["a"], b=m["b"][0],
                             favour=C._fav(r, res["S_star"]))
        tau_ok = bool(res["outcomes"].get("ellipse_calibrated")) and sup["P"]
        out["primary"] = dict(delta=P["delta"], interval=C._interval(P, al["P"]),
                              signed_contrast_mm=signed_contrast_mm(X, X["e"], refs, np.r_[m["a"], m["b"]],
                                                                    S._fit(D, np.ones(5, bool), np.r_[m["a"], m["b"], m["c"]])["e"]),
                              tau_loc_interval=C.finite_tau(P, res["d2_star"]) if tau_ok else None,
                              tau_loc_note=None if tau_ok else "regione congiunta non calibrata o appoggio assente: τ_loc non riportato")
        # descriptive decomposition (L1 section 2): the same model on d and on sin(gamma) H, cos(lat) as a control
        out["decomposition"] = {k: S.fit_m1_m2(C._fitdata(X, v, refs=refs))["delta"][0] for k, v in comp.items()}
    if "NS" in fams:
        out["nord_sud"] = dict(delta=r["NS"]["delta"], diff=r["NS"]["diff"], interval=C._interval(r["NS"], al["NS"]))
    if "BR" in fams:
        iv = C._interval(r["BR"], al["BR"])
        cls = "non decidibile" if iv is None else ("equivalenza" if -10 < iv[0] and iv[1] < 10 else
                                                   ("asimmetria" if iv[0] > 10 or iv[1] < -10 else "non decidibile"))
        out["rami"] = dict(delta=r["BR"]["delta"], diff=r["BR"]["diff"], interval=iv, classe=cls)
    # robustness (non-decisional, L1 section 5.3): |dLON| <= 30 deg is the support rule; T' instead of T; age covariate
    out["robustness"] = robustness(Dg, X, refs)
    L4_OUT.mkdir(parents=True, exist_ok=True)
    (L4_OUT / "L4_RESULT.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def robustness(Dg, X, refs):
    """Non-decisional checks: T' (p99.9) as predictor with its own derivative from L0 maps; additive control with HARP-branch
    intercepts and T~^2, Tdot~^2 terms (contrast in Mm)."""
    out = {}
    M, ep = Dg["maps"], Dg["ep"]
    Tp = M.Tp_G.to_numpy(float)
    tdp = (Tp[ep["ip"]] - Tp[ep["im"]]) / ep["dt_d"]
    Xp = dict(X, T=Tp[ep["i"]], Tdot=tdp, sel=X["sel"] & np.isfinite(tdp) & np.isfinite(Tp[ep["i"]]))
    out["T_prime"] = S.fit_m1_m2(C._fitdata(Xp, X["e"], refs=refs))["delta"][0]
    s = X["sel"]
    u, v = (X["T"][s] / S.T_SCALE) ** 2, (X["Tdot"][s] / S.TDOT_SCALE) ** 2
    k = pd.factorize(X["key"][s])[0]
    Z = np.column_stack([u, v, X["x"][s], X["x"][s] ** 2, X["b0"][s] / S.B0_SCALE])
    y = X["e"][s]
    # within-HARP-branch demeaning = HARP-branch intercepts
    dm = lambda a: a - pd.Series(a).groupby(k).transform("mean").to_numpy()  # noqa: E731
    beta = np.linalg.lstsq(np.column_stack([dm(c) for c in Z.T]), dm(y), rcond=None)[0]
    dv = (refs["v75"] / S.TDOT_SCALE) ** 2 - (refs["v25"] / S.TDOT_SCALE) ** 2
    out["additive_contrast_mm"] = float(beta[1] * dv)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check-gate", action="store_true")
    g.add_argument("--open", action="store_true")
    a = ap.parse_args()
    try:
        if a.check_gate:
            print(json.dumps(dict(gate="open", contrasts=gate()[0])))
            return
        print(json.dumps(open_response(), indent=1, default=float))
    except GateError as exc:
        print(json.dumps(dict(gate="closed", reason=str(exc))))
        sys.exit(2)


if __name__ == "__main__":
    main()
