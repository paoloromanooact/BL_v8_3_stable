#!/usr/bin/env python3
"""Figures of EVERY quantity written as a formula in the 5-page April note (docs/sharp_bl_diagnostics.pdf), computed from
the data (Gianluca, 23 Dec 2026: «devi mettere tutte le grandezze che sono espresse in formule nella nota»).

Descriptive only: no fit decides anything, no frozen verdict changes. Inputs are existing products of the programme:
  results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv   eq. 9-14, 21 and 24 per month and hemisphere (SOURCES step)
  results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv  eq. 3 and 21 per region
  results/EQ8_HMI/SOURCES/POLAR_YIELD_BY_CR.csv       eq. 23 with sum(Phi), HMI
  results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv            eq. 15-17 (T, Tdot, chi = tau Tdot), phases (eq. 20)
  results/EQ8_SSN/S3_YIELD/YIELD2_CELLS.csv           eq. 23 with the SSN integral
Outputs: figures/EQ8_NOTA/grandezze/G*.png and the plotted values in figures/EQ8_NOTA/grandezze/data/*.csv.
Eq. 18-19 regressions here are in-sample OLS fits on the monthly cells, for illustration; the out-of-block tests of the
programme (B, C1, S2) are the ones that decide.

Run from the BL repository root: .venv/bin/python scripts/eq8_grandezze_nota.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SRC = Path("results/EQ8_HMI/SOURCES")
EFF, HARP, YIELD = SRC / "EFFICIENCIES_BY_MONTH.csv", SRC / "SOURCE_AND_JOY_BY_HARP.csv", SRC / "POLAR_YIELD_BY_CR.csv"
S1 = Path("results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv")
S3 = Path("results/EQ8_SSN/S3_YIELD/YIELD2_CELLS.csv")
OUT = Path("figures/EQ8_NOTA/grandezze")
DATA = OUT / "data"
COL = {"N": "#1f77b4", "S": "#d62728", "total": "#333333"}
LAB = {"N": "Nord", "S": "Sud", "total": "totale (N + S)"}
CR_JD0, CR_P = 2398167.329, 27.2753                      # MWO convention, centre of CR k: JD0 + P (k - 0.5)


def save(fig, name, caption, frames):
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.text(0.01, -0.01, caption, fontsize=7, color="#444444", ha="left", va="top", wrap=True)
    fig.savefig(OUT / f"{name}.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    for suffix, df in frames.items():
        df.to_csv(DATA / f"{name}{suffix}.csv", index=False)


def year_of_cr(cr):
    jd = CR_JD0 + CR_P * (np.asarray(cr, float) - 0.5)
    return 2000.0 + (jd - 2451545.0) / 365.25


def eff():
    e = pd.read_csv(EFF)
    e["date"] = pd.to_datetime(e.month)
    return e


def running(e, col, h, months=12):
    g = e[e.hemisphere == h].set_index("date")[col].sort_index()
    g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="MS"))
    return g.rolling(months, center=True, min_periods=months // 2).mean()


def source_figure(e, col, name, title, formula, unit, scale, caption):
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.4), sharex=True)
    for h in ("N", "S", "total"):
        g = e[e.hemisphere == h]
        a.plot(g.date, g[col] / scale, ".", ms=3, color=COL[h], alpha=0.45)
        r = running(e, col, h) / scale
        a.plot(r.index, r.values, "-", lw=1.5, color=COL[h], label=LAB[h])
        c = g.sort_values("date")[col].cumsum() / scale
        b.plot(g.sort_values("date").date, c, "-", lw=1.5, color=COL[h], label=LAB[h])
    a.axhline(0, color="k", lw=0.6)
    b.axhline(0, color="k", lw=0.6)
    a.set_ylabel(f"{unit}")
    b.set_ylabel(f"somma cumulata ({unit})")
    a.set_title(f"{title}\n{formula}", fontsize=10)
    a.legend(fontsize=7, ncol=3)
    b.set_xlabel("anno")
    save(fig, name, caption, {"": e[["month", "hemisphere", "n", "cycle", col]]})


def g01_g04(e):
    source_figure(e, "source_flux_mx_cm", "G01_sorgente_flusso_eq9_eq10",
                  "Sorgente BL in flusso per mese, Nord, Sud e totale (eq. 9 e 10 della nota)",
                  r"$S_{BL}(t_k)=\sum_{i\in\Delta t_k}\Phi_i\,d_i\,\cos\lambda_i\,\sin\alpha_i\,H_i,\quad "
                  r"S^{tot}_{BL}=S^{(N)}_{BL}+S^{(S)}_{BL}$", r"$10^{30}$ Mx cm", 1e30,
                  "Regioni SHARP HMI bipolari (filtro di bipolarità), tilt nella convenzione di Joy firmata, H = +1 Hale, −1 anti-Hale. "
                  "Sopra: punti = mesi (tutti i mesi con almeno una regione), linee = media mobile su 12 mesi. Sotto: somma cumulata "
                  "(la sorgente integrata del § 10.6 della nota). Fonte: EFFICIENCIES_BY_MONTH.csv (passo SOURCES).")
    source_figure(e, "source_area_cm3", "G02_sorgente_area_eq11",
                  "Sorgente BL in area per mese (eq. 11 della nota)",
                  r"$S^{(A)}_{BL}(t_k)=\sum_{i}A_i\,d_i\,\cos\lambda_i\,\sin\alpha_i\,H_i$", r"$10^{27}$ cm$^3$", 1e27,
                  "A_i = area magnetica (pixel delle due polarità), d_i separazione delle polarità. Linee e punti come in G01.")
    source_figure(e, "source_min_cm2", "G03_sorgente_minima_eq12",
                  "Sorgente BL minima per mese (eq. 12 della nota)",
                  r"$S^{min}_{BL}(t_k)=\sum_{i}A_i\,\cos\lambda_i\,\sin\alpha_i\,H_i$", r"$10^{18}$ cm$^2$", 1e18,
                  "Proxy minimo senza separazione delle polarità. Linee e punti come in G01.")
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.0), sharex=True)
    for h in ("N", "S", "total"):
        g = e[e.hemisphere == h].sort_values("date")
        a.plot(g.date, g.flux_mx / 1e22, "-", lw=1, color=COL[h], label=LAB[h])
        b.plot(g.date, g.area_cm2 / 1e19, "-", lw=1, color=COL[h], label=LAB[h])
    a.set_ylabel(r"$\sum_i\Phi_i$ ($10^{22}$ Mx)")
    b.set_ylabel(r"$\sum_i A_i$ ($10^{19}$ cm$^2$)")
    a.set_title("Denominatori delle efficienze: flusso emerso (eq. 13, 24) e area emersa (eq. 14) per mese\n"
                r"$\epsilon_{BL}=S_{BL}/\sum_i\Phi_i,\qquad \epsilon^{(A)}_{BL}=S^{(A)}_{BL}/\sum_i A_i$", fontsize=10)
    a.legend(fontsize=7, ncol=3)
    b.set_xlabel("anno")
    save(fig, "G04_denominatori_eq13_eq14", "Somma del flusso non firmato e dell'area delle regioni bipolari di ogni mese, "
         "per emisfero e totale. Fonte: EFFICIENCIES_BY_MONTH.csv.", {"": e[["month", "hemisphere", "n", "flux_mx", "area_cm2"]]})


def g05_g06():
    h = pd.read_csv(HARP)
    h["date"] = pd.to_datetime(h.T_REC.str[:10], format="%Y.%m.%d")
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.4), gridspec_kw=dict(height_ratios=[2, 1.2]))
    for hh in ("N", "S"):
        g = h[h.hemisphere == hh]
        a.plot(g.date, g.source_flux_mx_cm / 1e30, ".", ms=2.5, color=COL[hh], alpha=0.5, label=LAB[hh])
        m = g.groupby(g.date.dt.to_period("Q")).source_flux_mx_cm.median()
        a.plot(m.index.to_timestamp() + pd.Timedelta(days=45), m.values / 1e30, "-", lw=1.6, color=COL[hh])
    a.set_yscale("symlog", linthresh=1)
    a.axhline(0, color="k", lw=0.6)
    a.set_ylabel(r"$\delta D_i$ ($10^{30}$ Mx cm, scala symlog)")
    a.set_xlabel("anno")
    a.set_title("Contributo dipolare per regione (eq. 3 della nota), con il segno Hale/anti-Hale\n"
                r"$\delta D_i\propto\Phi_i\,d_i\,\cos\lambda_i\,\sin\alpha_i\;(\times H_i)$", fontsize=10)
    a.legend(fontsize=7)
    v = h.source_flux_mx_cm / 1e30
    b.hist(np.sign(v) * np.log10(1 + np.abs(v)), bins=80, color="#777777")
    b.set_xlabel(r"sign$(\delta D_i)\,\log_{10}(1+|\delta D_i|/10^{30}$ Mx cm$)$")
    b.set_ylabel("regioni")
    pos = float((h.source_flux_mx_cm > 0).mean())
    save(fig, "G05_contributo_dipolare_regioni_eq3", f"{len(h)} regioni SHARP bipolari del passo SOURCES (SOURCE_AND_JOY_BY_HARP.csv; "
         "il campione R1 dei fit ne usa 1938). Sopra: "
         f"ogni punto una regione; linee = mediana per trimestre. Sotto: distribuzione; il {100 * pos:.1f}% delle regioni ha "
         "contributo positivo (sin α_i · H_i > 0: comprende anche le regioni anti-Hale con tilt anti-Joy). Unità: Mx cm; la risposta per regione dei fit (e_i = d_i cos λ_i sin α_i H_i, in Mm, 1938 regioni R1) è questa grandezza divisa per Φ_i. È il numeratore per regione delle eq. 9 e 13.",
         {"": h[["HARPNUM", "T_REC", "hemisphere", "cycle", "phi_mx", "d_cm", "lat_mean_deg", "tilt_deg", "hale_sign",
                 "source_flux_mx_cm"]]})
    h["lit"] = h.signed_tilt_source_mx_cm * h.hale_sign                 # Phi d sin(alpha) without H (H = +-1)
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(9.5, 8.4), sharex=True)
    for hh in ("N", "S"):
        g = h[h.hemisphere == hh]
        a.plot(g.date, g.joy_residual_deg, ".", ms=2.5, color=COL[hh], alpha=0.4, label=LAB[hh])
        m = g.groupby(g.date.dt.to_period("Q")).apply(lambda x: np.average(x.joy_residual_deg, weights=x.phi_mx))
        a.plot(m.index.to_timestamp() + pd.Timedelta(days=45), m.values, "-", lw=1.6, color=COL[hh])
        for ax_, col in ((b, "lit"), (c, "signed_tilt_source_mx_cm")):
            ax_.plot(g.date, g[col] / 1e30, ".", ms=2.5, color=COL[hh], alpha=0.4)
            m2 = g.groupby(g.date.dt.to_period("Q"))[col].median()
            ax_.plot(m2.index.to_timestamp() + pd.Timedelta(days=45), m2.values / 1e30, "-", lw=1.6, color=COL[hh],
                     label=LAB[hh])
    for ax_ in (a, b, c):
        ax_.axhline(0, color="k", lw=0.6)
    for ax_ in (b, c):
        ax_.set_yscale("symlog", linthresh=1)
    a.set_ylabel(r"$\Delta\alpha_i$ (gradi)")
    b.set_ylabel(r"$\Phi_i d_i \sin\alpha_i$ ($10^{30}$ Mx cm)")
    c.set_ylabel(r"$\Phi_i d_i \sin\alpha_i\,H_i$ ($10^{30}$ Mx cm)")
    a.set_title("Residui di Joy per regione (eq. 21 della nota) e grandezza firmata del test 3 (§ 7.3)\n"
                r"$\Delta\alpha_i=\alpha_i-\alpha_{Joy}(\lambda_i)$;   $\Phi_i\,d_i\,\sin\alpha_i$ (letterale) e con $H_i$", fontsize=10)
    a.legend(fontsize=7)
    c.legend(fontsize=7)
    c.set_xlabel("anno")
    save(fig, "G06_residui_Joy_eq21", "α_i: tilt osservato convertito nella convenzione di Joy firmata (colonna alpha_joy_deg); "
         "α_Joy(λ_i): pendenza di Joy stimata fuori blocco per ciclo ed emisfero moltiplicata per sin|λ_i| (passo SOURCES). "
         "H_i = +1 Hale, −1 anti-Hale. Ogni punto una regione; linee: media pesata per flusso per trimestre (sopra) e mediana "
         "per trimestre (sotto). Il test 3 (correlazione con T contro χ) è nel § 7 del resoconto.",
         {"": h[["HARPNUM", "T_REC", "hemisphere", "cycle", "phi_mx", "lat_mean_deg", "tilt_deg", "alpha_joy_deg",
                 "hale_sign", "joy_residual_deg", "lit", "signed_tilt_source_mx_cm"]]})


def s1():
    s = pd.read_csv(S1)
    s = s[s.channel.isin(["N", "S"]) & (s.definitive == 1)].copy()
    s["date"] = pd.to_datetime(s.month)
    return s


def g07(s):
    fig, ax = plt.subplots(3, 1, figsize=(9.5, 8.0), sharex=True)
    for h in ("N", "S"):
        g = s[s.channel == h]
        ax[0].plot(g.date, g.T_raw, ".", ms=2, color=COL[h], alpha=0.35)
        ax[0].plot(g.date, g.T_SG7, "-", lw=1.4, color=COL[h], label=LAB[h])
        ax[1].plot(g.date, g.Tdot_SG7_per_year, "-", lw=1.2, color=COL[h], label=LAB[h])
        for t, ls in (("0.5yr", ":"), ("1yr", "-"), ("2yr", "--")):
            ax[2].plot(g.date, g[f"chi_tau_{t}"], ls, lw=1.0, color=COL[h],
                       label=f"{LAB[h]}, τ = {t.replace('yr', ' anni').replace('0.5', '0,5')}")
    for a in ax:
        a.axhline(0, color="k", lw=0.6)
        a.legend(fontsize=7, ncol=3)
    ax[0].set_ylabel(r"$T=s\sqrt{SSN}$")
    ax[1].set_ylabel(r"$\dot T$ ($\sqrt{SSN}$ per anno)")
    ax[2].set_ylabel(r"$\chi=\tau\dot T$ ($\sqrt{SSN}$)")
    ax[0].set_title("Proxy toroidale della nota (eq. 15), suo tasso (eq. 16) e parametro di controllo (eq. 17), SSN mensile emisferica\n"
                    r"$T(t)=s(t)\sqrt{SSN(t)},\quad \dot T=\frac{d}{dt}[s\sqrt{SSN}],\quad \chi(t)=\tau\dot T(t)$", fontsize=10)
    ax[2].set_xlabel("anno")
    save(fig, "G07_T_Tdot_chi_eq15_17", "SILSO V2.0 emisferico, mesi definitivi (passo S1). Punti: s·√SSN mensile (segno applicato "
         "prima della lisciatura); linee: Savitzky–Golay quadratico su 7 mesi e la sua derivata (le stesse da cui è calcolato χ); "
         "le finestre che attraversano un minimo sono escluse (vuoti nelle curve). s = +1 nei cicli pari (minimi SILSO ufficiali). "
         "χ per alcuni τ illustrativi: τ non è determinato dai dati (§ 6). Questo è il χ del proxy SSN (eq. 17), non il χ fisico "
         "dell'eq. (4), riferito a B_φ normalizzato nel modello.",
         {"": s[["channel", "month", "cycle", "sign", "ssn", "T_raw", "T_SG7", "Tdot_SG7_per_year", "chi_tau_0.5yr",
                 "chi_tau_1yr", "chi_tau_2yr"]]})


def ols(X, y):
    X = np.column_stack([np.ones(len(y))] + X)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    return b, float(r @ r), X.shape[1], r


def cells_with_T(e, s):
    c = e[e.hemisphere.isin(["N", "S"]) & (e.n >= 3)].copy()
    t = s[["channel", "month", "T_after", "Tdot_after_per_day", "phase"]].rename(columns={"channel": "hemisphere"})
    c = c.merge(t, on=["hemisphere", "month"], how="inner")
    c["Tdot_yr"] = c.Tdot_after_per_day * 365.25
    return c.dropna(subset=["T_after", "Tdot_yr", "epsilon_flux_mm"])


def g08(c):
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.2))
    rows, text = [], []
    for j, h in enumerate(("N", "S")):
        g = c[c.hemisphere == h]
        T, R, y = g.T_after.to_numpy(), g.Tdot_yr.to_numpy(), g.epsilon_flux_mm.to_numpy()
        b18, sse18, k18, r18 = ols([T, T ** 2], y)
        b19, sse19, k19, _ = ols([T, T ** 2, R, R ** 2, T * R], y)
        n = len(y)
        F = ((sse18 - sse19) / (k19 - k18)) / (sse19 / (n - k19))
        from scipy.stats import f as fdist
        p = float(fdist.sf(F, k19 - k18, n - k19))
        tt = np.linspace(T.min(), T.max(), 100)
        ax[0, j].plot(T, y, ".", ms=4, color=COL[h], alpha=0.6)
        ax[0, j].plot(tt, b18[0] + b18[1] * tt + b18[2] * tt ** 2, "k-", lw=1.4, label="eq. (18), OLS")
        ax[0, j].set_xlabel(r"$T=s\sqrt{SSN}$")
        ax[0, j].set_ylabel(r"$\epsilon_{BL}$ (Mm)")
        ax[0, j].set_title(f"{LAB[h]}: eq. (18), {n} mesi", fontsize=9)
        ax[0, j].legend(fontsize=7)
        sc = ax[1, j].scatter(R, r18, c=np.abs(T), s=12, cmap="viridis")
        bb, *_ = ols([R], r18)
        rr = np.linspace(R.min(), R.max(), 50)
        ax[1, j].plot(rr, bb[0] + bb[1] * rr, "k--", lw=1)
        ax[1, j].axhline(0, color="k", lw=0.6)
        ax[1, j].set_xlabel(r"$\dot T$ ($\sqrt{SSN}$ per anno)  [$\chi=\tau\dot T$]")
        ax[1, j].set_ylabel("residuo dell'eq. (18) (Mm)")
        ax[1, j].set_title(f"{LAB[h]}: eq. (19) contro (18): R² {1 - sse18 / np.sum((y - y.mean()) ** 2):.3f} → "
                           f"{1 - sse19 / np.sum((y - y.mean()) ** 2):.3f}, F = {F:.2f}, p = {p:.2f}", fontsize=8.5)
        fig.colorbar(sc, ax=ax[1, j], label="|T|")
        rows.append(dict(hemisphere=h, n=n, b18=b18.tolist(), b19=b19.tolist(), sse18=sse18, sse19=sse19, F=F, p=p))
        text.append(f"{LAB[h]} F = {F:.2f}, p = {p:.2f}")
    fig.suptitle("Test 1 della nota: sola ampiezza (eq. 18) contro ampiezza e χ (eq. 19), celle mensili HMI\n"
                 r"$\epsilon=a_0+a_1T+a_2T^2$   contro   $\epsilon=b_0+b_1T+b_2T^2+c_1\chi+c_2\chi^2+c_3T\chi$", fontsize=10)
    save(fig, "G08_test1_eq18_eq19", "Celle mese × emisfero con almeno 3 regioni del passo SOURCES (EFFICIENCIES_BY_MONTH.csv, eq. 24; S2 usa invece le 140/92 celle "
         "del campione R1), T e Ṫ dalla SSN mensile di S1. "
         "Poiché χ = τṪ, per un τ fissato positivo τ si assorbe nei coefficienti c (c₁τ, c₂τ², c₃τ): il confronto con la (18) "
         "non dipende da τ e non lo stima. Adattamento OLS nel campione, illustrativo; F e p nominali, senza correzione per la "
         "dipendenza temporale delle celle (" + "; ".join(text) + "). Il confronto fuori blocco della (19) con la (18) è "
         "quello del passo C1 sul proxy magnetico (§ 7); in S2 il fit osservativo era precluso: il test 1 resta non "
         "decidibile e τ indeterminato. Sotto: residui della (18) contro Ṫ, colore |T|; tratteggio = regressione OLS dei "
         "residui su Ṫ.",
         {"": c[["month", "hemisphere", "n", "epsilon_flux_mm", "T_after", "Tdot_yr"]], "_fit": pd.DataFrame(rows)})


def g09(c):
    order = ["minimo", "salita", "massimo", "declino"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
    rows = []
    for j, h in enumerate(("N", "S")):
        g = c[c.hemisphere == h]
        data = [g[g.phase == ph].epsilon_flux_mm.to_numpy() for ph in order]
        ax[j].boxplot(data, labels=[f"{ph}\n(n = {len(d)})" for ph, d in zip(order, data)], showfliers=False)
        for k, (ph, d) in enumerate(zip(order, data)):
            ax[j].plot(np.full(len(d), k + 1) + np.random.default_rng(1).uniform(-0.15, 0.15, len(d)), d, ".", ms=3,
                       color=COL[h], alpha=0.5)
            med = float(np.median(np.abs(g[g.phase == ph].Tdot_yr))) if len(d) else np.nan
            ax[j].text(k + 1, ax[j].get_ylim()[1] if False else np.nanmax(c.epsilon_flux_mm) * 0.95,
                       f"|Ṫ| = {med:.1f}", ha="center", fontsize=7)
            rows.append(dict(hemisphere=h, phase=ph, n=len(d), median_eps=float(np.median(d)) if len(d) else np.nan,
                             median_abs_Tdot_per_yr=med))
        ax[j].axhline(0, color="k", lw=0.6)
        ax[j].set_title(LAB[h], fontsize=9)
    ax[0].set_ylabel(r"$\epsilon_{BL}$ (Mm)")
    fig.suptitle("Test 2 della nota: efficienza per fase del ciclo (eq. 20)\n"
                 r"$|\chi|$ grande $\Rightarrow$ $\epsilon_{BL}$ piccola, con $|\chi|=\tau|\dot T|$", fontsize=10)
    save(fig, "G09_test2_fasi_eq20", "Celle mese × emisfero con almeno 3 regioni (passo SOURCES); fasi di S1 (minimo, salita, massimo, declino, "
         "dalla SSN emisferica), cicli 24 e 25 raggruppati; al minimo ci sono solo 2 celle al Nord e 3 al Sud. In alto la mediana di |Ṫ| (√SSN per anno) di ogni fase: la previsione è efficienza minore "
         "nelle fasi con |Ṫ| maggiore. Descrittivo; il test con potenza è S4 (§ 7).",
         {"": pd.DataFrame(rows)})


def g10(e, s):
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.4), sharex=True)
    c = e[e.n >= 3]
    for h in ("N", "S"):
        g = c[c.hemisphere == h]
        a.plot(g.date, g.epsilon_flux_mm, ".", ms=3, color=COL[h], alpha=0.4)
        r = running(c, "epsilon_flux_mm", h)
        a.plot(r.index, r.values, "-", lw=1.6, color=COL[h], label=r"$\epsilon^{(%s)}_{BL}$" % h)
        t = s[(s.channel == h) & (s.date >= "2010-01-01")]
        b.plot(t.date, t.T_after, "-", lw=1.5, color=COL[h], label=r"$T_%s$" % h)
    a.axhline(0, color="k", lw=0.6)
    b.axhline(0, color="k", lw=0.6)
    a.set_ylabel(r"$\epsilon_{BL}$ (Mm)")
    b.set_ylabel(r"$T=s\sqrt{SSN}$")
    a.legend(fontsize=8)
    b.legend(fontsize=8)
    a.set_title("Test 4 della nota: grandezze emisferiche (eq. 22)\n"
                r"$\epsilon^{(N)}_{BL}(t),\ \epsilon^{(S)}_{BL}(t),\ T_N(t),\ T_S(t)$", fontsize=10)
    b.set_xlabel("anno")
    nn = c[c.hemisphere.isin(["N", "S"])].hemisphere.value_counts()
    tt = s[s.date >= "2010-01-01"][["channel", "month", "T_after", "Tdot_after_per_day"]].rename(columns={"channel": "hemisphere"})
    save(fig, "G10_test4_emisferi_eq22", f"Efficienza mensile per emisfero ({nn['N']} celle al Nord e {nn['S']} al Sud con almeno 3 "
         "regioni, passo SOURCES; linee = media mobile su 12 mesi) e T emisferico dalla SSN (S1, segno dopo la lisciatura). La nota chiede se l'emisfero con salita più ripida (|χ| maggiore) abbia "
         "efficienza minore o costruzione polare ritardata: esiti nel § 7 (indeciso con B_r, non calibrato con SSN).",
         {"": c[c.hemisphere.isin(["N", "S"])][["month", "hemisphere", "n", "epsilon_flux_mm"]], "_T": tt})


def g11():
    p = pd.read_csv(YIELD)
    y = pd.read_csv(S3)
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.6), sharex=True)
    for h in ("N", "S"):
        for lag, ls in ((7, ":"), (13, "-")):
            g = p[(p.hemisphere == h) & (p.lag_cr == lag)].set_index("cr").yield_g_per_1e22mx
            g = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))      # gaps are not bridged
            a.plot(year_of_cr(g.index), g.values, ls, lw=1.1, color=COL[h], label=f"{LAB[h]}, Δ = {lag} CR")
        g = y[(y.hemisphere == h) & (y.design == "C") & (y.lag == 13)].set_index("k").yp
        g = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))
        b.plot(year_of_cr(g.index), g.values, "-", lw=1.2, color=COL[h], label=f"{LAB[h]}, Δ = 13 CR")
    a.axhline(0, color="k", lw=0.6)
    b.axhline(0, color="k", lw=0.6)
    a.set_ylabel(r"$Y_P$ (G per $10^{22}$ Mx)")
    b.set_ylabel(r"$Y_P$ (G per $10^3$ SSN·giorni)")
    a.legend(fontsize=7, ncol=2)
    b.legend(fontsize=7)
    a.set_title("Test 5 della nota: resa polare (eq. 23), HMI\n"
                r"$Y_P(t_k;\Delta)=\Delta D_{polar}(t_k+\Delta)/\sum_i\Phi_i$  (sopra)   e   "
                r"$\Delta D_{polar}(t_k+\Delta)/\int_{\Delta t_k}SSN\,dt$  (sotto)", fontsize=10)
    b.set_xlabel("anno")
    save(fig, "G11_test5_resa_polare_eq23", "Sopra: passo SOURCES (POLAR_YIELD_BY_CR.csv), variazione firmata del momento "
         "assiale della calotta 60–75° dell'emisfero dopo Δ = 7 e 13 rotazioni, divisa per il flusso emerso in una rotazione. Sotto: passo S3 "
         "(YIELD2_CELLS.csv, disegno C, Δ = 13 CR, 343 celle di cui 23 escluse dal primario per SSN media < 5): s_c·[D̄(k+Δ) − D̄(k)], "
         "con momenti mediati su 7 rotazioni, divisa per l'integrale della SSN emisferica sulle 7 rotazioni [k − 3, k + 3], ×10³. "
         "Le linee si interrompono dove mancano rotazioni. "
         "La versione secolare 1907–2016 in area (C lungo) è la fig. 7 dell'allegato; gli esiti del test 5 sono nel § 7.",
         {"_SOURCES": p, "_S3": y[(y.design == "C")]})


def g12():
    """Eq. 23: numerator Delta D_polar and denominator integral of SSN as separate series (S3 cells, design C, lag 13)."""
    y = pd.read_csv(S3)
    g0 = y[(y.design == "C") & (y.lag == 13)]
    fig, ax = plt.subplots(3, 1, figsize=(9.5, 8.0), sharex=True)
    for h in ("N", "S"):
        g = g0[g0.hemisphere == h].set_index("k")
        g = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))
        yr = year_of_cr(g.index)
        ax[0].plot(yr, g.d0_g, "-", lw=1.2, color=COL[h], label=f"{LAB[h]}, D̄(k)")
        ax[1].plot(yr, g.dD_g, "-", lw=1.2, color=COL[h], label=LAB[h])
        ax[2].plot(yr, g.ssn_integral / 1e3, "-", lw=1.2, color=COL[h], label=LAB[h])
    for a in ax:
        a.axhline(0, color="k", lw=0.6)
        a.legend(fontsize=7)
    ax[0].set_ylabel(r"$\bar D_{polar}$ (G)")
    ax[1].set_ylabel(r"$\Delta D_{polar}$ (G)")
    ax[2].set_ylabel(r"$\int_{\Delta t_k} SSN\,dt$ ($10^3$ SSN·giorni)")
    ax[0].set_title("Numeratore e denominatore della resa polare (eq. 23 della nota), HMI, Δ = 13 rotazioni\n"
                    r"$\Delta D_{polar}(t_k+\Delta)=s_c[\bar D(k+\Delta)-\bar D(k)]$,   $\int_{\Delta t_k}SSN\,dt$ su 7 rotazioni", fontsize=10)
    ax[2].set_xlabel("anno")
    save(fig, "G12_numeratore_denominatore_eq23", "Passo S3 (YIELD2_CELLS.csv, disegno C): momento assiale medio della calotta "
         "60–75° (7 rotazioni), sua variazione firmata dopo 13 rotazioni e integrale della SSN emisferica giornaliera sulle "
         "7 rotazioni della finestra sorgente. Il denominatore in flusso (Σ Φ_i) è nella fig. C4.",
         {"": g0[["k", "hemisphere", "cycle", "d0_g", "d1_g", "dD_g", "ssn_integral", "phi_flux_mx"]]})


def g13():
    """Section 10.6 of the note: cumulative source versus the later polar-cap change (step H2)."""
    h2 = pd.read_csv(Path("results/EQ8_HMI/H2_CUMULATIVE_SOURCE/H2_CUMULATIVE_SERIES.csv"))
    tab = pd.read_csv(Path("results/EQ8_HMI/H2_CUMULATIVE_SOURCE/H2_TABLE.csv"))
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.6))
    for h in ("N", "S"):
        g = h2[(h2.hemisphere == h) & (h2.cycle == 24)].sort_values("k")
        ax[0].plot(year_of_cr(g.k), g.S_mx_cm / 1e33, "-", color=COL[h], lw=1.4, label=f"{LAB[h]}: Σ S_BL")
        ax[1].plot(g.S_mx_cm / 1e33, g.R_g, ".", ms=3, color=COL[h], label=LAB[h])
        t = tab[(tab.variant == "primary") & (tab.hemisphere == h) & (tab.lag_cr == 13)]
        if len(t):
            r = t.iloc[0]
            xx = np.linspace(0, g.S_mx_cm.max() / 1e33, 20)
            ax[1].plot(xx, r.Y * xx, "-", color=COL[h], lw=1,
                       label=f"{LAB[h]}: Y = {r.Y:.3f} [{r.Y_ci_lo:.3f}; {r.Y_ci_hi:.3f}] G per 10³³ Mx cm")
    ax[0].set_ylabel(r"sorgente cumulata $\sum S_{BL}$ ($10^{33}$ Mx cm)")
    ax[0].set_xlabel("anno")
    ax[0].legend(fontsize=7)
    ax[1].set_xlabel(r"$\sum S_{BL}$ ($10^{33}$ Mx cm)")
    ax[1].set_ylabel("risposta polare R (G), ritardo 13 rotazioni")
    ax[1].legend(fontsize=6.5)
    fig.suptitle("§ 10.6 della nota: sorgente cumulata (eq. 9) contro variazione successiva della calotta polare, ciclo 24 (H2)",
                 fontsize=10)
    save(fig, "G13_sorgente_cumulata_H2", "Passo H2 (H2_CUMULATIVE_SERIES.csv, H2_TABLE.csv): sorgente S_BL dell'eq. (9) cumulata per "
         "rotazione dall'inizio del ciclo 24 (colonna S_mx_cm, già cumulata) e risposta della calotta (momento assiale 60–75°, segno di ciclo) 13 rotazioni "
         "dopo; retta = resa cumulata finale Y = R(k_end)/S(k_end) della variante primaria, con intervallo bootstrap descrittivo (H2).",
         {"": h2})


def g14():
    """ARISE MDI + HMI efficiency from the map and from the bipole dipole moment (both series of fig. B7)."""
    c = pd.read_csv(Path("figures/EQ8_NOTA/data/fig1j_ARISE_MDI_HMI.csv"))
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for h in ("N", "S"):
        g = c[c.hemisphere == h].set_index("cr").sort_index()
        for col, ls, lab in (("eps_map", "-", "da mappa (Di)"), ("eps_bmr", "--", "da bipolo (Di_bmr)")):
            sm = g[col].reindex(range(int(c.cr.min()), int(c.cr.max()) + 1)).rolling(13, center=True, min_periods=5).median()
            sm = sm.where(sm.index.isin(g.index))                              # break at missing cells
            ax.plot(year_of_cr(sm.index), sm.values, ls, color=COL[h], lw=1.4, label=f"{LAB[h]}, {lab}")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylabel("efficienza (Mm)")
    ax.set_title("Efficienza ARISE MDI + HMI per rotazione × emisfero, da mappa e da bipolo (mediane su 13 rotazioni)\n"
                 r"$\epsilon=\sum_i\Phi_i e_i/\sum_i\Phi_i,\quad e_i=\sigma_c\,8\pi R^2R_{ref}D_i/(3\Phi_i)\times10^{-8}$ (cm → Mm)", fontsize=10)
    ax.legend(fontsize=7, ncol=2)
    save(fig, "G14_ARISE_mappa_e_bipolo", f"Stesse {len(c)} celle della fig. B7 (almeno 3 regioni, campione ARISE di H6-SSN, CR "
         "1912–2303): momento di dipolo del catalogo dalla mappa (linee continue) e dal bipolo (tratteggio). Descrittivo.",
         {"": c})


def main():
    e = eff()
    s = s1()
    g01_g04(e)
    g05_g06()
    g07(s)
    c = cells_with_T(e, s)
    g08(c)
    g09(c)
    g10(e, s)
    g11()
    g12()
    g13()
    g14()
    print("ok", sorted(p.name for p in OUT.glob("G*.png")))


if __name__ == "__main__":
    main()
