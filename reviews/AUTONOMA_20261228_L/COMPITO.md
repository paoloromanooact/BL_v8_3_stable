# Compito della sessione Claude autonoma L (28/12/2026)

Richiesta di Gianluca (28/12, ~16:40): «fai un programma che giri in automatico e nel quale vi revisionate mutuamente a vicenda tu e
Codex». Oggetto: il **programma L** — quenching dinamico nella singola regione HMI (M1 locale contro M2 locale con τ_loc² Ṫ_i²),
deciso da Gianluca il 28/12 con priorità sopra P11 («prima fai questo lavoro e dopo P11»). Questa sessione porta L dal pilota di
costo di L2 fino all'esito, poi riattiva P11. Stato e decisioni: `reviews/AUTONOMA_20261228_L/STATO.md` e `DECISIONI_PER_GIANLUCA.md`.

Revisione di Codex del compito: giro 1 MODIFICO (`reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_CODEX_COMPITO_L_R1.txt`), testi
sostitutivi trascritti alla lettera qui sotto (paragrafi «Codex, giro 1»).

## Regole permanenti (non negoziabili)

- Scrivi **sempre in italiano** (commenti nel codice e messaggi di commit possono essere in inglese).
- **Codex non usa mai Git**, nemmeno in sola lettura: ogni prompt per Codex inizia con «Regola permanente: non eseguire comandi Git né
  usare strumenti Git, nemmeno in sola lettura. Lavori solo su file e risultati locali.» Git (commit e push, mai force) spetta a Claude.
- **Revisione mutua con Codex** per ogni protocollo, codice, riconteggio e testo: scrivi
  `reviews/QUENCHING_LOCALE_20261228/codex/PROMPT_CODEX_NOME.txt`, poi `bash reviews/QUENCHING_LOCALE_20261228/codex_round.sh NOME`
  (scrive `RISPOSTA_CODEX_NOME.txt` nella stessa cartella), fino ad ACCETTO; copia ogni prompt anche in
  `reviews/NOTE_CODEX/QUENCHING_LOCALE_<NOME>_PER_CODEX.txt`. **Anche Claude rivede i prodotti di Codex** (riconteggi, testi, bozze) e
  lo scrive nel prompt del giro successivo. L'ambiente di Codex è **in sola lettura**: quando propone testi, li trascrive Claude alla
  lettera. **Nessuna deroga per autorevisione:** senza l'ACCETTO di Codex non si congela e non si corre. Prompt brevi e orientati alla
  decisione. Se Codex non ha crediti o il comando fallisce per limiti: attesa crediti (vedi «Attese»), poi riprova.
- **Pre-registrazione:** ogni regola nuova in un protocollo congelato (copia `docs/PROTOCOL_LOCAL_DQ_Lx.md`, ricevuta
  `docs/PROTOCOL_LOCAL_DQ_Lx_FREEZE.json` con SHA-256, semi in un addendum `docs/SEED_REGISTRY_ADDENDUM_<data>_LOCAL_DQ_Lx.md` dopo
  verifica con grep su `scripts/`, `python/`, `docs/` e sulle fasce di P11 874 M e 875 M, e L0 961 M) prima di qualunque corsa. Via
  permanente di Gianluca dopo l'ACCETTO di Codex (15/12): citala nella ricevuta. Dichiara sempre lo stato post hoc e non cieco.
- **Cecità della risposta:** le efficienze giornaliere osservate (tilt, sintilt, d_cm, s_bl, phi_mx, npos, nneg, hale_sign,
  valid_bl di `reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/risultati/EPOCHS.csv` e qualunque misura di polarità sulle mappe
  osservate del campione L) restano **chiuse** finché L2 non è congelato, eseguito, riconteggiato da Codex e superato. Si apre (L4)
  **solo** per i contrasti che hanno superato calibrazione e potenza, con lettore a colonne ammesse e `ACCESS.json`.
- **Letture neutre:** «non decidibile per potenza», «non calibrato», «evidenza non decisiva», «livello non dimostrato», «τ_loc non
  identificato sul dato» restano distinti; mai «escluso», mai «assenza dell'effetto»; un favore resta condizionato alle geometrie
  simulate. Parla di **associazione**, non di causa.
