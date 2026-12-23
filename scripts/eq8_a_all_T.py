#!/usr/bin/env python3
"""Equation (8) of the April note, Bayesian comparison of the two forms for EVERY version of T (Gianluca, 23 Dec 2026:
«la probabilità che serva la forma dinamica»). Post hoc, descriptive: the frozen step A (docs/PROTOCOL_EQ8_A_BAYES.md,
scripts/eq8_a_bayes.py imported unchanged) with the same HMI response (R1 regions and C2 cells), the same composition, the
same fixed noise (s0, q, v, phi, w), the same priors (drop c ~ U(0, c_max), tau log-uniform; 12 combinations) and the same
grids; ONLY the toroidal proxy changes: T and Tdot (eq. 15-16, Tdot the derivative of the same T) of each of the 15
versions of scripts/eq8_figures_nota.t_versions(), at the positions of the rows (as scripts/eq8_bic_tau_versions.py).
Rows without T or Tdot are dropped (restriction of the fixed covariance, A.subset). No calibration is run for the new
versions: the Bayes factors and probabilities are read descriptively, conditioned on the priors. Declaration of the choices:
docs/EQ8_A_ALL_T_VERSIONS.md.

Outputs: results/EQ8_A_ALL_T/A_ALL_T_BF.csv, A_ALL_T_MODEL_PROB.csv, A_ALL_T_TAU.csv, VALIDATION.json;
figures/EQ8_NOTA/tau_probabilita/T3_*.png.
  .venv/bin/python scripts/eq8_a_all_T.py [--only VERSION]
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_a_bayes as A  # noqa: E402
import eq8_bic_tau_versions as BV  # noqa: E402
import eq8_figures_nota as F  # noqa: E402
import eq8_tau_probabilities as TP  # noqa: E402

E = A.E
OUT = Path("results/EQ8_A_ALL_T")


def version_data(S, T, R, level):
    """Data of one level with the version's T and Tdot (per day), restricted to the rows where both are finite."""
    d1 = S["data"]["R1"]
    lv1 = S["lv"]["R1"]
    T1, R1 = T["R1"], R["R1"]
    ok1 = np.isfinite(T1) & np.isfinite(R1)
    # reference on |T|: the models use T^2 only; for signed versions (SSN +-sqrt, SIGNED, B_phi) the median of the signed
    # cell means would be near zero and the drop parameter c (defined at T_med) would degenerate. Unchanged for variant A.
    ref = E.reference(lv1, pd.DataFrame({"T0": np.where(ok1, np.abs(T1), np.nan), f"R{E.W}": np.where(ok1, R1, np.nan)}))
    phi = S["rows"].phi_mx.to_numpy()
    full1 = A.Data(lv1.C, (np.nan_to_num(T1) / E.T_SCALE) ** 2, np.nan_to_num(R1) / E.T_SCALE, phi, d1.cr, d1.hemi,
                   S["family"], ref)
    if level == "R1":
        return A.subset(full1, ok1), ok1, ref
    lv2 = S["lv"]["C2"]
    T2, R2 = T["C2"], R["C2"]
    ok2 = np.isfinite(T2) & np.isfinite(R2)
    full2 = A.Data(lv2.C, (np.nan_to_num(T2) / E.T_SCALE) ** 2, np.nan_to_num(R2) / E.T_SCALE, None, lv2.cr,
                   lv2.hemisphere, None, ref, parent=full1, agg=A.aggregation(lv2, phi))
    return A.subset(full2, ok2), ok2, ref


def analyse(l0, l1, l2):
    bf, prob = {}, {}
    for kc, cmax in A.PRIORS_C.items():
        for kt, tau in A.PRIORS_TAU.items():
            ev = A.evidences(l0, l1, l2, cmax, tau)
            bf[f"{kc}/{kt}"] = A.bayes_factors(ev)
            e = np.array([ev["M0"], ev["M1"], ev["M2"]])
            p = np.exp(e - e.max())
            prob[f"{kc}/{kt}"] = (p / p.sum()).tolist()
    tau = {kt: TP.posterior_tau(l2, A.PRIORS_C["primary"], v)[0] for kt, v in A.PRIORS_TAU.items()}
    return bf, prob, tau


