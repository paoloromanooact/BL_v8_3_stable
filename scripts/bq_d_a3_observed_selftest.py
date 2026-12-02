"""A3 authorization and scheduling regressions without reading a response."""

from datetime import datetime
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import bq_d_a3_observed as observed


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test():
    with TemporaryDirectory() as work:
        root = Path(work)
        manifest = f"{observed.PREP}/JOBS_DRAFT.csv"
        for name in (manifest, observed.DOC, observed.REGISTRY, observed.REFERENCE, "code.py", "input.csv"):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
        proposal = root / observed.PREP / "RECEIPT_PROPOSAL.json"
        proposal.write_text(json.dumps(dict(
            protocol_sha256=sha(root / observed.DOC), registry_sha256=sha(root / observed.REGISTRY),
            reference_masks_sha256=sha(root / observed.REFERENCE), jobs_sha256=sha(root / manifest),
            sources_sha256={"code.py": sha(root / "code.py")}, inputs_sha256={"input.csv": sha(root / "input.csv")},
            observed_response_read=False)))
        receipt = root / "receipt.json"
        record = dict(schema=observed.SCHEMA, authorized=True, scope=["A3"], approval="synthetic test",
                      not_blind="synthetic test", environment=observed.environment(),
                      frozen_at="2026-12-01T10:00:00+01:00",
                      proposal_sha256=sha(proposal), jobs_sha256=sha(root / manifest))
        receipt.write_text(json.dumps(record))
        args = SimpleNamespace(receipt=receipt, receipt_sha256=sha(receipt), check_only=True, model="D3", block=0)
        with (patch.object(observed, "ROOT", root),
              patch.object(observed, "job_metadata", return_value=(None,) * 4) as keys,
              patch.object(observed.bq_observed, "observed_gamma", side_effect=AssertionError("Tilt read"))):
            assert observed.run(args)["response_read"] is False
            for name in ("missing", "hash", "input", "unapproved", "empty_approval"):
                args.receipt = receipt if name != "missing" else root / "missing.json"
                (root / "input.csv").write_text("changed" if name == "input" else "input.csv")
                value = dict(record)
                if name == "unapproved":
                    value["authorized"] = False
                if name == "empty_approval":
                    value["approval"] = None
                receipt.write_text(json.dumps(value))
                args.receipt_sha256 = "0" * 64 if name == "hash" else sha(receipt)
                try:
                    observed.run(args)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"Bad receipt accepted: {name}")
            assert keys.call_count == 1

    daytime = datetime.fromisoformat("2026-12-02T15:00:00+01:00")
    evening = datetime.fromisoformat("2026-12-02T18:00:00+01:00")
    end = datetime.fromisoformat("2026-12-03T09:00:00+01:00")
    assert observed.window_deadline(None, evening) == end.timestamp()
    assert observed.window_deadline(None, end.replace(hour=8)) == end.timestamp()
    for now, requested in ((daytime, None), (evening, "2026-12-03T09:01:00+01:00"), (evening, "2026-12-03T08:30:00")):
        try:
            observed.window_deadline(requested, now)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid A3 time accepted")
    print("A3: accesso ai tilt bloccato per cinque ricevute non valide; controllo metadati e finestra notturna verificati.")


if __name__ == "__main__":
    test()
