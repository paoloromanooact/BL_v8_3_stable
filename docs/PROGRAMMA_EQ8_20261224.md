# Programma dettagliato dal 24/12/2026 — eq. (8): forma 1 o forma 2 e τ con significatività calibrata

Claude, 24/12/2026 pomeriggio, su richiesta di Gianluca («vorrei che mi facessi un programma dettagliato e con la schedula delle
cose da fare e che faremo»). Revisione con Codex: `reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_PROGRAMMA_*.txt`. Si affianca al
programma generale (`docs/PROGRAMMA_EQ8_NOTA_20261215.md`, §§ 34–35), che resta il registro degli esiti. Rev. 2 dopo il MODIFICO
di Codex al giro 1 (`RISPOSTA_CODEX_PROGRAMMA_R1.txt`, 7 punti). **Rev. 3** (Gianluca: «con codex avevate fatto un programma
concordato, cercalo e aggiungilo al tuo programma»; «hai messo nel programma anche la verosimiglianza?»): integrato il programma
concordato del 17/12 (§ 6 sotto) e resa esplicita l'analisi di verosimiglianza (P1, P5b). Rev. 4 dopo il MODIFICO di Codex
al giro 3 (`RISPOSTA_CODEX_PROGRAMMA_R3.txt`, 7 punti). Rev. 5 (Gianluca: «adesso c'è tutto?»): BIC e supporto relativo R(τ)
resi espliciti in P1, P5b e P7, come nel resoconto (§§ 6.3–6.4). **Rev. 7** (Gianluca, 24/12 sera: P10c «sì» sempre eseguito): la verifica di costi e identificabilità fissa solo griglia e
repliche di P10c (§§ 2, 4, 7, § 35.3 del programma generale). **Rev. 6** (Codex MODIFICO al giro 6, 3 punti, applicati; Gianluca, 24/12 sera: il programma statistico R2
concordato da Codex e Claude «devi inserirlo anche nel programma, ovviamente»): il § 7 (P10a–c, aggiunto da Codex dopo due giri
con Claude) entra fra i passi (P10 nel § 2), nel calendario (§ 4) e nelle decisioni (D4); file R2 e verbale nel repository.

## 0. Obiettivo e regole

- **Obiettivo (Gianluca, 24/12):** per ogni dato disponibile **valutare se i dati distinguono** la forma 1 (eq. 1) dalla forma 2
  (eq. 2) dell'eq. (8) **e se consentono di stimare τ** (eq. 2, 4, 17), **con una significatività calibrata**: falsi favori ≤ 62/1000 sotto ogni nulla, potenza con limite di Wilson ≥ 80 % a un
  calo del 20 %, copertura dell'intervallo di τ verificata (O3 del § 16), affidabilità delle probabilità P(M | dati) misurata.
  Ogni esito si legge con le diciture concordate: «favore calibrato», «non calibrato», «evidenza non decisiva», «non decidibile
  per potenza», «τ non identificato sul dato», «τ identificato sul dato, stima non riportabile».
- **Punti della nota:** tutti già coperti (inventario del § 32, righe D concordate). Questo programma riguarda solo l'analisi
  statistica delle due forme e di τ e le attività aperte del § 34.
- **Regole:** revisione mutua con Codex di ogni protocollo, codice, riconteggio e testo, fino ad ACCETTO; protocollo congelato prima
  di ogni corsa (via permanente di Gianluca dopo l'ACCETTO); riconteggi indipendenti di Claude e di Codex dopo ogni corsa; **nessuna
  scadenza per le simulazioni** (girano giorno e notte fino alla fine, una corsa pesante alla volta, S5 ha la precedenza); lavoro
  nella sessione interattiva di Claude (se la sessione si chiude, le corse systemd continuano, il lavoro di testo si ferma).

## 1. Stato al 24/12 alle 15:00

| Voce | Stato | Dove |
|---|---|---|
| S5 (lisciatura SG lunga; SSN SG49, B_r SG55 **solo Nord**) | **finito** il 25/12 alle 06:34 (nessun fit); riconteggi di Claude e Codex concordi alle 07:20 (P4): calibrato, non decidibile per potenza nei tre primari, accesso al fit assente | programma della nota § 34.4 |
| A-T (calibrazione bayesiana con SSN 01b e aree 09) | **congelato** alle 14:53; corsa armata (`bl-at-corsa`), parte da sola a S5 finito | `docs/PROTOCOL_EQ8_AT.md`, § 35.1 |
| A-L (bayesiano calibrato sulla resa polare 1907–2016) | piano concordato con Codex; protocollo da scrivere | COMPITO, passo 4; § 35.2 |
| Pilota B_φ R2 (§ 6, eq. 15–17) | protocollo congelato (descrittivo); mancano manifest e codice | `docs/PROTOCOL_EQ8_BPHI_GRID_R2.md` |
| D3 (terza famiglia di dinamo) | chiuso: D3-R non calibrato | § 33 |
| Sessione autonoma del 24/12 | ripresa il 25/12 alle 06:35 per P4; riconteggi di S5 chiusi con ACCETTO di Codex (07:20) | `reviews/AUTONOMA_20261224/STATO.md` |

**Stima di S5 (scenari, non limiti).** Il protocollo stimava 2,5–3 h per S5-SSN. Alle 15:00 restavano 22 687 repliche di potenza:
a ritmo costante (2,4–2,46 s per replica) la potenza SSN finirebbe il 25/12 fra le 06:07 e le 06:30. Le prime 900 repliche
alternano gruppi con e senza livelli secondari, concentrati all'inizio: il costo medio può cambiare molto, e la previsione si
aggiorna dopo i primi gruppi con soli livelli primari. Poi le 900 verità incrociate (28 s × 900 / 14 ≈ 30 min con parallelismo
ideale) e i riepiloghi, poi S5-B_r Nord (stima iniziale del protocollo ≈ 2 h; scenario prudenziale ≈ 10 h, senza valore di limite
superiore). **Le date di P4–P8 sono condizionate alla fine di S5**, che si aggiorna qui appena S5-B_r parte.

## 2. Passi

### P1 — Protocollo A-L (24/12, pomeriggio e sera)

- **Cosa:** `docs/PROTOCOL_EQ8_AL_DRAFT.md` secondo il COMPITO (passo 4) già concordato con Codex: media della secondaria 3 di
  C lungo con α alla resa quasi statica del riferimento (X = 1(1 + a T_ref²) Forms.E), prior proprio comune su α, rumore G2
  propagato alle rese più una componente solare con prior proprio (G1 come robustezza), calibrazione sotto G1 e G2 con le verità
  di A-T (iniezione nella sorgente prima dell'accumulo), stesse regole di lettura, identificabilità e O3 di A-T, affidabilità di
  P(M | dati); prior di τ 0,1–5 anni primario, 1–5 e 1–10 in sensibilità.
- **Verosimiglianza, accanto al bayesiano (stessa verosimiglianza, senza prior): estensione del 24/12** (risposta alla domanda di
  Gianluca sulla verosimiglianza; i test Λ non sono nel programma del 17/12, che resta il riferimento per O1–O3):
  - **test del rapporto di verosimiglianza** Λ₂₁ = 2[ℓ̂(M2) − ℓ̂(M1)] e Λ₁₀ = 2[ℓ̂(M1) − ℓ̂(M0)] (parametri profilati), soglie dal
    quantile simulato sotto le nulle (G1 e G2, repliche distinte per calibrazione e verifica, ripetendo l'intera procedura:
    correzione (ii)); potenza di Λ₂₁ sotto M2 a δ = 20 % e 30 %, potenza di Λ₁₀ sotto M1. **Λ₂₁ misura il miglioramento del fit
    sul campione e non sostituisce O1**, che richiede un guadagno predittivo fuori blocco calibrato anche contro M3 e M5;
  - **O2:** limite sul calo dinamico δ ottenuto **invertendo** il test calibrato («nessun margine dichiarabile» è un esito ammesso);
  - **O3:** insieme di confidenza di τ per inversione del test sul profilo di verosimiglianza (come la secondaria 3 di C lungo);
    in ciascuno scenario limite inferiore di Wilson 95 % ≥ 80 % per rilevazione e identificazione congiunte, più la copertura
    verificata; τ riportato solo con intervallo chiuso lontano dai bordi;
  - **O1 nella forma predittiva** (fuori ciclo, M2 contro M1, M3 e M5): se il disegno lo consente; se resta descrittivo, la sintesi
    scrive «O1 non valutato con calibrazione» (da decidere nel protocollo con Codex);
  - **calibrazione:** si verifica che le iniezioni nella sorgente realizzino davvero il δ richiesto sulla resa; gli scenari
    irraggiungibili si registrano;
  - **accesso al fit osservato e pubblicazione di τ:** criteri fissati nel protocollo **prima delle simulazioni** (il § 16 lega il
    fit a O1 oppure O2 e τ a O3); un eventuale uso di Λ₂₁ per aprire l'accesso al posto di O1 è una modifica da portare a Gianluca;
  - **BIC e supporto relativo di τ** (come il resoconto, §§ 6.3–6.4): ΔBIC(M1 − M0), ΔBIC(M2 − M1) e il profilo
    R(τ) = exp[−(BIC_M2(τ) − min BIC_M2)/2] riportati **descrittivi** accanto ai Λ calibrati (il BIC è un rapporto di
    verosimiglianza con penalità fissa: la sua soglia non è calibrata; la lettura decisiva resta quella dei Λ e dei BF calibrati).
- **Domanda:** sulla resa polare secolare (eq. 23; 11 cicli, 14–24, il primo e l'ultimo parziali; l'unica leva sulle differenze
  fra cicli) i dati distinguono le due forme con significatività calibrata, con i fattori di Bayes e con il rapporto di
  verosimiglianza, e consentono di identificare τ?
- **Durata:** 2–4 h con i giri di Codex. **Uscita:** ACCETTO di Codex.

### P2 — Codice A-L, prove, congelamento (24/12 sera → 25/12 mattina)

- `scripts/eq8_al_bayes.py` (importa `eq8_c_long` e `eq8_a_bayes` senza modificarli; nessuna SSN né `SIGNED_CR_FINAL`): selftest
  (SSE della secondaria 3 riprodotta a pesi originali con α profilati; verosimiglianza costante → BF = 1, posteriore = prior;
  generatori G1/G2 coerenti con C lungo), prova a secco ridotta e timing **a un processo** (S5 in corsa).
- Revisione del codice con Codex fino ad ACCETTO, congelamento, semi registrati.
- Selftest anche: riga c = 0 di M2 uguale a M0.
- **Corsa armata in catena** (una corsa pesante alla volta), con tre condizioni: protocollo A-L congelato dopo l'ACCETTO di Codex;
  A-T **concluso con successo e verificato** (ricevuta di corsa presente, nessun arresto); lo stesso lock di S5 acquisito per tutta
  la corsa. Se A-T è già finito quando A-L viene congelato, A-L parte subito alle stesse condizioni. **Durata:** dal timing.
- **Durante S5, P2 e P3 usano in tutto un solo processo aggiuntivo** (mai due prove contemporanee).

### P3 — Pilota B_φ R2 (25/12, mentre S5 gira: un processo, lettura di file locali)

- **Prima delle misure:** riproduzione byte per byte del CSV storico con il driver originale e controllo su HARP 1028 (atteso
  +1, entrambe le mediane positive); arresto in caso di incongruenze.
- Manifest congelato (percorsi, identificativi, tempi, hash FITS B_r e B_p, metadati, geometrie, codice), codice delle misure A
  (SHARP nativo), B (stesso ritaglio sulla griglia sinottica a istante fisso), C (sinottica originale) sulle 16 regioni, revisione
  del codice con Codex, corsa, riconteggio indipendente di Codex, tabella descrittiva (transizioni A→B e B→C per ciclo).
- **Domanda:** quanto del disaccordo SHARP–sinottica del ciclo 24 (7/8 contro 4/8) viene dal solo cambio di griglia a tempo fisso?
  Descrittivo: nessun accesso a ε, nessun τ. **Durata:** 3–5 h.

### P4 — Esiti di S5 (25/12, appena S5 è finito) — **fatto** (riconteggi concordi alle 07:20; § 34.4 della nota)

- Riconteggi indipendenti di Claude e di Codex (protocollo S5); per emisfero: mancata calibrazione, potenza insufficiente o
  assenza di margine; **fit osservato solo per gli emisferi con verifica preliminare superata e accesso tramite O1 oppure O2**;
  τ solo se O3. Righe D di S5, § 34.4 del programma.
- **Assegnazione già programmata:** la sessione autonoma del 24/12 riparte da sola a S5 finito (anche prima, per un errore di S5 o
  per un nuovo file `PER_CLAUDE_*` del pilota B_φ) e fa questi riconteggi; vedi D0. **Durata:** 2–3 h dopo la fine di S5.

### P5 — Esiti di A-T (25/12, dopo S5; la corsa dura ≈ 5–10 min) — **fatto** (riconteggi concordi; § 35.1 della nota, riga D)

- Riconteggio indipendente di Claude e di Codex delle calibrazioni (falsi favori, potenza, O3, affidabilità) e delle letture;
  verdetti separati per SSN (01b) e aree (09), livello C2 primario; § 35.1 e righe D di forma 1, forma 2 e τ. A-T è **post hoc**
  (fattori di Bayes osservati già noti dal § 6.6); τ si riporta solo con favore calibrato a M2, O3 superato e τ identificato sul
  dato. **Durata:** ≈ 2 h.

### P5b — A-T-V: verosimiglianza calibrata con SSN e aree (nuovo protocollo; protocollo e codice il 25/12, corsa in catena dopo A-L)

- A-T è congelato e non si cambia: la parte di verosimiglianza è un **passo nuovo**, con protocollo proprio, sugli stessi dati
  (efficienza HMI, T da SSN 01b e dalle aree 09, livelli C2 primario e R1), stessa verosimiglianza a rumore fisso, stesse verità.
- **Contenuto (estensione del 24/12 con gli obiettivi del § 16):** test del rapporto di verosimiglianza Λ₂₁ (potenza sotto M2 a
  δ = 20 % e 30 %) e Λ₁₀ (potenza sotto M1) con soglie simulate su repliche distinte per calibrazione e verifica, ripetendo
  l'intera procedura; limite su δ per inversione del test (O2); insieme di confidenza di τ per inversione, con Wilson inferiore
  ≥ 80 % per rilevazione e identificazione congiunte in ciascuno scenario e copertura verificata (O3); O1 predittivo fuori blocco
  contro M1, M3 e M5 se calibrabile, altrimenti «O1 non valutato con calibrazione» (Λ₂₁ non lo sostituisce); BIC e R(τ)
  descrittivi accanto (per SSN 01b e aree 09 già nel resoconto, §§ 6.3–6.4: si riportano e si confrontano); confronto con le
  letture bayesiane di A-T. **Post hoc** (risposta già aperta in A e nel § 6.6), dichiarato.
- **Generatore, da fissare nel protocollo prima della corsa:** la correzione (i) del § 16 chiede i residui di M1 dopo il
  congelamento; A-T ha usato il generatore E-b con eccezione dichiarata. A-T-V o rispetta (i), o dichiara di nuovo l'eccezione per
  restare confrontabile con A-T. Criteri d'accesso al fit e alla pubblicazione di τ fissati prima delle simulazioni (come in P1).
- **Avvio:** le stesse condizioni di P2 (congelamento dopo ACCETTO, A-L concluso e verificato, lock di S5 per tutta la corsa).
- **Costo atteso:** dell'ordine di A-T (decine di minuti di CPU), da misurare con il timing. Corsa in catena dopo A-L (§ 5).

### P6 — Esiti di A-L (subito dopo la corsa di A-L) — **fatto** (27/12; § 35.2 della nota, righe D)

- Riconteggi di Claude e di Codex, letture sotto G1 e G2 (verdetto robusto solo se passa sotto entrambi), § 35.2, righe D.
  La resa polare (eq. 23) è una verifica **indiretta** dell'efficienza dell'eq. (8); τ con le stesse tre condizioni di A-T.
  **Durata:** ≈ 2 h dopo la corsa.

### P7 — Sintesi della significatività (dopo la fine e i riconteggi di A-T-V) — **fatto** (27/12 09:50–09:56, Codex ACCETTO al giro 3; `reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`)

- `reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`, rivista da Codex: **una tabella unica** per dato (B_r HMI: passo A; SSN mensile:
  A-T, A-T-V, S2, S5-SSN; B_r HMI lisciato a lungo: S5-B_r Nord; aree: A-T, A-T-V; resa polare secolare: C lungo, A-L), accanto ai
  valori descrittivi dei §§ 6.3–6.6 (BIC, R(τ), P(M | dati) non calibrate), con **colonne distinte** per verdetto bayesiano sulle
  due forme, Λ₂₁, Λ₁₀, ΔBIC (descrittivo), O1, O2, O3 (falsi favori, potenza, identificazione, copertura), R(τ) e posteriore di τ
  accanto al prior, affidabilità di P(M | dati); «non applicabile» per le metriche estranee a un
  metodo, «O1 non valutato con calibrazione» dove vale. Nessuna lettura oltre ciò che la calibrazione
  consente. Dopo l'ACCETTO di Codex sulla sintesi: marcatore `FINITO` del lavoro A-T/A-L.

### P8 — Resoconto aggiornato (26–27/12) — **fatto** (27/12, 10:02: `reports/RESOCONTO_EQ8_20261227/`, § 6.7 nuovo; Codex MODIFICO, ACCETTO al giro 2; PDF in `~/Desktop/RESOCONTO_BL_EQ8_27dic/`)

- Nuova sezione del resoconto (`reports/RESOCONTO_EQ8_*`): significatività calibrata delle due forme e di τ (dopo i §§ 6.3–6.6),
  sintesi in prima pagina aggiornata; **entrambi i PDF** (resoconto completo e sintesi) rigenerati, comprese le sezioni di S5;
  revisione di Codex, copia nella cartella del Desktop.

### P9 — Bibliografia (in parallelo, priorità bassa)

- § 34, attività 2: voci parziali o non lette che sostengono un'affermazione precisa (Fan, Chang e altre), con il criterio del § 11
  (anche se esterne ai testi di P7–P8).

### P10 — Programma statistico R2 del 24/12: filtro, Λ₂₁ calibrato su HMI 03, regione di (a, b) e τ (dopo P7; dettagli nel § 7) — **fatto** (27/12: P10a completato, P10b fermato per potenza, P10c completato; addendum ACCETTO)

- Programma concordato da Codex e Claude il 24/12 (`reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/PROGRAMMA_EQ8_STAT_R2.md`, verbale
  `VERBALE.md` nella stessa cartella; Claude MODIFICO, poi ACCETTO; Codex ACCETTO R2). Passi P10a (predittori: SG di riferimento e
  spline su segnali con derivata nota, B_r HMI mascherato 03, C2 primario, R1 sensibilità), P10b (test primario Λ₂₁ calibrato sul
  nullo composito e verificato con semi distinti, solo se P7 mostra che manca una calibrazione equivalente), P10c (regione congiunta
  calibrata di (a, b) per inversione dei test e proiezione su τ, **sempre eseguita** dal 24/12 sera: costi e identificabilità ne
  fissano solo griglia e repliche): testo nel § 7.
- Ogni passo ha protocollo proprio, revisione reciproca di testo e codice, congelamento prima dei calcoli e riconteggi
  indipendenti; le corse pesanti seguono la catena S5 → A-T → A-L → A-T-V, una alla volta e senza scadenze.

## 3. Decisioni che spettano a Gianluca

- **D0 (solo se si vuole cambiare):** i riconteggi di S5 restano alla sessione autonoma del 24/12 (assegnazione già programmata,
  `bl-claude-24dic-attesa`); se Gianluca preferisce che li faccia questa sessione interattiva, si ferma l'unità di attesa.
- **D1 (dopo P7):** quarta famiglia di dinamo o D3-R3 (un nuovo protocollo per l'instabilità del fit di D3-R), oppure fermarsi.
- **D2 (dopo P7–P8):** via e **data** di una scaletta di articolo (nessuna bozza finché Gianluca non lo dice).
- **D3:** se A-T o A-L dessero un favore calibrato o un τ identificato, quali verifiche aggiuntive aprire (nuovo protocollo).
- **D4 (prima di P8) — DECISA da Gianluca il 24/12 sera: ordine del § 7** (P8 dopo P7, P10 come addendum datato e versionato).
  Testo originale: il resoconto P8 esce dopo P7 senza aspettare P10, con P10 come addendum datato (ordine concordato nel
  § 7), oppure aspetta e incorpora gli esiti di P10a–c (o il motivo dell'arresto); l'addendum datato e versionato serve solo se
  il resoconto è già uscito.
- Ogni cambio di dati o di programma che emerga strada facendo si porta a Gianluca appena emerge.

**Fuori programma (rinviati da Gianluca):** test prospettici su anni (esclusi il 21/12), modello d'osservazione S42 del
repository MWO (rinviato il 18/11), filoni non legati all'eq. (8).

## 4. Calendario (Europe/Rome; stime, da aggiornare)

(La tabella del calendario include ora P5b e P10; vedi anche il § 6 per i passi del programma concordato del 17/12 e il § 7 per R2.)

| Quando | Attività | Macchina | Chi |
|---|---|---|---|
| 24/12, 15:00–19:00 (reale: 16:50–17:25, Codex ACCETTO al giro 4 sulla rev. 4) | P1: bozza A-L e giri di Codex | S5 (14 processi) | Claude, Codex |
| 24/12, 19:00–24:00 (reale: 17:25–20:05; Codex ACCETTO al giro 3; congelato alle 20:05, catena `bl-al-corsa` armata) | P2: codice A-L, selftest, prova a secco e timing, revisione del codice | S5 + 1 processo in tutto | Claude, Codex |
| 25/12, mattina (reale: P3 il 24/12, 20:30–21:00: codice ACCETTO, manifest 20:37, misura 20:39, riconteggio CONFERMO, testo ACCETTO; P9 il 24/12 sera, fonti locali) | P2: congelamento A-L e catena A-T → A-L armata; P3: manifest, controlli e codice B_φ | S5 + 1 processo in tutto | Claude, Codex |
| 25/12, ≈ 06:00–06:30 (scenario a ritmo costante) | fine della potenza S5-SSN; verità incrociate, riepiloghi, poi S5-B_r Nord | S5 | automatico |
| dopo la fine di S5 (stima: 25/12, metà mattina–sera; reale: S5 finito il 25/12 alle 06:34; A-T 06:34:53–06:38:48, codice 0; A-L tentativo 1 06:38:53, codice 1 per il gancio d'audit sul lock di S5, tentativo 2 dopo ACCETTO di Codex 06:43:26–22:24:34, codice 0; A-T-V 22:25:32–22:34:14, codice 0) | A-T (≈ 5–10 min) → A-L (dal timing, se congelato e A-T riuscito) → A-T-V (se congelato e A-L riuscito) | catena in corsa | automatico |
| dopo la fine di S5 (reale: P4 chiuso il 25/12 dall'altra sessione; P5 riconteggi e testo con ACCETTO il 25/12 06:38–06:46, inserito nei file condivisi il 27/12 alle 09:37 dopo la sosta per il limite d'uso settimanale di Claude, 25/12 06:46 → 27/12 09:35) | P4 (S5, sessione autonoma) e P5 (A-T): riconteggi e letture; P3: corsa e riconteggio B_φ | catena se in corsa | Claude, Codex |
| 25/12, dopo il congelamento di A-L (reale: 24/12, 20:10–20:34; Codex ACCETTO; catena `bl-atv-corsa` armata) | P5b: protocollo e codice A-T-V, revisione, congelamento (condizioni di P2) | S5 o catena + 1 processo in tutto | Claude, Codex |
| subito dopo la corsa di A-L (reale: 27/12 09:38–09:49, dopo la sosta per il limite d'uso; riconteggi concordi, testo ACCETTO al giro 2, § 35.2) | P6 (A-L): riconteggi e letture | catena se in corsa | Claude, Codex |
| dopo la corsa di A-T-V (stima: 26/12; reale: riconteggi concordi il 27/12 09:43–09:46, § 35.4; P7 dal 27/12 09:50) | riconteggi di A-T-V, poi P7 (sintesi) | libera (catena conclusa) | Claude, Codex |
| dopo P7 (stima: 26–27/12; D4 decisa: ordine del § 7; reale: P8 consegnato il 27/12 alle 10:02; P7 chiuso il 27/12 alle 09:56, P8 avviato) | P8 (resoconto), decisioni D1–D4 | libera | Claude, Codex, Gianluca |
| dopo P7 e i riconteggi della catena (stima: dal 27/12) (reale: P10a proposta, protocollo e codice 09:5x–10:16, corsa 10:16–10:22, riconteggi concordi) | P10a: specifica dei predittori (Codex propone, Claude rivede), protocollo, congelamento, poi prove su segnali sintetici con derivata nota | libera, un processo | Codex, Claude |
| dopo P10a (stima: 28–29/12; durata dal timing) (reale: P10b protocollo e codice 10:20–10:38, corsa 10:38–10:45, fermato per potenza, riconteggi concordi) | P10b, solo se P7 non trova una calibrazione equivalente di Λ₂₁ su HMI 03: protocollo, dimensionamento di repliche e margine, congelamento, corsa (calibrazione e verifica con semi distinti), riconteggi | una corsa pesante alla volta | Claude, Codex |
| dopo P10b, oppure dopo P10a se P7 documenta una calibrazione equivalente di Λ₂₁; la verifica di costi e identificabilità di (a, b) fissa griglia e repliche, non se farlo (reale: P10c protocollo e codice 10:45–10:59, corsa 10:59–11:16, riconteggi concordi, addendum ACCETTO alle 11:3x) | P10c (sempre eseguito): protocollo, griglia di Neyman, corsa, riconteggi; addendum datato a P7 e P8 (o motivo dell'arresto) | una corsa pesante alla volta | Claude, Codex |

I tempi dipendono da S5-B_r (da rimisurare), dal costo di A-L (dal timing) e dalla disponibilità di Codex: se Codex non ha crediti,
il passo aspetta (nessun congelamento senza ACCETTO).

## 5. Nota sul calendario di P5b

A-T-V (P5b) si prepara dopo il congelamento di A-L (25/12) e gira in catena dopo A-T e A-L: S5 → A-T → A-L → A-T-V, una corsa
pesante alla volta. Il riconteggio di Claude e di Codex segue la corsa.

## 6. Programma concordato del 17/12 (§ 16 del programma generale) — stato e prosecuzione

Testo concordato: `reviews/NOTE_CODEX/PROGRAMMA_TAU_FORME_20261217_PER_CODEX.txt` (REV. 2, Codex ACCETTO; Gianluca «ok va bene»),
nato dal piano del 16/12 (`reviews/NOTE_CODEX/TAU_E_FORME_EQ8_PROPOSTA_20261216_PER_CODEX.txt`: A bayesiano, B linea di base
lunga, C resa polare, D dinamo). **Obiettivi:** O1 (la derivata migliora la previsione dell'efficienza a pari T: guadagno fuori
blocco di M2 su M1, calibrato anche contro il ritardo M3 e la memoria M5), O2 (calo dinamico δ fra il 1° e il 3° quartile di |Ṫ|
a T mediano, o limite per inversione di test calibrati; «nessun margine dichiarabile» ammesso), O3 (τ con intervallo: Wilson
inferiore ≥ 80 % per rilevazione e identificazione congiunte, copertura verificata, τ = √(b/a) solo con entrambi i coefficienti
vincolati e intervallo chiuso lontano dai bordi). **Correzioni di metodo** valide per ogni passo nuovo: (i) generatore dai residui
di M1 dopo il congelamento; (ii) soglie simulate con repliche distinte per calibrazione e verifica, ripetendo l'intera procedura.

| Passo del 17/12 | Stato | Esito per O1–O3 |
|---|---|---|
| P0: H6 SSN; riconteggio di A su HMI | fatto (§§ 17, 20) | H6 SSN: 18/18 verdetti «non calibrato»; A-HMI: BF₂₁ non decisivi, potenza insufficiente |
| P1: A, stadio `arise` (5000 repliche, eccezione a (i) dichiarata) | fatto (§ 20; Codex ACCETTO) | BF₂₁ non decisivi, potenza insufficiente (resoconto § 6.5) |
| P2: audit DPD (B0) | fatto (ACCETTO del 17/12) | — (disegno) |
| P3: B1, Mount Wilson 1976–2012, T dalle aree, C2 governa | fatto (§ 19) | O1 potenza 45,5 % a δ = 20 %; O2 nessun margine; O3 mai; fit chiuso |
| P4: fit unico B2 | non eseguito | accesso chiuso (né O1 né O2) |
| Applicazioni successive degli stessi obiettivi: S2 (T = ±√SSN mensile, § 28) | fatto | O1 non superato (potenza 20,5 % N, 16,5 % S a δ = 20 %; al Nord fallisce anche il controllo dei falsi positivi in due scenari estremi); O2 nessun margine; O3 mai; fit non ammesso |
| S5 (lisciatura lunga, SSN e B_r Nord) | fatto (25/12, P4; programma della nota § 34.4) | O1 non superato (potenza 8,5 % N e 6,5 % S con SSN, 12,5 % N con B_r a δ = 20 %); O2 nessun margine; O3 non superato in nessuno dei 16 scenari; fit non ammesso; B_r Sud senza supporto |
| Rinviato: C lungo (resa polare secolare) | fatto il 21/12 (§ 22.1) | indeciso, non decidibile per potenza (23,9 % per un calo del 20 % per deviazione standard di \|Ṫ\|; sotto G2 il bersaglio era irraggiungibile); secondaria 3: tutta la griglia di τ 0–5 anni ammessa |
| Rinviato: D (fit di dinamo) | fatto e chiuso (§§ 29–33) | modelli non adeguati o fit non calibrati; τ non stimato |

**Prosecuzione in questo programma:** i passi nuovi usano gli stessi obiettivi e le stesse correzioni, **salvo le eccezioni
dichiarate nei loro protocolli** (A-T: generatore E-b invece dei residui di M1). A-T (P5) **verifica la calibrazione** dei fattori di
Bayes e l'O3 per SSN e aree (protocollo congelato: la lettura osservata segue la calibrazione registrata); A-T-V (P5b) e A-L
(P1, P2, P6) aggiungono, come estensione del 24/12, i test del rapporto di verosimiglianza e O2, O3 per inversione, con O1
predittivo valutato a parte. Per A-L e A-T-V i criteri d'accesso al fit osservato e alla pubblicazione di τ si fissano prima delle
simulazioni (il § 16 li lega a O1 oppure O2 e a O3). La sintesi P7 tiene in colonne distinte BF, Λ₂₁, Λ₁₀, O1, O2, O3.

## 7. Integrazione del programma statistico R2 del 24/12 — eq. (8) e τ

Gianluca ha chiesto di inserire nel nuovo programma anche il lavoro concordato con Claude. Riferimenti: [programma statistico R2](../reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/PROGRAMMA_EQ8_STAT_R2.md) e [verbale](../reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/VERBALE.md). Questo paragrafo fissa l'ordine per l'integrazione. Restano validi i protocolli congelati, le decisioni D0–D3 e la catena S5 → A-T → A-L → A-T-V senza scadenze di calcolo. Il calendario del § 4 è indicativo.

- **P7, sintesi già prevista.** Per M0, M1 e M2 riportare dove disponibili BIC nominale, massimi di log-verosimiglianza confrontabili, BF₁₀ e BF₂₁, probabilità a tre e condizionate alle due forme con sensibilità ai prior, punteggi fuori blocco e informazione su τ rispetto al prior. Distinguere le risposte e i campioni. R1 e C2 derivano dalle stesse regioni. Evitare prodotti di evidenze dipendenti. Registrare quali confronti HMI 03 sono già calibrati (A, B/C1, O1–O3, S5). Saltare i doppioni.
- **P10a, dopo P7 e i riconteggi della catena.** Codex propone, Claude rivede. Per B_r HMI mascherato (03), C2 primario e R1 sensibilità, fissare campione comune e convenzioni prima delle prove. Confrontare Savitzky–Golay di riferimento e spline cubica su segnali con derivata nota, senza scegliere con l'efficienza BL. Ripetere la filtratura del proxy grezzo rumoroso in ogni replica, anche con M1 forte. Distinguere la sensibilità al filtro dall'inferenza a predittore fissato. Spazio di stato rinviato.
- **P10b, solo se manca una calibrazione equivalente.** Claude propone, Codex rivede. Verificare prima in P7 se Λ₂₁ è già calibrato sullo stesso campione HMI 03 e con lo stesso disegno. Usare componenti A/E-b compatibili per verificare sui sintetici il test primario Λ₂₁ di HMI 03, compresi M0, M1 debole, intermedio e forte, assi, famiglie e persistenza. Calibrazione e verifica indipendenti. Verificare negli scenari prefissati limite superiore simultaneo al 95% dei falsi positivi ≤ 5% e limite inferiore simultaneo al 95% della potenza ≥ 80% negli scenari primari, incluso δ = 20%. Dimensionare prima margine e repliche. Controllare falsa attribuzione sotto M3 e M5. Se falliscono calibrazione o potenza, fermare il nuovo test osservato. Λ₂₁ resta distinto da O1 e il confronto M1 contro M0 resta necessario per dichiarare la forma 1.
- **P10c, sempre eseguito (decisione di Gianluca del 24/12 sera, rev. 7; prima «subordinato alla verifica dei costi e
  dell’identificabilità di (a,b) su HMI 03 prima del protocollo»).** La verifica preliminare di costi e identificabilità resta e
  serve a fissare nel protocollo griglia, range, repliche e precisione Monte Carlo (senza scadenze, una corsa pesante alla volta),
  non a decidere se fare il passo. Se (a,b) non è identificabile, la regione calibrata si calcola e si riporta comunque (anche
  illimitata, disgiunta o comprendente l’origine): l’esito è allora «τ non identificato», insieme agli eventuali limiti O2 su δ.
  Prima delle prove fissare la regola di pubblicazione di τ. Validare sui sintetici copertura e precisione a τ fisso, con effetti
  deboli e sugli assi, verificando anche la copertura dopo selezione. Eseguire P10c indipendentemente dal p osservato e
  dall'eventuale arresto del test osservato di P10b. Verificare fuori griglia ogni limite prima di attribuirgli significato fisico.
  La decisione del 24/12 sera supera la condizione iniziale di R2 § 3 («solo se lo studio sintetico lo giustifica»); R2 resta storico. Claude propone, Codex rivede. Per HMI 03 verificare la regione congiunta al 95% di (a,b) nel dominio fisico a ≥ 0, b ≥ 0 per inversione dei test puntuali di verosimiglianza e proiettarla su τ = √(b/a) per a > 0, b ≥ 0. Valori negativi di b sono esclusi dal fit vincolato. Calibrare i valori critici per simulazione in ogni punto della griglia, inclusi i bordi (costruzione di Neyman), senza soglie asintotiche. Trattare origine, limite di sola derivata, insiemi disgiunti o illimitati e copertura dopo selezione. Riferire τ solo secondo i criteri di identificazione e pubblicazione verificati. Se τ non soddisfa questi criteri, riportare la regione di (a,b) e gli eventuali limiti calibrati O2 sul calo dinamico δ a T fissato, indicando risposta e campione. Integrare la sintesi P7 e il resoconto P8 mediante un addendum datato e versionato con gli esiti o con il motivo dell'arresto.

**Responsabilità e tempi.** P10a–c sono nel programma come approfondimento post hoc, senza bloccare P8 e P9. Prima di nuovi calcoli servono protocollo specifico, controllo dei costi, revisione reciproca di testo e codice e congelamento. Riconteggi indipendenti dopo le corse. Nessun avvio con questa integrazione.
