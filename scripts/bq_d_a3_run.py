"""A3 job archive and synthetic command. No observed response entry point."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import fcntl
import json
import math
from pathlib import Path
import tempfile

import numpy as np

import bq_d_a3 as a3
import bq_d_a3_recount as recount


def normalize(value):
    """Normalize provenance and diagnostic values to strict JSON."""
    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [normalize(item) for item in value]
    if isinstance(value, np.generic):
        return normalize(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_json(path, value):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as out:
        json.dump(normalize(value), out, ensure_ascii=False, indent=2, allow_nan=False)
        out.write("\n")
        temporary = Path(out.name)
    temporary.replace(path)


class RunArchive:
    """One locked run. Store the complete training and each complete SMC estimate atomically."""

    def __init__(self, path, job):
        self.path = path
        self.job = normalize(job)
        self.job_file = path / "JOB.json"
        if self.job_file.exists():
            if json.loads(self.job_file.read_text()) != self.job:
                raise ValueError("Cannot resume a different job or changed code")
        else:
            if (path / "TRAINING.npz").exists() or (path / "RESULT.json").exists():
                raise ValueError("Run artifacts lack a job description")
            write_json(self.job_file, self.job)
        self.job_sha = recount.file_sha(self.job_file)
        self.training = path / "TRAINING.npz"
        self.result = path / "RESULT.json"
        self.training_sha = recount.file_sha(self.training) if self.training.exists() else None
        self.saved = json.loads(self.result.read_text()) if self.result.exists() else None

    def load_training(self):
        if self.saved is not None:
            if self.saved["job_sha256"] != self.job_sha:
                raise ValueError("Result job checksum differs")
            expected = self.saved["training_sha256"]
            if expected != self.training_sha and (expected is not None or self.saved["status"] != "deadline_in_fit"):
                raise ValueError("Training changed since the saved result")
        if not self.training.exists():
            return None
        psi, precision = recount.read_training(self.training, self.job, self.job_sha)
        return list(zip(psi, precision))

    def save_training(self, trained):
        psi, precision = (np.stack(group) for group in zip(*trained))
        with tempfile.NamedTemporaryFile("wb", dir=self.path, delete=False) as out:
            np.savez(out, psi=psi, precision=precision, job_sha256=self.job_sha)
            temporary = Path(out.name)
        temporary.replace(self.training)
        self.training_sha = recount.file_sha(self.training)

    def load_draws(self):
        if not self.saved:
            return []
        rows = recount.read_draws(self.saved["draws"], self.job)
        if rows and not self.training.exists():
            raise ValueError("SMC draws lack the corresponding training")
        recount.checked(self.path)
        return rows

    def publish(self, result):
        write_json(self.result, dict(result, job_sha256=self.job_sha, training_sha256=self.training_sha))


def run_job(path, d, train, verify, y, model, blk, seed, config, deadline=math.inf, *, receipt_sha256=None):
    """Persist a synthetic job or a job already authorized by the observed entry point."""
    path.mkdir(parents=True, exist_ok=True)
    job = dict(
        model=model, block=blk, mode="synthetic" if receipt_sha256 is None else "observed",
        receipt_sha256=receipt_sha256, seed_base=seed, config=asdict(config),
        n_train=int(train.sum()), n_verify=int(verify.sum()),
        mask_sha256=a3.sha_array(np.column_stack((train, verify)), "uint8"),
        response_sha256=a3.sha_array(y, "<f8"),
        design_sha256=a3.sha_array(a3.appendix.bayes_design(d, model).X, "<f8"),
        parameter_names=d.names(),
        code_sha256={str(Path(file).resolve().name): recount.file_sha(file) for file in (
            __file__, a3.__file__, recount.__file__, a3.core.__file__, a3.smc.__file__,
            a3.cv.__file__, a3.driver.__file__, a3.appendix.__file__, a3.diag.__file__, a3.robust.__file__
        )},
    )
    with (path / "LOCK").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        archive = RunArchive(path, job)
        return a3.evaluate_block(d, train, verify, y, model, seed, config=config, deadline=deadline, archive=archive)


def fixture():
    rng = np.random.default_rng(2026120205)
    from bq_core_selftest import synth_design

    d = synth_design(rng, n_t=15, n=100)
    train, verify = a3.cv.cv_masks(d, (6, 8), 1)
    return d, train, verify, rng.normal(0.0, 10.0, d.n)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", choices=a3.CANDIDATES, default="D3")
    args = parser.parse_args()
    d, train, verify, y = fixture()
    config = a3.Config(warm=30, keep=48, thin=3, particles=24, checkpoints=(8, 12))
    result = run_job(args.out, d, train, verify, y, args.model, 0, 2026120219, config)
    print(json.dumps({"status": result["status"], "draws": len(result["draws"])}))


if __name__ == "__main__":
    main()
