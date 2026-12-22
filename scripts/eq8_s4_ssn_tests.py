#!/usr/bin/env python3
"""Equation (8), step S4: tests 2 (phases, eq. 20), 3 (Joy residuals, eq. 21), 4 (hemispheric asymmetry, eq. 22) and
predictions 2, 3, 4 of the note with the note's activity proxy T = +-sqrt(SSN) (monthly hemispheric SILSO, step S1) on the
HMI responses. Post hoc. SSN: declared exception (Gianluca, 21 Dec), only in the note's definition of T.

Rules: docs/PROTOCOL_EQ8_S4_SSN_TESTS.md (frozen copy of the reviewed draft). Imported UNCHANGED: scripts/eq8_s2_ssn_forms.py
(cells, predictors, generator; through it eq8_b1_mwo.py, the runner eq8_hmi_r1.py, eq8_s1_ssn_monthly.py),
scripts/eq8_h8_per_bmr_contribution.py (prediction 3 sample, model and bootstrap), scripts/eq8_hmi_r1_observed.py
(read_response, JOY_MIN). Nothing is written in results/EQ8_SSN/S1_MONTHLY, S2_FORMS or results/EQ8_HMI.

  selftest | dry --out DIR [--limit N] [--procs P] | freeze --approval TEXT | run [--procs P]
"""

import os
import sys

if any(a in sys.argv[1:2] for a in ("dry", "run")):   # one BLAS thread per worker (before numpy)
    os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

import argparse
import copy
import hashlib
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_s2_ssn_forms as S2  # noqa: E402
import eq8_h8_per_bmr_contribution as H8  # noqa: E402
import eq8_hmi_r1_observed as OBS  # noqa: E402

B1, E, S1 = S2.B1, S2.E, S2.S1
PROTOCOL = Path("docs/PROTOCOL_EQ8_S4_SSN_TESTS.md")
DRAFT = Path("docs/PROTOCOL_EQ8_S4_SSN_TESTS_DRAFT.md")
OUT = Path("results/EQ8_SSN/S4_TESTS")
RECEIPT = "FREEZE_S4.json"
REPLICATES = "REPLICATES_S4.jsonl"
S1_SERIES = S1.OUT / "S1_SERIES.csv"
S1_PHASES = S1.OUT / "S1_PHASES.csv"
S1_RUN = S1.OUT / "RUN_RECEIPT_S1.json"
GENERATOR = S2.GENERATOR

SEED_CELLS = 44_800_000
SEED_T3_SHIFT, SEED_T3_MODEL = 44_820_000, 44_821_000
SEED_P3_SHIFT, SEED_P3_MODEL, SEED_P3_INJ = 44_830_000, 44_831_000, 44_840_000
SEED_P3_BOOT_SHIFT, SEED_P3_BOOT_MODEL, SEED_P3_BOOT_INJ = 44_850_000, 44_851_000, 44_860_000
SEED_NS = 44_880_000
SEED_OBS_CELLS, SEED_OBS_T3, SEED_OBS_P3 = 44_890_000, 44_891_000, 44_892_000
DRY_OFFSET = 90_700_000 - 44_800_000          # dry run: every seed shifted into 90_7xx_xxx (outside the registry)

N_REP, N_SHIFT = 200, 200
N_BOOT_OBS, N_BOOT_SIM = 2000, 999
BLOCK_M = 12                                  # months, cell bootstrap
MIN_PHASE_CELLS = 3
SHIFT_MIN = 36                                # months, circular shift of the predictor calendar
INJ_DELTA = 0.20
FP_MAX, POWER_MIN, ND_MAX = 0.10, 0.80, 0.10
P3_FLIP_BLOCK = 13                            # CR, sign-flip blocks of the prediction-3 model null
PHASES = ("minimo", "salita", "massimo", "declino")
SCEN = ([("central", t) for t in B1.NULLS] + [("blocks", {"kind": "M0"}), ("blocks", {"kind": "M1"})]
        + [("central", {"kind": "M2", "delta": d}) for d in (0.10, 0.20, 0.30)])
N_NULL = 7                                    # scenarios 0-6 are nulls, 7-9 the M2 alternatives
S = S2.S


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    w = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(c - w), float(c + w)]


def verdict(ci, side):
    """side 'neg': prediction < 0; 'pos': > 0; 'half': > 0.5."""
    if ci is None or ci[0] is None or not np.isfinite(ci[0]):
        return "n.d."
    ref = 0.5 if side == "half" else 0.0
    lo, hi = ci
    if side == "neg":
        return "coerente" if hi < ref else "opposto" if lo > ref else "indeciso"
    return "coerente" if lo > ref else "opposto" if hi < ref else "indeciso"


# ----------------------------------------------------------------------------- predictors and phases

def check_s1():
    fixed = json.loads(S1_RUN.read_text())["products"]
    for p in (S1_SERIES, S1_PHASES):
        if fixed[p.name] != sha(p):
            raise SystemExit(f"S4 refused: {p} differs from the S1 run receipt")


def monthly_table(raw):
    """Per hemisphere: A = SG7(sqrt SSN_h), Adot per day (S2 columns), time sign s(m) of S1, on S1.GRID_M."""
    cols = S2.monthly_columns(raw)
    sgn = pd.Series(S2.time_sign(S1.GRID_M), index=S1.GRID_M)
    return {h: pd.DataFrame(dict(A=cols[h].A, Adot=cols[h].Adot, s=sgn)) for h in "NS"}


def shift_table(tab, k):
    """Circular shift of the whole monthly predictor rows by k months on the stretch where A and Adot are defined for both
    hemispheres (row of month m -> row of month m + k)."""
    ok = np.ones(len(S1.GRID_M), bool)
    for h in "NS":
        ok &= tab[h].A.notna().to_numpy() & tab[h].Adot.notna().to_numpy()
    idx = np.flatnonzero(ok)
    if not (np.diff(idx) == 1).all():
        raise SystemExit("S4: the defined predictor stretch is not contiguous")
    out = {}
    for h in "NS":
        t = tab[h].copy()
        vals = t.iloc[idx][["A", "Adot", "s"]].to_numpy()
        t.iloc[idx, [t.columns.get_loc(c) for c in ("A", "Adot", "s")]] = np.roll(vals, -k, axis=0)
        out[h] = t
    return out, len(idx)


