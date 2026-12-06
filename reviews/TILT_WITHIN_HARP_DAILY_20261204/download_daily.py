"""Download Br + bitmap (+ keys.json) of the daily epochs in DAILY_SELECTION.csv into data/sharp/fits_daily, reusing
python/sharpbl/download_records.py (archive files as-is, no export job, resumable: complete records are skipped).
    .venv/bin/python reviews/TILT_WITHIN_HARP_DAILY_20261204/download_daily.py [--limit N] [--batch 50] [--workers 3]"""
import argparse, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import drms, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import download_records as DR  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--limit", type=int, default=0); ap.add_argument("--batch", type=int, default=50); ap.add_argument("--workers", type=int, default=3)
a = ap.parse_args()
sel = pd.read_csv(Path(__file__).with_name("DAILY_SELECTION.csv"))
base = ROOT / "data/sharp/fits_daily"
todo = [(int(h), t) for h, t in zip(sel.HARPNUM, sel.T_REC) if not DR.complete(base, int(h), t)]
todo = todo[: a.limit] if a.limit else todo
batches = [todo[i:i + a.batch] for i in range(0, len(todo), a.batch)]
print(f"{time.strftime('%F %T')} selected {len(sel)}, to download {len(todo)} in {len(batches)} batches", flush=True)
client, total = drms.Client(), 0
with ThreadPoolExecutor(max_workers=a.workers) as pool:
    for i, rows in enumerate(batches, 1):
        for attempt in range(5):
            try:
                n, b = DR.do_batch(client, rows, base, pool); total += b
                print(f"{time.strftime('%F %T')} batch {i}/{len(batches)} records {n}/{len(rows)} total {total / 1e9:.2f} GB", flush=True)
                break
            except Exception as exc:
                print(f"{time.strftime('%F %T')} batch {i} attempt {attempt + 1} error {exc!r}", flush=True); time.sleep(60 * (attempt + 1))
        else:
            print(f"{time.strftime('%F %T')} batch {i} FAILED", flush=True)
missing = sum(not DR.complete(base, int(h), t) for h, t in zip(sel.HARPNUM, sel.T_REC))
print(f"{time.strftime('%F %T')} END: complete {len(sel) - missing}/{len(sel)}, missing {missing}", flush=True)
sys.exit(0 if missing == 0 else 1)
