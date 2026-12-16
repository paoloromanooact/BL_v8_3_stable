#!/usr/bin/env python3
"""Equation (8), step H3: form 1, calibrated interval for the amplitude a of M1 and for the efficiency drop at the
median T (post hoc: the observed fits were read on 14 Dec).

Primary interval: inversion of the test with the frozen C1 generator (common random numbers over a grid of true drops),
calibrated also at the border a = 0; coverage checked on fresh noise before reading. Descriptive: two generator
variants and a moving-block bootstrap with M1 refitted in every replicate (not calibrated at the border).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the H3 receipt (C1 receipt and fingerprints verified)
  run [--procs N]                compute H3_SUMMARY.json, H3_GRID.csv and the run receipt (one run only)

Docs: docs/PROTOCOL_EQ8_H3_FORM1_INTERVAL.md.
"""

import argparse
import json
from multiprocessing import Pool
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_hmi_protocolC1 as C1  # noqa: E402  (frozen generator, its receipt)
import eq8_arise_efficiency_e1 as E1  # noqa: E402  (moving-block bootstrap indices, BLOCK = 12)

PROTOCOL = Path("docs/PROTOCOL_EQ8_H3_FORM1_INTERVAL.md")
OUT = Path("results/EQ8_HMI/H3_FORM1_INTERVAL")
RECEIPT = OUT / "FREEZE_H3.json"
FIT = E.OUT / "OBSERVED" / "OBSERVED.json"
LEVELS = ("R1", "C2")
SEED = 37_530_000
GRID = np.round(np.arange(0, 0.6001, 0.01), 2)
N_SIM = 1000
N_BOOT = 2000
ALPHA2, ALPHA1 = 0.025, 0.05          # two-sided set, one-sided upper limit
A_ZERO = 1e-6                         # a below the optimiser tolerance (xatol 1e-6) counts as the border: drop 0
NOISE_SETS = {"primary": ({}, 37_531_000), "moving_blocks": ({"cell_bootstrap": "moving_blocks"}, 37_535_000),
              "bandwidth_24": ({"bandwidth": 24}, 37_536_000)}
COVERAGE = {0.0: 37_532_000, 0.10: 37_533_000, 0.20: 37_534_000}
COVER_MIN = 0.90                      # Wilson lower bound, each of the 12 coverage checks (pass probability, sec. 4)
M0_KEY = tuple({"kind": "M0"}.items())
M1_KEY = tuple({"kind": "M1"}.items())


# ----------------------------------------------------------------------------- quantities

def u_median(ref):
    return (ref["T_med"] / E.T_SCALE) ** 2


def drop_of(a, um):
    a = np.where(np.asarray(a, float) < A_ZERO, 0.0, a)
    return a * um / (1 + a * um)


def a_of(drop, um):
    return drop / ((1 - drop) * um)


def fit_a(y, lv, t2, counts=None):
    """Amplitude a of M1 (0 <= a <= A_MAX, beta profiled) with the runner's fit_denominator; `counts` multiplies the
    weights (a bootstrap row drawn k times enters with weight k w, the same as repeating it k times)."""
    if counts is None:
        return float(E.fit_denominator(t2[:, None], y, lv, np.ones(len(y), bool))[1][0])
    view = SimpleNamespace(C=lv.C, sw=np.sqrt(lv.w * counts))
    return float(E.fit_denominator(t2[:, None], y, view, counts > 0)[1][0])


def confidence_set(sims, obs):
    """sims: (n_grid, N) simulated drops; Monte Carlo rank (1 + count)/(N + 1) in both tails (Codex); ties count in both
    tails (border mass in favour of inclusion)."""
    n = sims.shape[1]
    p_le = (1 + (sims <= obs).sum(axis=1)) / (n + 1)
    p_ge = (1 + (sims >= obs).sum(axis=1)) / (n + 1)
    return p_le, p_ge, (p_le > ALPHA2) & (p_ge > ALPHA2)


def runs(mask, grid):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        if (not m or i == len(mask) - 1) and start is not None:
            end = i if m else i - 1
            out.append([float(grid[start]), float(grid[end])])
            start = None
    return out


