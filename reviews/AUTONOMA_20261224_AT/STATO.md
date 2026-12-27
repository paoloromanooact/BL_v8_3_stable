# Stato del lavoro A-T + A-L (24/12/2026)

- **24/12 ~14:05 — Claude:** via di Gianluca ad A-T e A-L («dobbiamo farle entrambe»). Compito `COMPITO.md`; script di sessione
  autonoma copiati (`avvia.sh`, `sorveglia.sh`, `codex_round.sh`). L'avvio autonomo è stato **bloccato dai permessi di Claude Code**
  e non è mai partito (nessuna unità `bl-claude-at-*`, `bl-sorveglia-at-*`). Gianluca: «lavora qui» → sessione interattiva.
- **24/12 14:08–14:13 — Claude ↔ Codex, piano:** giro 1 MODIFICO (8 punti: campioni e riferimenti di A-T, regole di decisione,
  affidabilità di P(M) e regola d'identificabilità di τ, media e prior di A-L, rumore di A-L con G2 propagato primario, calibrazione
  sotto G1 e G2, regole operative, deroga oraria di S5); correzioni applicate al COMPITO; deroga oraria di S5 e via ad A-T registrati
  nel programma § 34.2 e nello STATO della sessione del 24/12; **giro 2 ACCETTO** (restano da fissare nel protocollo: verifica
  condizionata ai coefficienti di M0, rapporto delle ampiezze di τ, tolleranza fra prior, regione del profilo (a, b); in A-L
  popolazione e pesi di T_ref, distribuzione propria per la miscela se si sceglie Jeffreys).
- **24/12 14:14–14:16 — Claude ↔ Codex, nota di Codex su D3-R e Bφ (incollata da Gianluca):** **ACCETTO**. D3: numeri esatti, con
  le precisazioni (8 = fallite esaminate su 28; D3 chiuso senza altri tentativi, riaprire è decisione di Gianluca). Bφ: riconteggio
  esatto; la frase «revisione con Claude bloccata» era superata (ACCETTO di Claude via `claude -p` di Codex alle 14:07:46).
  Congelamento formalizzato: `docs/PROTOCOL_EQ8_BPHI_GRID_R2.md` (corpo R2 identico, SHA-256 fc6d3ddf…) e ricevuta
  `reviews/PILOTA_BPHI_20261224/RICEVUTA_CONGELAMENTO_BPHI_R2.md`. Prossimo: bozza del protocollo A-T (`docs/PROTOCOL_EQ8_AT_DRAFT.md`).
