# BQ-D su HMI — da quali termini dipende il tilt medio: BOZZA rev. 2 (non congelata)

**Rev. 2 (1° dicembre, Claude, dopo la revisione di Codex in `reviews/BQ_D_CODEX_REVIEW_20261201/`):**
- formula di D6 corretta (σ₀ e q come nel modello di base; D6 conserva il termine di attività di D1);
- verdetto «confronto non conclusivo» se l'ottimo di D1 o D3 non è confermato o non è finito; la fase 2 resta chiusa;
- controllo delle code per terzili: diagnostica descrittiva sui dati adattati; il confronto con le repliche è rinviato;
- ricevuta: le mappe degli hash devono coincidere esattamente con `INPUTS.csv` e `CODE.csv` del manifest;
  `scripts/bq_d_synth.py` entra nel codice congelato; comando osservato con `--out`;
- §5: prove sintetiche come verifica successiva, con semi nuovi e regola per le repliche non conclusive;
- non bloccanti: sin|λ| esplicito; «non rilevata» circoscritto al confronto e al campione HMI; D5 rinviato a una
  specifica dedicata.
- secondo giro di Codex (stesso giorno): fase 2 chiusa nel risultato osservato preliminare, aperta solo con D3 favorito
  e la verifica sintetica registrata completa sui tre nulli; soglia solo sul run registrato (20 repliche, semi
  verificati); riepilogo con Clopper–Pearson degli ottimi confermati e deviazione standard del guadagno D6 − D1;
  percorsi duplicati nel manifest rifiutati.
- giri 3–5 di Codex (stesso giorno): il riepilogo sintetico verifica nome, seme, SHA-256 della risposta e del codice di
  ogni replica (anche allo scadere del `--deadline`) e solo le repliche 0–19; la fase 2 si decide con un comando
  operativo che ricontrolla ricevuta e codice e ricalcola il riepilogo dai file; il manifest deve elencare esattamente
  gli input e il codice richiesti; il META verificato è lo stesso `META.json` usato per autorizzare il job; in D5 la
  saturazione agisce solo su k_(c,h), il termine di attività resta additivo e fisso come in D3.
- sesto giro di Codex (stesso giorno): la fase 2 non si fida del RESULT osservato salvato (rifà il fit e decide sui
  confronti ricalcolati); ogni replica sintetica salva il riassunto dei fit e il riepilogo ricalcola i flag, rifiutando
  quelli contraddittori; `--phase2` scrive sempre `PHASE2_DECISION.json`.
- settimo giro di Codex (stesso giorno): la fase 2 usa il riepilogo ricalcolato in memoria, non `SUMMARY.json` riletto;
  il numero di parametri salvato di ogni candidato deve essere quello strutturale; la decisione si scrive anche se
  l'impronta del codice non è calcolabile (fase 2 chiusa).
- ottavo giro di Codex (stesso giorno): tipi stretti nel riassunto dei fit (ottimo confermato solo se è il booleano vero,
  log-verosimiglianza numerica); valori di tipo errato rifiutati.

**Rev. 1 (30 novembre sera, Claude, con le indicazioni di Codex nella consegna `docs/BL_HANDOFF_CODEX_CLAUDE_20261201.md`):**
- confronto principale D3 contro D1;
- D4 e D5 come sensibilità;
- centro del log-flusso alla mediana esatta;
- tolta l'equivalenza generica fra lineare e saturante;
- nuovo candidato D6 di dispersione (pavimento), nato dall'esplorazione dei residui dello stesso campione;
- **struttura in due fasi (utente, 30 novembre sera):** prima si rileva se il tilt medio dipende dal flusso; le forme
  si confrontano solo se una dipendenza è rilevata (§4).

30 novembre 2026, Claude, prima di qualunque fit BQ-D. Piano di riferimento: `docs/BL_WORK_PLAN.md` §3ter. Base e
regole comuni: protocollo BQ-HMI congelato (ricevuta `docs/PROTOCOL_BQ_HMI_FREEZE.json`, 187d5d6). Obiettivo servito:
quenching del tilt (pilastro 2), poi la sorgente BL nel bilancio P.

**Non cieco:** sono noti T3, Q1–Q3, T4 e il primo risultato BQ-HMI di oggi (quenching con l'attività emisferica non
rilevato: L1 favorisce M0, L2 β = −2,44 [−5,88; +1,06]; P2 «modello non adeguato» per persistenza e code). La bozza
nasce dopo quel risultato e lo dichiara.