def mc_flag(p, threshold, n):
    return bool(abs(p - threshold) < 2 * np.sqrt(threshold * (1 - threshold) / n))


def read_set(sims, obs, grid=GRID):
    p_le, p_ge, inside = confidence_set(sims, obs)
    n = sims.shape[1]
    pieces = runs(inside, grid)
    upper_ok = np.flatnonzero(p_le > ALPHA1)
    upper = float(grid[upper_ok.max()]) if len(upper_ok) else None
    flags = {}
    for name, idx, p, thr in (("lower", np.flatnonzero(inside)[:1], p_ge, ALPHA2),
                              ("upper", np.flatnonzero(inside)[-1:], p_le, ALPHA2),
                              ("one_sided_upper", upper_ok[-1:], p_le, ALPHA1)):
        if len(idx) == 0:
            continue
        near = [j for j in (idx[0] - 1, idx[0], idx[0] + 1) if 0 <= j < len(grid)]
        flags[name] = dict(p_adjacent={f"{grid[j]:.2f}": float(p[j]) for j in near},
                           monte_carlo_limit=any(mc_flag(p[j], thr, n) for j in near))
    return dict(set=pieces, contiguous=len(pieces) == 1, contains_zero=bool(inside[0]),
                beyond_grid=bool(inside[-1]), one_sided_upper=upper, one_sided_beyond_grid=bool(p_le[-1] > ALPHA1),
                endpoints=flags)


# ----------------------------------------------------------------------------- worker state

STATE = {}


def _init():
    C1.initialize()
    G = C1.STATE
    lv1 = G.levels["R1"]
    t2 = {k: E.u_columns(G.predictors[k])[0][0] for k in LEVELS}
    um = u_median(G.reference)
    allrows = np.ones(len(G.observed), bool)
    means = []
    for d in GRID:
        den = 1 + a_of(d, um) * t2["R1"]
        _, beta = E.sse_for(den, G.observed, lv1, allrows)
        means.append((lv1.C @ beta) / den)
    STATE.update(G=G, t2=t2, um=um, means=np.asarray(means))


def noise(seed, variant):
    G = STATE["G"]
    response, predictors = G.draw(dict(seed=seed, variant=variant, truth={"kind": "M0"}))
    if predictors is not G.predictors:
        raise RuntimeError("H3 noise sets must not change the predictors")
    return response - G.means[M0_KEY]


def grid_task(args):
    """Drops fitted at every grid point for one noise set (the same noise for every true drop)."""
    name, j = args
    variant, base = NOISE_SETS[name]
    G, t2, um = STATE["G"], STATE["t2"], STATE["um"]
    eps = noise(base + j, variant)
    out = np.empty((len(GRID), 2))
    for i in range(len(GRID)):
        y1 = STATE["means"][i] + eps
        for k, lvl in enumerate(LEVELS):
            lv = G.levels[lvl]
            out[i, k] = drop_of(fit_a(lv.aggregate(y1), lv, t2[lvl]), um)
    return name, j, out


def cover_task(args):
    d, j = args
    G, t2, um = STATE["G"], STATE["t2"], STATE["um"]
    i = int(np.flatnonzero(np.isclose(GRID, d))[0])
    y1 = STATE["means"][i] + noise(COVERAGE[d] + j, {})
    return d, j, [float(drop_of(fit_a(G.levels[l].aggregate(y1), G.levels[l], t2[l]), um)) for l in LEVELS]


# ----------------------------------------------------------------------------- run

def observed_drops():
    G, t2, um = STATE["G"], STATE["t2"], STATE["um"]
    fit = json.loads(FIT.read_text())["A_primary"]
    out = {}
    for lvl in LEVELS:
        lv = G.levels[lvl]
        a = fit_a(lv.aggregate(G.observed), lv, t2[lvl])
        a_ref = float(fit[lvl]["fit"]["a"])
        if not (abs(a - a_ref) <= 1e-6 * max(abs(a_ref), 1e-300) or (a <= 1e-8 and a_ref <= 1e-8)):
            raise SystemExit(f"H3 refused: observed a at {lvl} ({a}) differs from OBSERVED.json ({a_ref})")
        out[lvl] = dict(a=a, drop=float(drop_of(a, um)))
    return out


