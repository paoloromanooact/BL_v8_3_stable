#!/usr/bin/env python3
"""Equation (8), step S3: test 5 of the note with the SECOND form of eq. (23), the polar yield normalised by the integral
of the hemispheric sunspot number over the source window, YP2 = s_c [Dbar(k + lag) - Dbar(k)] / int SSN dt.
Post hoc. SSN: declared exception authorised by Gianluca on 21 Dec 2026.

Rules: docs/PROTOCOL_EQ8_S3_SSN_YIELD.md (frozen copy of the reviewed draft). The frozen designs of C (HMI) and of the MDI
primary of C extended, the generator, the statistics gamma_13 / gamma_26 and the decision rule of the recalibrated test 5
come from scripts/eq8_test5_recal.py, scripts/eq8_c_test5.py and scripts/eq8_c_extended.py, imported unchanged. This
script replaces the denominator (daily SILSO integrated over the exact source window), the analysis weight (I / mean I),
the predictors (monthly SSN amplitude of step S1; the frozen magnetic predictors as secondary) and adds the numerator
null verifications V1-V3.

  selftest | dry --out DIR | freeze --approval TEXT | run
"""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_test5_recal as TR  # noqa: E402
import eq8_s1_ssn_monthly as S1  # noqa: E402

C5, CE = TR.C5, TR.CE
PROTOCOL = Path("docs/PROTOCOL_EQ8_S3_SSN_YIELD.md")
OUT = Path("results/EQ8_SSN/S3_YIELD")
RECEIPT = OUT / "FREEZE_S3.json"
RUN_RECEIPT = OUT / "RUN_RECEIPT_S3.json"
GATE = Path("reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO")
JD0, P_CR = 2398140.2270, 27.2752316                 # runner CR convention, common to C and C extended
WINDOW_CR = 7                                        # [k - 3, k + 3]
MIN_MEAN_SSN = 5.0                                   # primary: cells with mean SSN_h in the window below 5 excluded
YP2_SCALE = 1e3                                      # G per 10^3 SSN day
SEED = 44_300_000
OFF = dict(cal=0, V0=1000, V1=2000, V2=3000, V3=4000, power=5000)
SEED_BOOT = 44_390_000
N = 1000
NULL_MAX = TR.NULL_MAX
POWER_BLOCKS = {"C": [(-0.10, 400), (-0.20, 400), (-0.30, 400), (-0.50, 400)],
                "CE": [(-0.20, 1000), (-0.10, 400), (-0.30, 400), (-0.50, 400)]}
VERDICTS = ("resa minore associata a |Ṫ|", "resa maggiore associata a |Ṫ|", "indeciso")
ANALYSES = [(d, pr, ex) for d in ("C", "CE") for pr in ("ssn", "magnetic") for ex in (True, False)]   # a = index


def sha(p):
    return TR.sha(p)


# ----------------------------------------------------------------------------- SSN: daily integral and monthly amplitude

def read_daily():
    S1.check_silso_sha()
    d = S1.read_daily()
    d = d.assign(jd=d.date.map(pd.Timestamp.to_julian_date).to_numpy())       # JD at 00:00 UT of the day
    return d


def window_integral(daily, h, k):
    """Integral of the daily SSN of hemisphere h over [JD0 + P (k - 3), JD0 + P (k + 4)), with fractional days at the
    edges; None if a day with a missing value (< 0) overlaps the window or the window is not fully covered."""
    a, b = JD0 + P_CR * (k - 3), JD0 + P_CR * (k + 4)
    jd = daily.jd.to_numpy()
    ov = np.clip(np.minimum(jd + 1.0, b) - np.maximum(jd, a), 0.0, None)
    m = ov > 0
    v = daily[h].to_numpy()[m]
    if (v < 0).any() or abs(ov[m].sum() - (b - a)) > 1e-6:
        return None
    return float(np.sum(v * ov[m]))


def ssn_amplitude():
    """Unsigned monthly amplitude A = SG7(sqrt SSN_h) and its derivative per day (S1 rules, provisional excluded)."""
    mon = S1.read_monthly()
    ser = S1.build_series(mon, {ch: S1.read_minima() for ch in S1.CHANNELS})
    out = {}
    for h in "NS":
        s = ser[h]
        out[h] = pd.DataFrame(dict(year=S1.YEARS_M, A=np.abs(s.T_after.to_numpy()),
                                   Adot=s.sign.to_numpy() * s.Tdot_after_per_day.to_numpy()))
    return out


