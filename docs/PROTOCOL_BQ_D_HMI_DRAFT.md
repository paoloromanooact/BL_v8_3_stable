# BQ-D su HMI — da quali termini dipende il tilt medio: BOZZA rev. 0 (non congelata)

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
  k_eff,i = k_(c,h) + β_Φ·ℓ_i, con ℓ_i = log₁₀(Φ_i/10²¹ Mx) − ℓ̄ (centrato sulla mediana del campione, 0,79). Nel
  modello è una colonna in più della matrice: ℓ_i·sin λ_i.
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
| D5 | flusso della regione | saturante k_(c,h)/(1 + (Φ/Φ_q)²) | 1 (Φ_q > 0) |

- D1 è già stimato (BQ-HMI): si ripete solo per avere tutti i candidati sugli stessi record con lo stesso codice.
- Le forme saturanti (§3ter del piano) sono lineari nei k_(c,h) a A_q o Φ_q fissato. In L1 si profila A_q (o Φ_q) su una
  griglia fissata prima (log-uniforme, 41 punti su un intervallo da fissare) e i k per GLS, con lo stesso codice del
  confronto L1.
- Forma esponenziale, legge di potenza, attività locale e latitudine/fase: **non** in questa prima tappa. L'attività
  locale attende i raggruppamenti; la latitudine/fase va tenuta separata dal quenching di latitudine T4.

## 4. Confronti e lettura (stesse regole di BQ-HMI)

1. **Prima tappa, L1** (subito dopo il congelamento, come oggi):
   - massima verosimiglianza di D0–D5 sugli stessi record, 20 partenze, ottimi confermati, segnalazioni al bordo;
   - Δ BIC rispetto a D0 con le tre penalità (N_CR, N_regioni, N_record);
   - lettura: «stesso modello favorito con tutte le penalità», altrimenti «dipende dalla penalità»; nome «sensibilità
     euristica della penalizzazione».
   - Confronti predefiniti: D2 contro D0 (il flusso conta?), D1 contro D2 (attività o flusso?), D3 contro D1 e D2 (i
     due termini insieme), D4 contro D1 e D5 contro D2 (lineare o saturante?).
2. **Seconda tappa, L2 bayesiano** solo per i candidati lineari (D2, D3), con la stessa configurazione del fit
   sull'intero campione e il controllo P2. Le forme saturanti in L2 richiedono codice nuovo: rinviate.
3. **Lettura del controllo predittivo:** se P2 segnala ancora persistenza o code, il risultato porta l'avvertenza di
   inadeguatezza nel primo resoconto, come in BQ-HMI. Nessun candidato viene preferito perché «risolve» P2 senza che
   questo fosse un confronto predefinito.
4. **Esito ammesso:** dati compatibili con più dipendenze, senza graduatoria netta.

## 5. Prove sintetiche prima dei dati (proporzionate)

- **Separabilità a e ℓ** (correlazione nel campione 0,26): sul disegno HMI, 20 repliche con un solo termine vero alla
  volta (solo a, solo ℓ, nessuno); conteggio di quante volte L1 attribuisce l'effetto al termine sbagliato.
- **Lineare contro saturante:** nel limite di valori piccoli le forme coincidono; la differenza viene solo dalle
  regioni con X grande. Prima stima della potenza con 20 repliche per forma vera.
- Corse notturne nella finestra 18:00–09:00; costo stimato circa 40 s per fit L1.

## 6. Codice da scrivere (piccolo)

- `scripts/bq_bic_l1.py`: generalizzare la matrice X a una lista di colonne (a, ℓ, globale) e aggiungere il profilo
  su A_q o Φ_q per le forme saturanti.
- `bq_full_posterior.py`: colonne in più per D2 e D3 in L2.
- Manifest osservato con le righe BQ-D e ricevuta nuova (protocollo distinto da BQ-HMI).

## 7. Punti aperti per l'utente e Codex

1. G1 o G2 come domanda principale sull'attività globale (proposta: G1).
2. Intervalli delle griglie per A_q e Φ_q (proposta: A_q da 0,3 a 10 in unità di A normalizzata; Φ_q da 10²¹ a
   10²⁴ Mx).
3. Se D4–D5 (saturanti) entrano già nella prima tappa L1 o solo dopo le prove sintetiche lineare/saturante.
