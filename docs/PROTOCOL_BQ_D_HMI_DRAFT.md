# BQ-D su HMI — da quali termini dipende il tilt medio: BOZZA rev. 1 (non congelata)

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

Base comune: k_(c,h)·sin λ + stati AR(1) u + effetti di famiglia + residuo individuale (L1 gaussiano, L2 t₄), come in
BQ-HMI.

- **Dispersione, già nel modello:** σ_i = σ₀·exp(q·log₁₀(Φ_i/10²¹ Mx)). Il flusso entra già nella **larghezza** della
  distribuzione dei tilt. Non cambia.
- **Nuovo termine sul tilt medio:** il flusso modula la **pendenza media della legge di Joy**,
  k_eff,i = k_(c,h) + β_Φ·ℓ_i, con ℓ_i = log₁₀(Φ_i/10²¹ Mx) − ℓ̄, dove ℓ̄ è la mediana esatta del campione
  (circa 0,79, valore descrittivo). Nel modello è una colonna in più della matrice: ℓ_i·sin λ_i.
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
| D5 | attività emisferica a (lineare, come in D3) + flusso saturante | (k_(c,h) + β_a·a)/(1 + (Φ/Φ_q)²) | 2 (β_a; Φ_q > 0) |
| D6 | nessuno sul tilt medio (come D1); **dispersione con pavimento** | σ_i² = σ_a² + σ_b²·(Φ_i/10²¹ Mx)^(2q) | 1 (σ_a ≥ 0) |

- D1 è già stimato (BQ-HMI): si ripete solo per avere tutti i candidati sugli stessi record con lo stesso codice.
- Le forme saturanti (§3ter del piano) sono lineari nei k_(c,h) a A_q o Φ_q fissato. In L1 si profila A_q (o Φ_q) su una
  griglia fissata prima (log-uniforme, 41 punti su un intervallo da fissare) e i k per GLS, con lo stesso codice del
  confronto L1.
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
  - Prima dei fit si fissa lo stesso controllo per terzili di flusso (frazione di residui oltre tre scale, dati
    contro repliche) per D1 e D6.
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
- **Lettura del segno** (Codex, 30 novembre sera):
  - D3 favorito con β̂_Φ < 0: dipendenza dal flusso nella direzione del quenching locale;
  - D3 favorito con β̂_Φ > 0: dipendenza dal flusso **nella direzione opposta al quenching**, riportata come tale;
  - D3 non favorito: «dipendenza non rilevata nei confronti eseguiti su HMI».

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

## 5. Prove sintetiche prima dei dati (fase 1; scritte il 1° dicembre, da rivedere con Codex)

**Generatori** (`scripts/bq_d_l1.GENERATORS`). Sono quelli del pilota di identificabilità (parametri TRUE, residui
gaussiani, senza v) sul disegno HMI reale, con un termine vero alla volta:

| Generatore | β_a | β_ℓ | Pavimento σ_a | Domanda |
|---|---|---|---|---|
| G_none | 0 | 0 | 0 | falsi positivi del flusso |
| G_a | −5 | 0 | 0 | il flusso «ruba» un effetto di attività? |
| G_l | 0 | −5 | 0 | potenza per il flusso (ampiezza grande) |
| G_l_small | 0 | −2,5 | 0 | potenza per il flusso (ampiezza moderata) |
| G_floor | 0 | 0 | 10 | una dispersione con pavimento simula un effetto sul tilt medio? |

**Repliche e semi:** 20 per generatore; risposte `default_rng(36_471_000 + 100·indice del generatore + replica)`.
Ogni replica esegue tutto l'insieme di candidati (D0, D1, D2, D3, D6) con le 20 partenze del confronto L1.

**Conteggi**, ciascuno con l'intervallo di Clopper–Pearson al 95 %:
- **flusso rilevato:** D3 favorito su D1 con tutte e tre le penalità, con il segno di β̂_ℓ;
- **attività rilevata:** D1 favorito su D0 con tutte e tre le penalità e β̂_a < 0;
- repliche con tutti gli ottimi confermati;
- per il pavimento: guadagno di log-verosimiglianza D6 − D1 e σ̂_a (media e deviazione standard), anche sotto i
  generatori senza pavimento.