def phases():
    """(hemisphere, month index) -> (S1 calendar cycle, phase)."""
    s = pd.read_csv(S1_SERIES, usecols=["channel", "month", "cycle", "phase"])
    s = s[s.channel.isin(["N", "S"])]
    y, m = s.month.str[:4].astype(int), s.month.str[5:7].astype(int)
    s["mi"] = 12 * y + m - 1
    return {(h, int(mi)): (int(c), p) for h, mi, c, p in zip(s.channel, s.mi, s.cycle, s.phase)}


# ----------------------------------------------------------------------------- cells: tests 2, 4 and prediction 2

class Cells:
    """MONTH_N and MONTH_S cells of S2 with predictors, phases and the month bootstrap index."""

    def __init__(self, tab):
        ph = phases()
        self.lv = {h: S["lv"][f"MONTH_{h}"] for h in "NS"}
        self.m0 = min(int(self.lv[h].month.min()) for h in "NS")
        self.m1 = max(int(self.lv[h].month.max()) for h in "NS")
        self.span = self.m1 - self.m0 + 1
        self.info = {}
        for h in "NS":
            lv = self.lv[h]
            mon = lv.month.astype(int)
            A = tab[h].A.reindex(mon).to_numpy()
            Ad = tab[h].Adot.reindex(mon).to_numpy()
            if not (np.isfinite(A).all() and np.isfinite(Ad).all()):
                raise SystemExit(f"S4: missing predictors in MONTH_{h}")
            cp = [ph[(h, int(m))] for m in mon]
            cyc = np.array([c for c, _ in cp])
            phase = np.array([PHASES.index(p) for _, p in cp])
            units = sorted(set(cyc))
            unit = np.array([units.index(c) for c in cyc])
            # p*(u): valid phase (>= 3 cells) with the highest median |Adot| of its cells; tie -> earlier phase
            pstar = {}
            for u in range(len(units)):
                best = None
                for p in range(4):
                    sel = (unit == u) & (phase == p)
                    if sel.sum() >= MIN_PHASE_CELLS:
                        med = float(np.median(np.abs(Ad[sel])))
                        if best is None or med > best[1]:
                            best = (p, med)
                pstar[u] = None if best is None else best[0]
            self.info[h] = dict(month=mon, A=A, Ad=Ad, absAd=np.abs(Ad), cycle=cyc, phase=phase, unit=unit,
                                units=units, pstar=pstar, pos=np.flatnonzero(mon - self.m0 >= 0))
            self.info[h]["by_month"] = [np.flatnonzero(mon == self.m0 + i) for i in range(self.span)]
        # paired months (one cell N and one cell S)
        mN = pd.Series(np.arange(len(self.info["N"]["month"])), index=self.info["N"]["month"])
        mS = pd.Series(np.arange(len(self.info["S"]["month"])), index=self.info["S"]["month"])
        common = mN.index.intersection(mS.index)
        self.pair_month = np.array(common, int)
        self.pair_N, self.pair_S = mN.loc[common].to_numpy(), mS.loc[common].to_numpy()

    def boot_months(self, rng, n):
        """Moving blocks of BLOCK_M consecutive calendar months (gaps included), truncated to the span."""
        nb = int(np.ceil(self.span / BLOCK_M))
        starts = rng.integers(0, self.span - BLOCK_M + 1, size=(n, nb))
        mon = (starts[:, :, None] + np.arange(BLOCK_M)[None, None, :]).reshape(n, -1)[:, :self.span]
        return mon

    def idx_of(self, h, months):
        bm = self.info[h]["by_month"]
        parts = [bm[i] for i in months]
        return np.concatenate(parts) if parts else np.zeros(0, int)

    # statistics on a (multi)set of cells idx
    def P2(self, h, eps, idx, how="min"):
        I = self.info[h]
        u, p, e = I["unit"][idx], I["phase"][idx], eps[idx]
        key = u * 4 + p
        nu = len(I["units"])
        cnt = np.bincount(key, minlength=4 * nu).reshape(nu, 4)
        sm = np.bincount(key, weights=e, minlength=4 * nu).reshape(nu, 4)
        vals = []
        for uu in range(nu):
            ps = I["pstar"][uu]
            if ps is None or cnt[uu, ps] < MIN_PHASE_CELLS:
                continue
            others = [q for q in range(4) if q != ps and cnt[uu, q] >= MIN_PHASE_CELLS]
            if not others:
                continue
            ref = [sm[uu, q] / cnt[uu, q] for q in others]
            vals.append(sm[uu, ps] / cnt[uu, ps] - (np.min(ref) if how == "min" else np.mean(ref)))
        return float(np.mean(vals)) if vals else np.nan

    def D2(self, h, eps, idx, kind):
        I = self.info[h]
        Ad = I["Ad"][idx]
        sel = Ad > 0 if kind == "plus" else Ad < 0 if kind == "minus" else np.ones(len(idx), bool)
        if sel.sum() < 2:
            return np.nan
        A, r, e = I["A"][idx][sel], np.abs(Ad[sel]), eps[idx][sel]
        q = np.quantile(A, [0.25, 0.5, 0.75])
        b = (A > q[0]).astype(int) + (A > q[1]) + (A > q[2])
        diffs = []
        for k in range(4):
            m = b == k
            if m.sum() < 2:
                continue
            med = np.median(r[m])
            hi = m & (r > med)
            lo = m & (r <= med)
            if hi.any() and lo.any():
                diffs.append(e[hi].mean() - e[lo].mean())
        return float(np.mean(diffs)) if diffs else np.nan

    def F4_months(self, epsN, epsS):
        """Per paired month: +1 concordant, -1 discordant, 0 tie."""
        rN, rS = self.info["N"]["absAd"][self.pair_N], self.info["S"]["absAd"][self.pair_S]
        eN, eS = epsN[self.pair_N], epsS[self.pair_S]
        conc = ((rN > rS) & (eN < eS)) | ((rN < rS) & (eN > eS))
        disc = ((rN > rS) & (eN > eS)) | ((rN < rS) & (eN < eS))
        return conc.astype(int) - disc.astype(int)

    def all_stats(self, eps, idx=None, months=None):
        out = {}
        for h in "NS":
            ii = np.arange(len(eps[h])) if idx is None else idx[h]
            out[f"P2min_{h}"] = self.P2(h, eps[h], ii, "min")
            out[f"P2mean_{h}"] = self.P2(h, eps[h], ii, "mean")
            for kind in ("plus", "minus", "abs"):
                out[f"D2_{kind}_{h}"] = self.D2(h, eps[h], ii, kind)
        c = self.F4_months(eps["N"], eps["S"])
        if months is None:
            sel = c
        else:
            pos = pd.Series(np.arange(len(self.pair_month)), index=self.pair_month - self.m0)
            take = [pos[m] for m in months if m in pos.index]
            sel = c[np.array(take, int)] if take else np.zeros(0, int)
        nc, nd = int((sel == 1).sum()), int((sel == -1).sum())
        out["F4"] = nc / (nc + nd) if nc + nd else np.nan
        out["F4_counts"] = [nc, nd]
        return out

    def intervals(self, eps, rng, n_boot):
        draws = {k: [] for k in self.keys()}
        deg = {k: 0 for k in self.keys()}
        for months in self.boot_months(rng, n_boot):
            idx = {h: self.idx_of(h, months) for h in "NS"}
            st = self.all_stats(eps, idx, months)
            for k in draws:
                v = st[k]
                if np.isfinite(v):
                    draws[k].append(v)
                else:
                    deg[k] += 1
        ci = {k: ([float(x) for x in np.percentile(v, [2.5, 97.5])] if v else [None, None]) for k, v in draws.items()}
        return ci, deg

    @staticmethod
    def keys():
        return [f"{s}_{h}" for s in ("P2min", "P2mean", "D2_plus", "D2_minus", "D2_abs") for h in "NS"] + ["F4"]


