"""Checked observed entry point for one BQ-D A3 job."""

from __future__ import annotations

import argparse
import csv
from contextlib import contextmanager
from datetime import datetime, time, timedelta
from importlib.metadata import version
import json
import signal
from pathlib import Path
import sys
import time as wall_time
from zoneinfo import ZoneInfo


import bq_d_a3 as a3
import bq_d_a3_recount as recount
import bq_d_a3_run as runner
from sharpbl import bq_design, bq_observed

ROOT = Path(__file__).resolve().parents[1]
DOC = "docs/BQ_D_A3_IMPLEMENTATION_DRAFT.md"
REGISTRY = "docs/SEED_REGISTRY.md"
REFERENCE = "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/JOBS_OBSERVED.csv"
PREP = "reviews/BQ_D_A3_MANIFEST_20261202_PREP"
SCHEMA = "bq-d-a3-local-v1"
ZONE = ZoneInfo("Europe/Rome")


def environment():
    return {"python": sys.version.split()[0], **{name: version(name) for name in ("numpy", "pandas", "scipy")}}


def reject_external_processes(event, args):
    if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
        raise RuntimeError("External commands are forbidden in the A3 local driver")


def nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def verify_receipt(path, expected_sha):
    path = path.resolve()
    try:
        path.relative_to(ROOT)
    except ValueError as exc:
        raise ValueError("A3 receipt must belong to the same project snapshot") from exc
    if not path.is_file() or recount.file_sha(path) != expected_sha:
        raise ValueError("A3 receipt absent or fingerprint does not match")
    receipt = json.loads(path.read_text())
    if receipt.get("schema") != SCHEMA or receipt.get("authorized") is not True:
        raise ValueError("A3 receipt is not an approved local freeze")
    if receipt.get("scope") != ["A3"] or not nonempty_string(receipt.get("approval")):
        raise ValueError("A3 approval or scope is missing")
    if not nonempty_string(receipt.get("not_blind")) or receipt.get("environment") != environment():
        raise ValueError("A3 non-blindness declaration or run environment is invalid")
    when = datetime.fromisoformat(receipt["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZONE):
        raise ValueError("A3 receipt has an invalid time")
    proposal_path = ROOT / PREP / "RECEIPT_PROPOSAL.json"
    if receipt.get("proposal_sha256") != recount.file_sha(proposal_path):
        raise ValueError("A3 preparatory proposal changed after the receipt")
    proposal = json.loads(proposal_path.read_text())
    if proposal.get("observed_response_read") is not False:
        raise ValueError("A3 preparatory procedure has no metadata-only declaration")
    if receipt.get("jobs_sha256") != proposal["jobs_sha256"]:
        raise ValueError("A3 receipt and job manifest differ")
    paths = {
        DOC: proposal["protocol_sha256"],
        REGISTRY: proposal["registry_sha256"],
        REFERENCE: proposal["reference_masks_sha256"],
        f"{PREP}/JOBS_DRAFT.csv": proposal["jobs_sha256"],
        **proposal["sources_sha256"], **proposal["inputs_sha256"],
    }
    for name, expected in paths.items():
        p = (ROOT / name).resolve()
        p.relative_to(ROOT)
        if not p.is_file() or recount.file_sha(p) != expected:
            raise ValueError(f"A3 snapshot does not match: {name}")
    return receipt


def job_metadata(model, block):
    with (ROOT / PREP / "JOBS_DRAFT.csv").open(newline="") as src:
        rows = [r for r in csv.DictReader(src) if r["block"] == str(block) and r["model"] == model]
    if len(rows) != 1:
        raise ValueError(f"Expected one A3 manifest job for block {block}, {model}")
    regenerated = [r for r in a3.manifest_rows() if r["block"] == block and r["model"] == model]
    if len(regenerated) != 1 or rows[0] != {k: str(v) for k, v in regenerated[0].items()}:
        raise ValueError("A3 design, masks or job parameters differ from the approved row")
    d = a3.appendix.L1.design(False)
    keys = bq_design.design_frame()
    if bq_design.keys_sha256(keys) != rows[0]["keys_sha256"] or len(keys) != d.n:
        raise ValueError("A3 record keys differ")
    train, verify = a3.cv.cv_masks(d, a3.cv.cv_blocks(d.n_t)[block], a3.BUFFER)
    return d, keys, train, verify


def window_deadline(requested, now):
    hour = now.astimezone(ZONE).hour
    if 9 <= hour < 18:
        raise ValueError("A3 observed runs are allowed from 18:00 to 09:00 Europe/Rome")
    local = now.astimezone(ZONE)
    close_date = local.date() + timedelta(days=1 if hour >= 18 else 0)
    end = datetime.combine(close_date, time(9), ZONE)
    if requested is None:
        return end.timestamp()
    end_requested = datetime.fromisoformat(requested)
    if end_requested.tzinfo is None:
        raise ValueError("The A3 deadline must include its UTC offset")
    if not local < end_requested <= end:
        raise ValueError("The A3 deadline must fall before or at the end of the current window")
    return end_requested.timestamp()


@contextmanager
def stop_at(deadline):
    remaining = deadline - wall_time.time()
    if remaining <= 0:
        raise TimeoutError("A3 deadline reached before scoring")

    def expired(signum, frame):
        raise TimeoutError("A3 deadline reached; completed records are saved")

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, remaining)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def run(args):
    verify_receipt(args.receipt, args.receipt_sha256)
    if not args.check_only:
        deadline = window_deadline(args.deadline, datetime.now(ZONE))
    d, keys, train, verify = job_metadata(args.model, args.block)
    if args.check_only:
        return {"authorized": True, "response_read": False, "model": args.model, "block": args.block}
    with stop_at(deadline):
        y = bq_observed.observed_gamma(keys)
        result = runner.run_job(args.out, d, train, verify, y, args.model, args.block,
                                a3.seed_base(args.block, args.model), a3.Config(), deadline,
                                receipt_sha256=args.receipt_sha256)
    return {"status": result["status"], "draws": len(result["draws"]),
            "verified": recount.checked(args.out)["status"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--receipt-sha256", required=True)
    parser.add_argument("--model", choices=a3.CANDIDATES, required=True)
    parser.add_argument("--block", choices=range(10), type=int, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--deadline")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if not args.check_only and args.out is None:
        parser.error("--out required for computation")
    sys.addaudithook(reject_external_processes)
    try:
        print(json.dumps(run(args), ensure_ascii=False))
    except TimeoutError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(4) from exc
    except (ValueError, KeyError, OSError) as exc:
        print(f"A3 refused: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
