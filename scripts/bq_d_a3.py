"""BQ-D A3: training and block prediction with the full D1/D3 matrices."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.linalg import cho_solve, cho_solve_banded

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]

import bq_cv_psi_smc as driver
import bq_d_appendix as appendix
from sharpbl import bq_core as core, bq_cv as cv, bq_diag as diag, bq_robust as robust, bq_smc as smc

CANDIDATES = ("D1", "D3")
SEED_BASE = 36_475_000
BUFFER = 11
L2_SCALE = 0.5


@dataclass(frozen=True)
class Config:
    chains: int = 4
    warm: int = 300
    keep: int = 1500
    thin: int = 6
    particles: int = 500
    checkpoints: tuple[int, ...] = (240, 320, 400)


def seed_base(block, model):
    if not 0 <= block < 10:
        raise ValueError("A3 block must be between 0 and 9")
    return SEED_BASE + 1000 * (2 * block + CANDIDATES.index(model))


def subset(d, mask):
    """Rebuild the family structure without reconstructing the fixed effects."""
    selected = cv.subset(d, mask)
    selected.X = d.X[mask].copy()
    selected.m = d.m
    selected.vprior = d.vprior.copy()
    return selected


def block_state(train, verify, x, y_train, precision=None):
    """Same Gaussian block state as bq_smc, with the supplied D1/D3 subdesigns."""
    scale = L2_SCALE if precision is not None else 1.0
    state = core._system(train, x, y_train, precision, scale)
    pars = core.unpack(train, x)
    n_fixed = train.m
    cr_states, index = np.unique(verify.iu, return_inverse=True)
    identity = np.zeros((train.nx, len(cr_states)))
    identity[cr_states, np.arange(len(cr_states))] = 1.0
    state_cov = cho_solve_banded((state["cb"], False), identity)[cr_states]
    transfer = state["Sx_T"][cr_states]
    coef_cov = cho_solve(state["cs"], np.eye(n_fixed))
    coef_state_cov = -coef_cov @ transfer.T
    cr_mean = state["Sx_b"][cr_states] - transfer @ state["st"]

    _, family, counts = np.unique(verify.fam, return_inverse=True, return_counts=True)
    family_columns = np.full(len(counts), -1)
    repeated = np.flatnonzero(counts > 1)
    family_columns[repeated] = np.arange(len(repeated))
    individual_column = family_columns[family]

    n_cr = len(cr_states)
    shared_start = n_fixed + n_cr
    dimension = shared_start + len(repeated)
    mean = np.r_[state["st"], cr_mean, np.zeros(len(repeated))]
    cov = np.zeros((dimension, dimension))
    cov[:n_fixed, :n_fixed] = coef_cov
    cov[:n_fixed, n_fixed:shared_start] = coef_state_cov
    cov[n_fixed:shared_start, :n_fixed] = coef_state_cov.T
    cov[n_fixed:shared_start, n_fixed:shared_start] = state_cov + transfer @ coef_cov @ transfer.T
    cov[shared_start:, shared_start:] = np.eye(len(repeated)) * pars["sigma_f"] ** 2

    rows = np.zeros((verify.n, dimension))
    rows[:, :n_fixed] = verify.X
    rows[np.arange(verify.n), n_fixed + index] = 1.0
    has_family = individual_column >= 0
    rows[np.flatnonzero(has_family), shared_start + individual_column[has_family]] = 1.0
    var = (pars["sigma0"] * np.exp(pars["q"] * verify.lphi)) ** 2
    singleton_var = np.where(has_family, 0.0, pars["sigma_f"] ** 2)
    order = np.lexsort((np.arange(verify.n), verify.t))
    return dict(mu0=mean, Sig0=(cov + cov.T) * 0.5, A=rows[order], sig2=var[order],
                sf2_single=singleton_var[order], order=order, D=dimension)


def fit_training(train, y, seed, config, deadline):
    start = driver.x_start("L2", False)
    last_seconds = 0.0
    draws = []
    for chain in range(config.chains):
        if time.time() + last_seconds >= deadline:
            return None
        before = time.monotonic()
        rng = np.random.default_rng(seed + chain)
        init = start + rng.normal(0.0, 0.3, len(start))
        fit = robust.gibbs(train, y, init, config.warm, config.keep, rng, kind="L2",
                           keep_theta=False, keep_aux=True)
        draws.append((fit["psi"][config.thin - 1::config.thin], fit["aux"][config.thin - 1::config.thin]))
        last_seconds = max(last_seconds, time.monotonic() - before)
    return draws


def score_draw(train, verify, yt, yv, x, lam, seed, particles, control):
    block = block_state(train, verify, x, yt, lam)
    main = smc.smc_block(block, yv, "L2", particles, np.random.default_rng(seed))["score"]
    if not control:
        return float(main), None
    extra = smc.smc_block(block, yv, "L2", particles, np.random.default_rng(seed + 1))["score"]
    return float(main), float(extra)


def training_diagnostics(matrix, names):
    return [dict(parameter=name, **diag.diagnose(matrix[:, :, i])) for i, name in enumerate(names)]


def score_checkpoint(draws, config):
    est, mcse, ess = driver.score_and_mcse([r["score"] for r in draws], [r["chain"] for r in draws])
    size = len(draws)
    return dict(draws=size, score=est, mcse=mcse, ess_weights=ess,
                established=driver.establishes(size, config.checkpoints, mcse, ess))


def evaluate_block(parent, train_mask, verify_mask, response, model, seed,
                   config=Config(), deadline=math.inf, archive=None):
    """Compute one authorized job, optionally restoring and persisting its numerical state."""
    if (not config.checkpoints or tuple(sorted(set(config.checkpoints))) != config.checkpoints
            or any(n <= 0 or n % config.chains for n in config.checkpoints)):
        raise ValueError("Each checkpoint must be a positive, full round of chains")
    max_draws = config.checkpoints[-1]
    if max_draws > 400 or max_draws > config.chains * (config.keep // config.thin):
        raise ValueError("Draw budget exceeds the trained draws or the seed allocation")
    if len(seed_stream(seed, max_draws, config.chains)) != config.chains + 2 * max_draws:
        raise ValueError("Random streams overlap")
    parent = appendix.bayes_design(parent, model)
    train, verify = subset(parent, train_mask), subset(parent, verify_mask)
    yt, yv = np.asarray(response)[train_mask], np.asarray(response)[verify_mask]
    trained = archive.load_training() if archive is not None else None
    if trained is None:
        trained = fit_training(train, yt, seed, config, deadline)
        if trained is not None and archive is not None:
            archive.save_training(trained)
    draws = archive.load_draws() if archive is not None else []

    def result(status, diagnostics, checkpoints):
        data = dict(status=status, diagnostics=diagnostics, draws=draws, checkpoints=checkpoints)
        if archive is not None:
            archive.publish(data)
        return data

    if trained is None:
        return result("deadline_in_fit", [], [])
    matrix = np.stack([x for x, _ in trained])
    diagnostics = training_diagnostics(matrix, train.names())
    if not all(row["passes"] for row in diagnostics):
        return result("technical_failure", diagnostics, [])

    checkpoints = [score_checkpoint(draws[:n], config) for n in config.checkpoints if n <= len(draws)]
    if checkpoints and checkpoints[-1]["established"]:
        return result("established", diagnostics, checkpoints)
    last_seconds = max((row["seconds"] for row in draws), default=0.0)
    for i in range(len(draws), max_draws):
        if time.time() + last_seconds >= deadline:
            return result("deadline_in_score", diagnostics, checkpoints)
        before = time.monotonic()
        which, chain = divmod(i, config.chains)
        x, lam = trained[chain]
        draw_seed = seed + 10 + 2 * i
        score, control = score_draw(train, verify, yt, yv, x[which], lam[which],
                                    draw_seed, config.particles, which % 10 == 0)
        if not math.isfinite(score) or (control is not None and not math.isfinite(control)):
            return result("technical_failure_score", diagnostics, checkpoints)
        elapsed = time.monotonic() - before
        draws.append(dict(draw=i, chain=chain, iteration=config.warm + config.thin * (which + 1),
                          seed=draw_seed, score=score, control=control, seconds=elapsed))
        last_seconds = max(last_seconds, elapsed)
        n = len(draws)
        if n in config.checkpoints:
            checkpoints.append(score_checkpoint(draws, config))
            if checkpoints[-1]["established"]:
                return result("established", diagnostics, checkpoints)
        result("running", diagnostics, checkpoints)
    return result("score_not_established", diagnostics, checkpoints)


def seed_stream(seed, draws, chains):
    return set(range(seed, seed + chains)) | set(range(seed + 10, seed + 10 + 2 * draws))


def compare_scores(by_block):
    pairs = []
    for block, pair in sorted(by_block.items()):
        if any(pair.get(m, {}).get("status") != "established" for m in CANDIDATES):
            continue
        d1, d3 = (pair[m]["checkpoints"][-1] for m in CANDIDATES)
        pairs.append(dict(block=block, difference=d3["score"] - d1["score"],
                          mcse=math.hypot(d1["mcse"], d3["mcse"])))
    count = len(pairs)
    if count < 8:
        return dict(status="non stabilito", pairs=pairs)
    difference = math.fsum(p["difference"] for p in pairs)
    mcse = math.sqrt(math.fsum(p["mcse"] ** 2 for p in pairs))
    favoured = "D3" if difference > 2 * mcse else "D1" if difference < -2 * mcse else None
    return dict(status="completo" if count == 10 else "parziale", pairs=pairs,
                difference=difference, mcse=mcse, favoured=favoured)


def sha_array(a, dtype):
    return hashlib.sha256(np.asarray(a, dtype=dtype).tobytes()).hexdigest()


def manifest_rows():
    from sharpbl import bq_design
    design = appendix.L1.design(False)
    keys_sha256 = bq_design.keys_sha256(bq_design.design_frame())
    reference = ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/JOBS_OBSERVED.csv"
    with reference.open(newline="") as src:
        reference_masks = {int(r["block_id"]): (int(r["n_train"]), int(r["n_verify"]), r["mask_sha256"])
                 for r in csv.DictReader(src) if r["kind"] == "cv" and r["variant"] == "0"}
    rows = []
    config = Config()
    for i, block in enumerate(cv.cv_blocks(design.n_t)):
        train, verify = cv.cv_masks(design, block, BUFFER)
        n_train, n_verify = int(train.sum()), int(verify.sum())
        mask_sha256 = sha_array(np.column_stack((train, verify)), "uint8")
        if (n_train, n_verify, mask_sha256) != reference_masks[i]:
            raise ValueError(f"Training or verification mask differs in block {i}")
        for model in CANDIDATES:
            candidate = appendix.bayes_design(design, model)
            if np.linalg.matrix_rank(candidate.X[train]) != candidate.m:
                raise ValueError(f"Rank-deficient training design in block {i} {model}")
            rows.append(dict(block=i, model=model, kind="L2", buffer_cr=BUFFER, n_train=n_train, n_verify=n_verify,
                             keys_sha256=keys_sha256, mask_sha256=mask_sha256,
                             design_sha256=sha_array(candidate.X, "<f8"),
                             seed_base=seed_base(i, model), chains=config.chains, warm=config.warm, keep=config.keep,
                             thin=config.thin, particles=config.particles, checkpoints="240,320,400",
                             smc_reps=1, repeat_every=10, extra_reps=1))
    return rows


def selftest():
    from bq_core_selftest import dense_cov, synth_design
    rng = np.random.default_rng(2026120205)
    d = synth_design(rng, n_t=15, n=100)
    train, verify = cv.cv_masks(d, (6, 8), 1)
    y = rng.normal(0, 10.0, d.n)
    x = driver.x_start("L2", False)
    lam = rng.gamma(2.0, 0.5, int(train.sum()))
    for model in CANDIDATES:
        m = appendix.bayes_design(d, model)
        t, v = subset(m, train), subset(m, verify)
        assert np.array_equal(t.X, m.X[train])
        assert np.array_equal(v.X, m.X[verify])
        assert np.array_equal(t.vprior, m.vprior)
        state = block_state(t, v, x, y[train], lam)
        assert np.array_equal(state["A"][:, :m.m], v.X[state["order"]])
        pars = core.unpack(m, x)
        cov = dense_cov(m, pars) + (m.X * m.vprior) @ m.X.T
        variance = (pars["sigma0"] * np.exp(pars["q"] * m.lphi[train])) ** 2
        tr = np.flatnonzero(train)
        cov[tr, tr] += variance * (L2_SCALE / lam - 1.0)
        cvt = cov[np.ix_(verify, train)]
        dense_mean = cvt @ np.linalg.solve(cov[np.ix_(train, train)], y[train])
        np.testing.assert_allclose(state["A"] @ state["mu0"], dense_mean[state["order"]], atol=1e-10)
        cond_cov = cov[np.ix_(verify, verify)] - cvt @ np.linalg.solve(cov[np.ix_(train, train)], cvt.T)
        projected = (state["A"] @ state["Sig0"] @ state["A"].T +
                     np.diag(state["sig2"] + state["sf2_single"]))
        order = state["order"]
        np.testing.assert_allclose(projected, cond_cov[np.ix_(order, order)], atol=1e-10)
        scores = score_draw(t, v, y[train], y[verify], x, lam, 2026120219, 24, True)
        assert all(math.isfinite(z) for z in scores)
        assert scores == score_draw(t, v, y[train], y[verify], x, lam, 2026120219, 24, True)
        print(f"{model}: matrici, media e covarianza contro il riferimento denso; SMC L2 riproducibile")
    streams = [seed_stream(seed_base(b, m), 400, 4) for b in range(10) for m in CANDIDATES]
    assert len(set.union(*streams)) == sum(map(len, streams))
    a = dict(status="established", checkpoints=[dict(score=-10.0, mcse=0.1)])
    b = dict(status="established", checkpoints=[dict(score=-9.5, mcse=0.1)])
    pairs = {i: {"D1": a, "D3": b} for i in range(10)}
    compared = compare_scores(pairs)
    assert compared["status"] == "completo" and compared["favoured"] == "D3"
    assert math.isclose(compared["mcse"], math.sqrt(0.2))
    assert compare_scores({i: pairs[i] for i in range(8)})["status"] == "parziale"
    assert "favoured" not in compare_scores({i: pairs[i] for i in range(7)})
    stopped = evaluate_block(d, train, verify, y, "D3", 2026120219, deadline=0.0)
    assert stopped["status"] == "deadline_in_fit" and not stopped["checkpoints"]
    print("20 intervalli di semi distinti; MCSE aggregato, 8/10 e 7/10, arresto verificati")

    # Isolate the score loop from the deliberately short chain's diagnostic gate.
    from unittest.mock import patch
    small = Config(warm=30, keep=48, thin=3, particles=24, checkpoints=(8, 12))
    with patch.object(diag, "diagnose", return_value={"passes": True}):
        scored = evaluate_block(d, train, verify, y, "D3", 2026120219, config=small)
    assert scored["status"] == "score_not_established" and len(scored["draws"]) == 12
    assert [cp["draws"] for cp in scored["checkpoints"]] == [8, 12]
    assert [r["chain"] for r in scored["draws"]] == list(range(4)) * 3
    assert all(r["control"] is not None for r in scored["draws"][:4])
    assert all(r["control"] is None for r in scored["draws"][4:])
    print("Gibbs breve D3 e SMC in serie: 12 stime, 4 controlli, solo i checkpoint previsti")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--selftest", action="store_true")
    mode.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    rows = manifest_rows()
    with args.manifest.open("x", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"jobs": len(rows), "response_read": False, "status": "preparatorio"}))


if __name__ == "__main__":
    main()
