# Vantaggio predittivo del flusso fuori campione: D3 contro D1 con validazione incrociata temporale a 20 blocchi (HMI)

Stato: **bozza**, 7 dicembre 2026 sera, Claude da solo (Codex senza token). Sostituisce la bozza a cinque blocchi
`docs/PROTOCOL_BQ_D_CV5_DRAFT.md`, sospesa perché il punteggio SMC di A3 non regge blocchi di verifica oltre circa 336
record (`reviews/NOTE_CODEX/CV5_PUNTEGGIO_BLOCCHI_GRANDI_PER_CODEX.txt`; passaggio a 20 blocchi concordato con Codex il 7/12).
Nessun tilt osservato letto per questa bozza. Da completare con la soglia T (§4) dopo la potenza a 20 blocchi (§3), da
rivedere (Codex al rientro o autorevisione), da congelare con il via di Gianluca. Pilastro: quenching / dipendenza del tilt
dal flusso; distinto da R1/R2 (associazione) e dal BIC di BQ-D (selezione), che restano come sono.

**Non cieca:** sono noti i fit L1 osservati di BQ-D (D1, D3: ΔBIC, β_l = 9,48 ± 3,34), R1/R2 (+2,18° ± 0,95° a 16° per
decade), A3 a dieci blocchi (4 coppie complete su 10, nessun verdetto), la potenza economica a cinque blocchi (65 % sopra 2 nat
con l'effetto stimato) e gli esiti tecnici del collaudo B4 (tempi, convergenza; nessun punteggio osservato). È una nuova
partizione dello stesso archivio, non una verifica indipendente.

## 1. Domanda e modelli

Aggiungere il flusso P1 della regione (D3) migliora la previsione del tilt in periodi lasciati fuori dal fit, rispetto a
latitudine, pendenze ciclo × emisfero e attività emisferica (D1)? Modelli di BQ-D (`bq_d_appendix.bayes_design`: prior
k ~ N(0, 40²), β ~ N(0, 10²)), verosimiglianza L2 (residui t4), macchina di A3 (`bq_d_a3.evaluate_block`) invariata.

## 2. Disegno

- Campione S di BQ (2.485 record); 20 blocchi contigui di rotazioni (`bq_cv.cv_blocks(n_t, 20)`), margine di 11 CR per
  lato, famiglie del blocco di verifica escluse dal suo training (`bq_cv.cv_masks`). Verifica da 7 a 218 record per
  blocco, training ≥ 1.872 (disegno di `scripts/bq_d_cv20_b4.py --plan`).
- I blocchi molto piccoli contano poco nel guadagno totale e si riportano comunque uno per uno.
- Le 246 HARP delle famiglie riservate sono già entrate in `noise_params` e in BQ-D: restano nel campione e non sono una
  verifica indipendente.

## 3. Potenza a 20 blocchi (da rifare prima di fissare la soglia)

- `scripts/bq_d_cv5_power.py --blocks 20` (semi 36_841_000…, già registrati), **a macchina libera e da sola** (la corsa del
  7/12 è stata fermata per non rallentare B4): verità = fit L1 osservato D3 con β_l moltiplicato per k ∈ {0, 1, 2, 3}; per
  blocco ψ al massimo della verosimiglianza marginale del training; punteggio esatto log p(y_verifica | y_training, ψ̂);
  guadagno G = somma sui blocchi di D3 − D1; 200 repliche per k.
- Si riportano: distribuzione di G sotto il nullo (k = 0) con quantili 0,95 / 0,975 / 0,99; potenza per k = 1, 2, 3 alla
  soglia T del §4; repliche incomplete.
- Limiti dichiarati: verità gaussiana (L1) mentre i dati hanno code più pesanti; ψ al massimo invece della posteriore;
  nessun errore Monte Carlo dello SMC. La potenza del metodo L2 non è misurata: se ne tiene conto nella lettura.
- Se la potenza a k = 1 risulta sotto il 50 %, la lettura di un esito «non distinguibile» dichiara esplicitamente la
  bassa sensibilità (nessuna esclusione dell'effetto stimato).

## 4. Regola di decisione (da fissare prima del fit osservato)

- Misura principale: G = Σ_blocchi [S(D3) − S(D1)] in nat, con i punteggi SMC L2 per blocco; guadagni per blocco riportati
  separatamente.
- **Soglia T:** quantile 0,975 di G sotto il nullo della simulazione del §3, arrotondato per eccesso al mezzo nat. [Valore da
  inserire dopo la corsa del §3, prima del congelamento.]
- Errore Monte Carlo: MCSE_G = radice della somma dei quadrati degli MCSE dei punteggi dei 40 job.
- Verdetti: «D3 favorito» se G > T **e** G > 2 · MCSE_G; «D1 favorito» se G < −T e G < −2 · MCSE_G; altrimenti «non
  distinguibile». Con anche una sola coppia incompleta (D1 o D3 non `established` nello stesso blocco): esito
  **inconclusivo**, nessun verdetto; si riportano i guadagni dei blocchi completi solo come descrizione.

## 5. Collaudo B4 su sintetici (in corso dal 7/12)

`scripts/bq_d_cv20_b4.py` (`reviews/BQ_D_CV20_B4_REVIEW_20261207/`): una replica sintetica L2 (t4) dal fit osservato D3
con β_l stimato (k = 1); `bq_d_a3.evaluate_block` invariato con `Config(keep = 3000)` (A3: 1.500) e 500 particelle come A3;
criteri invariati (R̂ ≤ 1,01, ESS bulk e tail ≥ 400, MCSE del punteggio ≤ 0,1, ESS dei pesi ≥ 100); semi 36_859_000
(risposta) e 36_860_000 + 1.000 · (2 · blocco + modello). **Passa solo con 20/20 coppie complete.** Tappa 1 (blocchi 17 e
18) superata; tappa 2 il 7/12 fino alle 17:40; tappa 3 l'8/12 dalle 9:20 (job mancanti). Tempi osservati: 1,8–2,6 ore per
job. Se B4 non passa, si rivede il disegno con un nuovo collaudo, mai sui dati osservati.

## 6. Fit osservato

- Solo dopo: B4 passato, potenza del §3 fatta e soglia T inserita, protocollo congelato con ricevuta (testo, codice,
  ingressi, semi, approvazione, commit completo, albero pulito), revisione e via di Gianluca.
- 40 job (20 blocchi × 2 modelli) con la configurazione di B4; semi nuovi, zona proposta 36_980_000 + 1.000 · (2 · blocco +
  modello) (da 36_980_000 a 37_019_000; libera nel registro al 7/12, da registrare in un addendum al congelamento).
- Durata stimata: 40 job da circa 2–2,5 ore con 12 processi ≈ 8 ore. Finché le notti sono riservate alla verifica SFT si
  esegue di giorno (9:20–17:40) in più giornate, riprendibile per job; poi anche di notte.
- Prodotti: guadagni per blocco e totale, MCSE, stati dei job, diagnostiche di convergenza, verdetto secondo il §4.

## 7. Che cosa aggiunge

Un confronto fuori campione, con soglia fissata da una simulazione del disegno reale, fra un modello con e senza il flusso
della regione, distinto dall'associazione (R1/R2) e dalla selezione in campione (BIC). Un esito «non distinguibile» con
potenza bassa non esclude l'effetto; un esito «D3 favorito» va letto con i falsi positivi della soglia (2,5 % nominale sotto
il nullo L1).
