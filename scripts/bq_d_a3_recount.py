"""Recount an A3 score from saved training draws and SMC contributions."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_diag as diag

TERMINAL = {"established", "score_not_established", "technical_failure",
            "deadline_in_fit", "deadline_in_score", "technical_failure_score", "running"}


def file_sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_training(path, job, job_sha):
    config = job["config"]
    shape = (config["chains"], config["keep"] // config["thin"])
    with np.load(path, allow_pickle=False) as archive:
        if archive["job_sha256"].item() != job_sha:
            raise ValueError("Training belongs to a different job")
        psi, precision = archive["psi"], archive["precision"]
    if psi.shape != (*shape, len(job["parameter_names"])) or precision.shape != (*shape, job["n_train"]):
        raise ValueError("Training has incompatible dimensions")
    if not np.isfinite(psi).all() or not np.isfinite(precision).all() or (precision <= 0).any():
        raise ValueError("Training contains invalid draws")
    return psi, precision


def read_draws(draws, job):
    config = job["config"]
    chains = config["chains"]
    if len(draws) > max(config["checkpoints"]):
        raise ValueError("Too many SMC draws")
    for i, row in enumerate(draws):
        position, chain = divmod(i, chains)
        indices = ("draw", "chain", "iteration", "seed")
        valid = (all(type(row[key]) is int for key in indices)
                 and row["draw"] == i and row["chain"] == chain
                 and row["iteration"] == config["warm"] + (position + 1) * config["thin"]
                 and row["seed"] == job["seed_base"] + 10 + 2 * i
                 and (row["control"] is not None) == (position % 10 == 0))
        values = [row["score"], row["seconds"]] + ([] if row["control"] is None else [row["control"]])
        if not valid or not all(type(v) in (float, int) and math.isfinite(v) for v in values) or row["seconds"] < 0:
            raise ValueError(f"Unrecognized or invalid SMC draw {i}")
    return draws


def numerical_checkpoint(draws):
    """Independent log-mean-exp and weighted batch-means calculation."""
    shift = max(row["score"] for row in draws)
    weights = [math.exp(row["score"] - shift) for row in draws]
    total = math.fsum(weights)
    average = total / len(weights)
    ess = total * total / math.fsum(w * w for w in weights)

    batches = []
    for chain in sorted({row["chain"] for row in draws}):
        points = [w for w, row in zip(weights, draws) if row["chain"] == chain]
        count = min(10, len(points) // 2)
        if count < 2:
            return dict(draws=len(draws), score=shift + math.log(average), mcse=None,
                        ess_weights=ess, established=False)
        q, extra = divmod(len(points), count)
        begin = 0
        for batch in range(count):
            size = q + (batch < extra)
            offset = math.fsum(points[begin:begin + size]) - size * average
            batches.append((offset / total) ** 2)
            begin += size
    mcse = math.sqrt(len(batches) / (len(batches) - 1) * math.fsum(batches))
    return dict(draws=len(draws), score=shift + math.log(average), mcse=mcse,
                ess_weights=ess, established=mcse <= 0.1 and ess >= 100)


def same(saved, computed):
    if computed is None or isinstance(computed, bool):
        return saved is computed
    if isinstance(computed, (int, float)):
        return type(saved) in (float, int) and math.isclose(saved, computed, rel_tol=1e-10, abs_tol=1e-10)
    if isinstance(computed, list):
        return isinstance(saved, list) and len(saved) == len(computed) and all(same(a, b) for a, b in zip(saved, computed))
    if isinstance(computed, dict):
        return isinstance(saved, dict) and saved.keys() == computed.keys() and all(same(saved[k], v) for k, v in computed.items())
    return saved == computed


def checked(run):
    job_path = run / "JOB.json"
    job_sha = file_sha(job_path)
    job = json.loads(job_path.read_text())
    saved = json.loads((run / "RESULT.json").read_text())
    if saved["job_sha256"] != job_sha or saved["status"] not in TERMINAL:
        raise ValueError("Result does not belong to this job")
    draws = read_draws(saved["draws"], job)
    training = run / "TRAINING.npz"
    status = saved["status"]
    if status == "deadline_in_fit":
        if draws or saved["diagnostics"] or saved["checkpoints"] or saved["training_sha256"] is not None:
            raise ValueError("A fit interruption has unexpected scores or diagnostics")
        return {"status": status, "draws": 0, "checkpoints": []}
    if file_sha(training) != saved["training_sha256"]:
        raise ValueError("Training checksum differs from the score")
    psi, _ = read_training(training, job, job_sha)
    check = [bool(diag.diagnose(psi[:, :, i])["passes"]) for i in range(psi.shape[-1])]
    passes = all(check)
    saved_diagnostics = saved["diagnostics"]
    if [row["parameter"] for row in saved_diagnostics] != job["parameter_names"]:
        raise ValueError("Training diagnostics do not match the job")
    if any(row["passes"] is not verdict for row, verdict in zip(saved_diagnostics, check)):
        raise ValueError("Stored diagnostic verdict differs from the recount")
    checkpoints = [numerical_checkpoint(draws[:n]) for n in job["config"]["checkpoints"] if n <= len(draws)]
    if not same(saved["checkpoints"], checkpoints):
        raise ValueError("Checkpoint statistics differ from the recount")
    reached = bool(checkpoints and checkpoints[-1]["established"])
    if reached and len(draws) != checkpoints[-1]["draws"]:
        raise ValueError("A score contains draws after its established checkpoint")
    if any(cp["established"] for cp in checkpoints[:-1]):
        raise ValueError("A score continued after an established checkpoint")
    if (status == "established") != reached or (status == "technical_failure") == passes:
        raise ValueError("Stored verdict differs from the numerical and training gates")
    if not passes and (draws or checkpoints):
        raise ValueError("A failed training has SMC scores")
    if status == "score_not_established" and len(draws) != max(job["config"]["checkpoints"]):
        raise ValueError("A final score did not exhaust the configured draw budget")
    return dict(status=status, draws=len(draws), checkpoints=checkpoints)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    print(json.dumps(checked(args.run), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
