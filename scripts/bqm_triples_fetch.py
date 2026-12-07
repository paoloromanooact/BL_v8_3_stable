"""Download for the BQ-M triples (frozen protocol docs/PROTOCOL_BQM_TERNE.md §5): A1 transport of the second MDI-HMI sample
(mdi_hmi_patch_download.run_sample, unchanged), every HTTP request counted (availability included), at most 300 requests,
512 MiB, 32 MiB per file, two attempts per item, stop after three consecutive failures of the same class.
Refused unless the protocol text, PAIRS.csv and TRIPLES.csv equal the freeze receipt.

    .venv/bin/python scripts/bqm_triples_fetch.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import mdi_hmi_patch_download as dl  # noqa: E402
import mdi_hmi_patch_io as io  # noqa: E402

BASE = io.INVENTORY / "bqm_triples_20261207"
PROTOCOL = ROOT / "docs/PROTOCOL_BQM_TERNE.md"
FREEZE = ROOT / "docs/PROTOCOL_BQM_TERNE_FREEZE.json"
REQUESTS_CAP = 300


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def use():
    fz = json.loads(FREEZE.read_text())
    if (sha(PROTOCOL), sha(BASE / "selection/PAIRS.csv"), sha(BASE / "selection/TRIPLES.csv")) != (fz["sha256"], fz["pairs_sha256"], fz["triples_sha256"]):
        raise SystemExit("refused: protocol or selection differs from the freeze receipt")
    io.use_sample(BASE, PROTOCOL, fz["sha256"], fz["pairs_sha256"], sha(BASE / "availability/SEGMENTS.csv"))


def main():
    use()
    req = json.loads((BASE / "availability/REQUESTS.json").read_text())
    prior_n, prior_s = len(req["requests"]), sum(r["seconds"] for r in req["requests"])
    prepared = dl.preflight_sample(prior_n, prior_s, REQUESTS_CAP)
    print(f"{len(prepared[0])} pairs; {len(prepared[1])} records; FITS estimate {prepared[-1]} bytes; prior requests {prior_n}")
    m = dl.run_sample(prepared, BASE / "patch_download", REQUESTS_CAP, 1e9)
    print(f"verified {len(m)} FITS")
    return 0 if len(m) == sum(map(len, prepared[1].values())) else 1


if __name__ == "__main__":
    sys.exit(main())