def side_of(key):
    return "half" if key.startswith("F4") else "pos" if key.startswith("G3") else "neg"


def cell_eval(cells, y, rng, n_boot):
    eps = {h: cells.lv[h].aggregate(y) for h in "NS"}
    est = cells.all_stats(eps)
    ci, deg = cells.intervals(eps, rng, n_boot)
    return {k: dict(est=est[k], ci=ci[k], degenerate=deg[k],
                    verdict=verdict(ci[k], side_of(k)) if np.isfinite(est[k]) else "n.d.") for k in cells.keys()} | \
        dict(F4_counts=est["F4_counts"])


# ----------------------------------------------------------------------------- test 3 (Joy residuals) with SSN predictors

class Test3:
    """note_test3 of B (amendment B) on the S2 R1 level with the monthly SSN predictors; blocks = S2.train_masks (calendar
    years, 3-CR guard on the CR spans, families separated). Primary T = signed T_s = s(m) A (eq. 15); sensitivity: A."""

    def __init__(self, resp, tab):
        self.lv = S["lv"]["R1"]
        self.resp = resp
        lv = self.lv
        self.masks = S["masks"]["R1"]
        self.groups = (pd.Series(lv.cycle.astype(str)) + lv.hemisphere).to_numpy()
        self.set_alpha(resp["alpha"])
        self.set_predictors(tab)

    def joy_residuals(self, alpha, ref_mask):
        res = np.full(len(alpha), np.nan)
        slope_of = np.full(len(alpha), np.nan)
        for g in np.unique(self.groups):
            gi = self.groups == g
            ref = ref_mask & gi & (self.resp["hale"] == 1)
            x = self.resp["xjoy"][ref]
            if len(x) >= OBS.JOY_MIN and np.dot(x, x) > 0:
                slope = np.dot(x, alpha[ref]) / np.dot(x, x)
                res[gi] = alpha[gi] - slope * self.resp["xjoy"][gi]
                slope_of[gi] = slope
        return res, slope_of

    def set_alpha(self, alpha):
        self.parts = []
        for b, (test, train) in sorted(self.masks.items()):
            res, _ = self.joy_residuals(alpha, train)
            self.parts.append((b, test, train, res))

    def set_predictors(self, tab):
        lv = self.lv
        T, chi, sg = (np.full(len(lv.month), np.nan) for _ in range(3))
        for h in "NS":
            m = lv.hemisphere == h
            t = tab[h].reindex(lv.month[m])
            T[m] = t.A.to_numpy()
            chi[m] = (t.s * t.Adot).to_numpy()
            sg[m] = t.s.to_numpy()
        if not (np.isfinite(T).all() and np.isfinite(chi).all()):
            raise SystemExit("S4: missing predictors at the R1 level")
        self.Tabs, self.chi = T / E.T_SCALE, chi / E.RATE_SCALE
        self.Ts = sg * self.Tabs

    def designs(self, signed):
        lv, T = self.lv, (self.Ts if signed else self.Tabs)
        return {"T": np.column_stack([lv.C, T]), "chi": np.column_stack([lv.C, self.chi]),
                "T_chi": np.column_stack([lv.C, T, self.chi])}

    def block_sse(self, signed):
        lv = self.lv
        X = self.designs(signed)
        rows = []
        for b, test, train, res in self.parts:
            ev, fit = test & np.isfinite(res), train & np.isfinite(res)
            if not ev.any() or fit.sum() < lv.C.shape[1] + 3:
                continue
            r = {}
            for k, Xk in X.items():
                beta = E.sse_for(np.ones(len(res)), np.nan_to_num(res), lv, fit, Xk)[1]
                r[k] = float(np.sum(lv.w[ev] * (res[ev] - Xk[ev] @ beta) ** 2))
            rows.append((b, int(ev.sum()), r["T"], r["chi"], r["T_chi"]))
        return np.array(rows, float)

    @staticmethod
    def stats(tab):
        sT, sc, sTc = tab[:, 2].sum(), tab[:, 3].sum(), tab[:, 4].sum()
        return dict(G3=1 - sc / sT, G3p=1 - sTc / sT)

    def evaluate(self, rng, n_boot):
        out = {}
        for signed, suf in ((True, ""), (False, "_abs")):
            tab = self.block_sse(signed)
            if len(tab) == 0:
                for k in ("G3", "G3p"):
                    out[k + suf] = dict(est=None, ci=[None, None], verdict="n.d.")
                continue
            est = self.stats(tab)
            draws, deg = {"G3": [], "G3p": []}, 0
            for _ in range(n_boot):
                tb = tab[rng.integers(0, len(tab), len(tab))]
                if not tb[:, 2].sum() > 0:
                    deg += 1                                     # degenerate replicate: discarded and counted
                    continue
                st = self.stats(tb)
                for k in draws:
                    draws[k].append(st[k])
            out["n_blocks" + suf], out["n_scored" + suf] = int(len(tab)), int(tab[:, 1].sum())
            out["boot_degenerate" + suf] = int(deg)
            for k in draws:
                ok = np.isfinite(est[k]) and len(draws[k]) > 0
                ci = [float(x) for x in np.percentile(draws[k], [2.5, 97.5])] if draws[k] else [None, None]
                out[k + suf] = dict(est=float(est[k]), ci=ci, verdict=verdict(ci, "pos") if ok else "n.d.")
        return out

    def model_null(self, rng):
        """alpha* = slope sin|lambda| + mu + v_year eta: Joy law and composition + T_s on the full sample, no chi."""
        lv = self.lv
        alpha = self.resp["alpha"]
        res, slope = self.joy_residuals(alpha, np.ones(len(alpha), bool))
        ok = np.isfinite(res)
        X = np.column_stack([lv.C, self.Ts])
        beta = E.sse_for(np.ones(len(res)), np.nan_to_num(res), lv, ok, X)[1]
        mu = X @ beta
        eta = np.where(ok, res - mu, 0.0)
        blocks = np.unique(lv.block)
        v = dict(zip(blocks, rng.choice([-1.0, 1.0], size=len(blocks))))
        flip = np.array([v[b] for b in lv.block])
        return np.where(ok, np.nan_to_num(slope) * self.resp["xjoy"] + mu + flip * eta, alpha)


