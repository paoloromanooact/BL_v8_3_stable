#!/usr/bin/env python3
"""Equation (8), protocol E1: region-level efficiency, our e_i against ARISE v4.0 and Yeates 2020.

Run from the BL repository root.
  selftest                       synthetic bipoles and bootstrap checks only (no catalogue value is read)
  freeze --approval "<text>"     write the E1 receipt (protocol, code, P0 receipts and input fingerprints)
  run                            compute E1_PAIRS.csv, E1_SUMMARY.json and the run receipt (one run only)

Pairs come from the frozen P0 products (docs/PROTOCOL_EQ8_ARISE_MATCH_P0.md). Docs: docs/PROTOCOL_EQ8_ARISE_EFFICIENCY_E1.md.
"""

import argparse
import json
from pathlib import Path
import re
import sys
import zipfile

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_arise_match_p0 as P0  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_ARISE_EFFICIENCY_E1.md")
OUT = Path("results/EQ8_HMI/ARISE_E1")
RECEIPT = OUT / "FREEZE_E1.json"
P0_RUN = P0.OUT / "RUN_RECEIPT_P0.json"
SEED = 37_500_000
N_BOOT = 2000
BLOCK = 12
MIN_ROWS = 30
R_REF = 6.96e10        # cm, RSUN_REF of our d_cm
R_ARISE = 6.955e10     # cm, ARparameters.py:11
R_YEATES = 6.96e10     # cm, not documented in the file (scale only)
COVERAGE_T0 = {"low": 0.634, "mid": 0.545, "high": 0.528}  # P0, theta_max 4 deg (MATCH_SUMMARY.json)
ARISE_VALUES = {"A": "CR", "B": "Label", "G": "lat", "H": "lon", "K": "flux_pos", "L": "flux_neg",
                "N": "Di", "P": "Di_bmr"}
ARISE_VALUE_HEADER = ["CR", "Label", "Lat(whole)", "Lon(whole)", "Flux(pos, Mx)", "Flux(neg, Mx)", "Di (G)", "Di_bmr(G)"]
CYCLE_SIGN = {24: 1.0, 25: -1.0}
COMPARISONS = ("A_map", "A_bmr", "Y_map", "Y_bmr")


# ----------------------------------------------------------------------------- readers