## 1. Domanda

BQ-D verifica se il **tilt medio** dipende da variabili che distinguono le regioni o gli emisferi **dentro lo stesso
campione HMI**. Ha una motivazione propria rispetto a BQ-HMI: il contrasto fra due soli cicli è un possibile limite
per l'attività globale, ma il flusso delle singole regioni varia di più di due ordini di grandezza nello stesso
campione (log₁₀(Φ/10²¹ Mx) da 0 a 2,5; quantili 10–50–90 % = 0,18 / 0,79 / 1,50).

## 2. Termini e ruoli (precisazione richiesta da Codex)

Base comune: k_(c,h)·sin|λ| + stati AR(1) u + effetti di famiglia + residuo individuale (L1 gaussiano, L2 t₄), come in
BQ-HMI.

- **Dispersione, già nel modello:** σ_i = σ₀·exp(q·log₁₀(Φ_i/10²¹ Mx)). Il flusso entra già nella **larghezza** della
  distribuzione dei tilt. Non cambia.
- **Nuovo termine sul tilt medio:** il flusso modula la **pendenza media della legge di Joy**,
  k_eff,i = k_(c,h) + β_Φ·ℓ_i, con ℓ_i = log₁₀(Φ_i/10²¹ Mx) − ℓ̄, dove ℓ̄ è la mediana esatta del campione
  (circa 0,79, valore descrittivo). Nel modello è una colonna in più della matrice: ℓ_i·sin|λ_i|. In tutto il documento
  «sin λ» indica sin|λ| (latitudine in valore assoluto), come nel disegno BQ-HMI.
- **Attività emisferica:** è quella già usata in BQ-HMI, a_i = A_monthly,i − 1 (SILSO emisferico normalizzato per
  emisfero; da −1,0 a +3,05).
- **Attività globale contro emisferica: due domande diverse, da tenere distinte.**
  - (G1) **sostituzione:** l'attività globale (numero di macchie totale, normalizzato allo stesso modo) descrive meglio
    dell'emisferica? Si confrontano MQ_hem e MQ_glob, ciascuno con un solo termine.
  - (G2) **contributo a parità di globale:** l'emisferica aggiunge qualcosa una volta inclusa la globale? Modello con
    i due termini insieme.

  **Da decidere:** quale delle due è la domanda principale. Proposta: G1 come principale, perché più semplice e
  identificabile; G2 come secondaria, con la prova sintetica di separabilità del §5.

## 3. Candidati (pochi, fissati prima dei fit)

| Codice | Termini sul tilt medio | Forma | Parametri in più |
|---|---|---|---|
| D0 | nessuno | — | 0 (= M0) |
| D1 | attività emisferica a | lineare | 1 (= MQ di BQ-HMI) |
| D2 | flusso della regione ℓ | lineare | 1 |
| D3 | a + ℓ | lineare additiva | 2 |
| D4 | attività emisferica | saturante k_(c,h)/(1 + (A/A_q)²) | 1 (A_q > 0) |
| D5 | attività emisferica a (lineare, come in D3) + flusso saturante | k_(c,h)/(1 + (Φ/Φ_q)²) + β_a·a | 2 (β_a; Φ_q > 0) |
| D6 | attività emisferica a (lineare, come D1); **dispersione con pavimento** | σ_i² = σ_a² + σ₀²·exp(2q·log₁₀(Φ_i/10²¹ Mx)) | 1 (σ_a ≥ 0) |

- D1 è già stimato (BQ-HMI): si ripete solo per avere tutti i candidati sugli stessi record con lo stesso codice.
- Le forme saturanti (§3ter del piano) sono lineari nei k_(c,h) a A_q o Φ_q fissato. Griglia, criterio e collaudo di
  D5 **non** sono fissati da questo protocollo: se la fase 1 apre la fase 2, D5 avrà una specifica dedicata, scritta e
  congelata prima del suo fit (revisione di Codex, 1° dicembre).
- **D4 e D5 sono condizionati alla fase 1 (§4): si eseguono solo se la dipendenza dalla stessa variabile è rilevata.**
  D4 (attività) quindi non si esegue: BQ-HMI non ha rilevato la dipendenza dall'attività emisferica. D5 (flusso) solo
  se la fase 1 rileva la dipendenza dal flusso. La forma moltiplicativa impone una direzione all'effetto
  quando k è positivo, e l'assenza di effetto (A_q o Φ_q → ∞) sta al bordo dello spazio dei parametri. Con il
  log-flusso di D2 lineare e saturante sono curve diverse: si confrontano sul supporto comune, senza assumere che
  coincidano a flussi bassi.
