#!/usr/bin/env python3
"""Equation (8), step P11a: minimum detectable effect (MDE) of the dynamic term of eq. (8) for every existing synthetic design
(P10b HMI 03; A-T-V 01b and 09; A-L secular polar yield, comparison only; B1 Mount Wilson 1976-2012) and a design diagnostic
on the predictors only.

Protocol docs/PROTOCOL_EQ8_P11A_DRAFT.md rev. 3 (frozen copy docs/PROTOCOL_EQ8_P11A.md). Note: section 3, eq. (8) in its two
forms and tau (eq. 2, 4, 17); section 7.1 test 1, eq. (18)-(19); section 9.7. Declared POST HOC synthetic re-reading: only
synthetic replicates already produced by the original steps are read (streamed line by line, never loaded whole), with the
thresholds frozen by those steps (read at full precision, never recomputed for the decisions; strict rejection Lambda > c).
B1 gets the declared derived statistic Lambda = N ln(SSE ratio) of protocol section 2, calibrated per level and node. The
design diagnostic (section 6) reads predictor columns only, from explicit allowed-column lists. No new simulation, no new seed,
no observed response.

Run from the BL repository root.
  selftest | dry --out DIR [--limit N] | freeze --approval TEXT | run
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"          # no bytecode caches written into the repository (also in the child)
import sys  # noqa: E402

sys.dont_write_bytecode = True

# ---------------------------------------------------------------------------- write guard (read-only on the repository)
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_WRITE_OK = []                                       # absolute directories inside the repository where writing is allowed
_WFLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


def _check_target(p):
    if isinstance(p, int):
        return
    s = os.path.abspath(os.fsdecode(p))
    if s == _REPO or s.startswith(_REPO + os.sep):
        if not any(s == d or s.startswith(d + os.sep) for d in _WRITE_OK):
            raise PermissionError(f"P11a write guard: refused write inside the repository ({s})")


def _guard(event, args):
    if event == "open" and args:
        mode = args[1] if len(args) > 1 else None
        flags = args[2] if len(args) > 2 else 0
        if (isinstance(mode, str) and any(ch in mode for ch in "wax+")) or (isinstance(flags, int) and flags & _WFLAGS):
            _check_target(args[0])
    elif event in ("os.rename", "os.replace") and len(args) >= 2:
        _check_target(args[0])
        _check_target(args[1])
    elif event in ("os.remove", "os.unlink", "os.rmdir", "os.mkdir", "os.truncate", "os.chmod", "os.utime") and args:
        _check_target(args[0])


sys.addaudithook(_guard)

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import resource  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta as beta_dist  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_atv_lik as V  # noqa: E402  (delta_of, tau_days, grids, truth_list, scenario_sets, seed_of; SIGNED audit hook)
import eq8_a_bayes as A  # noqa: E402  (Data, aggregation, fixed_theta, a_of_c, delta_ab)
import eq8_p10b as P10B  # noqa: E402  (seed_of, n_of: replicate keys of P10b)

E = A.E
YEAR = A.YEAR

DRAFT = Path("docs/PROTOCOL_EQ8_P11A_DRAFT.md")
PROTOCOL = Path("docs/PROTOCOL_EQ8_P11A.md")
SCRIPT = Path("scripts/eq8_p11a.py")
OUT = Path("results/EQ8_P11A")
RECEIPT = OUT / "FREEZE_P11A.json"
RUN_RECEIPT = OUT / "RUN_RECEIPT_P11A.json"
PRODUCTS = ("MDE_P11A.csv", "NULLS_P11A.csv", "MDE_SUMMARY_P11A.json", "DESIGN_P11A.csv", "B1_LAMBDA_P11A.json")

D_P10B, D_ATV, D_AL, D_B1 = Path("results/EQ8_P10B"), Path("results/EQ8_ATV"), Path("results/EQ8_AL"), Path("results/EQ8_B1_MWO")
F = dict(
    p10b_rep=D_P10B / "REPLICATES_P10B.jsonl", p10b_cal=D_P10B / "CALIBRATION_P10B.json", p10b_meta=D_P10B / "REPLICATES_META.json",
    p10b_frz=D_P10B / "FREEZE_P10B.json", p10b_rr=D_P10B / "RUN_RECEIPT_P10B.json",
    atv_rep=D_ATV / "REPLICATES_ATV.jsonl", atv_cal=D_ATV / "CALIBRATION_ATV.json", atv_frz=D_ATV / "FREEZE_ATV.json",
    atv_rr=D_ATV / "RUN_RECEIPT_ATV.json",
    al_rep=D_AL / "REPLICATES_AL_FINE.jsonl", al_cal=D_AL / "CALIBRATION_AL.json", al_real=D_AL / "REALIZATION_AL.json",
    al_frz=D_AL / "FREEZE_AL.json", al_rr=D_AL / "RUN_RECEIPT_AL.json",
    b1_rep=D_B1 / "REPLICATES_B1.jsonl", b1_frz=D_B1 / "FREEZE_B1.json", b1_sum_c2=D_B1 / "SUMMARY_B1_C2.json",
    b1_sum_r1=D_B1 / "SUMMARY_B1_R1.json",
)
# predictor sources of the design diagnostic (section 6); only allowed columns are read from the tables
DESIGN_FILES = [A.ROWS_R1, A.ROWS_C2, A.GENERATOR, Path("results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv"),
                Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/external/SUNSPOT_AREA_HEMI/daily_area.txt"),
                Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ALL_1974_2012.csv")]
MODULES = ["scripts/eq8_p11a.py", "scripts/eq8_p10b.py", "scripts/eq8_p10a.py", "scripts/eq8_atv_lik.py", "scripts/eq8_a_bayes.py",
           "scripts/eq8_at_bayes.py", "scripts/eq8_a_all_T.py", "scripts/eq8_bic_tau_versions.py", "scripts/eq8_figures_nota.py",
           "scripts/eq8_tau_probabilities.py", "scripts/eq8_al_bayes.py", "scripts/eq8_c_long.py", "scripts/eq8_c_test5.py",
           "scripts/eq8_b1_mwo.py", "scripts/eq8_hmi_r1.py", "scripts/eq8_hmi_r1_prechecks.py", "scripts/eq8_fast.py",
           "scripts/eq8_h6_areas.py", "scripts/eq8_e_power.py", "python/sharpbl/__init__.py", "python/sharpbl/cycle.py",
           "python/sharpbl/cycle_boundary.py", "python/sharpbl/provenance.py"]

LZ = 1e-9                                            # tolerance on likelihood ratios and on the B1 log-ratios (section 2)
C_MAIN = 0.10
FAMILY_ALPHA = 0.05                                  # joint 95 %: one-sided Clopper-Pearson at 0.05 / (m0 + m2)
FP_LEVEL = 0.05                                      # level control: simultaneous upper FP limit <= 5 % on every null
POWER80, POWER50 = 0.80, 0.50
P10B_LEVELS = ("C2", "R1", "C2sp")
ATV_LEVELS = ("C2", "R1")
ATV_PI = {"01b": 0, "09": 1}                          # proxy index of the A-T-V seeds (order of eq8_at_bayes.PROXIES)
B1_N_EXPECTED = {"C2": 574, "R1": 5780}               # protocol section 2 (derived from the design metadata, checked)
CUT_2009 = pd.Timestamp("2009-12-31 23:59:59.999999")
AREA_END_2009 = pd.Timestamp("2010-01-01")            # H6 rule: only CR entirely before this date (= series cut 31/12/2009)
# control values (protocol section 2, asserted to 6 decimals; section 4 to 4 decimals; section 5 counts)
CTRL_C21 = {("P10b", "03", "C2"): 2.809512, ("P10b", "03", "R1"): 3.769128, ("P10b", "03", "C2sp"): 3.201955,
            ("ATV", "01b", "C2"): 2.115079, ("ATV", "01b", "R1"): 2.619898, ("ATV", "09", "C2"): 2.082016,
            ("ATV", "09", "R1"): 3.616543, ("AL", "secolare", "d1"): 9.286865}
CTRL_TAU20 = {"03": 2.9494, "01b": 2.7514, "09": 1.4285}
CTRL_ATV_MAXFP = {("01b", "C2"): 50, ("01b", "R1"): 56, ("09", "C2"): 66, ("09", "R1"): 47}
CTRL_B1 = dict(c21_node4_C2=5.103261, fp_M0=6, fp_M1=4, n_ver=200, cp_upper_family18=0.0806)
CMP_DELTAS = (0.05, 0.10, 0.20, 0.30, 0.50)
CMP_TAUS = (0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
L_STOP = "arresto storico"
L_LEVEL = "livello non dimostrato"
L_INSUFF = "verifiche insufficienti"
L_CAL = "calibrato"


def L_NOT80(dmax):
    return "80 % non raggiunto sulla griglia (δ massimo verificato = " + ("nessuno" if dmax is None else f"{dmax:.4g}") + ")"


# ============================================================================ helpers

def stop(msg):
    raise SystemExit(f"P11a stopped: {msg}")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _js(v):
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return float(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, Path):
        return str(v)
    raise TypeError(f"not serialisable: {type(v)}")


def dumps(obj, indent=1):
    return json.dumps(obj, indent=indent, ensure_ascii=False, allow_nan=False, default=_js)


def write_atomic(path, text):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_csv(path, rows, cols):
    df = pd.DataFrame(rows, columns=cols)
    write_atomic(path, df.to_csv(index=False, lineterminator="\n"))


def jload(p):
    return json.loads(Path(p).read_text())


def wilson(k, n):
    """Two-sided 95 % Wilson interval (same formula as eq8_p10b.wilson)."""
    if not n:
        return (None, None)
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def cp_upper(k, n, alpha):
    """One-sided exact (Clopper-Pearson) upper limit at level 1 - alpha."""
    if not n or alpha is None:
        return None
    return 1.0 if k >= n else float(beta_dist.ppf(1 - alpha, k + 1, n - k))


def cp_lower(k, n, alpha):
    if not n or alpha is None:
        return None
    return 0.0 if k <= 0 else float(beta_dist.ppf(alpha, k, n - k + 1))


def q_higher(v, q):
    return float(np.quantile(np.asarray(v, float), q, method="higher"))


def lam_ok(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        stop(f"non-finite or missing {what}: {v!r}")
    if v < -LZ:
        stop(f"negative likelihood ratio {what} = {v}")
    return float(v)


def delta_formula(c, tau, tstar, q1, q3):
    """Protocol section 4: delta = c tau^2 (q3^2 - q1^2) / (T*^2 + c tau^2 q3^2) (coherent units)."""
    x = c * tau ** 2
    return x * (q3 ** 2 - q1 ** 2) / (tstar ** 2 + x * q3 ** 2)


def tau_formula(c, delta, tstar, q1, q3):
    den = c * ((1 - delta) * q3 ** 2 - q1 ** 2)
    if c <= 0 or den <= 0:
        return None
    return math.sqrt(delta * tstar ** 2 / den)


def rss_gib():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20


# ============================================================================ streaming readers (section 1)

def stream(path, limit):
    with open(path, "r") as fh:
        for i, line in enumerate(fh):
            if limit and i >= limit:
                break
            if not line.endswith("\n"):
                stop(f"{path}: truncated line {i}")
            if not line.strip():
                stop(f"{path}: blank line {i}")
            yield i, json.loads(line)


def _add(store, key, lev, r, l21, l10):
    e = store.setdefault(key, {})
    L = e.setdefault(lev, ([], [], []))
    L[0].append(r)
    L[1].append(l21)
    L[2].append(l10)


def read_p10b(path, limit, seed_fn):
    """kind = fixed: (t, k) -> level -> (r, Lambda21, Lambda10); kind = proxy rows only checked and counted."""
    store, seen, info = {}, set(), dict(rows=0, fixed=0, proxy=0)
    for i, x in stream(path, limit):
        info["rows"] += 1
        kd = x.get("kind")
        if kd == "proxy":
            if not {"l", "j", "r", "resp"} <= set(x):
                stop(f"P10b proxy row {i} without the fields l, j, r, resp")
            l, j, r = x["l"], x["j"], x["r"]
            if any(type(v) is not int for v in (l, j, r)):
                stop(f"P10b proxy row {i}: invalid indices {(l, j, r)}")
            if not 0 <= l < len(P10B.PA.PRIMARY) or j != P10B.PA.PRIMARY[l]:
                stop(f"P10b proxy row {i}: inconsistent l, j = {(l, j)}")
            key = ("proxy", l, r)
            if key in seen:
                stop(f"P10b duplicate replicate {key}")
            seen.add(key)
            info["proxy"] += 1
            continue
        if kd != "fixed":
            stop(f"P10b unexpected kind {kd!r} at line {i}")
        t, k, r = int(x["t"]), int(x["k"]), int(x["r"])
        if (t, k, r) in seen:
            stop(f"P10b duplicate replicate {(t, k, r)}")
        seen.add((t, k, r))
        if x["seed"] != seed_fn(t, k, r):
            stop(f"P10b replicate {(t, k, r)}: seed {x['seed']} differs from the original code")
        for lev in P10B_LEVELS:
            v = x.get(lev)
            if not isinstance(v, dict):
                stop(f"P10b replicate {(t, k, r)} without level {lev}")
            _add(store, (t, k), lev, r, lam_ok(v.get("lam21"), f"P10b {lev} L21 {(t, k, r)}"),
                 lam_ok(v.get("lam10"), f"P10b {lev} L10 {(t, k, r)}"))
        info["fixed"] += 1
    info["proxy_keys"] = sorted(k for k in seen if k[0] == "proxy")
    return store, info


def read_atv(path, limit, seed_fn):
    store, seen, info = {}, set(), dict(rows=0)
    for i, x in stream(path, limit):
        info["rows"] += 1
        p = x.get("proxy")
        if p not in ATV_PI:
            stop(f"A-T-V unexpected proxy {p!r} at line {i}")
        t, k, r = int(x["t"]), int(x["k"]), int(x["r"])
        key = (p, t, k, r)
        if key in seen:
            stop(f"A-T-V duplicate replicate {key}")
        seen.add(key)
        if x["seed"] != seed_fn(ATV_PI[p], t, k, r):
            stop(f"A-T-V replicate {key}: seed {x['seed']} differs from the original code")
        for lev in ATV_LEVELS:
            v = x.get(lev)
            if not isinstance(v, dict):
                stop(f"A-T-V replicate {key} without level {lev}")
            _add(store, (p, t, k), lev, r, lam_ok(v.get("lam21"), f"A-T-V {lev} L21 {key}"),
                 lam_ok(v.get("lam10"), f"A-T-V {lev} L10 {key}"))
    return store, info


def read_al(path, limit, seed_fn):
    """kind = truth: (a, b, k) -> 'd1' -> (r, Lambda21, Lambda10); mix and taud rows only checked and counted."""
    store, seen, info = {}, set(), dict(rows=0, truth=0, mix=0, taud=0, mix_keys=[], taud_keys=[])
    for i, x in stream(path, limit):
        info["rows"] += 1
        kd = x.get("kind")
        if kd not in ("truth", "mix", "taud"):
            stop(f"A-L unexpected kind {kd!r} at line {i}")
        a, b, k, r = int(x["a"]), int(x["b"]), int(x["k"]), int(x["r"])
        key = (kd, a, b, k, r)
        if key in seen:
            stop(f"A-L duplicate replicate {key}")
        seen.add(key)
        if x["seed"] != seed_fn(kd, a, b, k, r):
            stop(f"A-L replicate {key}: seed {x['seed']} differs from the original code")
        info[kd] += 1
        if kd != "truth":
            if (b, k) != (0, 0):
                stop(f"A-L {kd} row {i}: expected (b, k) = (0, 0), got {(b, k)}")
            info[f"{kd}_keys"].append((a, r))
            continue
        d1 = x.get("d1")
        if not isinstance(d1, dict):
            stop(f"A-L replicate {key} without d1")
        _add(store, (a, b, k), "d1", r, lam_ok(d1.get("lam21"), f"A-L d1 L21 {key}"), lam_ok(d1.get("lam10"), f"A-L d1 L10 {key}"))
    return store, info


def b1_logratio(num, den, what):
    """ln(num/den) with the tolerance of protocol section 2 applied to the log-ratio BEFORE multiplying by N."""
    for v in (num, den):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            stop(f"B1 SSE not positive or not finite in {what}: {v!r}")
    lr = math.log(num / den)
    if lr < -LZ:
        stop(f"B1 negative log-ratio {what} = {lr}")
    return (0.0 if lr < 0 else lr), lr


def read_b1(path, limit, scen, seed_base, slot_index, N):
    """(slot, phase) -> level -> (r, Lambda21 = N ln(SSE1/SSE2), Lambda10 = N ln(SSE0/SSE1)); r from the seed as in the code."""
    store, seen, info = {}, set(), dict(rows=0, min_logratio={}, zeroed={})
    for i, x in stream(path, limit):
        info["rows"] += 1
        slot, ph = int(x["slot"]), x["phase"]
        sc = scen.get((slot, ph))
        if sc is None:
            stop(f"B1 row {i}: unknown scenario {(slot, ph)}")
        r = int(x["seed"]) - seed_base - 400 * slot_index(slot) - (0 if ph == "cal" else 200)
        if not 0 <= r < sc["n"]:
            stop(f"B1 row {i}: seed {x['seed']} gives r = {r} outside 0..{sc['n'] - 1} for slot {slot} {ph}")
        if (slot, ph, r) in seen:
            stop(f"B1 duplicate replicate {(slot, ph, r)}")
        seen.add((slot, ph, r))
        if x["truth"] != sc["truth"] or x["variant"] != sc["variant"] or int(x["node"]) != sc["node"]:
            stop(f"B1 row {i}: truth, variant or node differ from the scenario table of eq8_b1_mwo for slot {slot}")
        want = sc["levels"] if ((ph == "cal" and r < 99) or (ph == "ver" and r < 100)) else ("C2",)
        have = tuple(lv for lv in ("C2", "R1") if lv in x)
        if set(have) != set(want):
            stop(f"B1 replicate {(slot, ph, r)}: levels {have} differ from the expected {want}")
        for lev in have:
            s = x[lev].get("sse", {})
            l21, raw21 = b1_logratio(s.get("M1"), s.get("M2"), f"{lev} ln(SSE_M1/SSE_M2) {(slot, ph, r)}")
            l10, raw10 = b1_logratio(s.get("M0"), s.get("M1"), f"{lev} ln(SSE_M0/SSE_M1) {(slot, ph, r)}")
            for nm, raw in (("l21", raw21), ("l10", raw10)):
                kk = f"{lev}_{nm}"
                info["min_logratio"][kk] = min(info["min_logratio"].get(kk, math.inf), raw)
                info["zeroed"][kk] = info["zeroed"].get(kk, 0) + int(raw < 0)
            _add(store, (slot, ph), lev, r, N[lev] * l21, N[lev] * l10)
    return store, info


def check_complete(store, expected, lev, what):
    """expected: key -> n; every key present with r = 0..n-1 exactly (duplicates were refused while reading)."""
    bad = []
    extra = sorted(set(k for k in store if lev in store[k]) - set(expected))
    if extra:
        bad.append(f"unexpected keys {extra[:5]}")
    for key, n in expected.items():
        rs = store.get(key, {}).get(lev, ([],))[0]
        if len(rs) != n or set(rs) != set(range(n)):
            bad.append(f"{key}: {len(rs)} replicates instead of {n}")
    if bad:
        stop(f"{what} {lev}: replicate set differs from section 1: " + "; ".join(bad[:10]))


def counts(store, key, lev, c21, c10):
    e = store.get(key, {}).get(lev)
    if not e:
        return 0, 0, 0
    l21, l10 = np.asarray(e[1]), np.asarray(e[2])
    return int(len(l21)), int(np.sum(l21 > c21)), int(np.sum(l10 > c10))


def lam_values(store, key, lev, which):
    e = store.get(key, {}).get(lev)
    return [] if not e else e[1 if which == 21 else 2]


# ============================================================================ MDE rule (section 5)

def mde_curve(nodes, thr):
    """nodes sorted by delta. Status: 'passa' (simultaneous lower power limit >= thr), 'non passa', 'buco' (not verifiable:
    no replicate or contrast not realized). First passing node; stable node = first passing node from which every later
    verifiable node passes; relapses and holes listed; missing later verification -> incomplete stability."""
    st = []
    for nd in nodes:
        if not nd["n"] or nd.get("realized") is False:
            st.append("buco")
        elif nd["cp_lower21"] is not None and nd["cp_lower21"] >= thr:
            st.append("passa")
        else:
            st.append("non passa")
    primo = next((i for i, s in enumerate(st) if s == "passa"), None)
    stab = None
    for i, s in enumerate(st):
        if s == "passa" and all(x != "non passa" for x in st[i + 1:]):
            stab = i
            break

    def desc(i):
        if i is None:
            return None
        nd = nodes[i]
        return dict(truth=nd["name"], delta=nd["delta"], tau_years=nd["tau_years"], n=nd["n"], rejections=nd["k21"],
                    power=nd["k21"] / nd["n"], cp_lower_sim=nd["cp_lower21"])
    relapses = [nodes[i]["name"] for i, s in enumerate(st) if primo is not None and i > primo and s == "non passa"]
    holes = [dict(truth=nodes[i]["name"], delta=nodes[i]["delta"], reason=nodes[i].get("reason") or "nessuna replica")
             for i, s in enumerate(st) if s == "buco"]
    if stab is None:
        stability = None
    else:
        later = st[stab + 1:]
        h_after = [nodes[stab + 1 + j]["name"] for j, s in enumerate(later) if s == "buco"]
        if not any(s == "passa" for s in later):
            stability = "incompleta: nessun nodo successivo verificabile"
        elif h_after:
            stability = "incompleta: nodi successivi non verificabili " + ", ".join(h_after)
        else:
            stability = "completa"
    ver = [nd["delta"] for nd, s in zip(nodes, st) if s != "buco"]
    return dict(status=st, primo=desc(primo), stabile=desc(stab), relapses=relapses, holes=holes, stability=stability,
                delta_max_verified=(max(ver) if ver else None))


# ============================================================================ families (sections 2-3, 5)

def node(name, kind, c, delta, tau_years, n, k21, k10, roles, gen="", **extra):
    return dict(name=name, kind=kind, c=c, delta=delta, tau_years=tau_years, n=n, k21=k21, k10=k10, roles=list(roles), gen=gen,
                **extra)


def evaluate(fam):
    nodes = fam["nodes"]
    m0 = sum("null21" in nd["roles"] for nd in nodes)
    m2 = sum("m2" in nd["roles"] for nd in nodes)
    alpha = FAMILY_ALPHA / (m0 + m2) if (m0 + m2) else None
    fam.update(m0=m0, m2=m2, alpha_sim=alpha)
    for nd in nodes:
        n, k = nd["n"], nd["k21"]
        nd["rate21"] = (k / n) if n else None
        nd["wilson21"] = wilson(k, n)
        if {"m2", "other"} & set(nd["roles"]):
            nd["cp_lower21"] = cp_lower(k, n, alpha)
        if {"null21", "spec"} & set(nd["roles"]):
            nd["cp_upper21"] = cp_upper(k, n, alpha)
        if "null10" in nd["roles"]:
            nd["rate10"] = (nd["k10"] / n) if n else None
            nd["wilson10"] = wilson(nd["k10"], n)
            nd["cp_upper10"] = cp_upper(nd["k10"], n, alpha)
    nulls = [nd for nd in nodes if "null21" in nd["roles"]]
    vn = [nd for nd in nulls if nd["n"]]
    controlled = bool(nulls) and len(vn) == len(nulls) and all(nd["cp_upper21"] <= FP_LEVEL for nd in nulls)
    worst = max(vn, key=lambda nd: (nd["cp_upper21"], nd["k21"])) if vn else None
    fam["level_control"] = dict(
        controlled=controlled, nulls=[nd["name"] + (f" ({nd['gen']})" if nd["gen"] else "") for nd in nulls],
        max_fp=None if worst is None else dict(truth=worst["name"], gen=worst["gen"], k=worst["k21"], n=worst["n"],
                                                rate=worst["rate21"], cp_upper_sim=worst["cp_upper21"]),
        note=None if len(vn) == len(nulls) else "nulle senza repliche (prova ridotta o disegno incompleto)")
    n10 = [nd for nd in nodes if "null10" in nd["roles"]]
    v10 = [nd for nd in n10 if nd["n"]]
    fam["lambda10_control"] = dict(
        nulls=[nd["name"] + (f" ({nd['gen']})" if nd["gen"] else "") for nd in n10],
        controlled=(bool(n10) and len(v10) == len(n10) and all(nd["cp_upper10"] <= FP_LEVEL for nd in n10)) if n10 else None,
        max_fp=(lambda w: None if w is None else dict(truth=w["name"], gen=w["gen"], k=w["k10"], n=w["n"], rate=w["rate10"],
                                                      cp_upper_sim=w["cp_upper10"]))(
            max(v10, key=lambda nd: (nd["cp_upper10"], nd["k10"])) if v10 else None),
        note=("Λ₁₀ verificato solo su M0 e sue varianti; stesso α simultaneo della famiglia (scelta dichiarata)" if n10
              else "nessuna nulla M0 per Λ₁₀ in questa famiglia"))
    curves = {}
    for nd in nodes:
        if "m2" in nd["roles"]:
            curves.setdefault((nd["gen"], round(nd["c"], 10)), []).append(nd)
    fam["curves"] = {}
    for (gen, c), ns in sorted(curves.items(), key=lambda kv: (kv[0][0], abs(kv[0][1] - C_MAIN) > 1e-12, kv[0][1])):
        ns.sort(key=lambda nd: (nd["delta"], nd["tau_years"] if nd["tau_years"] is not None else 0.0))
        r80, r50 = mde_curve(ns, POWER80), mde_curve(ns, POWER50)
        cflag = fam.get("curve_flags", {}).get(c)
        labels = []
        if fam.get("historical_stop"):
            labels.append(L_STOP)
        if not controlled:
            labels.append(L_LEVEL)
        if fam.get("insufficient") or cflag or not any(s != "buco" for s in r80["status"]):
            labels.append(L_INSUFF)
        if r80["primo"] is None:
            labels.append(L_NOT80(r80["delta_max_verified"]))
        if not labels:
            labels.append(L_CAL)
        key = (f"{gen} " if gen else "") + f"c={c:g}"
        fam["curves"][key] = dict(
            generator=gen or None, c=c, primary=abs(c - C_MAIN) < 1e-12, n_nodes=len(ns),
            nodes=[dict(truth=nd["name"], delta=nd["delta"], tau_years=nd["tau_years"], status80=s80, status50=s50)
                   for nd, s80, s50 in zip(ns, r80["status"], r50["status"])],
            MDE80_primo=r80["primo"], MDE80_stabile=r80["stabile"], relapses80=r80["relapses"], stability80=r80["stability"],
            MDE50_primo=r50["primo"], MDE50_stabile=r50["stabile"], relapses50=r50["relapses"], stability50=r50["stability"],
            holes=r80["holes"], delta_max_verified=r80["delta_max_verified"], labels=labels, label=labels[0],
            curve_note=cflag, mde_decisional=("sospeso per controllo numerico (arresto storico P10b): curva descrittiva"
                                              if fam.get("historical_stop") else
                                              ("descrittivo (livello non dimostrato o verifiche insufficienti)"
                                               if labels[0] != L_CAL else "decisionale")))
    return fam


def comparisons(fams):
    """Equal local delta and common tau (c = 0.10 curves; A-L per generator): power and simultaneous lower limit."""
    out = dict(equal_delta=[], common_tau=[])
    for fam in fams:
        for key, cv in fam["curves"].items():
            if not cv["primary"]:
                continue
            ns = [nd for nd in fam["nodes"] if "m2" in nd["roles"] and nd["gen"] == (cv["generator"] or "")
                  and abs(nd["c"] - C_MAIN) < 1e-12]
            base = dict(family=fam["id"], curve=key, label=cv["label"])
            for d0 in CMP_DELTAS:
                m = [nd for nd in ns if abs(nd["delta"] - d0) <= 1e-6]
                out["equal_delta"].append(dict(base, delta_target=d0, **_cmp_cell(m)))
            for t0 in CMP_TAUS:
                m = [nd for nd in ns if nd["tau_years"] is not None and abs(nd["tau_years"] - t0) <= 1e-9 * t0]
                out["common_tau"].append(dict(base, tau_target_years=t0, **_cmp_cell(m)))
    return out


def _cmp_cell(m):
    if not m:
        return dict(available=False)
    nd = m[0]
    return dict(available=True, truth=nd["name"], delta=nd["delta"], tau_years=nd["tau_years"], n=nd["n"], rejections=nd["k21"],
                power=nd["rate21"], cp_lower_sim=nd["cp_lower21"], realized=nd.get("realized"))


# ---------------------------------------------------------------------------- P10b

def ctx_p10b():
    cal, frz = jload(F["p10b_cal"]), jload(F["p10b_frz"])
    T, ref = frz["truths"], frz["ref"]
    if len(T) != 47 or [t["name"] for t in T] != [t["name"] for t in cal["truths"]]:
        stop("P10b: truth list of FREEZE_P10B differs from CALIBRATION_P10B")
    if set(cal["C2"]["verification"]) != {t["name"] for t in T}:
        stop("P10b: verified truths differ from the frozen truth list")
    t2m = (ref["T_med"] / E.T_SCALE) ** 2
    for t in T:
        if t["kind"] == "M2":
            d = float(V.delta_of(t["c"], t["tau"] * YEAR, ref, t2m))
            dq = delta_formula(t["c"], t["tau"] * YEAR, ref["T_med"], ref["q1"], ref["q3"])
            if abs(d - t["delta"]) > 1e-12 or abs(dq - t["delta"]) > 1e-12:
                stop(f"P10b: delta of {t['name']} not reproduced ({d}, {dq} vs {t['delta']})")
    th = {lev: dict(c21=cal[lev]["c21"], c10=cal[lev]["c10"]) for lev in P10B_LEVELS}
    for lev in P10B_LEVELS:
        if round(th[lev]["c21"], 6) != CTRL_C21[("P10b", "03", lev)]:
            stop(f"P10b {lev}: c21 = {th[lev]['c21']} differs from the control value of section 2")
    tau20 = V.tau_days(C_MAIN, 0.20, ref, t2m) / YEAR
    if round(tau20, 4) != CTRL_TAU20["03"] or abs(tau20 - frz["tau20_years"]) > 1e-12:
        stop(f"P10b: tau(c = 0.10, delta = 0.20) = {tau20} differs from the control value 2.9494")
    hist = dict(numeric_check_stop=bool(cal["numeric_check"]["stop"]), decision_C2=cal["decision_C2"],
                specificity_reading=cal.get("specificity_reading"))
    return dict(cal=cal, frz=frz, T=T, ref=ref, thresholds=th, tau20_years=tau20, hist=hist)


def expected_p10b():
    return {(t, k): P10B.n_of(t, k) for t in range(47) for k in ((0, 1) if t <= 8 else (1,))}


def families_p10b(store, cx, full):
    T, cal, mism = cx["T"], cx["cal"], []
    fams = []
    for lev in P10B_LEVELS:
        c21, c10 = cx["thresholds"][lev]["c21"], cx["thresholds"][lev]["c10"]
        if full:                                   # the frozen thresholds are reproduced from the calibration replicates
            r21 = max(q_higher(lam_values(store, (t, 0), lev, 21), 0.975) for t in range(9))
            r10 = max(q_higher(lam_values(store, (t, 0), lev, 10), 0.975) for t in (0, 5, 7))
            if r21 != c21 or r10 != c10:
                mism.append(f"P10b {lev}: thresholds not reproduced ({r21} vs {c21}, {r10} vs {c10})")
        nodes = []
        for t, tr in enumerate(T):
            n, k21, k10 = counts(store, (t, 1), lev, c21, c10)
            if full:
                v = cal[lev]["verification"][tr["name"]]
                if (n, k21, k10) != (v["n"], v["rej21"], v["rej10"]):
                    mism.append(f"P10b {lev} {tr['name']}: recount {(n, k21, k10)} vs stored {(v['n'], v['rej21'], v['rej10'])}")
            kd = tr["kind"]
            roles = (["null21"] + (["null10"] if t in (0, 5, 7) else [])) if t <= 8 else \
                (["m2"] if kd == "M2" else (["other"] if kd == "SD" else ["spec"]))
            nodes.append(node(tr["name"], kd, tr["c"], tr.get("delta"), tr.get("tau"), n, k21, k10, roles,
                              note=("sola derivata (a = 0, b > 0): fuori dalle curve" if kd == "SD" else
                                    ("specificità (ritardo o memoria)" if kd in ("M3", "M5") else None))))
        fams.append(dict(id=f"P10b|03|{lev}", design="P10b", proxy="03", level=lev, gen_node="", procedure="soglia comune P10b",
                         thresholds=dict(c21=c21, c10=c10, source=f"{F['p10b_cal']}:[{lev}].c21/c10 (quantile 97,5 % higher)"),
                         nodes=nodes, historical_stop=True,
                         historical=dict(cx["hist"], reading="curva P10b descrittiva, MDE decisionale sospeso per controllo "
                                                              "numerico (numeric_check.stop = true)"),
                         flags=[], notes=["primario" if lev == "C2" else "confronto"]))
    return fams, mism


# ---------------------------------------------------------------------------- A-T-V

def ctx_atv():
    cal, frz = jload(F["atv_cal"]), jload(F["atv_frz"])
    out = {}
    for p in ATV_PI:
        ref = cal[p]["ref"]
        if frz["design"][p]["ref"] != ref:
            stop(f"A-T-V {p}: reference of FREEZE_ATV differs from CALIBRATION_ATV")
        t2m = (ref["T_med"] / E.T_SCALE) ** 2
        pp = dict(ref=ref, t_med2=t2m)
        gr = V.grids(pp)
        Tr = V.truth_list(pp, gr)                         # the module's ordering of the truth index t
        Tf = frz["design"][p]["truths"]
        if [t["name"] for t in Tr] != [t["name"] for t in Tf]:
            stop(f"A-T-V {p}: truth order of the module differs from FREEZE_ATV")
        for lev in ATV_LEVELS:
            tv = cal[p]["levels"][lev]["truths"]
            if list(tv) != [t["name"] for t in Tf]:
                stop(f"A-T-V {p} {lev}: truths of CALIBRATION_ATV not in the frozen order")
            for a, b in zip(Tr, Tf):
                c = tv[b["name"]]
                if not (abs(a["c"] - c["c"]) <= 1e-12 and abs(a["tau"] - c["tau"]) <= 1e-12 * max(1, c["tau"])
                        and abs(a["delta"] - c["delta"]) <= 1e-12 and a["kind"] == c["kind"]):
                    stop(f"A-T-V {p} {lev}: coordinates of {b['name']} not reproduced")
        for t in Tf:
            if t["kind"] == "M2":
                dq = delta_formula(t["c"], t["tau"] * YEAR, ref["T_med"], ref["q1"], ref["q3"])
                if abs(dq - t["delta"]) > 1e-12:
                    stop(f"A-T-V {p}: section 4 formula does not reproduce delta of {t['name']}")
        sets = V.scenario_sets(Tr, gr)
        th = {lev: dict(c21=cal[p]["levels"][lev]["thresholds"]["c21"], c10=cal[p]["levels"][lev]["thresholds"]["c10"])
              for lev in ATV_LEVELS}
        for lev in ATV_LEVELS:
            if round(th[lev]["c21"], 6) != CTRL_C21[("ATV", p, lev)]:
                stop(f"A-T-V {p} {lev}: c21 = {th[lev]['c21']} differs from the control value of section 2")
        tau20 = V.tau_days(C_MAIN, 0.20, ref, t2m) / YEAR
        if round(tau20, 4) != CTRL_TAU20[p] or abs(tau20 - cal[p]["tau20_yr"]) > 1e-12:
            stop(f"A-T-V {p}: tau(c = 0.10, delta = 0.20) = {tau20} differs from the control value")
        o2 = {lev: cal[p]["levels"][lev]["truths"]["M1_c0.1"]["o2_reject"][V.DELTA0.index(0.20)] for lev in ATV_LEVELS}
        out[p] = dict(ref=ref, T=Tf, sets=sets, thresholds=th, tau20_years=tau20, o2=o2)
    return dict(cal=cal, frz=frz, proxies=out)


def expected_atv():
    return {(p, t, k): V.N_REP for p in ATV_PI for t in range(61) for k in (0, 1)}


def families_atv(store, cx, full):
    fams, mism = [], []
    for p, px in cx["proxies"].items():
        T, sets = px["T"], px["sets"]
        if len(T) != 61:
            stop(f"A-T-V {p}: {len(T)} truths instead of 61")
        for lev in ATV_LEVELS:
            c21, c10 = px["thresholds"][lev]["c21"], px["thresholds"][lev]["c10"]
            tv = cx["cal"][p]["levels"][lev]["truths"]
            if full:
                r21 = max(q_higher(lam_values(store, (p, t, 0), lev, 21), 0.95) for t in sets["null21"])
                r10 = max(q_higher(lam_values(store, (p, t, 0), lev, 10), 0.95) for t in sets["null10"])
                if r21 != c21 or r10 != c10:
                    mism.append(f"A-T-V {p} {lev}: thresholds not reproduced ({r21} vs {c21}, {r10} vs {c10})")
            nodes = []
            for t, tr in enumerate(T):
                n, k21, k10 = counts(store, (p, t, 1), lev, c21, c10)
                if full:
                    s = tv[tr["name"]]
                    if (n, k21, k10) != (s["lam21_reject"]["n"], s["lam21_reject"]["k"], s["lam10_reject"]["k"]):
                        mism.append(f"A-T-V {p} {lev} {tr['name']}: recount {(n, k21, k10)} vs stored "
                                    f"{(s['lam21_reject']['n'], s['lam21_reject']['k'], s['lam10_reject']['k'])}")
                roles = (["null21"] if t in sets["null21"] else []) + (["null10"] if t in sets["null10"] else [])
                if tr["kind"] == "M2":
                    roles = ["m2"]
                if not roles:
                    stop(f"A-T-V {p}: truth {tr['name']} has no role")
                nodes.append(node(tr["name"], tr["kind"], tr["c"], tr["delta"] if tr["kind"] == "M2" else None,
                                  tr["tau"] if tr["kind"] == "M2" else None, n, k21, k10, roles))
            if full:
                mx = max(nd["k21"] for nd in nodes if "null21" in nd["roles"])
                if mx != CTRL_ATV_MAXFP[(p, lev)]:
                    mism.append(f"A-T-V {p} {lev}: maximum null FP {mx} differs from section 5 ({CTRL_ATV_MAXFP[(p, lev)]})")
            o2 = px["o2"][lev]
            fams.append(dict(id=f"ATV|{p}|{lev}", design="A-T-V", proxy=p, level=lev, gen_node="", procedure="soglia comune A-T-V",
                             thresholds=dict(c21=c21, c10=c10,
                                             source=f"{F['atv_cal']}:[{p}].levels[{lev}].thresholds (quantile 95 % higher)"),
                             nodes=nodes, historical_stop=False,
                             historical=dict(O2_storico=dict(source="o2_reject alla posizione δ₀ = 0,20 sotto M1_c0.1, non ricalcolato",
                                                             k=o2["k"], n=o2["n"], rate=o2["rate"], wilson=o2["wilson"])),
                             flags=[], notes=["primario" if lev == "C2" else "confronto"]))
    return fams, mism


# ---------------------------------------------------------------------------- A-L

def ctx_al(AL):
    cal, frz, real = jload(F["al_cal"]), jload(F["al_frz"]), jload(F["al_real"])
    des = frz["design"]
    ref, T = des["ref"], des["truths"]
    if [t["t"] for t in T] != list(range(len(T))) or [t["name"] for t in T] != list(cal["truths"]):
        stop("A-L: truth order of FREEZE_AL differs from CALIBRATION_AL")
    gr = AL.make_grids(ref)
    Tr = AL.truth_list(ref, gr)
    for a, b in zip(Tr, T):
        if a["name"] != b["name"] or abs(a["c"] - b["c"]) > 1e-12 or abs(a["tau"] - b["tau"]) > 1e-12 * max(1, b["tau"]) \
                or abs(a["delta"] - b["delta"]) > 1e-12:
            stop(f"A-L: truth {b['name']} not reproduced by eq8_al_bayes.truth_list")
    if len(Tr) != len(T):
        stop("A-L: truth count differs from the module")
    for t in T:
        if t["kind"] == "M2":
            dq = delta_formula(t["c"], t["tau"], ref["Tref"], ref["q1"], ref["q3"])
            if abs(dq - t["delta"]) > 1e-12:
                stop(f"A-L: section 4 formula does not reproduce delta of {t['name']}")
    if real != cal["realized"]:
        stop("A-L: REALIZATION_AL.json differs from the realizations stored in CALIBRATION_AL.json")
    if not cal.get("fine_procedure"):
        stop("A-L: CALIBRATION_AL.json is not the fine procedure (protocol section 1)")
    th = dict(c21=cal["thresholds"]["c21"], c10=cal["thresholds"]["c10"])
    if round(th["c21"], 6) != CTRL_C21[("AL", "secolare", "d1")]:
        stop(f"A-L: c21 = {th['c21']} differs from the control value of section 2")
    tau20 = AL.tau_of(C_MAIN, 0.20, ref)
    if abs(tau20 - des["tau20"]) > 1e-12:
        stop("A-L: tau(c = 0.10, delta = 0.20) not reproduced")
    m2 = [x for x in real if T[x["t"]]["kind"] == "M2"]
    n_real = sum(bool(x["realized_dyn"]) for x in m2)
    if len(m2) != 54 or n_real != 23 or any(x["realized_dyn"] for x in m2 if abs(x["delta"] - 0.20) <= 1e-6):
        stop(f"A-L: G2 realizations differ from section 3 ({n_real} of {len(m2)}; the four delta = 0.20 nodes must miss)")
    sets = AL.scenario_sets(Tr, gr)
    return dict(cal=cal, frz=frz, real=real, ref=ref, T=T, sets=sets, thresholds=th, tau20_years=tau20, n_realized=n_real)


def families_al(store, cx, full):
    T, cal, sets, mism = cx["T"], cx["cal"], cx["sets"], []
    c21, c10 = cx["thresholds"]["c21"], cx["thresholds"]["c10"]
    rz = {x["t"]: x for x in cx["real"]}
    if full:
        r21 = max(q_higher(lam_values(store, (t, b, 0), "d1", 21), 0.95) for t in sets["null21"] for b in (0, 1))
        r10 = max(q_higher(lam_values(store, (0, b, 0), "d1", 10), 0.95) for b in (0, 1))
        if r21 != c21 or r10 != c10:
            mism.append(f"A-L: thresholds not reproduced ({r21} vs {c21}, {r10} vs {c10})")
    nodes = []
    for t, tr in enumerate(T):
        for b, g in ((0, "G1"), (1, "G2")):
            n, k21, k10 = counts(store, (t, b, 1), "d1", c21, c10)
            if full:
                s = cal["truths"][tr["name"]][g]
                if (n, k21, k10) != (s["lam21_reject"]["n"], s["lam21_reject"]["k"], s["lam10_reject"]["k"]):
                    mism.append(f"A-L {tr['name']} {g}: recount {(n, k21, k10)} vs stored "
                                f"{(s['lam21_reject']['n'], s['lam21_reject']['k'], s['lam10_reject']['k'])}")
            extra = {}
            if tr["kind"] == "M2":
                roles = ["m2"]
                if g == "G2":
                    x = rz[t]
                    real = bool(x["realized_dyn"])
                    extra = dict(realized=real, delta_hat=x["delta_hat"], delta_hat_M0=x["delta_hat_M0"],
                                 delta_realized=x["delta_hat"] - x["delta_hat_M0"],
                                 delta_realized_minus_nominal=x["delta_hat"] - x["delta_hat_M0"] - tr["delta"],
                                 realized_dyn=real,
                                 reason=None if real else "contrasto dinamico non realizzato in G2 (realized_dyn = false): "
                                                          "riga mostrata, non riassegnata ad altro δ")
                else:
                    extra = dict(realized=True)
            else:
                roles = (["null21"] if t in sets["null21"] else []) + (["null10"] if t == 0 else [])
            nodes.append(node(tr["name"], tr["kind"], tr["c"], tr["delta"] if tr["kind"] == "M2" else None,
                              tr["tau"] if tr["kind"] == "M2" else None, n, k21, k10, roles, gen=g, **extra))
    fam = dict(id="AL|secolare|d1|G1+G2", design="A-L", proxy="secolare", level="d1", gen_node="G1+G2",
               procedure="soglia comune massimizzata su G1 e G2", nodes=nodes, historical_stop=False,
               thresholds=dict(c21=c21, c10=c10, source=f"{F['al_cal']}:thresholds (d1, quantile 95 % higher, massimo su G1 e G2)"),
               historical={}, flags=["confronto; fuori da L1"],
               notes=[f"G2: {cx['n_realized']} dei 54 nodi M2 realizzano il contrasto dinamico; i nodi non realizzati sono buchi"])
    return [fam], mism


# ---------------------------------------------------------------------------- B1

def ctx_b1():
    """Scenario table, design metadata (no response column: eq8_b1_mwo.sample reads META_COLS only), reference, N."""
    import eq8_b1_mwo as B
    S_ = B.setup()
    N = {"C2": int(len(S_["lv"]["C2"].rows)), "R1": int(len(S_["lv"]["R1"].rows))}
    if N != B1_N_EXPECTED:
        stop(f"B1: N derived from the design metadata {N} differs from section 2 {B1_N_EXPECTED}")
    ref = S_["ref"]
    scen = {}
    for slot, truth, variant, nd, ph, n, levels in B.scenarios():
        coords = None
        if truth["kind"] in ("M2", "M2tau"):
            c = truth.get("amp", 0.10) if truth["kind"] == "M2tau" else 0.10
            tau_d = B.tau_true_of(truth, ref)
            if truth["kind"] == "M2":
                d = truth["delta"]
                if abs(B.E.tau_for(d, B.a1_for(c, ref), ref) - tau_d) > 1e-9 * tau_d:
                    stop("B1: tau of an M2 scenario not reproduced")
            else:
                d = float(B.E.delta_of(B.a1_for(c, ref), tau_d, ref))
            dq = delta_formula(c, tau_d, ref["T_med"], ref["q1"], ref["q3"])
            tq = tau_formula(c, d, ref["T_med"], ref["q1"], ref["q3"])
            if abs(dq - d) > 1e-10 or abs(tq - tau_d) > 1e-8 * tau_d:
                stop(f"B1: section 4 formula does not reproduce slot {slot}")
            coords = dict(c=c, delta=d, tau_years=tau_d / 365.25)
        scen[(slot, ph)] = dict(slot=slot, truth=truth, variant=variant, node=nd, phase=ph, n=n, levels=tuple(levels), coords=coords)
    sums = {lv: jload(F[f"b1_sum_{lv.lower()}"]) for lv in ("C2", "R1")}
    o2 = {lv: dict(source=f"SUMMARY_B1_{lv}.json table[1] excl_0.2 (slot 1, M1), non ricalcolato", n=sums[lv]["table"]["1"]["n"],
                   rate_wilson=sums[lv]["table"]["1"]["excl_0.2"]) for lv in ("C2", "R1") if "1" in sums[lv]["table"]}
    tau20 = B.E.tau_for(0.20, B.a1_for(C_MAIN, ref), ref) / 365.25
    return dict(B=B, N=N, ref=ref, scen=scen, o2=o2, tau20_years=tau20, seed=B.SEED, slot_index=B.slot_index, nodes=len(B.NODES),
                central=B.CENTRAL, corners=B.CORNERS, deltas=B.DELTAS)


def expected_b1(cx, lev):
    out = {}
    for (slot, ph), sc in cx["scen"].items():
        if lev == "C2":
            out[(slot, ph)] = sc["n"]
        elif "R1" in sc["levels"]:
            out[(slot, ph)] = 99 if ph == "cal" else 100
    return out


def b1_thresholds(store, cx):
    """Per level and node: c21 = max of the two separate 95 % `higher` quantiles over M0 cal and M1 cal; c10 from M0 cal."""
    th = {}
    for lev in ("C2", "R1"):
        th[lev] = {}
        for k in range(cx["nodes"]):
            m0, m1 = lam_values(store, (100 + 10 * k, "cal"), lev, 21), lam_values(store, (100 + 10 * k + 1, "cal"), lev, 21)
            l10 = lam_values(store, (100 + 10 * k, "cal"), lev, 10)
            if not (m0 and m1 and l10):
                continue
            q0, q1 = q_higher(m0, 0.95), q_higher(m1, 0.95)
            th[lev][k] = dict(c21=max(q0, q1), c21_from=("M0" if q0 >= q1 else "M1"), q95_M0=q0, q95_M1=q1,
                              c10=q_higher(l10, 0.95), n_cal_M0=len(m0), n_cal_M1=len(m1))
    return th


def families_b1(store, cx, th, full):
    fams, mism = [], []
    scen = cx["scen"]

    def mk(slot, lev, t):
        sc = scen[(slot, "ver")]
        n, k21, k10 = counts(store, (slot, "ver"), lev, t["c21"], t["c10"])
        kd = sc["truth"]["kind"]
        co = sc["coords"]
        lab = kd + "".join(f"_{a}{b}" for a, b in sc["truth"].items() if a != "kind") + \
            ("" if not sc["variant"] else "|" + ",".join(f"{a}={b}" for a, b in sc["variant"].items()))
        return dict(name=f"slot{slot}:{lab}", kind=kd, c=(co["c"] if co else (0.10 if kd not in ("M0",) else 0.0)),
                    delta=(co["delta"] if co else sc["truth"].get("delta")), tau_years=(co["tau_years"] if co else None),
                    n=n, k21=k21, k10=k10, slot=slot)

    def fam(fid, lev, k, proc, null21, null10, spec, m2, other, insufficient=False, flags=(), notes=(), curve_flags=None):
        t = th[lev].get(k)
        if t is None:
            return None
        nodes = []
        for s in null21:
            nd = mk(s, lev, t)
            nd.pop("delta")
            nd.pop("tau_years")
            nodes.append(node(nd.pop("name"), nd.pop("kind"), nd.pop("c"), None, None, nd.pop("n"), nd.pop("k21"), nd.pop("k10"),
                              ["null21"] + (["null10"] if s in null10 else []), gen=f"nodo {k}", **nd))
        for s, role in [(s, "spec") for s in spec] + [(s, "m2") for s in m2] + [(s, "other") for s in other]:
            nd = mk(s, lev, t)
            nodes.append(node(nd.pop("name"), nd.pop("kind"), nd.pop("c"), nd.pop("delta"), nd.pop("tau_years"), nd.pop("n"),
                              nd.pop("k21"), nd.pop("k10"), [role], gen=f"nodo {k}",
                              note=("fuori curva" if role == "other" else None), **nd))
        return dict(id=fid, design="B1", proxy="MWO", level=lev, gen_node=f"nodo {k}", procedure=proc, nodes=nodes,
                    thresholds=dict(t, source="derivata P11a: massimo dei quantili 95 % higher separati su M0 cal e M1 cal del "
                                              "nodo (c10 dal solo M0 cal); Λ = N ln(SSE ratio)", N=cx["N"][lev]),
                    historical_stop=False, historical=dict(O2_storico=cx["o2"].get(lev)) if k == cx["central"] and not
                    proc.startswith("variante") else {}, insufficient=insufficient, flags=list(flags), notes=list(notes),
                    curve_flags=curve_flags or {})
    C = cx["central"]
    note_node = "nodo generatore noto: soglia condizionata a quel nodo (la procedura storica sceglie il nodo dalle statistiche " \
                "della replica)"
    out = [fam(f"B1|C2|nodo{C}|base", "C2", C, "base, soglia del nodo centrale", [0, 1], [0], [2, 3, 4], list(range(5, 21)),
               [21, 22], notes=[note_node, "slot 21-22 (M4_rise, M2_rate_only) fuori curva"],
               curve_flags={0.05: "manca una ver M1 a c = 0,05: potenza descrittiva",
                            0.2: "manca una ver M1 a c = 0,20: potenza descrittiva"}),
           fam(f"B1|R1|nodo{C}|base", "R1", C, "base, soglia del nodo centrale", [0, 1], [0], [2, 3, 4], [5, 6, 7, 8], [],
               notes=[note_node, "R1 di confronto: 100 ver per slot"])]
    for j, vname in enumerate(("boot=blocks", "t_error=true")):
        s0 = 23 + 5 * j
        out.append(fam(f"B1|C2|nodo{C}|{vname}", "C2", C, f"variante {vname}, soglia centrale", [s0], [], [],
                       list(range(s0 + 1, s0 + 5)), [], insufficient=True,
                       flags=["verifica parziale del nullo (solo M1)"], notes=["sensibilità con soglia centrale"]))
    for i, k in enumerate(cx["corners"]):
        out.append(fam(f"B1|C2|nodo{k}|angolo", "C2", k, "nodo periferico, soglia del nodo", [50 + 2 * i], [], [], [51 + 2 * i],
                       [], insufficient=True, flags=["nessun MDE completo ai nodi periferici (solo M1 e δ = 0,20)"]))
    fams = [f for f in out if f is not None]
    if full:
        t4 = th["C2"].get(C)
        n0, k0, _ = counts(store, (0, "ver"), "C2", t4["c21"], t4["c10"])
        n1, k1, _ = counts(store, (1, "ver"), "C2", t4["c21"], t4["c10"])
        if round(t4["c21"], 6) != CTRL_B1["c21_node4_C2"] or (k0, n0) != (CTRL_B1["fp_M0"], CTRL_B1["n_ver"]) or \
                (k1, n1) != (CTRL_B1["fp_M1"], CTRL_B1["n_ver"]):
            mism.append(f"B1 node {C} C2: control values not reproduced (c21 {t4['c21']}, M0 {k0}/{n0}, M1 {k1}/{n1}; "
                        f"expected {CTRL_B1})")
        base = fams[0]
        if (base["nodes"] and (sum("null21" in nd["roles"] for nd in base["nodes"]),
                               sum("m2" in nd["roles"] for nd in base["nodes"])) != (2, 16)):
            mism.append("B1 base family: m0 + m2 differs from section 5 (2 + 16)")
    return fams, mism


# ============================================================================ design diagnostic (section 6), child process

R1_ALLOWED = ["HARPNUM", "T_REC", "family_id", "x", "phi_mx", "lat_mean_deg", "age_days", "cr", "hemisphere", "cycle", "T0", "R7"]
C2_ALLOWED = ["cr", "hemisphere", "T0", "R7"]


def blind_hmi_setup():
    """Step A data of stage hmi (eq8_a_bayes.hmi_levels) rebuilt from explicit allowed-column lists: identifiers, composition,
    fluxes, T0 and R7; no response column is read (hmi_levels reads ROWS_C2 whole and ROWS_R1 minus the response columns)."""
    hdr1 = list(pd.read_csv(A.ROWS_R1, nrows=0).columns)
    if set(R1_ALLOWED) & set(A.RESPONSE_COLUMNS) or not set(R1_ALLOWED) <= set(hdr1):
        stop("design: allowed R1 columns inconsistent")
    r1 = pd.read_csv(A.ROWS_R1, usecols=R1_ALLOWED)
    lv1 = E.Level("R1", r1, None)
    ref = E.reference(lv1, r1[["T0", f"R{E.W}"]])
    lv2 = E.Level("C2", r1, None)
    c2 = pd.read_csv(A.ROWS_C2, usecols=C2_ALLOWED)
    if not (np.array_equal(c2.cr.to_numpy(), lv2.cr) and np.array_equal(c2.hemisphere.to_numpy(), lv2.hemisphere)):
        stop("design: C2 cells differ from the frozen ROWS_C2 keys")
    if A.sha(A.GENERATOR) != A.GENERATOR_SHA:
        stop("design: E-b generator differs from its receipt")
    theta = A.fixed_theta("hmi")
    A.S["theta"] = theta                             # A.subset (used by eq8_a_all_T.version_data) reads the fixed noise here
    phi = r1.phi_mx.to_numpy()
    d1 = A.Data(lv1.C, (r1.T0.to_numpy() / E.T_SCALE) ** 2, r1.R7.to_numpy() / E.T_SCALE, phi, r1.cr.to_numpy(),
                r1.hemisphere.to_numpy(), r1.family_id.to_numpy(), ref)
    d2 = A.Data(lv2.C, (c2.T0.to_numpy() / E.T_SCALE) ** 2, c2.R7.to_numpy() / E.T_SCALE, None, lv2.cr, lv2.hemisphere,
                None, ref, parent=d1, agg=A.aggregation(lv2, phi))
    return dict(rows=r1, lv={"R1": lv1, "C2": lv2}, data={"R1": d1, "C2": d2}, ref=ref, family=r1.family_id.to_numpy(),
                theta=theta, columns_read={str(A.ROWS_R1): R1_ALLOWED, str(A.ROWS_C2): C2_ALLOWED})


def name_columns(C, rows, cycles, lat, logphi, age=None):
    """Names of the composition columns by exact match with their construction (cycle x hemisphere, Joy per cycle, log Phi,
    age); stops if a column cannot be identified."""
    cand = {}
    for c in cycles:
        for h in ("N", "S"):
            cand[f"g{c}{h}"] = ((rows.cycle.to_numpy() == c) & (rows.hemisphere.to_numpy() == h)).astype(float)
    for c in cycles:
        cand[f"joy{c}"] = (lat - 15) * (rows.cycle.to_numpy() == c)
    cand["logphi"] = logphi
    if age is not None:
        cand["age"] = age
    names = []
    for j in range(C.shape[1]):
        m = [k for k, v in cand.items() if np.allclose(C[:, j], v, rtol=1e-12, atol=1e-12)]
        if len(m) != 1:
            stop(f"design: composition column {j} not identified ({m})")
        names.append(m[0])
    return names


def gls_diag(label, C, names, t2, z, Sigma, n_note, units, weight, extra=None):
    from scipy.linalg import solve_triangular
    X = np.column_stack([C, t2])
    names = list(names) + ["T2"]
    if not (np.isfinite(X).all() and np.isfinite(z).all()):
        stop(f"design {label}: non-finite predictors")
    if Sigma is None:
        Xw, zw = X, z
    else:
        L = np.linalg.cholesky(Sigma)
        Xw = solve_triangular(L, X, lower=True, check_finite=False)
        zw = solve_triangular(L, z, lower=True, check_finite=False)
    s = np.linalg.svd(Xw, compute_uv=False)
    rank = int(np.sum(s > 1e-10 * s[0]))
    if rank < X.shape[1]:
        dep = [nm for j, nm in enumerate(names)
               if np.linalg.matrix_rank(np.delete(Xw, j, axis=1), tol=1e-10 * s[0]) == rank]
        stop(f"design {label}: rank {rank} < {X.shape[1]}; columns involved: {dep}; all columns: {names}")
    gi = [j for j, nm in enumerate(names) if nm.startswith("g")]
    G = Xw[:, gi]
    tw = Xw[:, -1]
    beta = np.linalg.lstsq(Xw, zw, rcond=None)[0]
    r = zw - Xw @ beta
    Q = float(r @ r)
    r0 = zw - G @ np.linalg.lstsq(G, zw, rcond=None)[0]
    Q0 = float(r0 @ r0)
    eT = tw - G @ np.linalg.lstsq(G, tw, rcond=None)[0]
    den = float(np.sqrt((eT @ eT) * (r0 @ r0)))
    n = X.shape[0]
    return dict(design=label, n=n, p=X.shape[1], rank=rank, columns=" ".join(names), Q=Q, Q_over_n=Q / n, Q0=Q0,
                Q_over_Q0=(Q / Q0 if Q0 > 0 else "indisponibile"), corr_w_T2_Tdot2=(float(eT @ r0) / den if den > 0 else None),
                weight=weight, units=units, note=n_note, **(extra or {}))


def b1_truncated(B):
    """Variant (i): regions observed up to 31/12/2009, area series cut with the H6 end rule (only CR entirely before
    1 Jan 2010: H.END_DATE, module attribute set for the call and restored; file unchanged), predictors recomputed on the
    cut series (SG edge), rows with incomplete predictors dropped as in eq8_b1_mwo.setup, cells rebuilt."""
    regions = B.sample()
    t = pd.to_datetime(regions.mwo_time_utc, format="ISO8601")
    regions = regions[(t <= CUT_2009).to_numpy()].reset_index(drop=True)
    n_obs = len(regions)
    old = B.H.END_DATE
    B.H.END_DATE = AREA_END_2009
    try:
        raw = B.area_raw()
    finally:
        B.H.END_DATE = old
    last = {h: int(s.dropna().index.max()) for h, s in raw.items()}
    lv = {"R1": B.Level("R1", regions), "C2": B.Level("C2", regions)}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    ok = P["R1"].notna().all(axis=1).to_numpy()
    if not ok.all():
        regions = regions[ok].reset_index(drop=True)
        lv = {"R1": B.Level("R1", regions), "C2": B.Level("C2", regions)}
        P = {k: v.predictors(raw) for k, v in lv.items()}
    return lv["C2"], P["C2"], dict(regions_to_2009=n_obs, regions_dropped_edge=int((~ok).sum()), regions_kept=len(regions),
                                   last_area_cr=last)


def design_diagnostic():
    """Section 6 in a fresh interpreter (no A-L audit hook, no B1 monkey-patching of the runner before the HMI part)."""
    try:
        return _design_diagnostic()
    except SystemExit as e:
        return dict(_stop=str(e))


def _design_diagnostic():
    import eq8_at_bayes as ATB
    import eq8_a_all_T as AT
    import eq8_bic_tau_versions as BV
    res, checks = [], {}
    S = blind_hmi_setup()
    th = S["theta"]
    p10b_ref = jload(F["p10b_frz"])["ref"]
    checks["ref_03_equals_P10b"] = all(abs(S["ref"][k] - p10b_ref[k]) <= 1e-12 * abs(p10b_ref[k]) for k in p10b_ref)
    if not checks["ref_03_equals_P10b"]:
        stop("design: blind HMI setup does not reproduce the P10b reference")
    lv2 = S["lv"]["C2"]
    rows2 = lv2.rows
    lat2 = (rows2.wl / rows2.phi).to_numpy()
    lphi2 = np.log(rows2.mphi.to_numpy())
    age2 = rows2.age.to_numpy()
    d2 = S["data"]["C2"]
    keep0 = np.abs(lv2.C).sum(axis=0) > 0
    nm_full = name_columns(lv2.C, rows2, (24, 25), lat2, lphi2, age2)
    nm2 = [n for n, k in zip(nm_full, keep0) if k]
    u_hmi = "T² = (T/√10)², Ṫ² = (Ṫ/√10)² con T in √G e Ṫ in √G per giorno; W = Σ⁻¹ (Σ della risposta in Mm²)"
    res.append(gls_diag("HMI 03 C2 (celle A/P10b)", d2.C, nm2, d2.t2, d2.r ** 2, d2.cov(th), "celle C2 di A", u_hmi,
                        "GLS: Σ_C2 = A Σ_R1 Aᵀ, fixed_theta('hmi') (s0, q, v, phi, w = v/2), pesi di flusso"))
    atv_cal = jload(F["atv_cal"])
    for short in ("01b", "09"):
        d, unit = ATB.proxy_series(short)
        T, R = {}, {}
        for k in ("R1", "C2"):
            T[k], R[k] = BV.predictors_for(d, unit, S["lv"][k])
        dv, ok, ref2 = AT.version_data(S, T, R, "C2")
        cref = atv_cal[short]["ref"]
        good = all(abs(ref2[k] - cref[k]) <= 1e-12 * abs(cref[k]) for k in cref) and int(ok.sum()) == ATB.EXPECTED_N[short]["C2"]
        checks[f"ref_n_{short}_equal_ATV"] = good
        if not good:
            stop(f"design: blind setup does not reproduce the A-T-V reference or n of {short}")
        nmv = [n for n, k in zip(nm2, dv.keep) if k]
        cnames = name_columns(dv.C, rows2[ok].reset_index(drop=True), (24, 25), lat2[ok], lphi2[ok], age2[ok])
        if cnames != nmv:
            stop(f"design {short}: composition names {cnames} differ from the expected {nmv}")
        un = ("T² = (T/√10)², Ṫ² = (Ṫ/√10)², T dalla versione " + ATB.PROXIES[short] + ", Ṫ per giorno; W = Σ⁻¹ (Mm²)")
        res.append(gls_diag(f"HMI {short} C2 (A-T-V)", dv.C, nmv, dv.t2, dv.r ** 2, dv.cov(th),
                            f"celle C2 con T e Ṫ finiti (maschera di version_data): {int(ok.sum())} di {len(ok)}", un,
                            "GLS: sottomatrice della covarianza C2 aggregata (fixed_theta('hmi'))"))
    import eq8_b1_mwo as B                           # after the HMI part: it sets runner attributes (scale, fitting)
    SB = B.setup()                                   # catalogue: META_COLS only; daily areas
    u_b1 = "T² = (T/√10)², Ṫ² = (Ṫ/√10)² con T = √(A/100 µhem) (SG7) e Ṫ per giorno; W = I"

    def b1_names(lv):
        r = lv.rows
        return name_columns(lv.C, r, B.CYCLES, (r.wl / r.phi).to_numpy(), np.log(r.mphi.to_numpy()))
    lvb, Pb = SB["lv"]["C2"], SB["P"]["C2"]
    t2b, zb = (Pb.T0.to_numpy() / E.T_SCALE) ** 2, (Pb[f"R{E.W}"].to_numpy() / E.T_SCALE) ** 2
    res.append(gls_diag("Mount Wilson C2 (B1) 1976-2012", lvb.C, b1_names(lvb), t2b, zb, None,
                        f"{len(lvb.rows)} celle, {len(SB['regions'])} regioni", u_b1, "W = I (pesi del fit B1)"))
    lvt, Pt, info = b1_truncated(B)
    res.append(gls_diag("Mount Wilson C2 ≤ 2009, (i) principale", lvt.C, b1_names(lvt), (Pt.T0.to_numpy() / E.T_SCALE) ** 2,
                        (Pt[f"R{E.W}"].to_numpy() / E.T_SCALE) ** 2, None,
                        "regioni ≤ 31/12/2009 prima delle celle; T e Ṫ ricalcolati sulla serie delle aree troncata "
                        f"(bordo SG); {info}", u_b1, "W = I"))
    x_end = lvb.rows.cr.to_numpy() + 0.5
    jd = E.CR_EPOCH_JD + x_end * E.CR_SYNODIC
    when = pd.to_datetime(jd - 2440587.5, unit="D")
    m = (when <= CUT_2009)
    m = np.asarray(m)
    Cm = lvb.C[m]
    keep = np.abs(Cm).sum(axis=0) > 0
    nmb = b1_names(lvb)
    res.append(gls_diag("Mount Wilson C2 ≤ 2009, (ii) seconda", Cm[:, keep], [n for n, k in zip(nmb, keep) if k], t2b[m], zb[m],
                        None, f"celle della serie intera con centro della rotazione ≤ 31/12/2009: {int(m.sum())} di {len(m)}; "
                              "predittori della serie intera", u_b1, "W = I"))
    loaded = sorted(os.path.relpath(mod.__file__, _REPO) for mod in list(sys.modules.values())
                    if getattr(mod, "__file__", None) and os.path.abspath(mod.__file__).startswith(_REPO + os.sep))
    return dict(rows=res, checks=checks, columns_read=dict(S["columns_read"], **{
        str(B.CAT): list(B.META_COLS), "ROWS_C2 keys check": C2_ALLOWED}), loaded_modules=loaded)


def run_design_child():
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(1) as pool:
        out = pool.apply(design_diagnostic)
    if "_stop" in out:
        raise SystemExit(out["_stop"])
    return out


# ============================================================================ context, freeze, compute, outputs

def data_inputs():
    return [Path(p) for p in F.values()] + DESIGN_FILES


def all_inputs():
    return [PROTOCOL] + [Path(m) for m in MODULES] + data_inputs()


def original_receipts():
    """The replicate and calibration files are the products registered by the original run receipts."""
    bad = []
    for rr, d, names in ((F["p10b_rr"], D_P10B, ("REPLICATES_P10B.jsonl", "CALIBRATION_P10B.json")),
                         (F["atv_rr"], D_ATV, ("REPLICATES_ATV.jsonl", "CALIBRATION_ATV.json")),
                         (F["al_rr"], D_AL, ("REPLICATES_AL_FINE.jsonl", "CALIBRATION_AL.json", "REALIZATION_AL.json"))):
        prod = jload(rr)["products"]
        for nm in names:
            if prod.get(nm) != sha(d / nm):
                bad.append(f"{d / nm} differs from {rr}")
    meta = jload(F["p10b_meta"])
    if meta.get("mode") != "run" or meta.get("freeze") != sha(F["p10b_frz"]):
        bad.append("REPLICATES_META.json does not point to FREEZE_P10B.json of a real run")
    if bad:
        stop("; ".join(bad))
    return "prodotti delle ricevute di corsa originali verificati"


def frozen_dictionaries(cp, ca, cl, cb):
    return dict(
        P10b=dict(ref=cp["ref"], truths=cp["T"], thresholds=cp["thresholds"], tau20_years=cp["tau20_years"],
                  historical=cp["hist"]),
        ATV={p: dict(ref=x["ref"], truths=x["T"], thresholds=x["thresholds"], tau20_years=x["tau20_years"],
                     null21=x["sets"]["null21"], null10=x["sets"]["null10"]) for p, x in ca["proxies"].items()},
        AL=dict(ref=cl["ref"], truths=cl["T"], thresholds=cl["thresholds"], tau20_years=cl["tau20_years"],
                null21=cl["sets"]["null21"], realized=[dict(t=x["t"], name=x["name"], realized_dyn=x["realized_dyn"],
                                                            delta_hat=x["delta_hat"], delta_hat_M0=x["delta_hat_M0"])
                                                       for x in cl["real"]]),
        B1=dict(ref=cb["ref"], N=cb["N"], tau20_years=cb["tau20_years"], seed_base=cb["seed"],
                scenarios=[dict(slot=s["slot"], phase=s["phase"], truth=s["truth"], variant=s["variant"], node=s["node"],
                                n=s["n"], levels=list(s["levels"]), coords=s["coords"]) for s in cb["scen"].values()]),
        controls=dict(c21={"|".join(k): v for k, v in CTRL_C21.items()}, tau20=CTRL_TAU20,
                      atv_max_fp={"|".join(k): v for k, v in CTRL_ATV_MAXFP.items()}, b1=CTRL_B1, b1_N=B1_N_EXPECTED))


def compute(limit, out_dir, mode):
    """Everything of sections 1-7 into out_dir. limit = 0: full pass (counts and recounts checked); limit > 0: first `limit`
    lines of every replicate file (counts and recounts not checked)."""
    t0 = time.time()
    full = not limit
    log = {}
    cp, ca = ctx_p10b(), ctx_atv()
    if full:
        log["original_receipts"] = original_receipts()
    t1 = time.time()
    sp, ip = read_p10b(F["p10b_rep"], limit, P10B.seed_of)
    log["p10b_read_s"] = time.time() - t1
    t1 = time.time()
    sa, ia = read_atv(F["atv_rep"], limit, V.seed_of)
    log["atv_read_s"] = time.time() - t1
    cb = ctx_b1()
    t1 = time.time()
    sb, ib = read_b1(F["b1_rep"], limit, cb["scen"], cb["seed"], cb["slot_index"], cb["N"])
    log["b1_read_s"] = time.time() - t1
    t1 = time.time()
    design = run_design_child()
    log["design_s"] = time.time() - t1
    import eq8_al_bayes as AL                         # last: its audit hook refuses SSN/SILSO paths (design child is done)
    cl = ctx_al(AL)
    t1 = time.time()
    sl, il = read_al(F["al_rep"], limit, AL.seed_of)
    log["al_read_s"] = time.time() - t1
    counts_ok = "non verificati (prova ridotta: prime righe di ogni file)"
    if full:
        for lev in P10B_LEVELS:
            check_complete(sp, expected_p10b(), lev, "P10b")
        if ip["fixed"] != 76000 or ip["proxy"] != 1800 or ip["rows"] != 77800 or \
                set(ip["proxy_keys"]) != {("proxy", l, r) for l in range(9) for r in range(P10B.N_PROXY)}:
            stop(f"P10b row counts differ from section 1: {ip['rows']} rows, {ip['fixed']} fixed, {ip['proxy']} proxy")
        for lev in ATV_LEVELS:
            check_complete(sa, expected_atv(), lev, "A-T-V")
        if ia["rows"] != 244000:
            stop(f"A-T-V: {ia['rows']} rows instead of 244000")
        check_complete(sl, {(a, b, k): AL.N_REP for a in range(59) for b in (0, 1) for k in (0, 1)}, "d1", "A-L")
        if (il["rows"], il["truth"], il["mix"], il["taud"]) != (247000, 236000, 9000, 2000) or \
                set(il["mix_keys"]) != {(a, r) for a in range(3) for r in range(AL.N_MIX)} or \
                set(il["taud_keys"]) != {(a, r) for a in range(2) for r in range(AL.N_REP)}:
            stop(f"A-L row counts differ from section 1: {il['rows']}, {il['truth']}, {il['mix']}, {il['taud']}")
        for lev in ("C2", "R1"):
            check_complete(sb, expected_b1(cb, lev), lev, "B1")
        nb = {lev: sum(len(e[lev][0]) for e in sb.values() if lev in e) for lev in ("C2", "R1")}
        nbp = {(lev, ph): sum(len(e[lev][0]) for (s, p), e in sb.items() if lev in e and p == ph)
               for lev in ("C2", "R1") for ph in ("cal", "ver")}
        if ib["rows"] != 24319 or nb != {"C2": 24319, "R1": 1791} or nbp != {("C2", "cal"): 16119, ("C2", "ver"): 8200,
                                                                             ("R1", "cal"): 891, ("R1", "ver"): 900}:
            stop(f"B1 counts differ from section 1: {ib['rows']} rows, {nb}, {nbp}")
        counts_ok = "verificati (insieme esatto delle chiavi, semi, conteggi per verità, fase e livello, nessun duplicato)"
    th_b1 = b1_thresholds(sb, cb)
    fams, mism = [], []
    for fn, args in ((families_p10b, (sp, cp, full)), (families_atv, (sa, ca, full)), (families_al, (sl, cl, full))):
        f, m = fn(*args)
        fams += f
        mism += m
    fb, mb = families_b1(sb, cb, th_b1, full)
    fams += fb
    mism += mb
    if mism:
        stop("discrepancies with the original summaries:\n  " + "\n  ".join(mism))
    recount = ("riconteggi uguali ai riepiloghi originali (P10b, A-T-V, A-L) e valori di controllo B1 riprodotti" if full
               else "non eseguito (prova ridotta)")
    for f in fams:
        evaluate(f)
    loaded = sorted(os.path.relpath(mod.__file__, _REPO) for mod in list(sys.modules.values())
                    if getattr(mod, "__file__", None) and os.path.abspath(mod.__file__).startswith(_REPO + os.sep))
    loaded_all = sorted(set(loaded) | set(design["loaded_modules"]))
    unhashed = [m for m in loaded_all if m not in MODULES]
    write_outputs(out_dir, fams, design, cp, ca, cl, cb, th_b1, ib, dict(
        mode=mode, limit=limit, counts=counts_ok, recount=recount, rows_read=dict(P10b=ip["rows"], ATV=ia["rows"],
                                                                               AL=il["rows"], B1=ib["rows"]),
        timing_s=dict(log, total=time.time() - t0), loaded_modules=loaded_all, loaded_modules_not_in_receipt_list=unhashed,
        peak_rss_GiB_parent=rss_gib()))
    return fams, design, unhashed, recount


def fam_rows(fams):
    mde, nulls = [], []
    for f in fams:
        for nd in f["nodes"]:
            base = dict(family=f["id"], design=f["design"], proxy=f["proxy"], level=f["level"],
                        generator_or_node=nd["gen"] or f["gen_node"], procedure=f["procedure"], truth=nd["name"], kind=nd["kind"],
                        c=nd["c"], alpha_sim=f["alpha_sim"], m0=f["m0"], m2=f["m2"])
            if {"m2", "other"} & set(nd["roles"]):
                cv = None
                if "m2" in nd["roles"]:
                    cv = next((x for x in f["curves"].values() if (x["generator"] or "") == nd["gen"]
                               and abs(x["c"] - nd["c"]) < 1e-12), None)
                w = nd["wilson21"]
                mde.append(dict(base, curve=("sola derivata / fuori curva" if "other" in nd["roles"] else f"c={nd['c']:g}"),
                                delta=nd["delta"], tau_years=nd["tau_years"], n=nd["n"], rejections=nd["k21"], power=nd["rate21"],
                                wilson_lo=w[0], wilson_hi=w[1], cp_lower_sim=nd["cp_lower21"],
                                realized=({True: "sì", False: "no"}.get(nd.get("realized"), "n.a.")),
                                reason=nd.get("reason") or nd.get("note"), delta_hat=nd.get("delta_hat"),
                                delta_hat_M0=nd.get("delta_hat_M0"), delta_realized=nd.get("delta_realized"),
                                delta_realized_minus_nominal=nd.get("delta_realized_minus_nominal"),
                                threshold_c21=f["thresholds"]["c21"],
                                label=(cv["label"] if cv else "fuori dalle curve (descrittivo)"),
                                status80=(cv["nodes"][[x["truth"] for x in cv["nodes"]].index(nd["name"])]["status80"] if cv else None)))
            for role, stat, k, thr, cpk, wk in (("null21", "Λ21", "k21", "c21", "cp_upper21", "wilson21"),
                                                 ("spec", "Λ21", "k21", "c21", "cp_upper21", "wilson21"),
                                                 ("null10", "Λ10", "k10", "c10", "cp_upper10", "wilson10")):
                if role in nd["roles"]:
                    w = nd[wk]
                    nulls.append(dict(base, role={"null21": "nulla (controllo del livello)", "spec": "specificità (M3/M5)",
                                                  "null10": "nulla di Λ10 (M0 e varianti)"}[role],
                                      statistic=stat, threshold=f["thresholds"][thr], n=nd["n"], false_positives=nd[k],
                                      rate=(nd[k] / nd["n"]) if nd["n"] else None, wilson_lo=w[0], wilson_hi=w[1],
                                      cp_upper_sim=nd[cpk],
                                      within_5pct=(None if nd[cpk] is None else bool(nd[cpk] <= FP_LEVEL)),
                                      flags="; ".join(f.get("flags", []))))
    return mde, nulls


MDE_COLS = ["family", "design", "proxy", "level", "generator_or_node", "procedure", "curve", "truth", "kind", "c", "delta",
            "tau_years", "n", "rejections", "power", "wilson_lo", "wilson_hi", "cp_lower_sim", "alpha_sim", "m0", "m2", "realized",
            "reason", "delta_hat", "delta_hat_M0", "delta_realized", "delta_realized_minus_nominal", "threshold_c21", "status80",
            "label"]
NULL_COLS = ["family", "design", "proxy", "level", "generator_or_node", "procedure", "truth", "kind", "c", "role", "statistic",
             "threshold", "n", "false_positives", "rate", "wilson_lo", "wilson_hi", "cp_upper_sim", "alpha_sim", "m0", "m2",
             "within_5pct", "flags"]
DESIGN_COLS = ["design", "n", "p", "rank", "columns", "Q", "Q_over_n", "Q0", "Q_over_Q0", "corr_w_T2_Tdot2", "weight", "units",
               "note"]


DECLARED_CHOICES = [
    "Λ10: stesso α simultaneo della famiglia per il limite superiore dei falsi positivi (il protocollo definisce un solo α).",
    "A-L G2: i nodi non realizzati (realized_dyn = false) sono buchi della curva, non nodi che non passano; contano in m2.",
    "Stabilità: «incompleta» se dopo il nodo stabile esiste un nodo non verificabile o non esiste alcun nodo verificabile.",
    "P10b: l'arresto storico (numeric_check.stop = true) si applica alle tre famiglie C2, R1, C2sp.",
    "B1 varianti (boot=blocks, t_error) e nodi periferici: etichetta «verifiche insufficienti» (nullo parziale, nessun MDE "
    "completo); B1 curve a c = 0,05 e 0,20: «verifiche insufficienti» (nessuna ver M1 corrispondente).",
    "B1: Λ10 verificato solo dove esiste una ver M0 (base C2 e R1 del nodo centrale).",
    "B1 taglio ≤ 2009 (i): serie delle aree troncata con la regola H6 (solo rotazioni interamente prima del 1/1/2010); "
    "(ii): celle con centro della rotazione ≤ 31/12/2009.",
    "HMI 03, 01b, 09: dati del passo A ricostruiti con liste esplicite di colonne (R1: " + ", ".join(R1_ALLOWED) +
    "; C2: " + ", ".join(C2_ALLOWED) + "), riferimenti e numerosità verificati contro P10b e A-T-V.",
    "B1: M1 dello slot 1 ha c = 0,10 come etichetta del generatore originale.",
    "HMI: A.S['theta'] = A.fixed_theta('hmi') prima di AT.version_data.",
    "Diagnostica in processo figlio spawn per isolare gli audit hook e le modifiche al runner.",
]
PRE_FREEZE = dict(
    source="dichiarazione della sessione interattiva di Claude",
    dry="dry --limit 0 in /tmp, 30 s, 0,4 GB, prima del congelamento",
    scope="sole repliche sintetiche e predittori, nessuna risposta osservata",
    checks="riconteggi concordi con i riepiloghi originali, selftest OK",
    b1_c21_node4_C2=5.103261,
    official=False,
)


def write_outputs(out_dir, fams, design, cp, ca, cl, cb, th_b1, ib, run_info):
    out_dir = Path(out_dir)
    mde, nulls = fam_rows(fams)
    write_csv(out_dir / "MDE_P11A.csv", mde, MDE_COLS)
    write_csv(out_dir / "NULLS_P11A.csv", nulls, NULL_COLS)
    write_csv(out_dir / "DESIGN_P11A.csv", design["rows"], DESIGN_COLS)
    summ = dict(
        stage="P11a", protocol=str(PROTOCOL), nature="riesame sintetico post hoc dichiarato; nessuna nuova simulazione, nessun "
                                                    "seme nuovo, nessuna risposta osservata",
        run=run_info,
        rules=dict(family="disegno × proxy × livello × procedura con soglia comune (A-L: G1 e G2 insieme)",
                   alpha="Clopper–Pearson unilaterale a α = 0,05/(m0 + m2)", level_control="limite superiore FP di Λ21 ≤ 0,05 "
                   "in tutte le nulle della famiglia", axis="δ al riferimento del disegno, c = 0,10 primario",
                   mde="MDE80_primo, MDE80_stabile, MDE50_primo, MDE50_stabile; nessuna interpolazione",
                   strict="rifiuto solo se Λ > c"),
        families=[{k: v for k, v in f.items() if k not in ("nodes", "curve_flags")} for f in fams],
        historical_stops=dict(P10b=cp["hist"]),
        O2_historical=dict(ATV={p: {lev: x["o2"][lev] for lev in ATV_LEVELS} for p, x in ca["proxies"].items()}, B1=cb["o2"]),
        conversions=dict(tau_c010_d020_years={"03": cp["tau20_years"], "01b": ca["proxies"]["01b"]["tau20_years"],
                                              "09": ca["proxies"]["09"]["tau20_years"], "A-L": cl["tau20_years"],
                                              "B1": cb["tau20_years"]},
                         refs={"03": cp["ref"], "01b": ca["proxies"]["01b"]["ref"], "09": ca["proxies"]["09"]["ref"],
                               "A-L": cl["ref"], "B1": cb["ref"]},
                         formula="δ = c τ² (q3² − q1²) / (T*² + c τ² q3²), coordinate dai manifest a piena precisione"),
        comparisons=comparisons(fams),
        design_diagnostic=dict(checks=design["checks"], columns_read=design["columns_read"]),
        declared_choices=DECLARED_CHOICES)
    write_atomic(out_dir / "MDE_SUMMARY_P11A.json", dumps(summ))
    b1 = dict(statistic="Λ21 = N ln(SSE_M1/SSE_M2), Λ10 = N ln(SSE_M0/SSE_M1), SSE del fit completo; tolleranza sul log-rapporto "
                        "prima di moltiplicare: ℓ ∈ (−1e-9, 0) → 0, ℓ < −1e-9 o SSE non positiva/non finita → arresto",
              N=cb["N"], N_source="eq8_b1_mwo.setup(): len(Level C2 rows), len(Level R1 rows) (soli metadati)",
              thresholds={lev: {str(k): v for k, v in d.items()} for lev, d in th_b1.items()},
              min_logratio=ib["min_logratio"], zeroed_by_tolerance=ib["zeroed"],
              controls=dict(expected=CTRL_B1, cp_upper_6_of_200_alpha_0p05_over_18=cp_upper(6, 200, 0.05 / 18)),
              note="nodo generatore noto: soglia condizionata al nodo; la procedura storica sceglie il nodo dalle statistiche "
                   "della replica (dichiarato); O1 e O2 storici restano separati")
    write_atomic(out_dir / "B1_LAMBDA_P11A.json", dumps(b1))


# ---------------------------------------------------------------------------- commands

def freeze(approval):
    if not approval.strip():
        stop("freeze needs an approval text")
    if not PROTOCOL.exists():
        raise SystemExit("P11a refused: frozen protocol copy docs/PROTOCOL_EQ8_P11A.md missing")
    if RECEIPT.exists():
        raise SystemExit("P11a refused: FREEZE_P11A.json exists")
    _WRITE_OK.append(os.path.abspath(OUT))
    files = {str(p): sha(p) for p in all_inputs()}               # before any lazy import (A-L audit hook)
    original_receipts()
    cp, ca, cb = ctx_p10b(), ctx_atv(), ctx_b1()
    import eq8_al_bayes as AL
    cl = ctx_al(AL)
    rec = dict(stage="P11a", approval=approval, frozen=time.strftime("%Y-%m-%dT%H:%M:%S"), sha256=files,
               frozen_dictionaries=frozen_dictionaries(cp, ca, cl, cb), products=list(PRODUCTS),
               seeds="nessun seme nuovo: solo repliche già prodotte", observed_access="nessuna risposta osservata",
               declared_choices=DECLARED_CHOICES, pre_freeze=PRE_FREEZE)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(RECEIPT, "x") as fh:
        fh.write(dumps(rec))
    print(dumps(dict(n_files=len(files), receipt=str(RECEIPT), receipt_sha256=sha(RECEIPT))))


def verify_receipt():
    if not RECEIPT.exists():
        raise SystemExit("P11a refused: no freeze receipt results/EQ8_P11A/FREEZE_P11A.json")
    rec = jload(RECEIPT)
    if rec.get("stage") != "P11a" or not str(rec.get("approval", "")).strip():
        raise SystemExit("P11a refused: receipt stage or approval")
    if set(rec["sha256"]) != {str(p) for p in all_inputs()}:
        raise SystemExit("P11a refused: receipt inputs differ from the code")
    for p, h in rec["sha256"].items():
        if sha(p) != h:
            raise SystemExit(f"P11a refused: {p} differs from the receipt")
    return rec


def run():
    rec = verify_receipt()                                        # every hash before any lazy import
    if RUN_RECEIPT.exists() or any((OUT / p).exists() for p in PRODUCTS):
        raise SystemExit("P11a refused: outputs exist (write once)")
    _WRITE_OK.append(os.path.abspath(OUT))
    cp, ca, cb = ctx_p10b(), ctx_atv(), ctx_b1()
    import eq8_al_bayes as AL
    cl = ctx_al(AL)
    fd = json.loads(dumps(frozen_dictionaries(cp, ca, cl, cb)))
    if fd != rec["frozen_dictionaries"]:
        raise SystemExit("P11a refused: truth dictionaries, references or thresholds differ from the freeze receipt")
    fams, design, unhashed, recount = compute(0, OUT, "run")
    if unhashed:
        raise SystemExit(f"P11a stopped: modules loaded but not fingerprinted in the receipt: {unhashed}")
    write_atomic(RUN_RECEIPT, dumps(dict(freeze_receipt_sha256=sha(RECEIPT), products={p: sha(OUT / p) for p in PRODUCTS},
                                         recount=recount)))
    print_preview(fams, design)


def dry(out, limit):
    out = Path(out).resolve()
    if out == Path(_REPO).resolve() or Path(_REPO).resolve() in out.parents:
        raise SystemExit("P11a refused: dry output must be outside the repository (never results/)")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fams, design, unhashed, recount = compute(limit, out, "dry")
    write_atomic(out / "DRY_INFO_P11A.json", dumps(dict(limit=limit, recount=recount, modules_not_in_list=unhashed,
                                                        seconds=time.time() - t0, peak_rss_GiB_parent=rss_gib(),
                                                        note="prova a secco: nessuna ricevuta, nessuna scrittura in results/")))
    print_preview(fams, design)
    print(dumps(dict(seconds=time.time() - t0, peak_rss_GiB_parent=rss_gib(), recount=recount, modules_not_in_list=unhashed)))


def print_preview(fams, design):
    for f in fams:
        lc = f["level_control"]
        mf = lc["max_fp"]
        print(f"{f['id']}: m0={f['m0']} m2={f['m2']} alpha={f['alpha_sim']:.3g} level_controlled={lc['controlled']} "
              f"max_fp={None if mf is None else (mf['truth'], mf['gen'], mf['k'], mf['n'], round(mf['cp_upper_sim'], 4))}")
        for key, cv in f["curves"].items():
            def s(d):
                return None if d is None else f"δ={d['delta']:.4g} τ={d['tau_years'] if d['tau_years'] is None else round(d['tau_years'], 3)}"
            print(f"   {key}: 80primo {s(cv['MDE80_primo'])} | 80stabile {s(cv['MDE80_stabile'])} ({cv['stability80']}) | "
                  f"50primo {s(cv['MDE50_primo'])} | {cv['label']}")
    for r in design["rows"]:
        print(f"DESIGN {r['design']}: n={r['n']} Q={r['Q']:.6g} Q0={r['Q0']:.6g} Q/Q0={r['Q_over_Q0']} corr={r['corr_w_T2_Tdot2']}")


# ============================================================================ selftest (synthetic extracts, known counts)

def selftest():
    t0 = time.time()
    rep = {}
    # 1. intervals: protocol section 5 (8.06 % with m0 + m2 = 18) and reviewer round 1 (6.42 % with two nulls)
    assert abs(cp_upper(6, 200, 0.05 / 18) - 0.0806) < 5e-5, cp_upper(6, 200, 0.05 / 18)
    assert abs(cp_upper(6, 200, 0.05 / 2) - 0.0642) < 5e-5, cp_upper(6, 200, 0.05 / 2)
    assert cp_lower(0, 10, 0.01) == 0.0 and cp_upper(10, 10, 0.01) == 1.0 and cp_upper(3, 0, 0.01) is None
    for k, n in ((1, 20), (13, 200), (199, 200)):
        assert cp_lower(k, n, 0.01) <= k / n <= cp_upper(k, n, 0.01)
    w = jload(F["p10b_cal"])["C2"]["verification"]["M0"]
    assert np.allclose(wilson(w["rej21"], w["n"]), w["wilson21"], rtol=0, atol=1e-15)
    rep["intervals"] = "ok"
    # 2. MDE rule
    def nd_(name, d, k, n=100, real=None):
        x = dict(name=name, delta=d, tau_years=d * 10, n=n, k21=k, realized=real)
        x["cp_lower21"] = cp_lower(k, n, 0.05 / 10) if n else None
        return x
    pat = [nd_("a", .1, 10), nd_("b", .2, 99), nd_("c", .3, 20), nd_("d", .4, 100), nd_("e", .5, 100), nd_("f", .6, 0, n=0),
           nd_("g", .7, 100)]
    r = mde_curve(pat, 0.80)
    assert r["primo"]["truth"] == "b" and r["stabile"]["truth"] == "d" and r["relapses"] == ["c"]
    assert [h["truth"] for h in r["holes"]] == ["f"] and r["stability"].startswith("incompleta: nodi successivi")
    r = mde_curve([nd_("a", .1, 10), nd_("b", .2, 100), nd_("c", .3, 100)], 0.80)
    assert r["primo"]["truth"] == "b" and r["stabile"]["truth"] == "b" and r["stability"] == "completa"
    r = mde_curve([nd_("a", .1, 10), nd_("b", .2, 30), nd_("c", .3, 100)], 0.80)
    assert r["stabile"]["truth"] == "c" and r["stability"].startswith("incompleta: nessun")
    r = mde_curve([nd_("a", .1, 10), nd_("b", .2, 100, real=False)], 0.80)
    assert r["primo"] is None and r["delta_max_verified"] == .1 and r["holes"][0]["truth"] == "b"
    fam = dict(nodes=[node("M0", "M0", 0, None, None, 200, 6, 1, ["null21", "null10"]),
                      node("M1", "M1", .1, None, None, 200, 4, 0, ["null21"])] +
               [node(f"M2_{i}", "M2", .1, .05 * (i + 1), i + 1.0, 200, min(200, 50 + 10 * i), 0, ["m2"]) for i in range(16)])
    evaluate(fam)
    assert fam["m0"] == 2 and fam["m2"] == 16 and abs(fam["level_control"]["max_fp"]["cp_upper_sim"] - 0.0806) < 5e-5
    assert not fam["level_control"]["controlled"] and fam["curves"]["c=0.1"]["label"] == L_LEVEL
    rep["mde_rule"] = "ok"
    # 3. synthetic extracts with known counts
    import eq8_b1_mwo as B
    scen = {(s, ph): dict(truth=t, variant=v, node=nd, n=n, levels=tuple(lv)) for s, t, v, nd, ph, n, lv in B.scenarios()}
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        def wr(name, rows, tail=""):
            p = td / name
            p.write_text("".join(json.dumps(x) + "\n" for x in rows) + tail)
            return p
        lv = lambda a, b: {"lam21": a, "lam10": b}  # noqa: E731
        rows = [dict(kind="fixed", t=0, k=1, r=r, seed=P10B.seed_of(0, 1, r), C2=lv(float(r), 9 - r), R1=lv(0.0, 0.0),
                     C2sp=lv(1e-12, 0.0)) for r in range(10)]
        rows.append(dict(kind="proxy", l=0, j=2, r=0, resp={}))
        s, info = read_p10b(wr("p.jsonl", rows), 0, P10B.seed_of)
        assert counts(s, (0, 1), "C2", 4.0, 4.0) == (10, 5, 5) and info["proxy"] == 1 and counts(s, (0, 1), "R1", 0, 0) == (10, 0, 0)
        assert read_p10b(wr("p.jsonl", rows), 3, P10B.seed_of)[1]["fixed"] == 3
        for bad, what in ((rows[:3] + rows[2:3], "duplicate"),
                          ([dict(rows[0], seed=1)], "seed"),
                          ([dict(rows[0], C2=lv(-1e-6, 0.0))], "negative"),
                          ([dict(rows[0], C2=lv(float("nan"), 0.0))], "non-finite")):
            try:
                read_p10b(wr("bad.jsonl", bad), 0, P10B.seed_of)
                raise AssertionError(f"P10b {what} not refused")
            except SystemExit as e:
                assert what in str(e), e
        try:
            read_p10b(wr("trunc.jsonl", rows[:2], tail='{"kind": "fixed"'), 0, P10B.seed_of)
            raise AssertionError("truncated line not refused")
        except SystemExit as e:
            assert "truncated" in str(e)
        rows = [dict(proxy="09", t=5, k=1, r=r, seed=V.seed_of(1, 5, 1, r), C2=lv(r * 0.5, 0.0), R1=lv(3.0, 3.0))
                for r in range(8)]
        s, _ = read_atv(wr("a.jsonl", rows), 0, V.seed_of)
        assert counts(s, ("09", 5, 1), "C2", 2.0, 1.0) == (8, 3, 0) and counts(s, ("09", 5, 1), "R1", 3.0, 2.9) == (8, 0, 8)
        # A-L: separate file (its module installs an audit hook on SSN paths; nothing of that kind is read in the selftest)
        import eq8_al_bayes as AL
        rows = [dict(kind="truth", a=3, b=1, k=1, r=r, seed=AL.seed_of("truth", 3, 1, 1, r), d1=lv(10.0 * r, 1.0)) for r in range(5)]
        rows.append(dict(kind="mix", a=1, b=0, k=0, r=7, seed=AL.seed_of("mix", 1, 0, 0, 7)))
        s, info = read_al(wr("l.jsonl", rows), 0, AL.seed_of)
        assert counts(s, (3, 1, 1), "d1", 20.0, 0.5) == (5, 2, 5) and info["mix"] == 1 and info["truth"] == 5
        # B1: Lambda = N ln(SSE ratio), threshold = max of separate quantiles, strict rejection, tolerance
        Nt = {"C2": 10, "R1": 100}

        def b1row(slot, ph, r, l21, l10=0.0, lev=("C2",), s2=100.0):
            sc = scen[(slot, ph)]
            x = dict(slot=slot, phase=ph, seed=B.SEED + 400 * B.slot_index(slot) + (0 if ph == "cal" else 200) + r,
                     node=sc["node"], truth=sc["truth"], variant=sc["variant"])
            for L in lev:
                s1 = s2 * math.exp(l21 / Nt[L])
                x[L] = {"sse": {"M2": s2, "M1": s1, "M0": s1 * math.exp(l10 / Nt[L])}}
            return x
        rows = [b1row(140, "cal", r, float(r), lev=("C2", "R1") if r < 99 else ("C2",)) for r in range(20)]
        rows += [b1row(141, "cal", r, 0.5 * r, lev=("C2", "R1") if r < 99 else ("C2",)) for r in range(20)]
        rows += [b1row(0, "ver", r, v, lev=("C2", "R1")) for r, v in enumerate((10.0, 19.0, 19.5, 25.0))]
        x = b1row(1, "ver", 0, 0.0, lev=("C2", "R1"))
        x["C2"]["sse"]["M1"] = 100.0 * (1 - 1e-12)                    # ln ratio = -1e-12: zeroed by the tolerance
        rows.append(x)
        s, info = read_b1(wr("b.jsonl", rows), 0, scen, B.SEED, B.slot_index, Nt)
        cxb = dict(nodes=len(B.NODES))
        th = b1_thresholds(s, cxb)
        assert abs(th["C2"][4]["c21"] - 19.0) < 1e-9 and th["C2"][4]["c21_from"] == "M0" and abs(th["C2"][4]["q95_M1"] - 9.5) < 1e-9
        assert counts(s, (0, "ver"), "C2", th["C2"][4]["c21"], 1.0) == (4, 2, 0)
        assert info["zeroed"]["C2_l21"] == 1 and lam_values(s, (1, "ver"), "C2", 21) == [0.0]
        assert abs(lam_values(s, (0, "ver"), "R1", 21)[2] - 19.5) < 1e-9
        for mod, what in ((lambda y: y["C2"]["sse"].__setitem__("M1", 100.0 * (1 - 1e-6)), "negative log-ratio"),
                          (lambda y: y["C2"]["sse"].__setitem__("M2", 0.0), "not positive"),
                          (lambda y: y.__setitem__("seed", y["seed"] + 300), "outside"),
                          (lambda y: y.__setitem__("truth", {"kind": "M0"}), "scenario table"),
                          (lambda y: y.pop("R1"), "levels")):
            y = json.loads(json.dumps(b1row(1, "ver", 0, 0.0, lev=("C2", "R1"))))
            mod(y)
            try:
                read_b1(wr("bb.jsonl", [y]), 0, scen, B.SEED, B.slot_index, Nt)
                raise AssertionError(f"B1 {what} not refused")
            except SystemExit as e:
                assert what in str(e), e
    rep["synthetic_extracts"] = "ok"
    # 4. conversions (section 4) and control thresholds (section 2) from the frozen JSON
    ref = jload(F["p10b_frz"])["ref"]
    t2m = (ref["T_med"] / E.T_SCALE) ** 2
    tq = tau_formula(0.10, 0.20, ref["T_med"], ref["q1"], ref["q3"])
    assert abs(tq - V.tau_days(0.10, 0.20, ref, t2m)) < 1e-9 * tq and round(tq / YEAR, 4) == CTRL_TAU20["03"]
    acal = jload(F["atv_cal"])
    for p in ("01b", "09"):
        rf = acal[p]["ref"]
        tq = tau_formula(0.10, 0.20, rf["T_med"], rf["q1"], rf["q3"])
        assert round(tq / YEAR, 4) == CTRL_TAU20[p] and abs(delta_formula(0.10, tq, rf["T_med"], rf["q1"], rf["q3"]) - 0.2) < 1e-12
        for lev in ATV_LEVELS:
            assert round(acal[p]["levels"][lev]["thresholds"]["c21"], 6) == CTRL_C21[("ATV", p, lev)]
    pcal = jload(F["p10b_cal"])
    for lev in P10B_LEVELS:
        assert round(pcal[lev]["c21"], 6) == CTRL_C21[("P10b", "03", lev)]
    lc = jload(F["al_cal"])
    assert round(lc["thresholds"]["c21"], 6) == CTRL_C21[("AL", "secolare", "d1")]
    rl = jload(F["al_frz"])["design"]["ref"]
    assert abs(AL.tau_of(0.10, 0.20, rl) - tau_formula(0.10, 0.20, rl["Tref"], rl["q1"], rl["q3"])) < 1e-12
    assert abs(float(AL.delta_of(0.25, 3.0, rl)) - delta_formula(0.25, 3.0, rl["Tref"], rl["q1"], rl["q3"])) < 1e-12
    rb = dict(T_med=2.06, q1=0.0016, q3=0.0063)                        # B1 runner functions against the formula
    tb = B.E.tau_for(0.20, B.a1_for(0.10, rb), rb)
    assert abs(tb - tau_formula(0.10, 0.20, rb["T_med"], rb["q1"], rb["q3"])) < 1e-9 * tb
    assert abs(B.E.delta_of(B.a1_for(0.05, rb), 700.0, rb) - delta_formula(0.05, 700.0, rb["T_med"], rb["q1"], rb["q3"])) < 1e-12
    rep["conversions_and_controls"] = "ok"
    # 5. first replicate of every original file: seed formula of the original code
    for p, fn in ((F["p10b_rep"], lambda x: P10B.seed_of(x["t"], x["k"], x["r"]) if x["kind"] == "fixed" else x["seed"]),
                  (F["atv_rep"], lambda x: V.seed_of(ATV_PI[x["proxy"]], x["t"], x["k"], x["r"])),
                  (F["al_rep"], lambda x: AL.seed_of(x["kind"], x["a"], x["b"], x["k"], x["r"])),
                  (F["b1_rep"], lambda x: x["seed"])):
        with open(p) as fh:
            x = json.loads(fh.readline())
        assert fn(x) == x["seed"], p
    rep["first_rows_seeds"] = "ok"
    # 6. write guard (hook called directly: nothing is opened)
    for args, refused in (((os.path.join(_REPO, "results", "x"), "w", 0), True), ((os.path.join(_REPO, "results", "x"), "r", 0), False),
                          (("/tmp/x", "w", 0), False), ((os.path.join(_REPO, "scripts", "y"), None, os.O_WRONLY | os.O_CREAT), True)):
        try:
            _guard("open", args)
            assert not refused, args
        except PermissionError:
            assert refused, args
    _WRITE_OK.append(os.path.join(_REPO, "results", "EQ8_P11A"))
    _guard("open", (os.path.join(_REPO, "results", "EQ8_P11A", "x"), "w", 0))
    _WRITE_OK.pop()
    rep["write_guard"] = "ok"
    rep["seconds"] = time.time() - t0
    print(dumps(rep))
    print("selftest OK")


def main():
    if not SCRIPT.exists():
        raise SystemExit("run from the BL repository root")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["selftest", "dry", "freeze", "run"])
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int, default=0, help="dry: first N lines of every replicate file (0 = all)")
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "dry":
        if not a.out:
            raise SystemExit("dry needs --out DIR (outside the repository)")
        if a.limit < 0:
            raise SystemExit("--limit must be >= 0")
        dry(a.out, a.limit)
    elif a.cmd == "freeze":
        freeze(a.approval)
    else:
        if a.out or a.limit:
            raise SystemExit("the real run takes no --out or --limit")
        run()


if __name__ == "__main__":
    main()
