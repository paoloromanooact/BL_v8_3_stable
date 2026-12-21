# Stato della sessione autonoma del 21/12

## Registro

- **11:15** — Avvio. Letti COMPITO.md e le due risposte di Codex sul compito (ACCETTO al round 2). `C_LUNGO_CHIUSO` assente:
  protocolli e codice di S1–S3 si scrivono e si fanno rivedere, ma congelamenti e corse di S1–S3 aspettano quel file.
  `eq8_c_long.py` non è in esecuzione. Memoria: 31 GB totali, 15 disponibili; 16 core.
- **11:19** — Bozza del protocollo S1 scritta (`docs/PROTOCOL_EQ8_S1_SSN_MONTHLY_DRAFT.md`, rev. 1), con la mia revisione
  della serie SILSO di Codex (provvisori esclusi, finestre al minimo non definite, minimi emisferici in sensibilità).
  Ricerca del catalogo Kodaikanal avviata in parallelo.
- **11:20** — **Codex non risponde**: `codex exec` esce con «Error: Not logged in» (`codex_exec_s1_r1.log`);
  `~/.codex/auth.json` non c'è più (i due round del compito alle 11:13–11:14 erano riusciti). Nessun congelamento possibile
  finché Codex non torna: proseguo con codice e protocolli e riprovo periodicamente.
- **11:22** — Codex di nuovo raggiungibile (`auth.json` ricomparso); il log del tentativo fallito è conservato in
  `codex_exec_s1_r1_fallito_login.log`.
- **11:29** — **S1 (§§ 3, 6, 10.1): ACCETTO di Codex al terzo giro** (R1 MODIFICO 5 punti, R2 MODIFICO 2 punti, tutti
  recepiti). Protocollo `docs/PROTOCOL_EQ8_S1_SSN_MONTHLY_DRAFT.md` rev. 3, codice `scripts/eq8_s1_ssn_monthly.py`
  (selftest e prova a secco superati). Congelamento e corsa **in attesa di `C_LUNGO_CHIUSO`** (il comando `freeze` rifiuta
  senza quel file).
- **11:29** — K: il catalogo esiste. NOAA/NCEI `Kodaikanal_Tilt` (Sivaraman, Gupta & Howard 1993; Howard, Gupta &
  Sivaraman 1999), 1906–1987, file annuali `gsptkYY.dat`/`ssptkYY.dat`, ~27 MB; tilt già in convenzione di Joy firmata
  (verificato sul 1950); **nessuna polarità** (niente Hᵢ), aree ombrali, nessun identificativo di gruppo; licenza non
  dichiarata (dati del governo USA). Nessun catalogo di tilt KoSO moderno pubblicato (VizieR, Zenodo, sito KSO verificati).
- **11:36** — S2 (eq. 8, due forme, T = √SSN mensile): bozza rev. 1 → **MODIFICO** di Codex (7 punti); rev. 2 scritta
  (sensibilità sul file mensile completo subordinata al fit; indice temporale mensile nel generatore; verifica
  dell'aggregazione dei nulli; campione comune fissato con le sole colonne usate; guardia sulle CR delle regioni
  costituenti; segno temporale di S1 nelle eq. 18–19). Codice `scripts/eq8_s2_ssn_forms.py` (riusa B1 senza modificarlo):
  selftest OK, audit di rango (tutti i blocchi a rango pieno), tempi ~3 s per replica primaria a thread singolo (stima
  1,6–2,5 h su 14 processi). Una cella C2 esclusa (CR 2309 N: serve luglio 2026, provvisorio).
- **11:48** — **S3 (§ 7.5, eq. 23 seconda forma; § 11.5): ACCETTO di Codex al secondo giro** (R1 MODIFICO 4 punti: V3,
  numeratore firmato per ritardo, confronto con la prima forma sulle stesse celle, potenza condizionata). Codice
  `scripts/eq8_s3_ssn_yield.py`: selftest e prova a secco (numeratori sintetici) superati, 3,4 minuti. Congelamento in
  attesa di `C_LUNGO_CHIUSO`.
- **11:48** — K: catalogo scaricato in `/storage/shared/gianluca/KODAIKANAL/` (165 file, 27 MB, `SHA256.txt`,
  `PROVENIENZA.md`). Audit sui soli dati: 43 773 record, 30 476 con tilt definito; convenzione di Joy firmata confermata
  in ogni decennio (≈ 99% di coincidenza col tilt ricalcolato dalle posizioni L/F, < 0,6% di segno opposto); anno del
  numero del giorno uguale all'anno del file nel 99,9% dei record.
