# Vantaggio predittivo del flusso fuori campione: D3 contro D1 con validazione incrociata temporale a 30 blocchi (HMI)

Stato: **bozza**, 9 dicembre 2026, Claude. Sostituisce la bozza a 20 blocchi (`docs/PROTOCOL_BQ_D_CV20_DRAFT.md`), sospesa
perché il collaudo B4 a 20 blocchi non è passato (19/20: il blocco 16, 211 record, non stabilisce il punteggio SMC;
`reviews/BQ_D_CV20_B4_REVIEW_20261207/ESITO_B4_20261207.md`). Passaggio a 30 blocchi concordato con Codex e Gianluca il 9/12
(`reviews/NOTE_CODEX/B4_30_BLOCCHI_PROPOSTA_PER_CODEX.txt`). Nessun tilt osservato letto per questa bozza. Da completare con
la soglia T (§4) dopo la potenza a 30 blocchi (§3), da rivedere con Codex, da congelare con il via di Gianluca. Pilastro:
quenching e dipendenza del tilt dal flusso; distinto da R1/R2 (associazione) e dal BIC di BQ-D (selezione), che restano
come sono.

**Non cieca:** sono noti i fit L1 osservati di BQ-D (D1, D3: ΔBIC, β_l = 9,48 ± 3,34), R1/R2 (+2,18° ± 0,95° a 16° per
decade), A3 a dieci blocchi (4 coppie complete su 10, nessun verdetto), la potenza economica a cinque blocchi (65 % sopra 2 nat
con l'effetto stimato), gli esiti tecnici dei collaudi B4 a 20 e a 30 blocchi (tempi, convergenza; solo risposte sintetiche)
e la potenza a 30 blocchi del §3 (solo sintetici). È una nuova partizione dello stesso archivio, non una verifica
indipendente.

## 1. Domanda e modelli

Aggiungere il flusso P1 della regione (D3) migliora la previsione del tilt in periodi lasciati fuori dal fit, rispetto a
latitudine, pendenze ciclo × emisfero e attività emisferica (D1)? Modelli di BQ-D (`bq_d_appendix.bayes_design`: prior
k ~ N(0, 40²), β ~ N(0, 10²)), verosimiglianza L2 (residui t4), macchina di A3 (`bq_d_a3.evaluate_block`) invariata.

## 2. Disegno

- Campione S di BQ (2.485 record, chiavi `bq_design.design_frame()`, SHA-256 d3e622ee…); 30 blocchi contigui di rotazioni
  (`bq_cv.cv_blocks(n_t, 30)`), margine di 11 CR per lato, famiglie del blocco di verifica escluse dal suo training
  (`bq_cv.cv_masks`). Verifica da 3 a 145 record per blocco, training da 1.946 a 2.452 (`scripts/bq_d_cv30_b4.py --plan`).
- I blocchi molto piccoli contano poco nel guadagno totale e si riportano comunque uno per uno.
- Le 246 HARP delle famiglie riservate sono già entrate in `noise_params` e in BQ-D: restano nel campione e non sono una
  verifica indipendente.

## 3. Potenza a 30 blocchi (prima di fissare la soglia)

- `scripts/bq_d_cv5_power.py --blocks 30` (semi 37_110_000…, `docs/SEED_REGISTRY_ADDENDUM_20261209_CV30.md`), da sola, dopo
  il collaudo B4-30 (notte 9→10 dicembre): verità = fit L1 osservato D3 con β_l moltiplicato per k ∈ {0, 1, 2, 3}; per blocco
  ψ al massimo della verosimiglianza marginale del training; punteggio esatto log p(y_verifica | y_training, ψ̂); guadagno
  G = somma sui blocchi di D3 − D1; 200 repliche per k.
- Riconteggio indipendente prima di usare la soglia (`reviews/BQ_D_CV30_B4_TOOLS/verifica_potenza.py`, Codex): 800 repliche
  attese, nessun duplicato, semi coerenti; senza le 800 repliche la soglia resta sospesa e il fit osservato non parte.
- Si riportano: distribuzione di G sotto il nullo (k = 0) con quantili 0,95 / 0,975 / 0,99; potenza per k = 1, 2, 3 alla
  soglia T del §4; repliche incomplete.
- Limiti dichiarati: verità gaussiana (L1) mentre i dati hanno code più pesanti; ψ al massimo invece della posteriore;
  nessun errore Monte Carlo dello SMC. La potenza del metodo L2 non è misurata: se ne tiene conto nella lettura.
- Se la potenza a k = 1 risulta sotto il 50 %, la lettura di un esito «non distinguibile» dichiara esplicitamente la
  bassa sensibilità (nessuna esclusione dell'effetto stimato).

## 4. Regola di decisione (fissata prima del fit osservato)

- Misura principale: G = Σ_blocchi [S(D3) − S(D1)] in nat, con i punteggi SMC L2 all'ultimo checkpoint di ogni blocco;
  guadagni per blocco riportati separatamente.
- **Soglia T:** quantile 0,975 di G sotto il nullo della simulazione del §3, arrotondato per eccesso al mezzo nat.
  **[Valore da inserire dopo la corsa e il riconteggio del §3, prima del congelamento.]**
- Errore Monte Carlo: MCSE_G = radice della somma dei quadrati degli MCSE dei punteggi dei 60 job.
- Verdetti: «D3 favorito» se G > T **e** G > 2 · MCSE_G; «D1 favorito» se G < −T e G < −2 · MCSE_G; altrimenti «non
  distinguibile». Con anche una sola coppia incompleta (D1 o D3 non `established` nello stesso blocco): esito
  **inconclusivo**, nessun verdetto; si riportano i guadagni dei blocchi completi solo come descrizione.

## 5. Collaudo B4 a 30 blocchi su sintetici

`scripts/bq_d_cv30_b4.py`: la stessa replica sintetica L2 (t4) del B4 a 20 blocchi (seme 36_859_000); `bq_d_a3.evaluate_block`
invariato con `Config(keep = 3000)` e 500 particelle; criteri invariati (R̂ ≤ 1,01, ESS bulk e tail ≥ 400, MCSE del punteggio
≤ 0,1, ESS dei pesi ≥ 100); semi 37_020_000 + 1.000 · (2 · blocco + modello). Pilota del 9/12 (blocchi 7, 23, 25, 27): **4/4**,
46–51 minuti per job, ESS dei pesi 107–144 (margine sottile). Collaudo completo nella notte 9→10. **Passa solo con 30/30
coppie complete.** Se non passa, si rivede il disegno con un nuovo collaudo, mai sui dati osservati.

## 6. Fit osservato

- Solo dopo: B4-30 passato (30/30), potenza del §3 completa e riconteggiata, soglia T inserita, revisione con Codex,
  protocollo congelato con ricevuta e via di Gianluca.
- Script `scripts/bq_d_cv30_observed.py` (selftest 16/16, nessun tilt letto senza ricevuta; le cinque dipendenze del lettore,
  `bq_design`, `p2d`, `p2f_pilot`, `provenance` e `run_p2`, si caricano prima del cancello e quindi sono nell'impronta; dopo la
  lettura un modulo non impronta ferma il job prima di creare la cartella dei risultati): 60 job (30 blocchi × 2 modelli)
  con la configurazione di B4-30; semi 37_130_000 + 1.000 · (2 · blocco + modello), zona 37_130_000–37_189_999 (flussi
  disgiunti da B4-20, B4-30 e dalle potenze, verificato da `--plan`; da registrare in un addendum al congelamento).
- Ricevuta `docs/PROTOCOL_BQ_D_CV30_FREEZE.json`: SHA-256 del testo congelato (`docs/PROTOCOL_BQ_D_CV30.md`), dei file che
  costruiscono disegno e risposta (catalogo P1 `results/P1/P1_SBL_CATALOG_BY_HARP.csv` e SILSO emisferico
  `ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv`; Codex 9/12) e di ogni modulo
  del repository caricato, compreso `python/sharpbl/bq_observed.py` che viene importato dopo il controllo, base dei
  semi, soglia T, approvazione, commit di congelamento completo antenato di HEAD che
  contiene il testo, albero tracciato pulito. Il tilt osservato si legge solo dentro `--job`, dopo i cancelli; i job
  osservati girano solo fra le 18:00 e le 9:00.
- Durata stimata dal pilota: circa 0,8 ore per job, 60 job con 12 processi ≈ 4–5 ore: una notte.
- Prodotti: guadagni per blocco e totale, MCSE, stati dei job, diagnostiche di convergenza, verdetto secondo il §4
  (`--summarize`).

## 7. Che cosa aggiunge

Un confronto fuori campione, con soglia fissata da una simulazione del disegno reale, fra un modello con e senza il flusso
della regione, distinto dall'associazione (R1/R2) e dalla selezione in campione (BIC). Un esito «non distinguibile» con
potenza bassa non esclude l'effetto; un esito «D3 favorito» va letto con i falsi positivi della soglia (2,5 % nominale sotto
il nullo L1).
