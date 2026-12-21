# Stato della sessione autonoma del 21/12 sera (chiusura di S2)

- **16:50 — Claude (interattiva):** su richiesta di Gianluca («perché non la fai partire ora S2?») la corsa S2 parte subito come unità `bl-s2-power-ora` (stesso comando, MemoryMax 12G); timer delle 18:05 annullato; sessione serale anticipata alle 19:30 (`bl-claude-autonoma-sera-21dic-b`).
- **17:20 — Claude (interattiva):** scritto e compilato (solo compilazione, nessun calcolo) il filtro C di D-L `scripts/eq8_dl_filter.c` (stato a, b, catene della sorgente e del poloidale, discrepanze, scale; simulatori `sim_latent` e `sim_grid`). Non ancora rivisto da Codex né provato: va rivisto e collaudato dalla sessione serale dopo S2. Gianluca: «non rallentiamo S2, non lo fare adesso»: nessun altro lavoro su D-L finché S2 gira.

## Sessione autonoma serale (avvio 19:30)

- **19:30 — Passo 1, fine di S2 verificata.** Unità `bl-s2-power-ora` terminata (16:49 → 19:07, 32 h di CPU; non più
  elencata), nessun processo `eq8_s2_ssn_forms.py` attivo. `power.log` termina con «finished in 8258 s» (24 119 repliche più
  le 200 della verifica preliminare, 24 319 righe in `REPLICATES_S2.jsonl`), nessun traceback; `summary.log` senza errori;
  i cinque `SUMMARY_S2_*.json` si leggono. Prima lettura (da riconteggiare): MONTH_N e MONTH_S calibrati; **O1 non superato**
  in entrambi (potenza a δ = 20%: N 0,205, S 0,165, Wilson inferiore ≪ 80%; falsi positivi entro il 10%); **O2: nessun
  margine dichiarabile**; **O3 non superato**; `fit_access` = false in entrambi → nessun fit («fit non ammesso»).
- **19:35 — Passo 2:** riconteggio di Codex (round `S2_RICONTEGGIO`).
- **19:33 — Passo 2 chiuso.** Codex (`RISPOSTA_CODEX_S2_RICONTEGGIO.txt`): tutti i numeri confermati (18/18 impronte,
  24 319 repliche, soglie, involucri, tabelle dei cinque riepiloghi); **CORREGGO solo sulla mia lettura proposta**: al Nord
  due angoli superano il 10% di falsi positivi (Wilson superiore 10,80% e 10,19%), quindi O1 al Nord fallisce anche per gli
  angoli. Mio riconteggio indipendente (`claude_riconteggio_s2.py`, `.out`): nessuna discordanza in soglie, involucro,
  tabelle (41 + 41 + 3 × 9 celle) e criteri; stessi numeri di Codex. Codex non ha potuto salvare il suo script (sandbox
  in sola lettura): eseguito in memoria.
- **19:35 — Passo 3:** nessun emisfero con accesso effettivo (`fit_access` = false, sintetico false, precheck true) →
  **fit non ammesso**, nessun `fit` eseguito.
- **19:40 — Passo 4:** scritti programma § 28 e righe D (nuova riga § 3 «forme 1–2 e τ nella definizione letterale (S2)»;
  τ; § 7.1; § 10.4; § 10.5; previsione 1; eq. 24; voci aperte, con D-L dichiarato estensione e non prossimo passo della
  nota). Revisione di Codex: round `S2_TESTO`.
- **19:50 — Codex `S2_TESTO`: MODIFICO** (10 punti di precisione: falsi positivi negli angoli, campione Sud 92/174,
  pubblicabilità di τ per emisfero, verifica preliminare e τ nella riga S2, lettura «indecisa per potenza» della
  previsione 1, provenienza dei fit precedenti, diciture di stato obsolete di S1, S3, K, «Estensione autorizzata» e § 23).
  Tutti recepiti; secondo giro `S2_TESTO_R2`.
- **19:58 — Codex `S2_TESTO_R2`: ACCETTO.** S2 chiuso: forme dell'eq. (8) non decidibili per potenza al Nord e al Sud,
  fit non ammesso, τ non stimato; tutti i punti della nota hanno una riga. Commit della chiusura di S2 (sorgenti e testi;
  i prodotti in `results/` restano fuori da Git come da regola).
- **20:00 — Passo 6, D-L iniziato.** Filtro C: propagazione ottimizzata (punti sigma delle colonne lineari integrati una
  volta, deviazioni precalcolate): log-verosimiglianza e innovazioni **bit per bit identiche** alla versione delle 17:20 su
  4 casi di prova, 20 ms invece di 25 ms per verosimiglianza (n = 4).
