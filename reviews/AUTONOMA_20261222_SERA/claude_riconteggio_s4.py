#!/usr/bin/env python3
"""Claude's independent recount of S4 (docs/PROTOCOL_EQ8_S4_SSN_TESTS.md): observed statistics recomputed from the inputs
with separate code (pandas/numpy; only the S2 levels, the S1 files and the H8 sample loader are reused as data sources),
bootstrap intervals with the protocol seeds, and calibration/power/outcomes recomputed from REPLICATES_S4.jsonl.
Run from the repository root after the S4 run. Read only."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.argv = sys.argv[:1]
sys.path.insert(0, "scripts")
import eq8_s2_ssn_forms as S2  # noqa: E402
import eq8_h8_per_bmr_contribution as H8  # noqa: E402
import eq8_hmi_r1_observed as OBS  # noqa: E402

OUT = Path("results/EQ8_SSN/S4_TESTS")
S1 = S2.S1
E = S2.E
summ = json.loads((OUT / "S4_SUMMARY.json").read_text())
obs = summ["observed"]
S = S2.setup()
y = S2.response(S["regions"])
raw = S["raw"]
cols = S2.monthly_columns(raw)
sgn = pd.Series(S2.time_sign(S1.GRID_M), index=S1.GRID_M)
ser = pd.read_csv(S1.OUT / "S1_SERIES.csv", usecols=["channel", "month", "cycle", "phase"])
ser = ser[ser.channel.isin(["N", "S"])].copy()
ser["mi"] = 12 * ser.month.str[:4].astype(int) + ser.month.str[5:7].astype(int) - 1
ph = ser.set_index(["channel", "mi"])
PH = ["minimo", "salita", "massimo", "declino"]
out = {}
ok_all = True


def close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= tol * max(1.0, abs(b))


# ------------------------------------------------------------------ cells
cell = {}
for h in "NS":
    lv = S["lv"][f"MONTH_{h}"]
    d = pd.DataFrame(dict(month=lv.month.astype(int), eps=lv.aggregate(y)))
    d["A"] = cols[h].A.reindex(d.month).to_numpy()
    d["Ad"] = cols[h].Adot.reindex(d.month).to_numpy()
    d["cycle"] = [ph.loc[(h, m), "cycle"] for m in d.month]
    d["phase"] = [PH.index(ph.loc[(h, m), "phase"]) for m in d.month]
    pstar = {}
    for c, g in d.groupby("cycle"):
        valid = [(p, np.median(np.abs(gg.Ad))) for p, gg in g.groupby("phase") if len(gg) >= 3]
        valid.sort(key=lambda x: (-x[1], x[0]))
        pstar[c] = valid[0][0] if valid else None
    cell[h] = (d, pstar)


def p2(h, idx, how):
    d, pstar = cell[h]
    x = d.iloc[idx]
    vals = []
    for c, g in x.groupby("cycle"):
        ps = pstar.get(c)
        cnt = g.groupby("phase").eps.agg(["size", "mean"])
        cnt = cnt[cnt["size"] >= 3]
        if ps is None or ps not in cnt.index or len(cnt) < 2:
            continue
        other = cnt.drop(ps)["mean"]
        vals.append(cnt.loc[ps, "mean"] - (other.min() if how == "min" else other.mean()))
    return float(np.mean(vals)) if vals else np.nan


def d2(h, idx, kind):
    d, _ = cell[h]
    x = d.iloc[idx]
    x = x[x.Ad > 0] if kind == "plus" else x[x.Ad < 0] if kind == "minus" else x
    if len(x) < 2:
        return np.nan
    q = np.quantile(x.A, [0.25, 0.5, 0.75])
    b = (x.A > q[0]).astype(int) + (x.A > q[1]) + (x.A > q[2])
    diffs = []
    for k in range(4):
        g = x[b == k]
        if len(g) < 2:
            continue
        med = np.median(np.abs(g.Ad))
        hi, lo = g[np.abs(g.Ad) > med], g[np.abs(g.Ad) <= med]
        if len(hi) and len(lo):
            diffs.append(hi.eps.mean() - lo.eps.mean())
    return float(np.mean(diffs)) if diffs else np.nan


dN, dS = cell["N"][0], cell["S"][0]
pair = dN.reset_index().merge(dS.reset_index(), on="month", suffixes=("N", "S"))
rN, rS, eN, eS = np.abs(pair.AdN), np.abs(pair.AdS), pair.epsN, pair.epsS
cm = (((rN > rS) & (eN < eS)) | ((rN < rS) & (eN > eS))).astype(int) - (((rN > rS) & (eN > eS)) | ((rN < rS) & (eN < eS))).astype(int)
m0 = min(dN.month.min(), dS.month.min())
span = max(dN.month.max(), dS.month.max()) - m0 + 1
pair_pos = dict(zip(pair.month - m0, cm))


def stats(idxN, idxS, months):
    o = {}
    for h, idx in (("N", idxN), ("S", idxS)):
        o[f"P2min_{h}"], o[f"P2mean_{h}"] = p2(h, idx, "min"), p2(h, idx, "mean")
        for k in ("plus", "minus", "abs"):
            o[f"D2_{k}_{h}"] = d2(h, idx, k)
    sel = np.array([pair_pos[m] for m in months if m in pair_pos])
    nc, nd = int((sel == 1).sum()), int((sel == -1).sum())
    o["F4"] = nc / (nc + nd) if nc + nd else np.nan
    return o


allN, allS = np.arange(len(dN)), np.arange(len(dS))
est = stats(allN, allS, range(span))
byN = [np.flatnonzero(dN.month.to_numpy() - m0 == i) for i in range(span)]
byS = [np.flatnonzero(dS.month.to_numpy() - m0 == i) for i in range(span)]
rng = np.random.default_rng(44_890_000)
nb = int(np.ceil(span / 12))
starts = rng.integers(0, span - 12 + 1, size=(2000, nb))
draws = {k: [] for k in est}
for st in starts:
    months = (st[:, None] + np.arange(12)[None, :]).ravel()[:span]
    s = stats(np.concatenate([byN[i] for i in months]), np.concatenate([byS[i] for i in months]), months)
    for k, v in s.items():
        if np.isfinite(v):
            draws[k].append(v)
cells_res = {}
for k in est:
    ci = list(np.percentile(draws[k], [2.5, 97.5]))
    o = obs["cells"][k]
    agree = close(est[k], o["est"]) and close(ci[0], o["ci"][0]) and close(ci[1], o["ci"][1])
    cells_res[k] = dict(est=est[k], ci=ci, s4_est=o["est"], s4_ci=o["ci"], agree=agree)
    ok_all &= agree
out["cells"] = cells_res
out["F4_counts"] = [int((cm == 1).sum()), int((cm == -1).sum())]
ok_all &= out["F4_counts"] == obs["cells"]["F4_counts"]

# ------------------------------------------------------------------ test 3 (separate implementation)
resp = OBS.read_response(S["regions"])
lv = S["lv"]["R1"]
masks = S["masks"]["R1"]
A_r = np.full(len(lv.month), np.nan)
chi = np.full(len(lv.month), np.nan)
s_r = np.full(len(lv.month), np.nan)
for h in "NS":
    m = lv.hemisphere == h
    A_r[m] = cols[h].A.reindex(lv.month[m]).to_numpy()
    chi[m] = (sgn.reindex(lv.month[m]) * cols[h].Adot.reindex(lv.month[m])).to_numpy()
    s_r[m] = sgn.reindex(lv.month[m]).to_numpy()
Tabs, chi = A_r / E.T_SCALE, chi / E.RATE_SCALE
Ts = s_r * Tabs
grp = pd.Series(lv.cycle.astype(str)) + lv.hemisphere
t3 = {}
for name, T in (("", Ts), ("_abs", Tabs)):
    rows = []
    for b, (test, train) in sorted(masks.items()):
        res = np.full(len(lv.month), np.nan)
        for g in grp.unique():
            gi = (grp == g).to_numpy()
            ref = train & gi & (resp["hale"] == 1)
            x = resp["xjoy"][ref]
            if len(x) >= OBS.JOY_MIN and x @ x > 0:
                res[gi] = resp["alpha"][gi] - (x @ resp["alpha"][ref]) / (x @ x) * resp["xjoy"][gi]
        ev, fit = test & np.isfinite(res), train & np.isfinite(res)
        if not ev.any() or fit.sum() < lv.C.shape[1] + 3:
            continue
        sse = []
        for X in (np.column_stack([lv.C, T]), np.column_stack([lv.C, chi]), np.column_stack([lv.C, T, chi])):
            w = lv.sw[fit]
            beta = np.linalg.lstsq(X[fit] * w[:, None], res[fit] * w, rcond=None)[0]
            sse.append(float(np.sum(lv.w[ev] * (res[ev] - X[ev] @ beta) ** 2)))
        rows.append(sse)
    R = np.array(rows)
    t3[name] = dict(G3=1 - R[:, 1].sum() / R[:, 0].sum(), G3p=1 - R[:, 2].sum() / R[:, 0].sum(), n_blocks=len(R))
for name in ("", "_abs"):
    for k in ("G3", "G3p"):
        agree = close(t3[name][k], obs["test3"][k + name]["est"], 1e-8)
        t3[name][k + "_agree"] = agree
        ok_all &= agree
out["test3"] = t3

# ------------------------------------------------------------------ prediction 3: estimates by own least squares
t = np.array([S1.dec_year(S1.cr_centre(int(k), "hmi")) for k in np.arange(2090, 2320)])
act = {h: pd.DataFrame(dict(T=S2.interp_months(cols[h].A, t), rate_signed=S2.interp_months(cols[h].Adot, t)),
                       index=np.arange(2090, 2320)) for h in "NS"}
r = H8.regions(act=act)
Xc = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in (24, 25) for h in "NS"]
rate = np.abs(r.Tdot.to_numpy())
X = np.column_stack(Xc + [r["T"], r["T"] ** 2, rate * (r.Tdot > 0), rate * (r.Tdot < 0)])
X = X[:, np.abs(X).sum(0) > 0]
beta = np.linalg.lstsq(X, r.y.to_numpy(), rcond=None)[0]
p3 = dict(n=len(r), gamma_g=float(beta[-2]), gamma_d=float(beta[-1]))
p3["agree"] = bool(p3["n"] == obs["prediction3"]["n"] and close(p3["gamma_g"], obs["prediction3"]["gamma_g"], 1e-8)
                   and close(p3["gamma_d"], obs["prediction3"]["gamma_d"], 1e-8))
ok_all &= p3["agree"]
out["prediction3"] = p3

# ------------------------------------------------------------------ calibration, power and outcomes from the replicates
reps = [json.loads(l) for l in (OUT / "REPLICATES_S4.jsonl").read_text().splitlines()]
assert len({x["seed"] for x in reps}) == len(reps) == 3000, len(reps)


def wil_hi(k, n, z=1.959963984540054):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def wil_lo(k, n, z=1.959963984540054):
    p = k / n
    return (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


cal = summ["calibration_power"]
mine = {}
for key in [k for k in obs["cells"] if k != "F4_counts"]:
    okc = True
    for j in range(7):
        v = [x["stats"][key]["verdict"] for x in reps if x["kind"] == "cells" and x["j"] == j]
        k, nd = sum(a == "coerente" for a in v), sum(a == "n.d." for a in v)
        okc &= wil_hi(k, len(v)) <= 0.10 and nd <= 0.10 * len(v)
    v = [x["stats"][key]["verdict"] for x in reps if x["kind"] == "cells" and x["j"] == 8]
    kp, ndp = sum(a == "coerente" for a in v), sum(a == "n.d." for a in v)
    okc &= ndp <= 0.10 * len(v)
    if key == "F4":
        okc &= summ["ns_dependence"]["reproduced"]
    mine[key] = dict(calibrated=bool(okc), power20=kp / len(v), power_sufficient=bool(wil_lo(kp, len(v)) >= 0.80))
for key in ("G3", "G3p", "G3_abs", "G3p_abs"):
    okc = True
    for kind in ("t3model", "t3shift"):
        v = [x["stats"][key]["verdict"] for x in reps if x["kind"] == kind]
        okc &= wil_hi(sum(a == "coerente" for a in v), len(v)) <= 0.10 and sum(a == "n.d." for a in v) <= 0.10 * len(v)
    mine[key] = dict(calibrated=bool(okc), power_sufficient=None)
okc = True
for kind in ("p3model", "p3shift"):
    v = [x["stats"]["verdict"] for x in reps if x["kind"] == kind]
    okc &= wil_hi(sum(a == "coerente" for a in v), len(v)) <= 0.10 and sum(a == "n.d." for a in v) <= 0.10 * len(v)
v = [x["stats"]["verdict"] for x in reps if x["kind"] == "p3inj"]
kp, ndp = sum(a == "coerente" for a in v), sum(a == "n.d." for a in v)
mine["P3"] = dict(calibrated=bool(okc), power20=kp / len(v),
                  power_sufficient=bool(wil_lo(kp, len(v)) >= 0.80) if ndp <= 0.10 * len(v) else None)
for key, m in mine.items():
    agree = m["calibrated"] == cal[key]["calibrated"] and m["power_sufficient"] == cal[key]["power_sufficient"]
    m["agree"] = bool(agree)
    ok_all &= agree


def outcome(c, v):
    if not c["calibrated"]:
        return "non calibrato"
    if v == "indeciso" and c["power_sufficient"] is False:
        return "indeciso: non decidibile per potenza"
    if v == "indeciso" and c["power_sufficient"] is None:
        return "indeciso (potenza non stimata)"
    return {"coerente": "coerente con la previsione", "opposto": "opposto alla previsione (descrittivo)"}.get(v, v)


verd = {k: obs["cells"][k]["verdict"] for k in mine if k in obs["cells"]}
verd.update({k: obs["test3"][k]["verdict"] for k in ("G3", "G3p", "G3_abs", "G3p_abs")})
verd["P3"] = obs["prediction3"]["verdict"]
for k in mine:
    o = outcome(mine[k], verd[k])
    mine[k]["outcome"] = o
    mine[k]["outcome_agree"] = o == obs["outcomes"][k]
    ok_all &= mine[k]["outcome_agree"]
out["calibration_outcomes"] = mine
out["ALL_AGREE"] = bool(ok_all)
print(json.dumps(out, indent=1, default=float, ensure_ascii=False))
