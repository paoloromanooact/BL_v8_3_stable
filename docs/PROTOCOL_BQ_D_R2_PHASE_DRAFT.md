# BQ-D R2 — la dipendenza dal flusso a parità di fase di emersione (BOZZA rev. 2, non congelata)

2 dicembre 2026, Claude. Stessa macchina di R1 (OLS, errori CR1 per emisfero × 10 rotazioni, t con G − 1 gradi di
libertà, calibrazione sintetica prima della ricevuta). Si congela con una ricevuta locale prima di leggere i tilt.

**Non cieca, dichiarato:** scritta dopo R1 (β̂_ℓ = +8,32 ± 3,28, p = 0,015) e dopo BQ-D, A1–A4 e il §5.

## Domanda e motivo

Will et al. 2024 trovano che il tilt medio cresce durante l'emersione (da 3,3 ± 0,8° al 20 % del flusso emerso a
6,7 ± 0,7° al 100 %). Se regioni di flusso diverso sono misurate in fasi diverse, parte della dipendenza dal flusso di R1
potrebbe essere un effetto di fase. R2 chiede: **β_ℓ resta diverso da zero a parità di fase?**

## Fase (solo metadati del catalogo P1)

- f = USFLUX del record primario / USFLUX del record di controllo (massimo entro ±60°), con f ≤ 1 salvo rumore.
- Classi: **in emersione** (record primario prima del controllo e f < 0,8; 791 HARP), **vicino al massimo** (f ≥ 0,8;
  124), **dopo il massimo** (record primario dopo il controllo e f < 0,8; 1570). Riferimento: vicino al massimo.
- Correlazione fra log flusso P1 e f: 0,38 (metadati, 2 dicembre).
- **Limite dichiarato:** il massimo entro ±60° può risentire della proiezione verso il bordo; f è un indicatore
  approssimativo della fase, non la frazione di flusso emerso di Will.

## Modello e test

- **Principale:** colonne di D3 (celle × s, a·s, ℓ·s) più due colonne di fase (1[in emersione]·s, 1[dopo il massimo]·s).
  Test bilaterale di β_ℓ = 0 al 5 % con il wild cluster bootstrap (sotto); gruppi come R1.
- **Sensibilità (descrittive):** fase continua (f·s al posto delle classi); classi più f·s insieme.
- **Coefficienti di fase (descrittivi):** differenza della pendenza di Joy fra le classi, con errore robusto, da
  confrontare in segno con Will 2024.

## Calibrazione sintetica (prima della ricevuta)

- **Rev. 1 (fallita, nessun dato letto):** test t con errori CR1 e G − 1 gradi di libertà, semi 36_495_000 + 200·g + rep:
  rifiuti di β_ℓ = 0 sotto G_a 19/200 (oltre la soglia di 16; G_none 16, G_floor 15). Prodotti conservati in
  `reviews/BQ_D_R2_CALIBRATION_20261202`.
- **Rev. 2 (questa):** inferenza principale con **wild cluster bootstrap ristretto** (pesi di Rademacher per gruppo,
  β_ℓ = 0 imposto, statistica t con errori CR1, 999 repliche bootstrap, p bilaterale simmetrico), il rimedio standard con
  pochi gruppi. Il test t CR1 resta riportato come sensibilità. Variante aggiunta: **modello di R1** (D3 senza fase) con
  lo stesso bootstrap, come verifica più severa di R1 (non cieca: R1 già letto).
- Generatori del §5, stessa funzione di R1; semi nuovi `default_rng(36_496_000 + 200·indice del generatore + replica)`,
  repliche 0–199; bootstrap di ogni replica con `default_rng((seme, 1))`; bootstrap del dato osservato con
  `default_rng(36_496_999)`. Soglia: rifiuti ≤ 16 su 200 sotto G_none, G_a e G_floor; potenza sotto G_l e G_l_small.
  Verdetto ricontato dalle righe del CSV delle repliche al momento della lettura.

## Lettura (fissata ora)

- Calibrazione superata e p del bootstrap < 0,05: «dipendenza dal flusso rilevata a parità di fase (errori robusti)», con il segno.
- Calibrazione superata e p del bootstrap ≥ 0,05: «dipendenza dal flusso non rilevata a parità di fase» (non «assente»); si
  riporta anche la variazione di β̂_ℓ rispetto a R1.
- Calibrazione non superata: «test non calibrato, nessuna lettura».

## Ricevuta

Come R1 (schema `bq-d-r2-local-v1`; campi non vuoti; elenco esatto di codice con dipendenze, input, CSV e JSON della
calibrazione). Costo: secondi per il dato osservato, circa un minuto per la calibrazione.
