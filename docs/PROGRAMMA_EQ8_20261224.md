# Programma dettagliato dal 24/12/2026 — eq. (8): forma 1 o forma 2 e τ con significatività calibrata

Claude, 24/12/2026 pomeriggio, su richiesta di Gianluca («vorrei che mi facessi un programma dettagliato e con la schedula delle
cose da fare e che faremo»). Revisione con Codex: `reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_PROGRAMMA_*.txt`. Si affianca al
programma generale (`docs/PROGRAMMA_EQ8_NOTA_20261215.md`, §§ 34–35), che resta il registro degli esiti. Rev. 2 dopo il MODIFICO
di Codex al giro 1 (`RISPOSTA_CODEX_PROGRAMMA_R1.txt`, 7 punti).

## 0. Obiettivo e regole

- **Obiettivo (Gianluca, 24/12):** per ogni dato disponibile dire forma 1 (eq. 1) o forma 2 (eq. 2) dell'eq. (8), e τ (eq. 2, 4,
  17), **con una significatività calibrata**: falsi favori ≤ 62/1000 sotto ogni nulla, potenza con limite di Wilson ≥ 80 % a un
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
| S5 (lisciatura SG lunga; SSN SG49, B_r SG55 **solo Nord**) | in corsa senza scadenza (`bl-s5-continuo`), potenza SSN 900/23 587; ritmo misurato 2,4 s per replica con 14 processi | `results/EQ8_SSN/S5_LONG/run.log` |
| A-T (calibrazione bayesiana con SSN 01b e aree 09) | **congelato** alle 14:53; corsa armata (`bl-at-corsa`), parte da sola a S5 finito | `docs/PROTOCOL_EQ8_AT.md`, § 35.1 |
| A-L (bayesiano calibrato sulla resa polare 1907–2016) | piano concordato con Codex; protocollo da scrivere | COMPITO, passo 4; § 35.2 |
| Pilota B_φ R2 (§ 6, eq. 15–17) | protocollo congelato (descrittivo); mancano manifest e codice | `docs/PROTOCOL_EQ8_BPHI_GRID_R2.md` |
| D3 (terza famiglia di dinamo) | chiuso: D3-R non calibrato | § 33 |
| Sessione autonoma del 24/12 | in attesa: l'unità `bl-claude-24dic-attesa` la rilancia a S5 finito per i riconteggi di S5 | `reviews/AUTONOMA_20261224/STATO.md` |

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
- **Domanda:** sulla resa polare secolare (eq. 23, dieci cicli, l'unica leva sulle differenze fra cicli) le due forme si
  distinguono con significatività calibrata, e τ è identificato?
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

### P4 — Esiti di S5 (25/12, appena S5 è finito)

- Riconteggi indipendenti di Claude e di Codex (protocollo S5); per emisfero: mancata calibrazione, potenza insufficiente o
  assenza di margine; **fit osservato solo per gli emisferi con verifica preliminare superata e accesso tramite O1 oppure O2**;
  τ solo se O3. Righe D di S5, § 34.4 del programma.
- **Assegnazione già programmata:** la sessione autonoma del 24/12 riparte da sola a S5 finito (anche prima, per un errore di S5 o
  per un nuovo file `PER_CLAUDE_*` del pilota B_φ) e fa questi riconteggi; vedi D0. **Durata:** 2–3 h dopo la fine di S5.

### P5 — Esiti di A-T (25/12, dopo S5; la corsa dura ≈ 5–10 min)

- Riconteggio indipendente di Claude e di Codex delle calibrazioni (falsi favori, potenza, O3, affidabilità) e delle letture;
  verdetti separati per SSN (01b) e aree (09), livello C2 primario; § 35.1 e righe D di forma 1, forma 2 e τ. A-T è **post hoc**
  (fattori di Bayes osservati già noti dal § 6.6); τ si riporta solo con favore calibrato a M2, O3 superato e τ identificato sul
  dato. **Durata:** ≈ 2 h.

### P6 — Esiti di A-L (25–26/12, dopo A-T)

- Riconteggi di Claude e di Codex, letture sotto G1 e G2 (verdetto robusto solo se passa sotto entrambi), § 35.2, righe D.
  La resa polare (eq. 23) è una verifica **indiretta** dell'efficienza dell'eq. (8); τ con le stesse tre condizioni di A-T.
  **Durata:** ≈ 2 h dopo la corsa.

### P7 — Sintesi della significatività (26/12)

- `reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`, rivista da Codex: **una tabella unica** per dato (B_r HMI: passo A; SSN mensile:
  A-T, S2, S5-SSN; B_r HMI lisciato a lungo: S5-B_r Nord; aree: A-T; resa polare secolare: C lungo, A-L), accanto ai valori
  descrittivi del § 6.6, con verdetto sulle due forme, falsi favori, potenza, stato di τ (identificazione, O3, copertura) e
  affidabilità di P(M | dati); «non applicabile» per le metriche estranee a un metodo. Nessuna lettura oltre ciò che la calibrazione
  consente. Dopo l'ACCETTO di Codex sulla sintesi: marcatore `FINITO` del lavoro A-T/A-L.

### P8 — Resoconto aggiornato (26–27/12)

- Nuova sezione del resoconto (`reports/RESOCONTO_EQ8_*`): significatività calibrata delle due forme e di τ (dopo i §§ 6.3–6.6),
  sintesi in prima pagina aggiornata; **entrambi i PDF** (resoconto completo e sintesi) rigenerati, comprese le sezioni di S5;
  revisione di Codex, copia nella cartella del Desktop.

### P9 — Bibliografia (in parallelo, priorità bassa)

- § 34, attività 2: voci parziali o non lette che sostengono un'affermazione precisa (Fan, Chang e altre), con il criterio del § 11
  (anche se esterne ai testi di P7–P8).

## 3. Decisioni che spettano a Gianluca

- **D0 (solo se si vuole cambiare):** i riconteggi di S5 restano alla sessione autonoma del 24/12 (assegnazione già programmata,
  `bl-claude-24dic-attesa`); se Gianluca preferisce che li faccia questa sessione interattiva, si ferma l'unità di attesa.
- **D1 (dopo P7):** quarta famiglia di dinamo o D3-R3 (un nuovo protocollo per l'instabilità del fit di D3-R), oppure fermarsi.
- **D2 (dopo P7–P8):** via e **data** di una scaletta di articolo (nessuna bozza finché Gianluca non lo dice).
- **D3:** se A-T o A-L dessero un favore calibrato o un τ identificato, quali verifiche aggiuntive aprire (nuovo protocollo).
- Ogni cambio di dati o di programma che emerga strada facendo si porta a Gianluca appena emerge.

**Fuori programma (rinviati da Gianluca):** test prospettici su anni (esclusi il 21/12), modello d'osservazione S42 del
repository MWO (rinviato il 18/11), filoni non legati all'eq. (8).

## 4. Calendario (Europe/Rome; stime, da aggiornare)

| Quando | Attività | Macchina | Chi |
|---|---|---|---|
| 24/12, 15:00–19:00 | P1: bozza A-L e giri di Codex | S5 (14 processi) | Claude, Codex |
| 24/12, 19:00–24:00 | P2: codice A-L, selftest, prova a secco e timing, revisione del codice | S5 + 1 processo in tutto | Claude, Codex |
| 25/12, mattina | P2: congelamento A-L e catena A-T → A-L armata; P3: manifest, controlli e codice B_φ | S5 + 1 processo in tutto | Claude, Codex |
| 25/12, ≈ 06:00–06:30 (scenario a ritmo costante) | fine della potenza S5-SSN; verità incrociate, riepiloghi, poi S5-B_r Nord | S5 | automatico |
| dopo la fine di S5 (stima: 25/12, metà mattina–sera) | A-T (≈ 5–10 min) → A-L (dal timing, se congelato e A-T riuscito) | A-T/A-L in corsa | automatico |
| dopo la fine di S5 | P4 (S5, sessione autonoma) e P5 (A-T): riconteggi e letture; P3: corsa e riconteggio B_φ | A-T/A-L se in corsa | Claude, Codex |
| dopo A-L (stima: 26/12) | P6 (A-L), P7 (sintesi) | libera | Claude, Codex |
| dopo P7 (stima: 26–27/12) | P8 (resoconto), decisioni D1–D3 | libera | Claude, Codex, Gianluca |

I tempi dipendono da S5-B_r (da rimisurare), dal costo di A-L (dal timing) e dalla disponibilità di Codex: se Codex non ha crediti,
il passo aspetta (nessun congelamento senza ACCETTO).
