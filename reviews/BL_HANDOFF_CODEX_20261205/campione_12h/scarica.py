"""Resumable download of the preselected public HMI epochs."""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import drms
import pandas as pd

out = Path(__file__).parent
root = Path('/home/gianluca/BL_v8_3_stable')
sys.path.insert(0, str(root / 'python'))
from sharpbl import download_records as dr

selection = pd.read_csv(out / 'MAPPE_MANCANTI.csv')
base = out / 'maps'
base.mkdir(exist_ok=True)
keys = [(int(r.HARPNUM), r.T_REC) for r in selection.itertuples()]
def complete(h, t):
    folder, stem = dr.record_dir(base, t), dr.file_stem(h, t)
    return all((folder / f'{stem}.{suffix}').is_file()
               for suffix in ('Br.fits', 'bitmap.fits', 'keys.json'))
pending = [(h,t) for h,t in keys if not complete(h,t)]
print(f'{len(keys)-len(pending)}/{len(keys)} già disponibili nel deposito', flush=True)
client = drms.Client()
with ThreadPoolExecutor(max_workers=5) as pool:
    for offset in range(0, len(pending), 25):
        batch = pending[offset:offset+25]
        for attempt in range(2):
            missing = [(h,t) for h,t in batch if not complete(h,t)]
            if not missing:
                break
            try:
                dr.do_batch(client, missing, base, pool)
            except Exception:
                if attempt:
                    raise
                time.sleep(3)
        print(f'{sum(complete(h,t) for h,t in keys)}/{len(keys)} epoche acquisite', flush=True)
missing = [(h,t) for h,t in keys if not complete(h,t)]
pd.DataFrame(missing, columns=['HARPNUM','T_REC']).to_csv(out/'DOWNLOAD_RESIDUI.csv', index=False)
if missing:
    sys.exit(f'{len(missing)} epoche non restituite da JSOC')