def bootstrap(lvl, k):
    G, t2, um = STATE["G"], STATE["t2"], STATE["um"]
    lv = G.levels[lvl]
    y = lv.aggregate(G.observed)
    rng = np.random.default_rng(37_537_000 + 100 * k)
    drops = []
    for _ in range(N_BOOT):
        counts = np.bincount(E1.block_indices(lv.cr, rng), minlength=len(y)).astype(float)
        drops.append(float(drop_of(fit_a(y, lv, t2[lvl], counts), um)))
    drops = np.asarray(drops)
    return dict(interval=np.quantile(drops, [.025, .975]).tolist(), at_border=float((drops == 0).mean()),  # a < A_ZERO
                n=N_BOOT, status="descrittivo, non calibrato al bordo")


def pct(x):
    return f"{100 * x:.0f} %"


def reading_text(lvl, obs, p, calibrated, one_calibrated):
    """Reading of sec. 6 (Codex wording); empty set, disjoint pieces and the grid end are written out."""
    head = f"post hoc, forma 1 su HMI ({lvl}). A T mediano il calo stimato è {pct(obs['drop'])}."
    what = "del calo iniettato nelle regioni " if lvl == "C2" else ""
    if not calibrated:                                    # the two outcomes are read independently (Codex)
        body = " Insieme di confidenza non calibrato: non si legge."
    elif not p["set"]:
        body = f" Sotto il generatore C1 l'insieme di confidenza al 95 % {what}è vuoto sulla griglia."
    else:
        pieces = "; ".join(f"[{pct(a)}; {pct(b)}]" for a, b in p["set"])
        body = (f" Sotto il generatore C1 l'insieme di confidenza al 95 % {what}sulla griglia è {pieces}"
                + (" (componenti disgiunte)" if not p["contiguous"] else "")
                + (", oltre la fine della griglia (60 %)" if p["beyond_grid"] else "")
                + (", zero compatibile" if p["contains_zero"] else "") + ".")
    if one_calibrated and p["one_sided_upper"] is not None:
        up = "oltre la griglia (60 %)" if p["one_sided_beyond_grid"] else pct(p["one_sided_upper"])
        body += f" Limite superiore unilaterale al 95 % {what}: {up}.".replace(" :", ":")
    elif not one_calibrated:
        body += " Limite unilaterale non calibrato: non si legge."
    return head + body + " H3 lascia aperte la forma 2 e la stima di τ."