- **20:05–20:30 — D-L, codice.** (1) **Segno:** la convenzione documentata dei dati è ḃ = +Ω a, ȧ = −k b + … (MWO SINDy
  S0–S25, M-AQ); il modello rev. 3 (ȧ = +s_d, ḃ = −ω a_d) con a_obs = c_j a ha il segno di a opposto ai dati. Corretto nel
  filtro C come a → −a (ȧ = −s_d − a/τ_a + σξ, ḃ = +ω a_d − b/τ_b; condizione caratteristica e α₀ω invariati): da
  registrare come rev. 4 del protocollo con Codex. Nessun dato osservato letto (fonte: `SINDY_PROTOCOL_S25.md` del repository
  MWO). (2) Driver `scripts/eq8_dl_dynamo.py` scritto (importa M-AQ senza modificarlo): selftest OK; 20 ms per
  verosimiglianza, 3,6 ms per ammissibilità. (3) **Problemi di regole:** solo 3 punti di Sobol ammissibili su 64 (servono
  8); con la penalità di non ammissibilità nell'obiettivo L-BFGS-B si ferma («ABNORMAL») dopo 2–3 iterazioni. Prova in corso:
  ammissibilità verificata alle partenze e al punto d'arrivo, non dentro l'obiettivo.
- **19:46 — D-L (orologio corretto: le voci «20:05–20:30» sopra sono in realtà 19:35–19:45).** Prova del fit con
  l'ammissibilità controllata alle partenze e al punto d'arrivo: 3 partenze su 3 convergono allo stesso ottimo (ll −3700,96
  contro −3709,14 del vero), 45–55 s per partenza; ammissibili 34 punti di Sobol su 1024. Codice aggiornato (4 partenze,
  fino a 1024 punti di Sobol, ammissibilità fuori dall'obiettivo), selftest OK. Costo stimato col disegno rev. 3 ≈ 23 h su
  14 processi (> 12 h): riduzione da concordare con Codex prima del congelamento. **Avviate (19:46, processi in background,
  solo sintetici in /tmp):** D0 cicli + profili, filtro a particelle, recupero (`/tmp/eq8_dl_d0/`), prova a secco
  `--limit 2 --procs 8` (`/tmp/eq8_dl_dry/`).
- **19:54 — D-L.** Cicli D0: sopra soglia ciclo limite stabile (max |b| uguale in due finestre di 500 anni), sotto soglia
  oscillazioni smorzate sostenute dal rumore. Filtro a particelle: dispersione fra semi ±50 in log-verosimiglianza
  (descrittivo). Primo recupero M1: coppia di fit in 368 s, Λ = 0,02. Costo con 4 partenze ≈ 6 min per coppia: repliche
  della rev. 3 invariate ≈ 9–10 h su 14 processi. Protocollo **rev. 4** scritto (segno, ammissibilità fuori
  dall'obiettivo, 4 partenze su ≤ 1024 estrazioni, costo e corsa su più notti, varianze iniziali, D0 dichiarato, bisezione).
  Prova a secco ridotta rilanciata (`/tmp/eq8_dl_dry2`, 20 record in D1, 3 per famiglia in D1b). Semi 44_600_000–44_699_999
  verificati liberi. **Revisione di Codex `D_L_CODICE_R1` lanciata** (protocollo rev. 4 + codice).
- **20:05 — Codex `D_L_CODICE_R1`: MODIFICO** (10 punti; segno confermato, catene, OU, scale, aggiornamento non lineare,
  pareggiamento e δ* coerenti, 4 partenze accettabili). Recepiti tutti (protocollo **rev. 5** e codice): ḃ₀ nel § 4;
  rumore di processo a fine intervallo con verifica D0 contro la variante a ogni passo (2Δℓ cambia ≤ 0,09 su 6 record);
  Λ < −1 = fallimento; tasso di crescita nel selftest, caso sotto soglia ammissibile, τ = 3 corretto; regime al parametro
  stimato; potenza sull'intera procedura (decide) e sui fit riusciti; famiglie salvate e riutilizzate, ordinamento per
  indice, scritture atomiche; prova sintetica delle regole di D1b; semi della prova a secco fuori registro. Recupero D0
  completo: Λ = 0,02 e 0,0003 sui record M1, 1,74 e 2,64 sui record M2 (τ = 3 anni). **Regola nuova (11):** nella prova a
  secco 4 fit su 20 instabili con 4 partenze → partenze di riserva (altre 4 della stessa sequenza) quando un fit è
  instabile. M-AQ invariato (`eq8_d_dynamo.py` SHA `89109a1b…72d5`, uguale al commit `d71bac0`). Selftest OK.
  **20:09:** rilanciati D0 (cicli, rumore, profili) e prova a secco `/tmp/eq8_dl_dry3` (20 + 20 cal + 3 per famiglia).
- **20:12 — Codex `D_L_CODICE_R2`: MODIFICO minore** (punto 11 approvato; 8 partenze ammissibili verificate per entrambi i
  modelli e tutti i semi). Recepiti: D1 procede solo con fit osservato stabile; rifit di stabilità con riserva, partenze
  fallite e Λ negativo; precisazione su D0 (verosimiglianze a parametri fissati); replica alternativa fallita nel test dei
  due denominatori di potenza. Selftest OK. In attesa della fine della prova a secco `dry3` prima del terzo giro.
  Script della corsa notturna pronto: `reviews/AUTONOMA_20261221_SERA/dl_notte.sh` (D1 → D1b, ripresa per chiave, stato in
  `results/EQ8_D_L/NIGHT_STATUS`).
- **20:45 — Prova a secco `dry3` (codice R2, semi fuori registro, solo sintetici):** D1 con riserva: 1 instabile su 20,
  adeguato (Z 1,24, soglia 2,85), calibrato, regime «ciclo limite stabile»; quattro alternative realizzabili (δ* = 0,05,
  0,17, 0,29, 0,48 a τ = 1, 2, 3, 5 anni). **Due problemi in D1b:** (i) costo reale in parallelo ≈ 13–15 min per coppia su
  12 processi (non 6), quindi D1 + D1b ≈ 20–22 h su 14 processi, due notti con la ripresa per chiave; (ii) **instabilità**:
  7 coppie di calibrazione su 21 instabili anche con la riserva (M2 in 7, M1 in 3), oltre il limite del 10% per famiglia.
  Diagnosi in corso (`/tmp/diag_starts.py`, 8 partenze sui record cal:9 M1 e cal:4 M2). Nessun congelamento finché non è
  risolto con Codex.
- **20:50–21:12 — Instabilità risolta (rev. 6).** Diagnosi (`diag_starts_rev6.py`, `.out`): bimodalità della discrepanza OU
  di a (s_a = 0 con λ_a libero contro discrepanza quasi bianca, λ_a al bordo), bacino del modo migliore piccolo. Regola rev. 6:
  due ripartenze strutturate dal miglior punto con (s_a, λ_a) = (0,05; 0,05) e (0,15; 0,10). Test (`stab_test_rev6.py`, 20
  coppie di calibrazione della prova a secco col codice nuovo): **17/17 finite stabili, nessuna riserva** (prima 7/21
  instabili); 11,8 min per coppia su 14 processi → D1 + D1b ≈ 18–20 h, due notti. Protocollo rev. 6 scritto. **21:12:**
  prova a secco finale `/tmp/eq8_dl_dry4` col codice definitivo; terzo giro di Codex `D_L_CODICE_R3`.
- **21:21 — Codex `D_L_CODICE_R3`: MODIFICO operativo** (regola 12 approvata; 20/20 coppie stabili verificate; R2
  confermato). Recepiti: verdetto R2 e costo (11,7 min per coppia) nel protocollo; fit osservato fallito → proceed=false
  con motivo; script notturno distingue proceed falso da errore di lettura, D1B_DONE solo con riepilogo valido;
  os.truncate. Quarto giro `D_L_CODICE_R4` lanciato; `dry4` in corso.
- **21:32 — Codex `D_L_CODICE_R4`: ACCETTO** (correzioni R3 verificate; systemd approvato; congelamento dopo `dry4` senza
  errori e semi registrati).
- **22:11 — Prova a secco finale `dry4` finita senza errori** (codice definitivo, semi fuori registro): D1 adeguato,
  calibrato, 0 instabili su 20, ciclo limite stabile; D1b 41 coppie, **0 instabili, 0 fit falliti, 0 sostituzioni**,
  verifica di stabilità esercitata (1 rifit), alternative tutte realizzabili; «non calibrato» solo perché 3 record per
  famiglia non bastano ai controlli di livello (atteso). 20 coppie in 1488 s, 40 in 2412 s su 14 processi.
- **22:12 — D-L CONGELATO.** `docs/PROTOCOL_EQ8_D_L.md` (rev. 6, SHA-256 `0ecd9f4d…bee7`), ricevuta
  `results/EQ8_D_L/FREEZE_DL.json` (`95a0c54e…2b37`, verificata), semi 44_600_000–44_699_999 registrati in
  `docs/SEED_REGISTRY.md`. Selftest OK al congelamento.
- **22:14 — PRIMA della corsa:** unità `bl-dl-notte-ora` (stanotte, fino alle 08:55) e timer `bl-dl-notte` (ogni giorno alle
  18:00, fino alle 08:55) con `reviews/AUTONOMA_20261221_SERA/dl_notte.sh` (D1 osservato → 200 repliche → D1b ripreso per
  chiave; stato in `results/EQ8_D_L/NIGHT_STATUS`). Prima lettura dei dati osservati di D-L (solo M1 in D1).
- **22:12:33 — Corsa D-L avviata:** `bl-dl-notte-ora` attiva (proprietà verificate: KillMode=control-group,
  RuntimeMaxSec 10 h 42 min → 08:55, MemoryMax 12G, MemorySwapMax 0); timer `bl-dl-notte` prossimo avvio 22/12 18:00
  (RuntimeMaxSec 14 h 55 min). Costo atteso D1 ≈ 1–1,5 h, D1b ≈ 17 h: fine prevista nella notte fra il 22 e il 23/12.
  Commit del congelamento `0155c9e`.
- **22:15 — D1, fit osservato di M1:** stabile senza riserva, ℓ = −3325,46; parametri al bordo: **q = 0** (nessun
  quenching di ampiezza), τ_b = 30 anni (superiore), T_BL = 0,5 anni (inferiore), λ_a = 3 (superiore); α₀ = 0,053,
  ω = 1,69, τ_a = 15,2 anni, T_Ω = 0,58 anni, σ = 0,155. Con q̂ = 0 il modello stimato è un oscillatore lineare sostenuto
  dal rumore (da confermare col regime in D1_ADEQUACY.json). **Conseguenza prevista per D1b (regole congelate, nessuna
  modifica):** con q̂ = 0 la ricerca dell'alternativa ad ampiezza pareggiata trova q = 0 già al primo nodo (stessa
  simulazione del nullo), quindi le alternative coincidono col nullo, δ* = 0 e la potenza si valuta «all'alternativa con δ*
  massimo, dichiarato» (§ 5): esito atteso «non decidibile per potenza». Da segnalare a Gianluca e a Codex al riconteggio.
- **23:56 — D1 finito (unità terminata, exit 0): D-L «modello inadeguato» e «non calibrato» → D1b non si esegue**
  (`D1_NON_PROCEDE`; timer `bl-dl-notte` fermato a mano, nessun altro avvio). Z_oss = 23,44 contro soglia 3,39 (criterio
  calibrato, nessuna statistica scartata); 31 fit falliti su 200 repliche (> 5%; tutti «nessuna partenza convergente»,
  267 punti d'arrivo non ammissibili in totale), 0 instabili, 0 sostituite, riserva usata in 54. Fit osservato stabile.
  Regime al parametro stimato: oscillazioni smorzate sostenute dal rumore (crescita −0,0023/anno, periodo lineare 21,3
  anni; ammissibile: periodo 21,3, sd di b 7,9). |z| maggiori: curtosi delle innovazioni di a 23,4; sd di a −19,9 (0,68
  contro 0,99 nelle repliche); autocorrelazione a 1 CR di a 16,3 (0,45 contro 0,00); di b 15,1; sd di b −13,3. Lettura
  neutra: la famiglia D-L stimata non riproduce la struttura delle innovazioni, soprattutto del poloidale. Nessun Λ, nessun
  fit di M2, τ non stimato. Riconteggi di Codex (`D_L_D1_RICONTEGGIO`) e di Claude in corso.
- **00:00 — Riconteggi di D1 concordi.** Codex CONFERMO (9/9 impronte, Z = 23,438565, soglia 3,386830, 169 riusciti e 31
  falliti, riserva in 54 con 23 recuperati, proceed=false). Claude (`claude_riconteggio_dl_d1.py`, `.out`): nessuna
  discordanza; rifit osservato identico (ℓ = −3325,460065, stabile) e regime ricalcolato uguale.
- **00:05 — Testi:** programma § 29 (D-L), voce D-L della tabella D, HANDOFF (ripresa 21–22/12). Codex `D_L_TESTO`:
  **ACCETTO** senza correzioni.
- **Fine lavoro.** S2 chiuso (§ 28); D-L chiuso a D1 con «modello inadeguato» (§ 29), D1b non eseguito per protocollo.
  Unità: `bl-dl-notte-ora` terminata, timer `bl-dl-notte` fermato; nessuna corsa in atto o programmata da questa sessione.
  Decisioni aperte per Gianluca: proseguire o chiudere il fit di dinamo (una famiglia diversa richiede un nuovo protocollo);
  M-AQ agli atti, non eseguito.
