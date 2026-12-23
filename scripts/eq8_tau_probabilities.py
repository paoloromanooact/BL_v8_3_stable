#!/usr/bin/env python3
"""Equation (8) of the April note: what the data say about tau (eq. 2, 4, 17) and about the need of the dynamic form, as
relative support and probabilities, from products already computed (Gianluca, 23 Dec 2026). Post hoc, descriptive; no frozen
verdict changes.

1. BIC relative support of tau under the second form (M2, eq. 2 / 8): within the M2 profile the number of parameters is
   fixed, the BIC penalty cancels, and R(tau) = exp[-(BIC_M2(tau) - min BIC_M2)/2] is the profile-likelihood ratio
   (results/EQ8_BIC/BIC_TAU_CURVES.csv, 15 versions of T x R1/C2). Not a probability.
2. Bayesian step A (docs/PROTOCOL_EQ8_A_BAYES.md, frozen; results/EQ8_A_BAYES/{HMI,ARISE}/SUMMARY_A.json): from the saved
   log-likelihood grids l0, l1(c), l2(c, log10 tau), with the frozen priors (drop c ~ U(0, c_max), tau log-uniform):
   - posterior of tau under M2: median, 90 % credible interval, P(tau > 1 yr), and the same for the prior;
   - posterior model probabilities P(M0 | y), P(M1 | y), P(M2 | y) with equal prior model probabilities (1/3 each), i.e.
     "how probable is it that the dynamic form is needed", for every one of the 12 prior combinations.
   The functions of scripts/eq8_a_bayes.py (evidences, logsumexp_trapz, grids) are imported unchanged; the step-A Bayes
   factors are reproduced as a check.

Outputs: results/EQ8_TAU_PROB/*.csv, *.json; figures/EQ8_NOTA/tau_probabilita/*.png (+ data).
Run from the BL repository root: .venv/bin/python scripts/eq8_tau_probabilities.py
"""
import json
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_a_bayes as A  # noqa: E402

OUT = Path("results/EQ8_TAU_PROB")
FIG = Path("figures/EQ8_NOTA/tau_probabilita")
CURVES = Path("results/EQ8_BIC/BIC_TAU_CURVES.csv")
TAUS_SHOW = (0, 100, 300, 800, 1600, 3000)
LABEL = {"01_SSN_mensile": "01 SSN mensile", "01b_SSN_mensile_segno_dopo_SG": "01b SSN, segno dopo SG",
         "01c_SSN_ampiezza_alle_rotazioni": "01c SSN alle rotazioni", "02_SSN_per_rotazione": "02 √(SSN/10) per CR",
         "03_Br_HMI_mascherato": "03 B_r HMI mascherato (primario)", "04_Br_HMI_senza_maschera": "04 B_r senza maschera",
         "04b_Br_HMI_T_meno_Tmin": "04b B_r, T − T_min", "05_Br_MDI_HMI": "05 B_r MDI+HMI",
         "06_Br_MDI_HMI_soglia": "06 B_r MDI+HMI soglia", "07_Tsyn_diretto_variante_B": "07 T_syn diretto",
         "07b_Tsyn_integrale": "07b T_syn integrale", "08_SHARP_giornaliero": "08 SHARP giornaliero",
         "09_aree": "09 aree", "10_Bphi_vettoriale_pilota": "10 B_φ pilota", "11_SIGNED_globale": "11 SIGNED globale"}


