import importlib.util
import json
from pathlib import Path
import resource
import sys

import numpy as np

root = Path('/home/gianluca/BL_v8_3_stable')
sys.path[:0] = [str(root / 'scripts'), str(root / 'python')]
import sft_observed_dev_run as original

if sys.argv[1] == 'serial':
    spec = importlib.util.spec_from_file_location('serial', Path(__file__).with_name('sft_observed_dev_run.py'))
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
else:
    runner = original

lat, lon = (-9, 9), (100, 130)
box = runner.L.LocalBox(lat, lon, runner.P.STEP, meridional=False, diffusion=False)
y, x = np.meshgrid(box.lat, box.lon, indexing='ij')
field = 950 * np.exp(-((y + 3)**2 +(x - 116)**2)) - 850 * np.exp(-((y + 1)**2 +(x - 114)**2))
mask = (y > -7) & (y < 7) & (x > 102) & (x < 128)
nonzero = np.abs(field) > 1e-10
values = runner.boundary(box, y[nonzero], x[nonzero], (field * box.A)[nonzero], field, mask, box.measures(field, mask), 825., 3., 3., lat, lon)
assert values['boundary_status'] == 'ok'
print(json.dumps({'peak_MiB': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), 'diagnostics': values}, sort_keys=True))
