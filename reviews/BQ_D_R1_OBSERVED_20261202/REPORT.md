# BQ-D R1 — dipendenza della pendenza di Joy dal flusso con errori robusti: esito (2 dicembre 2026)

Ricevuta `reviews/BQ_D_R1_FREEZE_20261202/RECEIPT.json` (SHA-256 d3ceeb5e…, commit f2b3c89, via dell'utente «avvia R1»),
corsa 15:26:45–15:26:47. Calibrazione sintetica prima della ricevuta (`reviews/BQ_D_R1_CALIBRATION_20261202_FINAL`):
test principale entro il criterio sui generatori provati (rifiuti su 200: G_none 15, G_a 8, G_floor 10; potenza 130/200
a β_ℓ = −5, 51/200 a −2,5). Verdetto di calibrazione ricontato da REPLICATES.csv al momento della lettura. Non cieca.

## Esito principale (fissato nel protocollo)

| Modello | HARP | Gruppi | β̂_ℓ (gradi per decade di flusso) | t | p | Lettura |
|---|---:|---:|---|---:|---:|---|
| D3, OLS, errori CR1 per emisfero × 10 rotazioni | 2485 | 45 | **+8,32 ± 3,28** | 2,54 | 0,015 | **dipendenza dal flusso rilevata con errori robusti (positivo, direzione opposta al quenching locale)** |

## Sensibilità (descrittive)

| Variante | HARP | Gruppi | β̂_ℓ | p | Calibrata | Lettura |
|---|---:|---:|---|---:|---|---|
| blocchi di 5 rotazioni | 2485 | 87 | +8,32 ± 3,23 | 0,012 | sì | rilevata |
| blocchi di 20 rotazioni | 2485 | 23 | +8,32 ± 3,47 | 0,025 | sì | rilevata |
| due vie (famiglia, blocco) | 2485 | 45 | +8,32 ± 3,28 | 0,015 | sì | rilevata |
| senza HARP multi-NOAA | 1944 | 45 | +7,38 ± 4,37 | 0,098 | sì | non rilevata (stima simile, errore maggiore) |
| ℓ da USFLUX | 2485 | 45 | +8,26 ± 2,82 | 0,005 | **no** (G_none 17/200) | nessuna lettura |
| D2 (senza attività) | 2485 | 45 | +6,36 ± 3,07 | 0,044 | **no** (G_a 24/200) | nessuna lettura |

## Coefficiente dell'attività (non oggetto del test, non calibrato)

β̂_a = −5,72 ± 2,59 nel modello principale (D3, OLS, errori robusti): segno della direzione del quenching con l'attività.
La calibrazione di R1 riguarda solo β_ℓ; per β_a non c'è un tasso di falsi positivi verificato, quindi il valore è solo
descrittivo. Confronto: −4,47 ± 2,41 in D3 L1, −2,44 [−5,88; +1,06] in BQ-HMI L2 (modello senza flusso).

## Lettura

- Con un'inferenza che resta valida se la varianza dei tilt dipende dal flusso e con residui correlati dentro blocchi
  di rotazioni, calibrata anche sotto G_floor, la pendenza di Joy **cresce con il flusso della regione a parità di
  attività emisferica**: circa +8 gradi per unità di sin λ per decade di flusso.
- La stima è stabile fra le varianti di raggruppamento; senza HARP multi-NOAA il valore è simile (+7,4) ma l'errore
  aumenta e il test non rifiuta (perdita di leva sul flusso, come in A2b).
- Restano aperti: il fit sul record al massimo di USFLUX (A4, inconclusivo), la fase di emersione (R2) e il vantaggio
  predittivo fuori campione (A3, notte 4→5).

## Confronto con la letteratura (aggiunto dopo l'esito, aritmetica sui valori pubblicati)

La pendenza per decade di flusso è insensibile a un fattore di scala costante del flusso (per esempio HMI contro
MDI/ARISE). Restano rilevanti le differenze nella misura del flusso, nella selezione delle regioni e nella quantità
stimata. Unità: gradi di γ0 (pendenza di Joy per unità di sin λ) per decade.
- **Sreedevi et al. 2024** (AutoTAB, MDI+HMI): crescita lineare in Φ, (3,19 ± 0,75)° per 10²² Mx. Convertita in pendenza
  per decade nei quantili di flusso del nostro campione: +1,9 ± 0,4 (25º, 2,6×10²¹ Mx), **+4,5 ± 1,1 (mediana,
  6,2×10²¹ Mx)**, +11,1 ± 2,6 (75º, 1,5×10²² Mx). La nostra legge è lineare in log Φ: stesso segno, ordine di grandezza
  simile intorno alla mediana, forma funzionale diversa.
- **Nogueira et al. 2026** (ARISE): 26,1 → 28,4 → 33,1° in tre classi separate a 2 e 7×10²¹ Mx, cioè circa +7° su poco più
  di una decade (ordine di +6° per decade, con significatività dichiarata di circa 1σ). Stesso segno e ordine di grandezza.
- **Will et al. 2024** (SHARP): «no statistically significant trend» per tre classi di flusso. Con le loro classi, il
  nostro β̂_ℓ implica un contrasto di +8,32 × 0,675 × sin 16° ≈ +1,5° fra regioni grandi e piccole a 16°; con il metodo
  per classi sul nostro campione A4 trova +1,34 ± 1,53°. Gli esiti sono **compatibili**: il contrasto previsto da R1 rientra
  nell'incertezza del confronto per classi. Il motivo della diversa precisione resta aperto.
- **Cosa aggiunge R1:** è la stima, fra i lavori letti, che separa flusso e attività emisferica nello stesso modello e la
  cui inferenza è calibrata contro il caso in cui il flusso agisce solo sulla dispersione (G_floor). Il valore è
  compatibile in segno e ordine di grandezza con Sreedevi e Nogueira, e compatibile con l'esito di Will.
