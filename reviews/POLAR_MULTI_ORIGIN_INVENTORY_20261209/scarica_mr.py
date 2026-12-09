"""Download of the unfilled HMI synoptic Mr maps for the multi-origin polar protocol (draft), with a manifest.

Source: JSOC static directory https://jsoc1.stanford.edu/data/hmi/synoptic/hmi.Synoptic_Mr.<CR>.fits (the same used for B1).
Target: /storage/shared/gianluca/HMI_synoptic_Mr_unfilled/. Sequential, one file at a time, 2 s pause, 3 attempts with
back-off. Each file goes to <name>.part, then it is kept only if the size is the expected one and the FITS header says
CAR_ROT = CR; then SHA-256 and a manifest row (CSV, appended). Files already present are checked the same way and listed,
not downloaded again. Reads no polar field.

    .venv/bin/python reviews/POLAR_MULTI_ORIGIN_INVENTORY_20261209/scarica_mr.py --minimal [--limit N]
    .venv/bin/python reviews/POLAR_MULTI_ORIGIN_INVENTORY_20261209/scarica_mr.py --continuous [--limit N]
"""
import argparse
import csv
import hashlib
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from astropy.io import fits

URL = "https://jsoc1.stanford.edu/data/hmi/synoptic/hmi.Synoptic_Mr.{cr}.fits"
DEST = Path("/storage/shared/gianluca/HMI_synoptic_Mr_unfilled")
SIZE = 20744640
HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "MANIFEST_MR_UNFILLED.csv"
FIELDS = ["CR", "filename", "url", "bytes", "sha256", "CAR_ROT", "T_OBS", "T_STOP", "status", "checked_at"]


def minimal_crs():
    need = set()
    for a, b in ((2097, 2224), (2225, 2316)):
        for h in (7, 13):
            for o in range(a, b - h + 1, 3):
                need |= {o, o + h}
    return sorted(need)


def check(path, cr):
    if path.stat().st_size != SIZE:
        return None, f"size {path.stat().st_size} != {SIZE}"
    with fits.open(path) as h:
        hd = next(x.header for x in h if x.data is not None)
    if int(hd.get("CAR_ROT", -1)) != cr:
        return None, f"CAR_ROT {hd.get('CAR_ROT')} != {cr}"
    return hd, ""


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(writer, cr, path, hd, status):
    writer.writerow(dict(CR=cr, filename=path.name, url=URL.format(cr=cr), bytes=path.stat().st_size, sha256=sha(path),
                         CAR_ROT=hd["CAR_ROT"], T_OBS=hd.get("T_OBS", ""), T_STOP=hd.get("T_STOP", ""), status=status,
                         checked_at=datetime.now(timezone.utc).isoformat(timespec="seconds")))


def main(crs, limit):
    new = not MANIFEST.exists()
    done = 0
    with MANIFEST.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        for cr in crs:
            path = DEST / f"hmi.Synoptic_Mr.{cr}.fits"
            if path.exists():
                hd, why = check(path, cr)
                if hd is None:
                    print(f"CR {cr}: local file fails the check ({why}) - left as is, not replaced", flush=True)
                    continue
                record(w, cr, path, hd, "already_local")
                fh.flush()
                continue
            if limit is not None and done >= limit:
                continue
            part = path.with_suffix(".fits.part")
            for attempt in range(3):
                try:
                    urllib.request.urlretrieve(URL.format(cr=cr), part)
                    hd, why = check(part, cr)
                    if hd is None:
                        raise ValueError(why)
                    part.rename(path)
                    record(w, cr, path, hd, "downloaded")
                    fh.flush()
                    done += 1
                    print(f"CR {cr}: ok", flush=True)
                    break
                except Exception as e:  # noqa: BLE001
                    print(f"CR {cr}: attempt {attempt + 1} failed ({e})", flush=True)
                    part.unlink(missing_ok=True)
                    time.sleep(10 * (attempt + 1))
            time.sleep(2)
    print(f"downloaded {done}; manifest {MANIFEST}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--minimal", action="store_true", help="the 140 origin/target CRs of the proposed calendar")
    g.add_argument("--continuous", action="store_true", help="every CR 2096-2316")
    ap.add_argument("--limit", type=int, help="download at most N new files (test)")
    a = ap.parse_args()
    main(minimal_crs() if a.minimal else list(range(2096, 2317)), a.limit)
