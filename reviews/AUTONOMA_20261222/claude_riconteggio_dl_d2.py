"""Independent recount by Claude (22/12) of the exploratory D-L observed M1/M2 fit (docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md,
results/EQ8_D_L_EXPLORATORY/D2_EXPLORATORY.json). Frozen D-L code imported unchanged; nothing written in results/.
Recomputes: receipt and document fingerprints, the quasi-likelihoods at the reported optima (both seeds), Lambda_raw,
the stability rule, AIC/BIC with k = 12/13 and n = 2038 + 845, tau, the innovation statistics, the M1 = D1 check."""
import json, math, sys
import numpy as np
sys.path.insert(0, "scripts")
import eq8_dl_dynamo as DL
DL.verify_receipt()
r = json.load(open("results/EQ8_D_L_EXPLORATORY/D2_EXPLORATORY.json"))
d1 = json.load(open("results/EQ8_D_L/D1_OBS_FIT.json"))
assert r["doc_sha256"] == DL.D.sha(DL.BL / "docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md"), "doc sha"
yb, ya = DL.observed(); data, A = DL._data(); B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
n = int(np.isfinite(yb).sum() + np.isfinite(ya).sum()); assert n == r["n_obs"] == 2883, n
out = {}
for name, f in r["fits"].items():
    l1, l2 = DL.loglik(f["f1"]["p"], B), DL.loglik(f["f2"]["p"], B)
    out[name] = dict(ll1=l1, ll2=l2, d1=abs(l1 - f["f1"]["ll"]), d2=abs(l2 - f["f2"]["ll"]), Lam_raw=2 * (l2 - l1),
                     Lam_rep=f["Lam_raw"], stable=(f["f1"]["stable"], f["f2"]["stable"]), q=f["f2"]["p"]["q"], r=f["f2"]["p"]["r"],
                     max_par_diff_M1_M2=max(abs(f["f1"]["p"][k] - f["f2"]["p"][k]) for k in f["f1"]["p"]))
    print(name, json.dumps(out[name], default=float))
    assert out[name]["d1"] < 1e-6 and out[name]["d2"] < 1e-6 and abs(out[name]["Lam_raw"] - f["Lam_raw"]) < 1e-6
s = r["summary"]
assert abs(r["fits"]["primary"]["f1"]["ll"] - d1["ll"]) <= 1e-6
stable = all(f["f1"]["stable"] and f["f2"]["stable"] for f in r["fits"].values()) and \
    abs(r["fits"]["primary"]["Lam"] - r["fits"]["stability"]["Lam"]) <= 0.5
assert stable == s["Lam_stable"]
l1, l2 = s["ll_M1"], s["ll_M2"]
aic = (2 * 12 - 2 * l1, 2 * 13 - 2 * l2); bic = (12 * math.log(n) - 2 * l1, 13 * math.log(n) - 2 * l2)
assert np.allclose(aic, (s["AIC_M1"], s["AIC_M2"])) and np.allclose(bic, (s["BIC_M1"], s["BIC_M2"]))
assert s["tau_internal"] is None and s["M2"]["q"] == 0.0
assert len(DL.FREE["M1"]) == 12
st1 = DL.adequacy_stats(r["fits"]["primary"]["f1"]["p"], A, yb, ya)
st2 = DL.adequacy_stats(r["fits"]["primary"]["f2"]["p"], A, yb, ya)
dmax = max(max(abs(st1[k] - s["stats_M1"][k]), abs(st2[k] - s["stats_M2"][k])) for k in st1)
print("AIC", aic, "dAIC(M2-M1)", aic[1] - aic[0], "BIC", bic, "dBIC", bic[1] - bic[0])
print("Lam stable", stable, "|L1-L2|", abs(r["fits"]["primary"]["Lam"] - r["fits"]["stability"]["Lam"]),
      "gain Lam_raw/2", s["Lam_raw"] / 2, "max diff statistiche", dmax)
print("regime M2", s["regime_M2"]["regime"], "bordi M2", s["M2_at_bound"])
print("CONFERMO: nessuna discordanza")