- **D6, pavimento di dispersione** (indicazione di Codex, 30 novembre). Nasce dall'esplorazione dei residui degli
  stessi dati HMI: i residui estremi si concentrano nelle regioni a flusso medio e alto (oltre tre scale: 0 %, 1,8 %,
  2,3 % per terzili di flusso). Due spiegazioni sono compatibili: una dispersione che cala troppo in fretta con il
  flusso, oppure una forma delle code che varia con il flusso.
  - Si confronta con D1 tenendo fissi la t₄ (in L2) e il modello del tilt medio, per vedere cosa cambia aggiungendo
    il solo pavimento σ_a.
  - σ_a = 0 è al bordo: niente lettura formale del BIC per questo confronto; si riportano le log-verosimiglianze e
    la stima di σ_a.
  - Prima dei fit si fissa, per D1 e D6, la **diagnostica descrittiva** per terzili di flusso: frazione dei residui
    standardizzati oltre tre scale sui dati adattati (parte condivisa mediata su 200 estrazioni dei latenti ai
    parametri di massima verosimiglianza). Non è un confronto predittivo e non decide nulla: il confronto dati contro
    repliche è rinviato a una tappa successiva.
- Forma esponenziale, legge di potenza, attività locale e latitudine/fase: **non** in questa prima tappa. L'attività
  locale attende i raggruppamenti; la latitudine/fase va tenuta separata dal quenching di latitudine T4.

## 4. Confronti e lettura (stesse regole di BQ-HMI)

**Due fasi** (utente, 30 novembre sera). Non ha senso chiedersi la forma di una dipendenza non rilevata.
- **Fase 1, rilevazione:** il tilt medio dipende dal flusso della regione? Candidati D0–D3 e D6.
- **Fase 2, forma:** solo se la fase 1 rileva la dipendenza dal flusso secondo la regola sotto; allora D5 (saturante nel
  flusso) contro D3, tenendo fissa l'attività emisferica (stesso termine lineare in a) così che il confronto cambi solo
  la forma del termine di flusso (Codex). Se la fase 1 non rileva nulla, la fase 2 non si esegue e lo si riporta.
- **Regola di rilevazione:** nel confronto principale D3 contro D1, tutte e tre le penalità favoriscono D3. D2 contro
  D0 e D3 contro D2 sono descrittivi e non aprono la fase 2.
- **Confronto non conclusivo** (revisione di Codex, 1° dicembre): se l'ottimo di D1 o di D3 non è confermato (meno di
  due partenze riuscite entro 10⁻³ dal migliore) o la log-verosimiglianza o un Δ BIC non è finito, il verdetto è
  «confronto non conclusivo»: nessuna rilevazione, fase 2 chiusa. Una partenza che si interrompe con un errore numerico
  o finisce con un valore non finito conta come non riuscita.