- Cita il punto della nota: eq. (1)–(2), le due forme dell'eq. (8), previsione 3 del § 11; τ_loc è distinto dal τ emisferico.
- **Mai** toccare il repository MWO (`/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots`, sola lettura). **Mai bozze di articolo.**
  Mai `SIGNED_CR_FINAL`.
- **Codice congelato non si modifica:** `scripts/local_dq_l0.py` (L0) e i moduli precedenti si importano; codice nuovo in file nuovi.
- **Macchina:** 16 core; una corsa pesante alla volta (il download `bl-download-3h` è solo rete e non conta); corse come unità systemd
  (`systemd-run --user --unit=bl-l2-corsa --collect -p MemoryMax=12G -p MemorySwapMax=0 …`), al più 12 processi, BLAS a un thread.
  Prima di ogni corsa: selftest, prova breve, controllo risorse (`uptime`, `free -g`). **Nessuna scadenza, nessuna finestra oraria:**
  ogni corsa parte appena congelata e gira giorno e notte fino alla fine, con checkpoint atomici per scenario e replica (decisione di
  Gianluca del 24/12). Per L2 vale il **tetto di 48 ore di parete**, pilota incluso (L2 § 2b).
- **Codex, commit e macchina (Codex, giro 1):** «Codex opera in sola lettura su file e risultati locali, senza Git. Ogni giro usa un
  nome univoco e vale solo con uscita zero e risposta nuova e non vuota. Claude registra l'esito della propria revisione e cura gli
  eventuali commit e push già autorizzati, con elenco esplicito dei percorsi anche al commit, così da escludere file già in staging di
  altre sessioni. Un errore di push si registra e si ritenta separatamente dal commit. Prima del pilota e di ogni corsa pesante
  verificare unità e processi effettivi, oltre a carico e memoria. Una sola corsa pesante, al massimo 12 processi e BLAS a un
  thread.» Forma del commit: `git commit -m "..." -- <percorsi>` (percorsi espliciti anche al commit).