- **24/12 14:20–14:26 — Claude:** Gianluca: niente scadenze per le simulazioni (S5 rilanciato senza scadenza, regola del COMPITO
  aggiornata); bozza R1 di Codex tolta dalla radice del repository MWO su sua richiesta (non tracciata; copia identica conservata in
  `reviews/PILOTA_BPHI_20261224/BOZZA_R1_CODEX_PER_CLAUDE_SPEC_BPHI_20261224.md`); orari stimati corretti con quelli reali dei file
  (anche nell'intestazione del protocollo Bφ: corpo R2 invariato, ricevuta aggiornata). A-T deve allinearsi a O3 del programma § 16
  (rilevazione e identificazione congiunte con Wilson ≥ 80 %, copertura verificata, τ solo con entrambi i coefficienti vincolati e
  intervallo chiuso lontano dai bordi). Prossimo: bozza `docs/PROTOCOL_EQ8_AT_DRAFT.md`.
- **24/12 14:31 — Claude ↔ Codex, protocollo A-T:** bozza `docs/PROTOCOL_EQ8_AT_DRAFT.md`; giro 1 MODIFICO (8 punti), giro 2
  MODIFICO (2 punti: prior primario decide la copertura di O3; «τ identificato sul dato, stima non riportabile»), **giro 3 ACCETTO
  sulla rev. 3**. Prossimo: `scripts/eq8_at_bayes.py` (selftest, prova a secco, timing a un processo mentre S5 gira), poi revisione
  del codice con Codex, poi congelamento; corsa dopo S5.
- **24/12 14:30–14:53 — Claude ↔ Codex, codice A-T:** `scripts/eq8_at_bayes.py`; selftest OK (§ 6.6 riprodotto a 1,3·10⁻¹², generatore
  identico al passo A, τ impliciti e regioni senza predittori come da Codex), timing (0,04 s per replica, 0,9 GiB per processo), prova
  a secco ridotta (`PROVA_SECCO_AT/`, con interruzione dopo la prima calibrazione, guasti inseriti e ripresa); giro 1 MODIFICO (4 punti:
  P(τ > 1 anno) e confronto § 6.6 esteso, completezza per livello e seme, calibrazioni atomiche e riuso solo se identiche, JSON senza
  NaN), **giro 2 ACCETTO**. **Congelato alle 14:53** (`docs/PROTOCOL_EQ8_AT.md`, `results/EQ8_AT/FREEZE_AT.json`, semi registrati).
  Corsa armata: unità `bl-at-corsa` (`at_attende_s5.sh`), parte a S5_DONE e lock S5 libero, 8 processi, senza scadenza; log
  `results/EQ8_AT/run.log`. Programma § 35. Prossimo: bozza del protocollo A-L.
- **24/12 15:00–15:20 — Claude ↔ Codex, programma:** su richiesta di Gianluca, programma dettagliato con calendario
  `docs/PROGRAMMA_EQ8_20261224.md` (P1 protocollo A-L → P2 codice e congelamento A-L → P3 pilota B_φ → P4 esiti S5 → P5 esiti A-T →
  P6 esiti A-L → P7 sintesi → P8 resoconto → P9 bibliografia; decisioni D0–D3). Codex MODIFICO (7 punti), **ACCETTO al giro 2**.
  Prossimo: P1.
- **24/12 pomeriggio — Claude ↔ Codex, programma rev. 3–4:** su richiesta di Gianluca integrato il programma concordato del 17/12
  («Programma per τ e le due forme», REV. 2, § 16: O1–O3 e correzioni (i)–(ii)) con tabella di stato dei suoi passi, e resa
  esplicita la verosimiglianza come estensione del 24/12: test del rapporto di verosimiglianza Λ₂₁ e Λ₁₀ calibrati, O2 e O3 per
  inversione, O1 predittivo distinto, in A-L (P1) e nel nuovo passo A-T-V (P5b, protocollo nuovo, corsa in catena dopo A-L). Codex
  MODIFICO al giro 3 (7 punti), **ACCETTO al giro 4**. Prossimo: P1 (protocollo A-L).
- **24/12 — programma rev. 5:** aggiunti in modo esplicito BIC e supporto relativo R(τ) (descrittivi) in A-L, A-T-V e nella sintesi;
  Codex, alla domanda «manca qualcosa di già concordato o richiesto da Gianluca?», **ACCETTO, nessuna mancanza**.
- **24/12 sera — programma rev. 6:** Gianluca: il programma statistico R2 concordato da Codex e Claude (§ 7, P10a–c) «devi inserirlo
  anche nel programma, ovviamente» → passo P10 nel § 2, righe P10a–c nel calendario, decisione D4 (P8 dopo P7 o dopo P10), § 35.3 del
  programma generale; file R2 e verbale nel repository. Codex MODIFICO al giro 6 (3 punti, applicati), **ACCETTO al giro 7**.
- **24/12 sera — D4 decisa da Gianluca:** «va bene questo ordine» → P8 dopo P7, P10 come addendum datato e versionato.
- **24/12 sera — programma rev. 7:** Gianluca: P10c «sì» sempre eseguito (costi e identificabilità fissano solo griglia e repliche; regione riportata anche se τ non è identificato). Codex MODIFICO al giro 8 (D4 nel § 35.3, regola di pubblicazione di τ esplicita nel § 7), **ACCETTO al giro 9**.
- **24/12 sera — Claude (interattiva): sessione autonoma per tutto il programma.** Gianluca: «è tutto automatico?» → proposta di una
  sessione autonoma unica per P1–P10 → «sì». COMPITO esteso (sezione «Programma completo P1–P10»: catena, P4 → P7, decisioni in
  `DECISIONI_PER_GIANLUCA.md`, attese, fine); `avvia.sh` unico percorso di lancio (lock prima della rotazione dei log; modi avvio,
  ripresa, rilancio, recupero con verifica dell'ID d'attesa); nuovo `attesa_ripresa.sh` (condizioni file, inattiva, riga con n0 e
  dev:inode); `sorveglia.sh` recupera le attese senza processo. Codex MODIFICO ai giri 1 (6 punti), 2 (3), 3 (2), **ACCETTO al giro
  4**; prove su copie in scratchpad superate; prova d'avvio di `claude -p` via systemd superata (nessun blocco di permessi). Nota di
  coordinamento nello STATO della sessione del 24/12 (P4 resta a lei). Sessione avviata come unità `bl-claude-at-programma`,
  sorvegliante `bl-sorveglia-at-24dic` ogni 30 minuti. **Prossimo per la sessione autonoma: P1 (protocollo A-L).**
- **24/12 16:49 — sessione autonoma (primo avvio):** letti COMPITO, programma rev. 7, C lungo, A-T, passo A. **P1 avviato.**
- **24/12 16:50–17:05 — P1, protocollo A-L:** bozza `docs/PROTOCOL_EQ8_AL_DRAFT.md` rev. 1 (riferimenti dai soli predittori: T_ref 2,5306,
  q₁ 1,3085, q₃ 2,2134 per anno; τ(20 %) 2,409, τ(30 %) 3,345 anni). Codex giro 1 **MODIFICO** (9 punti: prior di α centrato in zero;
  residui di M1 e ristima di κ/P0/Σ_obs in ogni replica; controllo numerico; O1; nulle composte per Λ₂₁ e O2; nodi esatti e verità per
  O3; calo effettivo su δ e verdetto robusto chiuso senza G2; ere con soglie proprie, Δ = 2, selftest e audit dei file; semi e costo).
  Rev. 2 scritta (reticolo di ≈ 59 verità × G1/G2 × 1000 + 1000, semi 45_600_000–45_899_999); giro 2 in corso.
- **24/12 17:05–17:25 — P1 chiuso: protocollo A-L concordato.** Codex giro 2 MODIFICO (5 punti: κ per Δ = 2 ed ere, griglia dei massimi
  con frontiere esatte e «95 % calibrato» a cascata, niente equivalenza τ = 10 ↔ sola derivata, accesso al fit, soglie provvisorie e
  controllo numerico); giro 3 MODIFICO (4 punti: stessa griglia estesa per massimo libero e vincoli, campione di controllo con soglia
  zero, insiemi di scenari, ordine fit preliminare/statistiche osservate); **giro 4 ACCETTO sulla rev. 4** di
  `docs/PROTOCOL_EQ8_AL_DRAFT.md`. Prossimo: P2, codice `scripts/eq8_al_bayes.py` (in scrittura), selftest, prova a secco e timing a un
  processo, revisione del codice, congelamento, corsa in catena dopo A-T.
- **24/12 17:30–18:30 — P2, codice A-L:** `scripts/eq8_al_bayes.py` scritto (verosimiglianza veloce con diagonalizzazione simultanea
  di (Σ_f, K) ed effetto casuale di rango 6 per le scale, ristima di κ in ogni analisi, generatori G1/G2 con verità nella sorgente,
  reticolo di 59 verità, soglie e letture, controllo numerico, osservato dopo la calibrazione, catena A-T → A-L con
  `al_attende_at.sh`). Selftest **OK** (786 s, un processo): riferimenti e τ impliciti, 247 000 semi distinti, BF = 1 con
  verosimiglianza costante, verosimiglianze veloci = calcolo diretto (tolleranza resa relativa 10⁻⁸ + 10⁻¹¹|ℓ|, perché |ℓ| arriva a
  ~10⁵ ai σ_s più piccoli: annotato nella bozza del protocollo, da far vedere a Codex), SSE = `Forms.grid_sse` su tutta la griglia
  (8·10⁻¹⁵), G1/G2 = C lungo, covarianza d'osservazione = empirica di 20 000 estrazioni (|z| ≤ 4,1), nessun file SSN aperto. In
  corso: timing a un processo, poi prova a secco ridotta e revisione del codice con Codex.
- **24/12 18:00–18:55 — P2, ottimizzazioni e prova a secco:** primo timing 10 s per analisi → (i) Cholesky 7 × 7 aumentata, (ii) finestra
  di σ_s con guardia (bordi ≥ 25 unità di log sotto il massimo di ogni nodo; uguale alla griglia intera a 10⁻¹³), (iii) τ di frontiera
  solo nella griglia estesa: ~1–2 s per analisi. Prova a secco ridotta (3 repliche per verità, `/tmp/al_work/dry1/`) completata: controllo
  numerico entro tolleranza, calibrazione scritta prima dell'osservato, accesso al fit chiuso. **Trovato:** nel G2 senza rumore M0 dà un
  calo d'ampiezza apparente (ĉ₀ ≈ 0,06; sfasamento di mezzo anno fra finestra della sorgente e intervallo polare, più accumulo) e
  l'ampiezza iniettata è amplificata, mentre δ è in buona parte riprodotto; con la regola «realizzato» assoluta ogni criterio G2 sarebbe
  chiuso → proposta a Codex (rev. 4.1, § 5): M0 nulla fisica, realizzazione come contrasto rispetto a M0, per ruolo (dinamica/ampiezza).
  In corso: revisione del codice con Codex (giro 1) e timing con risposta sintetica realistica.
- **24/12 19:00–19:30 — P2, revisione del codice:** Codex giro 1 MODIFICO (7 punti: chiavi a byte, accesso al fit, raffinamento fine
  fino a stabilità, nodi equivalenti, letture BF₁₀ per Δ = 2 ed ere, controlli della catena e lock bloccante, testo della finestra);
  accettate da Codex la regola di realizzazione per ruolo (M0 nulla fisica di G2) e le modifiche numeriche. Selftest aggiornato OK
  (1039 s; finestra uguale alla griglia intera a 2·10⁻¹³ su finestre interne). Giro 2 MODIFICO (3 punti: niente argomenti dei massimi né
  quantili di c sull'osservato prima di O2, pesi dei trapezi negli intervalli dopo O2, posizione di σ̂ coerente col massimo registrato;
  più la prova di ripresa). Correzioni applicate; prova a secco con interruzione e ripresa in corso (`/tmp/al_work/dry2*`). In parallelo:
  bozza del codice del pilota B_φ `scripts/eq8_bphi_grid_r2.py` (P3; da rivedere con Codex dopo il congelamento di A-L).
- **24/12 20:05 — P2 chiuso: A-L congelato.** Codex ACCETTO sul codice al giro 3 (dopo selftest finale OK, 1034 s); prova a secco con
  interruzione (rc 124 dopo 84 repliche) e ripresa (157 restanti, rc 0, 241 chiavi e semi distinti). Copia congelata
  `docs/PROTOCOL_EQ8_AL.md` (rev. 4.1 con intestazione), ricevuta `results/EQ8_AL/FREEZE_AL.json`, chiavi `KEYS_AL.csv`, semi
  45_600_000–45_899_999 nel registro; commit 0f9eb65. **Catena armata:** unità `bl-al-corsa` (`al_attende_at.sh`): attende «A-T terminato
  con codice N» in `at_corsa.log`; con N ≠ 0 si ferma (codice 90); con 0 lancia la corsa a 12 processi, che attende e tiene il lock S5,
  verifica S5_DONE, ricevuta e prodotti di A-T. Stato S5 (altra sessione): verità incrociate 200/900 in 9401 s, poi S5-B_r Nord; A-T parte
  a S5 finito (stima: 25/12). Prossimi: P5b (protocollo e codice A-T-V) e P3 (pilota B_φ, codice in bozza).
- **24/12 20:10–20:35 — P5b, A-T-V:** bozza `docs/PROTOCOL_EQ8_ATV_DRAFT.md` (verosimiglianza calibrata a rumore fisso con SSN 01b e aree
  09, reticolo come A-L più le nulle con famiglia di A-T, generatore E-b con eccezione dichiarata a (i), O1 non valutato). Codex giro 1
  MODIFICO (quantili per verità, cascata e nodo zero, δ/τ parametri R1, BIC su n_CR e confronto con § 6.3, semi), **giro 2 ACCETTO sulla
  rev. 2**. Codice `scripts/eq8_atv_lik.py`: selftest OK (125 s), timing 0,04–0,2 s per replica (≈ 35 min con 12 processi), prova a secco
  con interruzione e ripresa OK; script di catena `atv_attende_al.sh` (dopo A-L). Revisione del codice con Codex in corso.
- **24/12 ~20:34 — P5b chiuso: A-T-V congelato** (Codex ACCETTO sul codice al giro 2; copia congelata `docs/PROTOCOL_EQ8_ATV.md`, ricevuta
  `results/EQ8_ATV/FREEZE_ATV.json`, semi 45_900_000–46_199_999 registrati; commit e392783). **Catena completa armata:** S5 (altra
  sessione) → A-T (`bl-at-corsa`) → A-L (`bl-al-corsa`) → A-T-V (`bl-atv-corsa`), una corsa pesante alla volta, ciascuna con lock S5
  bloccante e verifica del predecessore. In corso: revisione del codice B_φ (P3) con Codex, giro 2.
- **24/12 20:30–20:40 — P3, pilota B_φ R2:** codice `scripts/eq8_bphi_grid_r2.py` (Codex MODIFICO ai giri 1–2, **ACCETTO al giro 3**);
  controlli preliminari OK (driver originale riproduce SHARP_SYNOPTIC.csv byte per byte; HARP 1028 corretto; 16/16 record coerenti per
  forme, WCS, qualità, unità e geometria). Manifest congelato alle 20:37 (`reviews/PILOTA_BPHI_20261224/MANIFEST_BPHI_R2.json`), misura
  alle 20:39 (`BPHI_R2_RESULTS.json`, un processo). **Esito descrittivo:** ciclo 24 A 7/8, B 7/8, C 4/8 (A→B nessun cambiamento; i tre
  disaccordi nascono in B→C); ciclo 25 A 6/8, B 7/8, C 6/8; A e C uguali ai valori storici; 11/11 punti comuni ovunque. Riconteggio
  indipendente di Codex in corso.
- **24/12 20:37–20:47 — P3 chiuso** (riconteggio di Codex CONFERMO; testo `reviews/PILOTA_BPHI_20261224/ESITO_BPHI_R2.md` ACCETTO al
  giro 2). **P9:** verifica mirata con le sole fonti locali (WebFetch non autorizzato in questa sessione): Fan et al. 1994 →
  «attribuzione secondaria concorde» (Jha et al. 2020 eq. 2; Stenflo & Kosovichev 2012 p. 17), testo primario non consultato; Chang e
  Worden & Harvey senza lettura mirata; correzione della formulazione su Worden & Harvey/ADAPT da applicare in P8 (Codex ACCETTO su Fan,
  MODIFICO su Worden recepito; conferma finale in corso).
- **24/12 20:48 — P9 chiuso** (Codex ACCETTO al giro 2: Fan 1994 «attribuzione secondaria concorde», correzione Worden & Harvey/ADAPT
  da applicare in P8). **Attesa registrata:** tutti i passi indipendenti sono fatti (P1, P2, P3, P5b, P9); P5 (esiti A-T), P6 (A-L), P7
  e successivi dipendono dalla catena S5 → A-T → A-L → A-T-V (S5: verità incrociate 200/900 in 9401 s alle ~20:50, poi S5-B_r Nord; stima
  fine di S5 il 25/12 in giornata, A-T ≈ 20 min, A-L ≈ 10–20 h, A-T-V ≈ 35 min). Condizioni in `ATTESA_CONDIZIONI`: fine di A-T, A-L o
  A-T-V (righe nei log di catena), unità di catena o di S5 inattive, errori in NIGHT_STATUS di S5, FERMO della sessione del 24/12.
  **Alla ripresa:** se A-T è finito con codice 0 → P5 (riconteggi di Claude e Codex delle calibrazioni A-T, § 35.1, righe D) mentre A-L
  gira; se finisce A-L → P6; se A-T-V → riconteggi; con un anello fallito → diagnosi in STATO, nessun rilancio senza ACCETTO di Codex.
  Attesa armata alle 20:48: unità `bl-claude-at-attesa-20261224_204807` (attiva); IN_ATTESA_CORSA creato. Sessione terminata in attesa.
- **25/12 06:34 — ripresa** (motivo: `bl-s5-continuo` inattiva, Result=success). S5 completato (`S5_DONE` 06:34, NIGHT_STATUS «S5
  completato fino ai riepiloghi», nessuna riga d'errore); `IN_ATTESA_CORSA` cancellato. **A-T avviata alle 06:34:53** (`bl-at-corsa`, 8
  processi, 32 000 compiti, lock S5 acquisito); `bl-al-corsa` e `bl-atv-corsa` armate in catena. P4 (esiti di S5) spetta alla sessione
  del 24/12. Prossimo: preparazione dei riconteggi di P5 mentre A-T gira.
- **25/12 06:38 — A-T terminato con codice 0** (06:34:53–06:38:48; 32 000 compiti in 210 s; calibrazioni scritte prima della
  risposta: 01b b6000631…, 09 c89cef1d…; controllo § 6.6 superato; `RUN_RECEIPT_AT.json` presente). Riconteggio indipendente di
  Claude (`riconteggio_at_claude.py` → `RICONTEGGIO_AT_CLAUDE.json`): impronte dei prodotti verificate, **0 differenze** su conteggi,
  mediane, letture, O3, lettura di τ e Brier. Esito (prior primari, condizionato ai prior e al rumore fisso): per 01b e 09, C2 e R1,
  log₁₀ BF₂₁ e BF₁₀ nella banda [−1; 1] → «evidenza non decisiva; non decidibile per potenza» (discriminazione BF₂₁ a δ = 20 %: 01b C2
  269/1000, 09 C2 54/1000; BF₁₀ sotto M1: 0/1000 in C2); falsi favori BF₂₁ ≤ 32/1000 in tutte le nulle; O3 fallito ovunque (0 repliche
  selezionate e identificate); «τ non identificato sul dato» (ampiezza con tutti i prior, mediana col prior lungo, profilo su assi o
  bordi). Riconteggio di Codex da fare.
- **25/12 06:38:53 — ANELLO FALLITO: A-L terminato con codice 1** (subito, prima di ogni calcolo): «A-L refused: forbidden input
  opened (results/EQ8_SSN/S5_LONG/run.lock)». **Diagnosi:** il gancio di audit congelato di `scripts/eq8_al_bayes.py` (`_forbidden`)
  rifiuta ogni file con «ssn» in un componente del percorso; `hold_s5_lock()` deve aprire il lock di S5, che sta in
  `results/EQ8_SSN/`. Né il selftest né le prove a secco percorrevano `hold_s5_lock()` (solo la corsa vera la chiama). Nessun prodotto
  scritto (niente `RUN_STARTED`, `RESPONSE_OPENED`, repliche): la risposta non è stata aperta. A-T-V si è fermata come previsto
  (codice 90, anello a monte fallito). A-T-V ha un gancio diverso (solo «signed» nel nome del file): non ha lo stesso difetto.
  **Proposta (da far accettare a Codex prima di ogni rilancio):** codice congelato e protocollo invariati; nuovo lanciatore
  `scripts/eq8_al_launch.py` che apre e blocca il lock di S5 **prima** di importare il modulo congelato (quindi prima del gancio), poi
  sostituisce solo `hold_s5_lock` con una funzione che restituisce lo stesso descrittore già bloccato e verifica `S5_DONE` come
  l'originale; il gancio resta attivo per ogni altra apertura. Il log del tentativo fallito si archivia (A-T-V rifiuta un `run.log`
  di A-L con «A-L refused»). Gli anelli a valle restano fermi fino all'ACCETTO.
