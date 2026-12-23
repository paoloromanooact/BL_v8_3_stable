#!/usr/bin/env python3
"""Figures for the April note (docs/sharp_bl_diagnostics.pdf), Eq. (8) and tau: seven descriptive figures built ONLY from
products already frozen, run and recounted (no new analysis, no new fit). Output: figures/EQ8_NOTA/ (PNG) and
figures/EQ8_NOTA/data/ (the plotted numbers as CSV, with the source file of each number).

  fig1  monthly BL efficiency (eq. 24) N and S, with T = +-sqrt(SSN) and Tdot (S1)
  fig2  why the two forms are hard to separate: |T| against Tdot per cycle (S1)
  fig3  epsilon_BL against |T|, coloured by |Tdot| (HMI monthly cells, S1 predictors)
  fig4  estimated effect of Tdot in every test with intervals (C long, S3, S4, K)
  fig5  power of every design against the 80 % threshold (table D, programme)
  fig6  tau: posterior against prior (A) and the flat profile of C long
  fig7  C long: polar yield against |Tdot| at fixed T and cycle (partial residuals), mean yield per cycle

Run from the BL repository root: .venv/bin/python scripts/eq8_figures_nota.py
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path("figures/EQ8_NOTA")
DATA = OUT / "data"
S1 = Path("results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv")
EFF = Path("results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv")
CLONG = Path("results/EQ8_C_LONG/C_LONG.json")
CLONG_CELLS = Path("results/EQ8_C_LONG/CELLS_C_LONG.csv")
S3 = Path("results/EQ8_SSN/S3_YIELD/S3_RESULTS.json")
S4 = Path("results/EQ8_SSN/S4_TESTS/S4_SUMMARY.json")
K = Path("results/EQ8_K_KODAIKANAL/K_SUMMARY.json")
A = {"HMI": Path("results/EQ8_A_BAYES/HMI/SUMMARY_A.json"), "ARISE": Path("results/EQ8_A_BAYES/ARISE/SUMMARY_A.json")}
TAU_GRID = (0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
CYCLE_COLOURS = {22: "#7f7f7f", 23: "#1f77b4", 24: "#d62728", 25: "#2ca02c"}

plt.rcParams.update({"figure.dpi": 130, "font.size": 9, "axes.grid": True, "grid.alpha": 0.3})


def save(fig, name, caption):
    fig.tight_layout()
    fig.text(0.01, -0.01, caption, fontsize=7, color="#444444", ha="left", va="top", wrap=True)
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def s1_series():
    s = pd.read_csv(S1)
    s = s[s.channel.isin(["N", "S"]) & (s.definitive == 1)].copy()
    s["date"] = pd.to_datetime(s.month)
    return s


def efficiency_cells():
    e = pd.read_csv(EFF)
    e = e[(e.n >= 3) & e.hemisphere.isin(["N", "S"])].copy()   # hemispheric cells with >= 3 regions (eq. 13/24)
    e["date"] = pd.to_datetime(e.month)
    return e


def fig1():
    s, e = s1_series(), efficiency_cells()
    fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    for h, c in (("N", "#1f77b4"), ("S", "#d62728")):
        g = e[e.hemisphere == h]
        ax[0].plot(g.date, g.epsilon_flux_mm, ".", ms=3, color=c, label=f"{h} (celle con ≥ 3 regioni)")
        sm = g.set_index("date").epsilon_flux_mm.rolling("365D", center=True, min_periods=6).median()
        ax[0].plot(sm.index, sm.values, "-", color=c, lw=1.5)
        q = s[s.channel == h]
        ax[1].plot(q.date, q.T_SG7, "-", color=c, label=h)
        ax[2].plot(q.date, q.Tdot_SG7_per_year, "-", color=c, label=h)
    ax[0].axhline(0, color="k", lw=0.6)
    ax[0].set_ylabel("ε_BL (Mm), eq. 13/24")
    ax[0].set_ylim(np.nanpercentile(e.epsilon_flux_mm, 1), np.nanpercentile(e.epsilon_flux_mm, 99))
    ax[0].legend(fontsize=7)
    ax[1].set_ylabel("T = ±√SSN (SG 7 mesi)")
    ax[2].set_ylabel("Ṫ (per anno)")
    ax[2].axhline(0, color="k", lw=0.6)
    ax[1].legend(fontsize=7)
    ax[0].set_title("Efficienza BL mensile HMI (Nord, Sud) con T e Ṫ della nota (eq. 5, 16, 24)")
    save(fig, "fig1_efficienza_mensile", "Punti: celle mese × emisfero (EFFICIENCIES_BY_MONTH.csv, n ≥ 3); linee: mediana mobile su 12 mesi; asse "
         "verticale tagliato al 1°–99° percentile (alcune celle estreme fuori scala, presenti nel CSV). T e Ṫ: S1 (SILSO V2.0 mensile emisferica, Savitzky–Golay su 7 mesi). Descrittivo.")
    e[["month", "hemisphere", "n", "epsilon_flux_mm"]].to_csv(DATA / "fig1_efficienza.csv", index=False)
    s[["channel", "month", "cycle", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig1_T_Tdot.csv", index=False)


def fig2():
    s = s1_series()
    smooth = []
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.5), sharex=True)
    for k, h in enumerate("NS"):
        q = s[(s.channel == h) & s.T_SG7.notna()].sort_values("date")
        # smoothed version for the illustration only: 13-month running mean of T, centred derivative per year
        # within each cycle, on consecutive months only (no smoothing across the gaps at the cycle changes)
        q = q.assign(T13=np.nan, Td13=np.nan)
        mi = q.date.dt.year * 12 + q.date.dt.month
        for c in q.cycle.unique():
            m = (q.cycle == c).to_numpy()
            idx = q.index[m]
            run = np.concatenate([[0], np.cumsum(np.diff(mi[m].to_numpy()) != 1)])
            for r in np.unique(run):
                ii = idx[run == r]
                Ts = q.loc[ii, "T_SG7"].rolling(13, center=True, min_periods=13).mean()
                q.loc[ii, "T13"] = Ts
                q.loc[ii, "Td13"] = (Ts.shift(-1) - Ts.shift(1)) * 6.0   # (T[t+1] - T[t-1]) / (2/12 yr)
        smooth.append(q[["channel", "month", "cycle", "T13", "Td13"]])
        for c, g in q.groupby("cycle"):
            col = CYCLE_COLOURS.get(int(c), "k")
            ax[0, k].plot(np.abs(g.T_SG7), g.Tdot_SG7_per_year * np.sign(g.T_SG7), "-o", ms=1.2, lw=0.6, color=col,
                          label=f"ciclo {int(c)}")
            ax[1, k].plot(np.abs(g.T13), g.Td13 * np.sign(g.T13), "-", lw=1.4, color=col, label=f"ciclo {int(c)}")
        for r in range(2):
            ax[r, k].axhline(0, color="k", lw=0.6)
        ax[0, k].set_title(f"{h}: mensile, come nei test (SG 7 mesi)")
        ax[1, k].set_title(f"{h}: lisciato su 13 mesi (solo illustrazione)")
        ax[1, k].set_xlabel("|T| = √SSN")
        ax[0, k].legend(fontsize=7)
    ax[0, 0].set_ylabel("Ṫ con il segno del ciclo (per anno)")
    ax[1, 0].set_ylabel("Ṫ lisciata con il segno del ciclo (per anno)")
    save(fig, "fig2_degenerazione_T_Tdot", "In alto: la Ṫ mensile usata nei test è dominata da fluttuazioni di pochi mesi, più ampie della variazione "
         "di ciclo. In basso (lisciatura su 13 mesi, solo per illustrare): ogni ciclo percorre, in prima approssimazione, un anello (salita sopra lo "
         "zero, discesa sotto), con oscillazioni residue; a un dato |T| corrispondono soprattutto due valori di Ṫ, uno in salita e uno in discesa. Per le forme quadratiche dell'eq. (8), su un ciclo sinusoidale Ṫ² = ω²(A² − T²) e, per "
         "τω ≤ 1, la forma 2 coincide con una forma 1 a coefficiente non negativo: le due forme si distinguono solo per le differenze fra cicli e fra salita e discesa. S1, SILSO 1992–2026.")
    s[["channel", "month", "cycle", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig2_T_Tdot.csv", index=False)
    pd.concat(smooth).assign(source=str(S1)).to_csv(DATA / "fig2_lisciato_13_mesi.csv", index=False)


def fig3():
    s, e = s1_series(), efficiency_cells()
    m = e.merge(s[["channel", "month", "T_SG7", "Tdot_SG7_per_year"]], left_on=["hemisphere", "month"],
                right_on=["channel", "month"]).dropna(subset=["T_SG7", "Tdot_SG7_per_year"])
    fig = plt.figure(figsize=(10.5, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.05])
    ax = [fig.add_subplot(gs[0, 0])]
    ax.append(fig.add_subplot(gs[0, 1], sharey=ax[0]))
    cax = fig.add_subplot(gs[0, 2])
    vmax = np.nanpercentile(np.abs(m.Tdot_SG7_per_year), 95)
    for k, h in enumerate("NS"):
        g = m[m.hemisphere == h]
        sc = ax[k].scatter(np.abs(g.T_SG7), g.epsilon_flux_mm, c=np.abs(g.Tdot_SG7_per_year), s=12, cmap="viridis",
                           vmin=0, vmax=vmax)
        ax[k].axhline(0, color="k", lw=0.6)
        ax[k].set_xlabel("|T| = √SSN")
        ax[k].set_title(f"{h}: {len(g)} celle mensili")
    ax[0].set_ylabel("ε_BL (Mm)")
    ax[0].set_ylim(np.nanpercentile(m.epsilon_flux_mm, 1), np.nanpercentile(m.epsilon_flux_mm, 99))
    fig.colorbar(sc, cax=cax, label="|Ṫ| (per anno)")
    n_out = int(((m.epsilon_flux_mm < np.nanpercentile(m.epsilon_flux_mm, 1)) |
                 (m.epsilon_flux_mm > np.nanpercentile(m.epsilon_flux_mm, 99))).sum())
    n_sat = int((np.abs(m.Tdot_SG7_per_year) > vmax).sum())
    save(fig, "fig3_efficienza_T_Tdot", f"Asse verticale al 1°–99° percentile ({n_out} celle fuori scala); colore saturato al 95° percentile di |Ṫ| "
         f"({n_sat} celle). Celle mese × emisfero di EFFICIENCIES_BY_MONTH.csv con almeno 3 regioni (insieme vicino ma non identico "
         "al campione primario di S2: 140 celle al Nord, 92 al Sud). A parità di |T| le celle con |Ṫ| alto (giallo) e basso (viola) si sovrappongono: "
         "nessuna separazione visibile, coerente con S2 (non decidibile per potenza). La dispersione fra celle supera di molto il calo del 20% cercato.")
    m[["hemisphere", "month", "n", "epsilon_flux_mm", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig3_celle.csv", index=False)


def fig4():
    rows = []
    cl = json.loads(CLONG.read_text())["primary"]
    ybar = cl["power"]["ybar1"]
    g, ci = cl["observed"]["gamma1"], cl["observed"]["boot"]["gamma1"]
    rows.append(("a", "C lungo 1907–2016 (resa in area, calibrato)", 100 * g / ybar, 100 * ci[0] / ybar, 100 * ci[1] / ybar, str(CLONG)))
    s3 = json.loads(S3.read_text())
    for key, lab in (("C_ssn_esclusione", "S3 HMI (seconda forma, SSN; calibrato)"),
                     ("CE_ssn_esclusione", "S3 MDI (calibrazione fallita; descrittivo)")):
        d = s3[key]["descriptive"]
        f = d["gamma_star_13"] / d["gamma_13"]       # gamma -> fraction of the mean yield per SD of |Tdot|
        rows.append(("a", lab, 100 * d["gamma_star_13"], 100 * d["gamma_13_ci"][0] * f, 100 * d["gamma_13_ci"][1] * f, str(S3)))
    s4 = json.loads(S4.read_text())["observed"]["cells"]
    for key, lab in (("P2min_N", "S4 test 2 Nord (P₂ᵐⁱⁿ)"), ("P2min_S", "S4 test 2 Sud (opposto, descrittivo)"),
                     ("D2_plus_N", "S4 previsione 2 Nord (D₂⁺: salita rapida contro lenta)"),
                     ("D2_plus_S", "S4 previsione 2 Sud (D₂⁺: salita rapida contro lenta)")):
        d = s4[key]
        rows.append(("b", lab, d["est"], d["ci"][0], d["ci"][1], str(S4)))
    k = json.loads(K.read_text())["results"]["primary"]["partial_slopes_full_sample"]
    rows.append(("c", "Kodaikanal 1906–1986: pendenza di |Ṫ| a pari T (descrittivo)", k["slope_chi_per_sd"], *k["slope_chi_per_sd_ci"], str(K)))
    df = pd.DataFrame(rows, columns=["panel", "label", "est", "lo", "hi", "source"])
    df.to_csv(DATA / "fig4_effetti.csv", index=False)
    fig, ax = plt.subplots(3, 1, figsize=(8, 7.5), gridspec_kw=dict(height_ratios=[3, 4, 1.4]))
    titles = {"a": "Test 5, resa polare: variazione per DS di |Ṫ| (% della resa media); la nota prevede < 0",
              "b": "Test 2 / previsione 2, efficienza: contrasto fra fasi (Mm); la nota prevede < 0",
              "c": "Test 3, tilt (Kodaikanal): pendenza dei residui di Joy per DS di |Ṫ| (gradi)"}
    for i, p in enumerate("abc"):
        d = df[df.panel == p].reset_index(drop=True)
        y = np.arange(len(d))[::-1]
        ax[i].errorbar(d.est, y, xerr=[d.est - d.lo, d.hi - d.est], fmt="o", color="k", capsize=3)
        ax[i].axvline(0, color="k", lw=0.8)
        if p == "a":
            ax[i].axvline(-20, color="#d62728", ls="--", lw=1, label="calo del 20% cercato")
            ax[i].legend(fontsize=7, loc="upper left")
        ax[i].set_yticks(y)
        ax[i].set_yticklabels(d.label, fontsize=8)
        ax[i].set_title(titles[p], fontsize=8.5)
    save(fig, "fig4_effetti_di_Tdot", "Stime osservate con intervalli bootstrap 95% (dai prodotti congelati e riconteggiati). "
         "Tutti gli intervalli contengono lo zero tranne il test 2 al Sud, che va nel verso opposto alla previsione ed è descrittivo.")


POWER = [  # (design, what, delta, power %, source) - numbers from the frozen summaries, as written in table D
    ("B (HMI, proxy magnetico) R1", "forma 1", "10%", 19.0, "results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json"),
    ("B (HMI, proxy magnetico) C2", "forma 1", "10%", 8.5, "results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json"),
    ("C1 (HMI) R1", "forma 2", "20%", 56.5, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("C1 (HMI) C2", "forma 2", "20%", 43.0, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("C1 test 1 R1", "test 1", "20%", 16.5, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("C1 test 1 C2", "test 1", "20%", 17.0, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("B1 Mount Wilson 1976–2012 C2", "forma 2", "20%", 45.5, "results/EQ8_B1_MWO/SUMMARY_B1_C2.json"),
    ("S2 HMI mensile, T = ±√SSN, Nord", "forma 2 (O1)", "20%", 20.5, "results/EQ8_SSN/S2_FORMS/SUMMARY_S2_MONTH_N.json"),
    ("S2 HMI mensile, T = ±√SSN, Sud", "forma 2 (O1)", "20%", 16.5, "results/EQ8_SSN/S2_FORMS/SUMMARY_S2_MONTH_S.json"),
    ("Test 5 ricalibrato, C (HMI)", "test 5", "20%", 69.0, "results/EQ8_TEST5_RECAL/TEST5_RECAL.json"),
    ("Test 5 ricalibrato, C esteso (MDI)", "test 5", "20%", 25.9, "results/EQ8_TEST5_RECAL/TEST5_RECAL.json"),
    ("C lungo 1907–2016", "test 5", "20%", 23.9, str(CLONG)),
    ("S3 HMI (seconda forma eq. 23)", "test 5", "20%", 50.0, str(S3)),
]


def fig5():
    df = pd.DataFrame(POWER, columns=["design", "what", "delta", "power", "source"])
    df.to_csv(DATA / "fig5_potenza.csv", index=False)
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    y = np.arange(len(df))[::-1]
    col = ["#9467bd" if d == "10%" else "#1f77b4" for d in df.delta]
    ax.barh(y, df.power, color=col)
    ax.axvline(80, color="#d62728", ls="--", lw=1.2, label="soglia richiesta (80%)")
    for yi, p, d in zip(y, df.power, df.delta):
        ax.text(p + 1, yi, f"{p:.1f}% (δ = {d})", va="center", fontsize=7)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{a} — {b}" for a, b in zip(df.design, df.what)], fontsize=7.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("potenza: probabilità di rilevare un calo vero (simulazioni)")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Nessun disegno raggiunge la potenza richiesta per l'eq. (8)")
    save(fig, "fig5_potenza", "Potenza a un calo dell'efficienza o della resa del 20% (viola: solo calo del 10% simulato in B). "
         "Valori dei riepiloghi congelati, riportati nella tabella D; in E-b una rilevazione con identificazione congiunta di τ nello 0,5% delle repliche (non mostrato).")


def fig6():
    rows = []
    for inst, p in A.items():
        r = json.loads(p.read_text())["results"]
        for lev in ("R1", "C2"):
            t = r[lev]["tau"]
            rows.append((f"A {inst} {lev}", "posteriore", t["posterior_years"]["q05"], t["posterior_years"]["q50"], t["posterior_years"]["q95"]))
            rows.append((f"A {inst} {lev}", "prior", t["prior_years"]["q05"], t["prior_years"]["q50"], t["prior_years"]["q95"]))
    df = pd.DataFrame(rows, columns=["case", "kind", "q05", "q50", "q95"])
    df.to_csv(DATA / "fig6_tau_A.csv", index=False)
    s3c = json.loads(CLONG.read_text())["secondary3"]
    prof = np.array(s3c["sse_profile"]) - min(s3c["sse_profile"])
    pd.DataFrame(dict(tau_years=TAU_GRID, delta_sse=prof)).to_csv(DATA / "fig6_profilo_C_lungo.csv", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    cases = list(dict.fromkeys(df.case))
    for i, c in enumerate(cases):
        for kind, off, col in (("prior", -0.15, "#7f7f7f"), ("posteriore", 0.15, "#1f77b4")):
            d = df[(df.case == c) & (df.kind == kind)].iloc[0]
            ax[0].errorbar(d.q50, i + off, xerr=[[d.q50 - d.q05], [d.q95 - d.q50]], fmt="o", color=col, capsize=3,
                           label=kind if i == 0 else None)
    ax[0].set_xscale("log")
    ax[0].set_xticks([0.1, 0.3, 1, 3, 5])
    ax[0].set_xticklabels(["0,1", "0,3", "1", "3", "5"])
    ax[0].set_yticks(range(len(cases)))
    ax[0].set_yticklabels(cases)
    ax[0].set_xlabel("τ (anni), mediana e intervallo 5–95%")
    ax[0].set_title("A (bayesiano): la posteriore di τ resta vicina al prior")
    ax[0].legend(fontsize=7)
    ax[1].plot(TAU_GRID, prof, "o-", color="k")
    ax[1].axhline(s3c["threshold_95"], color="#d62728", ls="--", lw=1, label="soglia 95% del vantaggio della forma 2")
    ax[1].set_xlabel("τ (anni)")
    ax[1].set_ylabel("SSE(τ) − SSE minima")
    ax[1].set_title("C lungo: profilo piatto, τ non identificabile (insieme 0–5 anni)")
    ax[1].legend(fontsize=7)
    save(fig, "fig6_tau", "Sinistra: quantili di τ a priori e a posteriori nel confronto bayesiano A (HMI e ARISE, livelli R1 e C2): i dati "
         "spostano poco la distribuzione. Destra: profilo della forma 2 sulla resa polare secolare (C lungo, secondaria 3): nessun τ è preferito: τ non identificabile.")


def fig7():
    c = pd.read_csv(CLONG_CELLS)
    w = (c.Abar / c.Abar.mean()).to_numpy()
    z = ((c.abs_rate - c.abs_rate.mean()) / c.abs_rate.std(ddof=1)).to_numpy()
    groups = sorted(set(zip(c.cycle, c.hemisphere)))
    X0 = np.column_stack([((c.cycle == a) & (c.hemisphere == b)).astype(float) for a, b in groups] + [c["T"], c["T"] ** 2])
    sw = np.sqrt(w)

    def resid(v):
        beta = np.linalg.lstsq(X0 * sw[:, None], v * sw, rcond=None)[0]
        return v - X0 @ beta
    ry, rz = resid(c.yp1.to_numpy()), resid(z)
    slope = float((w * rz) @ ry / ((w * rz) @ rz))     # Frisch-Waugh: the M5 coefficient of z
    ybar = float((w / w.sum()) @ c.yp1)
    pd.DataFrame(dict(y=c.y, hemisphere=c.hemisphere, cycle=c.cycle, era=c.era, z_resid=rz, yield_resid=ry)).to_csv(
        DATA / "fig7_residui_parziali.csv", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for era, col in (("faculae", "#8c564b"), ("magnetograph", "#1f77b4")):
        m = (c.era == era).to_numpy()
        ax[0].scatter(rz[m], ry[m], s=14, color=col, label={"faculae": "facole MWO 1907–1966", "magnetograph": "magnetografi 1967–2016"}[era])
    xx = np.linspace(rz.min(), rz.max(), 10)
    ax[0].plot(xx, slope * xx, "k-", lw=1.5, label=f"pendenza {100 * slope / ybar:+.1f}% di Ȳ per DS")
    ax[0].plot(xx, -0.20 * ybar * xx, "--", color="#d62728", lw=1, label="calo del 20% per DS (previsione)")
    ax[0].axhline(0, color="k", lw=0.5)
    ax[0].set_xlabel("|Ṫ| standardizzato, a pari T e ciclo (residuo)")
    ax[0].set_ylabel("resa polare, a pari T e ciclo (residuo)")
    ax[0].set_title("C lungo: resa polare contro |Ṫ| (127 celle)")
    ax[0].legend(fontsize=7)
    sa = json.loads(CLONG.read_text())["sign_audit_mean_yield_lag1"]
    keys = sorted(sa, key=lambda k: (int(k[:-1]), k[-1]))
    pd.DataFrame(dict(cycle_hemisphere=keys, mean_yield_lag1=[sa[k] for k in keys], source=str(CLONG))).to_csv(
        DATA / "fig7_rese_medie.csv", index=False)
    ax[1].bar(range(len(keys)), [sa[k] for k in keys], color=["#1f77b4" if k.endswith("N") else "#d62728" for k in keys])
    ax[1].set_xticks(range(len(keys)))
    ax[1].set_xticklabels(keys, rotation=90, fontsize=7)
    ax[1].set_ylabel("resa media (10²² Mx per 100 μHem)")
    ax[1].set_title("Resa media per ciclo ed emisfero (positiva in 22/22)")
    save(fig, "fig7_C_lungo_resa", "Sinistra: grafico dei residui parziali del modello M5 di C lungo (Frisch–Waugh): la pendenza osservata è "
         "vicina a zero, la retta tratteggiata mostra il calo del 20% previsto, non distinguibile per potenza (23,9%). Destra: rese medie per ciclo.")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7):
        f()
        print("ok", f.__name__)


if __name__ == "__main__":
    main()
