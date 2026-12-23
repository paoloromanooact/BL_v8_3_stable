#!/usr/bin/env python3
"""Figures for the April note (docs/sharp_bl_diagnostics.pdf), Eq. (8) and tau: seven descriptive figures built ONLY from
products already frozen, run and recounted (no new analysis, no new fit). Output: figures/EQ8_NOTA/ (PNG) and
figures/EQ8_NOTA/data/ (the plotted numbers as CSV, with the source file of each number).

  fig1a-d  monthly BL efficiency in the note's four forms (eq. 13, 14, 12, branch without cos lambda), each with its formula
  fig1e-f  T = +-sqrt(SSN) and Tdot (S1), separately
  fig1g-i  C2 per Carrington rotation (eq. 13), ARISE and Yeates 2020 per-region efficiencies (E1)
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
    path = OUT / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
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


EFFICIENCIES = [   # (column, file name, title, formula (mathtext), unit, note)
    ("epsilon_flux_mm", "fig1a_efficienza_flusso_eq13",
     "Efficienza BL normalizzata in flusso (eq. 9 e 13 della nota)",
     r"$\epsilon_{BL}=\dfrac{\sum_i \Phi_i\, d_i\, \cos\lambda_i\, \sin\alpha_i\, H_i}{\sum_i \Phi_i}$", "Mm",
     "Proxy migliore della nota (§ 4.1, § 5.1); è la risposta primaria di R1, C2 e S2."),
    ("epsilon_area_mm", "fig1b_efficienza_area_eq14",
     "Efficienza BL normalizzata in area (eq. 11 e 14 della nota)",
     r"$\epsilon^{(A)}_{BL}=\dfrac{\sum_i A_i\, d_i\, \cos\lambda_i\, \sin\alpha_i\, H_i}{\sum_i A_i}$", "Mm",
     "Proxy in area magnetica (§ 4.2, § 5.2); A_i = area dei pixel delle due polarità."),
    ("epsilon_minimal", "fig1c_efficienza_minima_eq12",
     "Efficienza BL con il proxy minimo (eq. 12 della nota, normalizzata in area)",
     r"$\epsilon^{min}_{BL}=\dfrac{\sum_i A_i\, \cos\lambda_i\, \sin\alpha_i\, H_i}{\sum_i A_i}$", "adimensionale",
     "Proxy minimo (§ 4.3): senza separazione delle polarità d_i."),
    ("signed_tilt_source_per_flux_mm", "fig1d_efficienza_senza_coslambda",
     "Ramo senza il fattore di latitudine (controllo del test 3)",
     r"$\epsilon'_{BL}=\dfrac{\sum_i \Phi_i\, d_i\, \sin\alpha_i\, H_i}{\sum_i \Phi_i}$", "Mm",
     "Come l'eq. 13 ma senza cos λ_i (ramo Φ d sin α H del test 3, § 7.3)."),
]


def all_efficiency_cells():
    e = pd.read_csv(EFF)
    e = e[e.n >= 3].copy()                           # cells with at least 3 regions (eq. 13/24), N, S and total
    e["date"] = pd.to_datetime(e.month)
    return e


def fig1():
    e = all_efficiency_cells()
    for col, name, title, formula, unit, note in EFFICIENCIES:
        fig, ax = plt.subplots(figsize=(9, 4.6))
        for h, c, lab in (("N", "#1f77b4", "Nord"), ("S", "#d62728", "Sud"), ("total", "k", "totale (eq. 10)")):
            g = e[e.hemisphere == h]
            if h != "total":
                ax.plot(g.date, g[col], ".", ms=3, color=c, alpha=0.8)
            sm = g.set_index("date")[col].rolling("365D", center=True, min_periods=6).median()
            sm = sm.reindex(pd.date_range(sm.index.min(), sm.index.max(), freq="MS"))   # missing months break the line
            ax.plot(sm.index, sm.values, "-", color=c, lw=1.6 if h != "total" else 1.2, label=f"{lab}: mediana su 12 mesi")
        ax.axhline(0, color="k", lw=0.6)
        lo, hi = np.nanpercentile(e[col], 1), np.nanpercentile(e[col], 99)
        n_out = int(((e[col] < lo) | (e[col] > hi)).sum())
        ax.set_ylim(lo, hi)
        ax.set_ylabel(f"efficienza ({unit})")
        ax.set_title(title + "\n" + formula, fontsize=10)      # formula above the axes: no overlap with the data
        ax.legend(fontsize=7, loc="lower right")
        save(fig, name, f"Celle mese civile × emisfero con almeno 3 regioni HMI (EFFICIENCIES_BY_MONTH.csv); punti: Nord e Sud; linee: "
             f"mediana mobile su 12 mesi (Nord, Sud, totale). Il totale (eq. 10) somma numeratore e denominatore dei due "
             f"emisferi nello stesso mese, non è la media delle due efficienze; anche il totale richiede almeno 3 regioni complessive. Asse al 1°–99° percentile ({n_out} celle fuori scala, presenti nel CSV). "
             f"Φ_i flusso, d_i separazione delle polarità, λ_i latitudine, α_i tilt nella convenzione di Joy, H_i = ±1 (Hale/anti-Hale). {note}")
    e[["month", "hemisphere", "n"] + [c[0] for c in EFFICIENCIES]].to_csv(DATA / "fig1_efficienze.csv", index=False)
    s = s1_series()
    for col, name, title, formula, ylab, cap in (
            ("T_SG7", "fig1e_T", "Proxy toroidale T della nota (eq. 5)",
             r"$T(t)=\pm\sqrt{SSN(t)}$  (segno + nei cicli pari, lisciato con Savitzky–Golay su 7 mesi)", "T = ±√SSN",
             "SILSO V2.0, numero di macchie mensile emisferico, gennaio 1992–settembre 2026 (S1); esclusi i mesi provvisori e le "
             "finestre di lisciatura che attraversano un minimo (interruzioni ai cambi di ciclo)."),
            ("Tdot_SG7_per_year", "fig1f_Tdot", "Velocità di variazione Ṫ (eq. 16 della nota)",
             r"$\dot T(t)=\dfrac{dT}{dt}$  (derivata del polinomio di Savitzky–Golay su 7 mesi), in √SSN per anno; $\chi=\tau\dot T$ (eq. 17)",
             "Ṫ (√SSN per anno)",
             "Stessa serie di S1. La Ṫ mensile contiene fluttuazioni di pochi mesi più ampie della variazione di ciclo (vedi fig. 2).")):
        fig, ax = plt.subplots(figsize=(9, 4.2))
        for h, c in (("N", "#1f77b4"), ("S", "#d62728")):
            q = s[s.channel == h]
            ax.plot(q.date, q[col], "-", color=c, lw=1.1, label={"N": "Nord", "S": "Sud"}[h])
        ax.axhline(0, color="k", lw=0.6)
        ax.set_ylabel(ylab)
        ax.set_title(title + "\n" + formula, fontsize=10)      # formula above the axes: no overlap with the data
        ax.legend(fontsize=8, loc="lower right")
        save(fig, name, cap)
    s[["channel", "month", "cycle", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig1_T_Tdot.csv", index=False)


C2_CELLS = Path("results/EQ8_HMI/R1/OBSERVED/CELLS_DETAIL_C2_sqrt_masked.csv")
E1_PAIRS = Path("results/EQ8_HMI/ARISE_E1/E1_PAIRS.csv")


def year_of_cr_bl(cr):
    """Mid-time of a Carrington rotation in years (runner calendar, as H6/C long)."""
    return 2000.0 + (2398140.2270 + 27.2752316 * (np.asarray(cr, float) + 0.5) - 2451545.0) / 365.25


def fig1_more():
    # fig1g: C2, eq. 13 per Carrington rotation (R1 sample)
    c = pd.read_csv(C2_CELLS)
    c["year"] = year_of_cr_bl(c.cr)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for h, col, lab in (("N", "#1f77b4", "Nord"), ("S", "#d62728", "Sud")):
        g = c[c.hemisphere == h].sort_values("cr")
        ax.plot(g.year, g.response_eps13_mm, ".", ms=4, color=col, alpha=0.8)
        sm = g.set_index("cr").response_eps13_mm.reindex(range(int(g.cr.min()), int(g.cr.max()) + 1)) \
            .rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(g.cr))                                  # no line where the cell is missing
        ax.plot(year_of_cr_bl(sm.index), sm.values, "-", color=col, lw=1.6, label=f"{lab}: mediana su 13 rotazioni")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylabel("efficienza (Mm)")
    ax.set_title("Efficienza C2 per rotazione di Carrington (eq. 13 su celle CR × emisfero, campione R1)\n"
                 r"$\epsilon_{C2}=\dfrac{\sum_i \Phi_i\, e_i}{\sum_i \Phi_i},\quad e_i=d_i\,\cos\lambda_i\,\sin\gamma_i\,H_i$", fontsize=10)
    ax.legend(fontsize=7, loc="lower right")
    save(fig, "fig1g_efficienza_C2_per_rotazione", f"{len(c)} celle CR × emisfero con almeno 3 regioni (CELLS_DETAIL_C2_sqrt_masked.csv, "
         "proxy magnetico, cicli 24–25), risposta dei passi B, C1, A e H. Stessa eq. (13), ma per rotazione e sul campione R1 (1938 regioni).")
    c[["cr", "year", "hemisphere", "n", "response_eps13_mm"]].assign(source=str(C2_CELLS)).to_csv(DATA / "fig1g_C2.csv", index=False)
    # fig1h, fig1i: ARISE and Yeates 2020 (E1), per-region efficiencies on matched regions, per CR median
    e = pd.read_csv(E1_PAIRS)
    for name, cols, title, cap in (
            ("fig1h_efficienza_ARISE", ("e_A_map", "e_A_bmr"), "ARISE v4 (E1, HMI)",
             "ARISE: momento di dipolo dalla mappa (Di) o dal bipolo (Di_bmr) del catalogo, regioni abbinate alle nostre (classe «net»)."),
            ("fig1i_efficienza_Yeates", ("e_Y_map", "e_Y_bmr"), "Yeates et al. 2020 (E1, HMI)",
             "Yeates 2020 (bmrsharps_evol): momento di dipolo dalla mappa o dal bipolo, regioni SHARP abbinate.")):
        m = e.dropna(subset=list(cols)).copy()
        m["year"] = year_of_cr_bl(m.cr)
        fig, ax = plt.subplots(figsize=(9, 4.6))
        for col, lab, st in (("e_ours", "nostra (e_i dell'eq. 13)", "k"), (cols[0], "catalogo, da mappa", "#ff7f0e"),
                             (cols[1], "catalogo, da bipolo", "#2ca02c")):
            med = m.groupby("cr")[col].median()
            present = med.index
            med = med.reindex(range(int(m.cr.min()), int(m.cr.max()) + 1)).rolling(13, center=True, min_periods=5).median()
            med = med.where(med.index.isin(present))                       # no line where no region
            ax.plot(year_of_cr_bl(med.index), med.values, "-", color=st, lw=1.6, label=lab)
        ax.plot(m.year, m[cols[0]], ".", ms=2, color="#ff7f0e", alpha=0.35)
        ax.axhline(0, color="k", lw=0.6)
        ax.set_ylabel("efficienza per regione (Mm)")
        ax.set_title(f"Efficienza per regione dal catalogo {title}, confrontata con la nostra\n"
                     r"$e=\sigma_c\,\dfrac{8\pi R^2 R_{ref}\, D}{3\,\Phi}\times10^{-8}$  (cm → Mm)" + ("  (R = 6,955·10¹⁰ cm, R$_{ref}$ = 6,96·10¹⁰ cm)"
                     if "ARISE" in title else "  (R = R$_{ref}$ = 6,96·10¹⁰ cm)"), fontsize=10)
        ax.legend(fontsize=7, loc="lower right")
        save(fig, name, f"{len(m)} regioni HMI con valore del catalogo (E1_PAIRS.csv). Linee: mediana per rotazione delle regioni, poi mediana "
             f"mobile su 13 rotazioni, sulle stesse regioni per le tre curve; punti: valori da mappa. σ_c = +1 nel ciclo 24, −1 nel 25; "
             f"D momento di dipolo, Φ flusso del catalogo; le curve da mappa e da bipolo quasi coincidono. {cap}")
        m[["HARPNUM", "cr", "hemisphere", "cycle", "e_ours", *cols]].assign(source=str(E1_PAIRS)).to_csv(DATA / f"{Path(name).name}.csv", index=False)


def fig1_recalc():
    """fig1j (ARISE MDI + HMI, H6-SSN sample) and fig1k (T5 eta): DESCRIPTIVE recomputation with the existing recipes
    (Codex ACCETTO, RISPOSTA_CODEX_FIGURE_NOTA_R5.txt), no fit, no verdict; series, formulas and provenance saved."""
    import sys
    sys.path.insert(0, "scripts")
    sys.path.insert(0, "python")
    import eq8_h6_ssn as HS
    import eq8_h6_areas as H
    import eq8_arise_efficiency_e1 as E1
    HS.setup()
    R = H.S["designs"]["both"]
    v = E1.read_arise_values()
    m = R[["CR", "Label", "cycle", "hemisphere"]].merge(v[["CR", "Label", "flux_pos", "flux_neg", "Di", "Di_bmr"]],
                                                       on=["CR", "Label"], how="left", validate="one_to_one")
    phi = m.flux_pos + m.flux_neg.abs()
    sigma = m.cycle.map(H.SIGMA_C)                   # 23: -1, 24: +1, 25: -1 (H6-SSN)
    m["e_map"] = E1.efficiency(sigma, m.Di, phi, E1.R_ARISE)
    m["e_bmr"] = E1.efficiency(sigma, m.Di_bmr, phi, E1.R_ARISE)
    m["phi"] = phi
    rows = []
    for (cr, h), g in m.dropna(subset=["e_map", "e_bmr"]).groupby(["CR", "hemisphere"]):
        if len(g) >= 3:
            rows.append(dict(cr=int(cr), hemisphere=h, n=len(g), eps_map=float((g.phi * g.e_map).sum() / g.phi.sum()),
                             eps_bmr=float((g.phi * g.e_bmr).sum() / g.phi.sum())))
    c = pd.DataFrame(rows)
    c["year"] = year_of_cr_bl(c.cr)
    c.assign(source="H6-SSN sample 'both' + ARISE v4 xlsx, E1 formula (recomputed, descriptive)").to_csv(
        DATA / "fig1j_ARISE_MDI_HMI.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for h, col, lab in (("N", "#1f77b4", "Nord"), ("S", "#d62728", "Sud")):
        g = c[c.hemisphere == h].sort_values("cr")
        ax.plot(g.year, g.eps_map, ".", ms=3, color=col, alpha=0.7)
        sm = g.set_index("cr").eps_map.reindex(range(int(c.cr.min()), int(c.cr.max()) + 1)).rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(g.cr))
        ax.plot(year_of_cr_bl(sm.index), sm.values, "-", color=col, lw=1.6, label=f"{lab}: da mappa, mediana su 13 rotazioni")
    ax.axvline(year_of_cr_bl(2097), color="#7f7f7f", ls="--", lw=1, label="passaggio MDI → HMI (CR 2097)")
    ax.axhline(0, color="k", lw=0.6)
    lo, hi = np.nanpercentile(c.eps_map, 1), np.nanpercentile(c.eps_map, 99)
    ax.set_ylim(lo, hi)
    ax.set_ylabel("efficienza (Mm)")
    ax.set_title("Efficienza ARISE su MDI e HMI per rotazione × emisfero (cicli 23–25, ricalcolo descrittivo)\n"
                 r"$\epsilon=\dfrac{\sum_i \Phi_i e_i}{\sum_i \Phi_i},\quad e_i=\sigma_c\,\dfrac{8\pi R^2 R_{ref} D_i}{3\Phi_i}\times 10^{-8}$"
                 r"  (R = 6,955·10¹⁰ cm, R$_{ref}$ = 6,96·10¹⁰ cm, cm → Mm)", fontsize=9.5)
    ax.legend(fontsize=7, loc="lower right")
    save(fig, "fig1j_efficienza_ARISE_MDI_HMI", f"{len(c)} celle con almeno 3 regioni dal campione ARISE di H6-SSN (2851 regioni, CR 1912–2303; nelle celle entrano "
         f"{int(c.n.sum())} regioni), "
         "momento di dipolo dalla mappa (Di); la versione da bipolo (Di_bmr) è nel CSV e quasi coincide. σ_c = −1 nei cicli 23 e 25, +1 nel 24. "
         f"Asse al 1°–99° percentile ({int(((c.eps_map < lo) | (c.eps_map > hi)).sum())} celle fuori scala, nel CSV). "
         "Discontinuità strumentale alla CR 2097 (MDI → HMI). Ricalcolo descriptivo con la ricetta di H6 ed E1: nessun fit, nessun verdetto.".replace("descriptivo", "descrittivo"))
    # T5: eta = sum D* / sum Phi per CR x hemisphere (P2 sample S, SSN activity filter as cells())
    from sharpbl import run_p2
    cat = pd.read_csv("results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False)
    d = run_p2.add_activity(run_p2.samples(cat)["S"], run_p2.load_silso())
    series = {"D*": run_p2.cells(d, "A_monthly", "d_star")}
    for lr in (8.0, 12.0, 15.0):
        d2 = d.assign(d_lr=d["d_star"] * np.exp(-d["lat"] ** 2 / (2 * lr ** 2)))
        series[f"λ_R = {lr:.0f}°"] = run_p2.cells(d2, "A_monthly", "d_lr")
    out = pd.concat([v.assign(quantity=k) for k, v in series.items()])
    out["year"] = year_of_cr_bl(out.CR)
    out.assign(source="python/sharpbl/run_p2.py cells() on P1_SBL_CATALOG_BY_HARP.csv, sample S (recomputed, descriptive)").to_csv(
        DATA / "fig1k_T5_eta.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    base = series["D*"]
    for h, col, lab in (("N", "#1f77b4", "Nord"), ("S", "#d62728", "Sud")):
        g = base[base.hemisphere == h].sort_values("CR")
        ax.plot(year_of_cr_bl(g.CR), g.eta, ".", ms=3, color=col, alpha=0.7)
        sm = g.set_index("CR").eta.reindex(range(int(base.CR.min()), int(base.CR.max()) + 1)).rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(g.CR))
        ax.plot(year_of_cr_bl(sm.index), sm.values, "-", color=col, lw=1.6, label=f"{lab}: D*, mediana su 13 rotazioni")
    for (k, g), ls in zip([(k, v) for k, v in series.items() if k != "D*"], (":", "-.", "--")):
        tot = g.groupby("CR").apply(lambda x: (x.eta * x.phi).sum() / x.phi.sum())
        sm = tot.reindex(range(int(base.CR.min()), int(base.CR.max()) + 1)).rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(tot.index))
        ax.plot(year_of_cr_bl(sm.index), sm.values, ls, color="k", lw=1.1, label=f"N + S (celle ammissibili, pesate in flusso), {k}")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylabel("η (G/Mx)")
    ax.set_title("Efficienza magnetica di T5 (P2), per rotazione × emisfero (ricalcolo descrittivo)\n"
                 r"$\eta=\dfrac{\sum_i D^*_i}{\sum_i \Phi_i}$, con $D^*_i=s_c\,D_{ax,i}$ e varianti $D^*_i\,e^{-\lambda_i^2/2\lambda_R^2}$, $\lambda_R$ = 8°, 12°, 15°", fontsize=9.5)
    ax.legend(fontsize=7, loc="lower right")
    save(fig, "fig1k_efficienza_magnetica_T5", f"{len(base)} celle CR × emisfero con almeno 3 regioni (campione S di P2, {int(base.n.sum())} regioni, "
         "cicli 24–25; filtro di disponibilità dell'attività SSN di cells()). D_ax contributo al dipolo assiale della regione bilanciata (G), "
         "s_c segno di ciclo (S_CYCLE di run_p2: +1 nel ciclo 24, −1 nel 25). Le curve N + S aggregano per rotazione le sole celle ammissibili "
         "(≥ 3 regioni), pesate con il flusso. Ricalcolo descrittivo con run_p2.cells(): nessun fit, nessun verdetto.")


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
    ax[0, 0].set_ylabel("Ṫ con il segno del ciclo (√SSN per anno)")
    ax[1, 0].set_ylabel("Ṫ lisciata con il segno del ciclo (√SSN per anno)")
    save(fig, "fig2_degenerazione_T_Tdot", "In alto: la Ṫ mensile usata nei test è dominata da fluttuazioni di pochi mesi, più ampie della variazione "
         "di ciclo. In basso (lisciatura su 13 mesi, solo per illustrare): ogni ciclo percorre, in prima approssimazione, un anello (salita sopra lo "
         "zero, discesa sotto), con oscillazioni residue; a un dato |T| corrispondono soprattutto due valori di Ṫ, uno in salita e uno in discesa. Per le forme quadratiche dell'eq. (8), su un ciclo sinusoidale Ṫ² = ω²(A² − T²) e, per "
         "τω ≤ 1, la forma 2 coincide con una forma 1 a coefficiente non negativo: le due forme si distinguono solo per le differenze fra cicli e fra salita e discesa. S1, SILSO 1992–2026.")
    s[["channel", "month", "cycle", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig2_T_Tdot.csv", index=False)
    pd.concat(smooth).assign(source=str(S1)).to_csv(DATA / "fig2_lisciato_13_mesi.csv", index=False)


def _common_monthly_cells():
    """Monthly cells with both T from SSN (S1) and T from B_r (HMI variant A, CR containing the 15th): the paired sample."""
    s, e = s1_series(), efficiency_cells()
    m = e.merge(s[["channel", "month", "T_SG7", "Tdot_SG7_per_year"]], left_on=["hemisphere", "month"],
                right_on=["channel", "month"]).dropna(subset=["T_SG7", "Tdot_SG7_per_year"])
    a = _t_magnetic_A()
    jd = (m.date + pd.Timedelta(days=14)).map(pd.Timestamp.to_julian_date).to_numpy()
    m["cr"] = np.floor((jd - 2398140.2270) / 27.2752316).astype(int)
    m = m.merge(a, on=["cr", "hemisphere"], how="left").dropna(subset=["T", "Tdot_per_day"])
    return m


def fig3():
    m = _common_monthly_cells()                      # same cells as fig3_Br (paired comparison)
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
    fig.colorbar(sc, cax=cax, label="|Ṫ| (√SSN per anno)")
    n_out = int(((m.epsilon_flux_mm < np.nanpercentile(m.epsilon_flux_mm, 1)) |
                 (m.epsilon_flux_mm > np.nanpercentile(m.epsilon_flux_mm, 99))).sum())
    n_sat = int((np.abs(m.Tdot_SG7_per_year) > vmax).sum())
    save(fig, "fig3_efficienza_T_Tdot", f"Asse verticale al 1°–99° percentile ({n_out} celle fuori scala); colore saturato al 95° percentile di |Ṫ| "
         f"({n_sat} celle). Celle mese × emisfero di EFFICIENCIES_BY_MONTH.csv con almeno 3 regioni e con entrambi i T ({len(m)}, le stesse della versione B_r; insieme vicino ma non identico "
         "al campione primario di S2: 140 celle al Nord, 92 al Sud). A parità di |T| le celle con |Ṫ| alto (giallo) e basso (viola) si sovrappongono: "
         "nessuna separazione visibile, coerente con S2 (non decidibile per potenza). La dispersione fra celle supera di molto il calo del 20% cercato.")
    m[["hemisphere", "month", "n", "epsilon_flux_mm", "T_SG7", "Tdot_SG7_per_year"]].to_csv(DATA / "fig3_celle.csv", index=False)


YIELD2 = Path("results/EQ8_SSN/S3_YIELD/YIELD2_CELLS.csv")
FIT_C = Path("results/EQ8_HMI/C_TEST5/FIT_TEST5.json")
FIT_CE = Path("results/EQ8_C_EXTENDED/FIT_C_EXTENDED.json")
B_SUM = Path("results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json")
T_LABEL = {"Br": "T da B$_r$ (magnetico)", "SSN": "T da SSN (definizioni dei singoli passi in didascalia)", "aree": "T dalle aree delle macchie"}


def _test5_rel(design, fitfile):
    """Test 5 with T from B_r (C, C extended): gamma (raw, per unit of |Tdot|) from the frozen fit, converted to % of the
    weighted mean yield per SD of |Tdot|, using the cells of YIELD2_CELLS.csv (checked: same gamma within 1e-9)."""
    c = pd.read_csv(YIELD2)
    g = c[(c.design == design) & (c.lag == 13)]
    G = sorted(set(zip(g.cycle, g.hemisphere)))
    X = np.column_stack([((g.cycle == a) & (g.hemisphere == b)).astype(float) for a, b in G] + [g.T_mag, g.T_mag ** 2, g.abs_rate_mag])
    w = (g.phi_flux_mx / g.phi_flux_mx.mean()).to_numpy()
    sw = np.sqrt(w)
    gam = np.linalg.lstsq(X * sw[:, None], g.yp1.to_numpy() * sw, rcond=None)[0][-1]
    f = json.loads(fitfile.read_text())
    ref = f["gamma_13"] if "gamma_13" in f else f["primary"]["gamma_13"]
    ci = f["gamma_13_ci"] if "gamma_13_ci" in f else f["primary"]["gamma_13_ci"]
    assert abs(gam - ref) < 1e-9, (design, gam, ref)
    k = 100 * g.abs_rate_mag.std(ddof=1) / ((w / w.sum()) @ g.yp1)
    return gam * k, ci[0] * k, ci[1] * k


def _forest(rows, name, title, caption, panel_titles, ref_lines):
    df = pd.DataFrame(rows, columns=["panel", "label", "est", "lo", "hi", "source"])
    df.to_csv(DATA / f"{name}.csv", index=False)
    panels = [p for p in panel_titles if p in set(df.panel)]
    hr = [max(1.2, len(df[df.panel == p])) for p in panels]
    fig, ax = plt.subplots(len(panels), 1, figsize=(8.5, 1.3 + 0.75 * sum(hr)), gridspec_kw=dict(height_ratios=hr))
    ax = np.atleast_1d(ax)
    for i, p in enumerate(panels):
        d = df[df.panel == p].reset_index(drop=True)
        y = np.arange(len(d))[::-1]
        ax[i].errorbar(d.est, y, xerr=[d.est - d.lo, d.hi - d.est], fmt="o", color="k", capsize=3)
        for x0, lab, col in ref_lines.get(p, []):
            ax[i].axvline(x0, color=col, ls="--" if col != "k" else "-", lw=1, label=lab)
        if ref_lines.get(p):
            ax[i].legend(fontsize=7, loc="upper left")
        ax[i].set_yticks(y)
        ax[i].set_yticklabels(d.label, fontsize=8)
        ax[i].set_title(panel_titles[p], fontsize=8.5)
    fig.suptitle(title, fontsize=10)
    save(fig, name, caption)


def fig4():
    PT = {"a": "Test 5, resa polare: variazione per DS di |Ṫ| (% della resa media); la nota prevede < 0",
          "b": "Test 2 / previsione 2, efficienza: contrasto fra fasi (Mm); la nota prevede < 0",
          "c": "Test 3, residui di Joy: guadagno predittivo G₃ (χ al posto di T) e G₃′ (χ aggiunto a T); > 0 favorisce χ",
          "d": "Test 4: frazione di mesi o rotazioni in cui l'emisfero con |Ṫ| maggiore ha l'efficienza minore; la nota prevede > 0,5",
          "e": "Test 3, tilt (Kodaikanal): pendenza dei residui di Joy per DS di |Ṫ| (gradi)",
          "f": "Previsione 3: contributo dipolare firmato per regione, effetto dal 25° al 75° percentile di |Ṫ| (10³⁰ Mx cm per HARP); la nota prevede < 0"}
    zero = [(0, "zero", "k")]
    # --- T from B_r
    b = json.loads(B_SUM.read_text())
    rows = [("a", "C, HMI 2010–2026 (prima forma, calibrato dopo ricalibrazione)", *_test5_rel("C", FIT_C), str(FIT_C)),
            ("a", "C esteso, MDI ciclo 23 (prima forma; calibrato dopo ricalibrazione, non decidibile per potenza)", *_test5_rel("CE", FIT_CE), str(FIT_CE))]
    for lv in ("R1", "C2"):
        t = b["test2"][lv]
        rows.append(("b", f"B, previsione 2 (D₂, a pari ampiezza), {lv}", t["D2"], *t["interval"], str(B_SUM)))
    rows.append(("c", "B, G₃ (SHARP, 17 blocchi)", b["test3"]["G3"]["value"], *b["test3"]["G3"]["interval"], str(B_SUM)))
    rows.append(("c", "B, G₃′ (χ aggiunto a T)", b["test3"]["G3_incremental"]["value"], *b["test3"]["G3_incremental"]["interval"], str(B_SUM)))
    for lv in ("R1", "C2"):
        t = b["test4"][lv]
        rows.append(("d", f"B, F₄, {lv} ({t['concordant']} concordi, {t['discordant']} discordi)", t["F4"], *t["interval"], str(B_SUM)))
    h8 = json.loads(Path("results/EQ8_HMI/H8_PER_BMR/H8_SUMMARY.json").read_text())["primary"]
    for ph, lab in (("g", "crescita"), ("d", "declino")):
        rows.append(("f", f"H8, fase di {lab} (descrittivo)", h8[f"effect_iqr_{ph}"], *h8[f"effect_iqr_{ph}_ci"],
                     "results/EQ8_HMI/H8_PER_BMR/H8_SUMMARY.json"))
    _forest(rows, "fig4_effetti_T_Br", "Effetto di Ṫ nei test della nota con " + T_LABEL["Br"] + " (Ṫ derivata dallo stesso T)",
            "T magnetico HMI (variante A) per B e C; MDI + HMI (E-a2) per C esteso. Stime osservate con intervalli 95% dai prodotti congelati "
            "(B_SUMMARY.json, FIT_TEST5.json, FIT_C_EXTENDED.json); per il test 5 γ è convertito in % della resa media per DS di |Ṫ| con le celle "
            "di YIELD2_CELLS.csv (stesso γ verificato). Tutti post hoc; nessun intervallo esclude lo zero o 0,5 nel verso previsto. "
            "G₃′ ha l'intervallo sotto lo zero: aggiungere χ peggiora la previsione.",
            {k: PT[k] for k in "abcdf"}, {"a": [(0, "zero", "k"), (-20, "calo del 20% cercato", "#d62728")], "b": zero,
                                          "c": zero, "d": [(0.5, "nessuna associazione (0,5)", "k")], "f": zero})
    # --- T from SSN
    s3 = json.loads(S3.read_text())
    rows = []
    for key, lab in (("C_ssn_esclusione", "S3 HMI (seconda forma; calibrato)"), ("CE_ssn_esclusione", "S3 MDI (calibrazione fallita; descrittivo)")):
        d = s3[key]["descriptive"]
        f = d["gamma_star_13"] / d["gamma_13"]
        rows.append(("a", lab, 100 * d["gamma_star_13"], 100 * d["gamma_13_ci"][0] * f, 100 * d["gamma_13_ci"][1] * f, str(S3)))
    s4 = json.loads(S4.read_text())["observed"]
    for key, lab in (("P2min_N", "S4 test 2 Nord (P₂ᵐⁱⁿ)"), ("P2min_S", "S4 test 2 Sud (opposto, descrittivo)"),
                     ("D2_plus_N", "S4 previsione 2 Nord (D₂⁺: salita rapida contro lenta)"),
                     ("D2_plus_S", "S4 previsione 2 Sud (D₂⁺: salita rapida contro lenta)")):
        d = s4["cells"][key]
        rows.append(("b", lab, d["est"], d["ci"][0], d["ci"][1], str(S4)))
    t3 = s4["test3"]
    rows.append(("c", "S4, G₃ (T firmato; calibrato)", t3["G3"]["est"], *t3["G3"]["ci"], str(S4)))
    rows.append(("c", "S4, G₃′ (χ aggiunto a T)", t3["G3p"]["est"], *t3["G3p"]["ci"], str(S4)))
    f4 = s4["cells"]["F4"]
    rows.append(("d", "S4, F₄ (36 concordi, 51 discordi; non calibrato)", f4["est"], f4["ci"][0], f4["ci"][1], str(S4)))
    p3 = s4["prediction3"]
    for ph, lab in (("g", "crescita"), ("d", "declino")):
        rows.append(("f", f"S4, fase di {lab} (non calibrato)", p3[f"effect_iqr_{ph}"], *p3[f"effect_iqr_{ph}_ci"], str(S4)))
    _forest(rows, "fig4_effetti_T_SSN", "Effetto di Ṫ nei test della nota con " + T_LABEL["SSN"] + " (Ṫ derivata dallo stesso T)",
            "S3: √SSN senza segno interpolata al centro della rotazione; S4: T = ±√SSN mensile (S1). Stime osservate con intervalli 95% (S3_RESULTS.json, S4_SUMMARY.json). Tutti gli intervalli contengono lo "
            "zero (o 0,5) tranne il test 2 al Sud, opposto alla previsione e descrittivo. Il test 4 con SSN non è calibrato.",
            {k: PT[k] for k in "abcdf"}, {"a": [(0, "zero", "k"), (-20, "calo del 20% cercato", "#d62728")], "b": zero,
                                          "c": zero, "d": [(0.5, "nessuna associazione (0,5)", "k")], "f": zero})
    # --- T from sunspot areas
    cl = json.loads(CLONG.read_text())["primary"]
    ybar = cl["power"]["ybar1"]
    g, ci = cl["observed"]["gamma1"], cl["observed"]["boot"]["gamma1"]
    k = json.loads(K.read_text())["results"]["primary"]["partial_slopes_full_sample"]
    rows = [("a", "C lungo 1907–2016 (resa in area; calibrato)", 100 * g / ybar, 100 * ci[0] / ybar, 100 * ci[1] / ybar, str(CLONG)),
            ("e", "Kodaikanal 1906–1986 (descrittivo)", k["slope_chi_per_sd"], *k["slope_chi_per_sd_ci"], str(K))]
    _forest(rows, "fig4_effetti_T_aree", "Effetto di Ṫ nei test con " + T_LABEL["aree"] + " (Ṫ derivata dallo stesso T)",
            "T = √(A/100 μHem) dalle aree emisferiche (1874–2016): unica scelta prima del 1996, senza SSN. Intervalli 95% (C_LONG.json, K_SUMMARY.json).",
            {k2: PT[k2] for k2 in ("a", "e")}, {"a": [(0, "zero", "k"), (-20, "calo del 20% cercato", "#d62728")], "e": zero})


POWER = [  # (T source, design, what, delta, power %, source) - frozen summaries, as written in table D
    ("Br", "B (HMI) R1", "forma 1", "10%", 19.0, "results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json"),
    ("Br", "B (HMI) C2", "forma 1", "10%", 8.5, "results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json"),
    ("Br", "C1 (HMI) R1", "forma 2", "20%", 56.5, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("Br", "C1 (HMI) C2", "forma 2", "20%", 43.0, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("Br", "C1 test 1 R1", "test 1", "20%", 16.5, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("Br", "C1 test 1 C2", "test 1", "20%", 17.0, "results/EQ8_HMI/R1/PROTOCOL_C1/SUMMARY_C1.json"),
    ("Br", "Test 5 ricalibrato, C (HMI)", "test 5", "20%", 69.0, "results/EQ8_TEST5_RECAL/TEST5_RECAL.json"),
    ("Br", "Test 5 ricalibrato, C esteso (MDI)", "test 5", "20%", 25.9, "results/EQ8_TEST5_RECAL/TEST5_RECAL.json"),
    ("SSN", "S2 HMI mensile, Nord", "forma 2 (O1)", "20%", 20.5, "results/EQ8_SSN/S2_FORMS/SUMMARY_S2_MONTH_N.json"),
    ("SSN", "S2 HMI mensile, Sud", "forma 2 (O1)", "20%", 16.5, "results/EQ8_SSN/S2_FORMS/SUMMARY_S2_MONTH_S.json"),
    ("SSN", "S3 HMI (seconda forma eq. 23)", "test 5", "20%", 50.0, str(S3)),
    ("aree", "B1 Mount Wilson 1976–2012 C2", "forma 2", "20%", 45.5, "results/EQ8_B1_MWO/SUMMARY_B1_C2.json"),
    ("aree", "C lungo 1907–2016", "test 5", "20%", 23.9, str(CLONG)),
]


def extra_power():
    """Further power figures read from the frozen summaries (Codex R16): A (BF21 in favour of M2 at delta 20%), S2 secondary
    levels (O1, row 7 = M2 delta 0.2), S4 tests (power_delta20), H6 SSN and H6 areas (G2, noise x1)."""
    rows = []
    for inst, src in (("HMI", "Br"), ("ARISE", "Br")):
        f = Path(f"results/EQ8_A_BAYES/{inst}/CALIBRATION_A.json")
        d = json.loads(f.read_text())
        for lv in ("R1", "C2"):
            b = d[f"{lv}/M2_0.2"]["log10_BF21"]
            rows.append((src, f"A {inst} {lv} (BF₂₁ a favore di M2)", "forma 2", "20%", 100 * b["favour"] / b["n"], str(f)))
    for lv in ("MONTH", "CR_CELLS", "R1"):
        f = Path(f"results/EQ8_SSN/S2_FORMS/SUMMARY_S2_{lv}.json")
        rows.append(("SSN", f"S2 secondario {lv}", "forma 2 (O1)", "20%", 100 * json.loads(f.read_text())["table"]["7"]["O1"][0], str(f)))
    cp = json.loads(S4.read_text())["calibration_power"]
    for key, lab in (("P2min_N", "test 2 Nord"), ("P2min_S", "test 2 Sud"), ("P2mean_N", "test 2 Nord, media (sensibilità)"),
                     ("P2mean_S", "test 2 Sud, media (sensibilità)"), ("D2_plus_N", "previsione 2 Nord"), ("D2_plus_S", "previsione 2 Sud"),
                     ("D2_minus_N", "previsione 2 Nord, declino (sensibilità)"), ("D2_minus_S", "previsione 2 Sud, declino (sensibilità)"),
                     ("D2_abs_N", "previsione 2 Nord, |Ṫ| (sensibilità)"), ("D2_abs_S", "previsione 2 Sud, |Ṫ| (sensibilità)"),
                     ("F4", "test 4 (non calibrato)")):
        rows.append(("SSN", f"S4 {lab}", key, "20%", 100 * cp[key]["power_delta20"]["frac"], str(S4)))
    rows.append(("SSN", "S4 previsione 3 (non calibrato)", "P3", "20%", 100 * cp["P3"]["power_injection20"]["frac"]
                 if isinstance(cp["P3"].get("power_injection20"), dict) else 100 * cp["P3"]["power_injection20"], str(S4)))
    for folder, src in (("H6_SSN", "SSN"), ("H6_AREAS", "aree")):
        f = Path(f"results/EQ8_HMI/{folder}/THRESHOLDS_H6.json")
        t = json.loads(f.read_text())
        for key in sorted(t):
            if "G2" in t[key] and "1.0" in t[key]["G2"].get("power", {}):
                rows.append((src, f"{'H6 SSN' if src == 'SSN' else 'H6 aree'} {key} (non calibrato)", "forma 2 (G2)", "20%",
                             100 * t[key]["G2"]["power"]["1.0"]["rate"], str(f)))
    return rows


def fig5():
    df = pd.DataFrame(POWER + extra_power(), columns=["T_source", "design", "what", "delta", "power", "source"])
    for src, name in (("Br", "fig5_potenza_T_Br"), ("SSN", "fig5_potenza_T_SSN"), ("aree", "fig5_potenza_T_aree")):
        d = df[df.T_source == src].reset_index(drop=True)
        d.to_csv(DATA / f"{name}.csv", index=False)
        fig, ax = plt.subplots(figsize=(8.5, 1.4 + 0.42 * len(d)))
        y = np.arange(len(d))[::-1]
        ax.barh(y, d.power, color=["#9467bd" if x == "10%" else "#1f77b4" for x in d.delta])
        ax.axvline(80, color="#d62728", ls="--", lw=1.2, label="soglia richiesta (80%)")
        for yi, pw, dl in zip(y, d.power, d.delta):
            ax.text(pw + 1, yi, f"{pw:.1f}% (δ = {dl})", va="center", fontsize=7)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{a} — {b}" for a, b in zip(d.design, d.what)], fontsize=7.5)
        ax.set_xlim(0, 100)
        ax.set_xlabel("potenza: probabilità di rilevare un calo vero (simulazioni)")
        ax.legend(fontsize=8, loc="lower right")
        ax.set_title("Potenza dei disegni con " + T_LABEL[src])
        save(fig, name, "Potenza a un calo del 20% (viola: solo calo del 10% simulato in B), letta dai riepiloghi congelati (fonte di ogni barra nel CSV); "
             "per A è la frazione di repliche con BF₂₁ a favore di M2, per H6 la potenza di G2 a rumore ×1 di passi non calibrati. "
             "Nessun disegno raggiunge l'80%." + (" In E-b (T magnetico MDI + HMI) una rilevazione con identificazione "
                                                              "congiunta di τ nello 0,5% delle repliche." if src == "Br" else ""))


def fig6():
    rows = []
    for inst, p in A.items():
        r = json.loads(p.read_text())["results"]
        for lev in ("R1", "C2"):
            t = r[lev]["tau"]
            rows.append((f"A {inst} {lev}", "posteriore", t["posterior_years"]["q05"], t["posterior_years"]["q50"], t["posterior_years"]["q95"]))
            rows.append((f"A {inst} {lev}", "prior", t["prior_years"]["q05"], t["prior_years"]["q50"], t["prior_years"]["q95"]))
    df = pd.DataFrame(rows, columns=["case", "kind", "q05", "q50", "q95"])
    df.to_csv(DATA / "fig6_tau_T_Br.csv", index=False)
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    cases = list(dict.fromkeys(df.case))
    for i, c in enumerate(cases):
        for kind, off, col in (("prior", -0.15, "#7f7f7f"), ("posteriore", 0.15, "#1f77b4")):
            d = df[(df.case == c) & (df.kind == kind)].iloc[0]
            ax.errorbar(d.q50, i + off, xerr=[[d.q50 - d.q05], [d.q95 - d.q50]], fmt="o", color=col, capsize=3,
                        label=kind if i == 0 else None)
    ax.set_xscale("log")
    ax.set_xticks([0.1, 0.3, 1, 3, 5])
    ax.set_xticklabels(["0,1", "0,3", "1", "3", "5"])
    ax.set_yticks(range(len(cases)))
    ax.set_yticklabels(cases)
    ax.set_xlabel("τ (anni), mediana e intervallo 5–95%")
    ax.set_title("τ con " + T_LABEL["Br"] + ": la posteriore resta vicina al prior (A, bayesiano)", fontsize=9.5)
    ax.legend(fontsize=7)
    save(fig, "fig6_tau_T_Br", "Confronto bayesiano A: HMI con T magnetico HMI (variante A), ARISE MDI + HMI con T magnetico E-a2; livelli R1 e C2. "
         "I dati spostano poco la distribuzione di τ: τ non identificabile. Con T da SSN: profili descrittivi non calibrati di H6-SSN "
         "(fig6_tau_T_SSN); S2 non ha un fit osservato (non ammesso per potenza insufficiente). Il profilo di τ con T da B_r nel fit "
         "diretto sull'efficienza SHARP è la fig. 8.")
    h6 = json.loads(Path("results/EQ8_HMI/H6_SSN/SUMMARY_H6.json").read_text())["results"]
    grid_days = np.array([0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000], float)
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    rows = []
    for key, col in (("mdi/R1", "#1f77b4"), ("mdi/C2", "#ff7f0e"), ("both/R1", "#2ca02c"), ("both/C2", "#9467bd")):
        prof = h6[key].get("tau_profile")
        if not prof:
            continue
        v = 100 * np.asarray(prof, float)
        ax.plot(grid_days / 365.25, v, "o-", ms=3, color=col, label=key)
        rows += [dict(case=key, tau_years=g / 365.25, delta_sse_percent=float(x)) for g, x in zip(grid_days, v)]
    pd.DataFrame(rows).assign(source="results/EQ8_HMI/H6_SSN/SUMMARY_H6.json").to_csv(DATA / "fig6_tau_T_SSN.csv", index=False)
    ax.set_xlabel("τ (anni)")
    ax.set_ylabel("aumento della SSE rispetto al minimo (%)")
    ax.set_title("τ con T = √(SSN/10) senza segno: profili osservati di H6-SSN (NON calibrati, descrittivi)", fontsize=9.5)
    ax.legend(fontsize=7)
    save(fig, "fig6_tau_T_SSN", "H6-SSN: T = √(SSN/10) senza segno, dalla SSN emisferica SILSO per rotazione, risposta ARISE (MDI e HMI); profili della forma 2 per i disegni "
         "«mdi» (solo ciclo 23) e «both» (cicli 23–25), livelli R1 e C2. Il passo è «non calibrato»: il generatore non riproduce i residui, "
         "quindi nessun intervallo di τ è dichiarabile; le variazioni della SSE sono di pochi millesimi (< 0,4 %). Lettura solo descrittiva.")
    s3c = json.loads(CLONG.read_text())["secondary3"]
    prof = np.array(s3c["sse_profile"]) - min(s3c["sse_profile"])
    pd.DataFrame(dict(tau_years=TAU_GRID, delta_sse=prof)).to_csv(DATA / "fig6_tau_T_aree.csv", index=False)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(TAU_GRID, prof, "o-", color="k")
    ax.axhline(s3c["threshold_95"], color="#d62728", ls="--", lw=1, label="soglia 95% del vantaggio della forma 2")
    ax.set_xlabel("τ (anni)")
    ax.set_ylabel("SSE(τ) − SSE minima")
    ax.set_title("τ con " + T_LABEL["aree"] + ": profilo piatto (C lungo), τ non identificabile", fontsize=9.5)
    ax.legend(fontsize=7)
    save(fig, "fig6_tau_T_aree", "Profilo della forma 2 sulla resa polare secolare (C lungo, secondaria 3, 1907–2016): nessun τ fra 0 e 5 anni è preferito.")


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


OBSERVED = Path("results/EQ8_HMI/R1/OBSERVED/OBSERVED.json")


def fig8():
    """Profile of tau in the direct fit of Eq. (8) form 2 on the SHARP BL efficiency (steps B and C1, HMI, magnetic T):
    relative increase of the SSE over its minimum, primary fit and the robustness checks already saved."""
    d = json.loads(OBSERVED.read_text())["A_primary"]
    rows = []
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), sharey=False)
    for k, (lv, lab) in enumerate((("R1", "R1: 1938 regioni"), ("C2", "C2: 255 celle CR × emisfero"))):
        x = d[lv]
        grid = np.array(x["tau_profile"]["grid_days"], float) / 365.25
        prim = 100 * np.array(x["tau_profile"]["values"], float)
        checks = {"finestra SG 3": x["windows"]["3"]["fit"]["tau_profile"], "finestra SG 5": x["windows"]["5"]["fit"]["tau_profile"],
                  "finestra SG 11": x["windows"]["11"]["fit"]["tau_profile"], "finestra SG 15": x["windows"]["15"]["fit"]["tau_profile"],
                  "senza il minimo di ciclo": x["cycle_minimum_excluded"]["fit"]["tau_profile"]}
        if "weights_unweighted" in x:
            checks["pesi uguali"] = x["weights_unweighted"]["tau_profile"]
        palette = {"finestra SG 3": "#1f77b4", "finestra SG 5": "#ff7f0e", "finestra SG 11": "#2ca02c",
                   "finestra SG 15": "#9467bd", "senza il minimo di ciclo": "#8c564b", "pesi uguali": "#e377c2"}
        ax[k].plot(grid, prim, "o-", color="#d62728", lw=2.6, ms=5, label="fit primario (finestra SG 7)", zorder=5)
        for name, v in checks.items():
            v = 100 * np.asarray(v, float)
            ax[k].plot(grid, v - v.min(), "-", color=palette[name], lw=1.4, label=name)
            rows += [dict(level=lv, curve=name, tau_years=g, delta_sse_percent=float(w - v.min())) for g, w in zip(grid, v)]
        rows += [dict(level=lv, curve="primario", tau_years=g, delta_sse_percent=float(w)) for g, w in zip(grid, prim)]
        a = x["fit"].get("a")
        lim = x["fit"].get("tau_limits_days")
        ax[k].set_title(f"{lab}; a stimato = {a:.3g}" + (f"; insieme di τ = {lim[0][0]}–{lim[0][1]} giorni" if lim else ""), fontsize=9)
        ax[k].set_xlabel("τ (anni)   [scala in percento: tutte le variazioni sono < 0,2 %]")
        ax[k].legend(fontsize=7, loc="center right")
    ax[0].set_ylabel("aumento della SSE rispetto al minimo (%)")
    fig.suptitle("Profilo di τ nel fit diretto dell'eq. (8), forma 2, sull'efficienza SHARP HMI (passi B e C1)\n"
                 r"$\epsilon_{BL}=\dfrac{\sum_k \beta_k C_k}{1+a\left[(T/\sqrt{10})^2+(\tau\dot T/\sqrt{10})^2\right]}$"
                 "\nC_k: ciclo × emisfero, (|λ| − 15°) per ciclo, log del flusso, età (in C2: |λ| pesata per flusso, log del flusso medio, età media)", fontsize=9.5)
    pd.DataFrame(rows).assign(source=str(OBSERVED)).to_csv(DATA / "fig8_profilo_tau_SHARP.csv", index=False)
    save(fig, "fig8_profilo_tau_SHARP", "Per ogni τ fra 0 e 3000 giorni (0–8,2 anni) il modello si adatta ai dati con il numeratore di composizione (β) e a liberi, "
         "predittori in scala fissa (T/√10, Ṫ per giorno, τ in giorni); SSE pesata per flusso in R1 e uniforme in C2; la curva è "
         "l'aumento percentuale della somma dei residui al quadrato rispetto al τ migliore (OBSERVED.json, variante A, T dal proxy magnetico HMI). "
         "R1: a stimato = 0, quindi τ non entra nel modello e il profilo è nullo. C2: la SSE cambia al più dello 0,19% su tutta la griglia; "
         "l'insieme di τ compatibile è l'intera griglia (C1, τ non identificabile: solo limiti). Rosso: fit primario; altri colori: stessi profili nei "
         "controlli già salvati, ciascuno riferito al proprio minimo; le curve non visibili coincidono con quella rossa (in R1 «finestra SG 3», «finestra SG 11» "
         "e «senza il minimo di ciclo», in C2 «senza il minimo di ciclo»). Descrittivo; T = ±√SSN (S2) non ha un fit osservato perché non era ammesso (potenza insufficiente).")


PRED_E = Path("results/EQ8_E/PREDICTORS_MDI_HMI.csv")


def _t_magnetic_A():
    """Variant A (primary of B, C1, A): T = sqrt(A), A = mean |B_r| (pixels >= 50 G, others 0) of the HMI synoptic map in
    0-40 deg of the hemisphere with the SHARP source footprints masked; SG quadratic on 7 CR (value, derivative per day)."""
    import sys
    sys.path.insert(0, "scripts")
    import eq8_hmi_r1_prechecks as PC
    act = pd.read_csv(PC.MASKED)
    act = act[(act.status == "ok") & (act.method == "source_mask")]
    raw = PC.series(act, "raw_activity_g")
    rows = []
    for h in "NS":
        r = np.sqrt(raw[h].clip(lower=0))
        T, Td = PC.sg(r, 7, 0), PC.sg(r, 7, 1)
        rows += [dict(cr=int(c), hemisphere=h, T=float(a), Tdot_per_day=float(b)) for c, a, b in zip(r.index, T, Td)]
    return pd.DataFrame(rows)


def _t_areas():
    """Hemispheric sunspot areas (Greenwich + USAF/NOAA), T = sqrt(A/100 uHem), SG 7 CR (recipe of H6 areas and C long)."""
    import sys
    sys.path.insert(0, "scripts")
    import eq8_c_long as CL
    fr = CL.area_frame()
    mins = CL.minima(fr)
    fr["cycle"] = [CL.cycle_of_cr(mins, h, k) for h, k in zip(fr.hemisphere, fr.cr)]
    return fr[["cr", "hemisphere", "T", "Tdot_per_day", "cycle"]].rename(columns={"cycle": "cyc"}), mins


def _ts_pair(df, xcol, name_T, name_Td, title_T, title_Td, formula_T, ylabT, cap_T, cap_Td, vline=None):
    for col, name, title, ylab, cap, form in (("T", name_T, title_T, ylabT, cap_T, formula_T),
                                              ("Tdot_per_year", name_Td, title_Td, "Ṫ (" + ylabT.split("(")[-1].rstrip(")") + " per anno)",
                                               cap_Td, r"$\dot T=dT/dt$ (derivata del polinomio di Savitzky–Golay su 7 rotazioni)")):
        fig, ax = plt.subplots(figsize=(10, 4.2))
        for h, c in (("N", "#1f77b4"), ("S", "#d62728")):
            g = df[df.hemisphere == h].set_index(xcol).sort_index()
            g = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))      # gaps stay NaN: no line across them
            ax.plot(year_of_cr_bl(g.index), g[col], "-", color=c, lw=1.0, label={"N": "Nord", "S": "Sud"}[h])
        if vline:
            ax.axvline(vline[0], color="#7f7f7f", ls="--", lw=1, label=vline[1])
        if col != "T":
            ax.axhline(0, color="k", lw=0.6)
        ax.set_ylabel(ylab)
        ax.set_title(title + "\n" + form, fontsize=10)
        ax.legend(fontsize=8, loc="upper right")
        save(fig, name, cap)


def fig_T_non_ssn():
    # magnetic HMI, variant A
    a = _t_magnetic_A()
    a["year"] = year_of_cr_bl(a.cr)
    a["Tdot_per_year"] = a.Tdot_per_day * 365.25
    a.assign(source="results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv (source_mask), recipe of scripts/eq8_hmi_r1.py").to_csv(
        DATA / "fig1l_T_magnetico_HMI.csv", index=False)
    _ts_pair(a, "cr", "fig1l_T_magnetico_HMI", "fig1m_Tdot_magnetico_HMI",
             "T magnetico HMI (variante A, primario di B, C1, A e della fig. 8)", "Ṫ magnetica HMI (variante A)",
             r"$T=\sqrt{\langle|B_r|\rangle}$  (sinottiche HMI, 0–40°: media sui pixel finiti non mascherati, |B$_r$| < 50 G posto a 0; regioni SHARP mascherate; SG su 7 rotazioni)",
             "T (√G)", "Per rotazione di Carrington ed emisfero, 2010–2026, dal campo magnetico invece che da SSN. Nei fit il T entra diviso per "
             "√10 (scala fissa); i buchi sono rotazioni con copertura insufficiente della mappa o finestre SG incomplete.",
             "Derivata SG per giorno, qui riportata per anno. Nei fit τ è in giorni e Ṫ per giorno.")
    # magnetic MDI + HMI, E-a2
    e = pd.read_csv(PRED_E)
    e = e[e["T"].notna()].copy()
    e["year"] = year_of_cr_bl(e.cr)
    e["Tdot_per_year"] = e.Tdot_per_day * 365.25
    _ts_pair(e, "cr", "fig1n_T_magnetico_MDI_HMI", "fig1o_Tdot_magnetico_MDI_HMI",
             "T magnetico MDI + HMI (E-a2, cicli 23–25)", "Ṫ magnetica MDI + HMI (E-a2)",
             r"$T=\sqrt{\langle|B_r|\rangle}$  (sinottiche MDI e HMI, 0–40°, senza soglia; A$_{MDI}$ diviso per 1,367 prima della radice; SG su 7 rotazioni per strumento)",
             "T (√G, scala HMI)", "Predittori di E-a2 (PREDICTORS_MDI_HMI.csv), usati da E-b, A su ARISE e C esteso; linea: passaggio MDI → HMI.",
             "Derivata SG per giorno, riportata per anno.", vline=(year_of_cr_bl(2097), "MDI → HMI (CR 2097)"))
    # sunspot areas
    ar, mins = _t_areas()
    ar = ar[ar["T"].notna()].copy()
    ar["year"] = year_of_cr_bl(ar.cr)
    ar["Tdot_per_year"] = ar.Tdot_per_day * 365.25
    ar.assign(source="daily_area.txt (NASA MSFC), recipe of scripts/eq8_h6_areas.py / eq8_c_long.py").to_csv(
        DATA / "fig1p_T_aree.csv", index=False)
    _ts_pair(ar, "cr", "fig1p_T_aree", "fig1q_Tdot_aree",
             "T dalle aree delle macchie, 1874–2016 (H6 aree, C lungo, Kodaikanal)", "Ṫ dalle aree delle macchie",
             r"$T=\sqrt{\bar A/100\,\mu\mathrm{Hem}}$  (area media emisferica per rotazione, Greenwich e USAF/NOAA; SG su 7 rotazioni)",
             "T (adimensionale)", "Aree giornaliere emisferiche NASA MSFC fino al 31/10/2016; senza SSN. Buchi: rotazioni con meno dell'80% dei "
             "giorni validi o finestre SG incomplete; valori negativi di T dopo SG posti a 0.", "Derivata SG per giorno, riportata per anno.")
    return a, ar, mins


def fig2_non_ssn():
    a, ar, mins = fig_T_non_ssn()
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    # magnetic HMI loops; cycle colour from the dates of the minima (Dec 2008, Dec 2019: colour only)
    a["cyc"] = np.where(a.year < 2019.95, 24, 25)
    for k, h in enumerate("NS"):
        g = a[a.hemisphere == h]
        for c, q in g.groupby("cyc"):
            q = q.set_index("cr").sort_index()
            q = q.reindex(range(int(q.index.min()), int(q.index.max()) + 1))      # gaps stay NaN
            ax[0, k].plot(q["T"], q.Tdot_per_year, "-o", ms=1.5, lw=0.8, color=CYCLE_COLOURS[int(c)], label=f"ciclo {int(c)}")
        ax[0, k].axhline(0, color="k", lw=0.6)
        ax[0, k].set_title(f"{h}: T magnetico HMI (variante A), SG 7 rotazioni", fontsize=9)
        ax[0, k].set_xlabel("T (√G)")
        ax[0, k].legend(fontsize=7)
        q = ar[ar.hemisphere == h]
        cmap = plt.get_cmap("viridis")
        cycles = sorted(int(c) for c in q.cyc.dropna().unique())
        for i, c in enumerate(cycles):
            z = q[q.cyc == c].set_index("cr").sort_index()
            z = z.reindex(range(int(z.index.min()), int(z.index.max()) + 1))   # consecutive CR: gaps stay NaN
            Ts = z["T"].rolling(13, center=True, min_periods=13).mean()
            Tds = (Ts.shift(-1) - Ts.shift(1)) / 2 * 365.25 / 27.2753
            ax[1, k].plot(Ts, Tds, "-", lw=1.1, color=cmap(i / max(1, len(cycles) - 1)), label=f"ciclo {c}")
        ax[1, k].axhline(0, color="k", lw=0.6)
        ax[1, k].set_title(f"{h}: T dalle aree, lisciato su 13 rotazioni (cicli {cycles[0]}–{cycles[-1]})", fontsize=9)
        ax[1, k].set_xlabel("T = √(A/100 μHem)")
        ax[1, k].legend(fontsize=6, ncol=2)
    ax[0, 0].set_ylabel("Ṫ (√G per anno)")
    ax[1, 0].set_ylabel("Ṫ lisciata (per anno)")
    save(fig, "fig2b_degenerazione_T_non_SSN", "Come la fig. 2, ma con T non derivato da SSN. In alto: T magnetico HMI (il primario dei fit di "
         "B, C1, A e della fig. 8) e la sua Ṫ, per rotazione, cicli 24–25 (colori assegnati con le date dei minimi, solo per la figura). "
         "In basso: T dalle aree delle macchie, 1874–2016 (già lisciato con SG su 7 rotazioni), con una media mobile ulteriore su 13 rotazioni "
         "dentro ogni ciclo (cicli dai minimi delle aree). "
         "Ogni ciclo percorre un anello (salita sopra lo zero, discesa sotto); i cicli differiscono in ampiezza e velocità, ed è da queste "
         "differenze che dipende la possibilità di separare le due forme dell'eq. (8).")


def fig3_non_ssn():
    c = pd.read_csv(C2_CELLS)
    fig = plt.figure(figsize=(10.5, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.05])
    ax = [fig.add_subplot(gs[0, 0])]
    ax.append(fig.add_subplot(gs[0, 1], sharey=ax[0]))
    cax = fig.add_subplot(gs[0, 2])
    z = np.abs(c.R7) * 365.25
    vmax = np.nanpercentile(z, 95)
    for k, h in enumerate("NS"):
        g = c[c.hemisphere == h]
        sc = ax[k].scatter(g.T0, g.response_eps13_mm, c=np.abs(g.R7) * 365.25, s=14, cmap="viridis", vmin=0, vmax=vmax)
        ax[k].axhline(0, color="k", lw=0.6)
        ax[k].set_xlabel("T magnetico HMI (√G), variante A")
        ax[k].set_title(f"{h}: {len(g)} celle C2 (rotazione × emisfero)")
    ax[0].set_ylabel("ε_BL (Mm), eq. 13")
    fig.colorbar(sc, cax=cax, label="|Ṫ| (√G per anno)")
    save(fig, "fig3b_efficienza_T_magnetico", f"Come la fig. 3, ma con il T magnetico HMI (variante A) e le celle C2 (CELLS_DETAIL_C2_sqrt_masked.csv, "
         f"T0 e R7 del runner, valutati al centro della rotazione della cella), cioè i dati del fit della fig. 8. Colore saturato al 95° percentile di |Ṫ| "
         f"({int((z > vmax).sum())} celle). A parità di T le celle con |Ṫ| alto e basso si sovrappongono.")


def fig2_Br():
    """fig2 with T from B_r (HMI variant A): monthly-equivalent layout, per CR (top SG7, bottom extra 13-CR mean, within cycle)."""
    a = _t_magnetic_A()
    a["year"] = year_of_cr_bl(a.cr)
    a["Tdot_per_year"] = a.Tdot_per_day * 365.25
    a["cyc"] = np.where(a.year < 2019.95, 24, 25)
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.5), sharex=True)
    for k, h in enumerate("NS"):
        for c, q in a[a.hemisphere == h].groupby("cyc"):
            q = q.set_index("cr").sort_index()
            q = q.reindex(range(int(q.index.min()), int(q.index.max()) + 1))
            col = CYCLE_COLOURS[int(c)]
            ax[0, k].plot(q["T"], q.Tdot_per_year, "-o", ms=1.5, lw=0.7, color=col, label=f"ciclo {int(c)}")
            Ts = q["T"].rolling(13, center=True, min_periods=13).mean()
            Tds = (Ts.shift(-1) - Ts.shift(1)) / 2 * 365.25 / 27.2753
            ax[1, k].plot(Ts, Tds, "-", lw=1.5, color=col, label=f"ciclo {int(c)}")
        for r in range(2):
            ax[r, k].axhline(0, color="k", lw=0.6)
        ax[0, k].set_title(f"{h}: per rotazione, come nei test (SG 7 rotazioni)", fontsize=9)
        ax[1, k].set_title(f"{h}: con media mobile su 13 rotazioni (solo illustrazione)", fontsize=9)
        ax[1, k].set_xlabel("T da B$_r$ (√G)")
        ax[0, k].legend(fontsize=7)
    ax[0, 0].set_ylabel("Ṫ (√G per anno)")
    ax[1, 0].set_ylabel("Ṫ lisciata (√G per anno)")
    fig.suptitle("Come la fig. 2, con " + T_LABEL["Br"] + " invece di SSN (T magnetico HMI, variante A; Ṫ derivata dallo stesso T)", fontsize=10)
    save(fig, "fig2_Br_degenerazione_T_Tdot", "T = √⟨|B_r|⟩ delle sinottiche HMI (variante A, il primario dei fit B, C1, A e della fig. 8), per rotazione; "
         "colori dei cicli dalle date dei minimi, solo per la figura. In alto la Ṫ usata nei fit; in basso una media mobile ulteriore su 13 "
         "rotazioni dentro ogni ciclo. Anche con T da B_r ogni ciclo percorre un anello e la Ṫ per rotazione contiene fluttuazioni rapide.")


def fig3_Br_monthly():
    """fig3 with T from B_r: the same monthly efficiency cells as fig3, T and Tdot of the CR containing the middle of the month."""
    m = _common_monthly_cells()                      # same cells as fig3 (paired comparison)
    m["absTd"] = np.abs(m.Tdot_per_day) * 365.25
    fig = plt.figure(figsize=(10.5, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.05])
    ax = [fig.add_subplot(gs[0, 0])]
    ax.append(fig.add_subplot(gs[0, 1], sharey=ax[0]))
    cax = fig.add_subplot(gs[0, 2])
    vmax = np.nanpercentile(m.absTd, 95)
    for k, h in enumerate("NS"):
        g = m[m.hemisphere == h]
        sc = ax[k].scatter(g["T"], g.epsilon_flux_mm, c=g.absTd, s=12, cmap="viridis", vmin=0, vmax=vmax)
        ax[k].axhline(0, color="k", lw=0.6)
        ax[k].set_xlabel("T da B$_r$ (√G)")
        ax[k].set_title(f"{h}: {len(g)} celle mensili")
    lo, hi = np.nanpercentile(m.epsilon_flux_mm, 1), np.nanpercentile(m.epsilon_flux_mm, 99)
    ax[0].set_ylim(lo, hi)
    ax[0].set_ylabel("ε_BL (Mm), eq. 13")
    fig.colorbar(sc, cax=cax, label="|Ṫ| (√G per anno)")
    fig.suptitle("Come la fig. 3, con " + T_LABEL["Br"] + " invece di SSN", fontsize=10)
    m[["hemisphere", "month", "cr", "n", "epsilon_flux_mm", "T", "Tdot_per_day"]].to_csv(DATA / "fig3_Br_celle_mensili.csv", index=False)
    save(fig, "fig3_Br_efficienza_mensile", f"Stesse {len(m)} celle mensili della fig. 3 (EFFICIENCIES_BY_MONTH.csv, ≥ 3 regioni, con entrambi i T); T e Ṫ magnetici HMI (variante A) "
         f"della rotazione che contiene il 15 del mese. Asse al 1°–99° percentile ({int(((m.epsilon_flux_mm < lo) | (m.epsilon_flux_mm > hi)).sum())} "
         f"celle fuori scala); colore saturato al 95° percentile ({int((m.absTd > vmax).sum())} celle). Le celle con |Ṫ| alto e basso si sovrappongono.")


def fig7_test5_hmi():
    """Test 5 on HMI (cells of C and S3, lag 13): partial residuals of M5 against |Tdot|, T from B_r (C: first form, flux
    weights) and T from SSN (S3 primary: second form, SSN-integral weights, cells with mean SSN >= 5)."""
    c = pd.read_csv(YIELD2)
    out = []
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    specs = (("Br", c[(c.design == "C") & (c.lag == 13)], "yp1", "T_mag", "abs_rate_mag", "phi_flux_mx",
              "prima forma (ΔD/ΣΦ), C: 343 celle"),
             ("SSN", c[(c.design == "C") & (c.lag == 13)], "yp1", "T", "abs_rate", "phi_flux_mx",
              "prima forma (ΔD/ΣΦ), stesse 343 celle e pesi di C"),
             ("SSN", c[(c.design == "C") & (c.lag == 13) & (~c.excluded_primary)], "yp", "T", "abs_rate", "ssn_integral",
              "seconda forma (ΔD/∫SSN), S3: 320 celle"))
    for k, (src, g, ycol, tcol, rcol, wcol, lab) in enumerate(specs):
        G = sorted(set(zip(g.cycle, g.hemisphere)))
        X0 = np.column_stack([((g.cycle == a) & (g.hemisphere == b)).astype(float) for a, b in G] + [g[tcol], g[tcol] ** 2])
        w = (g[wcol] / g[wcol].mean()).to_numpy()
        sw = np.sqrt(w)
        z = ((g[rcol] - g[rcol].mean()) / g[rcol].std(ddof=1)).to_numpy()

        def resid(v):
            beta = np.linalg.lstsq(X0 * sw[:, None], v * sw, rcond=None)[0]
            return v - X0 @ beta
        ry, rz = resid(g[ycol].to_numpy()), resid(z)
        slope = float((w * rz) @ ry / ((w * rz) @ rz))
        ybar = float((w / w.sum()) @ g[ycol])
        ax[k].scatter(rz, ry, s=10, c=np.where(g.hemisphere == "N", "#1f77b4", "#d62728"))
        xx = np.linspace(rz.min(), rz.max(), 10)
        ax[k].plot(xx, slope * xx, "k-", lw=1.5, label=f"pendenza {100 * slope / ybar:+.1f}% di Ȳ per DS")
        ax[k].plot(xx, -0.20 * ybar * xx, "--", color="#d62728", lw=1, label="calo del 20% per DS (previsione)")
        ax[k].axhline(0, color="k", lw=0.5)
        lo, hi = np.nanpercentile(ry, 1), np.nanpercentile(ry, 99)
        ax[k].set_ylim(lo - 0.1 * (hi - lo), hi + 0.1 * (hi - lo))
        ax[k].set_xlabel("|Ṫ| standardizzato, a pari T e ciclo (residuo)")
        ax[k].set_ylabel("resa, a pari T e ciclo (residuo)")
        ax[k].set_title(f"{T_LABEL[src] if src == 'Br' else 'T = √SSN senza segno'}: {lab}", fontsize=9)
        ax[k].legend(fontsize=7)
        out.append(pd.DataFrame(dict(T_source=src, panel=lab, cr=g.k, hemisphere=g.hemisphere, z_resid=rz, yield_resid=ry)))
    pd.concat(out).assign(source=str(YIELD2)).to_csv(DATA / "fig7b_test5_HMI.csv", index=False)
    fig.suptitle("Test 5 su HMI (ritardo 13 rotazioni): resa polare contro |Ṫ| con T da B$_r$ e con T da SSN", fontsize=10)
    save(fig, "fig7b_test5_HMI_Br_SSN", "Residui parziali del modello M5 (Frisch–Waugh) sulle celle di YIELD2_CELLS.csv. Sinistra: T magnetico HMI, risposta "
         "della prima forma dell'eq. (23), pesi in flusso (passo C). Centro: stessa risposta, celle e pesi, con T = √SSN (confronto a "
         "denominatore e pesi identici). Destra: √SSN, risposta della seconda forma, pesi = integrale di SSN, celle con SSN medio ≥ 5 "
         "(primario di S3). Negli ultimi due pannelli √SSN è senza segno, interpolata al centro della rotazione (S3). Punti blu Nord, rossi Sud; asse verticale con margine attorno al 1°–99° percentile. "
         "In entrambe le versioni la pendenza osservata è vicina a zero e il calo del 20% previsto non è distinguibile dal rumore.")


def fig9_quadrature():
    import sys
    sys.path.insert(0, "scripts")
    import eq8_h1_h7_reversal_quadrature as H7
    pm = pd.read_csv("results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv")
    rev = pd.read_csv("results/EQ8_HMI/H1_H7_REVERSAL/H1_REVERSALS.csv")
    rev = rev[(rev.source == "HMI") & (rev.status == "ok") & (rev.w == 13) & (rev.P == 13)]
    q7 = pd.read_csv("results/EQ8_HMI/H1_H7_REVERSAL/H7_QUADRATURE.csv")
    q7 = q7[q7.variant == "primary"]
    q1 = pd.read_csv("results/EQ8_SSN/S1_MONTHLY/S1_QUADRATURE.csv")
    q1 = q1[(q1.source == "HMI") & (q1.variant == "primary")]
    act = H7.activity("unmasked")
    s = s1_series()
    for src, name in (("Br", "fig9_quadratura_T_Br"), ("SSN", "fig9_quadratura_T_SSN")):
        fig, ax = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True)
        rows = []
        for k, h in enumerate("NS"):
            d = pm[pm.hemisphere == h].set_index("cr").D_g
            d = d.reindex(range(int(d.index.min()), int(d.index.max()) + 1)).rolling(13, center=True, min_periods=10).mean()
            dy = year_of_cr_bl(d.index)
            ax[k].plot(dy, d / np.nanmax(np.abs(d)), "-", color="#2ca02c", lw=1.6, label="momento polare HMI 60–75° (normalizzato)")
            if src == "Br":
                t = act[h]
                ty, tv, tl = year_of_cr_bl(t.index), t["T"].to_numpy(), "T da B$_r$, senza maschera (normalizzato)"
            else:
                q = s[s.channel == h]
                ty, tv, tl = q.year.to_numpy(), q.root13.to_numpy(), "√SSN, media mobile su 13 mesi (normalizzata)"
            ax[k].plot(ty, tv / np.nanmax(tv), "-", color="#1f77b4", lw=1.3, label=tl)
            for _, r in rev[rev.hemisphere == h].iterrows():
                ax[k].axvline(r.year_r, color="#2ca02c", ls=":", lw=1)
            qq = q7[q7.series == h] if src == "Br" else q1[q1.channel == h]
            for _, r in qq.iterrows():
                tmax = r.year_max_T if src == "Br" else r.t_max
                dq_y = r.dq_cr * 27.2753 / 365.25 if src == "Br" else r.dq_yr
                ax[k].axvline(tmax, color="#1f77b4", ls="--", lw=1)
                ax[k].text(tmax, 1.02, f"ciclo {int(r.cycle)}: Δ_q = {dq_y:+.2f} anni", fontsize=7, ha="center", color="#333333")
                rows.append(dict(hemisphere=h, cycle=int(r.cycle), t_max_T=float(tmax), dq_years=float(dq_y), reading=r.reading))
            ax[k].axhline(0, color="k", lw=0.6)
            ax[k].set_ylim(-1.15, 1.15)
            ax[k].set_xlabel("anno")
            ax[k].set_title(f"{h}", fontsize=9)
            ax[k].legend(fontsize=7, loc="lower left")
        ax[0].set_ylabel("valore normalizzato al massimo")
        pd.DataFrame(rows).to_csv(DATA / f"{name}.csv", index=False)
        fig.suptitle("Quadratura fra T e campo polare (§ 6, eq. 15) con " + (T_LABEL[src] if src == "Br" else "T da SSN, ampiezza senza segno (√SSN)"), fontsize=10)
        save(fig, name, ("H7 (T magnetico HMI senza maschera, SG su 7 rotazioni) " if src == "Br" else
              "S1 (√SSN mensile con media mobile su 13 mesi, la serie da cui S1 prende il massimo) ")
             + "e momento polare HMI di fascia 60–75° (POLAR_MOMENT_BY_CR.csv, media mobile su 13 rotazioni con almeno 10 valide, primario di H1), "
             "entrambi normalizzati al proprio massimo. Linee verdi punteggiate: inversioni polari H1 (w = P = 13); linee blu tratteggiate: "
             "massimo di T. Δ_q = t_inversione − t_massimo di T, in anni: la quadratura ideale corrisponde a Δ_q = 0. Tutti i cicli valutabili: «approssimativamente in quadratura». Descrittivo.")


# ----------------------------------------------------------------------------- every T version used in the project
EFF_CR = Path("results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_CR.csv")
MINIMA_YEARS = (1986.8, 1996.4, 2008.9, 2019.95)       # dates of the cycle minima, for the colours of the figures only


def _cycle_by_year(y):
    return 22 + np.searchsorted(np.array(MINIMA_YEARS), np.asarray(y), side="right") - 1


def _sg_series(raw, w=7, delta=27.2753):
    """Quadratic Savitzky-Golay on complete windows of consecutive units: value and derivative per day."""
    from scipy.signal import savgol_coeffs
    c0, c1 = savgol_coeffs(w, 2, use="dot"), savgol_coeffs(w, 2, deriv=1, delta=delta, use="dot")
    v = raw.to_numpy(float)
    T, D = np.full(len(v), np.nan), np.full(len(v), np.nan)
    h = w // 2
    for k in range(h, len(v) - h):
        win = v[k - h:k + h + 1]
        if np.isfinite(win).all():
            T[k], D[k] = c0 @ win, c1 @ win
    return T, D


def t_versions():
    """Every T used in the project, per hemisphere: dict name -> (DataFrame[key, hemisphere, year, T, Tdot_per_year, signed],
    unit ('mese' or 'rotazione'), description, formula). Recomputed only where the series was not saved (descriptive)."""
    import sys
    sys.path.insert(0, "scripts")
    out = {}
    # 1. SSN monthly (S1)
    s = s1_series()
    d = pd.DataFrame(dict(key=(s.date.dt.year * 12 + s.date.dt.month).to_numpy(), hemisphere=s.channel.to_numpy(), year=s.year.to_numpy(),
                          T=s.T_SG7.to_numpy(), Tdot_per_year=s.Tdot_SG7_per_year.to_numpy()))
    out["01_SSN_mensile"] = (d, "mese", True, "T = ±√SSN mensile emisferico SILSO V2.0, segno + nei cicli pari applicato prima della "
                             "lisciatura, SG su 7 mesi (S1; nota eq. 5)", r"$T=\pm\sqrt{SSN}$ (mensile, S1)", "√SSN")
    d = pd.DataFrame(dict(key=(s.date.dt.year * 12 + s.date.dt.month).to_numpy(), hemisphere=s.channel.to_numpy(), year=s.year.to_numpy(),
                          T=s.T_after.to_numpy(), Tdot_per_year=s.Tdot_after_per_day.to_numpy() * 365.25))
    out["01b_SSN_mensile_segno_dopo_SG"] = (d, "mese", True, "T = ±√SSN mensile con SG su 7 mesi dell'ampiezza e segno applicato dopo la "
                                            "lisciatura (variante usata da S2 e S4)", r"$T=\pm\,SG_7(\sqrt{SSN})$ (S2, S4)", "√SSN")
    # S3: |T_after| and sign x Tdot_after interpolated at the centre of each CR, with the functions of S3 itself
    import eq8_s3_ssn_yield as S3M
    amp = S3M.ssn_amplitude()
    rows = []
    for h in "NS":
        crs = np.arange(1909, 2317)
        vals = np.array([S3M.amplitude_at_cr(amp, h, int(k)) for k in crs])
        rows.append(pd.DataFrame(dict(key=crs, hemisphere=h, year=year_of_cr_bl(crs), T=vals[:, 0], Tdot_per_year=vals[:, 1] * 365.25)))
    out["01c_SSN_ampiezza_alle_rotazioni"] = (pd.concat(rows), "rotazione", False, "|T_after| (√SSN mensile, SG7 prima del segno) e segno × Ṫ_after "
                                              "interpolati al centro di ogni rotazione con le funzioni di S3 (rami HMI e MDI)", r"$|T|=\sqrt{SSN}$ alle rotazioni (S3)", "√SSN")
    # 2. SSN per Carrington rotation (H6-SSN)
    import eq8_h6_ssn as HS
    fr, _, _ = HS.ssn_series()
    d = pd.DataFrame(dict(key=fr.cr, hemisphere=fr.hemisphere, year=year_of_cr_bl(fr.cr), T=fr["T"], Tdot_per_year=fr.Tdot_per_day * 365.25))
    out["02_SSN_per_rotazione"] = (d, "rotazione", False, "T = √(SSN/10) senza segno, SSN emisferica SILSO per rotazione, SG su 7 rotazioni (H6-SSN; "
                                   "nel fit il runner divide ancora per √10)", r"$T=\sqrt{SSN/10}$ (per rotazione)", "√(SSN/10)")
    # 3. B_r HMI, variant A (masked)
    a = _t_magnetic_A()
    d = pd.DataFrame(dict(key=a.cr, hemisphere=a.hemisphere, year=year_of_cr_bl(a.cr), T=a["T"], Tdot_per_year=a.Tdot_per_day * 365.25))
    out["03_Br_HMI_mascherato"] = (d, "rotazione", False, "T = √⟨|B_r|⟩ HMI 0–40°, pixel < 50 G a zero, regioni SHARP mascherate, SG 7 (variante A: "
                                   "primario di B, C1, A, fig. 8)", r"$T=\sqrt{\langle|B_r|\rangle}$ (HMI, mascherato)", "√G")
    # 4. B_r HMI, unmasked (H1/H7)
    import eq8_h1_h7_reversal_quadrature as H7
    act = H7.activity("unmasked")
    rows = []
    for h in "NS":
        t = act[h]
        rows.append(pd.DataFrame(dict(key=t.index, hemisphere=h, year=year_of_cr_bl(t.index), T=t["T"].to_numpy(),
                                      Tdot_per_year=t.rate_signed.to_numpy() * 365.25)))
    out["04_Br_HMI_senza_maschera"] = (pd.concat(rows), "rotazione", False, "T = √⟨|B_r|⟩ HMI 0–40°, pixel < 50 G a zero, senza maschera, SG 7 "
                                       "(H1, H7; «integral» in B)", r"$T=\sqrt{\langle|B_r|\rangle}$ (HMI, senza maschera)", "√G")
    # T - T_min (B, integral proxy sensitivity): minimum of sqrt(raw) per hemisphere subtracted before smoothing
    import eq8_hmi_r1_prechecks as PC
    mi = pd.read_csv(PC.MASKED)
    mi = mi[(mi.status == "ok") & (mi.method == "unmasked")]
    rawi = PC.series(mi, "raw_activity_g")
    rows = []
    for h in "NS":
        r = np.sqrt(rawi[h].clip(lower=0))
        T, D = _sg_series(r - r.min())
        rows.append(pd.DataFrame(dict(key=r.index, hemisphere=h, year=year_of_cr_bl(r.index), T=T, Tdot_per_year=D * 365.25)))
    out["04b_Br_HMI_T_meno_Tmin"] = (pd.concat(rows), "rotazione", False, "T − T_min: √⟨|B_r|⟩ HMI senza maschera meno il suo minimo per emisfero, "
                                     "sottratto prima della lisciatura (sensibilità del passo B)", r"$T-T_{min}$ (HMI, senza maschera)", "√G")
    # 5-6. B_r MDI + HMI (E-a2), primary and 50 G threshold
    for name, f, txt in (("05_Br_MDI_HMI", PRED_E, "T = √⟨|B_r|⟩ sinottiche MDI e HMI 0–40°, senza soglia, A_MDI/1,367, SG 7 per strumento (E-a2: E-b, "
                          "A su ARISE, C esteso, test 5)"),
                         ("06_Br_MDI_HMI_soglia", Path("results/EQ8_E/PREDICTORS_THRESHOLDED_SENSITIVITY.csv"),
                          "come E-a2 ma con soglia: 50 G su HMI e 68 G su MDI, raccordo MDI/1,36 (sensibilità di E-a2)")):
        e = pd.read_csv(f)
        d = pd.DataFrame(dict(key=e.cr, hemisphere=e.hemisphere, year=year_of_cr_bl(e.cr), T=e["T"], Tdot_per_year=e.Tdot_per_day * 365.25))
        out[name] = (d, "rotazione", False, txt, r"$T=\sqrt{\langle|B_r|\rangle}$ (MDI + HMI)", "√G, scala HMI")
    # 7. T_syn direct (variant B, no square root)
    import eq8_hmi_r1_prechecks as PC
    m = pd.read_csv(PC.MASKED)
    m = m[(m.status == "ok") & (m.method == "source_mask")]
    raw = PC.series(m, "raw_activity_g")
    rows = []
    for h in "NS":
        T, D = _sg_series(raw[h])
        rows.append(pd.DataFrame(dict(key=raw[h].index, hemisphere=h, year=year_of_cr_bl(raw[h].index), T=T, Tdot_per_year=D * 365.25)))
    out["07_Tsyn_diretto_variante_B"] = (pd.concat(rows), "rotazione", False, "T = ⟨|B_r|⟩ senza radice (variante B, descrittiva), HMI mascherato, SG 7",
                                         r"$T=\langle|B_r|\rangle$ (senza radice, mascherato)", "G")
    sy = pd.read_csv("results/EQ8_HMI/HMI_MAGNETIC_ACTIVITY_BY_CR.csv")
    d = pd.DataFrame(dict(key=sy.cr, hemisphere=sy.hemisphere, year=year_of_cr_bl(sy.cr), T=sy.activity_smoothed_g,
                          Tdot_per_year=sy.activity_rate_g_per_day * 365.25))
    out["07b_Tsyn_integrale"] = (d, "rotazione", False, "T_syn integrale senza radice (passo SOURCES): ⟨|B_r|⟩ HMI 0–40° senza maschera, pixel sotto 50 G posti a zero, lisciato e derivato "
                                 "come nel file HMI_MAGNETIC_ACTIVITY_BY_CR.csv", r"$T_{syn}=\langle|B_r|\rangle$ (integrale)", "G")
    # 8. SHARP daily (T_sharp) with the functions of step B (sharp_daily, tsharp_raw), keeping every family and HARP
    import eq8_hmi_r1_observed as OB
    keep, days = OB.sharp_daily(lambda h: None)
    raw = OB.tsharp_raw(keep, days)
    rows = []
    for h in "NS":
        v = np.sqrt(raw[h].clip(lower=0))
        T, D = _sg_series(v)
        rows.append(pd.DataFrame(dict(key=v.index, hemisphere=h, year=year_of_cr_bl(v.index), T=T, Tdot_per_year=D * 365.25)))
    out["08_SHARP_giornaliero"] = (pd.concat(rows), "rotazione", False, "T = √(somma giornaliera di USFLUX SHARP, media per rotazione / 10²¹ Mx), "
                                   "|lon| ≤ 60°, |lat| ≤ 40°, istante più vicino alle 12 TAI, ≥ 20 giorni validi, SG 7 (funzioni sharp_daily e tsharp_raw "
                                   "del passo B; qui senza l'esclusione delle famiglie R1 e delle HARP C2 usata nei fit)",
                                   r"$T=\sqrt{\langle\sum USFLUX\rangle/10^{21}\,\mathrm{Mx}}$", "adimensionale")
    # 9. sunspot areas
    ar, _ = _t_areas()
    d = pd.DataFrame(dict(key=ar.cr, hemisphere=ar.hemisphere, year=year_of_cr_bl(ar.cr), T=ar["T"], Tdot_per_year=ar.Tdot_per_day * 365.25,
                          cyc=ar.cyc))                  # cycles from the area minima (H6 / C long), not from dates
    out["09_aree"] = (d, "rotazione", False, "T = √(area/100 μHem), aree Greenwich e USAF/NOAA 1874–2016, SG 7 (H6 aree, C lungo, Kodaikanal, B1)",
                      r"$T=\sqrt{\bar A/100\,\mu\mathrm{Hem}}$", "adimensionale")
    # 10. vector B_phi pilot (VECTOR/PILOT), primary threshold, per CR window
    v = pd.read_csv("results/EQ8_HMI/VECTOR/PILOT/VECTOR_BP_BY_CR.csv")
    rows = []
    for h in "NS":
        q = v[v.hemisphere == h].set_index("cr").threshold_0.sort_index()
        q = q.reindex(range(int(q.index.min()), int(q.index.max()) + 1))
        T, D = _sg_series(q)
        rows.append(pd.DataFrame(dict(key=q.index, hemisphere=h, year=year_of_cr_bl(q.index), T=T, Tdot_per_year=D * 365.25)))
    out["10_Bphi_vettoriale_pilota"] = (pd.concat(rows), "rotazione", True, "B_φ dalle mappe vettoriali HMI (pilota VECTOR, soglia 0), per rotazione, "
                                        "lisciato con SG 7 qui per la figura; descrittivo", r"$B_\varphi$ vettoriale (pilota)", "G")
    # 11. SIGNED_CR_FINAL (MWO repository, global signed sqrt SSN per CR, the toroidal proxy of the dynamo fits)
    sg = pd.read_csv(Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/MWO/DATA/SIGNED_CR_FINAL_AND_AUDIT_ALTERNATIVE.csv"), usecols=["cr", "SIGNED_CR_FINAL", "cycle_sign"]).set_index("cr")
    sg = sg.reindex(range(int(sg.index.min()), int(sg.index.max()) + 1))
    csign = sg.cycle_sign.ffill().to_numpy()
    sg = sg.SIGNED_CR_FINAL
    T, D = _sg_series(sg)
    flips = np.concatenate([[0], np.cumsum(np.abs(np.diff(csign)) > 0)])
    cyc = flips - flips[-1] + 25                       # cycles delimited by the changes of the file's cycle sign (cycle_sign)
    d = pd.DataFrame(dict(key=sg.index, hemisphere="G", year=year_of_cr_bl(sg.index), T=T, Tdot_per_year=D * 365.25, cyc=cyc))
    out["11_SIGNED_globale"] = (d, "rotazione", True, "SIGNED_CR_FINAL: √SSN globale firmato per rotazione (repository MWO, sola lettura), proxy toroidale "
                                "dei fit di dinamo D-L, M-AQ, D3; SG 7 qui per la figura; cicli delimitati dai cambi della colonna cycle_sign", r"$b=\pm\sqrt{SSN}$ globale (SIGNED)", "√SSN")
    return out


def fig_T_all_versions():
    base = OUT / "T_versioni"
    eff_m = efficiency_cells()
    eff_m["key"] = eff_m.date.dt.year * 12 + eff_m.date.dt.month
    eff_c = pd.read_csv(EFF_CR)
    eff_c = eff_c[(eff_c.n >= 3) & eff_c.hemisphere.isin(["N", "S"])].rename(columns={"cr": "key"})
    index_rows = []
    for name, (d, unit, signed, desc, form, tunit) in t_versions().items():
        folder = f"T_versioni/{name}"
        d = d.copy()
        if "cyc" not in d or d["cyc"].isna().all():
            d["cyc"] = _cycle_by_year(d.year)
        d.to_csv(DATA / f"T_versioni_{name}.csv", index=False)       # every row, also before the first minimum
        hems = [h for h in ("N", "S", "G") if (d.hemisphere == h).any()]
        lab = name[3:].replace("_", " ")
        # T and Tdot time series
        for col, fn, yl in (("T", "T", f"T ({tunit})"), ("Tdot_per_year", "Tdot", f"Ṫ ({tunit} per anno)")):
            fig, ax = plt.subplots(figsize=(10, 4))
            for h, c in (("N", "#1f77b4"), ("S", "#d62728"), ("G", "k")):
                if h not in hems:
                    continue
                g = d[d.hemisphere == h].set_index("key").sort_index()
                g = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))
                yrs = g.year.interpolate(limit_area="inside")
                ax.plot(yrs, g[col], "-", color=c, lw=1, label={"N": "Nord", "S": "Sud", "G": "globale"}[h])
            if col != "T" or signed:
                ax.axhline(0, color="k", lw=0.6)
            ax.set_ylabel(yl)
            ax.legend(fontsize=8, loc="upper right")
            ax.set_title(f"{lab}: {'T' if col == 'T' else 'Ṫ = dT/dt'}\n{form}", fontsize=10)
            save(fig, f"{folder}/{fn}", desc + (". Ṫ: derivata Savitzky–Golay dello stesso T, riportata per anno." if col != "T" else "."))
        # loops
        fig, ax = plt.subplots(1, len(hems), figsize=(5.5 * len(hems), 4.4), sharey=True, squeeze=False)
        ax = ax[0]
        allc = sorted(int(c) for c in d["cyc"].dropna().unique())
        cmap_c = (lambda c: CYCLE_COLOURS[c]) if set(allc) <= set(CYCLE_COLOURS) else \
            (lambda c: plt.get_cmap("turbo")((allc.index(c) + 0.5) / len(allc)))
        for k, h in enumerate(hems):
            for c, q in d[(d.hemisphere == h) & d["cyc"].notna()].groupby("cyc"):
                q = q.set_index("key").sort_index()
                q = q.reindex(range(int(q.index.min()), int(q.index.max()) + 1))
                x = q["T"].abs() if signed else q["T"]
                y = q.Tdot_per_year * np.sign(q["T"]) if signed else q.Tdot_per_year
                ax[k].plot(x, y, "-", lw=0.8, color=cmap_c(int(c)), label=f"ciclo {int(c)}")
            ax[k].axhline(0, color="k", lw=0.6)
            ax[k].set_xlabel(("|T|" if signed else "T") + f" ({tunit})")
            ax[k].set_title(h, fontsize=9)
            ax[k].legend(fontsize=6, ncol=2)
        ax[0].set_ylabel(("d|T|/dt" if signed else "Ṫ") + f" ({tunit} per anno)")
        fig.suptitle(f"{lab}: anelli T–Ṫ\n{form}", fontsize=10)
        save(fig, f"{folder}/anelli_T_Tdot", desc + ". Ogni ciclo percorre un anello (salita sopra lo zero, discesa sotto); " + ("cicli delimitati dai cambi della colonna cycle_sign." if name.startswith("11") else
                     "cicli dai minimi delle aree (H6, C lungo)." if name.startswith("09") else
                     "colori dei cicli dalle date dei minimi, solo per la figura."))
        # efficiency against T (HMI period)
        e = eff_m if unit == "mese" else eff_c
        if hems == ["G"]:
            e = pd.read_csv(EFF_CR)
            e = e[(e.n >= 3) & (e.hemisphere == "total")].rename(columns={"cr": "key"}).assign(hemisphere="G")
        m = e.merge(d[["key", "hemisphere", "T", "Tdot_per_year"]], on=["key", "hemisphere"]).dropna(subset=["T", "Tdot_per_year", "epsilon_flux_mm"])
        if len(m) >= 10:
            fig = plt.figure(figsize=(5.25 * len(hems) + 0.5, 4.2))
            gs = fig.add_gridspec(1, len(hems) + 1, width_ratios=[1] * len(hems) + [0.05])
            axs = [fig.add_subplot(gs[0, 0])]
            for j in range(1, len(hems)):
                axs.append(fig.add_subplot(gs[0, j], sharey=axs[0]))
            cax = fig.add_subplot(gs[0, len(hems)])
            z = np.abs(m.Tdot_per_year)
            vmax = np.nanpercentile(z, 95)
            for k, h in enumerate(hems):
                g = m[m.hemisphere == h]
                sc = axs[k].scatter(np.abs(g["T"]), g.epsilon_flux_mm, c=np.abs(g.Tdot_per_year), s=12, cmap="viridis", vmin=0, vmax=vmax)
                axs[k].axhline(0, color="k", lw=0.6)
                axs[k].set_xlabel(f"|T| ({tunit})")
                axs[k].set_title(f"{h}: {len(g)} celle per {unit}", fontsize=9)
            lo, hi = np.nanpercentile(m.epsilon_flux_mm, 1), np.nanpercentile(m.epsilon_flux_mm, 99)
            axs[0].set_ylim(lo, hi)
            axs[0].set_ylabel("ε_BL (Mm), eq. 13")
            fig.colorbar(sc, cax=cax, label=f"|Ṫ| ({tunit} per anno)")
            fig.suptitle(f"{lab}: efficienza BL (eq. 13) contro T, colore |Ṫ|", fontsize=10)
            save(fig, f"{folder}/efficienza_contro_T", desc + f". Efficienza HMI per {unit} ed emisfero (≥ 3 regioni; "
                 f"{'EFFICIENCIES_BY_MONTH' if unit == 'mese' else 'EFFICIENCIES_BY_CR'}.csv), solo dove esistono sia ε sia T "
                 f"({len(m)} celle con ε, T e Ṫ finiti). Asse al 1°–99° percentile, colore saturato al 95° percentile. Descrittivo.")
        index_rows.append(dict(versione=name, unita=unit, descrizione=desc))
    pd.DataFrame(index_rows).to_csv(DATA / "T_versioni_indice.csv", index=False)


def fig10_bic():
    """BIC of M0, M1 (Eq. 1) and M2 (Eq. 2) for every version of T, and BIC of M2 against tau (results/EQ8_BIC, post hoc)."""
    f = Path("results/EQ8_BIC/BIC_TAU_BY_T_VERSION.csv")
    if not f.exists():
        return
    r = pd.read_csv(f).dropna(subset=["bic_M0"])
    c = pd.read_csv("results/EQ8_BIC/BIC_TAU_CURVES.csv")
    for lvl in ("R1", "C2"):
        q = r[r.level == lvl].reset_index(drop=True)
        fig, ax = plt.subplots(figsize=(10, 0.45 * len(q) + 1.6))
        y = np.arange(len(q))[::-1]
        ax.barh(y + 0.2, q.dBIC_M1_M0, height=0.38, color="#1f77b4", label="BIC(M1) − BIC(M0): forma 1 contro nessun quenching")
        ax.barh(y - 0.2, q.dBIC_M2_M1, height=0.38, color="#d62728", label="BIC(M2, τ migliore) − BIC(M1): forma 2 contro forma 1")
        ax.axvline(0, color="k", lw=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([v[3:].replace("_", " ") if v[2] == "_" else v[4:].replace("_", " ") for v in q.version], fontsize=8)
        ax.set_xlabel("ΔBIC  (> 0: il modello più semplice è preferito)")
        ax.set_title(f"BIC delle due forme dell'eq. (8) per ogni versione di T — livello {lvl}", fontsize=10)
        ax.legend(fontsize=7, loc="lower right")
        save(fig, f"fig10_BIC_modelli_{lvl}", "Stessa risposta (efficienza BL HMI, eq. 13; R1: regioni pesate in flusso, C2: celle CR × emisfero), stessa "
             "composizione e stesso codice di fit per tutte le versioni di T (runner congelato); il campione cambia fra le versioni (solo righe con T e Ṫ). "
             "BIC nominale del passo B: n = rotazioni distinte, k = 8 (M0), 9 (M1, parametro a), 10 (M2, a e τ). Per ogni T il BIC minimo è "
             "quello di M0 (nessun quenching), poi la forma 1, poi la forma 2; ΔBIC vicino a ln n indica che il parametro aggiunto non migliora "
             "l'adattamento. La versione 03 riproduce i BIC pubblicati del passo B. Post hoc, descrittivo.")
        fig, ax = plt.subplots(figsize=(10, 5))
        cm = plt.get_cmap("tab20")
        for i, (v, g) in enumerate(c[c.level == lvl].groupby("version", sort=True)):
            ax.plot(np.asarray(g.tau_days), np.asarray(g.bic_M2) - np.asarray(g.bic_M0), "-o", ms=2.5, lw=1.1,
                    color=cm(i % 20), label=v)
        ax.axhline(0, color="k", lw=0.8, label="BIC(M0)")
        ax.set_xlabel("τ (giorni)")
        ax.set_ylabel("BIC(M2, τ) − BIC(M0)")
        ax.set_title(f"BIC della forma 2 in funzione di τ, per ogni versione di T — livello {lvl}", fontsize=10)
        ax.legend(fontsize=6, ncol=3, loc="upper left")
        save(fig, f"fig10_BIC_tau_{lvl}", "Per ogni T e ogni τ della griglia (0–3000 giorni) si stima a e si calcola il BIC della forma 2 (k = 10); la curva è "
             "la differenza dal BIC di M0 (k = 8). Primo confronto: tutte le curve stanno sopra lo zero, cioè M0 ha il BIC minimo per ogni T. "
             "Secondo confronto, dentro M2: il τ di BIC minimo è 0 giorni, bordo della griglia; dove il profilo è piatto (13 versioni in R1, 1 in C2) "
             "0 giorni è uno dei minimi a pari merito. I τ con "
             "BIC entro 2 punti dal minimo di M2 coprono l'intera griglia, tranne SIGNED in C2 (0–300 giorni). Il campione cambia fra le "
             "versioni. τ non è identificato dal BIC. Post hoc, descrittivo (results/EQ8_BIC/).")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    for f in (fig1, fig1_more, fig1_recalc, fig2, fig2_Br, fig2_non_ssn, fig3, fig3_Br_monthly, fig3_non_ssn, fig4, fig5, fig6, fig7,
              fig7_test5_hmi, fig8, fig9_quadrature, fig_T_all_versions, fig10_bic):
        f()
        print("ok", f.__name__)


if __name__ == "__main__":
    main()
