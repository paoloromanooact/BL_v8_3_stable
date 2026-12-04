import importlib.util, math, tracemalloc, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("pilot", "/home/gianluca/BL_wt_mapbip/scripts/sft_map_bipole_pilot.py")
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P); C = P.C
def ncells(R, s): return int(math.ceil(R/s)) * max(8, int(math.ceil(2*math.pi*R/s)))
for half, smin, smax in ((5, 1.0, 2.0), (8, 0.8, 3.0), (10, 0.7, 4.0), (10, 0.5, 4.0)):
    n = ncells(math.radians(half+8*smax), math.radians(smin/10))
    tracemalloc.start(); b = C.gaussian_bipole((10.0, 10.0+half), (10.0, 10.0-half), smax, smin, 1e22)
    cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop(); del b
    print(f"cells {n:>10d}  peak {peak/1e9:6.3f} GB  bytes/cell {peak/n:6.1f}", flush=True)
