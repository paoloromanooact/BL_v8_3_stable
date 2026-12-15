#!/usr/bin/env python3
"""Eq. (8) step E, short pilot E-a2 OUTSIDE any freeze (declared): threshold-free proxy, predictors only, no response.

A_nf = sum |B| / N_finite over 0-40 deg per hemisphere (no B_min), same maps, coverage rule, sqrt and SG(7) as E-a
(scripts/eq8_e_predictors.py). Tolerances fixed BEFORE running (mutual review 15 Dec, PROMPT/RISPOSTA_CODEX_E_OPZIONI_R2):
 (i)  k = median of the 16 ratios A_MDI/A_HMI on CR 2097-2104; every ratio/k in [0.85, 1.15]; level groups fixed with the
      E-a thresholded A_HMI (< 1.7 G, > 2 G): |median(low) - median(high)| / k <= 0.10; k applied to A_MDI before sqrt.
 (ii) dT/dt on windows entirely inside the overlap: at least two valid comparisons and ALL within 0.25 s_Tdot,HMI.
 (iii) HMI CRs only, per hemisphere on common valid CRs: Spearman(T_nf, T_frozen) >= 0.95, Spearman(Tdot_nf, Tdot_frozen)
      >= 0.90, T_frozen = the E-a thresholded integral proxy (reproduces the frozen 'unmasked' proxy exactly).
Any failure closes E. Run from the BL repository root: python reviews/EQ8_E_A2_PILOTA_20261215/pilot_e_a2.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, "scripts")
import eq8_e_predictors as ea  # noqa: E402

OUT = Path("reviews/EQ8_E_A2_PILOTA_20261215")
EACH = (0.85, 1.15)
LEVEL_TOL = 0.10
LOW, HIGH = 1.7, 2.0
RHO_T, RHO_RATE = 0.95, 0.90


def threshold_free(instrument):
    """E-a reading with no field threshold on either instrument (FIELD_MIN_HMI = 0, so the MDI one is 0 too)."""
    saved = ea.FIELD_MIN_HMI, ea.FACTOR
    try:
        ea.FIELD_MIN_HMI = 0.0
        ea.FACTOR = 1.0  # native scale for both instruments (A_hmi_g = A_native_g); k is applied below
        return ea.instrument_series(instrument)
    finally:
        ea.FIELD_MIN_HMI, ea.FACTOR = saved


def main():
    nf = pd.concat([threshold_free("MDI"), threshold_free("HMI")], ignore_index=True)
    thr = ea.instrument_series("HMI")  # E-a thresholded HMI proxy (50 G), the frozen 'unmasked' one
    assert ea.hmi_reproduction(thr), "HMI thresholded proxy does not reproduce the frozen one"
    ov = nf[nf.cr.between(*ea.OVERLAP)]
    keys = [(c, h) for c in range(ea.OVERLAP[0], ea.OVERLAP[1] + 1) for h in "NS"]
    m = ov[ov.instrument == "MDI"].set_index(["cr", "hemisphere"]).A_native_g
    q = ov[ov.instrument == "HMI"].set_index(["cr", "hemisphere"]).A_native_g
    ratios = np.array([m.get(k, np.nan) / q.get(k, np.nan) for k in keys], float)
    assert len(ratios) == 16 and np.isfinite(ratios).all(), "not all 16 ratios finite"
    k = float(np.median(ratios))
    level = thr.set_index(["cr", "hemisphere"]).A_native_g  # groups from the E-a thresholded A_HMI
    lv = np.array([level[c] for c in keys])
    low, high = ratios[lv < LOW], ratios[lv > HIGH]
    level_gap = float(abs(np.median(low) - np.median(high)) / k)
    amp_ok = bool(all(EACH[0] <= r / k <= EACH[1] for r in ratios) and level_gap <= LEVEL_TOL)

    scaled = nf.copy()
    mdi = scaled.instrument == "MDI"
    scaled.loc[mdi, "A_hmi_g"] = scaled.loc[mdi, "A_native_g"] / k  # k before the sqrt
    primary = ea.primary_series(scaled)
    sm = ea.smooth(scaled[scaled.cr.between(*ea.OVERLAP)]).set_index(["instrument", "cr", "hemisphere"])
    era = primary[(primary.instrument == "HMI") & (primary.cr >= ea.SWITCH_CR)]
    s_rate = float(era.Tdot_per_day.std(ddof=1))
    rate = []
    for c, h in keys:
        a, b = sm.Tdot_per_day.get(("MDI", c, h), np.nan), sm.Tdot_per_day.get(("HMI", c, h), np.nan)
        if np.isfinite(a) and np.isfinite(b):
            rate.append(dict(cr=c, hemisphere=h, mdi=float(a), hmi=float(b), abs_diff_over_s=float(abs(a - b) / s_rate)))
    rate_ok = bool(len(rate) >= 2 and all(r["abs_diff_over_s"] <= ea.RATE_TOL for r in rate))

    ref = ea.primary_series(thr.assign(A_hmi_g=thr.A_native_g)).set_index(["cr", "hemisphere"])
    new = era.set_index(["cr", "hemisphere"])
    coh = {}
    for h in "NS":
        a, b = new.xs(h, level="hemisphere"), ref.xs(h, level="hemisphere")
        j = a.index.intersection(b.index)
        j = [c for c in j if np.isfinite(a["T"][c]) and np.isfinite(b["T"][c])]
        coh[h] = dict(n=len(j), rho_T=float(spearmanr(a["T"][j], b["T"][j])[0]),
                      rho_Tdot=float(spearmanr(a.Tdot_per_day[j], b.Tdot_per_day[j])[0]))
    coh_ok = bool(all(v["rho_T"] >= RHO_T and v["rho_Tdot"] >= RHO_RATE for v in coh.values()))

    out = dict(declared="pilot outside any freeze, predictors only", k=k, ratios=ratios.tolist(),
               ratios_over_k=(ratios / k).tolist(), n_low=int(len(low)), n_high=int(len(high)),
               median_low=float(np.median(low)), median_high=float(np.median(high)), level_gap_over_k=level_gap,
               amplitude_ok=amp_ok, s_rate_per_day=s_rate, rate_comparisons=rate, rate_ok=rate_ok,
               coherence=coh, coherence_ok=coh_ok, pass_all=amp_ok and rate_ok and coh_ok)
    (OUT / "PILOT_E_A2_CHECKS.json").write_text(json.dumps(out, indent=2) + "\n")
    nf.to_csv(OUT / "PREDICTORS_THRESHOLD_FREE_PILOT.csv", index=False)
    print(json.dumps({x: out[x] for x in ("k", "level_gap_over_k", "amplitude_ok", "rate_ok", "coherence", "coherence_ok",
                                          "pass_all")}, indent=1))


if __name__ == "__main__":
    main()
