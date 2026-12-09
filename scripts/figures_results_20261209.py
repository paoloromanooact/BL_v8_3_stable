"""Summary figures of the results of 7-9 Dec 2026 (BL-HMI): BT verdicts, SFT descriptive summary, tilt intervals.

Writes figures/RESULTS_20261209/*.png and, next to them, figures/RESULTS_20261209/data/*.csv with the plotted values.
BT and SFT values are read from the committed result files; the tilt intervals are the reported values of the frozen
protocols (source file of each row in the CSV). No new computation, no new verdict.

    .venv/bin/python scripts/figures_results_20261209.py
"""
import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures/RESULTS_20261209"
BT = sorted(glob.glob(str(ROOT / "reviews/BT_HMI_RESULT_*/RESULT.json")))[-1]
SFT = ROOT / "reviews/SFT_VERIFY_SUMMARY_20261209/SUMMARY.csv"
REF = "eta466.8_du0.025"

# validated categorical slots 1-2 (dataviz reference palette, light mode) and neutral inks
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"

plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})


def forest(ax, labels, est, lo, hi, color, xlabel):
    y = list(range(len(labels)))[::-1]
    ax.axvline(0, color=INK2, lw=1, zorder=1)
    ax.hlines(y, lo, hi, color=color, lw=2, zorder=2)
    ax.plot(est, y, "o", ms=8, color=color, mec=SURF, mew=2, zorder=3)
    ax.set_yticks(y, labels)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def fig_bt():
    r = json.loads(Path(BT).read_text())["main"]
    rows = []
    for obs, name in (("pos", "baricentri (posizioni)"), ("D", "dipolo locale D")):
        for pair, v in r[obs]["verdicts"].items():
            rows.append(dict(observable=name, contrast=pair, delta=v["delta"], lo=v["lo"], hi=v["hi"], verdict=v["verdict"],
                             n_scored=r[obs]["n_scored"]))
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "data/bt_verdicts.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, (name, g) in zip(axes, d.groupby("observable", sort=False)):
        lab = [f"{c.replace('-', ' − ')}\n{v}" for c, v in zip(g.contrast, g.verdict)]
        forest(ax, lab, g.delta, g.lo, g.hi, BLUE, "ΔS (nat), intervallo al 95 %")
        ax.set_title(f"{name}, {int(g.n_scored.iloc[0])} coppie", color=INK, fontsize=10, loc="left")
    fig.suptitle("BT sulla verifica (48 coppie, 1–4,5 giorni): ΔS < 0 vuol dire che il primo modello prevede peggio",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.text(0.01, -0.04, "MS = trasporto di riferimento (η 466,8 km²/s), MP = persistenza, MR = sola rotazione. "
             "Calcolo unico, protocollo congelato 11c857a.", color=INK2, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "bt_verdicts.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_sft():
    s = pd.read_csv(SFT)
    a = s[(s.transport == REF) & (s.stratum == "total") & (s.kind == "raw")]
    names = {"L2": "mappa intera (L²)", "D_g": "dipolo locale D", "phi_pos": "flusso positivo", "phi_neg": "flusso negativo",
             "phi_net": "flusso netto", "lat_mean": "latitudine media", "lat_pos": "lat. polarità +", "lat_neg": "lat. polarità −",
             "lon_pos": "long. polarità +", "lon_neg": "long. polarità −", "sep_deg": "separazione", "tilt_deg": "tilt"}
    p = a.pivot_table(index="observable", columns="reference", values="improved_frac_w").reindex(list(names)[::-1])
    p.index = [names[k] for k in p.index]
    p.to_csv(OUT / "data/sft_improved_fraction.csv", index_label="observable")
    fig, ax = plt.subplots(figsize=(7, 4.6))
    y = range(len(p))
    ax.axvline(0.5, color=INK2, lw=1, ls=(0, (3, 3)))
    yp, yr = [v + 0.17 for v in y], [v - 0.17 for v in y]      # small vertical dodge: equal values stay visible
    ax.plot(p.persistence, yp, "o", ms=8, color=BLUE, mec=SURF, mew=2, label="contro persistenza")
    ax.plot(p.rotation, yr, "s", ms=8, color=ORANGE, mec=SURF, mew=2, label="contro sola rotazione")
    ax.set_yticks(list(y), p.index)
    ax.set_xlim(-0.03, 1.03)
    ax.set_xlabel("frazione pesata delle coppie in cui il trasporto migliora l'errore")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right", labelcolor=INK)
    ax.set_title("Riepilogo SFT descrittivo (48 coppie, tipo raw, trasporto di riferimento)", color=INK, fontsize=10, loc="left")
    fig.text(0.01, -0.03, "Finestre che finiscono al massimo di USFLUX (regola di selezione). Misure integrali senza soglia "
             "sull'area C. Descrittivo, nessun verdetto.", color=INK2, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "sft_improved_fraction.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_tilt():
    rows = [
        ("3f: salto al massimo di flusso", -0.03, -2.05, 1.77, "calibrato 95 %", "reviews/TILT_3F_FIT_20261209.log"),
        ("3e: dopo − prima a pari flusso", -5.32, -11.91, 1.27, "calibrato 95 %", "reviews/TILT_3E_OBSERVED_20261207"),
        ("Joy ciclo 25 − 24 (fit principale)", 1.78, -1.27, 4.61, "97,5 %", "reviews/JOY_24_25_OBSERVED_20261207/LETTURA_CONCORDATA.md"),
        ("Joy ciclo 25 − 24 (L2, code pesanti)", 0.32, -1.66, 2.62, "credibile 95 %", "reviews/JOY_24_25_OBSERVED_20261207/LETTURA_CONCORDATA.md"),
        ("campo locale: da 2 a 3,5 kG", 3.48, 3.48 - 1.96 * 1.39, 3.48 + 1.96 * 1.39, "±1,96 σ, descrittivo", "reviews/BMAX_LOCAL_FIT_20261207 (LETTURA)"),
        ("attività emisferica: 75º − 25º percentile", -0.65, -1.63, 0.34, "credibile 95 %", "docs/RISULTATI_E_CONSIDERAZIONI.md §BQ-HMI"),
    ]
    d = pd.DataFrame(rows, columns=["quantity", "estimate_deg", "lo_deg", "hi_deg", "interval", "source"])
    d.to_csv(OUT / "data/tilt_intervals.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    lab = [f"{q}\n({i})" for q, i in zip(d.quantity, d.interval)]
    forest(ax, lab, d.estimate_deg, d.lo_deg, d.hi_deg, BLUE, "variazione del tilt a 16° di latitudine (gradi)")
    ax.set_title("Tilt su HMI (cicli 24–25): stime con il loro intervallo", color=INK, fontsize=10, loc="left")
    fig.text(0.01, -0.04, "Grandezze diverse sulla stessa unità; il tipo di intervallo è indicato per riga. Il 3g (evoluzione "
             "graduale) non ha stima osservata: non separabile con il disegno.", color=INK2, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "tilt_intervals.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    fig_bt()
    fig_sft()
    fig_tilt()
    print("written:", sorted(p.name for p in OUT.glob("*.png")))
