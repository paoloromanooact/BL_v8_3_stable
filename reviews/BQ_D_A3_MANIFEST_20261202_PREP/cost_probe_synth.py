"""One fixed-psi SMC estimate per block, timing only. HMI metadata, synthetic response."""
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/scripts")

def denied(*args, **kwargs):
    raise AssertionError("This timing run does not allow subprocesses")

subprocess.Popen = denied
import numpy as np
import bq_d_a3 as a

rng = np.random.default_rng(np.random.SeedSequence(2026120219))
d = a.appendix.L1.design(False)
candidate = a.appendix.bayes_design(d, "D3")
x = a.driver.x_start("L2", False)
scale = np.exp(x[0] + x[1] * d.lphi) * np.sqrt(0.5)
y = (np.array([22., 18., 27., 23., -4., 9.5]) @ candidate.X.T
     + scale * rng.standard_t(4, d.n))
records = []
for block in (5, 8):
    tr, va = a.cv.cv_masks(d, a.cv.cv_blocks(d.n_t)[block], a.BUFFER)
    train, verify = a.subset(candidate, tr), a.subset(candidate, va)
    lam = rng.gamma(2.0, 0.5, train.n)
    smc_seed = int(rng.integers(10**9, 2 * 10**9))
    start = time.monotonic()
    value, _ = a.score_draw(train, verify, y[tr], y[va], x, lam, smc_seed, 500, False)
    assert np.isfinite(value)
    row = dict(block=block, n_verify=verify.n, n_train=train.n, seconds=time.monotonic() - start,
               model="D3", particles=500, evaluated_draws=1, fixed_psi=True, observed_response_read=False)
    records.append(row)
    Path(__file__).with_name("RESULT.json").write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(row), flush=True)