def read_arise_values(path=P0.ARISE_MAIN):
    """Like P0.read_arise, extended to the flux and initial-dipole columns K, L, N, P (opened only after the freeze)."""
    with zipfile.ZipFile(path) as z:
        strings = [re.sub(r"<[^>]+>", "", s) for s in
                   re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", sheet, re.S):
        values = {}
        for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            if ref not in ARISE_VALUES:
                continue
            v = re.search(r"<v>(.*?)</v>", body or "")
            v = v.group(1) if v else None
            values[ARISE_VALUES[ref]] = strings[int(v)] if v is not None and 't="s"' in attrs else v
        rows.append(values)
    header = [rows[1].get(k) for k in ARISE_VALUES.values()]
    if header != ARISE_VALUE_HEADER:
        raise ValueError(f"Unexpected ARISE header {header}")
    frame = pd.DataFrame(rows[2:]).astype({"CR": int, "Label": int, "lat": float, "lon": float, "flux_pos": float,
                                            "flux_neg": float, "Di": float, "Di_bmr": float})
    return frame


def read_yeates_values():
    if P0.sha(P0.YEATES) != P0.YEATES_SHA:
        raise ValueError("Yeates 2020 file differs from the registered copy")
    return pd.read_csv(P0.YEATES, sep=r"\s+", skiprows=8, header=None, usecols=[0, 5, 7, 10],
                       names=["HARPNUM", "flux_y", "D_y", "Dbmr_y"])


def verify_p0():
    run = json.loads(P0_RUN.read_text())
    if run["freeze_receipt_sha256"] != P0.sha(P0.RECEIPT):
        raise SystemExit("E1 refused: P0 run receipt does not match the P0 freeze receipt")
    for name, digest in run["products"].items():
        if P0.sha(P0.OUT / name) != digest:
            raise SystemExit(f"E1 refused: P0 product {name} differs from its run receipt")
    frozen = json.loads(P0.RECEIPT.read_text())["sha256"]
    for path in (P0.ARISE_MAIN, P0.YEATES, P0.CATALOG, P0.ROWS_R1, Path("scripts/eq8_arise_match_p0.py")):
        if frozen.get(str(path)) != P0.sha(path):
            raise SystemExit(f"E1 refused: {path} differs from the input frozen by P0")


# ----------------------------------------------------------------------------- efficiencies

def efficiency(sigma, D, phi, r_flux):
    """e = sigma 8 pi R_flux^2 R_ref D / (3 Phi), in Mm (D in G, Phi in Mx = G cm^2)."""
    return sigma * 8 * np.pi * r_flux**2 * R_REF * D / (3 * phi) / 1e8


# ----------------------------------------------------------------------------- statistics

def ranks(x, w=None):
    """Mid-ranks normalised to (0, 1]; with weights, weighted mid-ranks (sum of weights below + half of the ties)."""
    x = np.asarray(x, float)
    if w is None:
        return stats.rankdata(x) / len(x)
    order = np.argsort(x, kind="mergesort")
    xs, ws = x[order], np.asarray(w, float)[order]
    cum = np.cumsum(ws)
    out = np.empty(len(x))
    start = 0
    while start < len(xs):
        end = start
        while end + 1 < len(xs) and xs[end + 1] == xs[start]:
            end += 1
        below = cum[start - 1] if start else 0.0
        out[order[start:end + 1]] = below + 0.5 * ws[start:end + 1].sum()
        start = end + 1
    return out / cum[-1]


def weighted_pearson(a, b, w):
    w = w / w.sum()
    ma, mb = (w * a).sum(), (w * b).sum()
    cov = (w * (a - ma) * (b - mb)).sum()
    return cov / np.sqrt((w * (a - ma) ** 2).sum() * (w * (b - mb) ** 2).sum())


def spearman(df, x, y, w=None):
    if len(df) < MIN_ROWS:
        return np.nan
    if w is None:
        return float(stats.spearmanr(df[x], df[y]).statistic)
    ww = df[w].to_numpy()
    return float(weighted_pearson(ranks(df[x], ww), ranks(df[y], ww), ww))


def sign_agreement(df, x, y):
    keep = (df[x] != 0) & (df[y] != 0)
    return float((np.sign(df[x][keep]) == np.sign(df[y][keep])).mean()) if keep.sum() >= MIN_ROWS else np.nan


def block_indices(cr, rng):
    """Moving blocks of BLOCK consecutive CR on the full CR grid (empty CR included); rows of the drawn CR."""
    grid = np.arange(cr.min(), cr.max() + 1)
    n_blocks = int(np.ceil(len(grid) / BLOCK))
    starts = rng.integers(0, len(grid) - BLOCK + 1, size=n_blocks)
    by_cr = pd.Series(np.arange(len(cr))).groupby(cr).apply(np.asarray).to_dict()
    picked = [by_cr.get(c, np.empty(0, int)) for s in starts for c in grid[s:s + BLOCK]]
    return np.concatenate(picked).astype(int)


def bootstrap(df, statistic, k):
    """Percentile 95 % interval and the replicate values; degenerate replicates are dropped and counted."""
    rng = np.random.default_rng(SEED + 100 * k)
    cr = df.cr.to_numpy()
    if len(df) == 0 or cr.max() - cr.min() + 1 < BLOCK:
        return np.empty((0,)), N_BOOT  # empty sample or fewer than BLOCK CR: not evaluable (Codex, 15/12)
    values, degenerate = [], 0
    for _ in range(N_BOOT):
        idx = block_indices(cr, rng)
        sample = df.iloc[idx].reset_index(drop=True)
        v = statistic(sample) if len(sample) >= MIN_ROWS else None
        if v is None or not np.all(np.isfinite(v)):
            degenerate += 1
            continue
        values.append(v)
    values = np.asarray(values, float)
    return values, degenerate


def interval(values, level=.95):
    """Percentile interval; None when the bootstrap has no valid replicate ('non valutabile')."""
    if len(values) == 0:
        return None
    a = (1 - level) / 2
    return np.quantile(values, [a, 1 - a], axis=0).tolist()


def dependence(df, e_other, absolute=False):
    """Signed rank discordance u (or |u|, descriptive) on standardised |R7| and T0 with cycle x hemisphere fixed
    effects; returns the two slopes."""
    if len(df) < MIN_ROWS:
        return np.full(2, np.nan)  # empty or too small sample: degenerate (Codex, 15/12)
    u = ranks(df[e_other]) - ranks(df.e_ours)
    if absolute:
        u = np.abs(u)
    cells = pd.get_dummies(df.cycle.astype(str) + df.hemisphere).to_numpy(float)
    X = np.column_stack([df.abs_r7_std, df.t0_std, cells])
    if not np.isfinite(X).all() or np.linalg.matrix_rank(X) < X.shape[1]:
        return np.full(2, np.nan)  # rank-deficient replicate: degenerate (Codex, 15/12)
    b, *_ = np.linalg.lstsq(X, u, rcond=None)
    return b[:2]


# ----------------------------------------------------------------------------- run

def build_pairs():
    r1 = pd.read_csv(P0.ROWS_R1, usecols=["HARPNUM", "T_REC", "response_e_mm", "cycle", "hemisphere", "cr", "T0", "R7"])
    table = pd.read_csv(P0.OUT / "MATCH_TABLE_HARP.csv", usecols=["HARPNUM", "T_REC", "class", "arise_CR", "arise_Label"])
    df = r1.merge(table, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one").rename(columns={"response_e_mm": "e_ours"})
    df["sigma"] = df.cycle.map(CYCLE_SIGN)
    arise = read_arise_values().rename(columns={"CR": "arise_CR", "Label": "arise_Label"})
    df = df.merge(arise[["arise_CR", "arise_Label", "flux_pos", "flux_neg", "Di", "Di_bmr"]],
                  on=["arise_CR", "arise_Label"], how="left", validate="many_to_one")
    phi_a = df.flux_pos + df.flux_neg.abs()
    df["e_A_map"] = efficiency(df.sigma, df.Di, phi_a, R_ARISE)
    df["e_A_bmr"] = efficiency(df.sigma, df.Di_bmr, phi_a, R_ARISE)
    y = read_yeates_values()
    df["in_yeates"] = df.HARPNUM.isin(y.HARPNUM)
    df = df.merge(y, on="HARPNUM", how="left", validate="many_to_one")
    df["e_Y_map"] = efficiency(df.sigma, df.D_y, df.flux_y, R_YEATES)
    df["e_Y_bmr"] = efficiency(df.sigma, df.Dbmr_y, df.flux_y, R_YEATES)
    in_perimeter = df["class"].notna()
    df["t0_tercile"] = pd.qcut(df.T0.where(in_perimeter), 3, labels=["low", "mid", "high"])
    df["r7_tercile"] = pd.qcut(df.R7.where(in_perimeter), 3, labels=["low", "mid", "high"])
    df["weight_t0"] = 1.0 / df.t0_tercile.map(COVERAGE_T0).astype(float)
    return df


EXPECTED_CELLS = {"A": {"24N", "24S", "25N", "25S"}, "Y": {"24N", "24S"}}


def subsets(df):
    """E1-A: R1 regions with a net P0 pair. E1-Y: R1 regions of cycle 24 whose HARPNUM is in Yeates 2020 (presence of
    the key, not of the values). Efficiencies outside the admitted pairs are set to NaN for the export."""
    a = df["class"].eq("net")
    y = df.cycle.eq(24) & df.in_yeates
    for c in ("e_A_map", "e_A_bmr"):
        df[c] = df[c].where(a)
    for c in ("e_Y_map", "e_Y_bmr"):
        df[c] = df[c].where(y)
    sets = {}
    for name, mask in (("A_map", a), ("A_bmr", a), ("Y_map", y), ("Y_bmr", y)):
        t = df[mask].copy()
        t["abs_r7_std"] = (t.R7.abs() - t.R7.abs().mean()) / t.R7.abs().std()
        t["t0_std"] = (t.T0 - t.T0.mean()) / t.T0.std()
        sets[name] = t
    return sets, int((df.cycle.eq(25) & df.in_yeates).sum())


def sign_check(s, e, c, expected):
    out, verdicts = {}, []
    groups = dict(list(s.groupby(s.cycle.astype(str) + s.hemisphere)))
    for j, cell in enumerate(sorted(expected)):
        g = groups.get(cell)
        if g is None or len(g) < MIN_ROWS:
            out[cell] = dict(n=0 if g is None else len(g), status="cella assente o troppo piccola")
            verdicts.append("inconclusive")
            continue
        zeros = int(((g[e] == 0) | (g.e_ours == 0)).sum())
        vals, deg = bootstrap(g.reset_index(drop=True), lambda x: sign_agreement(x, e, "e_ours"), 40 + 4 * c + j)
        iv = interval(vals)
        out[cell] = dict(n=len(g), zeros=zeros, agreement=sign_agreement(g, e, "e_ours"), interval=iv, degenerate=deg)
        verdicts.append("inconclusive" if iv is None else "pass" if iv[0] > .5 else "fail" if iv[1] < .5 else "inconclusive")
    extra = sorted(set(groups) - set(expected))
    status = "fallito" if "fail" in verdicts else "superato" if all(v == "pass" for v in verdicts) else "inconclusivo"
    return dict(cells=out, unexpected_cells=extra, status=status)


def compare(s, e, k, name):
    rec = dict(n=len(s), sign=sign_check(s, e, k, EXPECTED_CELLS[name[0]]))
    rho_vals, deg = bootstrap(s, lambda x: spearman(x, e, "e_ours"), k)
    rec["spearman"] = dict(value=spearman(s, e, "e_ours"), interval=interval(rho_vals), degenerate=deg)
    rec["sign_overall"] = sign_agreement(s, e, "e_ours")
    rec["scale"] = dict(theil_sen=float(stats.theilslopes(s[e], s.e_ours)[0]),
                        median_abs_ratio=float(s[e].abs().median() / s.e_ours.abs().median()))
    iv = rec["spearman"]["interval"]
    rec["concordance"] = ("non valutabile" if iv is None else "buona" if iv[0] >= .6 else "moderata" if iv[0] >= .3
                          else "concordanza moderata non dimostrata")
    b = dependence(s, e)
    b_vals, deg_b = bootstrap(s, lambda x: dependence(x, e), 20 + k)
    evaluable = bool(len(b_vals) > 2 and np.all(np.isfinite(b)))
    W = p = None
    if evaluable:
        V = np.cov(b_vals.T)
        evaluable = bool(np.all(np.isfinite(V)) and np.linalg.cond(V) <= 1e12)
    if evaluable:
        W = float(b @ np.linalg.solve(V, b))
        centred = b_vals - b
        W_star = np.einsum("ij,ij->i", centred, np.linalg.solve(V, centred.T).T)
        p = float((W_star >= W).mean())
    rec["dependence"] = dict(slopes={"abs_R7": float(b[0]), "T0": float(b[1])},
                             intervals_97_5=None if not len(b_vals) else
                             {"abs_R7": interval(b_vals[:, 0], .975), "T0": interval(b_vals[:, 1], .975)},
                             wald=W, p=p, evaluable=evaluable, degenerate=deg_b)
    if name == "A_map":
        rec["dependence"]["reading"] = ("non valutabile" if not evaluable else
                                        "discordanza associata a |Ṫ| o T rilevata" if p < .05 else "non rilevata")
        w_vals, deg_w = bootstrap(s, lambda x: spearman(x, e, "e_ours", "weight_t0"), 30)
        rec["spearman_weighted_t0"] = dict(value=spearman(s, e, "e_ours", "weight_t0"), interval=interval(w_vals),
                                           degenerate=deg_w)
    ba = dependence(s, e, absolute=True)
    ba_vals, deg_a = bootstrap(s, lambda x: dependence(x, e, absolute=True), 60 + k)
    rec["dependence_abs_u_descriptive"] = dict(slopes={"abs_R7": float(ba[0]), "T0": float(ba[1])},
                                               intervals_95=None if not len(ba_vals) else
                                               {"abs_R7": interval(ba_vals[:, 0]), "T0": interval(ba_vals[:, 1])},
                                               degenerate=deg_a)
    rec["terciles"] = {by: {str(t): spearman(g, e, "e_ours") for t, g in s.groupby(by, observed=True)}
                       for by in ("r7_tercile", "t0_tercile")}
    # A failed sign check withholds every reading of this comparison (the numbers stay, marked not interpretable).
    rec["interpretable"] = rec["sign"]["status"] != "fallito"
    if not rec["interpretable"]:
        rec["concordance"] = "non interpretabile: convenzione da verificare"
        if name == "A_map":
            rec["dependence"]["reading"] = "non interpretabile: convenzione da verificare"
    return rec


def run():
    verify_receipt()
    existing = [k for k in ("E1_PAIRS.csv", "E1_SUMMARY.json", "RUN_RECEIPT_E1.json") if (OUT / k).exists()]
    if existing:
        raise SystemExit(f"E1 refused: products already exist ({', '.join(existing)})")
    try:
        with (OUT / "RUN_STARTED_E1").open("x") as marker:
            marker.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("E1 refused: a run was already started (RUN_STARTED_E1)") from None
    df = build_pairs()
    sets, yeates_c25 = subsets(df)
    summary = dict(n_r1=len(df), n_A=len(sets["A_map"]), n_Y=len(sets["Y_map"]), yeates_cycle25_excluded=yeates_c25,
                   comparisons={})
    for k, name in enumerate(COMPARISONS):
        s, e = sets[name], f"e_{name}"
        missing = int((~np.isfinite(s[e])).sum())
        s = s[np.isfinite(s[e])].reset_index(drop=True)
        summary["comparisons"][name] = compare(s, e, k, name) | dict(missing_values=missing)
    summary["sensitivity"] = sensitivity(df)
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["HARPNUM", "T_REC", "cr", "cycle", "hemisphere", "T0", "R7", "class", "arise_CR", "arise_Label", "e_ours",
            *[f"e_{c}" for c in COMPARISONS], "weight_t0"]
    df[cols].to_csv(OUT / "E1_PAIRS.csv", index=False)
    (OUT / "E1_SUMMARY.json").write_text(json.dumps(summary, indent=2, default=float) + "\n")
    with (OUT / "RUN_RECEIPT_E1.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=P0.sha(RECEIPT),
                       products={k: P0.sha(OUT / k) for k in ("E1_PAIRS.csv", "E1_SUMMARY.json")}), f, indent=2)
        f.write("\n")
    a = summary["comparisons"]["A_map"]
    print(json.dumps(dict(sign=a["sign"]["status"], concordance=a["concordance"], dependence=a["dependence"]["reading"])))


def sensitivity(df):
    """Descriptive: A_map Spearman with the P0 matcher at 3 and 6 deg (recomputed in memory) and on all net catalogue pairs."""
    out = {}
    ours = P0.read_ours()
    ours = ours[ours.CR_syn.between(*P0.CR_RANGE)].reset_index(drop=True)
    arise_pos = P0.read_arise(P0.ARISE_MAIN)
    arise_pos = arise_pos[arise_pos.CR.between(*P0.CR_RANGE)].reset_index(drop=True)
    values = read_arise_values().set_index(["CR", "Label"])
    r1 = df[["HARPNUM", "T_REC", "e_ours", "sigma", "cr"]]
    for theta in (3.0, 6.0):
        m = P0.match(ours, arise_pos, theta)
        net = np.flatnonzero(m["left_class"] == "net")
        pairs = ours.iloc[net][["HARPNUM", "T_REC"]].assign(
            CR=arise_pos.CR.to_numpy()[m["partner"][net]], Label=arise_pos.Label.to_numpy()[m["partner"][net]])
        s = pairs.merge(r1, on=["HARPNUM", "T_REC"]).join(values, on=["CR", "Label"])
        s["e_A_map"] = efficiency(s.sigma, s.Di, s.flux_pos + s.flux_neg.abs(), R_ARISE)
        s = s[np.isfinite(s.e_A_map)].reset_index(drop=True)
        vals, deg = bootstrap(s, lambda x: spearman(x, "e_A_map", "e_ours"), 70 + int(theta))
        out[f"R1_theta_{theta:g}"] = dict(n=len(s), spearman=spearman(s, "e_A_map", "e_ours"), interval=interval(vals),
                                          degenerate=deg)
    cat = pd.read_csv(P0.CATALOG, usecols=["HARPNUM", "T_REC", "role", "valid_bl", "d_cm", "lat_mean_deg", "tilt_deg",
                                           "hale_sign", "cycle", "CR"]).rename(columns={"CR": "cr"})
    cat = cat[cat.role.isin(["primary", "both"]) & cat.valid_bl.astype(bool) & cat.cycle.isin(CYCLE_SIGN)]
    lat = cat.lat_mean_deg.to_numpy()
    gamma = np.sign(lat) * np.degrees(np.arcsin(np.sin(np.radians(cat.tilt_deg.to_numpy()))))
    cat["e_ours"] = cat.d_cm / 1e8 * np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * cat.hale_sign
    table = pd.read_csv(P0.OUT / "MATCH_TABLE_HARP.csv", usecols=["HARPNUM", "class", "arise_CR", "arise_Label"])
    s = cat.merge(table[table["class"] == "net"], on="HARPNUM").join(values, on=["arise_CR", "arise_Label"])
    s["e_A_map"] = efficiency(s.cycle.map(CYCLE_SIGN), s.Di, s.flux_pos + s.flux_neg.abs(), R_ARISE)
    s = s[np.isfinite(s.e_A_map) & np.isfinite(s.e_ours)].reset_index(drop=True)
    vals, deg = bootstrap(s, lambda x: spearman(x, "e_A_map", "e_ours"), 80)
    out["catalogue_valid_bl"] = dict(n=len(s), spearman=spearman(s, "e_A_map", "e_ours"), interval=interval(vals),
                                     degenerate=deg)
    return out


# ----------------------------------------------------------------------------- receipt

def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_arise_match_p0.py"),
             P0.RECEIPT, P0_RUN, P0.OUT / "MATCH_TABLE_HARP.csv", P0.OUT / "MATCH_SUMMARY.json", P0.ARISE_MAIN,
             P0.YEATES, P0.CATALOG, P0.ROWS_R1)
    return {str(p): P0.sha(p) for p in paths}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("E1 freeze requires the final protocol and Gianluca's written approval")
    verify_p0()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_ARISE_E1", approval=approval, seed_base=SEED, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("E1 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if (r.get("stage") != "EQ8_ARISE_E1" or not r.get("approval", "").strip() or r.get("seed_base") != SEED
            or r.get("sha256") != inputs()):
        raise SystemExit("E1 refused: receipt or fingerprints differ")
    verify_p0()