def amplitude_at_cr(amp, h, k):
    """Linear interpolation between month centres at the date of the centre of CR k (runner convention)."""
    t = S1.dec_year(S1.jd_to_ts(JD0 + P_CR * (k + 0.5)))
    a = amp[h]
    return float(np.interp(t, a.year, a.A, left=np.nan, right=np.nan)), \
        float(np.interp(t, a.year, a.Adot, left=np.nan, right=np.nan))


# ----------------------------------------------------------------------------- designs with the second form

def transform(D, daily, amp, predictors, exclude, seed_boot, synthetic_dD=None):
    """New design dict for TR.prepare/replicate: same cells and Dbar, yield ΔD / I, weight I / mean(I), SSN or magnetic
    predictors; cells with mean SSN in the window < MIN_MEAN_SSN dropped if `exclude`. The frozen weights() functions read
    phi_sum_mx, which is replaced by I (the original flux is kept in phi_flux_mx)."""
    data, info = {}, {}
    days = WINDOW_CR * P_CR
    for lag, d in D["data"].items():
        d = d.copy()
        sign = d.cycle.map(C5.SIGN if D["name"] == "C" else CE.SIGN).to_numpy()
        dD = sign * (d.d1_g - d.d0_g).to_numpy() if synthetic_dD is None else synthetic_dD[lag]
        I = np.array([window_integral(daily, h, int(k)) or np.nan for k, h in zip(d.k, d.hemisphere)])
        d["phi_flux_mx"] = d.phi_sum_mx
        d["ssn_integral"] = I
        d["mean_ssn_window"] = I / days
        d["dD_g"] = dD
        d["yp1"] = dD / d.phi_flux_mx.to_numpy() * 1e22
        if predictors == "ssn":
            ta = [amplitude_at_cr(amp, h, int(k)) for k, h in zip(d.k, d.hemisphere)]
            d["T_mag"], d["abs_rate_mag"] = d["T"], d["abs_rate"]
            d["T"] = [t for t, _ in ta]
            d["abs_rate"] = [abs(r) for _, r in ta]
        keep = np.isfinite(I) & np.isfinite(d["T"].to_numpy()) & np.isfinite(d["abs_rate"].to_numpy())
        n_missing = int((~keep).sum())
        if exclude:
            keep &= d.mean_ssn_window.to_numpy() >= MIN_MEAN_SSN
        info[str(lag)] = dict(cells_frozen=int(len(d)), dropped_missing=n_missing,
                              dropped_low_ssn=int((np.isfinite(I) & (d.mean_ssn_window.to_numpy() < MIN_MEAN_SSN)).sum())
                              if exclude else 0,
                              dropped_low_ssn_by_hemisphere={h: int(((d.hemisphere == h).to_numpy() & np.isfinite(I)
                                                                     & (d.mean_ssn_window.to_numpy() < MIN_MEAN_SSN)).sum())
                                                             for h in "NS"} if exclude else {})
        d = d[keep].reset_index(drop=True)
        d["phi_sum_mx"] = d.ssn_integral                 # analysis weight I / mean(I) through the frozen weights()
        d["yp"] = d.dD_g / d.ssn_integral * YP2_SCALE
        data[lag] = d
        info[str(lag)]["cells_kept"] = int(len(d))
    block = C5.BLOCK if D["name"] == "C" else CE.BLOCK
    nboot = C5.N_BOOT if D["name"] == "C" else CE.N_BOOT
    sets = C5.boot_sets(data[13].k.to_numpy(), block, nboot, seed_boot)
    new = dict(name=D["name"], data=data, gamma=D["gamma"], m0=D["m0"], weights=D["weights"], mean_sets=sets,
               maps=D["maps"])
    return new, info


# ----------------------------------------------------------------------------- numerator nulls V1-V3

def numerator_null(D, G, kind):
    """Per lag: mean numerator under a null without dynamic suppression and its observed residual (protocol § 3).
    V1: kappa_{c,h} I; V2: kappa'_{c,h} sum Phi; V3: M0 on the MAGNETIC predictors fitted to YP1 = ΔD / ΣΦ (weight ΣΦ)."""
    out = {}
    for lag, d in G["data"].items():
        dD = d.dD_g.to_numpy()
        if kind in ("V1", "V2"):
            X = d.ssn_integral.to_numpy() if kind == "V1" else d.phi_flux_mx.to_numpy()
            key = d.cycle.astype(str) + d.hemisphere
            kap = (pd.Series(dD).groupby(key.to_numpy()).sum() / pd.Series(X).groupby(key.to_numpy()).sum())
            mean = kap.reindex(key.to_numpy()).to_numpy() * X
        else:
            Tm = d["T_mag"] if "T_mag" in d else d["T"]
            dm = d.assign(T=Tm, phi_sum_mx=d.phi_flux_mx, yp=d.yp1)
            mean = D["m0"](dm) * d.phi_flux_mx.to_numpy() / 1e22
        out[lag] = (mean, dD - mean)
    return out


