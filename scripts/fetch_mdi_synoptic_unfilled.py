#!/usr/bin/env python3
"""Download the unfilled MDI synoptic Mr maps (mdi.synoptic_Mr_96m, CR 1909-2104) for step C extended.

Acquisition only: no map values are read here (the blind coverage audit is a separate, reviewed script).
Writes into OUT: the FITS files, SHA256SUMS, PROVENANCE.json (query, request id, record list, missing CR).
Usage: python scripts/fetch_mdi_synoptic_unfilled.py EMAIL
"""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import drms

OUT = Path("/storage/shared/gianluca/MDI_synoptic_Mr_unfilled")
QUERY = "mdi.synoptic_Mr_96m[1909-2104]{data}"
CR_RANGE = range(1909, 2105)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    email = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    client = drms.Client(email=email)
    keys = client.query(QUERY.split("{")[0], key="CAR_ROT,T_START,T_STOP,CALVER64,BUNIT,CONTENT")
    present = sorted(int(c) for c in keys["CAR_ROT"])
    missing = [c for c in CR_RANGE if c not in present]
    print(f"records {len(present)}; missing CR {missing}", flush=True)

    req = client.export(QUERY, method="url", protocol="fits")
    print(f"request {req.id}", flush=True)
    req.wait(sleep=30, timeout=6 * 3600)
    if not req.has_succeeded():
        print(f"FAILED status {req.status}", flush=True)
        sys.exit(1)
    dl = req.download(str(OUT))
    files = sorted(Path(p).name for p in dl["download"] if p)
    print(f"downloaded {len(files)} files", flush=True)

    sums = [f"{sha256(OUT / n)}  {n}" for n in files]
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    prov = dict(
        query=QUERY,
        request_id=req.id,
        downloaded_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        drms_version=drms.__version__,
        n_records=len(present),
        missing_cr=missing,
        keywords=keys.astype(str).to_dict(orient="records"),
        files=files,
        note="Acquisition only; map values not read. Blind coverage audit is a separate reviewed script.",
    )
    (OUT / "PROVENANCE.json").write_text(json.dumps(prov, indent=1) + "\n")
    print("DONE", time.strftime("%H:%M"), flush=True)


if __name__ == "__main__":
    main()