- **Apertura della fase 2** (secondo giro di Codex, 1° dicembre): nel risultato osservato preliminare la fase 2 resta
  **chiusa** anche se D3 è favorito (si riporta «D3 favorito, fase 2 in attesa della verifica sintetica»). Si apre solo
  se D3 è favorito **e** la verifica sintetica registrata del §5 è completa: per ciascuno dei tre nulli (G_none, G_a,
  G_floor) 20 repliche registrate su 20, entro la soglia del caso peggiore. La decisione si prende solo con
  `scripts/bq_d_l1.py --phase2 --observed-result <dir>/RESULT.json --synth-dir <dir> --out <dir>`, che: richiede la
  ricevuta BQ-D valida e il RESULT osservato prodotto con il codice congelato; **rifà il fit osservato** (deterministico,
  circa 1 minuto, solo dopo i controlli della ricevuta) e richiede che lo SHA-256 della risposta coincida con
  `meta.response_sha256` e che log-verosimiglianze e confronti coincidano con quelli salvati entro 10⁻⁶; decide sui
  confronti **ricalcolati** (D3 favorito dai Δ BIC); ricalcola il riepilogo dai file delle repliche (nome, seme, SHA-256
  della risposta e del codice, flag ricalcolati dai fit, §5) e usa quel riepilogo in memoria, senza rileggere
  `SUMMARY.json`; riconta rilevazioni false e non conclusivi senza fidarsi del flag salvato; scrive **sempre**
  `PHASE2_DECISION.json`: se il RESULT o la directory dei sintetici mancano, o un controllo si interrompe (rifiuto o
  errore, anche nel calcolo dell'impronta del codice), la fase 2 resta chiusa e il motivo è riportato (giri 6–7 di Codex).
- **Lettura del segno** (Codex, 30 novembre sera):
  - D3 favorito con β̂_Φ < 0: dipendenza dal flusso nella direzione del quenching locale;
  - D3 favorito con β̂_Φ > 0: dipendenza dal flusso **nella direzione opposta al quenching**, riportata come tale;
  - D3 non favorito (confronto conclusivo): «dipendenza dal flusso non rilevata nel confronto D3 contro D1 sul
    campione HMI». Non si estende ad altri confronti, campioni o strumenti.

1. **Prima tappa, L1** (subito dopo il congelamento, come oggi):
   - massima verosimiglianza di D0–D3 e D6 sugli stessi record (D5 solo in fase 2), 20 partenze, ottimi confermati,
     segnalazioni al bordo;
   - Δ BIC rispetto a D0 con le tre penalità (N_CR, N_regioni, N_record);
   - lettura: «stesso modello favorito con tutte le penalità», altrimenti «dipende dalla penalità»; nome «sensibilità
     euristica della penalizzazione».
   - **Confronto principale (Codex): D3 contro D1**, cioè se il flusso della regione aggiunge informazione a parità
     di attività emisferica, già usata in BQ-HMI.
   - Completano la lettura: D2 contro D0 e D3 contro D2.
   - D6 contro D1 (dispersione): sempre, indipendente dalle due fasi, perché corregge il modello e non è un termine
     di quenching.
   - Fase 2, solo se aperta: D5 contro D3 (stessa attività lineare; flusso lineare o saturante), dopo il collaudo
     dedicato.
   - Il confronto globale/emisferico (G1, G2 del §2) è un quesito distinto e può seguire.
2. **Seconda tappa, L2 bayesiano** solo per i candidati lineari (D2, D3), con la stessa configurazione del fit
   sull'intero campione e il controllo P2. Le forme saturanti in L2 richiedono codice nuovo: rinviate.
3. **Lettura del controllo predittivo:** se P2 segnala ancora persistenza o code, il risultato porta l'avvertenza di
   inadeguatezza nel primo resoconto, come in BQ-HMI. Nessun candidato viene preferito perché «risolve» P2 senza che
   questo fosse un confronto predefinito.
4. **Esito ammesso:** dati compatibili con più dipendenze, senza graduatoria netta.

## 5. Prove sintetiche (fase 1; verifica successiva al fit osservato, revisione di Codex del 1° dicembre)

**Ruolo:** generatori, semi, conteggi e soglie si congelano con il protocollo; le 100 repliche si eseguono **dopo** il
fit osservato, nella prima notte BQ libera (le notti 1→2 e 2→3 dicembre sono di SFT). Fino ad allora il fit osservato
si riporta come **preliminare, con la calibrazione sintetica in attesa**.

**Generatori** (`scripts/bq_d_l1.GENERATORS`). Sono quelli del pilota di identificabilità (parametri TRUE, residui
gaussiani, senza v) sul disegno HMI reale, con un termine vero alla volta:

| Generatore | β_a | β_ℓ | Pavimento σ_a | Domanda |
|---|---|---|---|---|
| G_none | 0 | 0 | 0 | falsi positivi del flusso |
| G_a | −5 | 0 | 0 | il flusso «ruba» un effetto di attività? |
| G_l | 0 | −5 | 0 | potenza per il flusso (ampiezza grande) |
| G_l_small | 0 | −2,5 | 0 | potenza per il flusso (ampiezza moderata) |
| G_floor | 0 | 0 | 10 | una dispersione con pavimento simula un effetto sul tilt medio? |

**Repliche e semi:** 20 per generatore; risposte `default_rng(36_472_000 + 100·indice del generatore + replica)`
(indici 0–4 nell'ordine della tabella, repliche 0–19). Base nuova: la base 36_471_000 (replica 0) è stata usata e
letta nella prova breve del 1° dicembre e non entra nelle prove registrate. Ogni replica esegue tutto l'insieme di
candidati (D0, D1, D2, D3, D6) con le 20 partenze del confronto L1.

**Conteggi** su tutte le repliche previste, ciascuno con l'intervallo di Clopper–Pearson al 95 %:
- **flusso rilevato:** D3 favorito su D1 con tutte e tre le penalità e ottimi di D1 e D3 confermati e finiti, con il
  segno di β̂_ℓ;
- **confronto non conclusivo** (regola del §4): non è una rilevazione, si conta a parte;
- **attività rilevata:** D1 favorito su D0 con tutte e tre le penalità, β̂_a < 0, ottimi di D0 e D1 confermati e finiti;
- repliche con tutti gli ottimi confermati, con l'intervallo di Clopper–Pearson;
- per il pavimento: guadagno di log-verosimiglianza D6 − D1 e σ̂_a (media e deviazione standard sulle repliche in cui
  sono finiti), anche sotto i generatori senza pavimento.

**Run registrato:** la soglia si valuta solo sul run con 20 repliche per generatore (`--reps 20`); con un numero
diverso il riepilogo è marcato «non registrato» e la soglia non si valuta. Ogni file di replica riporta il seme e lo
SHA-256 della risposta; alla ripresa e nel riepilogo (anche allo scadere del `--deadline`) un file con nome, seme o
SHA-256 della risposta diversi da quelli registrati è rifiutato: il riepilogo rigenera ogni risposta registrata per
controllarla (terzo giro di Codex). Le repliche registrate sono solo 0–19: un indice fuori intervallo è rifiutato e
la soglia si valuta solo se per il generatore ci sono esattamente le repliche 0–19 (quarto giro di Codex). Ogni file
salva anche il riassunto dei fit per candidato (log-verosimiglianza, k, ottimo confermato, β_ℓ, β_a, σ_a, bordi): il
riepilogo ricalcola con le regole del §4 conclusività, rilevazione del flusso e dell'attività, Δ BIC principale e ottimi
confermati, rifiuta un file i cui valori salvati contraddicono il ricalcolo, il cui numero di parametri k differisce
da quello strutturale del candidato sul disegno o i cui valori hanno un tipo errato (per esempio un ottimo confermato
che non è il booleano vero), e conta solo i valori ricalcolati (giri 6–8 di Codex).

**Soglia operativa, caso peggiore:** sotto G_none, G_a e G_floor, rilevazioni false del flusso + confronti non
conclusivi ≤ 3 su 20 (una replica non conclusiva potrebbe nascondere una rilevazione falsa). La potenza (G_l,
G_l_small) e il guadagno del pavimento si riportano senza soglia di sblocco.

**Se un generatore nullo supera la soglia:** il fallimento si riporta accanto al fit osservato; il confronto osservato
non si legge come rilevazione e la fase 2 non si apre (anche se il fit osservato aveva favorito D3). La regola è nel
codice (`bq_d_l1.phase2_decision`).

**Codice e calendario:** `scripts/bq_d_synth.py`, circa 1 minuto per replica, cioè 100 repliche in circa 1,7 ore su un
processo. Si corre nella prima notte BQ libera dopo il congelamento (non nelle notti di SFT).

**Prova breve del 1° dicembre** (una replica per generatore con la base 36_471_000, solo collaudo, risultati letti): con G_l (β_ℓ = −5) il flusso non è rilevato (Δ BIC da
+1,1 a +3,5, β̂_ℓ = −4,0); con G_floor σ̂_a = 11,9 ma il guadagno D6 − D1 è solo 0,95. È un'anticipazione che la
potenza per il flusso e per il pavimento sarà bassa sul solo disegno HMI: le 20 repliche la quantificheranno.

**Forme saturanti (fase 2):** prove proprie solo se la fase 1 apre la fase 2.

## 6. Codice (stato al 1° dicembre)

- **Fatto** (`scripts/bq_d_l1.py`, selftest 5/5):
  - candidati D0–D3 con colonne in più (a·sin λ; ℓ·sin λ, con ℓ centrato alla mediana esatta);
  - D6 con il pavimento di dispersione, tramite il moltiplicatore di precisione per record del sistema esistente
    (verificato contro la covarianza densa entro 6·10⁻¹⁴; σ_a → 0 riproduce D1);
  - 20 partenze, conferma degli ottimi e segnalazioni al bordo come in BQ-HMI;
  - confronti del §4 con il verdetto «confronto non conclusivo» e la diagnostica descrittiva delle code per terzili;
  - risposta osservata rifiutata senza la ricevuta BQ-D, senza corrispondenza esatta fra le mappe degli hash della
    ricevuta e le righe di `INPUTS.csv` e `CODE.csv` del manifest (percorsi duplicati rifiutati), e senza
    l'autorizzazione della riga del manifest;
  - fase 2 chiusa nel risultato osservato; il comando `--phase2` la apre solo dopo la verifica sintetica registrata,
    rifà il fit osservato e lo confronta con il RESULT salvato, e scrive sempre `PHASE2_DECISION.json`;
  - il manifest deve elencare esattamente gli input richiesti (catalogo P1, SILSO emisferico) e il codice congelato
    `FROZEN_CODE` (14 file, incluso `scripts/bq_d_synth.py`); `--observed-manifest` deve essere il file `META.json`.
  - Selftest 11/11 (rev. 2, dopo l'ottavo giro); `scripts/bq_d_synth.py --selftest` 9/9 (regole del riepilogo su
    file finti con fit coerenti; flag contraddittori, k impossibili e tipi errati rifiutati).
- **Fatto:** esecutore delle prove sintetiche `scripts/bq_d_synth.py` (prova breve su una replica per generatore:
  circa 1 minuto per replica) e generatore del manifest `scripts/bq_d_manifest.py`. Manifest preparatorio in
  `reviews/BQ_D_OBSERVED_MANIFEST_20261201_PREP2/` (rigenerato dopo l'ottavo giro), da rigenerare con il codice finale.
- **Da fare per la seconda tappa (L2 per D2 e D3):** colonne in più in `bq_full_posterior.py`. È rinviato dopo la fase
  1 L1; non serve al primo risultato.

## 6bis. Congelamento (passi, nessuno ancora eseguito)

1. Revisione di Codex della bozza e del codice: rev. 1 rivista il 1° dicembre (quattro correzioni bloccanti, chiuse
   nella rev. 2); rev. 2 confermata dal giro 9 di Codex (2 dicembre: «preparazione completa, nessun bloccante»).
   **Via esplicito dell'utente al congelamento e al fit sui dati HMI: 2 dicembre 2026.**
2. Prove sintetiche del §5: **verifica successiva** (decisione di Codex, 1° dicembre), nella prima notte BQ libera.
3. Manifest rigenerato con il codice finale (incluso `scripts/bq_d_synth.py`); ricevuta
   `docs/PROTOCOL_BQ_D_HMI_FREEZE.json` (campi sha256, manifest_sha256, inputs_sha256, code_sha256, freeze_commit,
   not_blind; inputs_sha256 e code_sha256 uguali alle righe di `INPUTS.csv` e `CODE.csv`) con il **via esplicito
   dell'utente**.
4. Dopo la ricevuta: `OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --response observed --observed-manifest
   <dir>/META.json --out <dir>` (circa 1 minuto); risultato riportato come preliminare fino alle prove del §5.
5. Dopo le prove del §5 (prima notte BQ libera): decisione sulla fase 2 con `scripts/bq_d_l1.py --phase2` (§4).

## 7. Punti aperti per l'utente e Codex

0. ~~Generatori, ampiezze e conteggi del §5~~: scritti il 1° dicembre, rivisti da Codex il 1° dicembre.
5. ~~Prove sintetiche: prerequisito o verifica successiva?~~ Verifica successiva (Codex, 1° dicembre; §5).

1. G1 o G2 come domanda principale sull'attività globale (proposta: G1).
2. ~~Intervalli delle griglie per A_q e Φ_q~~: rinviati alla specifica dedicata di D5, solo se la fase 2 si apre
   (D4 non si esegue).
3. ~~Se D4–D5 entrano già nella prima tappa~~ — deciso (utente, 30 novembre sera): solo in fase 2, se la dipendenza è
   rilevata; D4 non si esegue.
4. **Se BQ-D non rileva nulla:** la conclusione è «dipendenza non rilevata nei confronti eseguiti sul campione HMI
   (attività emisferica in BQ-HMI, flusso delle regioni in BQ-D)», senza estenderla ad altri campioni o strumenti. In letteratura il quenching emerge soprattutto dal confronto fra cicli
   di forza diversa, che con due cicli non è possibile: è la motivazione per la decisione separata su BQ-M, insieme
   allo studio di potenza.
