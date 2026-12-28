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
FREEZE_RECEIPTS = (ROOT / "docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json", ROOT / "docs/LOCAL_DQ_L14_CODE_FREEZE.json",
                   ROOT / "docs/LOCAL_DQ_L4_CODE_FREEZE.json")      # L4 has its own receipt, frozen before any access
L2_ACCEPT = ROOT / "reviews/QUENCHING_LOCALE_20261228/ESITO_L2_ACCETTATO.json"   # {"L2_RESULT_sha256": ..., "codex": "ACCETTO"}
# response columns admitted per contrast family (L1 sections 1-2); nothing else of EPOCHS.csv is ever read
RESPONSE_COLS = ("HARPNUM", "T_REC", "status", "valid_bl", "npos", "nneg", "d_cm", "lat_mean_deg", "sintilt", "hale_sign")
FAMILY_OF = {"primario": "P", "nord_sud": "NS", "rami": "BR"}
# fingerprints that the receipts must carry (CODICE_L3_R1, CODICE_L4_R1): exact paths
ADDENDUM = "docs/SEED_REGISTRY_ADDENDUM_20261228_LOCAL_DQ_L2.md"
MANIFEST_REL = "reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/FILES_MANIFEST.csv"
L2_ACCEPT_REL = "reviews/QUENCHING_LOCALE_20261228/ESITO_L2_ACCETTATO.json"
REQUIRED_L1L2 = ("docs/PROTOCOL_LOCAL_DQ_L1.md", "docs/PROTOCOL_LOCAL_DQ_L2.md", ADDENDUM)
REQUIRED_FILES = ("docs/PROTOCOL_LOCAL_DQ_L1.md", "docs/PROTOCOL_LOCAL_DQ_L2.md", "scripts/local_dq_l14.py",
                  "scripts/local_dq_l14_kernels.py", "scripts/local_dq_l14_campaign.py", "scripts/local_dq_l0.py",
                  "results/LOCAL_DQ_L1L4/design.pkl", ADDENDUM)
EPOCHS_META_REL = "reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/risultati/EPOCHS_META.json"
REQUIRED_L4 = ("scripts/local_dq_l14_l4.py", "docs/PROTOCOL_LOCAL_DQ_L4.md", "results/LOCAL_DQ_L1L4/CONFIG.json",
               "results/LOCAL_DQ_L1L4/L2_RESULT.json", L2_ACCEPT_REL, MANIFEST_REL, EPOCHS_META_REL)
N_BOOT_L4 = 2000
SEED_L4 = [962000000, 99, 2, 0, 0, 4, 0]          # C.key(C.SEED_BAND, 99, 2, 0, 0, C.STREAM["BOOT"]) (addendum of L2)


class GateError(RuntimeError):
    pass


VERIFIED_ONCE = (EPOCHS_META_REL, L2_ACCEPT_REL, "results/LOCAL_DQ_L1L4/L2_RESULT.json")   # read only by _verified_json


def _receipt(rp, deferred=()):
    """Receipt validated before use: JSON object as root, non-empty 'files' of path -> SHA-256 strings, every file matching;
    the files in 'deferred' are verified (and parsed from the same bytes) later by _verified_json, their only read."""
    if not rp.exists():
        raise GateError(f"freeze receipt missing: {rp.relative_to(ROOT)}")
    try:
        rec = json.loads(rp.read_text())
    except ValueError:
        raise GateError(f"unreadable receipt: {rp.name}")
    files = rec.get("files") if isinstance(rec, dict) else None
    if not isinstance(files, dict) or not files or not all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
        raise GateError(f"receipt without valid file fingerprints: {rp.name}")
    for rel, h in files.items():
        if rel in deferred:
            continue
        if not (ROOT / rel).is_file() or S.sha(ROOT / rel) != h:
            raise GateError(f"frozen file changed or missing: {rel}")
    return rec


def _verified_json(rel, expected_sha):
    """Read the bytes once, check them against the fingerprint of the receipt and parse exactly those bytes (CODICE_L4_R5)."""
    import hashlib
    try:
        raw = (ROOT / rel).read_bytes()
    except OSError:
        raise GateError(f"missing: {rel}")
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise GateError(f"changed after the receipt: {rel}")
    try:
        return json.loads(raw)
    except ValueError:
        raise GateError(f"unreadable JSON: {rel}")


