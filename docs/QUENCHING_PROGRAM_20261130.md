# Programma per determinare il quenching del tilt (30 novembre 2026, sera)

**Stato (30 novembre, tardi): BQ-M rinviato, la fase resta solo HMI (decisione dell'utente). Questo programma vale per quando BQ-M verrà ripreso.**

Claude, su richiesta dell'utente; da rivedere con Codex. Non è un protocollo: ogni passo con fit sui dati avrà un
protocollo proprio, congelato prima. Ordine deciso dall'utente: BQ-M prima di BQ-D; SFT solo di notte.

## Le tre domande

| Domanda | Cosa si misura | Dati necessari | Stato |
|---|---|---|---|
| **QA, attività dentro il ciclo** | la pendenza di Joy cala quando l'attività emisferica è alta? | contrasto di attività; meglio su più cicli | HMI: non rilevato (β = −2,44 [−5,88; +1,06]) |
| **QB, forza del ciclo** | la pendenza di Joy media di un ciclo cala nei cicli più forti? (alla Jiao et al. 2021) | almeno 4–5 cicli di forza diversa | non fattibile con HMI (2 cicli); richiede BQ-M |
| **QC, quenching locale** | il tilt dipende dal flusso della singola regione? | contrasto di flusso, già ampio in HMI | BQ-D fase 1, dopo BQ-M (1)–(2) |

In ogni domanda il quenching va separato da:
- la variazione temporale della legge di Joy (termine v);
- le differenze e le derive fra strumenti;
- le differenze di selezione fra cataloghi (soglie di flusso);
- il quenching di latitudine (T4).

## I dati (da verificare nella tabella di comparabilità, passo 1)

- **HMI** (P1, 2010–2026, cicli 24–25): magnetogrammi, tilt dai baricentri delle polarità.
- **MDI** (1996–2010, ciclo 23): magnetogrammi; piloti e confronti con HMI già fatti.
- **MWO** (1974–2012, cicli 20–24): stime precedenti −4,93 [−10,21; +0,34] (R4); la scala di MWO può derivare.
- **DPD** (luce bianca, lunga copertura): ponte per le differenze relative e omogeneità dell'attività.

Sovrapposizioni: HMI–MWO 2010–2012, MDI–MWO 1996–2010, MDI–HMI 2010–2011.

## I passi, con i punti di decisione

| Passo | Cosa si fa | Prodotto | Decisione alla fine |
|---|---|---|---|
| **0. Sensibilità HMI** (notte 30/11) | Studio di potenza L1 sul disegno HMI, β = 0 / −1 / −2,5 / −5 | curva di potenza | quanto vale il «non rilevato» di HMI |
| **1. Comparabilità** (1/12) | Inventario: definizione del tilt (baricentri da magnetogramma o posizioni in luce bianca), soglie e selezioni, periodi, numero di regioni, scala comune dell'attività (SILSO emisferico per tutti) | `docs/BQ_M_COMPARABILITY_20261201.md` | quali cataloghi misurano «la stessa quantità fisica», eventualmente dopo un'armonizzazione |
| **2. Confronto fra strumenti** (2–4/12) | Regioni appaiate negli anni di sovrapposizione; per ogni strumento tilt_strumento = a + b·tilt_vero + errore; stima di scala b, offset a e dispersione; misure della stessa regione correlate; ponte DPD per seguire la deriva relativa di MWO nel tempo | tabella dei parametri per strumento, con riconteggio | la deriva di MWO è identificabile? Se no, MWO entra solo dove il ponte la vincola |
| **3. Sintetici sul disegno combinato** (notti) | Dati simulati con la copertura reale dei cataloghi e quattro generatori: solo quenching; solo deriva strumentale; solo Joy variabile; nessun effetto. Fit con il modello congiunto | frequenze di confusione e potenza per QA e QB | il disegno distingue il quenching da deriva e da Joy variabile? Con quale potenza? |
| **4. Protocollo BQ-M e congelamento** | Verosimiglianza congiunta: tilt = (k_(c,h) + β·a + γ·S_c)·sin λ + termini per strumento + stati AR(1) + famiglie + residuo con dispersione propria dello strumento (eventuale pavimento D6). S_c = forza del ciclo per QB. Prior, diagnostica, P2 e regole di lettura come BQ-HMI | protocollo congelato | via dell'utente |
| **5. Fit sui dati** | L1 (BIC, sensibilità della penalità), poi L2 bayesiano con P2. Sensibilità: senza MWO; senza ciascuno strumento; con v (Joy variabile) | β (QA), γ (QB) con intervalli; stato P2 | quenching rilevato, non rilevato, o limite di sensibilità |
| **6. BQ-D su HMI** (in parallelo dopo il passo 2) | Fase 1: flusso a parità di attività (D3 contro D1); D6 | il tilt dipende dal flusso? | fase 2 solo se rilevato |
| **7. Resoconto e bilancio P** | Lettura combinata di QA, QB, QC; l'esito, o il limite, entra nel bilancio del campo polare con e senza quenching | rapporto | — |

## Esiti possibili

- **Quenching rilevato** (QA e/o QB): stima della sua ampiezza, con forma e dipendenze da BQ-D.
- **Non rilevato ma con potenza adeguata:** un limite superiore all'ampiezza, condizionato al modello.
- **Disegno non abbastanza potente o strumenti non separabili:** «non determinabile con i dati disponibili», con i
  numeri della potenza e i dati che servirebbero.

## Tempi indicativi

| Periodo | Passi |
|---|---|
| Settimana 1 (1–5/12) | passi 1–2, inizio del passo 3 |
| Settimana 2 | passi 3–4, BQ-D fase 1 |
| Settimana 3 | passo 5 e resoconto |
