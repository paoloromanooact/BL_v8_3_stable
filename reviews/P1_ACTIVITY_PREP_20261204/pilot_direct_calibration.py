"""Development comparison for a directly calibrated studentized P1 contrast."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.stats import binomtest, norm

from pilot_bootstrap import simulate
from pilot_refit import base, design, fit, flux

N = 80
WORKERS = 2
SCENARIOS = ("moderate_gaussian", "persistent_t4")
OUT = Path(__file__).with_name("DIRECT_20261204")
SEED = 2026120405


def one_case(job):
    split, scenario, replica = job
    persistent = scenario == "persistent_t4"
    rng = np.random.default_rng(np.random.SeedSequence(
        [SEED, split, SCENARIOS.index(scenario), replica]
    ))
    y = simulate(rng, design.X @ base, phi=.9 if persistent else .45, kappa=.5,
                 ar_sd=6, family_sd=4, residual_sd=28 * np.exp(-.25 * flux),
                 heavy=persistent)
    result = fit(y)
    statistic = None
    if result is not None and np.isfinite(result[0]) and np.isfinite(result[1]) and result[1] > 0:
        statistic = float(result[0] / result[1])
    return dict(split=split, scenario=scenario, replica=replica, statistic=statistic)


def run_split(pool, split):
    p = OUT / f"SPLIT{split}.jsonl"
    rows = [json.loads(line) for line in p.read_text().splitlines()] if p.exists() else []
    done = {(r["scenario"], r["replica"]) for r in rows}
    jobs = [(split, scenario, replica) for scenario in SCENARIOS for replica in range(N)
            if (scenario, replica) not in done]
    with p.open("a") as out:
        for record in pool.map(one_case, jobs, chunksize=4):
            print(json.dumps(record), file=out, flush=True)
            rows.append(record)
            if len(rows) % 40 == 0:
                print(f"split {split}: {len(rows)}/{len(SCENARIOS) * N}", flush=True)
    return rows


def by_scenario(rows, scenario):
    return [r["statistic"] for r in rows if r["scenario"] == scenario]


def coverage(stats, threshold):
    covered = sum(v is not None and abs(v) <= threshold for v in stats)
    ci = binomtest(covered, len(stats)).proportion_ci(confidence_level=.95, method="exact")
    return dict(covered=covered, total=len(stats), ci95=[ci.low, ci.high])


def main():
    OUT.mkdir(exist_ok=True)
    source = Path(__file__).resolve().parent
    core_path = Path(__import__("sharpbl.bq_core", fromlist=["x"]).__file__)
    paths = [source / name for name in ("pilot_direct_calibration.py", "pilot_bootstrap.py", "pilot_refit.py")]
    paths.append(core_path)
    config = dict(n=N, workers=WORKERS, scenarios=list(SCENARIOS), seed=SEED,
                  alpha=.05, sources={p.name: sha256(p.read_bytes()).hexdigest() for p in paths})
    manifest = OUT / "CONFIG.json"
    if manifest.exists() and json.loads(manifest.read_text()) != config:
        raise SystemExit("Previous run has a different configuration")
    manifest.write_text(json.dumps(config, indent=2) + "\n")
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        calibration = run_split(pool, 0)
        rank = int(np.ceil((N + 1) * .95))
        limits = {}
        for scenario in SCENARIOS:
            values = by_scenario(calibration, scenario)
            magnitudes = sorted(abs(t) if t is not None else float("inf") for t in values)
            limit = float(magnitudes[rank - 1])
            if not np.isfinite(limit):
                raise SystemExit(f"No finite critical value in {scenario}; too many failed fits")
            limits[scenario] = limit
        threshold = max(limits.values())
        frozen = dict(rank=rank, per_scenario_limit=limits, common_limit=threshold)
        (OUT / "LIMITS.json").write_text(json.dumps(frozen, indent=2) + "\n")
        print(json.dumps(frozen), flush=True)
        validation = run_split(pool, 1)
    results = {}
    for scenario in SCENARIOS:
        values = by_scenario(validation, scenario)
        results[scenario] = dict(direct=coverage(values, threshold),
                                 nominal=coverage(values, norm.ppf(.975)),
                                 failures=sum(v is None for v in values))
    summary = dict(limits=frozen, validation=results, seconds=round(perf_counter()-start, 2))
    (OUT / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