def bic_support():
    c = pd.read_csv(CURVES)
    rows = []
    for (v, lev), g in c.groupby(["version", "level"], sort=False):
        g = g.sort_values("tau_days")
        r = np.exp(-(g.bic_M2 - g.bic_M2.min()) / 2).to_numpy()
        row = dict(version=v, level=lev, dBIC_M2best_M0=float(g.bic_M2.min() - g.bic_M0.iloc[0]),
                   dBIC_M1_M0=float(g.bic_M1.iloc[0] - g.bic_M0.iloc[0]))
        for t in TAUS_SHOW:
            row[f"R_tau_{t}d"] = float(r[g.tau_days.to_numpy() == t][0])
        row["R_min"] = float(r.min())
        rows.append(row)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "BIC_RELATIVE_SUPPORT_TAU.csv", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    cmap = plt.get_cmap("tab20")
    for j, lev in enumerate(("R1", "C2")):
        for i, (v, g) in enumerate(c[c.level == lev].groupby("version", sort=False)):
            g = g.sort_values("tau_days")
            r = np.exp(-(g.bic_M2 - g.bic_M2.min()) / 2)
            ax[j].plot(g.tau_days, r, "-o", ms=2.5, lw=1.2, color=cmap(i % 20), label=LABEL.get(v, v))
        ax[j].set_xscale("symlog", linthresh=25)
        ax[j].set_xlabel("τ (giorni)")
        ax[j].set_title(f"{lev} ({'regioni' if lev == 'R1' else 'celle CR × emisfero'})", fontsize=9)
        ax[j].set_ylim(0, 1.05)
        ax[j].grid(alpha=0.3)
    ax[0].set_ylabel(r"$R(\tau)=\exp[-(\mathrm{BIC}_{M2}(\tau)-\min\,\mathrm{BIC}_{M2})/2]$")
    ax[1].legend(fontsize=6, ncol=1, loc="lower left")
    fig.suptitle("Supporto relativo di τ nella forma 2 (eq. 2 e 8 della nota), dal profilo BIC, per ogni versione di T\n"
                 r"$\epsilon_{BL}=\sum_k\beta_kC_k\,/\,\{1+a[(T/s)^2+(\tau\dot T/s)^2]\}$", fontsize=10)
    fig.tight_layout()
    fig.text(0.01, -0.01, "Nel profilo di M2 il numero di parametri è fisso: la penalità del BIC si elide e R(τ) è il rapporto di "
             "verosimiglianza profilata rispetto al miglior τ della griglia (1 = miglior τ). Descrittivo e condizionato alla "
             "forma 2: non è una probabilità di τ. Il confronto fra modelli è a parte (tabella 6.3b: il BIC minimo è sempre M0).",
             fontsize=7, color="#444444", ha="left", va="top", wrap=True)
    fig.savefig(FIG / "T1_supporto_BIC_tau.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return res


def posterior_tau(l2, cmax, tau):
    """Posterior of log10 tau under M2 on the prior support (as A.tau_posterior), with P(tau > 1 yr) and its prior value."""
    mc = A.C_GRID <= cmax + 1e-12
    lo, hi = np.log10(tau[0]), np.log10(tau[1])
    mt = (A.LOGTAU_GRID >= lo - 1e-12) & (A.LOGTAU_GRID <= hi + 1e-12)
    x = A.LOGTAU_GRID[mt]
    inner = np.array([A.logsumexp_trapz(l2[mc][:, j], A.C_GRID[mc]) for j in np.where(mt)[0]])
    w = np.exp(inner - inner.max())
    cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(x))])
    cdf /= cdf[-1]
    q = {p: float(10 ** np.interp(p, cdf, x)) for p in (0.05, 0.5, 0.95)}
    p_gt1 = float(1 - np.interp(0.0, x, cdf)) if lo < 0 < hi else (1.0 if lo >= 0 else 0.0)
    prior_gt1 = float((hi - max(lo, 0.0)) / (hi - lo)) if hi > 0 else 0.0
    dens = w / np.trapezoid(w, x)
    return dict(median_yr=q[0.5], ci90_yr=[q[0.05], q[0.95]], P_tau_gt_1yr=p_gt1, prior_P_tau_gt_1yr=prior_gt1,
                prior_median_yr=float(10 ** ((lo + hi) / 2))), x, dens


