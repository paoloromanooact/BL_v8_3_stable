#!/usr/bin/env python3
"""Dry check requested by Codex (round D3_D0): one stability refit of D1b (_stab_worker, second Sobol seed of the dry run) on
the first record of the dry alternative alt0, with the dry seeds everywhere (as `dry`), outside results/. Session helper."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/scripts")
import eq8_d3_dynamo as M  # noqa: E402

M.ADM_SEED, M.AMP_SEED = M.DRY_ADM_SEED, M.DRY_AMP_SEED
M.DL.ADM_SEED, M.DL.AMP_SEED = M.DRY_ADM_SEED, M.DRY_AMP_SEED
fams = json.loads(Path("/tmp/eq8_d3_dry1/D1B_FAMILIES.json").read_text())
tasks = M.d1b_tasks(fams, limit=2, limit_cal=10)
task = [t for t in tasks if t["key"] == "alt0:0"][0]
assert task["sobol2"] == M.DRY_SEEDS["sobol_obs2"], task["sobol2"]
t0 = time.time()
res = M._stab_worker(task)
res["seconds"] = time.time() - t0
res["sobol2"] = task["sobol2"]
M.DL.write_json(Path("/tmp/eq8_d3_dry1_stab.json"), res)
print(json.dumps(res, default=float))
