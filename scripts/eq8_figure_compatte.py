#!/usr/bin/env python3
"""Compact small-multiple figures for the two Eq. (8) PDFs (Gianluca, 23 Dec 2026: «tutte le efficienze e tutti i T ottenuti da
tutte le formule usate, e anche Tdot»). Descriptive: they re-plot data already saved by scripts/eq8_figures_nota.py
(figures/EQ8_NOTA/data/*.csv); no new computation.

Outputs: figures/EQ8_NOTA/compatte/{K1_tutti_T,K2_tutti_Tdot,K3_tutte_efficienze}.png
Run from the BL repository root: .venv/bin/python scripts/eq8_figure_compatte.py
"""
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DATA = Path("figures/EQ8_NOTA/data")
OUT = Path("figures/EQ8_NOTA/compatte")
COL = {"N": "#1f77b4", "S": "#d62728", "G": "#333333", "total": "#333333"}
CR_JD0, CR_P = 2398167.329, 27.2753
VERS = [  # code, short title, unit of T
    ("01_SSN_mensile", "01 ±√SSN mensile, segno prima di SG7 (eq. 5, 15)", "√SSN"),
    ("01b_SSN_mensile_segno_dopo_SG", "01b ±√SSN mensile, segno dopo SG7", "√SSN"),
    ("01c_SSN_ampiezza_alle_rotazioni", "01c |T| e Ṫ SG7 mensili interpolati ai centri CR", "√SSN"),
    ("02_SSN_per_rotazione", "02 √(SSN/10) per rotazione, SG7", "√(SSN/10)"),
    ("03_Br_HMI_mascherato", "03 √⟨|B_r|⟩ HMI mascherato (primario)", "√G"),
    ("04_Br_HMI_senza_maschera", "04 √⟨|B_r|⟩ HMI senza maschera", "√G"),
    ("04b_Br_HMI_T_meno_Tmin", "04b come 04, T − T_min", "√G"),
    ("05_Br_MDI_HMI", "05 √⟨|B_r|⟩ MDI+HMI (campo MDI/1,367 prima della radice)", "√G"),
    ("06_Br_MDI_HMI_soglia", "06 MDI+HMI con soglie 50/68 G", "√G"),
    ("07_Tsyn_diretto_variante_B", "07 ⟨|B_r|⟩ senza radice (variante B)", "G"),
    ("07b_Tsyn_integrale", "07b T_syn = ⟨|B_r|⟩ HMI 0–40°, senza maschera, senza radice", "G"),
    ("08_SHARP_giornaliero", "08 √(Σ USFLUX SHARP / 10²¹ Mx), media per rotazione", "adim."),
    ("09_aree", "09 √(area / 100 μHem), 1874–2016", "adim."),
    ("10_Bphi_vettoriale_pilota", "10 ⟨B_φ⟩ dalle mappe vettoriali HMI (pilota)", "G"),
    ("11_SIGNED_globale", "11 SIGNED: s·√SSN globale per rotazione (SG7 per la figura)", "√SSN"),
]


def year_of_cr(cr):
    jd = CR_JD0 + CR_P * (np.asarray(cr, float) - 0.5)
    return 2000.0 + (jd - 2451545.0) / 365.25


def series(code):
    d = pd.read_csv(DATA / f"T_versioni_{code}.csv")
    return d


def global_series():
    """Global (N + S) T used only for the quadrature with the polar field: S1 (monthly SSN, channel tot) and H7 (masked
    HMI B_r, T_tot = SG7(sqrt(T_syn,N + T_syn,S)), activity() of the frozen H1/H7 script)."""
    import sys
    sys.path.insert(0, "scripts")
    s1 = pd.read_csv("results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv")
    s1 = s1[(s1.channel == "tot") & (s1.definitive == 1)]
    a = pd.DataFrame(dict(hemisphere="G", year=s1.year, T=s1.T_SG7, Tdot_per_year=s1.Tdot_SG7_per_year))
    import eq8_h1_h7_reversal_quadrature as Q
    tot = Q.activity("unmasked")["tot"]
    b = pd.DataFrame(dict(hemisphere="G", year=year_of_cr(tot.index.to_numpy()), T=tot["T"].to_numpy(),
                          Tdot_per_year=tot.rate_signed.to_numpy() * 365.25))
    return [(a, "S1 globale ±√SSN mensile (quadratura, § 6 della nota)", "√SSN"),
            (b, "H7 globale √(T_syn,N + T_syn,S) HMI senza maschera (quadratura)", "√G")]


