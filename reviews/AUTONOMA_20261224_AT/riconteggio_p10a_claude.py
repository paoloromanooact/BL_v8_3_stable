"""Independent recount by Claude of the P10a run (docs/PROTOCOL_EQ8_P10A.md). Does not import scripts/eq8_p10a.py.

1. SHA-256 of the frozen files (FREEZE_P10A.json) and of the run products (RUN_RECEIPT_P10A.json); 315 unique blocks.
2. Independent re-implementation (SG7 weights from the closed formula, own truth, own AR(1) noise with the same seeding rule,
   own metrics) of the verdict-relevant blocks: the 9 primary truths, SG7, C2, N and S, scenarios E0 and E2, all 2000
   verification and 1000 construction replicates; comparison with the stored metrics; verdict recomputed with the
   protocol tolerances.
3. Internal consistency of every block: weighted mean coverage recomputed from the stored per-position counts.
Writes RICONTEGGIO_P10A_CLAUDE.json.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = ROOT / "results/EQ8_P10A"
DELTA = 27.2753
SIGN_CR = 2223
PRIMARY = [2, 8, 14, 20, 26, 32, 38, 44, 50]
TOL = {"E0": {"T": dict(g=(0.98, 1.02), e=0.05), "R": dict(g=(0.95, 1.05), e=0.10)},
       "E2": {"T": dict(g=(0.90, 1.10), e=0.25, cov=(0.92, 0.98), w=1.0), "R": dict(g=(0.80, 1.20), e=0.50, cov=(0.92, 0.98), w=2.0)}}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def raw_grids():
    a = pd.read_csv(ROOT / "results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv")
    a = a[(a.method == "source_mask") & (a.status == "ok")]
    g = {}
    for h in ("N", "S"):
        s = a[a.hemisphere == h].set_index("cr").raw_activity_g.sort_index()
        idx = np.arange(s.index.min(), s.index.max() + 1)
        g[h] = (int(idx[0]), s.reindex(idx).to_numpy())
    return g


def sg7(U):
    """SG7 level and derivative per day from the closed-form weights; NaN unless the 7 values are finite."""
    w0 = np.array([-2, 3, 6, 7, 6, 3, -2]) / 21.0
    w1 = np.arange(-3, 4) / (28.0 * DELTA)
    n = U.shape[0]
    L = np.full(U.shape, np.nan)
    D = np.full(U.shape, np.nan)
    for k in range(3, n - 3):
        win = U[k - 3:k + 4]
        ok = np.isfinite(win).all(axis=0)
        L[k] = np.where(ok, w0 @ np.nan_to_num(win), np.nan)
        D[k] = np.where(ok, w1 @ np.nan_to_num(win), np.nan)
    return L, D


def truth(row, h, x):
    z = np.asarray(x, float) - SIGN_CR
    P, r = row.P, row.r
    off = 0.0 if row.id == 0 else (-4.0 if h == "N" else 4.0)
    bf = 1.0 if row.id == 0 else (1.15 if h == "N" else 0.85)
    c = np.floor((z - off) / P)
    q = (z - off) / P - c
    B = getattr(row, f"B_{h}") * bf * np.where(c >= 0, row.m25, row.m24)
    p = np.where(q <= r, q / (2 * r), 0.5 + (q - r) / (2 * (1 - r)))
    dp = np.where(q <= r, 1 / (2 * r), 1 / (2 * (1 - r)))
    return getattr(row, f"F_{h}") + B * np.sin(np.pi * p) ** 2, np.pi * B / (P * DELTA) * np.sin(2 * np.pi * p) * dp


def noise(n, seeds, rho=0.0, cns=0.0):
    Z = np.empty((len(seeds), n, 2))
    for b, s in enumerate(seeds):
        e = np.random.Generator(np.random.PCG64(np.random.SeedSequence(list(s)))).standard_normal((n, 2))
        eta = np.column_stack([e[:, 0], cns * e[:, 0] + math.sqrt(1 - cns ** 2) * e[:, 1]])
        z = np.empty((n, 2))
        z[0] = eta[0]
        for k in range(1, n):
            z[k] = rho * z[k - 1] + math.sqrt(1 - rho ** 2) * eta[k]
        Z[b] = z
    return Z


def metrics(w, ys, yh):
    e = yh - ys[:, None]
    mse = w @ (e * e)
    yc = ys - w @ ys
    vs = w @ (yc * yc)
    hc = yh - w @ yh
    G = (w @ (yc[:, None] * hc)) / vs
    return float(G.mean()), math.sqrt(float(mse.mean())) / math.sqrt(vs), G, mse, math.sqrt(vs)


def classify(est, se, lo=None, hi=None, unc=True):
    ok = (lo is None or est >= lo) and (hi is None or est <= hi)
    if unc and se > 0 and any(abs(est - b) <= 2 * se for b in (lo, hi) if b is not None):
        return "incerto"
    return "superato" if ok else "fallito"


def main():
    rep = dict(mismatches=[])
    mm = rep["mismatches"]
    fr = json.loads((OUT / "FREEZE_P10A.json").read_text())
    rep["freeze_files_ok"] = all(sha(ROOT / f) == h for f, h in fr["files"].items())
    rr = json.loads((OUT / "RUN_RECEIPT_P10A.json").read_text())
    rep["receipt_freeze_ok"] = rr["freeze_receipt_sha256"] == sha(OUT / "FREEZE_P10A.json")
    rep["products_ok"] = all(sha(OUT / p) == h for p, h in rr["products"].items())
    blocks = {}
    for line in (OUT / "BLOCKS_P10A.jsonl").read_text().splitlines():
        b = json.loads(line)
        if (b["j"], b["e"]) in blocks:
            mm.append(f"duplicate {b['j']},{b['e']}")
        blocks[(b["j"], b["e"])] = b
    rep["n_blocks"] = len(blocks)
    rep["blocks_complete"] = len(blocks) == 315 and all((j, e) in blocks for j in range(63) for e in range(5))
    T = pd.read_csv(OUT / "TRUTHS_P10A.csv")
    raw = raw_grids()
    c2 = pd.read_csv(ROOT / "results/EQ8_HMI/R1/OBSERVED/ROWS_C2_sqrt_masked.csv", usecols=["cr", "hemisphere"])
    r1 = pd.read_csv(ROOT / "results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv", usecols=["hemisphere", "phi_mx"])
    lo = min(raw[h][0] for h in ("N", "S"))
    hi = max(raw[h][0] + len(raw[h][1]) for h in ("N", "S"))
    ngrid = hi - lo
    xg = np.arange(lo, hi) + 0.5
    # MAD noise scale (protocol section 4)
    S = {}
    for h in ("N", "S"):
        A = raw[h][1]
        d = A[2:] - 2 * A[1:-1] + A[:-2]
        d = d[np.isfinite(d)]
        S[h] = float(np.median(np.abs(d - np.median(d)))) / (0.67448975 * math.sqrt(6))
    rep["S"] = S
    mine = {}
    for j in PRIMARY:
        row = T.iloc[j]
        assert int(row.j) == j and bool(row.primary)
        Astar = np.column_stack([truth(row, h, xg)[0] ** 2 for h in ("N", "S")])
        for e in (0, 2):
            if e == 0:
                Arep = {"v": Astar[None]}
            else:
                Zb = noise(ngrid, [(47_830_000 + i, j, 2) for i in range(1000)])
                Zv = noise(ngrid, [(47_832_000 + i, j, 2) for i in range(2000)])
                sc = np.array([S["N"], S["S"]])
                Arep = {"b": np.clip(Astar[None] + sc * Zb, 0, None), "v": np.clip(Astar[None] + sc * Zv, 0, None)}
            for k, h in enumerate(("N", "S")):
                cr0, A = raw[h]
                valid = np.isfinite(A)
                sl = slice(cr0 - lo, cr0 - lo + len(A))
                cells = c2[c2.hemisphere == h].cr.to_numpy()
                idx = cells - cr0
                ys_T, ys_R = truth(row, h, cells + 0.5)
                w = np.full(len(cells), 1.0 / len(cells))
                pred = {}
                for ph, Ar in Arep.items():
                    U = np.sqrt(Ar[:, sl, k]).T
                    U[~valid] = np.nan
                    L, D = sg7(U)
                    pred[ph] = (L[idx], D[idx])
                    assert np.isfinite(L[idx]).all()
                for Y, ys, ii in (("T", ys_T, 0), ("R", ys_R, 1)):
                    G, E, Gr, mse, sd = metrics(w, ys, pred["v"][ii])
                    ent = dict(G=G, E=E)
                    if e == 2:
                        ent["se_G"] = float(Gr.std(ddof=1) / math.sqrt(len(Gr)))
                        se_mse = float(mse.std(ddof=1) / math.sqrt(len(mse)))
                        ent["se_E"] = se_mse / (2 * math.sqrt(float(mse.mean()))) / sd
                        eb = pred["b"][ii] - ys[:, None]
                        ql, qh = np.quantile(eb, 0.025, axis=1), np.quantile(eb, 0.975, axis=1)
                        ev = pred["v"][ii] - ys[:, None]
                        inside = (ev >= ql[:, None]) & (ev <= qh[:, None])
                        crep = w @ inside
                        ent["cov"] = float(crep.mean())
                        ent["se_cov"] = float(crep.std(ddof=1) / math.sqrt(len(crep)))
                        ent["width"] = float(np.median(qh - ql) / sd)
                    mine[(j, e, h, Y)] = ent
                    ref = blocks[(j, e)]["metrics"][f"SG/C2/{h}"][Y]
                    pairs = [("G", ref["G"]), ("E", ref["E"])]
                    if e == 2:
                        pairs += [("se_G", ref["se_G"]), ("se_E", ref["se_E"]), ("cov", ref["coverage"]["mean"]),
                                  ("se_cov", ref["coverage"]["se"]), ("width", ref["coverage"]["width_ratio_median"])]
                    for name, rv in pairs:
                        if abs(ent[name] - rv) > 1e-9 * max(1.0, abs(rv)):
                            mm.append(f"j{j} E{e} {h} {Y} {name}: {rv} vs {ent[name]}")
    # verdict
    ver = {}
    for j in PRIMARY:
        for h in ("N", "S"):
            r = {}
            for Y in ("T", "R"):
                m0, m2 = mine[(j, 0, h, Y)], mine[(j, 2, h, Y)]
                t0, t2 = TOL["E0"][Y], TOL["E2"][Y]
                r[f"E0/{Y}/gain"] = classify(m0["G"], 0, *t0["g"], unc=False)
                r[f"E0/{Y}/E"] = classify(m0["E"], 0, None, t0["e"], unc=False)
                r[f"E2/{Y}/gain"] = classify(m2["G"], m2["se_G"], *t2["g"])
                r[f"E2/{Y}/E"] = classify(m2["E"], m2["se_E"], None, t2["e"])
                r[f"E2/{Y}/coverage"] = classify(m2["cov"], m2["se_cov"], *t2["cov"])
                r[f"E2/{Y}/width"] = classify(m2["width"], 0, None, t2["w"], unc=False)
            ver[f"j{j}/{h}"] = r
    summ = json.loads((OUT / "SUMMARY_P10A.json").read_text())
    if summ["verdict"]["per_truth"] != ver:
        mm.append("verdict per truth differs")
    rep["verdict_by_criterion"] = {c: {k: sum(1 for r in ver.values() if r[c] == k) for k in ("superato", "fallito", "incerto")}
                                   for c in next(iter(ver.values()))}
    # internal coverage consistency for every block and key
    phi = {h: r1[r1.hemisphere == h].phi_mx.to_numpy() for h in ("N", "S")}
    ncell = {h: int((c2.hemisphere == h).sum()) for h in ("N", "S")}
    nchk = 0
    for (j, e), b in blocks.items():
        if e == 0:
            continue
        arr = np.load(OUT / "ARRAYS" / b["npz"])
        for key, m in b["metrics"].items():
            filt, lev, h = key.split("/")
            w = np.full(ncell[h], 1 / ncell[h]) if lev == "C2" else phi[h] / phi[h].sum()
            for Y in ("T", "R"):
                cnt = arr[f"{Y}_cover_count_{filt}_{lev}_{h}"]
                mean = float(w @ cnt) / b["n_verif"]
                if abs(mean - m[Y]["coverage"]["mean"]) > 1e-12:
                    mm.append(f"coverage j{j} e{e} {key} {Y}")
                nchk += 1
    rep["coverage_checks"] = nchk
    rep["n_mismatches"] = len(mm)
    rep["summary_verdict"] = summ["verdict"]["summary"]
    (ROOT / "reviews/AUTONOMA_20261224_AT/RICONTEGGIO_P10A_CLAUDE.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rep.items() if k != "mismatches"}, indent=1, ensure_ascii=False))
    print(mm[:20])


if __name__ == "__main__":
    main()
