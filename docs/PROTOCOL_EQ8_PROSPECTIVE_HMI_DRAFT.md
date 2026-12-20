# Eq. (8) — test prospettico su HMI (bozza rev. 2, 20/12/2026, NON congelata)

Programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md`, § 18 (approvato da Gianluca il 17/12) e §§ 19–20. È l'unico test di
nuovo cieco su HMI. Scopo: confrontare le due forme dell'eq. (8) e τ su regioni che nessuno ha ancora elaborato.
Risponde alla nota, § 3, eq. (8) forme 1 e 2, e al § 7.1, test 1.

## REV. 2 (20/12) — MODIFICO di Codex sulla rev. 1 (`reviews/REVISIONE_MUTUA_EQ8_20261220/RISPOSTA_PROSPETTICO_R1.txt`)

Questa sezione prevale sul testo della rev. 1 che segue.

1. **Statistica primaria.** Rapporto fra densità predittive **integrate**, con prior propri congelati e lo **stesso prior
   sull'ampiezza** nelle due forme.
   - Lo storico ammesso addestra le distribuzioni predittive; il punteggio usa solo le risposte nuove.
   - Si congelano anche covarianza, composizione e previsione delle intercette del ciclo 26.
   - M0 resta come riferimento.
   - Specificità: si verifica contro ritardo (M3), memoria (M5) e asimmetria crescita–declino (M4).
   - La griglia δ/τ di B1 ed E-b serve solo per potenza e sensibilità, non per il verdetto. Così il verdetto non dipende dal
     calo d'ampiezza imposto al 10%.
2. **Livello.** R1 primario, C2 secondario.
   - Si conserva lo stimando pesato per flusso.
   - Dipendenza modellata per CR, emisfero e famiglia.
   - Si riporta quanta leva aggiunge Ṫ² a pari T.
3. **Cecità.** Le CR 2310–2318 sono **escluse dal primario**: P1 contiene già 291 record primari misurati nelle CR
   2310–2316, e la fine delle righe R1/C2 alla 2309 non certifica la cecità.
   - Il periodo nuovo parte dalla prima CR completa del 2027 successiva al congelamento.
   - Prima si verificano cataloghi e ricomparse, cioè le regioni già viste che ricompaiono.
4. **Calendario e α.** Otto verifiche annuali cumulative, fino al 31/12/2034.
   - Spesa tardiva A_k = α₁ (k/8)² per O1, entro un α familiare del 5% (proposto).
   - Le quote per gli altri verdetti si fissano prima; il primo attraversamento si calibra sull'intera sequenza.
   - Le verifiche semestrali sono solo descrittive.
   - **Approvati da Gianluca il 20/12 sera** («io sì approvo»): calendario a otto verifiche annuali fino al 31/12/2034, α
     familiare del 5%, R1 primario. Le quote di α per gli altri verdetti restano da fissare nel protocollo prima del congelamento.
     Lettura proposta: dati nuovi fino al 31/12/2034, verifiche annuali da inizio 2028 all'ottava a inizio 2035, **da
     confermare con Gianluca**.
5. **Esecuzione.** Timer annuale con riconteggio indipendente di Codex prima di ogni verdetto, come nelle catene.
6. **Predittori.** Campione, maschere, famiglie, versioni delle mappe e disponibilità effettiva dei predittori sono fissati
   prima.
   - Con la SG a 7 CR, l'interpolazione R1 può richiedere la mappa n + 4.
   - Ogni previsione si registra, con la sua impronta, prima di aprire ε.
7. **Studio di orizzonte** (prima del congelamento osservativo). Applica il § 16(i) e il § 16(ii).
   - § 16(i): residui di M1 dello storico ammesso; generatore verificato su diagnostiche escluse dalla taratura.
   - Copertura: declino, minimo e ripresa, con scenari di selezione e di errore su T.
   - § 16(ii): repliche indipendenti, che ripetono stima del rumore e verifiche annuali.
   - «Non calibrato» resta distinto da «potenza insufficiente».
   - Se a otto anni il limite inferiore di Wilson al 95% della potenza a δ = 20% resta sotto l'80%, il test si congela come
     **monitoraggio descrittivo**, senza verdetto.
   - O2 richiede test invertiti calibrati; τ resta subordinato a O3 (B1).
8. **Lezione di B1: testo e codice coincidono.** Si aggiungono prove con esito atteso, incluso un caso in cui i quantili dei
   nodi estremi e gli estremi fra tutti i quantili danno involucri diversi. Si verificano anche parità, bordi e
   comportamento fuori involucro.

**Ordine:**
1. codice dello studio di orizzonte e prova breve;
2. corsa notturna;
3. decisione sul congelamento osservativo, con Gianluca.

Gianluca, 20/12 sera: «procedi domani con lo studio di orizzonte» (21/12).

---

Testo della rev. 1 (superato dove la REV. 2 dispone diversamente):

## 1. Perché serve un disegno diverso da «coefficienti stimati sui dati attuali»

- Sui dati HMI attuali, fino alla CR 2309, il massimo di M2 ha b = aτ² = 0 sia in R1 sia in C2 (passo A, § 20).
- Un M2 congelato con i coefficienti stimati darebbe quindi le **stesse previsioni** di M1, e il test non distinguerebbe
  le forme.
- Proposta: un confronto prospettico fra **ipotesi con parametri fissati prima**, misurato con la verosimiglianza
  predittiva sui soli dati nuovi.
  - Le ampiezze sono fissate dalla griglia già usata in B1 ed E-b, non stimate sui dati nuovi.
  - Le alternative a coefficienti stimati restano solo come riferimento descrittivo.

## 2. Periodo e dati nuovi

- **Dati già usati:** CR 2106–2309 (R1: 1938 regioni; C2: 255 celle).
- **Dati nuovi:** dalla CR 2310 in poi. Le CR 2310–2318 (15/04–16/12/2026) sono già su JSOC ma **le loro risposte non
  sono mai state calcolate**. Si possono includere se il congelamento precede ogni elaborazione degli SHARP con
  T_REC ≥ CR 2310.
  - Da dichiarare: alle CR 2310–2318 sono stati guardati solo T e gli indici di attività, non ε.
- **Disponibilità dei predittori.**
  - T e Ṫ richiedono la SG centrata su 7 CR: una regione della CR n si valuta solo quando esistono le mappe fino a n + 3.
  - Fissare la versione delle mappe, cioè le Mr HMI NON riempite già adottate.
  - Una regione si registra soltanto dopo la data di produzione di tutte le mappe che le servono.
- **Pipeline congelata:** stessa selezione (`valid_bl`, almeno 20 pixel per polarità), stesso Hᵢ, stesse famiglie,
  stessa risposta, stesso codice; impronte nella ricevuta.

## 3. Ipotesi a confronto (parametri fissati prima)

| Ipotesi | Denominatore | Parametri |
|---|---|---|
| H0 | 1 (efficienza costante) | livello e varianza stimati su CR 2106–2309 |
| H1 | 1 + a T² | a tale che il calo a T mediano sia del 10% (5% e 20% in sensibilità) |
| H2(δ, τ) | 1 + a (T² + τ² Ṫ²) | a come in H1; τ dalla griglia B1 (0,25, 0,5, 1, 2, 3, 5 anni) |
| H2(δ) | idem, con δ fissato (5, 10, 20, 30%) | equivalenza fra δ e τ come in E-b e B1 |

- **Rumore.** Si fissa da M1 sui dati attuali: dispersione, AR(1) per CR, famiglie, eteroschedasticità. Correzione (i) del
  § 16: il generatore va verificato su statistiche diverse da quelle usate per tararlo.
- **Statistica.** Somma dei log-rapporti predittivi sui dati nuovi, calcolata a blocchi di 12 CR:
  - log LR₂₁(δ) per la forma 2 contro la forma 1;
  - log LR₁₀ per la forma 1 contro l'efficienza costante.
- **Soglie.** Simulate, con repliche distinte per calibrazione e verifica. Ogni replica rigenera il periodo nuovo con il
  numero di regioni atteso e ripete l'intera procedura. Correzione (ii) del § 16.

## 4. Prima del congelamento: studio di orizzonte (potenza in funzione degli anni di dati nuovi)

- **Dati simulati.** Regioni nuove simulate secondo il declino del ciclo 25. Il numero per CR va da un profilo fissato
  prima, cioè il ciclo 24 traslato al massimo del ciclo 25, non dai dati nuovi.
- **Calcolo.** Potenza a δ = 10, 20, 30% e falsi favori sotto H1 e H0, a orizzonti di 1, 2, 3, 5 e 8 anni.
- **Esito ammesso: «non decidibile entro l'orizzonte».** Se anche a 8 anni la potenza al 20% resta sotto l'80% (Wilson
  inferiore), il test si congela come **monitoraggio descrittivo**, senza verdetto.
  - Indicazione: sui 16 anni attuali la potenza era 43–56% al 20%; nel declino le regioni sono meno.
- **Fermata.** Verifiche annuali (sequenziali), con soglie corrette per i controlli ripetuti tramite una funzione di spesa
  dell'α fissata prima. La verifica semestrale è solo descrittiva.

## 5. Esiti possibili

1. Forma 2 favorita contro la forma 1 per qualche δ (O1 prospettico).
2. δ ≥ m escluso (O2 prospettico).
3. Non decidibile all'orizzonte raggiunto.
4. Non calibrato: il generatore non riproduce i residui nuovi.

τ si riporta solo con il criterio O3 di B1. Nessuna lettura di assenza dell'effetto.

## 6. Domande aperte (per Codex e Gianluca)

1. Livello primario: R1, con circa 100–150 regioni nuove all'anno nel declino, oppure C2, con circa 26 celle all'anno?
   Proposta: R1 primario, con dipendenza per famiglie e CR; C2 secondario.
2. Includere le CR 2310–2318: sì, se il congelamento precede l'elaborazione. Va bene?
3. Rapporti di verosimiglianza a ipotesi fissate, oppure fattore di Bayes con prior congelati come in A, aggiornato solo
   sui dati nuovi?
4. Orizzonte massimo, per esempio fine del ciclo 25 (circa 2031), e funzione di spesa dell'α.
5. Chi esegue gli aggiornamenti annuali: un timer automatico con riconteggio di Codex, come le catene.