def panels():
    return [(series(c), t, u) for c, t, u in VERS] + global_series()


def small_multiples(col, name, ylab_fmt, title, caption, xmin=None, size=(11, 16.5)):
    P = panels()
    fig, axes = plt.subplots(6, 3, figsize=size)
    for ax in axes.ravel()[len(P):]:
        ax.axis("off")
    for ax, (d, short, unit) in zip(axes.ravel(), P):
        code = short
        for h in d.hemisphere.unique():
            g = d[d.hemisphere == h].sort_values("year")
            ax.plot(g.year, g[col], "-", lw=0.8, color=COL.get(h, "#333"), label={"N": "Nord", "S": "Sud"}.get(h, "globale"))
        ax.axhline(0, color="k", lw=0.5)
        ax.set_title("\n".join(textwrap.wrap(short, 46)), fontsize=8.4)
        yl = ylab_fmt.format(unit=unit)
        if unit == "adim." and col != "T":
            yl = "Ṫ (anno⁻¹)"
        ax.set_ylabel(yl, fontsize=8)
        ax.tick_params(labelsize=7.5)
        ax.legend(fontsize=7, loc="upper left", frameon=False)
    fig.suptitle(title, fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.98))
    fig.text(0.01, 0.005, caption, fontsize=7, color="#444", ha="left", va="bottom", wrap=True)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=125)
    plt.close(fig)