- **25/12 06:41–06:46 — (registrato a posteriori il 27/12, dai file):** nota d'esecuzione `docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md`,
  lanciatore `scripts/eq8_al_launch.py` (SHA-256 750c7963…) e `al_rilancio.sh`; Codex **ACCETTO** sul rilancio singolo
  (`RISPOSTA_CODEX_AL_RILANCIO_R1.txt`). **A-L rilanciata alle 06:43:26** (tentativo 2, lock S5 preso dal lanciatore prima del
  gancio; log del tentativo 1 archiviato in `results/EQ8_AL/run_tentativo1_20261225_063853.log`); `bl-atv-corsa` riarmata in attesa
  di A-L. Riconteggio di A-T di Codex **CONFERMO** (`RISPOSTA_CODEX_AT_RICONTEGGIO_R1.txt`: 27 impronte, § 6.6 a 1,28·10⁻¹², conteggi,
  O3, τ, Brier). Testo del § 35.1 e riga D di A-T (`TESTO_AT_35_1_E_D.md`): Codex MODIFICO al giro 1 (4 punti, applicati),
  **ACCETTO al giro 2**; non ancora inserito nei file condivisi.
- **25/12 06:46 → 27/12 09:35 — sessione ferma per il limite d'uso settimanale di Claude** (`You've hit your weekly limit · resets
  Dec 27, 9am`); il sorvegliante l'ha rilanciata ogni ora senza esito fino al rilancio delle 09:35 del 27/12. Nel frattempo la catena
  è andata avanti da sola: **A-L terminato con codice 0 alle 22:24:34 del 25/12** (247 000 compiti, controllo numerico → procedura
  fine rieseguita su tutte le statistiche; calibrazione 38fcaa7a… scritta prima dell'osservato; `RUN_RECEIPT_AL.json` presente);
  **A-T-V avviato alle 22:25:32 e terminato con codice 0 alle 22:34:14** (calibrazione a60a14e2… prima della risposta;
  `RUN_RECEIPT_ATV.json` presente). P4 chiuso dall'altra sessione il 25/12 (riconteggi di S5 con ACCETTO di Codex, commit 4e110ed;
  quella sessione è in `FERMO_PER_DECISIONE` solo per decisioni di Gianluca estranee alla catena) → la condizione «P4 → P7» è
  soddisfatta.
- **27/12 09:35 — ripresa** (motivo: rilancio del sorvegliante dopo il limite d'uso). `IN_ATTESA_CORSA` assente; unità d'attesa
  del 24/12 non più attiva. Lettura grezza dai log (da riconteggiare, nessuna conclusione): A-L «favore apparente a M2, **non
  calibrato**», Λ₂₁ e Λ₁₀ «nessun rifiuto; non decidibile per potenza», O2 senza margine dichiarabile, «τ non identificato sul dato»;
  A-T-V: Λ₂₁ e Λ₁₀ non decidibili per potenza (09 C2: Λ₂₁ «non calibrato»), τ non identificato. **Piano:** chiudere P5 (inserimento
  del § 35.1 e della riga D sotto lock, commit), poi P6 (riconteggi di A-L di Claude e Codex, § 35.2, righe D), riconteggi di A-T-V,
  poi P7, P8, P10a–c.
- **27/12 09:37 — P5 chiuso:** testo di A-T inserito nel § 35.1 del programma della nota e riga D (sotto lock), calendario § 4 del
  programma con gli orari reali; commit 536fb93 (anche lanciatore, nota d'esecuzione, log di catena).
- **27/12 09:41 — P6, riconteggio di A-L di Claude:** `riconteggio_al_claude.py` (indipendente, legge `REPLICATES_AL_FINE.jsonl`)
  → `RICONTEGGIO_AL_CLAUDE.json`: 14 controlli superati, **0 differenze** (soglie, 59 × 2 verità, flag, O2, O3, nodi, letture, BIC,
  Brier, τ_d). Esito grezzo: BF21 osservato +1,27 ma falsi favori 613–980/1000 sotto le nulle → «favore apparente a M2, non
  calibrato»; BF10 non decisivo, non decidibile per potenza; Λ21 e Λ10 calibrati, potenza 3–25 %, M2 a δ = 20 % e 30 % non realizzati
  in G2 → non decidibili per potenza; O2 nessun margine; O3 0/1000; τ non identificato sul dato. Riconteggio di Codex avviato.
- **27/12 09:45 — P6:** riconteggio di A-L di Codex **CONFERMO** (`RISPOSTA_CODEX_AL_RICONTEGGIO_R1.txt`; in più: sotto M0 il BF₂₁
  osservato è superato in 529/1000 repliche G1 e 907/1000 G2, P(M2 | y) media sotto M0 0,79 e 0,97; contrasti dinamici G2 a δ 20/30 %
  14,25 % e 20,21 % contro minimi 15 % e 22,5 %). **Riconteggio di A-T-V di Claude** (`riconteggio_atv_claude.py` →
  `RICONTEGGIO_ATV_CLAUDE.json`): 10 controlli superati, **0 differenze**; esito: Λ₂₁ e Λ₁₀ non decidibili per potenza (09 C2: Λ₂₁ non
  calibrato, 66/1000 sotto M1 c = 0,45), **O2 «δ < 0,20 (95 % calibrato sul reticolo verificato)» in C2 per 01b e 09** (δ < 0,30 in R1)
  ma O2 non superato (potenza sotto M1 393 e 259 per mille), O3 0/1000, τ non identificato sul dato. Riconteggio di Codex di A-T-V in
  corso; bozza `TESTO_AL_ATV_35_E_D.md` (§§ 35.2, 35.4, righe D).
- **27/12 09:49 — P6 chiuso, A-T-V riconteggiato:** riconteggio di A-T-V di Codex **CONFERMO** (`RISPOSTA_CODEX_ATV_RICONTEGGIO_R1.txt`;
  in più: nodi d'inversione τ = 0,25 e 10 anni non calibrati in 09 R1). Testo dei §§ 35.2 (A-L) e 35.4 (A-T-V, nuovo) e tre righe D
  (`TESTO_AL_ATV_35_E_D.md`): Codex MODIFICO al giro 1 (2 punti: «log₁₀ BF₂₁» esplicito, frase sul confronto con C lungo come
  conclusione e non come esito dichiarato; verdetti separati per proxy nella riga D di A-T-V), **ACCETTO al giro 2**; inseriti sotto
  lock; calendario aggiornato. Prossimo: P7 (bozza `SINTESI_AT_AL.md` scritta, revisione di Codex).
- **27/12 09:50–10:00 — P7:** bozza `SINTESI_AT_AL.md`; Codex **MODIFICO** al giro 1 (6 punti: potenze separate per disegno invece di
  un intervallo generico, O2 con la formulazione concordata, campioni ARISE e Wilson per livello, diciture dei verdetti, probabilità
  osservate e condizionate con sensibilità ai prior, coperture prima e dopo selezione; conferma che P10b va eseguito); rev. 2 scritta (in
  più: coperture bayesiane di τ in A-L 19–561/1000, intervalli stretti e spostati; riga del test 5 HMI/MDI). `DECISIONI_PER_GIANLUCA.md`
  (D1, D2; D3 non attivata). P10a: richiesta a Codex della proposta di specifica (in corso). (Orari di questa sessione corretti con
  quelli reali dei file: P5 09:37, riconteggi 09:41–09:46, testo ACCETTO 09:49, commit 09:49.)
- **27/12 09:56 — P7 chiuso:** sintesi `SINTESI_AT_AL.md` rev. 2 con Codex MODIFICO ai giri 1 (6 punti) e 2 (3 punti: coperture di A-L nei
  tre scenari O3 e due selezioni distinte; ARISE 0,54–0,59; |log₁₀ BF| ≤ 0,29 riferito ai prior primari), **ACCETTO al giro 3**.
  Risposta: forme dell'eq. (8) non decidibili con nessun dato (nessun confronto calibrato decide), τ non identificato; unico esito
  calibrato nuovo: O2 di A-T-V (δ < 0,20 in C2, δ < 0,30 in R1, O2 non superato); P10b necessario. D3 non attivata; D1 e D2 in
  `DECISIONI_PER_GIANLUCA.md` (raccomandazioni: fermarsi su dinamo/D3-R3; scaletta dopo P10). Nota: una modifica puntuale del
  calendario (orari reali, 09:5x) è stata scritta senza `flock` (altra sessione ferma, nessun conflitto); le successive sotto lock.
  Prossimi: P8 (resoconto 27/12: copia datata `reports/RESOCONTO_EQ8_20261227/`, correzioni P9 già applicate, nuova sezione 6.7) e
  P10a (proposta di Codex ricevuta, `RISPOSTA_CODEX_P10A_PROPOSTA_R1.txt`; da rivedere e trasformare in protocollo).
- **27/12 10:02 — P8 consegnato:** resoconto del 27/12 in `reports/RESOCONTO_EQ8_20261227/` (copie dei file del 23/12, che restano invariati,
  aggiornate con `aggiorna_resoconto_20261227.py`, `aggiorna_sintesi_20261227.py`, `aggiorna_r2_20261227.py`): nuova sezione 6.7
  (significatività calibrata: S5, A-T, A-T-V, A-L), prima pagina, tabella del § 5, §§ 10 e 8 al passato per S5 e D3-R, correzioni P9
  (Fan 1994 «attribuzione secondaria concorde»; Worden & Harvey e Hickmann distinti). PDF con Chrome senza intestazioni: resoconto 51
  pagine (§ 6.7 a p. 12), sintesi 28. Codex MODIFICO al giro 1 (5 punti: formulazione O2 al posto di «non escluso», potenze di A-L,
  eccezione aree C2, testo del 23/12 al passato, pagine), **ACCETTO al giro 2**. Copia in `~/Desktop/RESOCONTO_BL_EQ8_27dic/` (PDF, sintesi
  P7, LEGGIMI). P10a: bozza del protocollo `docs/PROTOCOL_EQ8_P10A_DRAFT.md` rev. 1 (proposta di Codex integrata + revisione di Claude);
  Codex MODIFICO al giro 1 (7 punti: usecols esatti, interp_at di eq8_hmi_r1, MAD esplicito e S_N/S_S, ordine delle verità e semi,
  tolleranze e precisione, consegna M3/M5); rev. 2 in scrittura.
- **27/12 10:12 — P10a:** protocollo `docs/PROTOCOL_EQ8_P10A_DRAFT.md` rev. 2, Codex **ACCETTO al giro 2** (dopo un primo invio del
  giro 2 partito per errore mio sulla rev. 1, ripetuto); due correzioni redazionali applicate. Codice `scripts/eq8_p10a.py`: selftest OK
  (1,6 s; riproduce T0–T6, R7 e le memorie di A a 10⁻¹³; S_N 0,754240 e S_S 0,705850 G come Codex), timing 0,5 ms per replica (corsa ≈ 10
  min, scritto nel § 7), prova a secco `/tmp/p10a_dry1` (3 verità, semi spostati; tolleranze già fissate e non cambiate). Codex
  **MODIFICO** sul codice al giro 1 (7 punti); correzioni in corso.
- **27/12 10:16 — P10a congelato e lanciato:** Codex MODIFICO sul codice ai giri 1–2 (7 + 3 punti), **ACCETTO al giro 3**; copia congelata
  `docs/PROTOCOL_EQ8_P10A.md`, ricevuta `results/EQ8_P10A/FREEZE_P10A.json` (protocollo, proposta di Codex, codice, moduli importati,
  ingressi, verità, manifest del disegno), semi 47_830_000–47_839_999 registrati. Corsa `bl-p10a-corsa` (`p10a_corsa.sh`, un processo,
  MemoryMax 12G) avviata alle 10:16 con la macchina libera. Prossimi: riconteggi di Claude e Codex di P10a; intanto proposta del protocollo
  P10b (Claude propone, Codex rivede).
- **27/12 10:22 — P10a terminato con codice 0** (10:16:31–10:22:20; 315 blocchi; ricevuta `RUN_RECEIPT_P10A.json`). Riconteggio di Claude
  (`riconteggio_p10a_claude.py`, indipendente: SG7 dalla formula chiusa, verità, rumore e metriche riscritti) → **0 differenze**
  (primarie SG7/C2 in E0 ed E2 entro 10⁻⁹, verdetto identico, 4032 coperture). Esito: **E0 superato** (SG7 ricostruisce T e Ṫ senza errore
  del proxy); **E2: T superato, Ṫ fallito** (E 0,82–3,14 contro 0,50; larghezza 2,4–10,1 contro 2,0; 18/18) → «recupero insufficiente sotto
  il rumore di riferimento» per Ṫ; controllo di propagazione superato. Spline E di Ṫ in E2 0,49–1,87. Scala del rumore = sensibilità
  dichiarata (seconde differenze, includono evoluzione solare). Riconteggio di Codex in corso.
- **27/12 10:20 — P10b, proposta di protocollo** `docs/PROTOCOL_EQ8_P10B_DRAFT.md` rev. 1 (Claude propone): Codex **MODIFICO** al giro 1
  (8 punti: ambito e livello decisionale, conteggi esatti dei limiti simultanei, griglia e τ₂₀/τ₃₀ della versione 03 (2,9494 e 3,8859
  anni), verità di sola derivata con D = 1 + b v², M3/M5 e persistenza locale, disegno con errore del proxy esteso a M1 0,05 e 0,25,
  tabella dei semi (78 000 risposte), sequenza decisionale e controlli numerici). Rev. 2 in scrittura.
- **27/12 10:28 — P10a: riconteggio di Codex CONFERMO** (`RISPOSTA_CODEX_P10A_RICONTEGGIO_R1.txt`: rigenerate le 9 primarie C2 in E0 ed
  E2 con SG7 e spline, scarto massimo 7,1·10⁻¹⁵, 18 verdetti identici, 317 impronte, 4032 coperture): **P10a chiuso** («E0 superato; sotto
  il rumore di riferimento E2 recupero insufficiente di Ṫ; controllo di propagazione superato»; la scala del rumore è una sensibilità; il
  fallimento in E2 limita le conclusioni fisiche sulla derivata latente e quindi l'interpretazione di τ). Testo per l'addendum dopo P10b/P10c.
- **P10b, protocollo:** rev. 2 (MODIFICO al giro 2: 3 punti) → rev. 3 → **ACCETTO al giro 3** (`RISPOSTA_CODEX_P10B_PROTOCOLLO_R3.txt`; il
  primo invio del giro 3 era partito per un errore mio sul file vecchio, ripetuto). Punto chiave nuovo: il passo A documenta solo una
  sensibilità REML descrittiva del rumore, senza criterio d'adeguatezza → **l'accesso alla risposta osservata di P10b resta chiuso in ogni
  caso**; si riportano calibrazione, potenza, specificità e disegno con errore del proxy sui sintetici. Prossimo: codice `scripts/eq8_p10b.py`.
- **27/12 10:38 — P10b congelato e lanciato:** codice `scripts/eq8_p10b.py` (Codex MODIFICO ai giri 1–2: selezione del controllo numerico,
  precedenza delle decisioni, nodi obbligatori del disegno con errore del proxy, ripresa legata al congelamento e controlli delle righe;
  **ACCETTO al giro 3**); selftest OK (11 s), timing 0,016 s per risposta e 0,29 s per replica del § 4; prove a secco /tmp/p10b_dry1–4.
  Copia congelata `docs/PROTOCOL_EQ8_P10B.md`, ricevuta `results/EQ8_P10B/FREEZE_P10B.json`, semi 47_850_000–47_999_999 registrati.
  Corsa `bl-p10b-corsa` (12 processi) avviata alle 10:38. L'accesso alla risposta osservata resta chiuso in ogni caso. Prossimi:
  riconteggi di P10b; proposta di P10c (Claude propone, Codex rivede).
- **27/12 10:45 — P10b terminato con codice 0** (10:38:46–10:45:21; 76 000 risposte + 1800 repliche del disegno con errore del proxy;
  calibrazione 4c26fde7…). Esito grezzo (da riconteggiare): C2 c₂₁ = 2,810; **Λ₂₁ calibrato** (falsi positivi 22–41/2000 nelle 9 nulle, limite
  75); **potenza insufficiente** (δ = 20 %: 339/2000; δ = 30 %: 560/2000; serve ≥ 1636) → «Λ₂₁ non decidibile per il contrasto previsto:
  nessun test osservato»; Λ₁₀ calibrato, potenza 59/2000; specificità controllata (M3 15, M5 9 su 1000); sola derivata 222 e 364/1000; R1 e
  spline stessa lettura (R1: 638 e 965/2000). Controllo numerico: cambi di classificazione oltre l'1 % in 13 scenari (es. M2_c0.25_t3 4/200),
  nessuno scarto irrisolto: arresto numerico registrato a parte (la decisione per precedenza è la potenza). Disegno con errore del proxy:
  nessuna nulla con limite inferiore di Wilson > 5 % (massimo 8/200); latenti j = 38 e 50 senza M2 (τ fuori dominio).
- **P10c, proposta** `docs/PROTOCOL_EQ8_P10C_DRAFT.md` rev. 1: Codex **MODIFICO** al giro 1 (9 punti: proiezione su τ e origine, raffinamenti
  fuori griglia e continuità, scelta dei nodi delle verità, criterio di validazione mal dimensionato (500 repliche e Wilson ≥ 0,93 bocciano
  quasi sempre), selezione non circolare, dettagli del controllo del rumore, bande con statistiche d'ordine 6ª e 995ª e verità unica, P10b,
  O2 e controlli numerici). Rev. 2 da scrivere. Poi: riconteggi di P10b (Claude e Codex), codice e corsa di P10c, addendum a P7/P8, FINITO.
- **27/12 ~10:50 — P10b, riconteggio di Codex:** concorda su soglie, conteggi, limiti Clopper–Pearson e decisione (C2: «Λ₂₁ non decidibile per
  il contrasto previsto: nessun test osservato»); corregge la mia descrizione del controllo numerico: **13 scenari con almeno un cambio, 6
  oltre l'1 %** (M1 c = 0,10; M0 con famiglia; M2 (0,05; 0,25), (0,05; 5), (0,10; 2), (0,25; 3)); c₁₀ = 2,4768 (refuso mio 2,4764). Riconteggio
  di Claude: 0 differenze. **P10b chiuso** (testo nell'addendum).
- **27/12 10:59 — P10c congelato e lanciato:** protocollo rev. 4 (Codex MODIFICO ai giri 1–3, **ACCETTO al giro 4**), codice
  `scripts/eq8_p10c.py` (MODIFICO ai giri 1–2, **ACCETTO al giro 3**); griglia 46 × 43 = 1978 punti con estensioni, 1000 repliche per punto,
  bande del rumore, 9 verità di validazione, controllo d'adeguatezza del rumore nuovo (solo P10c), regione osservata letta dopo la
  calibrazione firmata. Verifica d'identificabilità a secco: τ atteso non identificato. Copia congelata `docs/PROTOCOL_EQ8_P10C.md`, ricevuta
  `results/EQ8_P10C/FREEZE_P10C.json`, semi 48_000_000–50_199_999 registrati. Corsa `bl-p10c-corsa` (12 processi, ≈ 10–15 min).
  Prossimi: riconteggi di P10c, addendum datato a P7 e P8 (P10a–c), revisione di Codex, FINITO.
- **27/12 11:16 — P10c terminato con codice 0** (10:59:33–11:16:18). Riconteggi: Claude 0 differenze (`riconteggio_p10c_claude.py`: cinque
  punti di calibrazione rifatti per intero, bande, 9000 repliche di validazione, regione osservata), Codex **CONFERMO**. Esito: regione
  calibrata (coperture 939–964/1000, limiti 0,918–0,947 ≥ 0,90); adeguatezza del rumore superata (s3 a 0,0001 dal limite inferiore di M0);
  regione osservata 1242/1978 nodi, con l'origine, che interseca entrambi gli assi, la colonna a_min/8 e le estensioni → **τ non
  identificato; tutti i τ finiti non negativi compatibili e M0 possibile**; nessuna replica selezionata in validazione; δ massimo sui nodi
  0,227 (non un limite al 95 %).
- **27/12 11:22 — addendum P10 a P7 e P8** (`ADDENDUM_P10_20261227.md`, HTML e PDF in `reports/RESOCONTO_EQ8_20261227/`): P10a completato,
  P10b fermato («non decidibile per il contrasto previsto»), P10c completato; Codex MODIFICO al giro 1 (2 punti), **ACCETTO al giro 2**; resa
  del PDF verificata; copia in `~/Desktop/RESOCONTO_BL_EQ8_27dic/` (LEGGIMI aggiornato). Programma della nota § 35.3 (esiti), riga D, titolo
  di P10 e calendario del programma del 24/12 aggiornati sotto lock.
- **27/12 11:22 — FINITO.** Tutto il programma P1–P10 è chiuso: P1–P3, P5, P5b, P6, P7, P8, P9, P10a–c (P4 dall'altra sessione). Esito
  complessivo per l'eq. (8): nessun confronto calibrato decide fra le due forme; τ non identificato; unico esito calibrato nuovo il limite O2
  di A-T-V (δ < 0,20 in C2 con SSN mensile e aree). Restano a Gianluca D1 e D2 (`DECISIONI_PER_GIANLUCA.md`); D3 non attivata. Nessuna
  corsa o attesa armata da questa sessione.
