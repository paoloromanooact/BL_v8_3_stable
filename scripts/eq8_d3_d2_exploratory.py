"""D3-R (third dynamo family), exploratory observed M1/M2 fit outside the frozen protocol (docs/EQ8_D3_D2_ESPLORATIVO.md).
Only after D1 of docs/PROTOCOL_EQ8_D3.md stopped the protocol run (D1_NON_PROCEDE): as for D-L and M-AQ (task
reviews/AUTONOMA_20261222_SERA/COMPITO.md, step 3) the observed pair fit is run anyway, as a declared descriptive deviation written before
the run: no calibrated threshold, Lambda is not a test, tau is not published. Uses the frozen driver unchanged (receipt
verified); the two Sobol seeds registered for this purpose run in parallel."""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_d3_dynamo as M  # noqa: E402  (first: sets the single-thread BLAS environment before NumPy is imported)
import numpy as np  # noqa: E402

OUT = M.BL / "results/EQ8_D3_EXPLORATORY"
DOC = M.BL / "docs/EQ8_D3_D2_ESPLORATIVO.md"


def _pair(seed):
    yb, ya = M.observed()
    _, A = M._data()
    return M.fit_pair(M.with_obs(A, yb, ya), seed=seed)


def stable_lam(fits):
    """Lambda is 'stable' only if M1 and M2 are stable with both seeds and |L1 - L2| <= 0.5 (rule of D1b and D2)."""
    fs = [fits[k] for k in ("primary", "stability")]
    if not all(f["ok"] and f["f1"]["stable"] and f["f2"]["stable"] for f in fs):
        return False
    return bool(abs(fs[0]["Lam"] - fs[1]["Lam"]) <= M.STABLE_TOL)


def main():
    M.verify_receipt()
    if not (M.OUT / "D1_NON_PROCEDE").is_file():
        raise SystemExit("exploratory fit only after D1 stopped the protocol run")
    if not DOC.is_file():
        raise SystemExit("the deviation document must exist before the run")
    OUT.mkdir(parents=True, exist_ok=False)
    d1 = json.loads((M.OUT / "D1_OBS_FIT.json").read_text())
    if d1.get("ll") is None:                  # Codex: the observed D1 fit failed, the reproduction cannot be checked
        res = dict(stage="D3-R D2 esplorativo, fuori protocollo", doc=str(DOC.relative_to(M.BL)), doc_sha256=M.D.sha(DOC),
                   stopped="fit osservato di M1 di D1 fallito: riproduzione non verificabile, nessun fit esplorativo")
        M.DL.write_json(OUT / "D2_EXPLORATORY.json", res)
        raise SystemExit(res["stopped"])
    yb, ya = M.observed()
    data, A = M._data()
    n_obs = int(np.isfinite(yb).sum() + np.isfinite(ya).sum())
    res = dict(stage="D3-R D2 esplorativo, fuori protocollo", doc=str(DOC.relative_to(M.BL)), doc_sha256=M.D.sha(DOC),
               n_obs=n_obs, fits={})
    seeds = (("primary", M.SEEDS["sobol"]), ("stability", M.SEEDS["sobol_obs2"]))
    with Pool(2) as pool:
        fits = pool.map(_pair, [s for _, s in seeds])
    for (name, _), f in zip(seeds, fits):
        print(name, json.dumps(dict(ok=f["ok"], Lam=f.get("Lam"), Lam_raw=f.get("Lam_raw")), default=float), flush=True)
        res["fits"][name] = f
    f = res["fits"]["primary"]
    if not (f["f1"] and f["f1"]["ok"] and abs(f["f1"]["ll"] - d1["ll"]) <= 1e-6):
        res["stopped"] = "il fit di M1 non riproduce quello di D1"
        M.DL.write_json(OUT / "D2_EXPLORATORY.json", res)
        raise SystemExit(res["stopped"])
    if f["ok"]:
        p2, l1, l2 = f["f2"]["p"], f["f1"]["ll"], f["f2"]["ll"]
        k1 = len(M.FREE["M1"])
        res["summary"] = dict(
            ll_M1=l1, ll_M2=l2, Lam_obs=f["Lam"], Lam_raw=f["Lam_raw"],
            Lam_stability=res["fits"]["stability"].get("Lam"), Lam_stable=stable_lam(res["fits"]),
            log_quasi_lik_gain=f["Lam_raw"] / 2,
            AIC_M1=2 * k1 - 2 * l1, AIC_M2=2 * (k1 + 1) - 2 * l2,
            BIC_M1=k1 * math.log(n_obs) - 2 * l1, BIC_M2=(k1 + 1) * math.log(n_obs) - 2 * l2,
            M2=p2, M2_at_bound=f["f2"].get("at_bound"), M2_stable=f["f2"]["stable"],
            tau_internal=(math.sqrt(p2["r"] / p2["q"]) if p2["q"] > 0 else None),
            contamination_M2={k: p2[k] for k in M.MIX},
            regime_M2=M.regime(p2),
            stats_M1=M.adequacy_stats(f["f1"]["p"], A, yb, ya), stats_M2=M.adequacy_stats(p2, A, yb, ya),
            block_stats_M2=M.block_stats(p2, A, yb, ya),
            reading="descrittivo, modello inadeguato o non calibrato (D1), nessuna soglia calibrata: Λ non è un test, "
                    "τ non pubblicabile")
    else:
        res["summary"] = dict(reading="coppia di fit non riuscita: nessun Λ", reason=f.get("reason"))
    M.DL.write_json(OUT / "D2_EXPLORATORY.json", res)
    print(json.dumps(res.get("summary", {}), default=float, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
