"""D-L, exploratory observed M1/M2 fit outside the frozen protocol (docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md).

D1 of docs/PROTOCOL_EQ8_D_L.md gave 'modello inadeguato', so D2 is not part of the protocol run. At Gianluca's request
(22/12/2026) the observed pair fit is run anyway, as a declared descriptive deviation: no calibrated threshold, Lambda is
not a test, tau is not published. Uses the frozen driver unchanged (receipt verified)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_dl_dynamo as DL  # noqa: E402

OUT = DL.BL / "results/EQ8_D_L_EXPLORATORY"
DOC = DL.BL / "docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md"


def pair(B, seed):
    f = DL.fit_pair(B, seed=seed)
    return f


def stable_lam(fits):
    """Codex round 1: Lambda is 'stable' only if M1 and M2 are stable with both seeds and |L1 - L2| <= 0.5 (D1b rule)."""
    fs = [fits[k] for k in ("primary", "stability")]
    if not all(f["ok"] and f["f1"]["stable"] and f["f2"]["stable"] for f in fs):
        return False
    return bool(abs(fs[0]["Lam"] - fs[1]["Lam"]) <= DL.STABLE_TOL)


def main():
    DL.verify_receipt()
    if not (DL.OUT / "D1_NON_PROCEDE").is_file():
        raise SystemExit("exploratory D2 only after D1 stopped the protocol run")
    OUT.mkdir(parents=True, exist_ok=False)
    d1 = json.loads((DL.OUT / "D1_OBS_FIT.json").read_text())
    yb, ya = DL.observed()
    data, A = DL._data()
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    n_obs = int(np.isfinite(yb).sum() + np.isfinite(ya).sum())
    res = dict(stage="D-L D2 esplorativo, fuori protocollo", doc=str(DOC.relative_to(DL.BL)), doc_sha256=DL.D.sha(DOC),
               n_obs=n_obs, fits={})
    for name, seed in (("primary", DL.SEEDS["sobol"]), ("stability", DL.SEEDS["sobol_obs2"])):
        f = pair(B, seed)
        print(name, json.dumps(dict(ok=f["ok"], Lam=f.get("Lam"), Lam_raw=f.get("Lam_raw")), default=float), flush=True)
        if name == "primary":
            if not (f["f1"] and f["f1"]["ok"] and abs(f["f1"]["ll"] - d1["ll"]) <= 1e-6):
                res["fits"][name] = f
                res["stopped"] = "il fit di M1 non riproduce quello di D1"
                DL.write_json(OUT / "D2_EXPLORATORY.json", res)
                raise SystemExit(res["stopped"])
        res["fits"][name] = f
    f = res["fits"]["primary"]
    if f["ok"]:
        p2, l1, l2 = f["f2"]["p"], f["f1"]["ll"], f["f2"]["ll"]
        k1 = len(DL.FREE["M1"])
        res["summary"] = dict(
            ll_M1=l1, ll_M2=l2, Lam_obs=f["Lam"], Lam_raw=f["Lam_raw"],
            Lam_stability=res["fits"]["stability"].get("Lam"),
            Lam_stable=stable_lam(res["fits"]),
            log_quasi_lik_gain=f["Lam_raw"] / 2,
            AIC_M1=2 * k1 - 2 * l1, AIC_M2=2 * (k1 + 1) - 2 * l2,
            BIC_M1=k1 * math.log(n_obs) - 2 * l1, BIC_M2=(k1 + 1) * math.log(n_obs) - 2 * l2,
            M2=p2, M2_at_bound=f["f2"].get("at_bound"), M2_stable=f["f2"]["stable"],
            tau_internal=(math.sqrt(p2["r"] / p2["q"]) if p2["q"] > 0 else None),
            regime_M2=DL.regime(p2),
            stats_M1=DL.adequacy_stats(f["f1"]["p"], A, yb, ya), stats_M2=DL.adequacy_stats(p2, A, yb, ya),
            reading="descrittivo, modello inadeguato (D1), nessuna soglia calibrata: Λ non è un test, τ non pubblicabile")
    DL.write_json(OUT / "D2_EXPLORATORY.json", res)
    print(json.dumps(res.get("summary", {}), default=float, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