def run(procs):
    verify_receipt()
    if (OUT / "RUN_RECEIPT_H3.json").exists():
        raise SystemExit("H3 refused: one run only (run receipt present)")
    _init()
    G = STATE["G"]
    # The grid mean at 10 % must be C1's M1 truth (same reference, same beta fit).
    i10 = int(np.flatnonzero(np.isclose(GRID, 0.10))[0])
    if not np.allclose(STATE["means"][i10], G.means[M1_KEY], rtol=1e-10, atol=1e-10):
        raise SystemExit("H3 refused: the grid mean at 10 % differs from the C1 M1 truth")
    obs = observed_drops()
    sims = {n: np.empty((len(GRID), N_SIM, 2)) for n in NOISE_SETS}
    cover = {d: np.empty((N_SIM, 2)) for d in COVERAGE}
    tasks = [(n, j) for n in NOISE_SETS for j in range(N_SIM)]
    with Pool(procs, initializer=_init) as pool:
        for i, (name, j, out) in enumerate(pool.imap_unordered(grid_task, tasks, chunksize=4)):
            sims[name][:, j, :] = out
            if (i + 1) % 300 == 0:
                print(f"H3 grid: {i + 1}/{len(tasks)}", flush=True)
        for d, j, v in pool.imap_unordered(cover_task, [(d, j) for d in COVERAGE for j in range(N_SIM)], chunksize=20):
            cover[d][j] = v
    summary = dict(status="post hoc, non cieco", T_med=G.reference["T_med"], u_med=STATE["um"],
                   grid=[float(GRID[0]), float(GRID[-1]), len(GRID)], n_sim=N_SIM, levels={})
    for k, lvl in enumerate(LEVELS):
        o = obs[lvl]
        cov = {}
        for d in COVERAGE:
            i = int(np.flatnonzero(np.isclose(GRID, d))[0])
            full = sims["primary"][:, :, k]
            two = one = 0
            for x in cover[d][:, k]:
                p_le, _, inside = confidence_set(full, x)
                two += bool(inside[i])                         # the true drop is in the published set
                ok = np.flatnonzero(p_le > ALPHA1)
                one += bool(len(ok) and GRID[ok.max()] >= d)   # the published one-sided limit U covers it (Codex)
            cov[f"{d:.2f}"] = dict(n=N_SIM, two_sided=dict(k=two, rate=two / N_SIM, wilson=E.wilson(two, N_SIM)),
                                   one_sided=dict(k=one, rate=one / N_SIM, wilson=E.wilson(one, N_SIM)))
        calibrated = all(v["two_sided"]["wilson"][0] >= COVER_MIN for v in cov.values())
        one_calibrated = all(v["one_sided"]["wilson"][0] >= COVER_MIN for v in cov.values())
        sets = {n: read_set(sims[n][:, :, k], o["drop"]) for n in NOISE_SETS}
        for s in sets.values():
            s["set_a"] = [[float(a_of(x, STATE["um"])) for x in piece] for piece in s["set"]]
            s["one_sided_upper_a"] = None if s["one_sided_upper"] is None else float(a_of(s["one_sided_upper"],
                                                                                          STATE["um"]))
        summary["levels"][lvl] = dict(observed=o, coverage=cov, calibrated=calibrated,
                                      one_sided_calibrated=one_calibrated, sets=sets, bootstrap=bootstrap(lvl, k + 1),
                                      reading=reading_text(lvl, o, sets["primary"], calibrated, one_calibrated))
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [dict(noise_set=n, j=j, delta=float(GRID[i]), drop_R1=sims[n][i, j, 0], drop_C2=sims[n][i, j, 1])
            for n in NOISE_SETS for i in range(len(GRID)) for j in range(N_SIM)]
    pd.DataFrame(rows).to_csv(OUT / "H3_GRID.csv", index=False, float_format="%.17g")
    pd.DataFrame([dict(delta_true=d, j=j, drop_R1=cover[d][j, 0], drop_C2=cover[d][j, 1])
                  for d in COVERAGE for j in range(N_SIM)]).to_csv(OUT / "H3_COVERAGE.csv", index=False,
                                                                    float_format="%.17g")
    (OUT / "H3_SUMMARY.json").write_text(json.dumps(summary, indent=1, default=float, ensure_ascii=False) + "\n")
    with (OUT / "RUN_RECEIPT_H3.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=E.sha(RECEIPT),
                       products={p: E.sha(OUT / p) for p in ("H3_SUMMARY.json", "H3_GRID.csv", "H3_COVERAGE.csv")}), f, indent=2)
        f.write("\n")
    print(json.dumps({l: summary["levels"][l]["reading"] for l in LEVELS}, ensure_ascii=False, indent=1))


# ----------------------------------------------------------------------------- receipt

def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_hmi_r1.py"),
             Path("scripts/eq8_hmi_protocolC1.py"), Path("scripts/eq8_arise_efficiency_e1.py"), FIT, C1.RECEIPT)
    return {str(p): E.sha(p) for p in paths}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("H3 freeze requires the final protocol and the written approval")
    C1.verify_receipt()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_H3", approval=approval, seed_base=SEED, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("H3 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_H3" or not r.get("approval", "").strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != inputs():
        raise SystemExit("H3 refused: receipt or fingerprints differ")
    C1.verify_receipt()


# ----------------------------------------------------------------------------- selftest

