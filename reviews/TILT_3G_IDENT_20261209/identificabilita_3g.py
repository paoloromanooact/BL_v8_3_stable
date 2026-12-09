"""3g, identifiability diagnostic (no tilt read: the y and tilt columns are dropped). For the gradual forms of protocol §1:
hinge (t - t_max)+ in days and curvature tau^2 (tau = days since the first epoch of the region in the sample, proxy of E_h,
declared) - and, as a check, a linear time term t (expected collinear with LON). VIF of each term after regional effects,
LON, LON^2 and the flux slope x = s (ell - ellbar_h)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path("/home/gianluca/BL_v8_3_stable"); sys.path.insert(0, str(ROOT / "scripts"))
import tilt_disk_artefact_synth as A3
d = A3.load_module()
C, W, _, _ = A3.samples(d)
out = {}
for name, e in (("W_pm50", W), ("C_pm40", C)):
    e = e.drop(columns=["y", "sintilt", "tilt_deg"], errors="ignore")
    g = e.HARPNUM.to_numpy(); lon = e.LON_FWT.to_numpy(float)
    t = d.t_days(e.T_REC.to_numpy())
    tmax = d.t_days(e.T_MAX.astype(str).to_numpy())       # same label format as T_REC
    tau = t - pd.Series(t).groupby(g).transform("min").to_numpy()
    x = e.s.to_numpy(float) * d._demean(g, e.ell.to_numpy(float))[0]
    base = d._demean(g, lon, lon ** 2, x)
    X = np.column_stack(base)
    res = {}
    for lab, v in (("linear_time_t", t), ("hinge_after_max", np.maximum(t - tmax, 0.0)), ("curvature_tau2", tau ** 2)):
        vc = d._demean(g, v)[0]
        r = vc - X @ np.linalg.lstsq(X, vc, rcond=None)[0]
        vif = float((vc ** 2).sum() / max((r ** 2).sum(), 1e-300))
        corr_lon = float(np.corrcoef(vc, base[0])[0, 1])
        res[lab] = dict(vif=vif, residual_share=1 / vif, corr_with_LON_within=corr_lon)
    nb = pd.Series(t > tmax).groupby(g).agg(lambda s: s.any() and (~s).any())
    res["regions_both_sides_of_max"] = int(nb.sum()); res["regions_ge3_epochs"] = int((pd.Series(g).value_counts() >= 3).sum())
    out[name] = res
(Path(__file__).parent / "IDENTIFICABILITA_3G.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