def replicate_numerator(D, G, nul, seed):
    rng = np.random.default_rng(seed)
    m_cr = pd.Series(C5.bartlett_multipliers(G["allk"], rng, 1)[0], index=G["allk"])
    out = []
    for lag in (13, 26):
        d = G["data"][lag]
        mean, res = nul[lag]
        dD = mean + res * m_cr.loc[d.k].to_numpy()
        out.append(D["gamma"](d, dD / d.ssn_integral.to_numpy() * YP2_SCALE))
    return out


# ----------------------------------------------------------------------------- one analysis

def descriptives(D, G):
    d13 = G["data"][13]
    sets = D["mean_sets"]
    g_maps, m_maps = D["maps"](d13, sets)
    out = {}
    for lag in (13, 26):
        d = G["data"][lag]
        out[f"gamma_{lag}"] = D["gamma"](d)
        out[f"gamma_{lag}_equal_weights"] = D["gamma"](d, equal=True)
        # first form on the same kept cells: same predictors and weights, then the flux weight
        out[f"gamma1_{lag}_same_weights"] = D["gamma"](d, d.yp1.to_numpy())
        out[f"gamma1_{lag}_flux_weight"] = D["gamma"](d.assign(phi_sum_mx=d.phi_flux_mx), d.yp1.to_numpy())
    out["gamma_13_ci"] = C5.interval([g @ d13.yp.to_numpy()[idx] for g, idx in zip(g_maps, sets)])
    out["weighted_mean_yield_13"] = G["ybar"]
    out["weighted_mean_yield_13_ci"] = G["ci_mean"]
    if G["ci_mean"][0] > 0:
        out["gamma_star_13"] = out["gamma_13"] * G["sd_rate"] / G["ybar"]
    # hysteresis between flux and SSN: coefficient of |Tdot| for sum Phi / I at equal T, cycle and hemisphere
    ratio = (d13.phi_flux_mx / d13.ssn_integral).to_numpy()
    out["flux_per_ssn_gamma"] = D["gamma"](d13, ratio)
    out["flux_per_ssn_gamma_ci"] = C5.interval([g @ ratio[idx] for g, idx in zip(g_maps, sets)])
    out["corr_flux_ssn_integral_13"] = float(np.corrcoef(d13.phi_flux_mx, d13.ssn_integral)[0, 1])
    out["mean_ssn_window_quantiles_13"] = np.quantile(d13.mean_ssn_window, [0, 0.05, 0.5, 0.95, 1]).tolist()
    return out


def analyse(D, a, design_info):
    G = TR.prepare(D)
    base = SEED + 10_000 * a
    cal = [TR.replicate(D, G, base + OFF["cal"] + r, 0.0) for r in range(N)]
    t = TR.thresholds(cal)
    res = dict(design=D["name"], n_cells={str(l): len(d) for l, d in G["data"].items()}, cells=design_info,
               thresholds=t, descriptive=descriptives(D, G))
    if not t["ok"]:
        res["reading"] = "calibrazione fallita"
        return res
    ver = {}
    v0 = [TR.verdict(*TR.replicate(D, G, base + OFF["V0"] + r, 0.0), t) for r in range(N)]
    ver["V0"] = v0
    for kind in ("V1", "V2", "V3"):
        nul = numerator_null(D, G, kind)
        ver[kind] = [TR.verdict(*replicate_numerator(D, G, nul, base + OFF[kind] + r), t) for r in range(N)]
    res["verification"] = {}
    for kind, vs in ver.items():
        dirn = sum(v != "indeciso" for v in vs)
        res["verification"][kind] = dict(directional=dirn, minore=vs.count(VERDICTS[0]), maggiore=vs.count(VERDICTS[1]),
                                         n=N, wilson=TR.wilson(dirn, N), ok=bool(dirn <= NULL_MAX))
    calibrated = all(v["ok"] for v in res["verification"].values())
    power = {}
    if G["ci_mean"][0] > 0:
        off = 0
        for truth, n in POWER_BLOCKS[D["name"]]:
            vs = [TR.verdict(*TR.replicate(D, G, base + OFF["power"] + off + r, truth), t) for r in range(n)]
            off += n
            power[f"{truth:+.2f}"] = {v: dict(count=vs.count(v), frac=vs.count(v) / n, wilson=TR.wilson(vs.count(v), n))
                                      for v in VERDICTS}
    res["power"] = power or dict(note="resa media non identificata positiva: potenza non valutabile")
    res["power_note"] = "potenza condizionata al generatore standard (non vale sotto V1-V3)"
    g13, g26 = res["descriptive"]["gamma_13"], res["descriptive"]["gamma_26"]
    res["observed"] = dict(gamma_13=g13, gamma_26=g26)
    if not calibrated:
        failed = [k for k, v in res["verification"].items() if not v["ok"]]
        res["reading"] = "non decidibile per mancata calibrazione (" + ", ".join(failed) + ")"
        return res
    v = TR.verdict(g13, g26, t)
    p20 = power.get("-0.20", {}).get(VERDICTS[0])
    if v == "indeciso":
        v = ("nessuna associazione al livello rilevabile" if p20 and p20["wilson"][0] >= 0.80
             else "non decidibile per potenza")
    res["reading"] = v + " (post hoc)"
    res["power_minus_20"] = p20
    return res


