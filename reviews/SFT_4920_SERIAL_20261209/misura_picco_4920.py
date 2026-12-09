"""Peak memory of Codex's serial variant on the geometry of verification pair 4920 (synthetic field; no observed map, no
result of the verification is read). Same domain as the runner's cost estimate (work_units: footprint +- 2 margins, 0.06 deg
cells), same gap and margins; one field type: the boundary test (wide and narrow boxes), then rotation and the transports
one at a time, as in the variant. ru_maxrss after each stage. Run in a unit with MemoryMax: a kill means the peak is above it."""
import importlib.util
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/gianluca/BL_v8_3_stable")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import sft_observed_verify_run as V  # noqa: E402
import sft_observed_dev_run as O  # noqa: E402  (paths of the original module: the copy sits elsewhere)

spec = importlib.util.spec_from_file_location("serial", HERE / "sft_observed_dev_run_serial.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
OUT = HERE / "PICCO_4920.json"
log = dict(started=time.strftime("%FT%T"), stages=[])


def stage(name, t0):
    log["stages"].append(dict(stage=name, seconds=round(time.time() - t0, 1),
                              peak_MiB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)))
    OUT.write_text(json.dumps(log, indent=1) + "\n")
    print(log["stages"][-1], flush=True)


rows, _ = V.preflight(ROOT / "docs/SFT_OBSERVED_CHOICE_REGISTER.md", ROOT / "docs/SFT_OBSERVED_CHOICE_REGISTER_FREEZE.json",
                      Path("/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/META.json"), ROOT / "reviews/SFT_VERIFY_RUN_20261207")
fr = pd.DataFrame(rows)
fr["HARPNUM"] = fr.HARPNUM.astype(int)
fp = pd.read_csv(O.SAMPLE_DIR / "FOOTPRINTS.csv")
u = R.work_units(fr[fr.HARPNUM == 4920], fp)[4920]
f = fp.set_index("HARPNUM").loc[4920]
gap = u["gap"]
m_lat, m_lon = R.P.margins(gap / R.C.DAY, (f.lat_lo, f.lat_hi))
lat_rng, lon_rng = u["lat"], u["lon"]
t0 = time.time()
rot = R.L.LocalBox(lat_rng, lon_rng, R.P.STEP, meridional=False, diffusion=False)
log.update(cells=int(rot.ny * rot.nx), estimate_cells=u["cells"], gap_days=gap / R.C.DAY, m_lat=m_lat, m_lon=m_lon,
           ny=rot.ny, nx=rot.nx, est_MB_runner=R.est_mb(u["cells"]))
y, x = np.meshgrid(rot.lat, rot.lon, indexing="ij")
yc, xc = 0.5 * (f.lat_lo + f.lat_hi), 0.5 * (f.lon_lo + f.lon_hi)
B0 = 900 * np.exp(-((y - yc - 0.5) ** 2 + (x - xc + 1) ** 2) / 2) - 900 * np.exp(-((y - yc + 0.5) ** 2 + (x - xc - 1) ** 2) / 2)
Cm = (np.abs(y - yc) < (f.lat_hi - f.lat_lo) / 2 + m_lat) & (np.abs(x - xc) < (f.lon_hi - f.lon_lo) / 2 + m_lon)
nz = np.abs(B0) > 1e-6
stage("setup", t0)
t0 = time.time()
b = R.boundary(rot, y[nz], x[nz], (B0 * rot.A)[nz], B0, Cm, rot.measures(B0, Cm), gap, m_lat, m_lon, lat_rng, lon_rng)
log["boundary_status"] = b.get("boundary_status")
stage("boundary (wide + narrow, variant)", t0)
t0 = time.time()
_ = rot.evolve(B0, gap)
rot._ops.clear()
stage("rotation", t0)
for name, par in R.P.TRANSPORTS.items():
    t0 = time.time()
    box = R.L.LocalBox(lat_rng, lon_rng, R.P.STEP, **par)
    _ = box.evolve(B0, gap)
    del box
    stage(f"transport {name}", t0)
log["finished"] = time.strftime("%FT%T")
OUT.write_text(json.dumps(log, indent=1) + "\n")