def dry_run():
    """Code check before the freeze with FAKE values: ARISE keys from the P0 reader (columns A, B, G, H only) and Yeates
    HARPNUM only, random fluxes and dipoles; full run in a removed temporary folder; only sizes are printed."""
    import builtins
    import shutil
    import tempfile
    global OUT, RECEIPT, verify_receipt, read_arise_values, read_yeates_values, print
    rng = np.random.default_rng(12345)

    def fake_arise(path=P0.ARISE_MAIN):
        a = P0.read_arise(path)[["CR", "Label", "lat", "lon"]]
        n = len(a)
        return a.assign(flux_pos=rng.uniform(1e21, 1e22, n), flux_neg=-rng.uniform(1e21, 1e22, n),
                        Di=rng.normal(0, 1e-3, n), Di_bmr=rng.normal(0, 1e-3, n))

    def fake_yeates():
        y = pd.read_csv(P0.YEATES, sep=r"\s+", skiprows=8, header=None, usecols=[0], names=["HARPNUM"])
        n = len(y)
        return y.assign(flux_y=rng.uniform(1e21, 1e22, n), D_y=rng.normal(0, 1e-3, n), Dbmr_y=rng.normal(0, 1e-3, n))

    folder = Path(tempfile.mkdtemp(prefix="eq8_arise_e1_dry_"))
    try:
        OUT, RECEIPT = folder, Path(__file__)
        verify_receipt = lambda: None  # noqa: E731
        read_arise_values, read_yeates_values = fake_arise, fake_yeates
        print = lambda *a, **k: None  # noqa: E731
        run()
        for k in ("E1_PAIRS.csv", "E1_SUMMARY.json", "RUN_RECEIPT_E1.json"):
            f = folder / k
            builtins.print(k, f.stat().st_size, "bytes", len(f.read_text().splitlines()), "lines")
    finally:
        shutil.rmtree(folder)