# ----------------------------------------------------------------------------- run, dry, freeze, selftest

def designs():
    return {"C": TR.design_C(), "CE": TR.design_CE()}


def all_analyses(base_designs, daily, amp, synthetic=None):
    out = {}
    for a, (name, pred, excl) in enumerate(ANALYSES):
        D, info = transform(base_designs[name], daily, amp, pred, excl, SEED_BOOT + a,
                            None if synthetic is None else synthetic[name])
        key = f"{name}_{pred}_{'esclusione' if excl else 'tutte'}"
        out[key] = analyse(D, a, info)
        out[key]["primary"] = bool(pred == "ssn" and excl)
        print(key, out[key].get("reading"), flush=True)
    return out


def cells_table(base_designs, daily, amp):
    rows = []
    for name, D in base_designs.items():
        Dn, _ = transform(D, daily, amp, "ssn", False, SEED_BOOT)
        for lag, d in Dn["data"].items():
            rows.append(d.assign(design=name, lag=lag, excluded_primary=d.mean_ssn_window < MIN_MEAN_SSN))
    return pd.concat(rows, ignore_index=True)


def inputs():
    return [PROTOCOL, Path("scripts/eq8_s3_ssn_yield.py"), Path("scripts/eq8_test5_recal.py"),
            Path("scripts/eq8_c_test5.py"), Path("scripts/eq8_c_extended.py"), Path("scripts/eq8_s1_ssn_monthly.py"),
            TR.RECEIPT, S1.MONTHLY, S1.DAILY, S1.SILSO_DIR / "SHA256.txt", S1.MINIMA]


def verify_inputs():
    TR.verify_inputs()
    S1.check_silso_sha()


def freeze(approval):
    if not GATE.is_file():
        raise SystemExit(f"S3 freeze refused: {GATE} missing (C long not closed)")
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("S3 freeze requires the final protocol and an approval")
    verify_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_S3_SSN_YIELD", approval=approval, seed_base=SEED, offsets=OFF, seed_boot=SEED_BOOT,
                       sha256={str(p): sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def run():
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_S3_SSN_YIELD" or r.get("sha256") != {str(p): sha(p) for p in inputs()}:
        raise SystemExit("S3 refused: receipt or fingerprints differ")
    if RUN_RECEIPT.exists():
        raise SystemExit("S3 refused: a run was already completed")
    verify_inputs()
    with (OUT / "RUN_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    daily, amp, base = read_daily(), ssn_amplitude(), designs()
    cells_table(base, daily, amp).to_csv(OUT / "YIELD2_CELLS.csv", index=False)
    res = all_analyses(base, daily, amp)
    (OUT / "S3_RESULTS.json").write_text(json.dumps(S1.Q.clean(res), indent=1, ensure_ascii=False, allow_nan=False) + "\n")
    with RUN_RECEIPT.open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT), products={p: sha(OUT / p) for p in
                                                                     ("YIELD2_CELLS.csv", "S3_RESULTS.json")}), fh, indent=1)