**Soglie operative:** al massimo 3 rilevazioni false del flusso su 20 sotto G_none, G_a e G_floor. La potenza (G_l,
G_l_small) e il guadagno del pavimento si riportano senza soglia di sblocco.

**Codice e calendario:** `scripts/bq_d_synth.py`, circa 1 minuto per replica, cioè 100 repliche in circa 1,7 ore su un
processo. Si corre in una notte BQ libera (non la notte 1→2 dicembre, riservata a SFT).

**Prova breve del 1° dicembre** (una replica, solo collaudo): con G_l (β_ℓ = −5) il flusso non è rilevato (Δ BIC da
+1,1 a +3,5, β̂_ℓ = −4,0); con G_floor σ̂_a = 11,9 ma il guadagno D6 − D1 è solo 0,95. È un'anticipazione che la
potenza per il flusso e per il pavimento sarà bassa sul solo disegno HMI: le 20 repliche la quantificheranno.

**Forme saturanti (fase 2):** prove proprie solo se la fase 1 apre la fase 2.

## 6. Codice (stato al 1° dicembre)

- **Fatto** (`scripts/bq_d_l1.py`, selftest 5/5):
  - candidati D0–D3 con colonne in più (a·sin λ; ℓ·sin λ, con ℓ centrato alla mediana esatta);
  - D6 con il pavimento di dispersione, tramite il moltiplicatore di precisione per record del sistema esistente
    (verificato contro la covarianza densa entro 6·10⁻¹⁴; σ_a → 0 riproduce D1);
  - 20 partenze, conferma degli ottimi e segnalazioni al bordo come in BQ-HMI;
  - confronti del §4 e controllo delle code per terzili;
  - risposta osservata rifiutata senza la ricevuta BQ-D e l'autorizzazione della riga del manifest.
- **Fatto:** esecutore delle prove sintetiche `scripts/bq_d_synth.py` (prova breve su una replica per generatore:
  circa 1 minuto per replica) e generatore del manifest `scripts/bq_d_manifest.py`. Manifest preparatorio in
  `reviews/BQ_D_OBSERVED_MANIFEST_20261201_PREP/`, da rigenerare dopo la revisione di Codex.
- **Da fare per la seconda tappa (L2 per D2 e D3):** colonne in più in `bq_full_posterior.py`. È rinviato dopo la fase
  1 L1; non serve al primo risultato.

## 6bis. Congelamento (passi, nessuno ancora eseguito)

1. Revisione di Codex della bozza (rev. 1 con §4 a due fasi e §5) e del codice.
2. Prove sintetiche del §5 in una notte BQ libera (non la 1→2 dicembre, di SFT), oppure dopo il congelamento come
   verifica successiva, come in BQ-HMI; da decidere.
3. Manifest rigenerato con il codice finale; ricevuta `docs/PROTOCOL_BQ_D_HMI_FREEZE.json` (campi sha256,
   manifest_sha256, inputs_sha256, code_sha256, freeze_commit, not_blind) con il **via esplicito dell'utente**.
4. Dopo la ricevuta: `scripts/bq_d_l1.py --response observed --observed-manifest <META.json>` (circa 1 minuto).

## 7. Punti aperti per l'utente e Codex

0. ~~Generatori, ampiezze e conteggi del §5~~: scritti il 1° dicembre, da rivedere con Codex.
5. Le prove sintetiche del §5 sono un prerequisito del fit osservato o una verifica successiva (come P1 per BQ-HMI)?

1. G1 o G2 come domanda principale sull'attività globale (proposta: G1).
2. Intervalli delle griglie per A_q e Φ_q (proposta: A_q da 0,3 a 10 in unità di A normalizzata; Φ_q da 10²¹ a
   10²⁴ Mx).
3. ~~Se D4–D5 entrano già nella prima tappa~~ — deciso (utente, 30 novembre sera): solo in fase 2, se la dipendenza è
   rilevata; D4 non si esegue.
4. **Se BQ-D non rileva nulla:** la conclusione è «quenching non rilevabile con i soli dati HMI, né con l'attività
   emisferica né con il flusso delle regioni». In letteratura il quenching emerge soprattutto dal confronto fra cicli
   di forza diversa, che con due cicli non è possibile: è la motivazione per la decisione separata su BQ-M, insieme
   allo studio di potenza.
