"""Independent recount by Claude of the A-L run (docs/PROTOCOL_EQ8_AL.md, sections 4-8).

Reads only results/EQ8_AL/ (REPLICATES_AL_FINE.jsonl, which governs because the numeric check switched every criterion to
the fine procedure; CALIBRATION_AL.json; OBSERVED_AL.json; SUMMARY_AL.json; RUN_RECEIPT_AL.json; FREEZE_AL.json).
Does not import scripts/eq8_al_bayes.py. From the replicate rows it recomputes: seeds and completeness; thresholds c21,
c10, c_up(delta0), c_tau(tau_j) (95 % quantile, method "higher", calibration replicates, max over truths and generators)
and those of lag 2 and of the two eras; G2 realisation by role from the noiseless fits; verification counts per truth and
generator; the reading rules of sections 4 and 6 applied to the observed statistics; O2 with the cascade; O3 Bayesian and
by inversion; the tau identification on the observed data; BIC; reliability classes and Brier scores; the tau_d = 10 yr
secondary. Compares everything with the run's files and writes RICONTEGGIO_AL_CLAUDE.json.
"""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = ROOT / "results/EQ8_AL"
HERE = ROOT / "reviews/AUTONOMA_20261224_AT"
B = 45_600_000
FP = 62
CN = (0.05, 0.10, 0.25, 0.45)
D0 = (0.10, 0.20, 0.30, 0.50)
PRIORS = {"primary": (0.1, 5.0), "short": (0.1, 2.0), "long": (0.5, 10.0), "wide": (0.05, 10.0)}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main():
    mism, notes = [], []
    rec = json.loads((OUT / "RUN_RECEIPT_AL.json").read_text())
    checks = {f"sha {n}": sha(OUT / n) == h for n, h in rec["products"].items()}
    checks["sha FREEZE_AL.json"] = sha(OUT / "FREEZE_AL.json") == rec["freeze_receipt_sha256"]
    cal = json.loads((OUT / "CALIBRATION_AL.json").read_text())
    obs = json.loads((OUT / "OBSERVED_AL.json").read_text())
    summ = json.loads((OUT / "SUMMARY_AL.json").read_text())
    checks["calibration sha in summary"] = summ["calibration_sha256"] == rec["products"]["CALIBRATION_AL.json"]
    truths = cal["realized"]
    T = len(truths)
    name = {r["t"]: r["name"] for r in truths}
    tc = {r["t"]: r["c"] for r in truths}
    ttau = {r["t"]: r["tau"] for r in truths}
    tdel = {r["t"]: r["delta"] for r in truths}
    tkind = {r["t"]: r["name"].split("_")[0] for r in truths}

    # ---------------------------------------------------------------- G2 realisation by role (section 5, rev. 4.1)
    real_dyn, real_amp = {}, {}
    x0 = None
    for r in truths:
        assert r["n_ties"] >= 1
        pairs = list(zip(r["ties_c"], r["ties_tau"]))
        if r["t"] == 0:
            x0 = r
    for r in truths:
        if r["t"] == 0:
            real_dyn[0] = real_amp[0] = True
            continue
        dd = (r["delta_hat"] - r["delta_hat_M0"]) - r["delta"]
        dyn = abs(dd) <= max(0.25 * r["delta"], 0.01)
        x = r["c"] / (1 - r["c"])
        xh = r["c_hat"] / (1 - r["c_hat"])
        xh0 = r["c_hat_M0"] / (1 - r["c_hat_M0"])
        amp = abs((xh - xh0) - x) <= max(0.25 * x, 0.02)
        if len(set(r["ties_c"])) > 1 or len(set(x0["ties_c"])) > 1:
            notes.append(f"ties in {r['name']}: realisation not recomputed over tie pairs")
        real_dyn[r["t"]], real_amp[r["t"]] = dyn, amp
        if dyn != r["realized_dyn"] or amp != r["realized_amp"]:
            mism.append(f"realisation {r['name']}: dyn {r['realized_dyn']}->{dyn}, amp {r['realized_amp']}->{amp}")

    # ---------------------------------------------------------------- rows
    R = defaultdict(list)     # (t, gen, k) -> rows (d1, d2, fac, mag, ab, gencheck)
    MIX = defaultdict(list)
    TAUD = defaultdict(list)
    seeds = set()
    nrows = 0
    with open(OUT / "REPLICATES_AL_FINE.jsonl") as f:
        for line in f:
            x = json.loads(line)
            nrows += 1
            seeds.add(x["seed"])
            if x["kind"] == "truth":
                t, g, k, r = x["a"], x["b"], x["k"], x["r"]
                if x["seed"] != B + 4000 * t + 2000 * g + 1000 * k + r:
                    mism.append(f"seed truth {t} {g} {k} {r}")
                d = x["d1"]
                R[(t, g, k)].append(dict(
                    r=r, bf21=d["bf"]["log10_BF21"], bf10=d["bf"]["log10_BF10"], lam21=d["lam21"], lam10=d["lam10"],
                    lup=d["lup"], ltau=d["ltau"], P=d["P"], ab=d.get("ab_touches"), tau=d["tau"],
                    d2=x.get("d2"), fac=x.get("fac"), mag=x.get("mag"), gc=x.get("gencheck")))
            elif x["kind"] == "mix":
                off = {0: 240_000, 1: 243_000, 2: 246_000}[x["a"]]
                if x["seed"] != B + off + x["r"]:
                    mism.append(f"seed mix {x['a']} {x['r']}")
                MIX[x["a"]].append((x["m"], x["d1"]["P"]))
            elif x["kind"] == "taud":
                if x["seed"] != B + 249_000 + 1000 * x["a"] + x["r"]:
                    mism.append(f"seed taud {x['a']} {x['r']}")
                d = x["d1"]
                TAUD[x["a"]].append((d["bf"]["log10_BF21"], d["bf"]["log10_BF10"], d["lam21"], d["lam10"]))
    checks["rows 247000"] = nrows == 247_000
    checks["seeds distinct"] = len(seeds) == nrows
    for t in range(T):
        for g in (0, 1):
            for k in (0, 1):
                rs = R[(t, g, k)]
                if len(rs) != 1000 or sorted(x["r"] for x in rs) != list(range(1000)):
                    mism.append(f"completeness {name[t]} g{g} k{k}: {len(rs)}")
    checks["mix 3x3000"] = all(len(MIX[a]) == 3000 for a in (0, 1, 2))
    checks["taud 2x1000"] = all(len(TAUD[a]) == 1000 for a in (0, 1))

    def tid(nm):
        return [t for t in range(T) if name[t] == nm][0]
    M0 = 0
    M1 = {c: tid(f"M1_c{c:g}") for c in CN}
    M1_10 = M1[0.10]
    nulls = [M0] + [M1[c] for c in CN]
    S20, S30, S1 = tid("M2_c0.1_t2.40889"), tid("M2_c0.1_t3.34476"), tid("M2_c0.1_t1")
    tau_nodes = obs["tau_inversion"]["set_years"]
    assert len(tau_nodes) == 11

    def col(t, g, k, key, sub=None, j=None):
        out = []
        for x in R[(t, g, k)]:
            v = x[key] if sub is None else (x[sub][key] if x[sub] is not None else None)
            if j is not None:
                v = v[j]
            out.append(v)
        return out

    # ---------------------------------------------------------------- thresholds (section 4)
    th = {}
    th["c21"] = max(q95(col(t, g, 0, "lam21")) for t in nulls for g in (0, 1))
    th["c10"] = max(q95(col(M0, g, 0, "lam10")) for g in (0, 1))
    up_truths = [[t for t in range(T) if tkind[t] == "M2" and tdel[t] >= d0 - 1e-12] for d0 in D0]
    th["cup"] = [max(q95(col(t, g, 0, "lup", j=j)) for t in up_truths[j] for g in (0, 1)) for j in range(4)]
    tau_truths = [None] + [[t for t in range(T) if tkind[t] == "M2" and close(ttau[t], tau_nodes[j], 1e-9)
                            and any(close(tc[t], c) for c in CN)] for j in range(1, 11)]
    th["ctau"] = [th["c21"]] + [max(q95(col(t, g, 0, "ltau", j=j)) for t in tau_truths[j] for g in (0, 1))
                                for j in range(1, 11)]
    ref = cal["thresholds"]
    for key in ("c21", "c10"):
        if not close(th[key], ref[key], 1e-12):
            mism.append(f"threshold {key}: {ref[key]} vs {th[key]}")
    for key in ("cup", "ctau"):
        for j, (a, b) in enumerate(zip(ref[key], th[key])):
            if not close(a, b, 1e-12):
                mism.append(f"threshold {key}[{j}]: {a} vs {b}")
    # lag 2 and eras: nulls among the rows that carry the block
    sub_th = {}
    for blk in ("d2", "fac", "mag"):
        nl = [t for t in nulls if R[(t, 0, 0)][0][blk] is not None]
        c21 = max(q95(col(t, g, 0, "lam21", sub=blk)) for t in nl for g in (0, 1))
        c10 = max(q95(col(M0, g, 0, "lam10", sub=blk)) for g in (0, 1))
        sub_th[blk] = dict(c21=c21, c10=c10, nulls=[name[t] for t in nl])
        refb = cal[{"d2": "thresholds_d2", "fac": "thresholds_fac", "mag": "thresholds_mag"}[blk]]
        for key in ("c21", "c10"):
            if not close(refb[key], sub_th[blk][key], 1e-12):
                mism.append(f"threshold {blk} {key}: {refb[key]} vs {sub_th[blk][key]}")

    # ---------------------------------------------------------------- verification counts per truth and generator
    def cascade(lup, cup):
        rej = [lup[j] > cup[j] for j in range(4)]
        return [all(rej[j:]) for j in range(4)]

    ver = {}
    for t in range(T):
        for g in (0, 1):
            rs = R[(t, g, 1)]
            c = dict(
                bf21_f=sum(x["bf21"] > 1 for x in rs), bf21_a=sum(x["bf21"] < -1 for x in rs),
                bf10_f=sum(x["bf10"] > 1 for x in rs), bf10_a=sum(x["bf10"] < -1 for x in rs),
                lam21=sum(x["lam21"] > th["c21"] for x in rs), lam10=sum(x["lam10"] > th["c10"] for x in rs),
                o2=[sum(cascade(x["lup"], th["cup"])[j] for x in rs) for j in range(4)],
                tex=[sum((x["lam21"] if j == 0 else x["ltau"][j]) > th["ctau"][j] for x in rs) for j in range(11)])
            ver[(t, g)] = c
            refc = cal["truths"][name[t]][f"G{g + 1}"]
            pairs = [("bf21_f", refc["log10_BF21"]["favour"]["k"]), ("bf21_a", refc["log10_BF21"]["against"]["k"]),
                     ("bf10_f", refc["log10_BF10"]["favour"]["k"]), ("bf10_a", refc["log10_BF10"]["against"]["k"]),
                     ("lam21", refc["lam21_reject"]["k"]), ("lam10", refc["lam10_reject"]["k"])]
            for key, kk in pairs:
                if c[key] != kk:
                    mism.append(f"{name[t]} G{g + 1} {key}: {kk} vs {c[key]}")
            for j in range(4):
                if c["o2"][j] != refc["o2_reject"][j]["k"]:
                    mism.append(f"{name[t]} G{g + 1} o2[{j}]: {refc['o2_reject'][j]['k']} vs {c['o2'][j]}")
            for j in range(11):
                if c["tex"][j] != refc["tau_excluded"][j]["k"]:
                    mism.append(f"{name[t]} G{g + 1} tex[{j}]: {refc['tau_excluded'][j]['k']} vs {c['tex'][j]}")
            if any(not close(x["ltau"][0], x["lam21"], 1e-12) for x in rs):
                mism.append(f"{name[t]} G{g + 1}: ltau[0] != lam21")

    def lo(k):
        return wilson(k, 1000)[0]

    both = (0, 1)
    fl = {}
    # BF21 / BF10 (section 6) and Lambda (section 4); "raw" = counts only; G2 realisation reported separately
    fl["bf21_favour_cal"] = all(ver[(t, g)]["bf21_f"] <= FP for t in nulls for g in both)
    # criteria that need M2 at delta = 20 % are closed when it is not realised (dynamic role) in G2 (section 5)
    fl["bf21_against_cal_counts"] = all(ver[(S20, g)]["bf21_a"] <= FP for g in both)
    fl["bf21_power_counts"] = all(lo(ver[(S20, g)]["bf21_f"]) >= 0.80 for g in both)
    fl["bf21_against_cal"] = fl["bf21_against_cal_counts"] and real_dyn[S20]
    fl["bf21_power"] = fl["bf21_power_counts"] and real_dyn[S20]
    fl["bf10_favour_cal"] = all(ver[(M0, g)]["bf10_f"] <= FP for g in both)
    fl["bf10_against_cal"] = all(ver[(M1_10, g)]["bf10_a"] <= FP for g in both)
    fl["bf10_power"] = all(lo(ver[(M1_10, g)]["bf10_f"]) >= 0.80 for g in both)
    fl["lam21_cal"] = all(ver[(t, g)]["lam21"] <= FP for t in nulls for g in both)
    fl["lam21_power"] = all(lo(ver[(s, g)]["lam21"]) >= 0.80 for s in (S20, S30) for g in both)
    fl["lam10_cal"] = all(ver[(M0, g)]["lam10"] <= FP for g in both)
    fl["lam10_power"] = all(lo(ver[(M1_10, g)]["lam10"]) >= 0.80 for g in both)
    # O2
    o2_ver = [all(ver[(t, g)]["o2"][j] <= FP for t in up_truths[j] for g in both) for j in range(4)]
    o2_real = [all(real_dyn[t] for t in up_truths[j]) for j in range(4)]
    fl["o2_delta0_calibrated"] = [o2_ver[j] and o2_real[j] for j in range(4)]
    fl["o2_power_m1"] = all(lo(ver[(M1_10, g)]["o2"][1]) >= 0.80 for g in both)
    fl["o2_passed"] = all(fl["o2_delta0_calibrated"]) and fl["o2_power_m1"]
    for key in ("bf21_favour_cal", "bf21_against_cal", "bf21_power", "bf10_favour_cal", "bf10_against_cal", "bf10_power",
                "lam21_cal", "lam21_power", "lam10_cal", "lam10_power", "o2_delta0_calibrated", "o2_power_m1", "o2_passed"):
        if fl[key] != cal["flags"][key]:
            mism.append(f"flag {key}: {cal['flags'][key]} vs {fl[key]}")
    realisation_needed = dict(
        form2_nulls_dyn=all(real_dyn[t] for t in nulls), S20_dyn=real_dyn[S20], S30_dyn=real_dyn[S30], S1_dyn=real_dyn[S1],
        M1_10_amp=real_amp[M1_10])

    # lag 2 and eras flags
    for blk in ("d2", "fac", "mag"):
        st = sub_th[blk]
        alt = [S20, S30] if blk == "d2" else [S20]

        def cnt(t, g, key, op):
            rs = R[(t, g, 1)]
            vals = [x[blk] for x in rs]
            if key == "bf21":
                v = [y["bf"]["log10_BF21"] for y in vals]
            elif key == "bf10":
                v = [y["bf"]["log10_BF10"] for y in vals]
            else:
                v = [y[key] for y in vals]
            if op == "f":
                return sum(a > 1 for a in v)
            if op == "a":
                return sum(a < -1 for a in v)
            return sum(a > st["c21" if key == "lam21" else "c10"] for a in v)
        nl = [t for t in nulls if R[(t, 0, 1)][0][blk] is not None]
        f2 = {}
        f2["bf21_favour_cal"] = all(cnt(t, g, "bf21", "f") <= FP for t in nl for g in both)
        f2["bf21_against_cal"] = all(cnt(S20, g, "bf21", "a") <= FP for g in both) and real_dyn[S20]
        f2["bf21_power"] = all(lo(cnt(S20, g, "bf21", "f")) >= 0.80 for g in both) and real_dyn[S20]
        f2["counts_bf21_power_without_realisation"] = all(lo(cnt(S20, g, "bf21", "f")) >= 0.80 for g in both)
        f2["bf10_favour_cal"] = all(cnt(M0, g, "bf10", "f") <= FP for g in both)
        f2["bf10_against_cal"] = all(cnt(M1_10, g, "bf10", "a") <= FP for g in both)
        f2["bf10_power"] = all(lo(cnt(M1_10, g, "bf10", "f")) >= 0.80 for g in both)
        f2["lam21_cal"] = all(cnt(t, g, "lam21", "r") <= FP for t in nl for g in both)
        f2["lam21_power"] = all(lo(cnt(s, g, "lam21", "r")) >= 0.80 for s in alt for g in both)
        f2["lam10_cal"] = all(cnt(M0, g, "lam10", "r") <= FP for g in both)
        f2["lam10_power"] = all(lo(cnt(M1_10, g, "lam10", "r")) >= 0.80 for g in both)
        for key, v in f2.items():
            if key.startswith("counts_"):
                continue
            if cal["flags"].get(f"{blk}_{key}") != v:
                mism.append(f"flag {blk}_{key}: {cal['flags'].get(blk + '_' + key)} vs {v}")
        fl[blk] = f2

    # ---------------------------------------------------------------- O3 Bayesian and by inversion (sections 4 and 7)
    def bayes_ident(x):
        tq = x["tau"]
        w = all(math.log10(tq[p]["q"][2] / tq[p]["q"][0]) <= 0.5 * 0.9 * math.log10(b / a)
                for p, (a, b) in PRIORS.items())
        m = all(abs(math.log10(tq[p]["q"][1]) - math.log10(tq["primary"]["q"][1])) <= 0.15 for p in ("short", "long", "wide"))
        return w and m and (x["ab"] is False)

    def inv_set(x):
        return [j for j in range(11) if ((x["lam21"] if j == 0 else x["ltau"][j]) <= th["ctau"][j])]

    def inv_ident(x):
        if not x["lam21"] > th["c21"]:
            return False
        s = inv_set(x)
        if not s or s != list(range(s[0], s[-1] + 1)):
            return False
        lo_, hi_ = tau_nodes[s[0]], tau_nodes[s[-1]]
        return 0.5 <= lo_ and hi_ <= 5.0 and x["ab"] is False

    o3 = {}
    jtrue = {S20: 6, S30: 8, S1: 4}
    for s in (S20, S30, S1):
        for g in both:
            rs = R[(s, g, 1)]
            if any(x["ab"] is None for x in rs):
                mism.append(f"profile (a,b) missing in {name[s]} G{g + 1}")
            jb = [x for x in rs if x["bf21"] > 1 and bayes_ident(x)]
            cb = sum(x["tau"]["primary"]["q"][0] <= ttau[s] <= x["tau"]["primary"]["q"][2] for x in jb)
            ji = [x for x in rs if inv_ident(x)]
            ci = sum(jtrue[s] in inv_set(x) for x in ji)
            cov_all_inv = sum(jtrue[s] in inv_set(x) for x in rs)
            o3[f"{name[s]} G{g + 1}"] = dict(bayes_joint=len(jb), bayes_cov=cb, inv_joint=len(ji), inv_cov=ci,
                                             inv_cov_before=cov_all_inv)
            rb = cal["o3_bayes"][name[s]][f"G{g + 1}"]
            ri = cal["o3_inversion"][name[s]][f"G{g + 1}"]
            if rb["joint"] != len(jb) or rb["coverage_identified"] != cb:
                mism.append(f"O3 bayes {name[s]} G{g + 1}: {rb['joint']}/{rb['coverage_identified']} vs {len(jb)}/{cb}")
            if ri["joint"] != len(ji) or ri["coverage_identified"] != ci:
                mism.append(f"O3 inv {name[s]} G{g + 1}: {ri['joint']}/{ri['coverage_identified']} vs {len(ji)}/{ci}")
            if ri["coverage_before_selection"]["k"] != cov_all_inv:
                mism.append(f"O3 inv cov before {name[s]} G{g + 1}: {ri['coverage_before_selection']['k']} vs {cov_all_inv}")
    o3_bayes_passed = all(lo(v["bayes_joint"]) >= 0.8 for v in o3.values())
    o3_inv_passed = all(lo(v["inv_joint"]) >= 0.8 for v in o3.values())
    if o3_bayes_passed != cal["o3_bayes"]["passed"] if "passed" in cal["o3_bayes"] else False:
        mism.append("O3 bayes passed")
    if o3_inv_passed != cal["o3_inversion"]["passed"]:
        mism.append("O3 inversion passed")
    # node verification of the inversion
    nodes = []
    for j in range(11):
        tt = nulls[1:] if j == 0 else tau_truths[j]
        vok = all(ver[(t, g)]["tex"][j] <= FP for t in tt for g in both)
        rok = all(real_dyn[t] for t in tt)
        nodes.append(dict(tau=tau_nodes[j], verif_ok=vok, realized_g2=rok, calibrated=vok and rok,
                          max_excl=max(ver[(t, g)]["tex"][j] for t in tt for g in both)))
        if nodes[-1]["calibrated"] != cal["o3_inversion"]["nodes"][j]["calibrated"]:
            mism.append(f"inversion node {j}: {cal['o3_inversion']['nodes'][j]['calibrated']} vs {nodes[-1]['calibrated']}")

    # ---------------------------------------------------------------- observed (sections 4, 6, 7)
    bf = obs["bf"]["primary/primary"]
    b21, b10 = bf["log10_BF21"], bf["log10_BF10"]
    if b21 > 1:
        r21 = "favore a M2" if fl["bf21_favour_cal"] and realisation_needed["form2_nulls_dyn"] else "favore apparente a M2, non calibrato"
    elif b21 < -1:
        r21 = "favore a M1" if fl["bf21_against_cal"] else "favore apparente a M1, non calibrato"
    else:
        r21 = "evidenza non decisiva" + ("" if fl["bf21_power"] else "; non decidibile per potenza")
    if b10 > 1:
        r10 = "favore a M1 su M0" if fl["bf10_favour_cal"] else "favore apparente a M1, non calibrato"
    elif b10 < -1:
        r10 = "favore a M0" if fl["bf10_against_cal"] else "favore apparente a M0, non calibrato"
    else:
        r10 = "evidenza non decisiva" + ("" if fl["bf10_power"] else "; non decidibile per potenza")
    L21, L10 = obs["lambda21"], obs["lambda10"]
    rl21 = ("non calibrato" if not fl["lam21_cal"] else
            ("forma 2 preferita" if L21 > th["c21"] else
             "nessun rifiuto" + ("; al livello rilevabile" if fl["lam21_power"] else "; non decidibile per potenza")))
    rl10 = ("non calibrato" if not fl["lam10_cal"] else
            ("forma 1 preferita a M0" if L10 > th["c10"] else
             "nessun rifiuto" + ("; al livello rilevabile" if fl["lam10_power"] else "; non decidibile per potenza")))
    o2_obs = cascade(obs["lambda_up"], th["cup"])
    if o2_obs != obs["O2"]["rejected"]:
        mism.append(f"O2 observed rejections: {obs['O2']['rejected']} vs {o2_obs}")
    rejected = [j for j in range(4) if o2_obs[j]]
    dup = None
    if rejected:
        j0 = rejected[0]
        if all(fl["o2_delta0_calibrated"][j] for j in range(j0, 4)):
            dup = D0[j0]
    if dup != obs["O2"]["delta_up"]:
        mism.append(f"O2 delta_up: {obs['O2']['delta_up']} vs {dup}")
    # tau on observed
    tq = obs["tau"]
    width_ok = {p: math.log10(tq[p]["q"][2] / tq[p]["q"][0]) <= 0.45 * math.log10(b / a) for p, (a, b) in PRIORS.items()}
    med_ok = {p: abs(math.log10(tq[p]["q"][1]) - math.log10(tq["primary"]["q"][1])) <= 0.15 for p in ("short", "long", "wide")}
    if width_ok != obs["tau_identification_bayes"]["width_ok"] or med_ok != obs["tau_identification_bayes"]["median_ok"]:
        mism.append(f"tau bayes identification: {width_ok} {med_ok}")
    sobs = [j for j in range(11) if ((L21 if j == 0 else obs["lambda_tau"][j]) <= th["ctau"][j])]
    if sobs != obs["tau_inversion"]["set"]:
        mism.append(f"inversion set observed: {obs['tau_inversion']['set']} vs {sobs}")
    # BIC
    n = 127
    dbic10 = -L10 + math.log(n)
    dbic21 = -L21 + math.log(n)
    if not (close(dbic10, obs["BIC"]["dBIC_M1_M0"]) and close(dbic21, obs["BIC"]["dBIC_M2_M1"])):
        mism.append("BIC")
    # readings in the summary
    readings = dict(bf21=r21, bf10=r10, lambda21=rl21, lambda10=rl10)
    for key, frag in (("bf21", r21), ("bf10", r10.split(";")[0] if b10 > 1 or b10 < -1 else "evidenza non decisiva")):
        if frag.split(",")[0] not in summ["readings"][key]:
            mism.append(f"reading {key}: '{summ['readings'][key]}' vs '{frag}'")
    if (not fl["bf10_power"]) and "non decidibile per potenza" not in summ["readings"]["bf10"]:
        mism.append("reading bf10 power")
    for key, frag in (("lambda21", rl21), ("lambda10", rl10)):
        a = summ["readings"][key].replace(" ;", ";")
        if frag.split(";")[0] not in a or (frag.split(";")[-1].strip() not in a):
            mism.append(f"reading {key}: '{summ['readings'][key]}' vs '{frag}'")

    # ---------------------------------------------------------------- reliability (section 8)
    rel = {}
    for a, key in ((0, "model_form"), (1, "G1"), (2, "G2")):
        rows = MIX[a]
        brier = float(np.mean([sum((P[i] - (1.0 if m == i else 0.0)) ** 2 for i in range(3)) for m, P in rows]))
        rel[key] = dict(brier=brier, classes={})
        if not close(brier, cal["reliability"][key]["brier"], 1e-12):
            mism.append(f"Brier {key}: {cal['reliability'][key]['brier']} vs {brier}")
        for i, mn in enumerate(("M0", "M1", "M2")):
            cls = []
            for b_ in range(10):
                sel = [(P[i], m == i) for m, P in rows if (b_ / 10 <= P[i] < (b_ + 1) / 10) or (b_ == 9 and P[i] == 1.0)]
                nn = len(sel)
                cls.append(dict(n=nn, mean_pred=float(np.mean([p for p, _ in sel])) if nn else None,
                                true_freq=(sum(h for _, h in sel) / nn) if nn else None))
            rel[key]["classes"][mn] = cls
            refm = cal["reliability"][key]["models"][mn]["classes"]
            refd = {c_["cls"]: c_ for c_ in refm}
            for b_, c_ in enumerate(cls):
                lab = f"{b_ / 10:.1f}-{(b_ + 1) / 10:.1f}"
                rr = refd.get(lab)
                if rr is None:
                    if c_["n"]:
                        mism.append(f"reliability {key} {mn} {lab}: missing class with n={c_['n']}")
                    continue
                if rr["n"] != c_["n"] or (c_["n"] and abs(rr["true_freq"] - c_["true_freq"]) > 1e-12):
                    mism.append(f"reliability {key} {mn} {lab}: n {rr['n']} vs {c_['n']}")

    # ---------------------------------------------------------------- tau_d = 10 yr secondary (section 5)
    taud = {}
    for a, nm in ((0, "M0"), (1, "M1_c0.1")):
        v = TAUD[a]
        c = dict(bf21_favour=sum(x[0] > 1 for x in v), bf10_favour=sum(x[1] > 1 for x in v),
                 lam21_reject=sum(x[2] > th["c21"] for x in v), lam10_reject=sum(x[3] > th["c10"] for x in v))
        taud[nm] = c
        for key, kk in c.items():
            if cal["taud_secondary"][nm][key]["k"] != kk:
                mism.append(f"taud {nm} {key}: {cal['taud_secondary'][nm][key]['k']} vs {kk}")

    # ---------------------------------------------------------------- report
    tab = {}
    for t in nulls + [S1, S20, S30]:
        for g in both:
            v = ver[(t, g)]
            tab[f"{name[t]} G{g + 1}"] = dict(bf21_gt1=v["bf21_f"], bf21_lt_m1=v["bf21_a"], bf10_gt1=v["bf10_f"],
                                              bf10_lt_m1=v["bf10_a"], lam21_rej=v["lam21"], lam10_rej=v["lam10"],
                                              o2_rej=v["o2"], realized_dyn=real_dyn[t], realized_amp=real_amp[t])
    out = dict(
        checks=checks, all_checks_ok=all(checks.values()), mismatches=mism, n_mismatches=len(mism), notes=notes,
        thresholds=th, sub_thresholds=sub_th, flags=fl, realisation_needed=realisation_needed,
        realized_dyn_false=[name[t] for t in range(T) if not real_dyn[t]],
        observed=dict(log10_BF21=b21, log10_BF10=b10, Lambda21=L21, Lambda10=L10, Lambda_up=obs["lambda_up"],
                      O2_rejected=o2_obs, delta_up=dup, inversion_set=sobs, width_ok=width_ok, median_ok=med_ok,
                      ab_touches=obs["ab_touches"], dBIC_M1_M0=dbic10, dBIC_M2_M1=dbic21, P=obs["P"]["primary/primary"]),
        readings=readings, o3=o3, o3_bayes_passed=o3_bayes_passed, o3_inversion_passed=o3_inv_passed,
        inversion_nodes=nodes, table=tab, reliability_brier={k: v["brier"] for k, v in rel.items()}, taud=taud)
    (HERE / "RICONTEGGIO_AL_CLAUDE.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(dict(checks_ok=out["all_checks_ok"], n_mismatches=len(mism), mismatches=mism[:40], notes=notes,
                          thresholds=th, readings=readings, o3_bayes_passed=o3_bayes_passed,
                          o3_inversion_passed=o3_inv_passed, realisation_needed=realisation_needed),
                     indent=1, ensure_ascii=False))
    for k, v in tab.items():
        print(k, v)
    for k, v in o3.items():
        print("O3", k, v)


if __name__ == "__main__":
    main()