def running(df, key, y, win, grid):
    """Rolling median on a regular grid of `key` (months or CR), shown only where the original cell exists: the line breaks
    at every missing cell (Codex)."""
    g = df.groupby(key)[y].mean().reindex(grid)
    r = g.rolling(win, center=True, min_periods=max(3, win // 3)).median()
    return r.where(g.notna())


def efficiencies():
    fig, axes = plt.subplots(3, 3, figsize=(11, 10.5))
    ax = axes.ravel()
    e = pd.read_csv(DATA / "fig1_efficienze.csv")
    t = pd.to_datetime(e.month)
    e["mi"] = t.dt.year * 12 + t.dt.month - 1
    e["year"] = t.dt.year + (t.dt.month - 0.5) / 12
    e = e[e.n >= 3]
    mgrid = np.arange(e.mi.min(), e.mi.max() + 1)
    monthly = [("epsilon_flux_mm", "eq. (13)/(24): ΣΦd cosλ sinα H / ΣΦ  (Mm)"),
               ("epsilon_area_mm", "eq. (14): ΣA d cosλ sinα H / ΣA  (Mm)"),
               ("epsilon_minimal", "eq. (12) normalizzata: ΣA cosλ sinα H / ΣA  (adim.)"),
               ("signed_tilt_source_per_flux_mm", "senza cos λ, con H: ΣΦ d sinα H / ΣΦ  (Mm)")]
    for k, (c, t) in enumerate(monthly):
        for h in ("N", "S", "total"):
            g = e[e.hemisphere == h]
            if h != "total":
                ax[k].plot(g.year, g[c], ".", ms=1.8, color=COL[h], alpha=0.35)
            r = running(g, "mi", c, 12, mgrid)
            ax[k].plot((mgrid + 0.5) / 12, r.values, "-", lw=1.1 if h != "total" else 0.9, color=COL[h],
                       label={"N": "Nord", "S": "Sud", "total": "totale N + S (eq. 10)"}[h])
        ax[k].set_title(t + "\nmensile, mesi con ≥ 3 regioni", fontsize=8.2)
    c2 = pd.read_csv(DATA / "fig1g_C2.csv")
    for h in ("N", "S"):
        g = c2[c2.hemisphere == h]
        ax[4].plot(g.year, g.response_eps13_mm, ".", ms=1.6, color=COL[h], alpha=0.35)
        cgrid = np.arange(c2.cr.min(), c2.cr.max() + 1)
        r = running(g, "cr", "response_eps13_mm", 13, cgrid)
        ax[4].plot(year_of_cr(cgrid), r.values, "-", lw=1.1, color=COL[h], label={"N": "Nord", "S": "Sud"}[h])
    ax[4].set_title("eq. (13) per rotazione × emisfero (C2 dei fit; solo N e S)  (Mm)", fontsize=8.2)
    for k, (f, cols, t) in zip((5, 6), (("fig1h_efficienza_ARISE.csv", ("e_ours", "e_A_map", "e_A_bmr"),
                                         "ARISE v4 (HMI) per regione: e = σ_c 8πR²R_ref D/(3Φ)·10⁻⁸ (cm → Mm)"),
                                        ("fig1i_efficienza_Yeates.csv", ("e_ours", "e_Y_map", "e_Y_bmr"),
                                         "Yeates 2020 (HMI) per regione, stessa formula (cm → Mm)"))):
        d = pd.read_csv(DATA / f)
        d["year"] = year_of_cr(d.cr)
        for c, st, lab in zip(cols, ("k", "#ff7f0e", "#2ca02c"), ("nostra eq. (13)", "catalogo, mappa", "catalogo, bipolo")):
            med = d.groupby("cr")[c].median()
            present = med.index
            med = med.reindex(range(int(d.cr.min()), int(d.cr.max()) + 1)).rolling(13, center=True, min_periods=5).median()
            med = med.where(med.index.isin(present))
            ax[k].plot(year_of_cr(med.index), med.values, "-", lw=1.1, color=st, label=lab)
        ax[k].set_title(t, fontsize=8.2)
    j = pd.read_csv(DATA / "fig1j_ARISE_MDI_HMI.csv")
    for h in ("N", "S"):
        g = j[j.hemisphere == h].sort_values("cr")
        for c, ls in (("eps_map", "-"), ("eps_bmr", "--")):
            sm = g.set_index("cr")[c].reindex(range(int(j.cr.min()), int(j.cr.max()) + 1)).rolling(13, center=True, min_periods=5).median()
            sm = sm.where(sm.index.isin(g.cr))
            ax[7].plot(year_of_cr(sm.index), sm.values, ls, lw=1.0, color=COL[h],
                       label=f"{'Nord' if h == 'N' else 'Sud'}, {'mappa' if c == 'eps_map' else 'bipolo'}")
    ax[7].set_title("ARISE MDI+HMI: media per cella pesata in flusso Σ Φ e / Σ Φ  (Mm)\ncicli 23–25, MDI → HMI alla CR 2097", fontsize=8.2)
    lo, hi = np.nanpercentile(j.eps_map, 1), np.nanpercentile(j.eps_map, 99)
    ax[7].set_ylim(lo, hi)
    k5all = pd.read_csv(DATA / "fig1k_T5_eta.csv")
    k5 = k5all[k5all.quantity == "D*"]
    for h in ("N", "S"):
        g = k5[k5.hemisphere == h].sort_values("CR")
        ax[8].plot(year_of_cr(g.CR), g.eta, ".", ms=1.6, color=COL[h], alpha=0.4)
        sm = g.set_index("CR").eta.reindex(range(int(k5.CR.min()), int(k5.CR.max()) + 1)).rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(g.CR))
        ax[8].plot(year_of_cr(sm.index), sm.values, "-", lw=1.1, color=COL[h], label={"N": "Nord", "S": "Sud"}[h])
    for q, ls in zip(("λ_R = 8°", "λ_R = 12°", "λ_R = 15°"), (":", "-.", "--")):
        g = k5all[k5all.quantity == q]
        tot = g.groupby("CR").apply(lambda x: (x.eta * x.phi).sum() / x.phi.sum())
        sm = tot.reindex(range(int(k5.CR.min()), int(k5.CR.max()) + 1)).rolling(13, center=True, min_periods=5).median()
        sm = sm.where(sm.index.isin(tot.index))
        ax[8].plot(year_of_cr(sm.index), sm.values, ls, lw=0.9, color="k", label=f"N + S, peso {q}")
    ax[8].set_title("test 5 (P2): η = Σ D*_i / Σ Φ_i, D* = s_c D_ax  (G/Mx)\ne varianti con peso exp(−λ²/2λ_R²)", fontsize=8.2)
    for a in ax:
        a.set_title("\n".join(textwrap.fill(line, 50) for line in a.get_title().split("\n")), fontsize=8.2)
        a.axhline(0, color="k", lw=0.5)
        a.tick_params(labelsize=7.5)
        a.legend(fontsize=6.5, loc="lower left", frameon=False)
    fig.suptitle("Tutte le efficienze BL calcolate (formule della nota e cataloghi indipendenti)", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    fig.text(0.01, 0.005, "Punti: celle (pannelli 1–5, 8 e 9); linee: mediana mobile su 12 mesi o su 13 rotazioni, interrotta dove manca la cella. Fonti: passo SOURCES "
             "(EFFICIENCIES_BY_MONTH), celle C2 del runner, E1 (ARISE, Yeates), H6-SSN (ARISE MDI+HMI), P2 (T5). Figure singole e "
             "didascalie complete: fig. 1 e appendice B del resoconto completo.", fontsize=7, color="#444", ha="left", va="bottom",
             wrap=True)
    fig.savefig(OUT / "K3_tutte_efficienze.png", dpi=125)
    plt.close(fig)


def loops(name, size=(11, 16.5)):
    """T-Tdot loops of every version (the lever on tau, section 6.2 of the report)."""
    P = panels()
    fig, axes = plt.subplots(6, 3, figsize=size)
    for ax in axes.ravel()[len(P):]:
        ax.axis("off")
    for ax, (d, short, unit) in zip(axes.ravel(), P):
        for h in d.hemisphere.unique():
            g = d[d.hemisphere == h].sort_values("year")
            ax.plot(g["T"], g.Tdot_per_year, "-", lw=0.6, color=COL.get(h, "#333"), alpha=0.85,
                    label={"N": "Nord", "S": "Sud"}.get(h, "globale"))
        ax.axhline(0, color="k", lw=0.5)
        ax.set_title("\n".join(textwrap.wrap(short, 46)), fontsize=8.4)
        ax.set_xlabel(f"T ({unit})", fontsize=8)
        ax.set_ylabel("Ṫ (anno⁻¹)" if unit == "adim." else f"Ṫ ({unit}/anno)", fontsize=8)
        ax.tick_params(labelsize=7.5)
        ax.legend(fontsize=7, loc="upper left", frameon=False)
    fig.suptitle("Anelli T–Ṫ di tutte le versioni di T: le deviazioni dall'ellisse sono la leva su τ (eq. 2, 8)", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.98))
    fig.text(0.01, 0.005, "Su un ciclo sinusoidale l'anello è un'ellisse e la forma 2 equivale a una forma 1 per τω ≤ 1 (§ 6.2); "
             "l'informazione su τ sta nelle deviazioni dall'ellisse, dentro e fra i cicli.", fontsize=7, color="#444",
             ha="left", va="bottom", wrap=True)
    fig.savefig(OUT / f"{name}.png", dpi=125)
    plt.close(fig)


def global_singles():
    """Single T and Tdot figures of the two global series of the quadrature (S1, H7), next to the 15 versions."""
    for d, title, unit, code in [(g[0], g[1], g[2], c) for g, c in zip(global_series(), ("12_S1_globale_quadratura",
                                                                                       "13_H7_globale_quadratura"))]:
        out = Path("figures/EQ8_NOTA/T_versioni") / code
        out.mkdir(parents=True, exist_ok=True)
        for col, lab, fn in (("T", f"T ({unit})", "T"), ("Tdot_per_year", f"Ṫ ({unit} per anno)", "Tdot")):
            fig, ax = plt.subplots(figsize=(10, 4.2))
            g = d.sort_values("year")
            ax.plot(g.year, g[col], "-", lw=1.1, color="#333333", label="globale (N + S)")
            ax.axhline(0, color="k", lw=0.6)
            ax.grid(alpha=0.3)
            ax.set_ylabel(lab)
            ax.set_title(("T" if fn == "T" else "Ṫ = dT/dt") + ": " + title, fontsize=10)
            ax.legend(fontsize=8)
            fig.tight_layout()
            fig.savefig(out / f"{fn}.png", dpi=120)
            plt.close(fig)


def main():
    small_multiples("T", "K1_tutti_T", "T ({unit})", "Tutte le 15 versioni del proxy toroidale T usate nei fit dell'eq. (8)",
                    "Ogni pannello: T dopo la lisciatura Savitzky–Golay dichiarata (eq. 15 per la SSN), Nord e Sud (globale per "
                    "SIGNED e per i due T globali della quadratura). 01c: ampiezza e derivata SG mensili interpolate separatamente ai centri "
                    "delle rotazioni. SIGNED: i fit di dinamo usano la serie osservata; qui la versione SG7. Lisciature alternative già "
                    "eseguite: SG 3–15 rotazioni (fig. 8), SG 13/25/49 mesi e 55 rotazioni (S5). Definizioni: appendice D.")
    small_multiples("Tdot_per_year", "K2_tutti_Tdot", "Ṫ ({unit} / anno)",
                    "Il tasso Ṫ di ciascuna versione di T (eq. 16): derivata Savitzky–Golay dello stesso T",
                    "Ogni pannello: Ṫ per anno, ottenuto dal polinomio Savitzky–Golay adattato allo stesso T del pannello "
                    "corrispondente della figura dei T; χ = τṪ (eq. 17) è lo stesso andamento moltiplicato per τ.")
    efficiencies()
    loops("K4_anelli_T_Tdot")
    global_singles()
    print(sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
