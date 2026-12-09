# Prova sintetica di griglia sulla perdita di flusso SFT (9 dicembre 2026)

Diagnostica concordata con Codex (`reviews/NOTE_CODEX/SFT_FLUSSI_RISPOSTA_CODEX.txt`), scritta prima di eseguirla; script di
Codex (`prova_griglia_sft.py`, rivisto da Claude), eseguito da Claude. Nessuna regola di decisione e nessun verdetto: misura
quanto la discretizzazione contribuisce alla perdita di flusso per polarità **in un caso sintetico**.

- Campo: bipolo liscio bilanciato a 15° (σ 0,18°, semiseparazione 0,24°, 500 G), stessa geometria fisica e stessa area C su
  griglie a 0,06° (produzione), 0,03° e 0,02°; durata 1,5 giorni (il gap minimo delle 48 coppie).
- η = 0: sola rotazione del solutore contro la rotazione esatta delle medie di cella → perdita del percorso numerico senza
  diffusione esplicita.
- Trasporto di riferimento (η 466,8 km²/s, D_u 0,025 km/s): griglia di produzione contro griglie più fini, a η e tempo fissati;
  la perdita che converge è quella dell'equazione, l'eccesso a 0,06° è il contributo numerico per questo caso.
- Misure: F₊, |F₋| e netto con gli stessi integrali senza soglia usati su C (e sull'intero riquadro).
- Limite: un solo bipolo liscio; non attribuisce una quota del 44 %/42 % delle 48 coppie (servirebbe la convergenza su mappe
  reali). Eseguita accanto al collaudo B4-30 (un core, poca memoria); non tocca i file sotto impronta del collaudo.