def dry(out):
    """Synthetic numerators (constant yield per emerged flux plus Gaussian noise); the observed Dbar are not used."""
    if out.resolve().is_relative_to(Path("results").resolve()):
        raise SystemExit("S3 dry run must write outside results/")
    out.mkdir(parents=True, exist_ok=False)
    verify_inputs()
    daily, amp, base = read_daily(), ssn_amplitude(), designs()
    rng = np.random.default_rng(90_430_000)
    synthetic = {}
    for name, D in base.items():
        synthetic[name] = {}
        for lag, d in D["data"].items():
            mean = 0.002 * d.phi_sum_mx.to_numpy() / 1e22
            synthetic[name][lag] = mean + rng.normal(0, 0.5 * np.std(mean), len(d))
    res = all_analyses(base, daily, amp, synthetic)
    res["dry_run"] = "PROVA A SECCO: numeratori sintetici a resa costante per flusso; nessun ΔD̄ osservato usato"
    (out / "S3_RESULTS_DRY.json").write_text(json.dumps(S1.Q.clean(res), indent=1, ensure_ascii=False) + "\n")


def selftest():
    # exact integral with fractional days: constant SSN = 2 over the window gives 2 * 7 P
    days = pd.date_range("2015-01-01", "2016-12-31", freq="D")
    daily = pd.DataFrame(dict(date=days, tot=4.0, N=2.0, S=2.0))
    daily["jd"] = daily.date.map(pd.Timestamp.to_julian_date)
    k = int((pd.Timestamp("2016-01-01").to_julian_date() - JD0) / P_CR)
    assert abs(window_integral(daily, "N", k) - 2.0 * WINDOW_CR * P_CR) < 1e-6
    # a linear ramp: the integral equals the trapezoid area of the piecewise-constant daily values
    daily["S"] = np.arange(len(daily), dtype=float)
    a, b = JD0 + P_CR * (k - 3), JD0 + P_CR * (k + 4)
    ref = sum(v * max(0.0, min(j + 1, b) - max(j, a)) for v, j in zip(daily.S, daily.jd))
    assert abs(window_integral(daily, "S", k) - ref) < 1e-6
    daily.loc[100, "N"] = -1.0
    k_bad = int((daily.jd[100] - JD0) / P_CR)
    assert window_integral(daily, "N", k_bad) is None
    # numerator nulls on synthetic cells: with sum Phi proportional to I and no rate effect, gamma is centred
    rng = np.random.default_rng(3)
    ks = np.arange(2100, 2300)
    rows = []
    for h in "NS":
        for kk in ks:
            T = 3 + 2 * np.sin(kk / 30.0)
            I = 1000 * T ** 2
            rows.append(dict(k=kk, hemisphere=h, cycle=24 if kk < 2220 else 25, phi_flux_mx=1e19 * I, ssn_integral=I,
                             T=T, abs_rate=abs(np.cos(kk / 30.0)) / 15, mean_ssn_window=I / (WINDOW_CR * P_CR)))
    d = pd.DataFrame(rows)
    d["dD_g"] = 0.002 * d.phi_flux_mx / 1e22 + rng.normal(0, 0.001, len(d))
    d["yp1"] = d.dD_g / d.phi_flux_mx * 1e22
    d["phi_sum_mx"] = d.ssn_integral
    d["yp"] = d.dD_g / d.ssn_integral * YP2_SCALE
    D = dict(name="C", data={13: d, 26: d.copy()}, gamma=C5.gamma, m0=C5.m0_fit, weights=C5.weights,
             mean_sets=C5.boot_sets(d.k.to_numpy(), 26, 50, 1), maps=lambda dd, s: C5.boot_maps(dd, s))
    G = TR.prepare(D)
    for kind in ("V1", "V2", "V3"):
        nul = numerator_null(D, G, kind)
        g = np.array([replicate_numerator(D, G, nul, 10 + r)[0] for r in range(200)])
        se = np.std(g) / np.sqrt(len(g))
        assert abs(np.mean(g)) < 4 * se + 1e-12, (kind, np.mean(g), se)
    # V1 mean equals the observed numerator when the yield per SSN is exactly constant
    d2 = d.assign(dD_g=0.003 * d.ssn_integral / 1e3)
    D2 = dict(D, data={13: d2, 26: d2})
    nul = numerator_null(D2, dict(G, data={13: d2, 26: d2}), "V1")
    assert np.allclose(nul[13][1], 0.0)
    # thresholds and verdicts of the recalibrated test 5
    TR.selftest()
    print("S3 selftest OK")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=("selftest", "dry", "freeze", "run"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default="")
    a = p.parse_args()
    if a.stage == "dry" and not a.out:
        raise SystemExit("dry requires --out")
    {"selftest": selftest, "dry": lambda: dry(Path(a.out)), "freeze": lambda: freeze(a.approval), "run": run}[a.stage]()


if __name__ == "__main__":
    main()