# ----------------------------------------------------------------------------- selftest

def synthetic_bipole(lat0, lon0, sep, tilt_poleward, lead_sign, sigma_deg=1.0, b0=1000.0):
    """Gaussian bipole; leading polarity to the west (larger Carrington longitude). tilt_poleward > 0 puts the following
    polarity poleward. Returns map quantities and our geometric e (R_REF, Mm)."""
    lat = np.radians(np.arange(-89.75, 90, .5))[:, None]
    lon = np.radians(np.arange(.25, 360, .5))[None, :]
    hemi = np.sign(lat0)
    dlat = hemi * sep * np.sin(np.radians(tilt_poleward)) / 2
    dlon = sep * np.cos(np.radians(tilt_poleward)) / 2
    lead, foll = (lat0 - dlat, lon0 + dlon), (lat0 + dlat, lon0 - dlon)

    def blob(c, s):
        d2 = (np.degrees(lat) - c[0]) ** 2 + ((np.degrees(lon) - c[1]) * np.cos(np.radians(lat0))) ** 2
        return s * b0 * np.exp(-d2 / (2 * sigma_deg ** 2))

    B = blob(lead, lead_sign) + blob(foll, -lead_sign)
    dA = np.radians(.5) ** 2 * np.cos(lat)
    # Balance the two polarities multiplicatively, as ARISE and Yeates do before the dipole: on a discrete grid a
    # residual monopole times sin(lat) would dominate the dipole.
    pos, neg = (np.clip(B, 0, None) * dA).sum(), (np.clip(-B, 0, None) * dA).sum()
    B = np.where(B > 0, B * (pos + neg) / (2 * pos), B * (pos + neg) / (2 * neg))
    flux = (np.abs(B) * dA).sum() * R_REF ** 2
    D_map = 3 / (4 * np.pi) * (B * np.sin(lat) * dA).sum()
    D_bmr = 3 / (4 * np.pi) * (flux / 2 / R_REF ** 2) * np.radians(foll[0] - lead[0]) * (-lead_sign) * np.cos(np.radians(lat0))
    return flux, D_map, D_bmr, lead, foll


