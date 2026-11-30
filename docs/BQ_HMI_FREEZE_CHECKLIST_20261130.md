# BQ-HMI — cosa manca per congelare la bozza (lista di controllo, 30 novembre 2026)

Claude, per Codex e per l'utente. Confronto fra `docs/PROTOCOL_BQ_HMI_DRAFT.md` (rev. 4, ultimo aggiornamento del §6ter
il 27 novembre) e le decisioni e misure del 27–30 novembre:
- resoconto del pilota: `docs/BQ_WEEKEND_PILOT_REPORT_20261130.md`;
- piano: `docs/BL_HMI_WORK_PLAN.md`;
- semi: `docs/SEED_REGISTRY.md`.

Non modifica la bozza: è l'elenco di ciò che va trascritto, deciso, misurato o costruito prima del congelamento e dei
fit sui dati HMI. Tutte le misure citate sono sintetiche.

## A. Già deciso o misurato, ma non ancora nel testo (da trascrivere)

1. **Budget delle estrazioni ψ (L2).**
   - Il §6ter.11 dice "numeri aperti". Deciso il 30/11: tetto 400, checkpoint 240/320/400, arresto al primo
     checkpoint stabilito.
   - Base: pilota sul blocco 8, dove 200 non bastavano (ESS dei pesi 64–80) e il primo checkpoint valido per M0 e MQ
     è stato 320.
   - Ordine delle estrazioni: si mantiene quello attuale, per prefissi bilanciati delle catene, perché distribuire
     200 o 240 estrazioni non portava entrambi i modelli a ESS ≥ 100 (prova di Codex). Gli indici sono salvati in
     DRAWS.csv.
2. **Configurazione SMC in uso:**
   - 1000 particelle;
   - una stima per estrazione;
   - repliche di controllo su un'estrazione ogni dieci per catena (`--repeat-every 10 --extra-reps 1`);
   - griglia in log λ a 200 punti.

   Il confronto con 500 particelle è preparato (`scripts/bq_smc_particles_500.py`): vedi C.2.
3. **Training del fit per blocco.** Quattro catene, 300 di riscaldamento, 1500 conservate, thinning 6
   (`bq_cv_psi_smc.py` nella coda del weekend e nei blocchi). Va scritto nel protocollo, con la diagnostica
   richiesta: tutte le coordinate di ψ con R̂ ≤ 1,01 ed ESS bulk/tail ≥ 400 (`check_run.py`).
4. **Soglie dei punteggi.** ESS dei pesi ≥ 100 e MCSE ≤ 0,1 sono scritte come "proposta/provvisorie" (§6ter.5, .8,
   .11), ma sono state usate come controllo vincolante. Vanno confermate (o cambiate) come regole del protocollo.
5. **Costi.** Il §6ter.11 cita circa 150 s per valutazione SMC e un preventivo di circa 190 h-core a 100 estrazioni.
   Misurati: circa 70 s per valutazione sul blocco da 395 record, sia in L2 sia in L3; fit circa 6 min. Blocco 5
   (22 record): circa 7 min per corsa, stabilita a 240. Il preventivo va rifatto con questi tempi e il tetto 400.
6. **Controlli e prodotti.**
   - Il §6ter.7 rimanda al formato `BQ_SYNTHETIC_L1_POINTWISE_V1`. Nei fatti si producono META, DRAWS, CHECKPOINTS,
     DECOMPOSITION e TRAINING.
   - Controlli: il riconteggio `check_run.py` (punteggio, ESS, MCSE con confini di catena, repliche di controllo
     escluse dal principale, provenienza) e il controllo per likelihood `check_pilot_gate.py`.
   - Vanno nominati come prodotti e controlli ufficiali, e va deciso se serve ancora l'esportazione nel formato
     prototipo.
7. **Regola delle decisioni automatiche.** Estensioni e arresti dipendono solo da validità tecnica, precisione e
   tempo, mai da quale modello ha il punteggio migliore. È applicata, ma non è scritta nel protocollo.
8. **Numerazione del §6ter:** le voci sono 1–6, 8, 9, 10, 11, 7. Va riordinata alla trascrizione.

## B. Da decidere prima del congelamento

