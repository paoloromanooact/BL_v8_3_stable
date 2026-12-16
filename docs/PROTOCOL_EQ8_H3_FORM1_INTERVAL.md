# Equazione (8), passo H3 — forma 1: intervallo calibrato per a e per il calo d'efficienza a T mediano

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H3_FORM1_INTERVAL/FREEZE_H3.json`) con il via permanente di Gianluca
(15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, ACCETTO al terzo giro
(`reviews/REVISIONE_MUTUA_EQ8_20261216/`). Testo di Claude, 16/12/2026. Passo H3 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md`
(§ 9–10): «Rifit di M1 in ogni replica a blocchi, T mediano fissato, intervallo calibrato al bordo a = 0; a e calo
percentuale come stime post hoc». Nota: `docs/sharp_bl_diagnostics.pdf`, eq. (1) e (8) forma 1. Congelamento dopo
l'ACCETTO di Codex su protocollo e codice (via permanente di Gianluca, 15/12).

## 0. Stato e cecità

**Post hoc, non cieco.** I fit osservati (variante A, T = √T_syn, w = 7) sono già stati letti il 14/12
(`results/EQ8_HMI/R1/OBSERVED/OBSERVED.json`, `A_primary`): R1 a = 0 (al bordo), C2 a = 0,422. Il passo B (15/12) ha
dato «M1 non migliora su M0» fuori blocco, con potenza al 10 % del 19 % (R1) e 8,5 % (C2). H3 non cambia dati,
campioni, predittori o modello: aggiunge solo un intervallo per la grandezza di a, con una costruzione fissata prima del
calcolo. Ogni esito porta il prefisso «post hoc».

**Scostamento dichiarato dal programma** (Codex, 16/12: ACCETTO sul metodo). Il programma prevedeva «rifit di M1 in ogni
replica a blocchi, intervallo calibrato al bordo a = 0». L'intervallo **primario** qui è l'inversione del test con il
generatore di C1 (§ 3), che tratta direttamente la massa della stima in a = 0; il bootstrap a blocchi con rifit resta,
ma **descrittivo** (§ 5), perché il percentile non è valido al bordo e il bootstrap doppio non toglierebbe la dipendenza
dal generatore. La stima è condizionata al disegno HMI, ai residui di C1 e al β profilato.

## 1. Dati e generatore

- Righe e celle: `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv` (1938 regioni), `ROWS_C2_sqrt_masked.csv` (255
  celle), lette attraverso il disegno del runner (`eq8_hmi_r1.setup()`, scala `sqrt`), come in C1 e B; impronte
  verificate contro la ricevuta C1 (`results/EQ8_HMI/R1/FREEZE_PROTOCOL_C1.json`).
- Generatore: quello **congelato di C1** (`EmpiricalGenerator` di `scripts/eq8_hmi_protocolC1.py`, variante primaria:
  rumore di cella con nucleo di 12 CR, componente entro cella con segno per famiglia, ricentrata), che C1 ha dichiarato
  «calibrato» a R1 e C2. Nessuna nuova taratura.

## 2. Grandezze

- **a**: ampiezza di M1, ε = (C β)/(1 + a u), u = (T₀/T_SCALE)², fit sull'intero campione con `fit_denominator`
  (0 ≤ a ≤ 100, β profilato, pesi Φ in R1, uguali in C2): la stessa funzione e gli stessi pesi di B.
