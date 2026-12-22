"""Independent recount by Claude (22/12) of the exploratory M-AQ observed M1/M2 fit (docs/EQ8_D_MAQ_D2_ESPLORATIVO.md,
results/EQ8_D_MAQ_EXPLORATORY/D2_EXPLORATORY.json). Frozen M-AQ driver imported unchanged; nothing written in results/."""
import json, math, sys
sys.path.insert(0, "scripts")
import eq8_maq_dynamo as M
import numpy as np
M.verify_receipt()
r = json.load(open("results/EQ8_D_MAQ_EXPLORATORY/D2_EXPLORATORY.json"))
d1 = json.load(open("results/EQ8_D_MAQ/D1_OBS_FIT.json"))
assert (M.OUT / "D1_NON_PROCEDE").is_file()
assert r["doc_sha256"] == M.D.sha(M.BL / "docs/EQ8_D_MAQ_D2_ESPLORATIVO.md"), "doc sha"
yb, ya = M.observed(); data, A = M._data(); B = M.with_obs(A, yb, ya)
n = int(np.isfinite(yb).sum() + np.isfinite(ya).sum()); assert n == r["n_obs"] == 2883
for name, f in r["fits"].items():
    l1, l2 = M.loglik(f["f1"]["p"], B), M.loglik(f["f2"]["p"], B)
    d = max(abs(f["f1"]["p"][k] - f["f2"]["p"][k]) for k in M.PARS)
    print(name, dict(ll1=l1, ll2=l2, Lam_raw=2 * (l2 - l1), rep=f["Lam_raw"], stable=(f["f1"]["stable"], f["f2"]["stable"]),
                     q=f["f2"]["p"]["q"], r=f["f2"]["p"]["r"], max_par_diff=d, n_failed=(f["f1"]["n_failed"], f["f2"]["n_failed"]),
                     rescue=(f["f1"]["rescue"], f["f2"]["rescue"])))
    assert abs(l1 - f["f1"]["ll"]) < 1e-6 and abs(l2 - f["f2"]["ll"]) < 1e-6 and abs(2 * (l2 - l1) - f["Lam_raw"]) < 1e-6
s = r["summary"]
assert abs(r["fits"]["primary"]["f1"]["ll"] - d1["ll"]) <= 1e-6
stable = all(f["f1"]["stable"] and f["f2"]["stable"] for f in r["fits"].values()) and \
    abs(r["fits"]["primary"]["Lam"] - r["fits"]["stability"]["Lam"]) <= 0.5
assert stable == s["Lam_stable"]
k1 = len(M.FREE["M1"]); assert k1 == 21
l1, l2 = s["ll_M1"], s["ll_M2"]
aic = (2 * k1 - 2 * l1, 2 * (k1 + 1) - 2 * l2); bic = (k1 * math.log(n) - 2 * l1, (k1 + 1) * math.log(n) - 2 * l2)
assert np.allclose(aic, (s["AIC_M1"], s["AIC_M2"])) and np.allclose(bic, (s["BIC_M1"], s["BIC_M2"]))
p2 = s["M2"]; tau = math.sqrt(p2["r"] / p2["q"]) if p2["q"] > 0 else None
assert tau == s["tau_internal"]
st1, st2 = M.adequacy_stats(r["fits"]["primary"]["f1"]["p"], A, yb, ya), M.adequacy_stats(p2, A, yb, ya)
dmax = max(max(abs(st1[k] - s["stats_M1"][k]), abs(st2[k] - s["stats_M2"][k])) for k in st1)
dm12 = max(abs(s["stats_M1"][k] - s["stats_M2"][k]) for k in st1)
print("dAIC", aic[1] - aic[0], "dBIC", bic[1] - bic[0], "Lam stabile", stable, "|L1-L2|",
      abs(r["fits"]["primary"]["Lam"] - r["fits"]["stability"]["Lam"]), "guadagno", s["Lam_raw"] / 2)
print("tau interno", tau, "regime", s["regime_M2"]["regime"], "bordi", s["M2_at_bound"])
print("scarto statistiche ricalcolate", dmax, "scarto M1-M2", dm12)
print("CONFERMO: nessuna discordanza")