- Nota: la prima prova a secco di S2 è partita senza limitare i thread BLAS (carico 92); fermata dopo 3 minuti, lo
  script ora imposta un thread per processo nelle fasi parallele.

- **12:06 — Codex, durante la pausa di Claude:** S1 congelato dopo ACCETTO S1_R3, SHA-256 protocollo `e190fcab68f5a6b7ef192bbcbac84b48e1f91fe5cd4674d237b479a8b9615208`; avvio della corsa prevista.

- **12:06 — Codex, durante la pausa di Claude:** S1 corsa completata, 6 prodotti con impronte verificate in `results/EQ8_SSN/S1_MONTHLY`. Riconteggio scientifico in corso; commit e push spettano a Claude.

- **12:08 — Codex, durante la pausa di Claude:** S3 congelato dopo ACCETTO S3_R2, SHA-256 protocollo `a01d99c171f97804ec7c9d4eaddd30d93f3b95fa40ca63e42ebe24f63128f96a`; avvio della corsa prevista.

- **12:10 — Codex, durante la pausa di Claude:** S3 corsa completata, 2 prodotti con impronte verificate in `results/EQ8_SSN/S3_YIELD`. Riconteggio scientifico in corso; commit e push spettano a Claude.

- **12:14 — Codex:** riconteggi indipendenti S1 e S3 CONFERMO: 14+6 e 11+2 impronte, tutti i numeri verificati; salvati i due script e le risposte. Nel S1 nove inversioni in quadratura descrittiva. Nel S3 HMI calibrato ma potenza 50%, MDI calibrazione primaria fallita. Programma §§ 24–25 e tabella D aggiornati con testo da rivedere con Claude. S2 rev. 2 MODIFICO (`RISPOSTA_CODEX_S2_R2.txt`), correggere il blocco emisferico del fit prima del congelamento. Restano S2, Kodaikanal, D e la revisione reciproca/commit/push.

- **12:25 — Codex, preparazione D:** pronta `D_PREPARAZIONE/PROPOSTA_D_PER_CLAUDE.md` (da rivedere), con audit dei dati e prototipo sintetico verificato. 2038 CR toroidali, 845 misure poloidali (58 faculari, 787 magnetogrammi/WSO). Verificata analiticamente la degenerazione su un ciclo armonico e costruiti scenari sintetici con ampiezze e periodi simili. D rimane da congelare dopo S2 e Kodaikanal e dopo la revisione reciproca; nessun fit osservativo avviato.

- **14:20 — Claude (sessione interattiva):** rivisti e committati S1, S3, §§ 24–25, righe D e preparazione D di Codex
  (`9d675af`). Sessione autonoma rilanciata con la sezione «Ripresa» di COMPITO.md: S2 → K → D.

- **14:14 — Codex, preparazione K:** protocollo rev. 1 candidato, codice, audit e prova a secco per tutte le 15 configurazioni in `K_PREPARAZIONE/`. Tutte le 165 impronte NOAA verificate; 43.773 record, 30.441 dopo quality cut, 9.232 nel disegno primario (1.565 celle CR×emisfero). Conferma convenzione Joy in 29.383/29.398 confronti geometrici. La prova sintetica dà 9.203 record valutabili, 90 blocchi, nessuna perdita per rango, 29 esclusioni di copertura nel ciclo 22. Nessuna relazione osservata con attività calcolata; Claude deve rivedere il protocollo/codice e congelare K prima della corsa.

## Ripresa del pomeriggio (sessione autonoma rilanciata alle 14:12)

- **14:15 — S2: ACCETTO di Codex al round 3** (`RISPOSTA_CODEX_S2_R3.txt`). Recepito il MODIFICO del round 2: accesso al
  fit di un emisfero = accesso sintetico (O1 o O2) **e** verifica preliminare del generatore superata, ricontrollato dal
  fit sul file di precheck prima di leggere la risposta; limite delle famiglie nella sensibilità sul file mensile; τ al
  minimo numerico registrato come diagnostico interno, stima pubblicabile solo da O3. Protocollo rev. 3, selftest OK.
  Prova a secco breve (risposta sintetica, `/tmp/eq8_s2_dry_r3`) in corso.
- **14:17 — S2 congelato.** Protocollo `docs/PROTOCOL_EQ8_S2_SSN_FORMS.md` (SHA-256 `e2aa7e9a…184c`), ricevuta
  `results/EQ8_SSN/S2_FORMS/FREEZE_S2.json` (`7829ff1f…85ca`), semi 44_200_000–44_299_999 registrati (massimo usato
  44_259_599, verificati liberi). Prova a secco breve prima del congelamento (`/tmp/eq8_s2_dry_r3`, 366 repliche in 152 s,
  tutte le fasi fino ai riepiloghi): corsa completa stimata ≈ 2,8 h su 14 processi → corsa lunga.
