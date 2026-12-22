"""Pilot (declared, not blind, 22/12): does scaling the observation sd of a and b remove the D1 innovation discrepancies
of D-L? Loglik and innovation statistics at the D1 M1 optimum, other parameters fixed; then a quick M1 refit with kappa
fixed. Frozen D-L code is imported unchanged; nothing written in results/."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "scripts")
import eq8_dl_dynamo as DL
yb, ya = DL.observed(); data, A0 = DL._data()
p = json.loads((DL.OUT / "D1_OBS_FIT.json").read_text())["p"]
fac = data["ev"].a_block.eq("faculae").to_numpy()
def acf(x, k):
    x = x[np.isfinite(x)]; x = x - x.mean(); return float(np.dot(x[:-k], x[k:]) / np.dot(x, x))
def stats(ka, kb, kf=1.0, pp=p):
    A = dict(A0, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    A["sda"] = A0["sda"] * np.where(fac, kf, ka)
    sb0 = DL.SIGMA_B; DL.SIGMA_B = sb0 * kb
    try:
        ll, ib, ia = DL.loglik(pp, A, innovations=True)
    finally:
        DL.SIGMA_B = sb0
    if ll is None: return None
    iam = ia[~fac & np.isfinite(ia)]; ibb = ib[np.isfinite(ib)]
    k = lambda z: float(np.mean(((z - z.mean()) / z.std()) ** 4))
    return dict(ka=ka, kb=kb, ll=round(ll, 2), sd_a=round(float(iam.std()), 3), acf1_a=round(acf(iam, 1), 3),
                acf6_a=round(acf(iam, 6), 3), kurt_a=round(k(iam), 2), sd_b=round(float(ibb.std()), 3),
                acf1_b=round(acf(ibb, 1), 3), kurt_b=round(k(ibb), 2))
import inspect
print("SIGMA_B usato da cpar:", "SIGMA_B" in inspect.getsource(DL.cpar))
for ka in (1.0, 0.7, 0.5, 0.35, 0.25):
    for kb in (1.0, 0.8, 0.6):
        print(json.dumps(stats(ka, kb)))