# ----------------------------------------------------------------------------- prediction 3 (H8 with SSN activity)

def act_cr(tab, crs):
    """H8 activity per hemisphere indexed by CR: T = A and rate_signed = Adot interpolated at the HMI CR centre."""
    t = np.array([S1.dec_year(S1.cr_centre(int(k), "hmi")) for k in crs])
    return {h: pd.DataFrame(dict(T=S2.interp_months(tab[h].A, t), rate_signed=S2.interp_months(tab[h].Adot, t)),
                            index=crs) for h in "NS"}


def p3_verdict(res):
    vg, vd = verdict(res["gamma_g_ci"], "neg"), verdict(res["gamma_d_ci"], "neg")
    if "n.d." in (vg, vd) or not (np.isfinite(res["gamma_g"]) and np.isfinite(res["gamma_d"])):
        return "n.d."                                            # an undefined interval or estimate: no verdict
    neg = [v == "coerente" for v in (vg, vd)]
    pos = [v == "opposto" for v in (vg, vd)]
    if any(neg) and not any(pos):
        return "coerente"
    if any(pos) and not any(neg):
        return "opposto"
    return "indeciso"


def p3_model(r):
    """H8 model without the |Tdot| terms (cycle x hemisphere intercepts, T, T^2) fitted on the observed y: mu, eta."""
    X, names = H8.design(r)
    keep = [i for i, n in enumerate(names) if not n.startswith("gamma_")]
    X0 = X[:, keep]
    y = r.y.to_numpy()
    beta, *_ = np.linalg.lstsq(X0, y, rcond=None)
    mu = X0 @ beta
    return mu, y - mu


def p3_flip(r, rng):
    blk = (r.cr.to_numpy() - int(r.cr.min())) // P3_FLIP_BLOCK
    v = rng.choice([-1.0, 1.0], size=int(blk.max()) + 1)
    return v[blk]


def injection_drop(r, mu, delta=INJ_DELTA):
    """delta z mu_bar_phase, z = clip((|Tdot| - q25) / (q75 - q25), 0, 1) with the quartiles of |Tdot| of the HARP's phase
    and mu_bar_phase the mean expected contribution of the phase (None if not positive)."""
    drop = np.zeros(len(r))
    rate = np.abs(r.Tdot.to_numpy())
    mbar = {}
    for name, sel in (("g", r.Tdot.to_numpy() > 0), ("d", r.Tdot.to_numpy() < 0)):
        q25, q75 = np.percentile(rate[sel], [25, 75])
        z = np.clip((rate[sel] - q25) / (q75 - q25), 0, 1)
        mbar[name] = float(mu[sel].mean())
        if mbar[name] <= 0:
            return None, mbar
        drop[sel] = delta * z * mbar[name]
    return drop, mbar


def p3_eval(r, seed, n_boot, y=None):
    res = H8.analyse(r, seed, n_boot=n_boot, y=y)
    keep = ("n", "n_growth", "n_decline", "gamma_g", "gamma_g_ci", "gamma_d", "gamma_d_ci", "effect_iqr_g",
            "effect_iqr_g_ci", "effect_iqr_d", "effect_iqr_d_ci", "n_boot_missing_group", "n_boot_rank_deficient",
            "reading_phases")
    out = {k: res[k] for k in keep}
    out["verdict"] = p3_verdict(res)
    return out


# ----------------------------------------------------------------------------- setup and tasks

