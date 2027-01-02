# Stato della sessione autonoma L (programma L, quenching dinamico locale)

- **28/12 ~16:50 — preparazione (Claude interattivo).** Cartella creata su richiesta di Gianluca («fai un programma che giri in
  automatico e nel quale vi revisionate mutuamente»). Stato del programma al passaggio: L0 chiuso (ESITO_L0.md, CONFERMO di Codex);
  L1 rev. 2 ACCETTO di Codex; L2 rev. 2 concordata (giro 2), manca il pilota di costo; un sotto-agente della sessione interattiva sta
  scrivendo `scripts/local_dq_l14.py` e il pilota, rapporto atteso in `reviews/QUENCHING_LOCALE_20261228/PILOTA_COSTO_REPORT.md`.
  Download a 3 ore in corso (`bl-download-3h`). P11 in pausa. COMPITO.md rivisto da Codex prima dell'avvio (vedi sotto).
- **28/12 16:40 — COMPITO ACCETTO di Codex al giro 4** (giri 1–3 MODIFICO: cecità L4, consegna del pilota, commit con percorsi espliciti e push separato, scadenze legate all'ID, uscita delle attese superate; risposte in `reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_CODEX_COMPITO_L_R1…R4.txt`). Avvio: timer bl-sorveglia-l, poi `avvia.sh avvio`.
- **28/12 16:41 — L-0 (sessione autonoma, primo avvio).** Timer `bl-sorveglia-l` attivo (prossimo tick 16:50). Rapporto del pilota
  assente; il produttore è ancora attivo (processo `tune.py` che importa `local_dq_l14`, scritture in `scripts/local_dq_l14.py` e
  `/tmp/claude-1004/l2_pilot/` alle 16:38; `PILOTA_RILASCIATO` assente) → nessuna presa in carico. Attesa armata
  `bl-claude-l-attesa-20261228_164101` (condizioni: `file …/PILOTA_COSTO_REPORT.md`, `file …/PILOTA_RILASCIATO`; recupero
  temporizzato a 3 h `…-tempo.timer`, scadenza in `ATTESA_SCADENZA`), entrambe attive. Download a 3 ore attivo (batch 30/2970,
  0,89 GB alle 16:39). Carico 1,8; memoria disponibile 13 GB. Alla ripresa: L-1 (revisione del rapporto e del codice del pilota).
- **28/12 ~16:58 — nota della sessione interattiva:** Gianluca ha chiesto la diagnostica L0-A1 (R con finestre che saltano le ore 06/18 TAI). La conduce la sessione interattiva con Codex (`docs/PROTOCOL_LOCAL_DQ_L0A1_DRAFT.md`, prompt `codex/PROMPT_CODEX_L0A1_R*.txt`); la sessione autonoma non la tocca. Proposto a Codex di usarne l'esito come termine di confronto per il realismo del generatore geometrico di L2 prima del congelamento di L2.
- **28/12 ~17:00 — aggiunta concordata con Codex (giro 1 di L0-A1):** nuovo paragrafo «L0-A1» nel COMPITO prima di L-2 e confronto di realismo del generatore in L2 § 2 (descrittivo, non soglia). Rapporto atteso `reviews/QUENCHING_LOCALE_20261228/ESITO_L0A1.md` dalla sessione interattiva.
- **28/12 17:05 — L0-A1 chiuso (sessione interattiva):** esito `reviews/QUENCHING_LOCALE_20261228/ESITO_L0A1.md` (CONFERMO di Codex): R USFLUX mediana 0,81 crescita (641 HARP), 0,69 decadimento (1 300); pendenza max relativa 64 e 26 %/giorno. Disponibile per il confronto di realismo di L2 § 2 prima del congelamento.
- **28/12 17:58 — ripresa (attesa `bl-claude-l-attesa-20261228_164101`, condizione: rapporto del pilota pubblicato).** Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`; fermato il timer di recupero superato. Nessun processo `local_dq_l14` attivo: il
  produttore ha consegnato (rapporto `PILOTA_COSTO_REPORT.md` 17:57, codice SHA-256 `f775974b…3cec0`, uscite in
  `/tmp/claude-1004/l2_pilot/`). Selftest rieseguito da Claude: 12/12 OK. Download a 3 ore attivo (batch 89/2970, 3,33 GB).
  Carico 0,7, 15 GB disponibili.
- **L-1, revisione di Claude del pilota (punti principali).** (1) **Il tetto di 48 h non è raggiungibile**: un solo nullo
  geometrico (calibrazione 200×5 + verifica 1000) costa ≈ 153 h di parete; minimo ≈ 257–334 h; programma completo ≈ 1170 h. Il
  costo è al 97 % nei pixel (≈ 12 ms/mappa a processo singolo, saturazione oltre 4 processi). (2) L'iniezione con il livello
  assegnato μ attenua Δ di circa metà (Δ̂ 8–12 per Δ = 20 %); il nullo nominale dà Δ̂ entro ±1 punto. (3) Il nullo geometrico
  produce Δ_crescita fino a +11 punti: la simmetria fra rami rischia «non calibrato». (4) Rumore: sd(z) 1,14–1,41, code dai
  salti del massimo e del bordo. Prossimo passo: giro PILOTA_R1 con Codex e prova di ottimizzazione del percorso dei pixel.
- **28/12 18:02 — giro PILOTA_R1 di Codex: MODIFICO** (`codex/RISPOSTA_CODEX_PILOTA_R1.txt`): P1 ottimizzazione con tolleranze
  di equivalenza |Δ| ≤ 1e-8 + 1e-6|x| e interi identici, niente misura BL pulita in calibrazione, benchmark sul disegno intero a 4
  processi, scenari più avversi per primi; P2 μ_ir primario = media firmata di e pulito rimisurato per HARP–ramo (μ assegnato
  come sensibilità); P3 taratura del rumore con griglia (k_ε, edge_sd) prefissata e conferma 0,90–1,10 su HARP distinti; P4
  copula gaussiana per Joy, pendenza 16,05°; P5 ACCETTO (T_ref solo N/S); P6 B = 1000 in L2 con confronto a 2000; P7 R sintetico
  indisponibile, confronto parziale Σ|B_r| contro USFLUX alle 12 TAI; P8 ACCETTO. Revisione di Claude: testi coerenti fra loro e
  con L2; li adotto. Codex raccomanda di mantenere i 7 nulli e un nuovo tetto deciso da Gianluca → **D-L2-1** scritta in
  `DECISIONI_PER_GIANLUCA.md` (raccomandazione A). Prova di Claude del percorso veloce: misura 2,3× più rapida (11,1 → 4,9
  ms/mappa), interi identici, scarti relativi ≤ 6e-11; float32 scartato (T′ 9e-5). Si procede con il lavoro indipendente.
- **28/12 18:20 — P1, percorso veloce dei pixel.** In `scripts/local_dq_l14.py`: percorso numpy veloce (`run_sequence_fast`) e
  percorso numba (`run_sequence_nb`, kernel nel nuovo `scripts/local_dq_l14_kernels.py`; numba 0.68.1 per ora solo in
  `/tmp/claude-1004/numba_pkgs`, nessuna modifica al `.venv`). Verifica di equivalenza a tre vie (`--equiv`, 6 casi prefissati,
  40 HARP, pulita + 2 perturbazioni, inclusi 2 casi vicini alle soglie e la griglia reale): **PASSED**, interi e mancanti
  identici, scarti entro 1e-8 + 1e-6|x|. Throughput (versioni-mappa/s): numpy 111/240/200 a 1/4/8 processi (satura); numba
  123/456/692/678 a 1/4/8/12. Preventivo provvisorio con numba a 8 processi e B = 1000: ≈ 24 h per nullo geometrico, ≈ 250 h
  totali (prima ≈ 1 218 h). Giro PILOTA_R2 con Codex in corso (dipendenza numba, 8 processi, ordine degli scenari, iniezioni
  sul solo nominale, pipeline di campagna prima del congelamento).
- **28/12 18:25 — P3, taratura del rumore: impostazione fissata prima dell'esecuzione** (`TUNE` in `scripts/local_dq_l14.py`):
  150 HARP di taratura e 150 di conferma = primi 150 e successivi 150 di una permutazione con seme 962 099 031; semi delle
  sequenze `[962099031, versione, HARP]` (conferma `[962099032, …]`); 3 perturbazioni per mappa; scenario nominale DS 10°;
  griglia k_ε ∈ {0,25; 0,50; 0,75; 1,00} × edge_sd ∈ {0,01; 0,02; 0,03}; scelta = minimo di max|SD(z) − 1| sulle due scale, poi
  edge_sd minore, poi k_ε minore; conferma SD ∈ [0,90; 1,10] per entrambe; si riportano media, MAD riscalata e quota |z| > 4.
- **28/12 18:40 — giro PILOTA_R2 di Codex: ACCETTO** su Q1–Q5 (`codex/RISPOSTA_CODEX_PILOTA_R2.txt`): numba 0.68.1 + llvmlite
  0.50.0 nel `.venv` (installati, numpy resta 2.2.6); 8 processi per pixel e fit; ordine di generazione nulli statistici →
  tempi dimezzati → DS 15° → nominale DS 10° alle due scale → LON×2 → tempi raddoppiati → DS 5° → costante; iniezioni e griglia
  τ_loc sul solo nominale alle due scale (potenza condizionata a quella geometria); bozza L-3 e benchmark anticipati con semi
  pilota, campagna solo dopo la decisione di Gianluca sul tetto, revisione e congelamento congiunto. Osservazioni applicate:
  `--equiv` ora esige numba e confronta esplicitamente la selezione L1 § 1 mappa per mappa; prima del congelamento si ripete
  l'equivalenza con la configurazione definitiva, inclusa la selezione finale delle epoche.
- **28/12 18:55 — P4, copula di Joy: impostazione fissata prima dell'esecuzione** (`JOY`, `assign_levels`, `tune_joy`): per
  geometria, livelli estratti con reinserimento dal multinsieme R1 e assegnati per rango a ρ·Φ⁻¹(rango di sin|λ|) + √(1−ρ²)·N(0,1);
  Hale indipendente (8 % anti-Hale); griglia ρ = 0,00…1,00 passo 0,02; 20 geometrie pilota (seme 962 099 041) per la scelta
  (minimo |pendenza − 16,05°|, poi ρ minore), 20 geometrie distinte (seme 962 099 042) per la conferma con pendenza e
  frazione di clipping. Pendenza OLS di γ_∞ (dopo conversione e clipping a |sin| ≤ 0,95) su sin|λ|. Giro L2_R3 di Codex in
  corso sulle regole operative proposte (L2 § 7.3–7.8).
- **28/12 ~18:40 — P3 taratura del rumore: FALLITA la conferma.** Scelta (k_ε 0,75; edge_sd 0,01) con SD(z) 0,955/1,038 in
  taratura; conferma su 150 HARP distinti 1,066 (primaria) e **1,226** (alternativa) > 1,10. Diagnosi: code dalle sequenze a
  bordo tagliato (SD 1,9–2,5 lì, 0,93–0,99 altrove); ampiezza del bordo fissa, quindi pesa di più sulla scala alternativa.
  Riportata in revisione (giro PILOTA_R3): proposta (A) bordo proporzionale a σ_mappa/σ_primaria e campioni 500 + 500.
  Copula di Joy: prova di fumo (2 geometrie, seme di taratura, dichiarata) → pendenza ≈ 2,4°/0,01 di ρ; proposta griglia
  0,000–0,200 passo 0,005. **Giro L2_R3 di Codex: MODIFICO**, testi trascritti alla lettera in L2 § 7.3, 7.5, 7.6, 7.7, 7.8
  (nulli statistici senza inversione Hale; P95 come 950º valore; recuperi separati per scala; regione congiunta come ellisse con
  soglia di Mahalanobis calibrata sui 16 nulli; significato delle iniezioni; chiavi dei semi con codice del flusso).
- **28/12 ~18:45 — giro PILOTA_R3 di Codex: ACCETTO** dell'opzione A per P3 e della griglia fine per P4, con testi sostitutivi
  trascritti in L2 § 7.2. Applicati nel codice: ampiezze del bordo × (scala usata / scala primaria della mappa)
  (`perturb_draw`, `sigma_used`; riquadro compatto allargato ×2 nello scenario LON×2); `TUNE` = 500 + 500 HARP, k_ε {0,50;
  0,625; 0,75; 0,875; 1,00} × edge_sd {0,0025; 0,005; 0,01; 0,02}; `JOY` ρ 0,000–0,200 passo 0,005. Selftest 12/12 OK. Bozza
  della pipeline di campagna in `scripts/local_dq_l14_campaign.py` (nuovo): prova di fumo (1 compito statistico, 1 geometria
  nominale di verifica con iniezioni, B = 10): Δ̂ dell'iniezione 20 % = 19,5–20,1 con il livello realizzato (P2). T_ref ora
  solo su coppie N/S (P5): 2 511,8 G; v25 = 110,0, v75 = 271,2 G/giorno. Avvio delle due tarature (rumore a 8 processi, Joy).
- **28/12 ~19:05 — lavoro indipendente durante le tarature** (orari delle voci 18:20–18:55 approssimati). Fit L1 compilato
  (`fit_nb` in `local_dq_l14_kernels.py`, `fit_fast`): stesse iterazioni e indicatori del fit numpy su 270 ricampionamenti di
  prova, scarti ≤ 3e-11 relativi, ≈ 2× più rapido; la campagna lo usa (`USE_FAST_FIT`). Ramo L4 in bozza
  (`scripts/local_dq_l14_l4.py`): cancello su ricevute di congelamento, esito L2 accettato ed elenco non vuoto dei contrasti
  superati, lettore a colonne ammesse di `EPOCHS.csv` con `ACCESS.json`; `--check-gate` → chiuso (nessuna ricevuta), nessun
  accesso alla risposta. Confronto P7 con L0-A1 implementato (`--realism`, da eseguire dopo le tarature). Selftest della
  campagna 9/9. Ricerca della fascia di semi 962 000 000–962 098 999 in scripts/, python/, docs/ e registro: solo occorrenze
  del programma L (bozze e pilota), nessun seme assegnato; P11 usa 874 M/875 M, L0 961 M.
- **28/12 ~19:30 — giro CODICE_L3_R1 di Codex: MODIFICO** (`codex/RISPOSTA_CODEX_CODICE_L3_R1.txt`). Confermati (a) iniezione
  con base a20 come μ_real(q(a20, b) − 1), (b) verità dell'ellisse, (c) intervalli NS/BR, (f) segno di e in L4. Difetti
  corretti da Claude: riepilogo solo su compiti con `DONE`, identità uniche, 1 000 righe attese per cella, campagna incompleta
  → tutti i contrasti «non calibrato»; ripresa rifiutata se configurazione, codice o disegno differiscono da `CONFIG.json`;
  appoggio contato su HARP distinti con perdite e fasce comuni; nulli statistici con la selezione L0 alla lettera (136 epoche
  di coppie HARP–ramo a epoca singola conservate); fit bootstrap non convergenti esclusi; positività vincolata solo dalle righe
  con peso > 0 (numpy e numba), verificata uguale al ricampionamento materializzato (|Δθ| 9e-16); stessa regola di
  disponibilità degli intervalli ovunque; N–S 20/20 con indisponibili ed esclusioni dello zero separati; bersagli
  irrealizzabili → esito chiuso; ellisse con test esatto e estremi di b/a dalle tangenti; P95 per 5 blocchi di 40 geometrie;
  tabella τ con Δ anche per a20 (`L2_TAU_TABLE.csv`); dipoli per mappa salvati (`maps.npz`); L4: impronte obbligatorie
  (incluso il disegno aperto), solo famiglie ammesse, τ_loc subordinato a ellisse calibrata e appoggio. Selftest campagna
  14/14. **Joy (P4) concluso:** ρ = 0,040 (pendenza 15,80° in taratura; conferma 16,97°, scarto +0,92°; clipping 11,1 %).
- **28/12 19:05 — P3 taratura del rumore: SUPERATA.** Scelta k_ε = 0,75, edge_sd = 0,0025 (obiettivo 0,016 in taratura: SD
  1,016/1,015). Conferma su 500 HARP distinti: SD(z) 0,965 (primaria) e 0,958 (alternativa), MAD riscalata 0,89, |z|>4
  0,21 %/0,17 %, max |z| 25,5/21,8; bordo tagliato (1 086 mappe) SD 1,34/1,28, altre 0,91/0,92. Valori scritti in `CONFIG`.
- **28/12 19:08 — giro CODICE_L3_R2 di Codex: MODIFICO**, approva il congelamento in due tempi (L1+L2 e codice della campagna
  ora; L4 completato durante la campagna con ricevuta propria prima di ogni accesso). Corretti: `--run` prende configurazione,
  disegno, processi e tetto solo dalla ricevuta del codice (impronte obbligatorie, addendum dei semi di L2) e rifiuta le
  opzioni da riga di comando; il fit bootstrap usa solo le righe estratte (`_subset`: nessuna riga a peso zero in SSE, Jacobiano,
  divisioni, positività; selftest con denominatore nullo su HARP non estratto → SSE finito); regola di disponibilità anche per
  distanza di Mahalanobis e intervallo di τ; riepilogo sugli insiemi esatti di chiavi attese; `equiv_full` passa solo con fit
  entro tolleranza e indicatori uguali; L4 con ricevuta propria, addendum di L2 e controlli L1 § 5.3 per le sole famiglie
  ammesse (T′, |ΔLON| ≤ 30°, età, differenze unilaterali, e_pix dai FITS con SHA-256, controllo additivo). Selftest 12/12 e
  campagna 16/16.
- **28/12 19:10 — controlli pre-congelamento in corso** (unità `bl-l2-prefreeze`, script `/tmp/claude-1004/l2_bench/
  prefreeze_checks.sh`, semi pilota): equivalenza a tre vie sui casi prefissati e sul disegno intero con la configurazione
  definitiva, P7, confronto B = 1000/2000, benchmark a 8 processi (2 compiti statistici × 2 fasi, tempi dimezzati 2 + 4, nominale
  1 + 8 con iniezioni) e prova di ripresa.
- **28/12 19:32 — controlli pre-congelamento (configurazione definitiva), prodotti copiati in
  `reviews/QUENCHING_LOCALE_20261228/PREFREEZE/`.** Equivalenza a tre vie sui casi prefissati: PASSED (numba esplicito,
  selezione mappa per mappa identica). Equivalenza sul disegno intero (15 318 mappe, pulita + 1 perturbazione): interi e
  mancanti identici, selezione finale identica (9 762 epoche in entrambe le versioni), fit M1/M2 uguali entro 1e-15, indicatori
  uguali → PASSED. **P7 (descrittivo, non soglia):** copertura 538 HARP–ramo in crescita, 1 209 in decadimento (finestre
  12 TAI ammissibili L0-A1 con entrambi gli estremi sintetici); pendenza relativa massima su 48 h, mediana osservata USFLUX
  37,9 %/giorno (crescita) e 19,1 (decadimento); sintetico Σ|B_r| nominale 43,8 e −0,2, tempi dimezzati 15,0 e 5,4, doppi 36,0 e
  2,6, costante 9,8 e 7,0. Lettura: in crescita il nominale è vicino all'osservato; in decadimento il flusso sintetico non cala
  (il picco segue T osservato ma separazione e larghezze crescono), quindi il generatore non riproduce il calo di flusso del
  decadimento; il confronto informa la scelta degli scenari senza essere una soglia (L2 § 2). **P6, B = 1000 contro 2000**
  (24 repliche prefissate, stessi primi 1 000 ricampionamenti): 5 cambi di classificazione su 24 × 39 chiavi (primario a
  α' = 0,01: 1; rami a α' = 0,05/0,03/0,02/0,01: 1 replica), nessun cambio di disponibilità né dell'intervallo finito di τ_loc.
- **28/12 ~19:55 — benchmark a 8 processi concluso** (semi pilota, `/tmp/claude-1004/l2_bench/bench/run.log`): compito statistico
  (10 repliche, B = 1000) ≈ 116 s; tempi dimezzati: calibrazione (1 geometria × 5 perturbazioni) ≈ 770 s, verifica ≈ 340–370 s;
  nominale: calibrazione (10 versioni, due scale) ≈ 1 464 s, verifica con iniezioni e griglia τ ≈ 780–910 s. Ripresa: rilancio
  identico → 10/10 compiti saltati in 2 s. Preventivo: **≈ 150–164 h (6,2–6,8 giorni)**; disco ≈ 3 GB. D-L2-1 aggiornata
  (raccomandazione A, tetto proposto 190 h). Controllo sul nominale di prova: Δ̂ iniezione 20 % = 19,7/20,2; griglia τ a20: Δ
  vero 0,2/2,4/8,9/26,9 % a τ = 1/4/8/16 giorni.
- **28/12 ~20:10 — giri FREEZE_R1–R7 con Codex.** R1 MODIFICO (riepilogo a fine `--run`, N–S 20/20, chiave a sette campi,
  impronte di `ACCESS.json` e dei file del ciclo, llvmlite, § 7.9; conferma 7 nulli, tetto proposto 190 h, testo § 7.10 sul
  limite P7); R2 MODIFICO (P95 con criterio di valutabilità, soglia infinita = mancata copertura, versioni nel cancello); R3–R6
  MODIFICO (validazione robusta della ricevuta: versioni complete, tipi JSON, radice oggetto, interi enormi, tetto finito
  ≤ 8 784 h, `perturbation` solo {}); **R7 ACCETTO del congelamento** (11 prove indipendenti del cancello). Ogni difetto
  riprodotto e corretto da Claude; selftest campagna 16/16 (nei prompt R3–R4 avevo scritto per errore 18/18, corretto in R5);
  `--dry-run-check` ok.
- **28/12 ~20:15 — CONGELAMENTO L1+L2, codice della campagna, configurazione e semi** (commit 06a1c4a). Ricevute
  `docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json` (protocolli congelati, bozze, addendum, risposte di Codex) e
  `docs/LOCAL_DQ_L14_CODE_FREEZE.json` (14 impronte obbligatorie: protocolli, codice L2, moduli P1 e ciclo, disegno e
  `ACCESS.json` in `results/LOCAL_DQ_L1L4/`, addendum; campaign n_boot 1000, ρ 0,040, workers 8; versioni numpy 2.2.6, scipy
  1.15.3, numba 0.68.1, llvmlite 0.50.0, pandas e python installati). Il ramo L4 è escluso (ricevuta propria prima di aprire).
  Verifica del cancello: tutte le impronte coincidono; unico impedimento il tetto (D-L2-1, decisione di Gianluca). Via
  permanente di Gianluca dopo l'ACCETTO di Codex (15/12) citata nelle ricevute. **La campagna non parte senza il tetto.**
- **28/12 ~20:25 — ramo L4 (lavoro indipendente in attesa di D-L2-1).** Giro CODICE_L4_R1 di Codex: MODIFICO (differenze
  unilaterali con il tempo effettivo di ciascun lato; controllo additivo per famiglia con interazioni; N–S con a per emisfero;
  due epoche e appoggio ripetuti per variante, campione vuoto, perdite di L1 § 1; cancello con percorsi esatti, campi
  obbligatori per ricevuta, seme e B; manifesto verificato contro la ricevuta e registro per epoca dei FITS). Tutto corretto;
  bozza `docs/PROTOCOL_LOCAL_DQ_L4_DRAFT.md` (cancello, risposta e perdite, stime, otto controlli di robustezza, semi e
  prodotti). Selftest L4 10/10 su dati sintetici (nessun dato osservato letto; e_pix provato su FITS sintetici scritti in una
  cartella temporanea). La ricevuta L4 si scriverà solo a campagna finita (deve fotografare CONFIG.json, L2_RESULT.json e
  l'accettazione dell'esito).
- **28/12 ~20:30 — giri CODICE_L4_R2 (MODIFICO: appoggio prima dei fit, positività nel fit N–S separato, riferimenti di T′,
  provenienza di EPOCHS.csv) e CODICE_L4_R3 (MODIFICO).** Corretti nel ramo L4: `analyse_observed()` separata e provata,
  SLSQP con vincoli, T′ non calcolabile → non decidibile, ricevuta L4 con `epochs_sha256` = impronta di `EPOCHS_META.json`,
  stessi byte verificati e analizzati, esito esplicito per fit non valutabile. **Difetto del codice congelato della campagna
  segnalato da Codex (R3):** `support()` conta i gruppi presenti invece di esigere entrambi quelli previsti. Non modifico il
  codice congelato: in L4 uso `support_l4()` che esige entrambi i gruppi. In L2 il caso non può presentarsi (ogni replica
  geometrica parte dal disegno intero, con migliaia di epoche N/S e di crescita/decadimento; i nulli statistici usano il disegno
  L0 intero); il riconteggio dell'esito L2 lo verificherà sui `support_counts` salvati per replica. Selftest L4 14/14.
- **28/12 ~20:33 — giro CODICE_L4_R4 di Codex: MODIFICO** (impronte validate dal cancello da riusare; favore subordinato a fit
  valutabile; `keys.json` dei FITS da verificare, stessi byte analizzati): corretti, selftest L4 14/14. Codex **accetta** la
  verifica proposta per L2 sull'appoggio a due gruppi, con la precisazione (da applicare nel riconteggio dell'esito L2): per
  ogni versione geometrica con n > 6 865 epoche selezionate tutti i gruppi sono presenti (6 865 = gruppo più grande del
  disegno); a n ≤ 6 865 verificare la selezione salvata (`maps.npz`, `response_ok`); riportare l'esito del controllo e,
  separatamente, la soglia di almeno 10 HARP per gruppo; il codice congelato resta com'è.
- **28/12 20:38 — ramo L4: ACCETTO di Codex al giro CODICE_L4_R7** (codice `scripts/local_dq_l14_l4.py` ae01aad7…, bozza
  `docs/PROTOCOL_LOCAL_DQ_L4_DRAFT.md` rev. 5; giri R5–R6 MODIFICO su letture verificate dagli stessi byte e motivi di τ_loc).
  Selftest L4 15/15, nessun dato osservato letto. La copia congelata `docs/PROTOCOL_LOCAL_DQ_L4.md` e la ricevuta
  `docs/LOCAL_DQ_L4_CODE_FREEZE.json` si scrivono dopo la campagna e l'esito L2 accettato (devono fotografare CONFIG.json,
  L2_RESULT.json, l'accettazione ed EPOCHS_META.json), prima di ogni accesso alla risposta.
- **28/12 20:40 — ATTESA della decisione di Gianluca D-L2-1** (nessun passo indipendente rimasto: L1+L2, codice della campagna,
  configurazione e semi congelati; ramo L4 accettato da Codex, da congelare dopo l'esito L2). Condizione: una riga che inizia
  con `D-L2-1:` in fondo a `DECISIONI_PER_GIANLUCA.md`; recupero temporizzato a 3 h (ricontrollo e riarmo). Download a 3 ore
  attivo (batch 211/2970, 9,94 GB). **Alla ripresa:** leggere la riga di Gianluca; con A e un tetto in ore → scrivere
  `docs/LOCAL_DQ_L2_CAP_DECISION.json` (`decided_by` "Gianluca", `source` = la riga, `wall_cap_hours`), commit, verificare
  `freeze_gate()` senza problemi, controllo risorse (`uptime`, `free -g`, unità attive), avviare
  `systemd-run --user --unit=bl-l2-corsa --collect -p MemoryMax=12G -p MemorySwapMax=0 … local_dq_l14_campaign.py --run`
  e armare l'attesa sulla fine (`inattiva bl-l2-corsa`); con C → riattivare P11 (L-6); con B → protocollo ridotto con Codex.
- **28/12 23:39 — ripresa per recupero temporizzato** (attesa `bl-claude-l-attesa-20261228_203844`, 3 h scadute). Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA` (il vecchio sorvegliante dell'attesa esce da solo). **Nessuna riga `D-L2-1:`** in
  `DECISIONI_PER_GIANLUCA.md` (52 righe, invariato): la campagna non parte, nessun passo indipendente rimasto. Download a 3 ore:
  unità attiva, fermo al batch 275/2970 (12,76 GB) dalle 22:18 per errori DNS (`Name or service not known`, 4 tentativi con
  attesa crescente); alle 23:39 il DNS risolve di nuovo `jsoc.stanford.edu`, il servizio ritenta da solo (non è «FERMO» né
  fallito: nessun rilancio). **Macchina occupata da un lavoro esterno a BL** (`~/multibanking_ms`, `launch_multiseed.sh full 20 13`,
  13 processi a nice 10 dalle ~22:28): carico 13,4, memoria disponibile 11 GB. Quando arriverà il tetto, prima di avviare
  `bl-l2-corsa` (8 processi) verificherò carico e processi: con la macchina satura attendo la fine di quel lavoro (condizione
  di risveglio sul carico) invece di sovrapporre le corse. Attesa riarmata (stessa condizione, recupero a 3 h).
  Attesa: `bl-claude-l-attesa-20261228_233945` (riga `^D-L2-1:` dopo la riga 56; recupero `…-tempo.timer` alle ~02:40), entrambe attive; il vecchio sorvegliante è uscito.
- **29/12 02:40 — ripresa per recupero temporizzato** (attesa `bl-claude-l-attesa-20261228_233945`, 3 h scadute). Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`. **Nessuna riga `D-L2-1:`** in `DECISIONI_PER_GIANLUCA.md` (56 righe, invariato): la
  campagna non parte, nessun passo indipendente rimasto. Download a 3 ore attivo e ripartito dopo gli errori DNS (batch
  313/2970, 15,38 GB). Macchina ancora occupata dal lavoro esterno `~/multibanking_ms` (13 processi `multiseed.py` a nice 10,
  carico 14,0, memoria disponibile 11 GB). Attesa riarmata (stessa condizione, recupero a 3 h).
  Attesa: `bl-claude-l-attesa-20261229_024017` (riga `^D-L2-1:` dopo la riga 56; recupero `…-tempo.timer` alle ~05:40), entrambe attive.
- **29/12 05:40 — ripresa per recupero temporizzato** (attesa `bl-claude-l-attesa-20261229_024017`, 3 h scadute). Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`. **Nessuna riga `D-L2-1:`** in `DECISIONI_PER_GIANLUCA.md` (56 righe, invariato): la
  campagna non parte, nessun passo indipendente rimasto. Download a 3 ore attivo (batch 442/2970, 23,37 GB). Il lavoro esterno
  `~/multibanking_ms` è terminato: carico 0,2, memoria disponibile 14 GB, nessuna corsa BL pesante attiva; aggiunta una nota in
  DECISIONI (la campagna può partire subito con A). Attesa riarmata: `bl-claude-l-attesa-20261229_054044` (riga `^D-L2-1:` dopo
  la riga 59; recupero `…-tempo.timer` alle ~08:40), entrambe attive.
- **29/12 08:40 — ripresa per recupero temporizzato** (attesa `bl-claude-l-attesa-20261229_054044`, 3 h scadute). Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`. **Nessuna riga `D-L2-1:`** in `DECISIONI_PER_GIANLUCA.md` (59 righe, invariato; nessuna
  risposta in altri file recenti): la campagna non parte, nessun passo indipendente rimasto. Download a 3 ore attivo (batch
  573/2970, 27,55 GB). Macchina libera: carico 0,1, memoria disponibile 14 GB, nessuna corsa BL pesante attiva. Attesa riarmata:
  `bl-claude-l-attesa-20261229_084111` (riga `^D-L2-1:` dopo la riga 59; recupero `…-tempo.timer` alle ~11:41).
- **29/12 11:41 — ripresa per recupero temporizzato** (attesa `bl-claude-l-attesa-20261229_084111`, 3 h scadute). Cancellati
  `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`. **Nessuna riga `D-L2-1:`** in `DECISIONI_PER_GIANLUCA.md` (59 righe, invariato; nessun
  `docs/LOCAL_DQ_L2_CAP_DECISION.json`): la campagna non parte, nessun passo indipendente rimasto. Download a 3 ore attivo
  (batch 704/2970, 35,20 GB). Macchina libera: carico 0,2, memoria disponibile 15 GB, nessuna corsa BL pesante attiva. Attesa
  riarmata: `bl-claude-l-attesa-20261229_114130` (riga `^D-L2-1:` dopo la riga 59; recupero `…-tempo.timer` alle ~14:41),
  entrambe attive.
- **29/12 14:01 — ripresa: decisione di Gianluca D-L2-1 arrivata** (riga in fondo a `DECISIONI_PER_GIANLUCA.md`: «D-L2-1: A, tetto
  190 h», trascritta dalla sessione interattiva dalla chat). Cancellati `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`, fermato il timer di
  recupero superato. Scritto `docs/LOCAL_DQ_L2_CAP_DECISION.json` (decided_by "Gianluca", source = la riga alla lettera,
  wall_cap_hours 190.0, opzione A; SHA-256 fda4d9a4…0deb5). `freeze_gate()` → tetto 190 h, nessun problema (impronte e versioni
  coincidono). Selftest generatore e campagna PASSED; `--dry-run-check` ok (`/tmp/claude-1004/l2_dryrun_140215`). Risorse: carico
  1,3, 14 GB disponibili, nessuna corsa BL pesante (solo `bl-download-3h`, rete).
- **29/12 14:03 — giro AVVIO_L2_R1 di Codex: ACCETTO dell'avvio** (`codex/RISPOSTA_CODEX_AVVIO_L2_R1.txt`): file del tetto e comando
  conformi al congelamento; prima del via verificare unità libera e nessuna corsa pesante (fatto); per dichiarare la fine attendere
  l'uscita dell'unità e controllare esito e journal; un eventuale rilancio conserva `FIRST_START.json` e `CONFIG.json` e passa
  prima da revisione.
- **29/12 14:04 — L-4, CAMPAGNA L2 AVVIATA**: unità `bl-l2-corsa` (8 processi, BLAS a un thread, MemoryMax 12G, MemorySwapMax 0),
  `.venv/bin/python scripts/local_dq_l14_campaign.py --run`, uscite in `results/LOCAL_DQ_L1L4/` (stdout in `stdout.log`, avanzamento
  in `run.log`). `FIRST_START.json` 2026-12-29T14:03:59 → scadenza del tetto ≈ 06/01/2027 ore 00:04 (preventivo 150–164 h, fine
  attesa 4–5 gennaio). Download a 3 ore attivo (batch 805/2970, 41,28 GB).
- **29/12 14:06 — controllo dei primi compiti:** 8 compiti statistici chiusi in 119 s (≈ 111 s ciascuno, come nel benchmark),
  checkpoint `DONE` atomici in `results/LOCAL_DQ_L1L4/tasks/`, memoria dell'unità ≈ 1 GB, carico 7. **ATTESA sulla fine della
  campagna**: `bl-claude-l-attesa-20261229_140616` (condizioni: `inattiva bl-l2-corsa`; `inattiva bl-download-3h`; riga «FERMO» o
  «FINITO» nuova in `download.log` dopo la riga 816), attiva. Su indicazione di Codex la fine si dichiara solo all'uscita dell'unità
  (le righe `wall_cap_reached` indicano solo lo stop dei compiti nuovi). **Alla ripresa:** se è il download → registrarlo (FINITO:
  record e GB) o rilanciarlo (FERMO/fallito, riga di `DECISIONE_GIANLUCA.md`) e riarmare con le condizioni rimaste; se è la
  corsa → esito dell'unità e journal, `run.log` (compiti fatti/saltati), `--summary`, poi controllo di Claude e riconteggio
  indipendente di Codex (L-4); se l'unità è uscita per errore → nessun rilancio prima della revisione di Codex, conservando
  `FIRST_START.json` e `CONFIG.json`.
- **31/12 15:05 — intervento della sessione interattiva (download a 3 ore):** il processo `download_3h.py` (passata 1, attivo dal
  28/12) falliva ogni risoluzione DNS dalle 23:18 del 30/12 (batch 2271–2276 FAILED, fermo a 2270/2970, 114,47 GB), mentre un
  processo nuovo risolveva `jsoc.stanford.edu` e interrogava `drms` senza errori. Terminato con SIGTERM (exit 143): `run_download.sh`
  avvia la passata 2 dopo 600 s e salta i file già presenti. Campagna `bl-l2-corsa` non toccata: alle 15:03 i compiti fatti erano 3367/10000 dopo 49,0 h
  (nulli statistici ≈ 10,3 h contro le 6,4 h stimate; `geom_half_sd10` ≈ 25,6 h contro 18–20 h). Al ritmo osservato servono altre ≈ 165 h,
  per un totale di ≈ 214 h, sopra il tetto di 190 h: segnalato a Gianluca.
- **31/12 15:10 — D-L2-2 di Gianluca: tetto alzato a 230 h e campagna riavviata (sessione interattiva).** Riga «D-L2-2: tetto 230 h» in
  `DECISIONI_PER_GIANLUCA.md`; `docs/LOCAL_DQ_L2_CAP_DECISION.json` aggiornato (`wall_cap_hours` 230, la decisione precedente in
  `previous`); `freeze_gate()` → (230.0, nessun problema). Nuova scadenza = FIRST_START (29/12 14:03:59) + 230 h = **08/01/2027 12:04**.
  `FIRST_START.json` e `CONFIG.json` conservati. Sequenza: `ATTESA_ID` spostato su `bl-claude-l-attesa-20261231_151005` (la vecchia
  attesa è uscita alle 15:10:23 come «superata», senza svegliare la sessione); `bl-l2-corsa` fermata (persi solo gli 8 compiti in corso)
  e riavviata con lo stesso comando e le stesse proprietà (MemoryMax 12G, MemorySwapMax 0, BLAS a un thread); la ripresa ha saltato i
  3371 compiti con `DONE`; nuova attesa armata con le stesse tre condizioni. Codex aveva chiesto una revisione prima di ogni rilancio:
  Gianluca l'ha ordinato in chat, quindi la revisione si fa a posteriori (nota per Codex). **Alla prossima ripresa:** nessuna azione
  sul tetto.
- **31/12 15:35 — correzione sul download a 3 ore (sessione interattiva):** non è un problema di DNS. Dalle 23:18 del 30/12 JSOC
  risponde `NoDataDirectory` come percorso di ogni segmento, anche per un record già scaricato in passato
  (`hmi.sharp_cea_720s[377][2011.02.15_00:00:00_TAI]`), e alcune interrogazioni vanno in timeout. `download_records.py` costruisce
  l'URL come `JSOC + percorso`, quindi chiede `http://jsoc.stanford.eduNoDataDirectory`, e l'errore `gaierror -2` viene da lì.
  È un'interruzione dell'archivio di JSOC, non di questa macchina. Il riavvio delle 15:05 era innocuo ma inutile. Il servizio resta attivo:
  ritenta da solo, i batch falliti si rifanno nella passata successiva e il carico su JSOC è minimo (un'interrogazione ogni ~30 min).
  Nessuna azione finché JSOC non torna online. Il download non serve a L1–L4.
- **01/01 19:23 — ripresa: il download a 3 ore ha scritto «FERMO after 20 passes»** (attesa `bl-claude-l-attesa-20261231_151005`,
  condizione `inattiva bl-download-3h`). Cancellati `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`. La passata 2 (31/12 15:15 → 01/01 09:38)
  ha completato tutti i batch dopo il ritorno in linea di JSOC: **148 432 record su 148 464, 152 GB** in `fits_3h`. Mancano **32
  record**, tutti di agosto 2014 (HARP 4455 il 24/08; 4466 dal 27/08 03:00 al 28/08 00:00; 4469 dal 19/08 03:00 al 22/08 06:00):
  nelle passate 3–20 l'unico batch ha fallito sempre (prima `gaierror`, cioè `NoDataDirectory`, poi timeout). Il guasto è
  sistematico e locale a quei record: è probabile che siano unità d'archivio JSOC fuori linea. Applicata la regola del compito
  (FERMO → rilancio con la stessa riga): `systemd-run --user --unit=bl-download-3h -p MemoryMax=4G …/run_download.sh`, attivo alle
  19:23 (solo rete, carico su JSOC minimo). Se anche questo giro finisce FERMO con gli stessi 32, lo registrerò senza rilanciarlo
  all'infinito e lo segnalerò a Gianluca (32 su 148 464, 0,02 %; le mappe a 3 ore non entrano in L1–L4).
- **01/01 19:24 — campagna L2 in corso** (`bl-l2-corsa` attiva): 4 403/10 000 compiti dopo 77,3 h di parete da FIRST_START.
  Chiusi tutti i nulli statistici, `geom_half_sd10` e `geom_nominal_sd15` (6,8 h + 18,7 h ciascuno) e la fase 0 di
  `geom_nominal_sd10` (11,0 h, due scale); la fase 1 di `geom_nominal_sd10` è a 204/1000 (≈ 25 h totali). Proiezione: ≈ 20 h più
  4 scenari × ≈ 25,5 h ≈ 122 h rimanenti, **≈ 199 h in totale, sotto il tetto di 230 h** (scadenza 08/01 12:04; fine prevista
  ≈ 06/01 sera; margine ≈ 30 h, se `londouble` non è più pesante). Carico 8,3, memoria disponibile 12 GB.
- **01/01 19:25 — ATTESA riarmata sulla fine della campagna**: `bl-claude-l-attesa-20270101_192445` (condizioni: `inattiva
  bl-l2-corsa`; `inattiva bl-download-3h`; riga «FERMO» o «FINITO» nuova in `download.log` dopo la riga 3214), attiva. **Alla
  ripresa:** se è il download e ha finito di nuovo FERMO con gli stessi 32 record → nessun altro rilancio, nota in DECISIONI
  (informativa, nessuna decisione bloccante) e riarmo senza `inattiva bl-download-3h`; se FINITO → registrare record e GB; se è
  la corsa → seguire le istruzioni della voce del 29/12 14:06 (esito e journal, `run.log`, `--summary`, controllo di Claude,
  riconteggio indipendente di Codex).
- **02/01 05:30 — ripresa: il download a 3 ore ha scritto di nuovo «FERMO after 20 passes»** (attesa
  `bl-claude-l-attesa-20270101_192445`, condizione `inattiva bl-download-3h`). Cancellati `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`.
  Il rilancio dell'01/01 19:23 ha fatto 20 passate (19:23 → 05:29): ciascuna ha selezionato gli stessi 32 record in un solo batch,
  fallito dopo 5 tentativi (`gaierror`, cioè `NoDataDirectory` di JSOC); **stato finale 148 432/148 464 record, 152 GB**. Come
  previsto alla voce precedente: nessun altro rilancio, nota informativa in DECISIONI (02/01 05:35). Le mappe a 3 ore non entrano
  in L1–L4 e non sono state analizzate.
- **02/01 05:30 — campagna L2 in corso** (`bl-l2-corsa` attiva): 4 805/10 000 compiti dopo 87,4 h di parete da FIRST_START; fase 1
  di `geom_nominal_sd10` a 605/1000 (≈ 40 compiti/h, ≈ 10 h alla fine della fase). Proiezione invariata: ≈ 10 h + 4 scenari × ≈ 25,5 h
  ≈ 112 h rimanenti, **≈ 199 h in totale, sotto il tetto di 230 h** (scadenza 08/01 12:04; fine prevista ≈ 06/01 sera). Carico 8,0,
  memoria disponibile 12 GB.
- **02/01 05:31 — ATTESA riarmata sulla sola fine della campagna**: `bl-claude-l-attesa-20270102_053050` (condizione unica
  `inattiva bl-l2-corsa`; il download è chiuso e non si rilancia), attiva. **Alla ripresa:** seguire le istruzioni della voce del
  29/12 14:06 (esito dell'unità e journal, `run.log` con compiti fatti/saltati, `--summary`, controllo di Claude, poi riconteggio
  indipendente di Codex e verifica dell'appoggio a due gruppi come concordato in CODICE_L4_R4); se l'unità è uscita per errore →
  nessun rilancio prima della revisione di Codex, conservando `FIRST_START.json` e `CONFIG.json`.