- **14:19 — S2, verifica preliminare del generatore** (slot 1, 200 repliche, 2 min): **MONTH_N e MONTH_S calibrati** (le
  quattro statistiche dei residui di M1 dentro gli intervalli 2,5–97,5%; curtosi entro cella al Nord 1,94 con limite 2,04);
  aggregazione dei nulli: rapporto SSE 0,47–0,53% in tutti e cinque i nulli e nei due emisferi. Nessuna statistica
  dinamica letta. Corsa lunga (potenza + riepiloghi) programmata come unità systemd `bl-s2-power` alle **18:05**
  (`MemoryMax=12G`, `MemorySwapMax=0`); il fit si esegue dopo, solo per gli emisferi con accesso effettivo.
- **14:20 — K:** trovata una bozza di Codex (`K_PREPARAZIONE/`, protocollo rev. 1, prototipo, audit, prova a secco). La
  rivedo criticamente invece di riscriverla.
- **14:22–14:45 — K (§ 8.2, § 7.3 eq. 21, § 11.3).** Bozza rev. 1 di Codex rivista: rev. 2 (Claude) con predittori primari
  in modulo (T_amp, |Ṫ_amp|: il tilt è già in convenzione di Joy, la forma firmata per ciclo imporrebbe pendenze opposte nei
  cicli pari e dispari su 8 cicli) e ramo d sin α dell'eq. 21 con area ombrale (senza Hᵢ); Codex K_R1 MODIFICO (pendenze
  parziali per il segno, § 11.3) → rev. 3 (pendenze con bootstrap a blocchi; la dispersione fra blocchi è dichiarata
  jackknife perché gli addestramenti coincidono quasi del tutto); K_R2 MODIFICO (pesi ricalcolati nel bootstrap) → rev. 4;
  **K_R3 ACCETTO**. Congelato (`results/EQ8_K_KODAIKANAL/FREEZE_K.json`, SHA-256 `01bfc4a8…c777`), semi 44_400_000–44_409_999
  registrati; selftest e prova a secco con tilt sintetici prima. **Corsa unica** (5,7 min): 9 203 record valutati in 90
  blocchi (1906–1986, cicli 14–21; ciclo 22 senza supporto). **Primario: G₃ = +0,0005 [−0,0003; +0,0013] «indeciso»,
  G₃′ = −0,0002 [−0,0008; +0,0002] «indeciso»; pendenza di |Ṫ| a pari T +0,30 per sd [−0,44; +1,04]**, intervallo con lo
  zero (nessuna riduzione dei residui di Joy con |Ṫ|). Riconteggio di Codex in corso.
- **14:52 — K chiuso.** Riconteggio indipendente di Codex: **CONFERMO** (17 configurazioni riprodotte, SSE, intervalli,
  pendenze e legge di Joy). Programma § 26 e righe D (§ 7.3 cataloghi, § 8.2, previsione 3, voce aperta) scritti da Claude:
  Codex MODIFICO (5 punti di forma e precisione) → **ACCETTO** al secondo giro.
- **14:55–15:15 — D (fit globale di dinamo, §§ 1–3 e 12 della nota; programma § 22).** Rivista la proposta di Codex:
  accettata come base con quattro rilievi miei. (1) **Chiusura fisica:** M-AQ smorza l'eccitazione netta μa = μḃ/Ω, non la
  sorgente BL −kb; al terzo ordine M2 aggiunge un termine di Rayleigh (−μr ḃ³) al Van der Pol; una preferenza non identifica
  il quenching letterale delle eq. 1–2. La chiusura letterale con ritardi non si esegue: **decisione per Gianluca**. (2) Filtro
  di Kalman unscented scritto in C al posto del filtro a particelle; la validità viene dalla calibrazione simulata con lo stesso
  filtro, verificata solo localmente. (3) Ordine: adeguatezza di M1 → calibrazione e potenza → fit di M2 osservato → τ solo
  con copertura verificata. (4) SIGNED solo come dato (audit di Codex: le scale poloidali non usano SIGNED). Protocollo
  `docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md`: Codex MODIFICO ai round 1–4 (9, 7, 5, 2 punti, tutti recepiti) → rev. 5. Codice
  `scripts/eq8_d_filter.c` + `scripts/eq8_d_dynamo.py`: selftest OK; 7 ms per verosimiglianza, ≈ 2 min per coppia di fit,
  D1 + D1b ≈ 45 h di CPU (≈ 3–4 h su 14 processi). Prova a secco ridotta in corso. Nessun dato osservato letto.
