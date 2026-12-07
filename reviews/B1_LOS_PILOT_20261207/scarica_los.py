"""B1, descriptive check of single-polarity patches: download the 6 full-disk HMI line-of-sight magnetograms of
reviews/B1_CODEX_20261207/MANIFEST_PILOTA_LOS_SEI_EPOCHE.csv (hmi.M_720s, segment 'magnetogram') with their keywords;
manifest with SHA-256. Network only (JSOC), no analysis. Files on /storage (large), manifest in the repository."""
import hashlib
import json
import math
import sys
from pathlib import Path

import drms
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl.download_records import JSOC, fetch  # noqa: E402

MAN = ROOT / "reviews/B1_CODEX_20261207/MANIFEST_PILOTA_LOS_SEI_EPOCHE.csv"
DEST = Path("/storage/shared/gianluca/HMI_M720s_B1_pilot")
OUT = Path(__file__).resolve().parent / "MANIFEST_LOS_SCARICATI.csv"
KEYS = ["T_REC", "T_OBS", "QUALITY", "CAR_ROT", "CRLN_OBS", "CRLT_OBS", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CDELT1", "CDELT2",
        "CROTA2", "RSUN_OBS", "RSUN_REF", "DSUN_OBS", "CTYPE1", "CTYPE2", "CUNIT1", "CUNIT2", "BUNIT"]


def clean(v):
    v = v.item() if hasattr(v, "item") else v
    return None if isinstance(v, float) and not math.isfinite(v) else v


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    m = pd.read_csv(MAN)
    client = drms.Client()
    rows = []
    for r in m.itertuples(index=False):
        spec = f"hmi.M_720s[{r.T_REC}]"
        stem = f"hmi.M_720s.{r.T_REC.replace('.', '').replace(':', '').replace('_TAI', '')}_TAI"
        fpath, kpath = DEST / f"{stem}.magnetogram.fits", DEST / f"{stem}.keys.json"
        try:
            keys, segs = client.query(spec, key=",".join(KEYS), seg="magnetogram")
            if len(keys) != 1:
                raise ValueError(f"{len(keys)} records for {spec}")
            meta = {k: clean(keys[k].iloc[0]) for k in keys.columns}
            if not fpath.exists():
                fetch(JSOC + segs["magnetogram"].iloc[0], fpath)
            kpath.write_text(json.dumps(meta, indent=0))
            rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, jsoc_record=spec, status="acquired", QUALITY=meta.get("QUALITY"),
                             path=str(fpath), bytes=fpath.stat().st_size, sha256=hashlib.sha256(fpath.read_bytes()).hexdigest(),
                             keys_sha256=hashlib.sha256(kpath.read_bytes()).hexdigest()))
        except Exception as exc:
            rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, jsoc_record=spec, status=f"error:{type(exc).__name__}:{exc}"))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    return 0 if all(x["status"] == "acquired" for x in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