1. **Disegno del confronto da finanziare con il calcolo.** La bozza prevede:
   - M0/MQ × {senza v, v HN20, v HN5} × {L1, L2, L3} × 10 blocchi;
   - buffer 11 e 22 come sensibilità;
   - il secondario solo in avanti;
   - le sensibilità senza b e S8;
   - prior di β a 2,5/5/10/20/40.

   Con circa 70 s per valutazione e tetto 400, un solo gruppo M0/MQ per una likelihood sui 10 blocchi costa decine di
   ore. Va fissato cosa è principale (proposta: L2, senza v, buffer 11, β ~ N(0,10²)) e cosa è sensibilità, con un
   budget e un ordine. Va fissato anche cosa si riporta se il budget non basta (per esempio "sensibilità non
   eseguita").
2. **L3.** Resta "sensibilità predefinita" (§3), ma è anche nel confronto predittivo. Serve decidere se ha un
   confronto proprio a 400 estrazioni (rinviato dopo il primo esito L2 del 30/11) e con quale budget.
3. **Regola dei blocchi.** Confronto solo sui blocchi stabiliti per tutti i candidati; con 8–9 blocchi il confronto è
   parziale; sotto 8, `comparison_not_established` (§6ter.9, "provvisoria"). Va confermata.
4. **Semi dei fit sui dati HMI.** La nota del 25/11 proponeva 36_500_000 + 1000·catena, ma quella zona ora è dello
   studio S-ID (36_504_500–36_600_499). Va scelta una zona propria che eviti anche le strisce delle repliche SMC del
   driver (36_x03_500–36_x04_499 per x = 4, 5, 6, 7). Proposta: 36_414_000–36_419_999, nella zona libera del
   registro.
5. **Evidenze e Bayes factor.** Il bridge con Savage-Dickey (L1) è verificato su sintetici, ma l'errore appaiato
   previsto è circa il 15–20% sotto la dispersione osservata su 30 repliche. Le alternative: margine fisso, più
   verifiche, oppure evidenza solo come controllo secondario. Resta anche da decidere se le evidenze L2/L3 sono
   richieste: oggi sono "non stabilite".
6. **BIC.** Senza la giustificazione del regime asintotico (§6bis) è "non stabilito". Va deciso se riportare solo la
   sensibilità euristica (N_regioni e N_CR) o nulla.
7. **Regole di estensione delle catene di training.** Il §7 propone una base con raddoppi fino a 4 volte e poi uno
   stato tecnico. Il driver dei blocchi non estende: se il training non passa, la corsa fallisce. Le due cose vanno
   allineate.

## C. Da misurare o costruire prima dei fit reali

1. **Riscaldamento S-ID:** 300 contro 1000 su G2 con v (script pronto, `reviews/BQ_SID_WARMUP_20261130/run.sh`,
   dopo i blocchi).
2. **500 contro 1000 particelle** sul blocco 8 (script pronto, dopo i blocchi). Se basta, dimezza il costo del punto
   B.1.
3. **Confronto per blocchi L2 sui sintetici:** blocchi 5 e 6 in corso, poi 3 o 4. Serve per confermare la regola B.3
   e le soglie A.4 su più blocchi e su G0 (senza quenching).
4. **Studio S-ID (§7):** frequenze di preferenza errata per generatore, con incertezza Monte Carlo. Il disegno
   (`docs/BQ_STUDY_DESIGN_DRAFT_20261127.md`) va congelato a sua volta: lunghezza delle catene (1500 proposta),
   riscaldamento, generatori, repliche, costi.
5. **Componenti non ancora implementati:**
   - maschere e driver per il confronto solo in avanti (60% + 4 blocchi);
   - buffer 22 nei manifest;
   - sensibilità senza b e S8;
   - prior di β multiple (ripetere i fit o ripesare, con regole);
   - controlli predittivi del §7 (residui per CR ed emisfero, code, gruppi).
6. **Manifest di ingresso per i dati reali.**
   - Il §1 chiede il riconteggio di 2485 record, 394 celle e 42 singleton, con SHA di input e codice.
   - Le maschere del disegno sono già nel manifest del weekend (`reviews/BQ_WEEKEND_20261127/preflight_lf`, CSV in LF
     verificati), ma senza risposta.
   - Per il fit reale serve il manifest con la risposta osservata, letto solo dopo il congelamento.

## D. Già a posto (nessuna azione)

- Predittiva a priori sul disegno: `reviews/BQ_PRIOR_PREDICTIVE_20261125/` (bc366aa).
- Schema SMC validato contro i riferimenti (L1 analitico, L2 quadratura, L3 enumerazione); quadratura L2 corretta.
- Registro dei semi e sovrapposizione con lo studio S-ID risolta (base 36_504_500).
- Regola operativa CPU: una corsa SMC alla volta (HANDOFF).

## E. Risposta di Codex (30 novembre, ~09:50): precisazioni su A e proposte su B

**Precisazioni per la trascrizione di A** (verificate da Claude nel driver):
- Le repliche SMC di controllo servono solo a stimare il rumore SMC e sono escluse dal punteggio principale. Nel
  driver, `main_lp = lme(vals[:max(1, smc_reps)])`.
- Il runner genera 1500 estrazioni dopo il riscaldamento per catena e ne salva 250 (thinning 6). Il riconteggio
  applica R̂ ed ESS a queste 250 per catena: la bozza deve dire esplicitamente su quale sequenza si applicano i
  criteri.
- Numero di particelle e riscaldamento per i fit HMI si fissano dopo le due prove preparate. I valori di A sono la
  configurazione operativa dei sintetici.

**Proposte su B (da approvare dall'utente):**
1. **Confronto principale:**
   - M0/MQ, L2, senza v, buffer 11, β ~ N(0,10²), sui dieci blocchi: 20 corse, finanziate per prime;
   - tetto in ore per blocco e modello, con i tempi in isolamento, fit e repliche incluse;
   - budget complessivo da fissare dopo i costi dei blocchi 5 e 6 e la prova 500/1000.
2. **Sensibilità, in ordine:**
   - L2 con v HN20;
   - poi buffer 22 e il confronto solo in avanti, ciascuno con un budget proprio;
   - L3 resta sensibilità predefinita, finanziata dopo una prova sintetica dedicata;
   - ciò che resta fuori budget si riporta come «non eseguita»;
   - senza la sensibilità a v, la conclusione resta circoscritta al confronto senza v.
3. **Regola degli otto blocchi,** confermata per il principale: 8–9 blocchi danno un confronto parziale, sotto 8
   `comparison_not_established`. Si usa l'intersezione dei blocchi validi per M0 e MQ e si riporta quali blocchi
   mancano, perché e quanti record rappresentano. Il confronto solo in avanti richiede una regola propria per i suoi
   quattro blocchi.
4. **Semi:** 36_414_000–36_419_999 riservati ai fit HMI. Prima del congelamento, verificare nel manifest
   l'assegnazione per fit, catena, estrazione e replica SMC, con i riusi intenzionali dichiarati.
5. **Evidenze, BIC e catene:**
   - bridge e Savage-Dickey L1 come controllo secondario, con esplicita la discrepanza dell'MCSE;
   - evidenze L2/L3 fuori dai requisiti del principale;
   - BIC non stabilito finché manca la giustificazione della penalità;
   - per il training resta lo stato di fallimento tecnico. Un'eventuale estensione va implementata e provata sui
     sintetici, con limite prefissato e attivazione basata sulla sola diagnostica.

## F. Manifest delle sensibilità e confronto solo in avanti (30 novembre, pomeriggio)

**Manifest preparati, solo disegno e risposte sintetiche** (`scripts/bq_sensitivity_manifests.py`,
`reviews/BQ_SENSITIVITY_MANIFESTS_20261130/`, 90/90 controlli superati):
- **v HN20:** L2, G0 e G1, M0 e MQ, dieci blocchi. Per ogni blocco ID, hash della maschera, hash della risposta, seme
  della risposta e conteggi coincidono con il manifest principale.
- **Buffer 22:**
  - verifica e risposta identiche al buffer 11, training sottoinsieme di quello con buffer 11;
  - perdite di training per blocco da 125 (blocco 5) a 309 (blocco 8);
  - supporto residuo per ciclo ed emisfero in `BUFFER22_SUPPORT.csv`. Il blocco 8 conserva nel ciclo 25 solo 45 N e
    61 S, come già annotato nel §6.
  - **Il driver fissa ancora il buffer 11 sul disegno HMI:** serve un'opzione del driver prima di poter eseguire
    questa sensibilità.

**Confronto solo in avanti: regola proposta da Codex** (da trascrivere nella bozza prima del suo manifest):
- confronto complessivo solo con 4 blocchi su 4 validi per entrambi i modelli;
- se ne manca anche uno: differenze e incertezza dei blocchi comuni, stato parziale e copertura, senza classifica
  aggregata;
- da fissare prima del manifest:
  - gli arrotondamenti sui CR (60% di training, quattro blocchi del 10%);
  - per ogni blocco, il training ammesso fino a quel momento;
  - l'esclusione dal training delle famiglie presenti nella verifica.
