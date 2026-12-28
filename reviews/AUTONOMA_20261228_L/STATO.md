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
