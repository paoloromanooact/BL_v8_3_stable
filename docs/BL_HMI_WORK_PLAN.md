# Piano di lavoro BL–HMI

**Ultimo aggiornamento:** 2 dicembre 2026, ~14:45 (appendice A di BQ-D, calendario delle notti). Prima: 1° dicembre 2026, ~09:30 (esiti della notte). Prima: 30 novembre 2026, ~17:00. Primo risultato osservativo BQ-HMI e nuovo ordine dei lavori
(riquadro qui sotto). Versioni precedenti: 30 novembre ~10:30 (avanzamento della mattina); 30 novembre mattina (esito
del pilota del weekend); 27 novembre sera (prima versione concordata fra utente, Codex e Claude).

> **Stato al 2 dicembre pomeriggio.**
> - **BQ-D appendice A (non cieca), congelamento locale di Codex alle 11:19, depositato in 220bda5:**
>   - A1, L2 t₄: β_ℓ = +5,56, intervallo al 95 % [+0,64; +10,49]; P2 «modello non adeguato» (persistenza, code).
>   - A2a, USFLUX: stesso esito (+9,19 ± 2,85).
>   - A2b, senza HARP con più numeri NOAA: D1 favorito (+6,95 ± 4,55); l'aumento dell'incertezza è compatibile con la
>     perdita di leva sul flusso (metadati); il contributo della definizione delle patch SHARP resta da chiarire.
> - **§5 di BQ-D** (falsi positivi): notte 3→4 dicembre, timer di Codex. Fase 2 chiusa fino al riconteggio.
> - **A3** (predizione fuori campione, D1 contro D3 in L2): codice archiviato (c0ec92d); ricevuta dopo la prova di
>   costo; corsa nella **notte 4→5 dicembre** (approvata dall'utente).
> - **A4** (confronto di definizioni con Will 2024 e Sreedevi 2024): bozza di protocollo, fit solo dopo congelamento.
> - **SFT:** sviluppo 10/24 coppie; notte 2→3 armata; comando di verifica sulle 48 coppie archiviato (4d33f6d), da
>   usare solo dopo le 24 coppie di sviluppo, il rapporto tecnico e il congelamento del registro delle scelte.
> - **Calendario delle notti:** 2→3 SFT; 3→4 §5; 4→5 A3; poi le 14 coppie SFT rimaste e il blocco 4 G1-M0 di BQ-HMI.
> - **Sospesi:** articolo; BQ-M.

> **Stato al 30 novembre sera — cosa è cambiato.**
> - **Ordine di BQ-HMI rovesciato** (decisione dell'utente con Codex): prima i fit sull'intero campione, poi le
>   verifiche. Protocollo congelato alle 16:15 (ricevuta 187d5d6).
> - **Primo risultato osservativo:** quenching con l'attività emisferica **non rilevato**.
>   - BIC L1 (principale per il confronto M0/MQ, sensibilità euristica della penalizzazione): M0 favorito con tutte e
>     tre le penalità.
>   - L2 bayesiano: β = −2,44, intervallo al 95 % [−5,88; +1,06], P(β < 0) = 0,92.
>   - Controllo predittivo P2: «modello non adeguato» per MQ e M0 (persistenza dei residui e code).
>   - Nota: `docs/BQ_HMI_FIRST_RESULT_20261130.md`.
> - **Diventano verifiche successive**, nelle finestre 18:00–09:00: validazione incrociata (verifica a 500 particelle
>   stanotte), pacchetto P1, studio di identificabilità, studio di potenza L1 (stanotte dopo la coda BQ).
> - **Prossimo passo sul quenching: BQ-D sui soli dati HMI** (bozza rev. 1, `docs/PROTOCOL_BQ_D_HMI_DRAFT.md`):
>   confronto principale D3 contro D1 (flusso della regione a parità di attività emisferica) e nuovo candidato D6
>   (pavimento della dispersione del tilt in funzione del flusso), nato dalla diagnosi dei residui HMI. Il modello nuovo
>   va scritto, provato sui sintetici e pre-registrato prima di usarlo sui dati.
> - **SFT:** campione congelato ed estratto (24 sviluppo, 48 verifica); corsa sullo sviluppo la notte 1→2 dicembre.
> - **Priorità sul quenching (utente, 30 novembre sera):** il lavoro diurno va alla rilevazione del quenching.
>   1. Studio di potenza L1 su HMI (notte 30/11).
>   2. BQ-D in due fasi: fase 1 = il flusso della regione a parità di attività emisferica (D3 contro D1); le forme
>      solo se la fase 1 rileva una dipendenza; D6 (dispersione) sempre.
>   3. **BQ-M resta rinviato** (decisione finale dell'utente, 30 novembre sera, dopo aver visto i tempi: si torna a
>      solo HMI). Il programma multi-strumento resta scritto in `docs/QUENCHING_PROGRAM_20261130.md` per quando servirà,
>      con le tre condizioni di Codex prima di qualunque fit.
> - **SFT** continua solo nelle notti già armate, senza tempo diurno.
> - **Notte 30/11→1/12 (letta dall'avvio automatico del 1° dicembre, 09:17):**
>   - **Verifica a 500 particelle** (blocco 8, G1, L2), ricontata: M0 e MQ stabiliti a 320 estrazioni (ESS dei pesi
>     120 e 125, MCSE 0,063 e 0,060, training 6/6). **Regola congelata (§00 punto 6): la validazione incrociata usa
>     500 particelle.**
>   - **Blocco 3** a 500 particelle (G0 e G1, M0 e MQ): 4/4 stabiliti a 240 estrazioni, circa 0,4–0,8 h per corsa.
>   - **Blocco 4:** 3/4 stabiliti; G1-M0 fallimento tecnico del training (5/6 coordinate), da rifare con la stessa
>     configurazione in una notte libera.
>   - **Studio di potenza L1 HMI** completo (80 repliche, 25 s l'una): rilevazioni 1/20 a β = 0, 2/20 a −1, 3/20 a
>     −2,5, 13/20 a −5 (dettagli nella nota del risultato).
> - **2 dicembre:**
>   - **SFT:** sviluppo 10/24 coppie (notte 1→2); notte 2→3 armata con il tetto di memoria corretto.
>   - **BQ-D:** congelato (99b3eb8) e fase 1 sui dati HMI eseguita (4d45cdb). Risultato **preliminare**: dipendenza
>     dal flusso rilevata con la regola congelata, nella direzione **opposta** al quenching locale (β̂_Φ = +9,5 ± 3,3),
>     con margine quasi nullo alla penalità N_record. Verifica sintetica del §5 alla prima notte BQ libera.
>   - **Ricerca bibliografica sugli articoli completi** (quenching; sorgente BL e campo polare) avviata su richiesta
>     dell'utente.
> - Le sezioni sotto descrivono il percorso precedente e restano come storico.

File vivo: si aggiorna sempre questo file, con una riga qui sopra (data e motivo); le versioni precedenti restano nella
storia di git. Il piano generale resta `docs/BL_WORK_PLAN.md`. Unica modifica rispetto al testo condiviso: la correzione degli SHA del manifesto del
weekend, che era «da fare», risulta fatta (commit f9205ff, cartella `preflight_lf`).

## Obiettivo scientifico generale

Capire quanta parte del campo polare osservato è spiegata dalla sorgente Babcock–Leighton misurata nelle regioni
attive e con quale incertezza.

Il progetto ha due linee scientifiche:

1. Quenching del tilt. Stabilire se l'attività solare riduce il tilt medio delle regioni bipolari, quanto è grande
   l'effetto, da quali variabili dipende e quale forma lo descrive.
2. Sorgente e trasporto superficiale. Verificare se il bipolo del catalogo rappresenta adeguatamente la mappa
   magnetica e se il modello di trasporto riproduce l'evoluzione osservata e il contributo al campo polare.

La fase attuale usa solo HMI. Le analisi con più strumenti e più cicli vengono dopo. Piano generale:
`docs/BL_WORK_PLAN.md`.

## 1. BQ-HMI — Il primo confronto bayesiano

Obiettivo. Stimare quanto potrebbe essere forte il quenching e capire se i dati HMI permettono di distinguerlo da una
variazione temporale della legge di Joy, cioè della relazione fra tilt e latitudine.

Il modello M0 descrive il tilt senza il termine di quenching. MQ aggiunge il termine β aᵢ sinλᵢ, dove aᵢ rappresenta
l'attività. Un β negativo indica una pendenza di Joy più debole quando l'attività aumenta. La sensibilità alla
variazione temporale di Joy va provata in entrambi i modelli e fa parte di BQ-HMI.

### Già ottenuto

- L1 gaussiano: riferimento analitico e riconteggio indipendente verificati sui sintetici.
- L2/L3 robusti: sviluppato il calcolo predittivo sequenziale SMC. Sul blocco da 395 record, la vecchia quadratura L2
  spostava il log-punteggio di circa 0,26. La quadratura in log λ è ora nel codice. In L3, la gestione delle
  preimmagini e il controllo della coda usano la stessa routine anche durante il ringiovanimento.
- Media sugli iperparametri ψ: il driver salva i contributi per catena e iterazione. Il verificatore ricalcola
  log-punteggio, ESS dei pesi ed errore Monte Carlo (MCSE). La sonda da 12 estrazioni sul blocco grande ha misurato
  circa 71 secondi per valutazione SMC in L2 e 101 in L3. L'ESS dei pesi era 5,85 su 12 in L2 e 4,25 su 12 in L3. I
  punteggi sono rimasti non stabiliti.
- Bridge e Savage–Dickey: controllo numerico del Bayes factor per L1. Su 30 repliche indipendenti, la dispersione
  osservata della differenza, 0,062–0,064, è risultata circa 15–20% sopra il MCSE previsto, 0,054. 28 repliche su 30
  erano entro due errori standard. Prima di adottare un margine fisso va verificato se lo scarto si ripete su altri casi
  o più repliche.
- Risultato osservativo precedente: l'analisi T3 del quenching resta inconclusiva. La stima era negativa e l'intervallo
  comprendeva zero. Bozza BQ-HMI: `docs/PROTOCOL_BQ_HMI_DRAFT.md`.

### Da fare adesso

1. Finire il pilota comparativo. È partito alle 17:02 sul blocco 8, da 395 record, con risposta sintetica G1. Esegue
   M0 e MQ in L2 e L3, una corsa alla volta. Il training di L2–M0 ha già superato i controlli.
2. Decidere separatamente per L2 e L3. Entrambi i modelli devono superare la diagnostica del training e ottenere ESS
   dei pesi ≥ 100 e MCSE del log-punteggio ≤ 0,1. Il checkpoint a 40 estrazioni serve a leggere costo e concentrazione
   dei pesi. I checkpoint decisionali sono 120, 160 e 200, in un unico lancio. Fit e contributi già calcolati vengono
   riusati all'interno della corsa.
3. Cambiare strategia se il pilota fallisce. Se il problema è il training, si rivedono catene e riscaldamento. Se
   dominano pochi pesi, si studia come migliorare la media sulle ψ. Se domina il rumore SMC, si valuta il budget di
   particelle o repliche. L3 avrà una verifica propria se resta sotto soglia a 200 estrazioni. Qualunque correzione si
   prova sullo stesso blocco e sulla stessa risposta prima di estenderla.

### Esito del pilota (weekend 27–29 novembre, sintetico, blocco 8, risposta G1)

- A 200 estrazioni ψ tutti e quattro i fit hanno superato la diagnostica del training, ma nessun punteggio è
  risultato stabilito:
  - L2: ESS dei pesi 64 (M0) e 77 (MQ), MCSE 0,104 e 0,093;
  - L3: ESS 80 e 66, MCSE 0,085 e 0,100.

  **Entrambi i rami si fermano**, per precisione (ESS dei pesi < 100). Nessuna estensione.
- Costo per corsa: fit circa 6 min, SMC circa 4,2–4,4 h (circa 70 s per valutazione, simile in L2 e L3). Il pilota
  ha richiesto circa 17,5 h in serie.
- Prova diagnostica (supervisore di Codex), L2 fino a 400 estrazioni: M0 e MQ entrambi stabiliti (ESS 150 e 164, MCSE
  0,064 e 0,054), circa 8,5 h ciascuno. La concentrazione dei pesi si risolve con più estrazioni, a costo doppio.
- Da decidere: budget di estrazioni ψ (400?) e/o distribuzione lungo le catene; prova a 400 anche per L3; nuova stima
  dei costi per i blocchi.

### Avanzamento del 30 novembre

- **Confronto L2 per blocchi** (sintetico, G0 e G1 × M0 e MQ, tetto 400, checkpoint 240/320/400, una corsa alla
  volta; `reviews/BQ_BLOCKS_L2_20261130/`):
  - blocco 5 (22 record) completo, 4/4 stabiliti a 240 estrazioni, 29,8 min in tutto;
  - blocco 6 (102 record) in corso: 2/4 stabiliti a 240 alle 10:17, circa 12 min per corsa.
- **Bozza BQ-HMI rev. 5 / 5.1** (`docs/PROTOCOL_BQ_HMI_DRAFT.md`, non congelata):
  - configurazione operativa e soglie vincolanti;
  - confronto principale L2 senza v, buffer 11, 20 corse, con budget aperto;
  - sensibilità in ordine: v HN20, buffer 22, solo in avanti, L3;
  - regola degli 8 blocchi; posteriore sull'intero campione nel budget;
  - zone dei semi dei fit HMI (36_414_000–36_457_999).

  Lista dei punti mancanti: `docs/BQ_HMI_FREEZE_CHECKLIST_20261130.md`.
- **Registro dei semi** (`docs/SEED_REGISTRY.md`); base dello studio S-ID spostata a 36_504_500.
- **Modifiche al codice del §6quater.6**, in un worktree separato, da integrare dopo il blocco 6:
  - checkpoint validi solo sulla griglia, con il prefisso interrotto solo diagnostico;
  - tetto in ore su fit + SMC;
  - semi come parametri;
  - T/S in L3;
  - riconteggio con ID e hash;
  - controllo per likelihood sui blocchi.
- **Prove preparate, da lanciare in quest'ordine a macchina libera:** 500 contro 1000 particelle
  (`scripts/bq_smc_particles_500.py`), poi riscaldamento S-ID 300 contro 1000
  (`reviews/BQ_SID_WARMUP_20261130/run.sh`).
- **Resoconto del weekend:** `docs/BQ_WEEKEND_PILOT_REPORT_20261130.md` (Codex, numeri ricontrollati).

### Programma del weekend, subordinato al pilota (testo del 27 novembre)

- La finestra concordata è venerdì alle 19:00 → lunedì alle 09:00, pari a 62 ore. Il pilota preparatorio è partito
  prima. Dalle 06:00 di lunedì si smette di avviare nuovi fit.
- L'estensione attende una decisione esplicita. Per i soli rami promossi, si parte dai blocchi 5 e 6, con G0 senza
  quenching e G1 con quenching. In ciascun confronto M0 e MQ usano la stessa risposta e le stesse maschere.
- Il blocco 3 entra se si può completare per intero con il tetto di 200 estrazioni. Altrimenti si usa il blocco 4 come
  riserva. La scelta dipende dai tempi e dallo stato delle corse, senza guardare quale modello vince.
- Con meno di otto blocchi comuni sufficientemente precisi, consegniamo i risultati per blocco e lasciamo aperta la
  classifica complessiva.
- Manifesto: **fatto** (f9205ff). I CSV sono rigenerati in LF in `reviews/BQ_WEEKEND_20261127/preflight_lf`, con lo
  stesso contenuto. Gli SHA sono verificati da un clone nuovo. Il manifesto del pilota attivo
  (`reviews/BQ_WEEKEND_20261127/preflight`, CRLF) è conservato intatto. L'estensione
  (`reviews/BQ_WEEKEND_20261127/launch_extension.sh`) usa `preflight_lf` ed è pronta ma non avviata.

### Altri punti BQ ancora aperti

- Particelle e repliche. Sganciare il confronto SMC dalla coda S-ID sospesa. Lo script preparato confronta 1×1.000,
  1×2.000 e 2×1.000 particelle. Per decidere se 500 bastano serve una prova dedicata sullo stesso blocco, con la stessa
  risposta e lo stesso ψ. Si valuta dopo il pilota, in isolamento.
- S-ID e identificabilità. Conservare le tre catene già salvate e decidere se chiudere i 13 processi sospesi. Il
  prossimo pilota sarà separato, con 1.500 estrazioni per catena come base e un confronto fra 300 passi di riscaldamento
  e un riscaldamento più lungo. Riprogrammare l'esportazione per il riconteggio su insiemi completi di catene. Lo
  studio esteso e le repliche L3 restano da dimensionare.
- Ordine delle estrazioni di ψ. Prima dei fit osservativi, verificare se conviene distribuire le estrazioni lungo ogni
  catena anziché usare i primi prefissi dopo il riscaldamento. Fissare la regola in anticipo, salvare gli indici e
  verificarne l'effetto sul MCSE.
- Registro dei semi. Tenere nel repository un registro unico di intervallo, uso e script, con controllo delle
  collisioni e indicazione dei riusi intenzionali nei confronti appaiati.
- Analisi HMI. Congelare protocollo, prior, diagnostica, prodotti e regole di confronto prima dei fit osservativi. Il
  risultato scientifico dovrà riportare stima e intervallo credibile di β, probabilità che sia negativo, evidenza
  relativa dei modelli e capacità predittiva sui periodi lasciati fuori.

## 2. BQ-D — Termini e forme del quenching

Obiettivo. Dopo BQ-HMI, capire da quali variabili dipende il quenching e quale forma descrive meglio l'effetto. Anche
questa fase è bayesiana.

- Fissare prima dei nuovi fit pochi candidati, per esempio attività emisferica e flusso della singola regione.
- Confrontare poche forme motivate, per esempio lineare e saturante, con criteri comuni di valutazione.
- Riportare se i dati distinguono i candidati e quanto la conclusione dipende dalle ipotesi.
- La dipendenza dalla forza del ciclo richiede più cicli e va alla fase multi-strumento. L'attività delle regioni vicine
  attende una classificazione dei raggruppamenti. Piano BQ-D: in `docs/BL_WORK_PLAN.md`.

## 3. P1, C, A1 e SFT — Sorgente e verifica osservativa

Obiettivo. Verificare se il bipolo del catalogo riproduce il comportamento della mappa magnetica completa quando
entrambi vengono fatti evolvere con lo stesso modello SFT. Poi confrontare l'evoluzione simulata con mappe HMI
successive.

| Voce | Risultato o prossimo passo |
|---|---|
| P1 — Catalogo HMI | Costruito su 14.195 record e 7.133 HARP, da maggio 2010 a settembre 2026. Il confronto con BARD sostiene le convenzioni geometriche nel campione verificato. La validazione dell'ampiezza assoluta della sorgente resta aperta. |
| C — Ripetibilità | Concluso. Misura su 82 coppie reali a 1–2 ore, riconteggio indipendente 19/19. Scarto centrato del dipolo relativo 0,0088. Dispersione del tilt 3,13° sulla mappa grezza e 1,26° sui pixel P1. È un riferimento empirico sulle differenze a breve distanza. |
| C — Confronto rinviato | Dopo il congelamento del campione del pilota osservativo, confrontare dai soli metadati la copertura dei due bacini per flusso, latitudine e distanza dal meridiano. |
| A1 — Verifica numerica | Congelato e pushato. Testo 9fa6b93, ricevuta 00355af. Resta la decisione separata sull'avvio della corsa mappa–bipolo. |
| SFT — Evoluzione osservata | Verificare la disponibilità delle coppie con gli orari effettivi negli header, fissare la separazione fra sviluppo e verifica, quindi confrontare le simulazioni con mappe successive a 1–4,5 giorni. Conservare e ricontare i prodotti prima di interpretare la verifica. |

Rapporto C: `docs/SFT_HMI_REPEATABILITY_C_REPORT_20261127.md`. Bozza del pilota osservativo:
`docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md`.

### Ripetibilità vicino al meridiano — in programma per venerdì 11 dicembre 2026

Dopo B1, in una finestra libera da corse concorrenti, riprendere le misure C già archiviate.
Prima della lettura del sottocampione, fissare la finestra principale sulla base del solo censimento
dei metadati. Proposta: entrambi gli istanti entro ±10° dal meridiano, con ±5° e ±15° come
sensibilità. Sono disponibili rispettivamente 16, 10 e 20 coppie già misurate, in 14, 9 e 18
componenti. Il conteggio nell'inventario iniziale è 124, 101 e 147 coppie.

Usare le differenze a 1–2 ore già misurate su C_fin, con lo stesso peso per componente del rapporto C.
Riportare numero di coppie e componenti, copertura e scale per dipolo, flusso, separazione e tilt.
Il risultato descrive la ripetibilità vicino al meridiano. La stima dell'errore della singola mappa
richiede un protocollo dedicato e dati aggiuntivi per trattare evoluzione e correlazione temporale.
Nell'inventario esistente non risultano terne consecutive con passi nominali di un'ora. Il confronto BT
completato resta quello del protocollo congelato.

Fonti: [rapporto C](SFT_HMI_REPEATABILITY_C_REPORT_20261127.md) e
[nota sull'errore osservativo](NOTA_ERRORE_OSSERVATIVO_SFT_BT_20261209.md).

## 4. BT — Confronto bayesiano del trasporto

Obiettivo. Stabilire se SFT prevede l'evoluzione osservata meglio di riferimenti semplici, come persistenza e sola
rotazione differenziale.

Dopo i piloti SFT, fissare l'osservabile principale, oggi proposto come dipolo assiale locale, e definire il modello
d'errore. Vanno tenuti distinti errore della mappa iniziale, errore della mappa successiva, correlazione fra le due
mappe e discrepanza fra simulazione e Sole. C dà una scala a 1–2 ore. Il trasferimento a intervalli di giorni va
specificato e verificato usando lo sviluppo, prima del confronto sulle osservazioni riservate alla verifica. Bozza BT:
`docs/PROTOCOL_BT_HMI_DRAFT.md`.

## 5. P — Bilancio finale del campo polare

Obiettivo. Combinare sorgente, quenching e trasporto per verificare quanto campo polare HMI viene riprodotto, con quale
incertezza e quanto cambia la ricostruzione includendo il quenching. È il traguardo scientifico del progetto e richiede
un protocollo proprio dopo le verifiche precedenti.

## Decisioni già fissate e lavori rinviati

- CPU e memoria. Codex e Claude scelgono il parallelismo in base al lavoro completato all'ora. Per SMC L2/L3 si fa una
  corsa alla volta, con un thread numerico. Per slice S-ID la configurazione misurata migliore è 12 processi a un thread,
  quando gira da sola sulla stessa macchina. Regola condivisa: `docs/HANDOFF.md`.
- T5-D2. La lettura descrittiva è chiusa. Un eventuale nuovo metodo per T5 resta futuro e richiede protocollo e
  validazione propri.
- Fase futura. BQ multi-strumento con MWO/MDI e più cicli è rinviato. I nests restano sospesi. SINDy e S42 sono separati
  dalla coda BL–HMI.