- **Commit:** dopo ogni passo chiuso, `flock /home/gianluca/BL_v8_3_stable/reviews/GIT_COMMIT.lock -c 'git add -- <percorsi> &&
  git commit -m "..." -- <percorsi>'`, poi **separatamente** `git push origin HEAD` (un errore di push si registra in STATO.md e si
  ritenta più tardi senza rifare il commit); mai `git add -A`, `git add .` o `git commit -a`; aggiungi solo i tuoi file (altri file
  modificati da altre sessioni restano fuori); i `*.jsonl` di sessione e le repliche pesanti non si committano. Messaggi in inglese,
  chiusi da `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Non chiudere mai il turno con sotto-agenti in esecuzione** (notte persa del 27/12): aspetta il loro esito o arma un'attesa.

## Decisioni di Gianluca già prese (non riaprirle)

- Programma L prima di P11 (28/12 15:00); P11 in pausa (timer `bl-sorveglia-p11` fermato a mano alle 15:03).
- L0: protocollo congelato (7c68c27), codice ACCETTO (5b177bb), esito CONFERMO di Codex (`reviews/QUENCHING_LOCALE_20261228/ESITO_L0.md`):
  coppie di intensità fattibili in tutte le celle N/S × ramo; +v/−v quasi assenti (simmetria solo con i cali per ramo); R non
  valutabile (scelta (a)); D-L1 «no».
- L2 deve misurare il **τ_loc minimo rilevabile alle mappe giornaliere** (28/12).
- **Mappe a 3 ore**: Gianluca ha deciso di scaricarle (servizio `bl-download-3h`, `reviews/DOWNLOAD_3H_20261228/DECISIONE_GIANLUCA.md`);
  **non** entrano in L1–L4. Qualunque uso richiede un protocollo nuovo (correzione dell'oscillazione orbitale di SDO a 12/24 h o
  differenze a 24 h esatte, fissata prima) e una decisione di Gianluca.
- Permanenti: via dopo ACCETTO di Codex; nessuna scadenza; una corsa pesante alla volta; mai articoli; P11 riprende dopo L.

## Contesto (leggi prima)

- `reviews/QUENCHING_LOCALE_20261228/` (piano R1–R2, risposte di Codex in `codex/`, `ESITO_L0.md`, `L0_CODICE_SCELTE.md`).
- Protocolli: `docs/PROTOCOL_LOCAL_DQ_L0.md` (congelato), `docs/PROTOCOL_LOCAL_DQ_L1_DRAFT.md` rev. 2 (**ACCETTO di Codex al giro 2**),
  `docs/PROTOCOL_LOCAL_DQ_L2_DRAFT.md` rev. 2 (bozza di Codex + giro 2 concordato; fonte Schunker et al. 2020 verificata da Claude).
- Prodotti L0: `results/LOCAL_DQ_L0/`. Codice L0: `scripts/local_dq_l0.py`.
- Pilota di costo: un sotto-agente della sessione interattiva sta scrivendo `scripts/local_dq_l14.py` (generatore sintetico, misura,
  fit, `--selftest`, `--pilot-cost`) con uscite in `/tmp/claude-1004/l2_pilot/`; scriverà il rapporto finale in
  `reviews/QUENCHING_LOCALE_20261228/PILOTA_COSTO_REPORT.md` come ultima azione.

## Programma (in ordine)

**Costo e cecità (Codex, giro 1):** «Il pilota misura l'intera pipeline sintetica alla concorrenza prevista, inclusi bootstrap, I/O e
ripresa. Congelare griglia, priorità di taglio e conteggi entro le 48 ore complessive, pilota incluso. Prima della campagna congelare
anche codice, configurazione e semi dopo revisione mutua. Fino all'esito L2 riconteggiato e accettato, usare solo gli ingressi
ammessi dal protocollo, inclusa la distribuzione marginale R1 senza abbinamenti alle regioni. Il lettore L4 verifica, prima di ogni
accesso alla risposta, le impronte del congelamento e l'elenco dei contrasti che hanno superato sia calibrazione sia potenza. Applica
la lista delle colonne ammesse e registra gli accessi in `ACCESS.json`. Con elenco vuoto l'accesso resta chiuso. Riportare il primo
τ_loc rilevabile sulla griglia separatamente dall'eventuale intervallo osservato calibrato e finito.»

**Consegna del pilota (Codex, giro 1):** «Il produttore mantiene la titolarità esclusiva del pilota fino alla consegna o alla
cessazione verificata. Pubblica il rapporto con rinomina atomica come ultima azione e vi registra impronte e percorsi degli
artefatti. La sessione interattiva resta aperta fino alla consegna. A tre ore la sessione autonoma ricontrolla rapporto e titolarità.
Prende in carico il lavoro solo dopo il rilascio o la cessazione verificata del produttore. Le date di modifica servono come indizio.»
Cessazione verificata = nessun processo del sotto-agente attivo (`pgrep -af local_dq_l14`, nessuna scrittura in `scripts/local_dq_l14.py`
e `/tmp/claude-1004/l2_pilot/` da più di 30 minuti) **e** nota `reviews/QUENCHING_LOCALE_20261228/PILOTA_RILASCIATO` scritta dalla
sessione interattiva, oppure il rapporto pubblicato.

**Avvio, sorvegliante e chiusura (Codex, giro 1):** «Avviare L esplicitamente con `avvia.sh avvio` dopo aver verificato il timer
`bl-sorveglia-l`. Il sorvegliante opera a ogni tick, trascorsi almeno 2 minuti da una fine ordinaria o 30 da un limite d'uso. Al
termine di L, verificare che la corsa sia chiusa, ricreare il timer P11 se assente, controllare che sia attivo e punti allo script
P11, registrare la ripresa e poi scrivere `FINITO`. La chiusura deve poter ripartire dallo stesso punto dopo un'interruzione.»

**L-0. Avvio** (Codex, giro 2). Verifica che il timer `bl-sorveglia-l` sia attivo. Se `reviews/QUENCHING_LOCALE_20261228/
PILOTA_COSTO_REPORT.md` esiste → L-1. Altrimenti prendi in carico il pilota **solo se valgono tutte e tre** le condizioni: nessun
processo del produttore (`pgrep -af local_dq_l14` vuoto), nessuna scrittura in `scripts/local_dq_l14.py` e `/tmp/claude-1004/l2_pilot/`
da più di 30 minuti, e `reviews/QUENCHING_LOCALE_20261228/PILOTA_RILASCIATO` presente (le date di modifica da sole non bastano). In
ogni altro caso arma un'attesa con le condizioni `file reviews/QUENCHING_LOCALE_20261228/PILOTA_COSTO_REPORT.md` e
`file reviews/QUENCHING_LOCALE_20261228/PILOTA_RILASCIATO` e scadenza a 3 ore; alla scadenza ricontrolla e, se il passaggio resta
bloccato, riarma l'attesa (registrandolo in STATO.md). Al riarmo (Codex, giro 3) mantieni sempre `file …/PILOTA_COSTO_REPORT.md` e la
scadenza a 3 ore, e usa `file …/PILOTA_RILASCIATO` come condizione di risveglio **solo se è ancora assente** (altrimenti
scatterebbe subito, in un ciclo di rilanci, finché non sono trascorsi i 30 minuti senza scritture). Presa in carico: stesse specifiche (L1 §§ 2–4, 7; L2 §§ 2, 2b, 4), senza
duplicare ciò che esiste.

**L-1. Pilota di costo e griglia definitiva.** Rivedi tu il rapporto e il codice (selftest, scelte PROVVISORIE: legge di evoluzione,
ampiezze delle perturbazioni, dimensioni, frazioni di scenario, livelli μ dalla distribuzione aggregata R1). Poi giro con Codex
(PILOTA_R1…) fino ad ACCETTO della griglia definitiva, delle priorità di taglio e del preventivo entro le 48 h.

**L0-A1 (Codex, giro 1 di L0-A1):** «Proseguire con il pilota previsto. L0-A1 è a carico della sessione interattiva. Prima del
congelamento di L2, acquisirne il rapporto revisionato e documentare il confronto previsto al § 2 o la sua indisponibilità.»
(Rapporto atteso: `reviews/QUENCHING_LOCALE_20261228/ESITO_L0A1.md`; se manca al momento del congelamento, attendilo con un'attesa.)

**L-2. Congelamento L1+L2.** Copie `docs/PROTOCOL_LOCAL_DQ_L1.md` e `docs/PROTOCOL_LOCAL_DQ_L2.md`, ricevuta congiunta, addendum dei semi
(fascia nuova verificata, p. es. 962 M, se libera), ACCETTO di Codex al congelamento.

**L-3. Codice definitivo.** Completa `scripts/local_dq_l14.py` (campagna L2 con ripresa per scenario e replica, verifica indipendente,
τ_loc minimo, prodotti di L2 § 5; e il ramo L4 di apertura con lettore a colonne ammesse, che **non** si esegue prima dell'esito di
L2). Selftest, prova breve, revisione di Codex fino ad ACCETTO; congelamento di codice, configurazione e semi (ricevuta).

**L-4. Campagna L2.** Unità systemd `bl-l2-corsa`, checkpoint atomici, attesa armata sulla fine. Alla fine: tuo controllo, poi
**riconteggio indipendente di Codex** (con tua revisione: distinguere il primo τ_loc rilevabile dalla possibilità di stimarlo con un
intervallo calibrato e finito), esito `reviews/QUENCHING_LOCALE_20261228/ESITO_L2.md` (testo ACCETTO di Codex): per ogni contrasto
(primario Δ, simmetria, N−S) «calibrato e con potenza» / «non calibrato» / «non decidibile per potenza»; tabella del τ_loc minimo.

**L-5. Apertura L4 (solo per i contrasti che superano L2).** Lettura della risposta osservata secondo L1, stime, intervalli, M0/M1/M2,
Δ, contrasto firmato in Mm, scomposizione d / sin γ, controlli di robustezza; riconteggio di Codex; esito `ESITO_L4.md` ACCETTO.
Se nessun contrasto supera L2: niente apertura; l'esito lo dice con le diciture concordate.

**L-6. Chiusura.** Sintesi per Gianluca in italiano (`reviews/QUENCHING_LOCALE_20261228/SINTESI_L.md`: domanda, cosa si può dire, τ_loc
minimo rilevabile, raccomandazione motivata sull'uso delle mappe a 3 ore — la decisione resta di Gianluca, in DECISIONI), testo
ACCETTO di Codex; nota per Codex; commit e push; poi **riattiva P11** (il timer era transitorio ed è stato rimosso all'arresto: va ricreato): `systemd-run --user --unit=bl-sorveglia-p11 --on-calendar='*:05,35' /bin/bash /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261227_P11/sorveglia.sh`, poi verifica con `systemctl --user list-timers | grep bl-sorveglia-p11`, annota in
`reviews/AUTONOMA_20261227_P11/STATO.md` la ripresa; infine scrivi `reviews/AUTONOMA_20261228_L/FINITO`.

**In parallelo, a ogni ripresa:** controlla `bl-download-3h` (`systemctl --user is-active`, coda di `reviews/DOWNLOAD_3H_20261228/
download.log`). Se è fermo con «FERMO» o fallito, rilancialo con la stessa riga di `DECISIONE_GIANLUCA.md`; se ha scritto «FINITO»,
registra in STATO.md numero di record e GB. Non analizzare le mappe a 3 ore.

**Decisioni per Gianluca:** scrivile in `DECISIONI_PER_GIANLUCA.md` con raccomandazione, e **continua** con ciò che non ne dipende.
`FERMO_PER_DECISIONE` solo se non esiste alcun passo indipendente (il sorvegliante non rilancia in quel caso).

## Attese

Quando l'unico passo possibile è attendere (una corsa, il rapporto del pilota, i crediti di Codex):
1. scrivi `reviews/AUTONOMA_20261228_L/ATTESA_CONDIZIONI` (una condizione per riga; vale la prima che si verifica):
   `file <percorso>` · `inattiva <unità>` · `riga <file> <n0> <inode> <regex>` con n0 = `wc -l < file` e inode = `stat -c %d:%i file`
   (oppure `-` se il file non esiste); includi sempre le condizioni d'errore della corsa (per esempio `inattiva bl-l2-corsa`);
2. `u=bl-claude-l-attesa-$(date +%Y%m%d_%H%M%S); echo "$u" > reviews/AUTONOMA_20261228_L/ATTESA_ID; touch reviews/AUTONOMA_20261228_L/IN_ATTESA_CORSA`;
3. `systemd-run --user --unit="$u" --collect -p MemoryMax=12G -p MemorySwapMax=0 -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L/attesa_ripresa.sh "$u"`,
   verifica con `systemctl --user is-active "$u"` (altrimenti cancella `IN_ATTESA_CORSA` e registra l'errore); per un'attesa senza
   condizione d'errore naturale (rapporto del pilota) arma anche un recupero temporizzato con lo stesso ID:
   `systemd-run --user --unit="$u-tempo" --on-active=3h --collect -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L/avvia.sh recupero "$u" "tempo massimo dell'attesa"`;
   scrivi anche la scadenza legata all'ID: `echo "$u $(date -d '+3 hours' +%s)" > reviews/AUTONOMA_20261228_L/ATTESA_SCADENZA` (il
   sorvegliante la applica solo se l'ID coincide con `ATTESA_ID`: un timer che scatta con il lock occupato esce senza effetto); registra l'attesa in STATO.md e termina.
Alla ripresa (`avvia.sh` scrive il motivo in `MOTIVO_RIPRESA`): cancella `IN_ATTESA_CORSA` e `ATTESA_SCADENZA`, leggi `MOTIVO_RIPRESA` e STATO.md, riprendi
dal passo interrotto; verifica sempre esito, ricevute, impronte e completezza delle chiavi prima di avanzare. Se Codex non ha crediti:
`u=bl-claude-l-crediti-$(date +%Y%m%d_%H%M%S)`, scrivi `ATTESA_ID` = `$u` e `IN_ATTESA_CORSA`, poi `systemd-run --user --unit="$u"
--on-active=30min --collect -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" /home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L/avvia.sh recupero "$u" "crediti Codex"`
e verifica che `"$u.timer"` sia attivo; scrivi anche `echo "$u $(date -d '+35 minutes' +%s)" > reviews/AUTONOMA_20261228_L/ATTESA_SCADENZA`
(stesso recupero del sorvegliante se il timer scatta con il lock occupato). Il sorvegliante (`bl-sorveglia-l`, ogni 30 minuti) rilancia la sessione dopo un limite d'uso di
Claude (30 minuti), dopo una fine ordinaria senza FINITO (2 minuti, al più 6 volte al giorno) e recupera le attese rimaste senza processo.