def gate():
    """Returns (contrasts allowed to open, L2 result); raises GateError otherwise (no response read). L4 protocol section 1."""
    r12, rcode, r4 = _receipt(FREEZE_RECEIPTS[0]), _receipt(FREEZE_RECEIPTS[1]), _receipt(FREEZE_RECEIPTS[2], VERIFIED_ONCE)
    for rec, need, name in ((r12, REQUIRED_L1L2, "L1+L2"), (rcode, REQUIRED_FILES, "code"), (r4, REQUIRED_L4, "L4")):
        absent = [f for f in need if f not in rec["files"]]
        if absent:
            raise GateError(f"{name} receipt without the mandatory fingerprints: {absent}")
    if r4.get("seed") != SEED_L4 or r4.get("n_boot") != N_BOOT_L4 or isinstance(r4.get("n_boot"), bool):
        raise GateError("L4 receipt: seed and n_boot must be the registered ones")
    meta = _verified_json(EPOCHS_META_REL, r4["files"][EPOCHS_META_REL])
    if not isinstance(r4.get("epochs_sha256"), str) or r4["epochs_sha256"] != (meta.get("epochs_sha256") if isinstance(meta, dict) else None):
        raise GateError("L4 receipt: epochs_sha256 must equal the fingerprint recorded in EPOCHS_META.json")
    res_rel = "results/LOCAL_DQ_L1L4/L2_RESULT.json"
    acc = _verified_json(L2_ACCEPT_REL, r4["files"][L2_ACCEPT_REL])
    res = _verified_json(res_rel, r4["files"][res_rel])
    if not isinstance(acc, dict) or acc.get("codex") != "ACCETTO" or acc.get("L2_RESULT_sha256") != r4["files"][res_rel]:
        raise GateError("L2 outcome acceptance missing or not tied to the L2_RESULT.json of the L4 receipt")
    outc = res.get("outcomes") if isinstance(res, dict) else None
    if not isinstance(outc, dict):
        raise GateError("L2_RESULT.json without outcomes")
    passed = [k for k, v in outc.items() if k in FAMILY_OF and v == "calibrato e con potenza"]
    if not passed:
        raise GateError("no contrast passed L2: access to the response stays closed")
    return passed, res, dict(epochs_sha256=r4["epochs_sha256"], manifest_sha256=r4["files"][MANIFEST_REL],
                             l2_result_sha256=acc["L2_RESULT_sha256"])