def selftest():
    # Synthetic bipoles: both hemispheres and cycles; normal, anti-Hale and anti-Joy.
    expected_lead_north = {24: -1, 25: 1}
    for cycle in (24, 25):
        for lat0 in (20.0, -20.0):
            hemi = np.sign(lat0)
            normal_lead = expected_lead_north[cycle] * hemi
            for name, lead_sign, tilt in (("normal", normal_lead, 10.0), ("anti_hale", -normal_lead, 10.0),
                                          ("anti_joy", normal_lead, -10.0)):
                # Compact bipole (separation 12 sigma): no overlap between the polarities.
                flux, D_map, D_bmr, lead, foll = synthetic_bipole(lat0, 180.0, 6.0, tilt, lead_sign, sigma_deg=.5)
                H = 1 if lead_sign == normal_lead else -1
                e_true = R_REF * np.radians(foll[0] - lead[0]) * hemi * np.cos(np.radians(lat0)) * H / 1e8
                for D in (D_map, D_bmr):
                    e = efficiency(CYCLE_SIGN[cycle], D, flux, R_REF)
                    assert np.sign(e) == np.sign(e_true), (cycle, lat0, name, e, e_true)
                    assert abs(e / e_true - 1) < .05, (cycle, lat0, name, e / e_true)
                assert (e_true > 0) == (name == "normal"), (cycle, lat0, name)
    # Weighted ranks reduce to ordinary mid-ranks with equal weights; weighted Spearman of identical series is 1.
    x = np.array([3.0, 1.0, 2.0, 2.0, 5.0])
    assert np.allclose(ranks(x, np.ones(5)), stats.rankdata(x) / 5 - .5 / 5)
    rng = np.random.default_rng(1)
    df = pd.DataFrame(dict(cr=np.repeat(np.arange(2100, 2160), 20), a=rng.normal(size=1200)))
    df["b"] = df.a + .5 * rng.normal(size=1200)
    df["w"] = rng.uniform(.5, 2, 1200)
    assert abs(spearman(df, "a", "a", "w") - 1) < 1e-12
    # Moving blocks: ceil(60/12) = 5 blocks of 12 CR, 20 rows per CR.
    assert len(block_indices(df.cr.to_numpy(), rng)) == 5 * 12 * 20
    with_gap = df[df.cr != 2130].reset_index(drop=True)
    assert len(block_indices(with_gap.cr.to_numpy(), np.random.default_rng(2))) <= 5 * 12 * 20
    vals, deg = bootstrap(df.assign(e_ours=df.a, e_x=df.b), lambda s: spearman(s, "e_x", "e_ours"), 99)
    lo, hi = interval(vals)
    assert deg == 0 and lo < stats.spearmanr(df.a, df.b).statistic < hi
    # Synthetic workbook: the extended reader returns columns A, B, G, H, K, L, N, P and ignores the others.
    import tempfile
    header = ["CR", "Label", "Lat(pos)", "Lon(pos)", "Lat(neg)", "Lon(neg)", "Lat(whole)", "Lon(whole)",
              "Area(pos, μHem)", "Area(neg, μHem)", "Flux(pos, Mx)", "Flux(neg, Mx)", "Bmax(G)", "Di (G)", "Df(G)",
              "Di_bmr(G)", "Df_bmr(G)"]
    letters = [chr(ord("A") + i) for i in range(len(header))]
    strings = ["note"] + header
    rows = [f'<row r="1"><c r="A1" t="s"><v>0</v></c></row>',
            '<row r="2">' + "".join(f'<c r="{l}2" t="s"><v>{i + 1}</v></c>' for i, l in enumerate(letters)) + "</row>"]
    data = [[2200, 3, 1, 2, 3, 4, 15.5, 100.25, 9, 9, 2e21, -1.5e21, 999, 0.004, 99, 0.005, 99],
            [2201, 1, 1, 2, 3, 4, -12.0, 7.5, 9, 9, 3e21, -3e21, 999, -0.002, 99, -0.001, 99]]
    for r, values in enumerate(data, start=3):
        rows.append(f'<row r="{r}">' + "".join(f'<c r="{l}{r}"><v>{v}</v></c>' for l, v in zip(letters, values)) + "</row>")
    folder = Path(tempfile.mkdtemp(prefix="eq8_e1_xlsx_"))
    path = folder / "synthetic.xlsx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/sharedStrings.xml", "<sst>" + "".join(f"<si><t>{x}</t></si>" for x in strings) + "</sst>")
        z.writestr("xl/worksheets/sheet1.xml", "<worksheet><sheetData>" + "".join(rows) + "</sheetData></worksheet>")
    a = read_arise_values(path)
    assert list(a.columns) == ["CR", "Label", "lat", "lon", "flux_pos", "flux_neg", "Di", "Di_bmr"]
    assert a.iloc[0].tolist() == [2200, 3, 15.5, 100.25, 2e21, -1.5e21, 0.004, 0.005]
    pairs = pd.DataFrame(dict(arise_CR=[2201, 2200], arise_Label=[1, 3]))
    joined = pairs.merge(a.rename(columns={"CR": "arise_CR", "Label": "arise_Label"}), on=["arise_CR", "arise_Label"],
                         how="left", validate="many_to_one")
    assert joined.Di.tolist() == [-0.002, 0.004]
    path.unlink()
    folder.rmdir()
    # Rank-deficient design gives a degenerate dependence fit.
    flat = pd.DataFrame(dict(e_ours=rng.normal(size=40), e_x=rng.normal(size=40), abs_r7_std=0.0,
                             t0_std=rng.normal(size=40), cycle=24, hemisphere="N"))
    assert np.isnan(dependence(flat, "e_x")).all()
    assert interval(np.empty((0, 2))) is None
    assert np.isnan(dependence(flat.assign(abs_r7_std=np.nan), "e_x")).all()  # constant predictor standardised to NaN
    assert np.isnan(dependence(flat.iloc[:0], "e_x")).all()
    for tiny in (df.iloc[:0], df[df.cr < 2105]):  # empty sample; fewer than BLOCK CR
        vals, deg = bootstrap(tiny.assign(e_ours=tiny.a, e_x=tiny.b), lambda s: spearman(s, "e_x", "e_ours"), 98)
        assert len(vals) == 0 and deg == N_BOOT and interval(vals) is None
    print("E1 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "dry-run", "freeze", "run"))
    parser.add_argument("--approval", default="")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "dry-run":
        dry_run()
    elif args.mode == "freeze":
        freeze(args.approval)
    else:
        run()


if __name__ == "__main__":
    main()
