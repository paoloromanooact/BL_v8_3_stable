"""3e, POST-HOC exploration (not in amendment E1, declared after the observed fit): per-HARP contrasts of the 65 pairable
HARPs by tertile of the pairing flux x* = log10 P1, and their share of the unweighted and flux-weighted means.
Reads the observed daily tilt again (already unblinded by the E1 fit). Descriptive only: no interval is calibrated."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))
import tilt_3e_fit as F  # noqa: E402
import tilt_3e_prepost as T  # noqa: E402

e, hourly, tm, c, pairs, A = F.design()
y = F.observed_daily(e)
keys, d = T.contrasts(pairs, y)
_, lb, la = F.side_values(pairs, e.LON_FWT.to_numpy(float))
xs = np.array([pairs[k][0] for k in keys])
w = 10.0 ** xs
w = w / w.sum()
ref = json.loads((ROOT / "reviews/TILT_3E_OBSERVED_20261207/RESULT.json").read_text())
assert abs(d.mean() - ref["main_family"]["est"]) < 1e-12 and abs((w * d).sum() - ref["flux_weights"]["est"]) < 1e-12
cut = np.quantile(xs, [1 / 3, 2 / 3])
band = np.digitize(xs, cut)
rows = []
for b in range(3):
    m = band == b
    rows.append(dict(band=["bassa", "media", "alta"][b], n=int(m.sum()), x_range=[float(xs[m].min()), float(xs[m].max())],
                     mean_deg=float(d[m].mean()), sd_deg=float(d[m].std(ddof=1)), se_deg=float(d[m].std(ddof=1) / np.sqrt(m.sum())),
                     median_deg=float(np.median(d[m])), dlon_mean=float((la - lb)[m].mean()),
                     share_of_unweighted_sum=float(d[m].sum() / len(d)), weight_share=float(w[m].sum()),
                     share_of_weighted_mean=float((w[m] * d[m]).sum())))
top = np.argsort(-w)[:5]
out = dict(note="post hoc, descriptive, not part of E1", main=float(d.mean()), flux_weighted=float((w * d).sum()), tertile_cuts=cut.tolist(),
           bands=rows, top5_weights=[dict(harp=int(keys[i]), weight=float(w[i]), contrast_deg=float(d[i]), x=float(xs[i])) for i in top],
           spearman_contrast_vs_x=float(np.corrcoef(np.argsort(np.argsort(xs)), np.argsort(np.argsort(d)))[0, 1]))
(Path(__file__).parent / "RESULT_POSTHOC.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