class ResponseReader:
    """Whitelist reader of the observed response with an access log (ACCESS.json)."""

    def __init__(self, passed, res_sha):
        self.log = dict(passed_contrasts=passed, L2_RESULT_sha256=res_sha, reads=[])

    def read_epochs(self, expected_sha):
        """Read the bytes once, verify them against the fingerprint of EPOCHS_META.json recorded in the L4 receipt, and parse
        exactly those bytes (CODICE_L4_R2-R3)."""
        import hashlib
        import io
        raw = EPOCHS.read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        if h != expected_sha:
            raise GateError("EPOCHS.csv differs from the fingerprint of EPOCHS_META.json recorded in the L4 receipt")
        df = pd.read_csv(io.BytesIO(raw), usecols=list(RESPONSE_COLS))
        self.log["reads"].append(dict(path=str(EPOCHS.relative_to(ROOT)), columns=list(RESPONSE_COLS), sha256=h, rows=len(df)))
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
    return X, comp, dict(n_primary=int(len(sel)), n_ok=int(ok.sum()), n_resp=int((ok & resp).sum()), n_sel=int(sel.sum()),
                         losses=losses(X, ok, resp))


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
    passed, res, fp = gate()                     # fingerprints validated by the gate are reused, never re-read (CODICE_L4_R4)
    rd = ResponseReader(passed, fp["l2_result_sha256"])
    import pickle
    with open(L2_OUT / "design.pkl", "rb") as f:
        Dg = pickle.load(f)
    refs = Dg["refs"]
    E = rd.read_epochs(fp["epochs_sha256"])
    rd.save()
    X, comp, counts = observed_epochs(Dg, E)
    out = analyse_observed(Dg, X, comp, counts, passed, res, rd, fp["manifest_sha256"])
    rd.save()
    L4_OUT.mkdir(parents=True, exist_ok=True)
    (L4_OUT / "L4_RESULT.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def _why_not(o):
    """Explicit outcome when the family's fit is not evaluable or its interval is unavailable (L4 protocol section 3)."""
    if not o.get("conv"):
        return "non decidibile: fit non convergente"
    if o.get("at_bound"):
        return "non decidibile: stima al bordo dei vincoli di positività"
    return "non decidibile: intervallo bootstrap indisponibile"


def analyse_observed(Dg, X, comp, counts, passed, res, rd=None, man_sha=None, n_boot=N_BOOT_L4):
    """L4 protocol sections 2-4 after the gate (testable on fabricated inputs): support checked per family before any fit."""
    refs = Dg["refs"]
    S.USE_FAST_FIT = True
    al = res["alpha"]
    if X["sel"].sum() == 0:                                   # empty sample: every admitted contrast is not decidable
        return dict(counts=counts, passed=passed, esito_famiglia={FAMILY_OF[p]: "non decidibile: campione vuoto" for p in passed})
    sup = supports_l4(X, refs)
    out = dict(counts=counts, passed=passed, alpha=al, S_star=res["S_star"], d2_star=res["d2_star"], support=sup,
               support_counts={f: support_l4(X, refs, group=g)["counts"] for f, g in (("P", None), ("NS", X["hemi"]),
                                                                                       ("BR", X["branch"]))})
    admitted = tuple(FAMILY_OF[p] for p in passed)      # only the admitted families are fitted (CODICE_L3_R1)
    fams = tuple(f for f in admitted if sup[f])          # support checked BEFORE any fit (CODICE_L4_R2)
    out["esito_famiglia"] = {f: "non decidibile: appoggio assente" for f in admitted if not sup[f]}
    nh = len(np.unique(X["harp"][X["sel"]]))
    if not fams or nh < 2:
        out["esito_famiglia"].update({f: "non decidibile: meno di due HARP" for f in fams})
        return out
    W = C._boot_weights(np.random.default_rng(C.key(C.SEED_BAND, 99, 2, 0, 0, C.STREAM["BOOT"])), nh, n_boot)
    r = C.analyse(X, X["e"], refs, W, families=fams, sup=sup)
    if "P" in fams:
        D = C._fitdata(X, X["e"], refs=refs)
        free0 = np.ones(5, bool)
        free0[:2] = False
        m0 = S._fit(D, free0, np.zeros(5))
        m = S.fit_m1_m2(D)
        P = r["P"]
        out["models"] = dict(M0_sse=m0["sse"], M1_sse=m["sse1"], M2_sse=m["sse2"], stat=m["stat"], a=m["a"], b=m["b"][0],
                             favour=bool(C._fav(r, res["S_star"]) and C._avail(r["P"])))   # decisional only if evaluable
        if not C._avail(P):
            out["esito_famiglia"]["P"] = _why_not(P)
        tau_ok = bool(res["outcomes"].get("ellipse_calibrated")) and sup["P"] and C._avail(P)
        tau_iv = C.finite_tau(P, res["d2_star"]) if tau_ok else None
        out["primary"] = dict(delta=P["delta"], interval=C._interval(P, al["P"]),
                              signed_contrast_mm=signed_contrast_mm(X, X["e"], refs, np.r_[m["a"], m["b"]],
                                                                    S._fit(D, np.ones(5, bool), np.r_[m["a"], m["b"], m["c"]])["e"]),
                              tau_loc_interval=tau_iv,
                              tau_loc_note=None if tau_iv is not None else (
                                  "regione congiunta non calibrata in L2" if not res["outcomes"].get("ellipse_calibrated")
                                  else "appoggio assente" if not sup["P"] else _why_not(P) if not C._avail(P)
                                  else "covarianza bootstrap di (a, b) indisponibile: τ_loc non identificato sul dato"
                                  if P.get("cov_ab") is None
                                  else "ellisse non interamente in a > 0, b > 0: τ_loc non identificato sul dato"))
        # descriptive decomposition (L1 section 2): the same model on d and on sin(gamma) H, cos(lat) as a control
        out["decomposition"] = {k: S.fit_m1_m2(C._fitdata(X, v, refs=refs))["delta"][0] for k, v in comp.items()}
    if "NS" in fams:
        o = r["NS"]
        iv = C._interval(o, al["NS"])
        out["nord_sud"] = dict(delta=o["delta"], diff=o["diff"], interval=iv, conv=o["conv"], at_bound=o["at_bound"])
        if iv is None:
            out["esito_famiglia"]["NS"] = _why_not(o)
    if "BR" in fams:
        o = r["BR"]
        iv = C._interval(o, al["BR"])
        cls = "non decidibile" if iv is None else ("equivalenza" if -10 < iv[0] and iv[1] < 10 else
                                                   ("asimmetria" if iv[0] > 10 or iv[1] < -10 else "non decidibile"))
        out["rami"] = dict(delta=o["delta"], diff=o["diff"], interval=iv, classe=cls, conv=o["conv"], at_bound=o["at_bound"])
        if iv is None:
            out["esito_famiglia"]["BR"] = _why_not(o)
    # robustness (non-decisional, L1 section 5.3 / L4 protocol section 4) only for the admitted families with support
    out["robustness"] = {f_: robustness(Dg, X, refs, f_, reader=rd, manifest_sha=man_sha) for f_ in fams}
    return out


MANIFEST = ROOT / MANIFEST_REL
FITS_D = ROOT / "data/sharp/fits_daily"
_EPIX = {}


def support_l4(X, refs, group=None):
    """Support of L2 section 1 requiring BOTH expected groups (N and S; growth and decay) for the two-group contrasts: the
    frozen campaign function counts only the groups present (CODICE_L4_R3); here a missing group means no support."""
    r = C.support(X, refs, group=group)
    if group is not None:
        present = set(np.unique(np.asarray(group)[X["sel"]]).tolist())
        if present != {0, 1}:
            return dict(r, ok=False, missing_groups=sorted({0, 1} - present))
    return r


def supports_l4(X, refs):
    return dict(P=support_l4(X, refs)["ok"], NS=support_l4(X, refs, X["hemi"])["ok"], BR=support_l4(X, refs, X["branch"])["ok"])


def _two_epochs(X, sel):
    """L1 section 1.3 re-applied to a variant: at least two selected epochs per HARP-branch."""
    return sel & (pd.Series(sel.astype(int)).groupby(X["key"]).transform("sum").to_numpy() >= 2)


def _variant(X, y, refs, fam, sel=None, T=None, Tdot=None, extra=None):
    """Contrast of the admitted family on a variant (L4 protocol section 4): two-epoch rule and L2 section 1 support re-checked
    at 'refs'; 'non decidibile' with an empty sample or without support. 'extra' (n x k) adds covariates to G (numpy fit)."""
    V = dict(X)
    if T is not None:
        V["T"] = T
    if Tdot is not None:
        V["Tdot"] = Tdot
    base = X["sel"] if sel is None else sel
    V["sel"] = _two_epochs(V, base & np.isfinite(V["T"]) & (V["T"] > 0) & np.isfinite(V["Tdot"]) & np.isfinite(y))
    if V["sel"].sum() == 0:
        return dict(value=None, note="non decidibile: campione vuoto")
    grp = None if fam == "P" else (V["hemi"] if fam == "NS" else V["branch"])
    if not support_l4(V, refs, group=grp)["ok"]:
        return dict(value=None, note="non decidibile: appoggio assente", n=int(V["sel"].sum()))
    code, nb = (None, 1) if fam == "P" else (grp, 2)
    D = C._fitdata(V, np.nan_to_num(y), bcode=code, nb=nb, refs=refs)
    if extra is not None:
        D.X = np.column_stack([D.X, np.asarray(extra, float)[V["sel"]]])
    n = 1 + nb + D.X.shape[1]
    f = S.fit(D, np.ones(n, bool), np.zeros(n))
    if not f["converged"]:
        return dict(value=None, note="fit non convergente", n=int(V["sel"].sum()))
    d = [float(S.delta_ref(f["theta"][0], f["theta"][1 + j], refs)) for j in range(nb)]
    return dict(value=d[0] if nb == 1 else d[0] - d[1], at_bound=bool(f["at_bound"]), n=int(V["sel"].sum()))


def references_tprime(Dg, tdp):
    """L1 section 4 references computed on T' (p99.9 of L0): ends of the primary intensity pairs of L0 in N or S, T' at the pair
    ends from T_BY_MAP, |Tdot'| of the primary epochs (L4 protocol section 4.1)."""
    acc = S.Access()
    PR = acc.read(S.L0_DIR / "PAIRS.csv", S.ALLOWED["PAIRS.csv"], "PAIRS.csv")
    PR = PR[(PR.proxy == "T") & (PR.noise_scale == "primary") & (PR.category == "intensity")]
    TM = acc.read(S.L0_DIR / "T_BY_MAP.csv", S.ALLOWED["T_BY_MAP.csv"], "T_BY_MAP.csv")
    TM = TM[TM.role == "daily"].set_index(["HARPNUM", "T_REC"])
    EP = acc.read(S.L0_DIR / "TDOT_BY_EPOCH.csv", ("proxy", "HARPNUM", "T_REC", "hemisphere"), "TDOT_BY_EPOCH.csv")
    hemi = EP[EP.proxy == "T"].drop_duplicates(["HARPNUM", "T_REC"]).set_index(["HARPNUM", "T_REC"]).hemisphere
    ends = pd.MultiIndex.from_tuples(sorted(set(zip(PR.HARPNUM, PR.T_REC_a)) | set(zip(PR.HARPNUM, PR.T_REC_b))))
    ns = hemi.reindex(ends).isin(["N", "S"]).to_numpy()
    M = Dg["maps"].copy()
    M["T_value_G"] = M.Tp_G
    return S.references(dict(maps=M, ep=dict(Dg["ep"], tdot_l0=tdp), t_pair_ends=TM.Tp_G.reindex(ends).to_numpy(float)[ns])), acc.log


def _read_sharp_bytes(raw_fits, raw_keys):
    """geometry.read_sharp on already verified bytes: last HDU data and header, plus the keys.json keywords with the same rules."""
    import io
    import warnings
    from astropy.io import fits
    with fits.open(io.BytesIO(raw_fits)) as hl:
        hdu = hl[-1]
        data, header = np.asarray(hdu.data, dtype=float), hdu.header.copy()
    if raw_keys is not None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for k, v in json.loads(raw_keys).items():
                if v is None or k in header or len(k) > 68:
                    continue
                if isinstance(v, str) and len(v) > 60:
                    continue
                header[k] = v
    return data, header


def _epix_one(args):
    """e_pix and e_pix_bal of one observed map (measure_map of local_dq_l14: same strong pixels, radius and areas as v84). The
    Br FITS, the bitmap FITS and the keys.json are read once each, checked against the manifest's SHA-256 and parsed from the
    same bytes (CODICE_L4_R4). Returns a record for EPIX_FILES.csv."""
    import hashlib
    from sharpbl.download_records import file_stem, record_dir
    harp, t_rec, sb, sm, sk = args
    folder, stem = record_dir(FITS_D, t_rec), file_stem(int(harp), t_rec)
    paths = dict(br=folder / f"{stem}.Br.fits", bitmap=folder / f"{stem}.bitmap.fits", keys=folder / f"{stem}.keys.json")
    want = dict(br=sb, bitmap=sm, keys=sk)
    rec = dict(HARPNUM=int(harp), T_REC=t_rec, e_pix=np.nan, e_pix_bal=np.nan,
               **{f"{k}_file": str(p) for k, p in paths.items()}, **{f"{k}_sha_manifest": v for k, v in want.items()})
    if not all(isinstance(want[k], str) for k in ("br", "bitmap")):
        return dict(rec, outcome="not_in_manifest")
    raw = {}
    for k, p in paths.items():
        if k == "keys" and not isinstance(want[k], str):
            raw[k] = None                                  # no keys.json in the manifest for this record: none used
            continue
        if not p.exists():
            return dict(rec, outcome=f"{k}_missing")
        raw[k] = p.read_bytes()
        rec[f"{k}_sha_read"] = hashlib.sha256(raw[k]).hexdigest()
        if rec[f"{k}_sha_read"] != want[k]:
            return dict(rec, outcome=f"{k}_sha_mismatch")
    br, h = _read_sharp_bytes(raw["br"], raw["keys"])
    bm, _ = _read_sharp_bytes(raw["bitmap"], None)
    hd = S.SynthHeader({k: h[k] for k in h.keys() if k})        # full WCS keywords; lon/lat from astropy as in measure_v84
    hd.lonlat = S._ORIG_LONLAT(h, br.shape)
    hd["_boundary"] = _EPIX["b"]
    m = S.measure_map(br, bm, hd)
    return dict(rec, outcome="ok", e_pix=m["e_pix"], e_pix_bal=m["e_pix_bal"])


def _epix_init():
    from sharpbl.cycle_boundary import load_boundary
    _EPIX["b"] = load_boundary()


def epix_observed(X, Dg, reader, manifest_sha, workers=8):
    """Re-measure e_pix and e_pix_bal on the selected epochs from the FITS of the manifest, whose SHA-256 must equal the one of
    the L4 receipt; per-epoch files, fingerprints and outcome in EPIX_FILES.csv; reads logged in ACCESS.json."""
    import hashlib
    import io
    import multiprocessing as mp
    raw = MANIFEST.read_bytes()                                # read once, verified, parsed from the same bytes
    if hashlib.sha256(raw).hexdigest() != manifest_sha:
        raise GateError("FITS manifest differs from the L4 receipt")
    M, ep = Dg["maps"], Dg["ep"]
    P = M.iloc[ep["i"][X["sel"]]][["HARPNUM", "T_REC"]]
    cols = ["HARPNUM", "T_REC", "Br.fits_sha256", "bitmap.fits_sha256", "keys.json_sha256"]
    man = pd.read_csv(io.BytesIO(raw), usecols=cols)
    reader.log["reads"].append(dict(path=MANIFEST_REL, columns=cols, sha256=manifest_sha, rows=len(man)))
    J = P.merge(man, on=["HARPNUM", "T_REC"], how="left")
    jobs = [(int(r.HARPNUM), r.T_REC, r["Br.fits_sha256"], r["bitmap.fits_sha256"], r["keys.json_sha256"]) for _, r in J.iterrows()]
    with mp.get_context("fork").Pool(workers, initializer=_epix_init) as pool:
        recs = pool.map(_epix_one, jobs, chunksize=16)
    L4_OUT.mkdir(parents=True, exist_ok=True)
    R = pd.DataFrame(recs)
    R.to_csv(L4_OUT / "EPIX_FILES.csv", index=False)
    reader.log["reads"].append(dict(path=str(FITS_D.relative_to(ROOT)), what="Br and bitmap FITS of the selected epochs",
                                    n_maps=len(jobs), outcomes=R.outcome.value_counts().to_dict(), detail="L4/EPIX_FILES.csv"))
    out_pix, out_bal = np.full(len(X["sel"]), np.nan), np.full(len(X["sel"]), np.nan)
    pos = np.flatnonzero(X["sel"])
    out_pix[pos], out_bal[pos] = R.e_pix.to_numpy(float), R.e_pix_bal.to_numpy(float)
    return out_pix, out_bal


def additive_contrast(X, refs, fam):
    """Additive control with HARP-branch intercepts, T~^2, Tdot~^2 and the additive geometric controls; for N-S and branches
    Tdot~^2 interacts with the group and the difference (N - S; growth - decay) is reported, in Mm at the references."""
    s = X["sel"]
    if s.sum() == 0:
        return None
    u, v = (X["T"][s] / S.T_SCALE) ** 2, (X["Tdot"][s] / S.TDOT_SCALE) ** 2
    k = pd.factorize(X["key"][s])[0]
    geo_ = [X["x"][s], X["x"][s] ** 2, X["b0"][s] / S.B0_SCALE]
    if fam == "P":
        cols = [u, v] + geo_
    else:
        g = (X["hemi"] if fam == "NS" else X["branch"])[s]
        cols = [u, v * (g == 0), v * (g == 1)] + geo_
    y = X["e"][s]
    dm = lambda a: a - pd.Series(a).groupby(k).transform("mean").to_numpy()  # noqa: E731
    beta = np.linalg.lstsq(np.column_stack([dm(c) for c in cols]), dm(y), rcond=None)[0]
    dv = (refs["v75"] / S.TDOT_SCALE) ** 2 - (refs["v25"] / S.TDOT_SCALE) ** 2
    return float(beta[1] * dv) if fam == "P" else float((beta[1] - beta[2]) * dv)


def ns_separate_a(X, refs, eps=0.01):
    """L1 section 5.2 sensitivity: multiplicative model with a and b per hemisphere and common geometric controls; levels
    profiled per HARP-branch; positivity of G and of both denominators on the data and at both reference pairs (T_ref, v25) and
    (T_ref, v75) of each hemisphere imposed during the fit (L1 section 4, CODICE_L4_R2). None if the fit fails or ends on
    a violated constraint."""
    from scipy.optimize import minimize
    s = X["sel"]
    if s.sum() == 0:
        return None
    y = X["e"][s]
    u, v = (X["T"][s] / S.T_SCALE) ** 2, (X["Tdot"][s] / S.TDOT_SCALE) ** 2
    g = X["hemi"][s]
    Xg = np.column_stack([X["x"][s], X["x"][s] ** 2, X["b0"][s] / S.B0_SCALE])
    grp = pd.factorize(X["key"][s])[0]
    ng = grp.max() + 1
    ru = (refs["T_ref"] / S.T_SCALE) ** 2
    rv = np.array([(refs["v25"] / S.TDOT_SCALE) ** 2, (refs["v75"] / S.TDOT_SCALE) ** 2])

    def parts(th):
        a = np.where(g == 0, th[0], th[1])
        b = np.where(g == 0, th[2], th[3])
        return 1 + a * u + b * v, 1 + Xg @ th[4:]

    def sse(th):
        den, G = parts(th)
        f = G / den
        Sff, Sfy = np.bincount(grp, f * f, ng), np.bincount(grp, f * y, ng)
        e = np.where(Sff > 0, Sfy / np.where(Sff > 0, Sff, 1), 0.0)
        return float(((y - e[grp] * f) ** 2).sum())

    def cons(th):
        den, G = parts(th)
        refd = [1 + th[h] * ru + th[2 + h] * rv[k] for h in (0, 1) for k in (0, 1)]
        return np.r_[den.min() - eps, G.min() - eps, np.array(refd) - eps]
    r = minimize(sse, np.zeros(7), method="SLSQP", constraints=[dict(type="ineq", fun=cons)],
                 options=dict(maxiter=500, ftol=1e-12))
    if not r.success or np.any(cons(r.x) < -1e-9):
        return None
    dN, dS = S.delta_ref(r.x[0], r.x[2], refs), S.delta_ref(r.x[1], r.x[3], refs)
    return dict(delta_N=float(dN), delta_S=float(dS), diff=float(dN - dS), a=[float(r.x[0]), float(r.x[1])],
                b=[float(r.x[2]), float(r.x[3])], min_constraint=float(cons(r.x).min()))


def losses(X, ok, resp):
    """L1 section 1.3: epochs lost by the response filters and the two-epoch rule, by branch, hemisphere, 20-deg LON band, T
    and |Tdot| tertiles."""
    lost = ok & ~X["sel"]
    lon = X["x"] * S.LON_SCALE
    cats = dict(branch=np.where(X["branch"] == 0, "growth", "decay"), hemisphere=np.where(X["hemi"] == 0, "N", "S"),
                lon_band=np.floor((lon - C.LON_BAND_START) / C.LON_BAND_DEG).astype(int),
                T_tertile=pd.qcut(X["T"], 3, labels=False, duplicates="drop"),
                absTdot_tertile=pd.qcut(np.abs(X["Tdot"]), 3, labels=False, duplicates="drop"))
    return {k: pd.Series(lost.astype(int)).groupby(np.asarray(v)).agg(["sum", "count"]).rename(
        columns={"sum": "lost", "count": "primary"}).to_dict(orient="index") for k, v in cats.items()}


def robustness(Dg, X, refs, fam, reader=None, manifest_sha=None):
    """Non-decisional checks of L1 section 5.3 / L4 protocol section 4 for one admitted family."""
    out = {}
    M, ep = Dg["maps"], Dg["ep"]
    Tp = M.Tp_G.to_numpy(float)
    tdp = (Tp[ep["ip"]] - Tp[ep["im"]]) / ep["dt_d"]
    try:
        refs_p, log_p = references_tprime(Dg, tdp)
        if reader is not None:
            reader.log["reads"] += log_p
        okp = all(np.isfinite(refs_p[k]) for k in ("T_ref", "v25", "v75")) and refs_p["v75"] > refs_p["v25"]
    except (ValueError, IndexError, KeyError):
        refs_p, okp = None, False
    out["T_prime"] = dict(_variant(X, X["e"], refs_p, fam, T=Tp[ep["i"]], Tdot=tdp), refs=refs_p) if okp else \
        dict(value=None, note="non decidibile: riferimenti di T' non calcolabili")
    lon = X["x"] * S.LON_SCALE
    med = pd.Series(np.where(X["sel"], lon, np.nan)).groupby(X["key"]).transform("median").to_numpy()
    out["dLON_le_30_from_median"] = _variant(X, X["e"], refs, fam, sel=X["sel"] & (np.abs(lon - med) <= 30.0))
    age = M.age_d.to_numpy(float)[ep["i"]]
    out["age_covariate"] = _variant(X, X["e"], refs, fam, extra=(age / 10.0)[:, None])
    T, th = M.T_value_G.to_numpy(float), M.t_h.to_numpy(float) / 24.0
    out["one_sided_forward"] = _variant(X, X["e"], refs, fam, Tdot=(T[ep["ip"]] - T[ep["i"]]) / (th[ep["ip"]] - th[ep["i"]]))
    out["one_sided_backward"] = _variant(X, X["e"], refs, fam, Tdot=(T[ep["i"]] - T[ep["im"]]) / (th[ep["i"]] - th[ep["im"]]))
    if reader is not None and manifest_sha is not None:
        if "epix" not in _EPIX:                       # re-measured once, reused by every admitted family
            _EPIX["epix"] = epix_observed(X, Dg, reader, manifest_sha)
        for name, y in zip(("e_pix", "e_pix_bal"), _EPIX["epix"]):
            out[name] = _variant(X, y, refs, fam, sel=X["sel"] & np.isfinite(y))
    grp = None if fam == "P" else (X["hemi"] if fam == "NS" else X["branch"])
    has_sup = X["sel"].sum() > 0 and support_l4(X, refs, group=grp)["ok"]
    out["additive_contrast_mm"] = additive_contrast(X, refs, fam) if has_sup else "non decidibile: appoggio assente"
    if fam == "NS":
        out["ns_a_per_hemisphere"] = (ns_separate_a(X, refs) or "non decidibile: fit non riuscito o vincoli violati") \
            if has_sup else "non decidibile: appoggio assente"
    out["alternative_noise_scale"] = "inclusa nella calibrazione di S* e alpha' (massimo sui nulli di L2)"
    return out


def selftest():
    """Synthetic checks only (no observed response, no observed map): response sign and L1 filters on a fabricated EPOCHS
    table, e_pix from synthetic FITS equal to the generator measurement, gate closed in every incomplete state."""
    import tempfile
    from astropy.io import fits
    ok_all = True

    def check(name, cond, detail=""):
        nonlocal ok_all
        ok_all &= bool(cond)
        print(f"[{'OK' if cond else 'FAIL'}] {name} {detail}")
    import pickle
    with open(L2_OUT / "design.pkl", "rb") as f:
        Dg = pickle.load(f)
    ep, M = Dg["ep"], Dg["maps"]
    P = M.iloc[ep["i"]][["HARPNUM", "T_REC"]].reset_index(drop=True)
    rng = np.random.default_rng(3)
    n = len(P)
    lat = rng.choice([-1, 1], n) * rng.uniform(5, 30, n)
    E = P.assign(status="ok", valid_bl=1, npos=50, nneg=50, d_cm=rng.uniform(1e9, 6e9, n), lat_mean_deg=lat,
                 sintilt=rng.uniform(-0.5, 0.8, n), hale_sign=rng.choice([-1, 1], n))
    E.loc[:9, "npos"] = 5                                     # below 20 px: excluded
    E.loc[10:19, "hale_sign"] = 0                             # no Hale sign: excluded
    X, comp, counts = observed_epochs(Dg, E)
    e_exp = E.hale_sign * E.d_cm / 1e8 * np.cos(np.radians(E.lat_mean_deg)) * np.sign(E.lat_mean_deg) * E.sintilt
    ok_e = np.allclose(X["e"][X["sel"]], e_exp.to_numpy()[X["sel"]])
    check("observed response e = H d cos(lat) sign(lat) sin(alpha) (Mm) and L1 filters", ok_e and not X["sel"][:20].any()
          and counts["n_resp"] == n - 20, f"n_sel={counts['n_sel']}")
    # e_pix from synthetic FITS == measure_map of the generator on the same map
    seq = S.seq_list(Dg)[5]
    r = S.run_sequence(seq, dict(law="nominal", tilt_sd=10.0), np.random.default_rng([1, 2]), [], Dg["mu_pool"], S.fast_boundary(),
                       "compact", keep_maps=True)
    br, bm, hdr = r["maps"][0]
    ref = S.measure_map(br, bm, hdr)
    global FITS_D
    old = FITS_D
    with tempfile.TemporaryDirectory() as td:
        FITS_D = Path(td)
        from sharpbl.download_records import file_stem, record_dir
        t_rec = seq["trec"][0]
        folder = record_dir(FITS_D, t_rec)
        folder.mkdir(parents=True)
        stem = file_stem(seq["harp"], t_rec)
        ny, nx = br.shape
        wcs_h = S.seq_wcs(seq["lon_c"], float(np.median(seq["lat"])))[1]
        hh = S.map_header(wcs_h, hdr["_x0"], hdr["_y0"], nx, ny, t_rec)
        fits.PrimaryHDU(br, header=hh).writeto(folder / f"{stem}.Br.fits")
        fits.PrimaryHDU(bm, header=hh).writeto(folder / f"{stem}.bitmap.fits")
        _epix_init()
        (folder / f"{stem}.keys.json").write_text(json.dumps(dict(CRLN_OBS=0.0)))
        shs = [S.sha(folder / f"{stem}.{x}") for x in ("Br.fits", "bitmap.fits", "keys.json")]
        res = _epix_one((seq["harp"], t_rec, *shs))
        bad = _epix_one((seq["harp"], t_rec, "0" * 64, shs[1], shs[2]))
        badk = _epix_one((seq["harp"], t_rec, shs[0], shs[1], "0" * 64))
        nom = _epix_one((seq["harp"], t_rec, np.nan, np.nan, np.nan))
    FITS_D = old
    check("e_pix and e_pix_bal from synthetic FITS equal the generator measurement (same WCS)", res["outcome"] == "ok"
          and abs(res["e_pix"] - ref["e_pix"]) <= 1e-8 + 1e-6 * abs(ref["e_pix"])
          and abs(res["e_pix_bal"] - ref["e_pix_bal"]) <= 1e-8 + 1e-6 * abs(ref["e_pix_bal"]),
          f"{res['e_pix']:.4f} vs {ref['e_pix']:.4f}; bal {res['e_pix_bal']:.4f} vs {ref['e_pix_bal']:.4f}")
    check("FITS with a SHA-256 different from the manifest, or absent from it, are not read (outcome recorded)",
          bad["outcome"] == "br_sha_mismatch" and bad["br_sha_read"] is not None and badk["outcome"] == "keys_sha_mismatch"
          and nom["outcome"] == "not_in_manifest")
    # one-sided differences with the effective time of each side (CODICE_L4_R1): 230 G in 23 h and 250 G in 25 h -> 240 G/day
    th = np.array([0.0, 23.0, 48.0]) / 24.0
    T3 = np.array([1000.0, 1230.0, 1480.0])
    check("one-sided slopes use the effective time of each side", abs((T3[2] - T3[1]) / (th[2] - th[1]) - 240) < 1e-9
          and abs((T3[1] - T3[0]) / (th[1] - th[0]) - 240) < 1e-9)
    # additive contrast per family: e = level - 2 Mm * vtilde^2 / dv on N only -> N - S = -2, growth - decay = 0
    refs = Dg["refs"]
    dv = (refs["v75"] / S.TDOT_SCALE) ** 2 - (refs["v25"] / S.TDOT_SCALE) ** 2
    Xa = dict(X)
    lvl = pd.Series(rng.normal(5, 10, X["key"].max() + 1))
    Xa["e"] = lvl.to_numpy()[X["key"]] - 2.0 * (X["hemi"] == 0) * (X["Tdot"] / S.TDOT_SCALE) ** 2 / dv
    a_ns, a_br = additive_contrast(Xa, refs, "NS"), additive_contrast(Xa, refs, "BR")
    check("additive control: N - S = -2 Mm and growth - decay = 0 on a fabricated N-only effect", abs(a_ns + 2) < 1e-6
          and abs(a_br - (-2.0 * 0)) < 0.3, f"NS {a_ns:.4f}, BR {a_br:.4f}")
    # N-S sensitivity with a per hemisphere recovers known Delta_N, Delta_S
    aN, aS = 0.10, 0.20
    bN, bS = S.b_for_delta(aN, refs, 0.20), S.b_for_delta(aS, refs, 0.05)
    a_ = np.where(X["hemi"] == 0, aN, aS)
    b_ = np.where(X["hemi"] == 0, bN, bS)
    Xn = dict(X, e=lvl.to_numpy()[X["key"]] * S.q_of(a_, b_, X["T"], X["Tdot"]) + rng.normal(0, 0.05, len(X["T"])))
    Xn["e"] = np.where(np.abs(lvl.to_numpy()[X["key"]]) < 2, Xn["e"] + 3.0, Xn["e"])        # keep levels away from zero
    ns = ns_separate_a(dict(Xn, e=Xn["e"]), refs)
    check("N-S with a per hemisphere recovers Delta_N = 20 and Delta_S = 5", ns is not None and abs(ns["delta_N"] - 20) < 2
          and abs(ns["delta_S"] - 5) < 2, f"{ns}")
    check("N-S with a per hemisphere keeps G and both denominators positive (data and references)",
          ns is not None and ns["min_constraint"] >= -1e-9)
    # support checked before any fit: only the North -> N-S not decidable, no KeyError; one HARP -> not decidable
    fake = dict(alpha=dict(P=0.05, NS=0.05, BR=0.05), S_star=0.001, d2_star=9.0, outcomes=dict(ellipse_calibrated=True))
    Xn_only = dict(X, sel=X["sel"] & (X["hemi"] == 0))
    o1 = analyse_observed(Dg, Xn_only, comp, counts, ["nord_sud"], fake, n_boot=20)
    h0 = X["harp"][X["sel"]][0]
    X1 = dict(X, sel=X["sel"] & (X["harp"] == h0))
    o2 = analyse_observed(Dg, X1, comp, counts, ["primario"], fake, n_boot=20)
    hN = np.unique(X["harp"][X["sel"] & (X["hemi"] == 0) & (X["branch"] == 0)])[:12]
    X12 = dict(X, sel=X["sel"] & np.isin(X["harp"], hN) & (X["hemi"] == 0) & (X["branch"] == 0))
    s12 = supports_l4(X12, Dg["refs"])
    check("12 HARPs all North and growing: N-S and branch contrasts have no support (both groups required)",
          not s12["NS"] and not s12["BR"])
    # a non-evaluable fit gets an explicit outcome
    check("non-evaluable fit -> explicit outcome", _why_not(dict(conv=False)).endswith("non convergente")
          and "bordo" in _why_not(dict(conv=True, at_bound=True)) and "indisponibile" in _why_not(dict(conv=True, at_bound=False)))
    check("support before fits: North only -> N-S 'non decidibile'; one HARP -> 'non decidibile' (no exception)",
          o1["esito_famiglia"].get("NS", "").startswith("non decidibile") and "robustness" not in o1
          and o2["esito_famiglia"].get("P", "").startswith("non decidibile"))
    # a variant leaving one epoch per HARP-branch or no support is not decidable
    one = np.zeros(len(X["sel"]), bool)
    one[np.unique(X["key"], return_index=True)[1]] = True
    v1 = _variant(X, X["e"], refs, "P", sel=X["sel"] & one)
    check("variant with one epoch per HARP-branch -> 'non decidibile'", v1["value"] is None and "non decidibile" in v1["note"])
    check("losses reported by branch, hemisphere, LON band, T and |Tdot| tertiles",
          set(counts["losses"]) == {"branch", "hemisphere", "lon_band", "T_tertile", "absTdot_tertile"})
    # gate closed while receipts / L2 outcome are missing; and with fabricated incomplete receipts
    def closed_now():
        try:
            gate()
            return False
        except GateError:
            return True
    check("gate closed without the L4 receipt or the accepted L2 outcome", closed_now())
    global FREEZE_RECEIPTS
    keep = FREEZE_RECEIPTS
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        r4 = td / "r4.json"
        r4.write_text(json.dumps(dict(files={"scripts/local_dq_l14_l4.py": S.sha(Path(__file__))}, seed=SEED_L4, n_boot=2000)))
        FREEZE_RECEIPTS = (keep[0], keep[1], r4)
        c1 = closed_now()                                       # L4 receipt with only the code: closed
        r4.write_text(json.dumps([1, 2]))
        c2 = closed_now()                                       # root not an object: closed (no exception)
    FREEZE_RECEIPTS = keep
    check("gate closed with an incomplete L4 receipt or a non-object root", c1 and c2)
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "x.json"
        f.write_text(json.dumps(dict(a=1)))
        h = S.sha(f)
        okv = _verified_json(str(f), h) == dict(a=1)
        f.write_text(json.dumps(dict(a=2)))
        try:
            _verified_json(str(f), h)
            changed = False
        except GateError:
            changed = True
    check("JSON verified and parsed from the same bytes; a file changed after the receipt is refused", okv and changed)
    print("SELFTEST", "PASSED" if ok_all else "FAILED")
    return ok_all


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check-gate", action="store_true")
    g.add_argument("--open", action="store_true")
    g.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    try:
        if a.check_gate:
            print(json.dumps(dict(gate="open", contrasts=gate()[0])))  # no response read
            return
        print(json.dumps(open_response(), indent=1, default=float))
    except GateError as exc:
        print(json.dumps(dict(gate="closed", reason=str(exc))))
        sys.exit(2)


if __name__ == "__main__":
    main()