def bayes():
    rows, mrows, dens_rows = [], [], []
    check = {}
    for stage, name in (("HMI", "B_r HMI mascherato"), ("ARISE", "B_r MDI+HMI (ARISE)")):
        summ = json.loads((Path("results/EQ8_A_BAYES") / stage / "SUMMARY_A.json").read_text())
        for lev in ("R1", "C2"):
            r = summ["results"][lev]
            g = r["grids"]
            l0, l1, l2 = float(g["l0"]), np.asarray(g["l1"], float), np.asarray(g["l2"], float)
            assert np.allclose(g["c"], A.C_GRID) and np.allclose(g["log10_tau_years"], A.LOGTAU_GRID)
            for kc, cmax in A.PRIORS_C.items():
                for kt, tau in A.PRIORS_TAU.items():
                    ev = A.evidences(l0, l1, l2, cmax, tau)
                    bf = A.bayes_factors(ev)
                    ref = r["bf"][f"{kc}/{kt}"]
                    check[f"{stage}/{lev}/{kc}/{kt}"] = max(abs(bf[k] - ref[k]) for k in bf)
                    e = np.array([ev["M0"], ev["M1"], ev["M2"]])
                    p = np.exp(e - e.max())
                    p /= p.sum()
                    mrows.append(dict(stage=stage, T=name, level=lev, prior_c=kc, prior_tau=kt, P_M0=p[0], P_M1=p[1],
                                      P_M2=p[2], P_quenching=p[1] + p[2], P_M2_given_quenching=p[2] / (p[1] + p[2]),
                                      **bf))
                    if kc == "primary":
                        post, x, dens = posterior_tau(l2, cmax, tau)
                        rows.append(dict(stage=stage, T=name, level=lev, prior_tau=kt, prior_tau_years=list(tau),
                                         **post))
                        dens_rows += [dict(stage=stage, level=lev, prior_tau=kt, log10_tau_years=xx, density=dd)
                                      for xx, dd in zip(x, dens)]
    tau = pd.DataFrame(rows)
    mod = pd.DataFrame(mrows)
    tau.to_csv(OUT / "A_TAU_POSTERIOR.csv", index=False)
    mod.to_csv(OUT / "A_MODEL_PROBABILITIES.csv", index=False)
    pd.DataFrame(dens_rows).to_csv(FIG / "data" / "T2_posteriore_tau.csv", index=False)
    (OUT / "CHECK_A_REPRODUCED.json").write_text(json.dumps(dict(max_abs_diff_log10BF=max(check.values()),
                                                                 by_case=check), indent=1) + "\n")
    # figure: posterior densities of log10 tau (primary priors) and model probabilities
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    d = pd.DataFrame(dens_rows)
    sty = {("HMI", "R1"): ("#1f77b4", "-"), ("HMI", "C2"): ("#1f77b4", "--"), ("ARISE", "R1"): ("#d62728", "-"),
           ("ARISE", "C2"): ("#d62728", "--")}
    for (st, lev), (col, ls) in sty.items():
        g = d[(d.stage == st) & (d.level == lev) & (d.prior_tau == "primary")]
        ax[0].plot(10 ** g.log10_tau_years, g.density, ls, color=col, lw=1.6, label=f"{st} {lev}")
    lo, hi = np.log10(A.PRIORS_TAU["primary"])
    ax[0].hlines(1 / (hi - lo), 10 ** lo, 10 ** hi, color="k", lw=1, linestyles=":", label="prior (log-uniforme)")
    ax[0].axvline(1, color="#888", lw=0.7)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("τ (anni)")
    ax[0].set_ylabel(r"densità a posteriori di $\log_{10}\tau$ (sotto M2)")
    ax[0].legend(fontsize=7)
    ax[0].set_title("Posteriore di τ nella forma 2 (eq. 2), passo A", fontsize=9)
    m = mod[(mod.prior_c == "primary") & (mod.prior_tau == "primary")]
    xs = np.arange(len(m))
    b0 = ax[1].bar(xs, m.P_M0, color="#bbbbbb", label="M0: nessun quenching")
    b1 = ax[1].bar(xs, m.P_M1, bottom=m.P_M0, color="#1f77b4", label="M1: forma 1 (eq. 1)")
    ax[1].bar(xs, m.P_M2, bottom=m.P_M0 + m.P_M1, color="#d62728", label="M2: forma 2 (eq. 2)")
    del b0, b1
    ax[1].set_xticks(xs, [f"{a}\n{b}" for a, b in zip(m.stage, m.level)], fontsize=8)
    ax[1].set_ylabel("probabilità a posteriori del modello")
    ax[1].set_ylim(0, 1)
    ax[1].legend(fontsize=7, loc="upper right")
    ax[1].set_title("P(M | dati), prior dei modelli 1/3 ciascuno, prior primari", fontsize=9)
    fig.suptitle("Passo A (bayesiano): quanto i dati dicono su τ e sulla necessità della forma dinamica (eq. 1, 2, 8)",
                 fontsize=10)
    fig.tight_layout()
    fig.text(0.01, -0.01, "Prior primari: calo d'ampiezza c ~ U(0; 0,5), τ log-uniforme su 0,1–5 anni; verosimiglianza e rumore "
             "congelati del passo A (risposta HMI R1/C2 e ARISE MDI+HMI, T dal campo B_r). Le probabilità sono condizionate ai "
             "prior: tabelle complete per le 12 combinazioni in results/EQ8_TAU_PROB/.", fontsize=7, color="#444444",
             ha="left", va="top", wrap=True)
    fig.savefig(FIG / "T2_posteriore_tau_e_modelli.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return tau, mod, max(check.values())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (FIG / "data").mkdir(parents=True, exist_ok=True)
    b = bic_support()
    b.to_csv(FIG / "data" / "T1_supporto_BIC_tau.csv", index=False)
    tau, mod, chk = bayes()
    print("max |dlog10 BF| vs step A:", chk)
    print(b[b.level == "C2"][["version", "R_tau_0d", "R_tau_100d", "R_tau_300d", "R_tau_800d", "R_tau_3000d",
                              "dBIC_M2best_M0"]].round(3).to_string())
    print(tau[["stage", "level", "prior_tau", "median_yr", "ci90_yr", "P_tau_gt_1yr", "prior_P_tau_gt_1yr"]].to_string())
    print(mod[(mod.prior_c == "primary") & (mod.prior_tau == "primary")][["stage", "level", "P_M0", "P_M1", "P_M2"]]
          .round(3).to_string())
    g = mod.groupby(["stage", "level"])
    print(pd.concat([g.P_M2.min(), g.P_M2.max(), g.P_quenching.min(), g.P_quenching.max()], axis=1).round(3))


if __name__ == "__main__":
    main()
