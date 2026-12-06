# Controllo sintetico 3a — risultato (6 dicembre 2026)

Protocollo congelato `docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH.md` (commit 3a7bbf6, ricevuta d4d9ee7); corsa unica con
`scripts/tilt_disk_artefact_synth.py --run --workers 4` (unità bl-tilt-3a-20261206, 146 s, EXIT 0); prodotti in
`results/TILT_DISK_ARTEFACT_SYNTH/` (META.json con impronte, git_head d4d9ee7). Log: `RUN.log` in questa cartella.

## Esito secondo le regole del §6

- 19 scenari × 500 repliche, tutte finite: tutti gli scenari validi.
- **R1 (C_w − C_b a ±40° ≥ +3,81): nessuno scenario lo riproduce.** P massima 5/500 = 1,0 % ± 0,4 % (TS_m); negli scenari
  ancorati da 1/500 a 4/500 (4/500 in FB_p1 e FB_p05; correzione del 6/12 dopo la revisione di Codex). Senza artefatti (N0) 4/500 = 0,8 %.
- **R2 (spostamento ±40° → ±50° ≤ −2,17): nessuno scenario lo riproduce.** P massima 2/500 = 0,4 % (TN_1, C1, C1_b0, C3, C4, C5, C1_main; C2 1/500, correzione del 6/12 dopo la revisione di Codex);
  N0 0/500.
- P(R1 e R2) nello stesso scenario: al massimo 1/500.
- Lettura: **artefatti di questa forma e ampiezza non producono il contrasto osservato né il suo calo a ±50°.** Non è una
  prova di assenza di altri artefatti (in particolare uno del tilt legato al flusso dentro la regione, fuori da questo
  controllo).

## Dimensioni

- Parti strutturali (deterministiche) entro ±0,17° per il contrasto a ±40° e ±0,13° per lo spostamento; differenze
  appaiate medie da N0 entro ±0,26°.
- "Conservativo" (§6, quantile 97,5 % della differenza appaiata < 0): solo TS_p (−0,13 [−0,22; −0,03]) e, in modo
  puramente deterministico, FB_p1, FB_p05, TO_p (≤ 0,03°). Nessuna attenuazione rilevante.
- Rumore su P1 (FN_1, FN_2) attenua C_w come atteso (media 1,62 e 1,44 contro 1,70 in N0) senza cambiare C_b.
- Sotto il nullo con il rumore del giornaliero: deviazione standard di C_w − C_b a ±40° circa 1,43° (osservato +3,81 ≈ 2,6
  deviazioni standard) e dello spostamento 0,67° (osservato −2,17 ≈ 3,2 deviazioni standard, 0/500 in N0).

## Da notare (descrittivo)

Il calo da ±40° a ±50° non è spiegato né dal rumore modellato né dagli artefatti esaminati. Restano possibili, e non
distinguibili con questo controllo: un artefatto di altra forma o maggiore ampiezza (per esempio un errore del tilt che
dipende dal flusso vicino al bordo), oppure una relazione tilt–flusso entro regione che cambia con l'angolo di vista.

## Note sulle ancore

Famiglie riservate: 245 HARP, 1.746 epoche a ±50°; classi di 5° con 163–186 epoche; coppie per σ_F 326–337 nelle prime
quattro classi di 10° e **117 a 40–50°** (ancora meno stabile); σ_T con 341–360 epoche per classe. Variante con le ancore
del campione principale (C1_main, dichiarata): stesso esito.