def setup(dry=False):
    check_s1()
    S2.setup()
    tab = monthly_table(S["raw"])
    S["tab"] = tab
    S["cells"] = Cells(tab)
    if dry:
        y = S2.synthetic_response(S, seed=90_700_999)
        S["gen"] = B1.generator(y, S)
        rng = np.random.default_rng(90_700_998)
        xj = np.sin(np.radians(np.abs(S["regions"].lat_mean_deg.to_numpy())))
        resp = dict(alpha=30 * xj + 8 * rng.standard_normal(len(xj)), xjoy=xj,
                    hale=np.where(rng.random(len(xj)) < 0.9, 1, -1))
        S["y_obs"] = y
        S["p3_synthetic"] = H8.synthetic_y()
    else:
        g = np.load(GENERATOR)
        S["gen"] = dict(y_obs=g["y_obs"], u_i=g["u_i"], eps=g["eps"])
        resp = OBS.read_response(S["regions"])
        S["y_obs"] = None                           # observed response read only after calibration and power
        S["p3_synthetic"] = None
    S["t3"] = Test3(resp, tab)
    r = H8.regions(synthetic=S["p3_synthetic"], act=act_cr(tab, np.arange(2090, 2320)))
    S["p3_regions_base"] = r
    S["p3_mu"], S["p3_eta"] = p3_model(r)
    S["p3_drop"], S["p3_mbar"] = injection_drop(r, S["p3_mu"])
    S["dry"] = dry
    return S


def _init(dry):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    setup(dry)


def seed_of(s):
    return s + (DRY_OFFSET if S.get("dry") else 0)


def tasks():
    for j in range(len(SCEN)):
        for r in range(N_REP):
            yield dict(kind="cells", j=j, r=r, seed=SEED_CELLS + 1000 * j + r)
    for r in range(N_SHIFT):
        yield dict(kind="t3shift", j=0, r=r, seed=SEED_T3_SHIFT + r)
        yield dict(kind="t3model", j=0, r=r, seed=SEED_T3_MODEL + r)
        yield dict(kind="p3shift", j=0, r=r, seed=SEED_P3_SHIFT + r)
        yield dict(kind="p3model", j=0, r=r, seed=SEED_P3_MODEL + r)
        yield dict(kind="p3inj", j=0, r=r, seed=SEED_P3_INJ + r)


def draw_shift(rng, L):
    """k uniform in [SHIFT_MIN, L - SHIFT_MIN] on the defined stretch of length L."""
    return int(rng.integers(SHIFT_MIN, L - SHIFT_MIN + 1))


def one(t):
    seed = seed_of(t["seed"])
    rng = np.random.default_rng(seed)
    out = dict(kind=t["kind"], j=t["j"], r=t["r"], seed=t["seed"], seed_used=seed)
    if t["kind"] == "cells":
        variant, truth = SCEN[t["j"]]
        var = {"boot": "blocks"} if variant == "blocks" else {}
        y = B1.mean_for(truth, S["gen"], S) + B1.noise(rng, S["gen"], S, B1.CENTRAL, var)
        out["stats"] = cell_eval(S["cells"], y, rng, N_BOOT_SIM)
    elif t["kind"] == "t3shift":
        L = stretch_len(S["tab"])
        k = draw_shift(rng, L)
        tab, _ = shift_table(S["tab"], k)
        out["shift_months"], out["stretch"] = k, L
        S["t3"].set_predictors(tab)
        out["stats"] = S["t3"].evaluate(rng, N_BOOT_SIM)
        S["t3"].set_predictors(S["tab"])
    elif t["kind"] == "t3model":
        S["t3"].set_alpha(S["t3"].model_null(rng))
        out["stats"] = S["t3"].evaluate(rng, N_BOOT_SIM)
        S["t3"].set_alpha(S["t3"].resp["alpha"])
    elif t["kind"] == "p3shift":
        L = stretch_len(S["tab"])
        k = draw_shift(rng, L)
        tab, _ = shift_table(S["tab"], k)
        r = H8.regions(synthetic=S["p3_synthetic"], act=act_cr(tab, np.arange(2090, 2320)))
        out["shift_months"], out["stretch"], out["n"] = k, L, len(r)
        out["boot_seed_used"] = seed_of(SEED_P3_BOOT_SHIFT + t["r"])
        out["stats"] = p3_eval(r, out["boot_seed_used"], N_BOOT_SIM)
    else:
        r = S["p3_regions_base"]
        y = S["p3_mu"] + p3_flip(r, rng) * S["p3_eta"]
        if t["kind"] == "p3model":
            out["boot_seed_used"] = seed_of(SEED_P3_BOOT_MODEL + t["r"])
            out["stats"] = p3_eval(r, out["boot_seed_used"], N_BOOT_SIM, y=y)
        elif S["p3_drop"] is None:
            out["stats"] = dict(verdict="n.d.", note="media attesa non positiva in una fase: potenza non definita")
        else:
            out["boot_seed_used"] = seed_of(SEED_P3_BOOT_INJ + t["r"])
            out["stats"] = p3_eval(r, out["boot_seed_used"], N_BOOT_SIM, y=y - S["p3_drop"])
    return out


def stretch_len(tab):
    return shift_table(tab, 0)[1]