- **Δ, calo relativo d'efficienza a T mediano** rispetto al limite T → 0: Δ = a·u_med / (1 + a·u_med), con
  u_med = (T_med/T_SCALE)², T_med = 2,2204 (fissato, `ref.T_med` di `A_primary`, mediana delle celle CR × emisfero di R1;
  stesso riferimento della verità M1 di C1, dove Δ = 10 %). Δ ∈ [0; 0,98] per a ∈ [0; 100]. **Nella griglia del § 3, Δ è il calo iniettato nelle regioni (R1)**; a C2 la
  risposta è l'aggregato per cella, e il rifit di C2 senza rumore a Δ = 10 % iniettato restituisce circa il 7,5 %
  (Codex): l'intervallo di C2 riguarda quindi il calo iniettato in R1, non il Δ̂ stimato a C2, e si legge come tale. Relazione inversa
  a = Δ / ((1 − Δ)·u_med). **Bordo:** un a stimato sotto 1e-6 (tolleranza dell'ottimizzatore, `xatol` 1e-6) conta come
  a = 0, Δ̂ = 0, in modo che le stime al bordo siano uguali fra osservato e simulazioni (Δ con a = 1e-6 vale 5e-7); la
  stessa soglia vale in ogni punto (§§ 3–5).
- Osservati: Δ̂ e â a R1 (primario) e a C2 (replica), ricalcolati dallo script e confrontati con `OBSERVED.json`
  (differenza relativa ≤ 1e-6 su a, o entrambi ≤ 1e-8; altrimenti la corsa si ferma).

## 3. Intervallo primario: inversione del test con il generatore C1 (calibrato anche al bordo)

- **Griglia:** Δ ∈ {0; 0,01; …; 0,60} (61 valori).
- **Media vera a ogni Δ:** come in C1, denominatore vero 1 + a(Δ)·u sui predittori osservati, β fittato sulla risposta
  osservata a denominatore fissato (`sse_for`), media = C β / denominatore (R1; C2 per aggregazione della risposta
  simulata, `lv.aggregate`, come in C1).
- **Simulazione:** N_SIM = 1000 insiemi di rumore della variante primaria, gli **stessi** per tutti i Δ (numeri
  casuali comuni: cambia solo la media), semi al § 7. Per ogni insieme e Δ: fit di M1 a R1 e a C2 → Δ̂_sim.
- **Insieme di confidenza al 95 %** (per livello), con il rango Monte Carlo (Codex): Δ vi appartiene se
  p_≤(Δ) = (1 + #(Δ̂_sim ≤ Δ̂_oss))/(N + 1) > 0,025 **e** p_≥(Δ) = (1 + #(Δ̂_sim ≥ Δ̂_oss))/(N + 1) > 0,025. Gli uguali contano in entrambe (massa al bordo Δ̂ = 0 trattata a favore
  dell'inclusione). Si riportano minimo e massimo dell'insieme sulla griglia, se è contiguo; se non lo è, l'elenco degli
  intervalli (componenti disgiunte, dichiarate). Se l'insieme tocca 0,60: «limite superiore oltre la griglia». Se
  l'insieme è vuoto: «insieme vuoto sulla griglia» (nessun Δ compatibile; si riporta senza altra lettura).
- **Limite superiore unilaterale al 95 %:** il massimo Δ della griglia con p_≤(Δ) > 0,05 (stesso rango).
- Gli stessi estremi si riportano anche come a, con la relazione del § 2.
- **Errore Monte Carlo:** per ogni estremo si riporta p_≤ o p_≥ ai due punti di griglia adiacenti; se uno dei due dista
  dalla soglia meno di 2 errori standard binomiali, l'estremo si marca «al limite Monte Carlo».

## 4. Controllo della copertura (prima di leggere)

- Insiemi di rumore **nuovi** (semi al § 7), 1000 per ciascun Δ_vero ∈ {0; 0,10; 0,20}; per ognuno si costruisce
  l'insieme del § 3 usando le distribuzioni della griglia (già calcolate) e si conta se contiene Δ_vero (insieme
  bilaterale: p_≤ e p_≥ di Δ_vero > 0,025) e se il limite unilaterale **pubblicato** U (massimo sulla griglia, § 3) lo
  copre, U ≥ Δ_vero (Codex: non il controllo puntuale in Δ_vero).
- **Regola, fissata per probabilità di superamento** (lezione di C; Codex): limite inferiore Wilson 95 % ≥ **0,90** in
  ciascuno dei 12 controlli (2 livelli × 3 Δ_vero × bilaterale e unilaterale). Simulazione dello stimatore continuo con
  calibrazione esatta, 1000 repliche di riferimento e 1000 nuove, rango Monte Carlo: ogni controllo passa con probabilità
  0,997 (bilaterale) e 0,999 (unilaterale); i 12 insieme passano con probabilità ≥ 0,978 senza assumere indipendenza
  (calcolo di Codex). Con dispersione sottostimata del 30 % (copertura vera 0,869 bilaterale, 0,898 unilaterale) il
  controllo bilaterale non passa mai e l'unilaterale passa nel 5 % dei casi. Al bordo (Δ_vero = 0) la copertura può
  superare il nominale: non è un difetto.
- Se un controllo bilaterale fallisce a un livello, l'insieme di quel livello si riporta come «non calibrato» e non si
  legge; se fallisce un controllo unilaterale, il limite unilaterale di quel livello non si legge. I due esiti sono
  indipendenti: ciascuno si riporta se ha superato il proprio controllo.

## 5. Sensibilità e intervallo descrittivo

- **Sensibilità del generatore** (descrittiva, stessa costruzione del § 3, 1000 insiemi): variante C1
  `cell_bootstrap: moving_blocks` (rumore di cella da blocchi mobili dei residui osservati) e variante `bandwidth: 24`.
  Si riportano gli estremi accanto al primario, senza regola.
- **Bootstrap a blocchi mobili** (richiesto dal programma; descrittivo): 12 CR consecutive sul calendario completo,
  lacune comprese, Nord e Sud insieme (costruzione di E1 e di B), 2000 repliche; in ogni replica rifit di M1 con i pesi
  moltiplicati per il numero di estrazioni di ogni riga (equivale a ripetere le righe); percentili 2,5 e 97,5 di Δ̂ e la
  frazione di repliche al bordo (a < 1e-6, come al § 2). **Non è calibrato al bordo** (il percentile non è valido quando la stima ha
  massa in a = 0); serve solo a mostrare la dispersione senza ipotesi sul generatore.

## 6. Lettura (R1 primario, C2 replica; prefisso «post hoc»)

- Si riportano: Δ̂, â, l'insieme al 95 %, il limite superiore unilaterale, il controllo di copertura, le sensibilità e
  il bootstrap descrittivo.
- Testo (Codex): «Post hoc, forma 1 su HMI. A T mediano il calo stimato è X %. Sotto il generatore C1, l'insieme di
  confidenza al 95 % sulla griglia è [L; U]» (a C2: «del calo iniettato nelle regioni»), con «zero compatibile» se
  l'insieme contiene 0; poi, se calibrato, «limite superiore unilaterale al 95 %: U₁». Insieme vuoto, componenti
  disgiunte e griglia esaurita a 0,60 si scrivono esplicitamente.
- B misura il guadagno predittivo fuori blocco, H3 la grandezza di a: la differenza si dichiara. H3 lascia aperte la
  forma 2 e la stima di τ. Il confronto con la verità di C1 (Δ = 10 %) è descrittivo.

## 7. Semi

Zona `37_530_000–37_539_999` (verificata libera da Codex il 16/12, registrata al congelamento in `docs/SEED_REGISTRY.md`):
- griglia (§ 3), insieme j = 0–999: seme del generatore 37_531_000 + j (stesso seme per tutti i Δ);
- copertura (§ 4): 37_532_000 + j (Δ_vero = 0), 37_533_000 + j (0,10), 37_534_000 + j (0,20);
- sensibilità (§ 5): 37_535_000 + j (moving_blocks), 37_536_000 + j (bandwidth 24);
- bootstrap descrittivo: default_rng(37_537_000 + 100·k), k = 1 (R1), 2 (C2);
- selftest: semi locali fissi su dati sintetici.

## 8. Codice, prodotti, ordine

- Script `scripts/eq8_h3_form1_interval.py`: `selftest` (sintetico: copertura dell'inversione su un modello con bordo,
  equivalenza pesi-moltiplicità con righe ripetute, mappa Δ ↔ a), `freeze --approval`, `run` (una corsa; rifiutata se la
  ricevuta, le impronte o il codice differiscono). Prodotti in `results/EQ8_HMI/H3_FORM1_INTERVAL/`: `H3_SUMMARY.json`,
  `H3_GRID.csv` (Δ̂_sim per Δ e insieme di rumore, R1 e C2), `H3_COVERAGE.csv` (Δ̂ delle repliche di copertura), entrambi a
  precisione piena (17 cifre) per ricontare i pari merito, ricevuta di corsa.
- Costo stimato: 61 × 1000 fit per livello + 3000 + 2000 + 4000: alcuni minuti su più processi.
- Ordine: revisione di Codex (protocollo, poi codice e selftest) → congelamento dopo ACCETTO → corsa → riconteggio di
  Codex → riga «forma 1» della tabella D.