def figure():
    """Model probabilities and P(tau > 1 yr) for every version of T (primary priors), R1 and C2."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pm = pd.read_csv(OUT / "A_ALL_T_MODEL_PROB.csv")
    tau = pd.read_csv(OUT / "A_ALL_T_TAU.csv")
    pm = pm[(pm.prior_c == "primary") & (pm.prior_tau == "primary")]
    tau = tau[tau.prior_tau == "primary"]
    order = list(dict.fromkeys(pm.version))
    lab = [TP.LABEL.get(v, v) for v in order]
    fig, ax = plt.subplots(2, 2, figsize=(12, 8.2), gridspec_kw=dict(height_ratios=[1.3, 1]))
    for j, lev in enumerate(("R1", "C2")):
        g = pm[pm.level == lev].set_index("version").reindex(order)
        x = np.arange(len(order))
        ax[0, j].bar(x, g.P_M0, color="#bbbbbb", label="M0: nessun quenching")
        ax[0, j].bar(x, g.P_M1, bottom=g.P_M0, color="#1f77b4", label="M1: forma 1 (eq. 1)")
        ax[0, j].bar(x, g.P_M2, bottom=g.P_M0 + g.P_M1, color="#d62728", label="M2: forma 2 (eq. 2)")
        ax[0, j].axhline(1 / 3, color="k", lw=0.6, ls=":")
        ax[0, j].axhline(2 / 3, color="k", lw=0.6, ls=":")
        ax[0, j].set_xticks(x, lab, rotation=70, ha="right", fontsize=7)
        ax[0, j].set_ylim(0, 1)
        ax[0, j].set_title(f"{lev}: P(M | dati), prior dei modelli 1/3 (righe punteggiate), prior primari", fontsize=9)
        t = tau[tau.level == lev].set_index("version").reindex(order)
        ax[1, j].bar(x, t.P_tau_gt_1yr, color="#d62728", alpha=0.8, label="posteriore")
        ax[1, j].axhline(float(t.prior_P_tau_gt_1yr.dropna().iloc[0]), color="k", lw=1, ls="--", label="prior")
        ax[1, j].set_xticks(x, lab, rotation=70, ha="right", fontsize=7)
        ax[1, j].set_ylim(0, 1)
        ax[1, j].set_ylabel("P(τ > 1 anno | dati, M2)")
    ax[0, 0].set_ylabel("probabilità a posteriori")
    ax[0, 1].legend(fontsize=7, loc="upper right")
    ax[1, 1].legend(fontsize=7)
    fig.suptitle("Confronto bayesiano del passo A esteso a ogni versione di T (eq. 1, 2, 8): serve la forma dinamica? quanto vale τ?",
                 fontsize=10)
    fig.tight_layout()
    fig.text(0.01, -0.01, "Stessa risposta HMI, verosimiglianza, rumore fisso e prior del passo A (c ~ U(0; 0,5), τ log-uniforme "
             "0,1–5 anni); cambia solo T (con Ṫ dallo stesso T). Descrittivo, post hoc, senza calibrazione per le nuove versioni; "
             "probabilità condizionate ai prior (tabelle complete in results/EQ8_A_ALL_T/).", fontsize=7, color="#444444",
             ha="left", va="top", wrap=True)
    fig.savefig(TP.FIG / "T3_A_tutte_le_versioni.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--figure", action="store_true")
    a = ap.parse_args()
    if a.figure:
        figure()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    S = A.setup("hmi")
    y1 = A.observed("hmi", False)
    y = {"R1": y1, "C2": S["lv"]["C2"].aggregate(y1)}
    versions = F.t_versions()
    rows_bf, rows_p, rows_t, grids = [], [], [], {}
    for name, (d, unit, signed, desc, form, tunit) in versions.items():
        if a.only and name != a.only:
            continue
        T, R = {}, {}
        for k in ("R1", "C2"):
            T[k], R[k] = BV.predictors_for(d, unit, S["lv"][k])
        for level in ("R1", "C2"):
            t0 = time.time()
            dv, ok, ref = version_data(S, T, R, level)
            if dv.n < 30 or np.linalg.matrix_rank(dv.C) < dv.p:
                rows_bf.append(dict(version=name, level=level, n=int(dv.n), note="campione insufficiente o rango incompleto"))
                continue
            l0, l1, l2 = A.surfaces(A.Precomp(dv, S["theta"], A.model_gs(dv)).ll(y[level][ok]))
            bf, prob, tau = analyse(l0, l1, l2)
            grids[f"{name}/{level}"] = dict(l0=float(l0), l1=l1.tolist(), l2=l2.tolist())
            for k, v in bf.items():
                kc, kt = k.split("/")
                rows_bf.append(dict(version=name, T_definition=desc, level=level, n=int(dv.n), prior_c=kc, prior_tau=kt,
                                    **v))
                p = prob[k]
                rows_p.append(dict(version=name, level=level, n=int(dv.n), prior_c=kc, prior_tau=kt, P_M0=p[0],
                                   P_M1=p[1], P_M2=p[2], P_quenching=p[1] + p[2]))
            for kt, v in tau.items():
                rows_t.append(dict(version=name, level=level, prior_tau=kt, T_med=ref["T_med"], **v))
            print(f"{name} {level} n={dv.n} {time.time() - t0:.0f}s BF21={bf['primary/primary']['log10_BF21']:+.3f} "
                  f"P={np.round(prob['primary/primary'], 3).tolist()}", flush=True)
    suffix = f"_{a.only}" if a.only else ""
    pd.DataFrame(rows_bf).to_csv(OUT / f"A_ALL_T_BF{suffix}.csv", index=False)
    pd.DataFrame(rows_p).to_csv(OUT / f"A_ALL_T_MODEL_PROB{suffix}.csv", index=False)
    pd.DataFrame(rows_t).to_csv(OUT / f"A_ALL_T_TAU{suffix}.csv", index=False)
    (OUT / f"GRIDS{suffix}.json").write_text(json.dumps(grids) + "\n")
    # validation: version 03 (masked HMI B_r, variant A) must reproduce the frozen step A
    if "03_Br_HMI_mascherato/R1" in grids:
        ref = json.loads(Path("results/EQ8_A_BAYES/HMI/SUMMARY_A.json").read_text())["results"]
        val = {}
        b = pd.DataFrame(rows_bf)
        for level in ("R1", "C2"):
            g = b[(b.version == "03_Br_HMI_mascherato") & (b.level == level)]
            val[level] = max(abs(r[k] - ref[level]["bf"][f"{r.prior_c}/{r.prior_tau}"][k])
                             for _, r in g.iterrows() for k in ("log10_BF10", "log10_BF21", "log10_BF20"))
        (OUT / f"VALIDATION{suffix}.json").write_text(json.dumps(dict(max_abs_dlog10BF_vs_step_A=val), indent=1) + "\n")
        print("validation vs step A:", val)


if __name__ == "__main__":
    main()
