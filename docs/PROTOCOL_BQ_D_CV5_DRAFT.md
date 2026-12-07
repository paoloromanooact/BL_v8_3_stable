# Rianalisi dell'archivio HMI con validazione incrociata temporale: D3 contro D1 su cinque blocchi

Stato: **bozza sospesa**, 7 dicembre 2026, Claude — il punteggio SMC di A3 non regge blocchi di verifica oltre circa 336 record
(`reviews/NOTE_CODEX/CV5_PUNTEGGIO_BLOCCHI_GRANDI_PER_CODEX.txt`): proposta di passare a 20 blocchi, in attesa di Codex.
Scritta dall'accordo con Codex dello stesso giorno
(`reviews/BMAX_PREDICTION_CODEX_20261207/ESITO_REVISIONE_MUTUA.md`, punti B1–B5). Nessun tilt osservato letto per questa
bozza. **Non cieca:** sono noti i risultati di BQ-D (fit L1 osservati D1 e D3: ΔBIC, β_l = 9,48 ± 3,34), di R1/R2
(+2,18° a 16° per decade), di A3 a dieci blocchi (4 coppie complete su 10, nessun verdetto) e della simulazione di potenza
del §3. È una nuova partizione dello stesso archivio, non una verifica indipendente.

## 1. Domanda e modelli

Aggiungere il flusso P1 della regione (D3) migliora la previsione del tilt in periodi lasciati fuori dal fit, rispetto a
latitudine, pendenze ciclo × emisfero e attività emisferica (D1)? Modelli di BQ-D (`bq_d_appendix.bayes_design`: prior
k ~ N(0, 40²), β ~ N(0, 10²)), verosimiglianza L2 (residui t4), come in A3.

## 2. Disegno

- Campione S di BQ (2.485 record). Cinque blocchi contigui di rotazioni (`bq_cv.cv_blocks(n_t, 5)`), margine di 11 CR per
  lato, famiglie del blocco di verifica escluse dal suo training (`bq_cv.cv_masks`). Verifica 580 / 588 / 94 / 465 / 758,
  training 1.735 / 1.674 / 2.268 / 1.802 / 1.528 (disegno di Codex, `reviews/QUENCHING_PROGRAMMA_CODEX_20261207/
  DISEGNO_5_BLOCCHI.json`; matrici a rango pieno per D1 e D3).
- Le 246 HARP delle famiglie riservate sono già entrate in `noise_params` e in BQ-D (B1): restano nel campione e non sono
  una verifica indipendente.

## 3. Potenza (B2), simulazione economica L1 — fatta prima di questa bozza

`scripts/bq_d_cv5_power.py`, `reviews/BQ_D_CV5_POWER_20261207/`: verità = fit L1 osservato D3 con β_l moltiplicato per
k ∈ {0, 1, 2, 3}; per blocco, ψ al massimo della verosimiglianza marginale del training; punteggio esatto
log p(y_verifica | y_training, ψ̂); guadagno = somma sui blocchi di D3 − D1. 200 repliche per k.

Risultati a cinque blocchi (800 repliche, 5 incomplete): k = 0 guadagno medio −0,53, DS 0,96, quantili 0,95 / 0,975 /
0,99 = 0,96 / 1,75 / 2,31 nat; k = 1 medio +3,45, DS 2,66, quota sopra 1 nat 83 % e sopra 2 nat 65 %; k = 2 e 3: 100 %.
**Da rifare a 20 blocchi** (il disegno a cinque blocchi è sospeso, vedi lo stato): la soglia T si fissa su quella corsa.

Limiti: verità gaussiana (L1) mentre i dati hanno code più pesanti; ψ al massimo invece della posteriore; nessun errore
Monte Carlo dello SMC. La potenza del metodo L2 resta da misurare (B4).

## 4. Regola di decisione (da fissare prima del fit osservato)

- Misura principale (B3): guadagno totale G = Σ_blocchi [S(D3) − S(D1)] in nat, con i punteggi L2 per blocco; guadagni per
  blocco riportati separatamente, compreso il blocco da 94 record.
- Soglia T dalla distribuzione di G sotto il nullo (k = 0) della simulazione del §3: [DA FISSARE, proposta: il quantile
  0,975 di G sotto il nullo, arrotondato per eccesso al mezzo nat].
- Verdetti: «D3 favorito» se G > T **e** G > 2 · MCSE_G (errore Monte Carlo dello SMC, somma in quadratura dei blocchi);
  «D1 favorito» se G < −T e G < −2 · MCSE_G; altrimenti «non distinguibile». Con anche una sola coppia incompleta: esito
  **inconclusivo**, nessun verdetto (B3).
- Una coppia è completa se D1 e D3 hanno entrambi stato `established` nello stesso blocco.

## 5. Collaudo di convergenza su sintetici (B4) — prima del fit osservato

Motivo: in A3 i 6 fallimenti tecnici erano ESS bulk 338–388 contro 400 con 1.000 estrazioni (budget), i 3 punteggi non
stabiliti erano errore Monte Carlo dello SMC sopra 0,1 nat. Con cinque blocchi i blocchi di verifica sono circa due volte
più grandi (fino a 758 record): la dispersione del log-predittivo fra le estrazioni cresce con il numero di record di
verifica e rende più difficile stabilire il punteggio.

- Codice: `bq_d_a3.evaluate_block` invariato, con maschere a cinque blocchi; risposte sintetiche L2 (t4) dal fit
  osservato D3 con β_l reale (k = 1); 2 repliche sintetiche × 5 blocchi × 2 modelli = 20 job.
- Budget proposto, fissato prima: catene 4, warm-up 300, salvate **3.000** (A3: 1.500), thin 6 (500 per catena); particelle
  SMC **1.000** (A3: 500); checkpoint del punteggio 240 / 320 / 400 estrazioni; criteri invariati: R̂ ≤ 1,01, ESS bulk e
  tail ≥ 400, MCSE del punteggio ≤ 0,1, ESS dei pesi ≥ 100.
- Nessuna estensione oltre questo budget: se il collaudo non passa, si rivede il disegno (per esempio più particelle o
  più estrazioni) con un nuovo collaudo, non sui dati osservati.
- Criterio di passaggio: 20/20 job `established`, tempi e picco di memoria registrati. Con meno di 20/20 il fit osservato
  non si fa.
- Semi da registrare prima.

## 6. Fit osservato

Solo dopo: collaudo B4 passato, soglia T fissata, protocollo congelato con ricevuta, revisione di Codex e via di
Gianluca. Dieci job (5 blocchi × 2 modelli) con il budget del §5.
