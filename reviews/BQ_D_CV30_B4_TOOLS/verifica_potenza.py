"""Recount a B4-30 power run without opening the observed tilt results."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import quantiles


def recount(path, base_seed, reps):
    expected = {(k, r) for k in range(4) for r in range(reps)}
    seen = set()
    gains = {k: [] for k in range(4)}
    with path.open() as source:
        for line in source:
            row = json.loads(line)
            k, rep = row["k"], row["rep"]
            key = (k, rep)
            if key not in expected or key in seen:
                raise ValueError(f"Replica inattesa o duplicata: {key}")
            if row["n_blocks"] != 30 or row["seed"] != base_seed + 1000 * k + rep:
                raise ValueError(f"Disegno o seme inatteso per {key}")
            if len(row["blocks"]) != 30:
                raise ValueError(f"Numero di blocchi inatteso per {key}")
            seen.add(key)
            if row["complete"]:
                gain = math.fsum(block["D3"] - block["D1"] for block in row["blocks"])
                if not math.isfinite(gain) or not math.isclose(gain, row["gain"], abs_tol=1e-10):
                    raise ValueError(f"Guadagno incoerente per {key}")
                gains[k].append(gain)
    missing = Counter(k for k, _ in expected - seen)
    report = {
        "repliche_attese_per_scenario": reps,
        "repliche_mancanti": {k: missing[k] for k in gains},
        "repliche_complete": {k: len(v) for k, v in gains.items()},
        "repliche_incomplete": {k: reps - missing[k] - len(v) for k, v in gains.items()},
    }
    # An interrupted output never produces a threshold.
    if not missing and len(gains[0]) >= 2:
        qs = quantiles(gains[0], n=200, method="inclusive")
        threshold = math.ceil(2 * qs[194]) / 2
        report.update(
            quantili_nullo={"0.95": qs[189], "0.975": qs[194], "0.99": qs[197]},
            soglia_T_candidata=threshold,
            quote_sopra_T_tra_repliche_complete={
                k: sum(g > threshold for g in v) / len(v) if v else None
                for k, v in gains.items()
            },
        )
    return report, not missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reps_jsonl", type=Path)
    parser.add_argument("--base-seed", required=True, type=int)
    args = parser.parse_args()
    report, complete = recount(args.reps_jsonl, args.base_seed, 200)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if complete else 1)
