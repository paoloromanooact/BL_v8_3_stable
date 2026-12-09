"""3f, identifiability diagnostic (no tilt read: only A, LON, flux, s of the W sample of 3a). How separable is a phase
step (A) from a smooth LON/LON^2 trend within regions? Within-region correlation of A and LON, longitude at the maximum,
variance inflation of the phase term after regional fixed effects, LON, LON^2 and the flux slope."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path("/home/gianluca/BL_v8_3_stable"); sys.path.insert(0, str(ROOT / "scripts"))
import tilt_disk_artefact_synth as A3
d = A3.load_module()
C, W, Wh, cw = A3.samples(d)
out = {}
for name, e in (("W_pm50", W), ("C_pm40", C)):
    e = e[np.isfinite(e.A)].drop(columns=["y"], errors="ignore")           # the tilt column is dropped, never used
    g = e.HARPNUM.to_numpy(); a = e.A.to_numpy(float); lon = e.LON_FWT.to_numpy(float)
    s = e.s.to_numpy(float); ell = e.ell.to_numpy(float)
    x = s * d._demean(g, ell)[0]
    ac, lc, l2c, xc = d._demean(g, a, lon, lon ** 2, x)
    X = np.column_stack([lc, l2c, xc])
    res = ac - X @ np.linalg.lstsq(X, ac, rcond=None)[0]
    vif = float((ac ** 2).sum() / max((res ** 2).sum(), 1e-300))
    both = e.groupby("HARPNUM").A.agg(lambda v: v.nunique() == 2)
    hh = both[both].index
    sub = e[e.HARPNUM.isin(hh)]
    r = [np.corrcoef(v.A, v.LON_FWT)[0, 1] for _, v in sub.groupby("HARPNUM") if v.LON_FWT.std() > 0 and v.A.std() > 0]
    lon_max = sub[sub.A == 1].groupby("HARPNUM").LON_FWT.min()        # first epoch after the maximum ~ longitude at the maximum
    out[name] = dict(n_epochs=int(len(e)), n_regions=int(e.HARPNUM.nunique()), regions_with_both_phases=int(len(hh)),
                     within_corr_A_LON_median=float(np.median(r)), within_corr_q10_q90=[float(np.quantile(r, .1)), float(np.quantile(r, .9))],
                     lon_at_first_after_epoch_q10_q50_q90=[float(x) for x in np.quantile(lon_max, [.1, .5, .9])],
                     share_max_east_of_CM=float((lon_max < 0).mean()),
                     vif_phase=vif, residual_share_of_phase_variance=float(1 / vif))
(Path(__file__).parent / "IDENTIFICABILITA.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