def simulate(out, procs, dry, limit=None):
    out.mkdir(parents=True, exist_ok=True)
    rep = out / REPLICATES
    done = {json.loads(l)["seed"] for l in rep.read_text().splitlines()} if rep.is_file() else set()
    todo = [t for t in tasks() if t["seed"] not in done and (limit is None or t["r"] < limit)]
    todo.sort(key=lambda t: t["kind"] != "cells")
    t0 = time.time()
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    with Pool(procs, initializer=_init, initargs=(dry,)) as pool, rep.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(one, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"{i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"simulations finished in {time.time() - t0:.0f} s", flush=True)


# ----------------------------------------------------------------------------- calibration, power, outcome

def frac(vs, what):
    n = len(vs)
    k = sum(v == what for v in vs)
    return dict(k=int(k), n=int(n), frac=(k / n if n else None), wilson=wilson(k, n))


def fp_ok(vs):
    """Wilson upper of 'coerente' <= FP_MAX and at most ND_MAX of undefined replicates."""
    f = frac(vs, "coerente")
    nd = sum(v == "n.d." for v in vs)
    return bool(f["n"] > 0 and f["wilson"][1] <= FP_MAX and nd <= ND_MAX * f["n"]), f, int(nd)


def calibration_power(out, ns):
    rows = [json.loads(l) for l in (out / REPLICATES).read_text().splitlines()]
    res = {}
    cells = [x for x in rows if x["kind"] == "cells"]
    for key in Cells.keys():
        nulls, alts, ok_all = {}, {}, True
        for j, (variant, truth) in enumerate(SCEN):
            vs = [x["stats"][key]["verdict"] for x in cells if x["j"] == j]
            ok, f, nd = fp_ok(vs)
            name = f"{variant}:{json.dumps(truth, sort_keys=True)}"
            d = dict(coerente=f, opposto=frac(vs, "opposto"), undefined=nd)
            if j < N_NULL:
                nulls[name] = d
                ok_all &= ok
            else:
                alts[name] = d
        p20 = alts[f"central:{json.dumps({'kind': 'M2', 'delta': 0.2}, sort_keys=True)}"]
        ok_all &= p20["undefined"] <= ND_MAX * max(p20["coerente"]["n"], 1)
        entry = dict(nulls=nulls, alternatives=alts, calibrated=bool(ok_all), power_delta20=p20["coerente"],
                     power_sufficient=bool(p20["coerente"]["n"] > 0 and p20["coerente"]["wilson"][0] >= POWER_MIN))
        if key == "F4":
            entry["ns_dependence_reproduced"] = ns["reproduced"]
            entry["calibrated"] = bool(entry["calibrated"] and ns["reproduced"])
        res[key] = entry
    for key in ("G3", "G3p", "G3_abs", "G3p_abs"):
        part = {}
        ok_all = True
        for kind in ("t3model", "t3shift"):
            vs = [x["stats"][key]["verdict"] for x in rows if x["kind"] == kind]
            ok, f, nd = fp_ok(vs)
            part[kind] = dict(coerente=f, opposto=frac(vs, "opposto"), undefined=nd)
            ok_all &= ok
        res[key] = dict(nulls=part, calibrated=bool(ok_all), power_delta20=None, power_sufficient=None)
    part, ok_all = {}, True
    for kind in ("p3model", "p3shift"):
        vs = [x["stats"]["verdict"] for x in rows if x["kind"] == kind]
        ok, f, nd = fp_ok(vs)
        part[kind] = dict(coerente=f, opposto=frac(vs, "opposto"), undefined=nd)
        ok_all &= ok
    vi = [x["stats"]["verdict"] for x in rows if x["kind"] == "p3inj"]
    p = frac(vi, "coerente")
    p["undefined"] = int(sum(v == "n.d." for v in vi))
    defined = S.get("p3_drop") is not None and p["undefined"] <= ND_MAX * max(p["n"], 1)
    res["P3"] = dict(nulls=part, calibrated=bool(ok_all), injection_mean_by_phase=S.get("p3_mbar"),
                     power_injection20=p if defined else None,
                     power_sufficient=(bool(p["n"] > 0 and p["wilson"][0] >= POWER_MIN) if defined else None))
    return res


def ns_check():
    """N-S dependence: Pearson correlation of the cell noise of MONTH_N and MONTH_S at paired months in 200 draws of the
    blocks variant (noise only) against the same correlation of the generator's observed M1 residuals (u_i + eps,
    aggregated in the cells); fraction of paired cells whose resampled cell part is the zero fill of B1.noise."""
    cells = S["cells"]
    gen = S["gen"]
    lv = S["lv"]["R1"]

    def corr(e):
        a, b = cells.lv["N"].aggregate(e)[cells.pair_N], cells.lv["S"].aggregate(e)[cells.pair_S]
        return float(np.corrcoef(a, b)[0, 1]), float(np.std(a)), float(np.std(b))

    c_obs, sdN_obs, sdS_obs = corr(gen["u_i"] + gen["eps"])
    amp, band = B1.NODES[B1.CENTRAL]
    crs = np.arange(lv.cr.min(), lv.cr.max() + 1)
    cell = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "u": gen["u_i"]}).drop_duplicates(["cr", "h"])
    table = cell.pivot(index="cr", columns="h", values="u").reindex(crs).to_numpy()
    col = {h: list(cell.pivot(index="cr", columns="h", values="u").columns).index(h) for h in "NS"}
    pos = {m: i for i, m in enumerate(crs)}
    draws, ratios, zero = [], [], []
    for r in range(N_REP):
        rng = np.random.default_rng(seed_of(SEED_NS + r))
        rng_copy = copy.deepcopy(rng)                 # the same first draws as B1.noise (block starts)
        e = B1.noise(rng, gen, S, B1.CENTRAL, {"boot": "blocks"})
        starts = rng_copy.integers(0, len(crs) - band + 1, size=len(crs) // band + 2)
        src = np.concatenate([np.arange(st, st + band) for st in starts])[:len(crs)]
        new = table[src]
        zN = np.isnan(new[[pos[m] for m in cells.pair_month], col["N"]])
        zS = np.isnan(new[[pos[m] for m in cells.pair_month], col["S"]])
        zero.append(float(np.mean(np.r_[zN, zS])))
        c, sN, sS = corr(e)
        draws.append(c)
        ratios.append([sN / sdN_obs, sS / sdS_obs])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return dict(observed_corr=c_obs, draws_2_5_97_5=[float(lo), float(hi)], draws_median=float(np.median(draws)),
                reproduced=bool(lo <= c_obs <= hi), sd_ratio_median=[float(x) for x in np.median(ratios, axis=0)],
                zero_fill_fraction_paired_cells=dict(mean=float(np.mean(zero)), max=float(np.max(zero))),
                n_paired_months=int(len(cells.pair_N)))


def outcome(cal, obs_verdict):
    if not cal["calibrated"]:
        return "non calibrato"
    if obs_verdict == "indeciso" and cal.get("power_sufficient") is False:
        return "indeciso: non decidibile per potenza"
    if obs_verdict == "indeciso" and cal.get("power_sufficient") is None:
        return "indeciso (potenza non stimata)"
    return {"coerente": "coerente con la previsione",
            "opposto": "opposto alla previsione (descrittivo)"}.get(obs_verdict, obs_verdict)


def phase_table(cells, eps):
    s1 = pd.read_csv(S1_PHASES).drop_duplicates(["channel", "cycle", "phase"]).set_index(["channel", "cycle", "phase"])
    rows = []
    for h in "NS":
        I = cells.info[h]
        for u, c in enumerate(I["units"]):
            for p in range(4):
                sel = (I["unit"] == u) & (I["phase"] == p)
                key = (h, c, PHASES[p])
                rows.append(dict(hemisphere=h, cycle=c, phase=PHASES[p], n_cells=int(sel.sum()),
                                 valid=bool(sel.sum() >= MIN_PHASE_CELLS), is_pstar=I["pstar"][u] == p,
                                 eps_mean=float(eps[h][sel].mean()) if sel.any() else None,
                                 median_A_cells=float(np.median(I["A"][sel])) if sel.any() else None,
                                 median_absTdot_cells_per_yr=float(np.median(I["absAd"][sel]) * 365.25) if sel.any() else None,
                                 s1_median_abs_T=float(s1.loc[key, "median_abs_T"]) if key in s1.index else None,
                                 s1_median_abs_Tdot_per_yr=float(s1.loc[key, "median_abs_Tdot_per_year"])
                                 if key in s1.index else None))
    return pd.DataFrame(rows)


def observed(out, cal, y_obs, resp_note):
    cells = S["cells"]
    rng = np.random.default_rng(seed_of(SEED_OBS_CELLS))
    obs_cells = cell_eval(cells, y_obs, rng, N_BOOT_OBS)
    eps = {h: cells.lv[h].aggregate(y_obs) for h in "NS"}
    tabp = phase_table(cells, eps)
    tabp.to_csv(out / "S4_PHASE_TABLE.csv", index=False)
    lowest = {}
    for h in "NS":
        t = tabp[(tabp.hemisphere == h) & tabp.valid]
        lowest[h] = {str(c): bool(g.loc[g.is_pstar, "eps_mean"].min() == g.eps_mean.min()) if g.is_pstar.any() else None
                     for c, g in t.groupby("cycle")}
    t3 = S["t3"].evaluate(np.random.default_rng(seed_of(SEED_OBS_T3)), N_BOOT_OBS)
    p3 = p3_eval(S["p3_regions_base"], seed_of(SEED_OBS_P3), N_BOOT_OBS)
    res = dict(cells=obs_cells, pstar_is_lowest=lowest, test3=t3, prediction3=p3)
    outc = {k: outcome(cal[k], obs_cells[k]["verdict"]) for k in Cells.keys()}
    for k in ("G3", "G3p", "G3_abs", "G3p_abs"):
        outc[k] = outcome(cal[k], t3[k]["verdict"])
    outc["P3"] = outcome(cal["P3"], p3["verdict"])
    res["outcomes"] = outc
    res["points"] = {"test 2 (§ 7.2, eq. 20)": {h: outc[f"P2min_{h}"] for h in "NS"},
                     "previsione 2 (§ 11)": {h: outc[f"D2_plus_{h}"] for h in "NS"},
                     "test 4 e previsione 4, efficienza (§§ 7.4, 11)": outc["F4"],
                     "test 3 (§ 7.3, eq. 21)": outc["G3"], "previsione 3 (§ 11)": outc["P3"]}
    res["note"] = resp_note
    return res


def summarize(out, dry):
    rows = [json.loads(l) for l in (out / REPLICATES).read_text().splitlines()]
    expected = {seed_of(t["seed"]) for t in tasks() if S.get("limit") is None or t["r"] < S["limit"]}
    got = [x["seed_used"] for x in rows]
    if len(got) != len(set(got)) or set(got) != expected:
        raise SystemExit(f"S4: replicates incomplete or duplicated ({len(set(got))} unique of {len(expected)} expected)")
    ns = ns_check()
    cal = calibration_power(out, ns)
    summary = dict(stage="EQ8_S4", ns_dependence=ns, calibration_power=cal)
    (out / "S4_CALIBRATION.json").write_text(json.dumps(summary, indent=1, default=float, ensure_ascii=False) + "\n")
    y_obs = S["y_obs"] if dry else S2.response(S["regions"])    # observed response read only now
    if not dry and not np.allclose(y_obs, S["gen"]["y_obs"]):
        raise SystemExit("S4: the observed response differs from the one in the S2 generator")
    note = ("PROVA A SECCO: risposte sintetiche" if dry else
            "post hoc; T = ±√SSN mensile (S1); celle MONTH_N/MONTH_S di S2; R1 per il test 3; campione H8 per la previsione 3")
    summary["observed"] = observed(out, cal, y_obs, note)
    (out / "S4_SUMMARY.json").write_text(json.dumps(summary, indent=1, default=float, ensure_ascii=False) + "\n")
    print(json.dumps(summary["observed"]["points"], indent=1, ensure_ascii=False))
    return summary


# ----------------------------------------------------------------------------- freeze

def inputs(protocol=PROTOCOL):
    """Protocol, this script, every script imported directly or indirectly, the data files of S2 (its own input list) and
    of H8 (its own input list), the S1 products, the S2 generator, receipt and precheck."""
    here = Path(__file__).resolve().parent
    loaded = sorted(Path("scripts") / Path(m.__file__).name for m in list(sys.modules.values())
                    if getattr(m, "__file__", None) and Path(m.__file__).resolve().parent == here)
    paths = [protocol, Path("scripts/eq8_s4_ssn_tests.py"), *loaded, S1_SERIES, S1_PHASES, GENERATOR, S2.RECEIPT,
             S2.PRECHECK]
    paths += [Path(p) for p in S2.inputs()]
    paths += [Path(p) for p in H8.inputs(H8.PROTOCOL)]
    return {str(p): sha(p) for p in dict.fromkeys(paths)}


def provenance():
    """S2 frozen inputs unchanged (its receipt, C1 and SILSO checks) and the H8 provenance (catalogue, common sample,
    masked activity and C script as fixed in the C receipt)."""
    S2.verify_receipt()
    H8.provenance()
    check_s1()


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("S4 freeze requires the frozen protocol and the written approval")
    OUT.mkdir(parents=True, exist_ok=True)
    provenance()
    rec = dict(stage="EQ8_S4", approval=approval, seeds="44_800_000-44_899_999", sha256=inputs())
    with (OUT / RECEIPT).open("x") as fh:
        fh.write(json.dumps(rec, indent=2) + "\n")
    print("receipt written", OUT / RECEIPT)


def verify_receipt():
    rec = json.loads((OUT / RECEIPT).read_text())
    now = inputs()
    bad = [p for p, h in rec["sha256"].items() if now.get(p) != h]
    if bad or set(now) != set(rec["sha256"]):
        raise SystemExit(f"S4 refused: changed since the freeze: {bad}")
    provenance()


# ----------------------------------------------------------------------------- selftest

def selftest():
    # verdicts
    assert verdict([-2, -1], "neg") == "coerente" and verdict([1, 2], "neg") == "opposto"
    assert verdict([0.6, 0.7], "half") == "coerente" and verdict([0.3, 0.45], "half") == "opposto"
    assert verdict([-1, 1], "pos") == "indeciso"
    assert wilson(0, 200)[1] < 0.02 and abs(wilson(100, 200)[0] - 0.431) < 0.002
    # shift: rows move as a whole and the stretch wraps
    idx = S1.GRID_M
    tab = {h: pd.DataFrame(dict(A=np.arange(len(idx), dtype=float), Adot=np.arange(len(idx), dtype=float) * 2,
                                s=np.ones(len(idx))), index=idx) for h in "NS"}
    tab["N"].iloc[:3, 0] = np.nan
    tab["S"].iloc[:3, 0] = np.nan
    sh, L = shift_table(tab, 5)
    assert L == len(idx) - 3 and sh["N"].A.iloc[3] == 8 and sh["N"].Adot.iloc[3] == 16 and sh["N"].A.iloc[-1] == 7
    # injection: 20 % of the phase mean at and above q75 of |Tdot| of the phase, none at and below q25
    r = pd.DataFrame(dict(Tdot=[1, 2, 3, 4, -1, -2, -3, -4.0]))
    drop, mbar = injection_drop(r, np.array([1, 1, 1, 1, 2, 2, 2, 2.0]))
    assert np.isclose(drop[3], 0.2) and np.isclose(drop[0], 0) and np.isclose(drop[7], 0.4) and mbar["d"] == 2
    assert injection_drop(r, -np.ones(8))[0] is None
    # undefined replicates
    assert fp_ok(["indeciso"] * 189 + ["coerente"] * 11)[0] and not fp_ok(["indeciso"] * 188 + ["coerente"] * 12)[0]
    assert not fp_ok(["indeciso"] * 179 + ["n.d."] * 21)[0]
    # P2 / D2 / F4 on a toy Cells object
    c = Cells.__new__(Cells)
    c.info = {h: dict(unit=np.zeros(8, int), phase=np.array([0, 0, 0, 1, 1, 1, 2, 2]), units=[24],
                      pstar={0: 1}, A=np.arange(8.0), Ad=np.array([1, 1, 1, 5, 5, 5, -1, -1.0]),
                      absAd=np.array([1, 1, 1, 5, 5, 5, 1, 1.0])) for h in "NS"}
    e = np.array([2, 2, 2, 1, 1, 1, 9, 9.0])
    assert np.isclose(c.P2("N", e, np.arange(8)), 1 - 2)           # phase 2 has 2 cells: not valid
    e2 = np.array([2, 2, 2, 1, 1, 1, 0.5, 0.5, ])
    c.info["N"]["phase"] = np.array([0, 0, 0, 1, 1, 1, 3, 3])
    c.info["N"]["unit"] = np.zeros(8, int)
    assert np.isclose(c.P2("N", np.r_[e2[:6], 0.5, 0.5], np.r_[np.arange(8), 6]), 1 - 0.5)   # phase 3 valid with a repeat
    assert np.isclose(c.P2("N", np.r_[e2[:6], 0.5, 0.5], np.r_[np.arange(8), 6], "mean"), 1 - 1.25)
    c.info["N"]["phase"] = np.array([0, 0, 0, 1, 1, 1, 2, 2])
    c.info["N"]["pstar"] = {0: None}
    assert np.isnan(c.P2("N", e, np.arange(8)))
    c.pair_N = c.pair_S = np.arange(3)
    c.info["S"]["absAd"] = np.array([2, 0.5, 1, 0, 0, 0, 0, 0.0])
    m = c.F4_months(np.array([1, 1, 1.0]), np.array([2, 2, 1.0]))
    assert list(m) == [-1, 1, 0], m
    c.info["N"]["Ad"] = np.array([1, 2, 3, 4, 1, 2, 3, 4.0])
    c.info["N"]["A"] = np.array([1, 1, 2, 2, 3, 3, 4, 4.0])
    d = c.D2("N", np.array([5, 1, 5, 1, 5, 1, 5, 1.0]), np.arange(8), "plus")
    assert np.isclose(d, -4.0), d
    # bootstrap months: blocks of 12 consecutive months, truncated to the span
    c.span = 182
    mm = c.boot_months(np.random.default_rng(1), 3)
    assert mm.shape == (3, 182) and (np.diff(mm[0][:12]) == 1).all() and mm.max() <= 181
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "dry", "freeze", "run"])
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "dry":
        out = Path(a.out)
        if str(out.resolve()).startswith(str(Path("results").resolve())):
            raise SystemExit("dry run must stay outside results/")
        setup(dry=True)
        S["limit"] = a.limit
        simulate(out, a.procs, True, a.limit)
        summarize(out, True)
    elif a.cmd == "freeze":
        freeze(a.approval)
    elif a.cmd == "run":
        verify_receipt()
        setup(dry=False)
        simulate(OUT, a.procs, False)
        summarize(OUT, False)


if __name__ == "__main__":
    main()