def selftest():
    rng = np.random.default_rng(11)
    # 1. Weights times counts = repeated rows (same a and beta).
    n = 300
    C = np.column_stack([np.ones(n), rng.normal(size=n)])
    w = rng.uniform(.5, 2, n)
    t2 = rng.uniform(0, 2, n)
    y = (C @ np.array([10.0, 1.0])) / (1 + .3 * t2) + rng.normal(0, .5, n)
    counts = rng.integers(0, 3, n).astype(float)
    lv = SimpleNamespace(C=C, w=w, sw=np.sqrt(w))
    a_counts = fit_a(y, lv, t2, counts)
    rep = np.repeat(np.arange(n), counts.astype(int))
    lv_rep = SimpleNamespace(C=C[rep], w=w[rep], sw=np.sqrt(w[rep]))
    a_rep = fit_a(y[rep], lv_rep, t2[rep])
    assert abs(a_counts - a_rep) < 1e-5, (a_counts, a_rep)
    assert abs(a_counts - .3) < .2
    # 2. Drop <-> a.
    for d in (0.0, .05, .1, .3, .6):
        assert abs(drop_of(a_of(d, .493), .493) - d) < 1e-12
    assert drop_of(5e-7, .5) == 0.0 and drop_of(2e-6, .5) > 0
    # 3. Test inversion with a border: estimator max(0, d + noise); coverage at 0 and 0.1, ties in favour at 0.
    grid = np.round(np.arange(0, .6001, .01), 2)
    sims = np.maximum(0, grid[:, None] + rng.normal(0, .05, (len(grid), 2000)))
    for d in (0.0, .10):
        i = int(np.flatnonzero(np.isclose(grid, d))[0])
        new = np.maximum(0, d + rng.normal(0, .05, 2000))
        cov = np.mean([confidence_set(sims[i:i + 1], x)[2][0] for x in new])
        assert cov >= .93, (d, cov)
    r = read_set(sims, 0.0, grid)
    assert r["contains_zero"] and r["contiguous"] and .05 < r["one_sided_upper"] < .12
    r = read_set(sims, .3, grid)
    assert not r["contains_zero"] and r["set"][0][0] > .15 and r["set"][0][1] < .45
    assert runs(np.array([1, 1, 0, 1, 0, 0, 1], bool), np.arange(7.0)) == [[0.0, 1.0], [3.0, 3.0], [6.0, 6.0]]
    # Monte Carlo rank: an observation beyond every simulation still has p = 1/(N + 1), never 0.
    p_le, p_ge, _ = confidence_set(np.zeros((1, 9)), 1.0)
    assert abs(p_le[0] - 1.0) < 1e-12 and abs(p_ge[0] - 0.1) < 1e-12
    # Reading: empty set and disjoint pieces are written out.
    empty = dict(set=[], contiguous=False, beyond_grid=False, contains_zero=False, one_sided_upper=None,
                 one_sided_beyond_grid=False)
    assert "vuoto" in reading_text("R1", dict(drop=.5), empty, True, True)
    two = dict(set=[[0.0, .05], [.08, .12]], contiguous=False, beyond_grid=False, contains_zero=True,
               one_sided_upper=.12, one_sided_beyond_grid=False)
    t = reading_text("C2", dict(drop=0.0), two, True, True)
    assert "disgiunte" in t and "iniettato" in t and "zero compatibile" in t and "12 %" in t
    t = reading_text("R1", dict(drop=0.0), two, False, True)
    assert "Insieme di confidenza non calibrato" in t and "unilaterale al 95 %: 12 %" in t   # independent outcomes
    t = reading_text("R1", dict(drop=0.0), two, True, False)
    assert "zero compatibile" in t and "Limite unilaterale non calibrato" in t
    end = dict(set=[[.3, .6]], contiguous=True, beyond_grid=True, contains_zero=False, one_sided_upper=.6,
               one_sided_beyond_grid=True)
    t = reading_text("R1", dict(drop=.5), end, True, True)
    assert "oltre la fine della griglia (60 %)" in t and "unilaterale al 95 %: oltre la griglia (60 %)" in t
    r = read_set(np.maximum(0, grid[:, None] + rng.normal(0, .01, (len(grid), 500))), .9, grid)
    assert not r["set"] and r["one_sided_beyond_grid"]                     # observation beyond every grid point
    print("H3 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run"))
    parser.add_argument("--approval", default="")
    parser.add_argument("--procs", type=int, default=12)
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    else:
        run(args.procs)


if __name__ == "__main__":
    main()
