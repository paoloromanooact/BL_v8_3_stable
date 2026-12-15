# Equazione (8), protocollo E1 — confronto dell'efficienza per regione: nostra eᵢ contro ARISE e Yeates 2020

Protocollo congelato il 15/12/2026 con il via di Gianluca («via»), dopo sei giri di revisione con Codex
(MODIFICO ×5, ACCETTO; `reviews/REVISIONE_MUTUA_EQ8_20261215/`). Testo e codice di Claude. Richiesta di Gianluca (15/12): «scrivila e
revisionati con codex». Segue il pilota P0 (`docs/PROTOCOL_EQ8_ARISE_MATCH_P0.md`, ricevuta
`results/EQ8_HMI/ARISE_P0/FREEZE_P0.json`, esito fattibile, riconteggio di Codex: CONFERMO) e il § 6 dei protocolli C e C1.

## 0. Domanda, ruolo e cecità

- **Domanda.** La nostra efficienza per regione eᵢ, la risposta dell'eq. (8) in R1, concorda con quella ricavata da due
  procedure indipendenti di identificazione e misura sugli stessi dati HMI (ARISE v4.0 e Yeates 2020)? La discordanza
  dipende dal tasso Ṫ o dall'ampiezza T? Una discordanza che dipende da Ṫ potrebbe creare o nascondere un effetto
  della seconda formula.
- **Che cosa non è.** Non è un test dell'eq. (8) e non emette verdetti sulla dinamica. Le tre procedure usano gli stessi
  dati HMI: la concordanza verifica identificazione, maschere e bipolo, non l'indipendenza strumentale. D_f (trasporto)
  resta fuori.
- **Cecità.** Le nostre eᵢ sono note. I valori ARISE di Dᵢ, Dᵢᴮ e dei flussi, e le colonne 6–11 di Yeates, non sono mai
  stati analizzati: P0 ha letto solo CR, etichette e baricentri (ARISE) e le colonne 1–5 (Yeates); il 15/12 è stata
  vista solo la prima riga di dati ARISE (CR 1909, era MDI, fuori perimetro). Questo protocollo si congela prima di
  aprirli.

## 1. Campioni

- **E1-A (ARISE, primario).** Le regioni del campione R1 (`ROWS_R1_sqrt_masked.csv`) la cui HARP forma una coppia 1:1
  **netta** in P0 a θ_max = 4° (`MATCH_TABLE_HARP.csv`, classe `net`): 1055. Sensibilità descrittive, solo ρ di ARISE
  mappa con il suo intervallo bootstrap: coppie nette a 3° e 6° (stesso abbinatore congelato di P0, ricalcolato in
  memoria) e tutte le coppie nette del catalogo primario con `valid_bl` (eᵢ ricalcolata con la formula di
  `read_response`).
- **E1-Y (Yeates).** Regioni R1 con `cycle == 24` la cui HARPNUM compare in Yeates 2020 (presenza della chiave, non dei
  valori): 733. I valori mancanti o non finiti si contano per confronto. Le 6 regioni
  R1 del ciclo 25 presenti in Yeates si contano e non si analizzano.
- **Unità di analisi.** La regione con il suo record primario, lo stesso della nostra eᵢ.

## 2. Efficienze da confrontare

Tutte in Mm, positive per una regione normale (Hale e Joy):

- **Nostra:** eᵢ = dᵢ cos λᵢ sin γᵢ Hᵢ (`response_e_mm`; `read_response` include già il fattore emisferico in γ),
  con dᵢ calcolato con R_rif = RSUN_REF = 696 Mm.
- **ARISE, mappa e bipolo:** e^A = σ_c · 8π R_A² R_rif · D / (3Φ_A), con D = `Di (G)` (mappa) o `Di_bmr(G)` (bipolo),
  Φ_A = Flux(pos) + |Flux(neg)| (unsigned totale, Φ = 2Φ̄ dopo il bilanciamento) e R_A = 695,5 Mm, il raggio con cui
  ARISE calcola i flussi (`ARparameters.py:11`). Deriva da Dᵢᴮ = (3/4π)(Φ̄/R_A²) Δλ cos λ ed eᵢ = R_rif Δλ cos λ;
  l'equivalenza fra mappa e bipolo vale al primo ordine per un bipolo compatto.
- **Yeates, mappa e bipolo:** e^Y = σ_c · 8π R_Y² R_rif · D / (3Φ_Y), D = `Dipole` (col. 8) o `Bip-Dipole` (col. 11),
  Φ_Y = `Unsgnd flux` (col. 6, linea di vista), R_Y = 696 Mm (raggio non documentato nel file: la scala è solo
  descrittiva, i ranghi non ne dipendono).
- **σ_c** = +1 per il ciclo 24 e −1 per il 25, dal `cycle` della nostra regione in R1 (verificato il 15/12: è il segno di
  −`expected_leading_sign` al Nord nel catalogo). La convenzione di ciclo è condivisa con la nostra eᵢ e non è
  verificata da E1.
- Il fattore MDI/HMI (1,36) non entra: tutto il perimetro è HMI.

## 3. Controllo del segno

1. **Selftest sintetico, prima della corsa.** Bipoli gaussiani su una griglia in latitudine e longitudine di Carrington:
   Nord e Sud, cicli 24 e 25, regioni normali, con polarità invertite (anti-Hale) e con tilt invertito (anti-Joy). Per
   ciascun caso, D mappa (3/4π)∬B sin λ cos λ dλ dφ, D bipolo e la nostra eᵢ geometrica devono dare lo stesso segno di
   σ_c·D ed eᵢ, e il rapporto e^A/eᵢ deve stare entro il 5% per un bipolo compatto (separazione 6°, σ = 0,5°), dopo il
   bilanciamento moltiplicativo dei flussi come in ARISE e Yeates. Prova del 15/12: senza bilanciamento il monopolo
   residuo della griglia domina il dipolo; con polarità sovrapposte (σ = 1–2° a 4°) il rapporto mappa/bipolo sale a
   1,06–1,5, perché la sovrapposizione cancella flusso unsigned. È un effetto atteso sulla scala, non sui segni.
2. **Sui dati, per ciclo × emisfero** (quattro celle per ARISE; due per Yeates, solo ciclo 24), separatamente per
   ciascuno dei quattro confronti, ciascuna cella con il proprio bootstrap: frazione di segno concorde, con intervallo
   al 95% dal bootstrap a blocchi del § 4. **Zeri:** una regione con eᵢ = 0 o D = 0 esce dal controllo del segno e si
   conta.
   - Controllo **superato** se in tutte le celle il limite inferiore è > 0,5.
   - **Fallito** («convenzione da verificare») se in almeno una cella il limite superiore è < 0,5: le statistiche di
     quel confronto non si interpretano. Il fallimento di un confronto secondario non blocca gli altri; quello di
     ARISE mappa (primario) toglie a E1 la lettura primaria.
   - Altrimenti **inconclusivo**: le statistiche si riportano con questa qualifica. Una cella prevista assente o con
     meno di 30 regioni rende il controllo inconclusivo; un bootstrap senza repliche valide dà «non valutabile».

## 4. Statistiche

**Bootstrap a blocchi mobili per CR.** Griglia delle CR dalla minima alla massima del campione di ciascun confronto (la
CR di riferimento è la minima del campione), CR vuote comprese.
Blocchi di 12 CR consecutive con origine uniforme fra tutte le posizioni ammissibili (prima CR … ultima − 11); si
concatenano ⌈n_CR/12⌉ blocchi e la replica comprende tutte le regioni delle CR estratte (CR ripetute = regioni
ripetute). Replica degenere (meno di 30 regioni, o una statistica non definita, per esempio ranghi costanti in un
gruppo): scartata e contata separatamente per ciascuna statistica (ogni statistica ha il proprio bootstrap); se le degeneri superano l'1% lo si riporta. 2000 repliche, percentili 2,5 e 97,5.
Ranghi medi per i pari merito.

Per ciascun confronto (A mappa primario; A bipolo, Y mappa, Y bipolo secondari) contro la nostra eᵢ:

1. **Concordanza di rango.** ρ di Spearman con intervallo dal bootstrap.
2. **Segno.** Frazione con segno concorde (complessiva e per cella del § 3).
3. **Scala (descrittiva).** Pendenza di Theil–Sen di e su eᵢ e rapporto delle mediane di |e|; nessuna soglia.
4. **Test primario di dipendenza (solo A mappa).** Scarto di rango **con segno** uᵢ = r(e^A)ᵢ − r(eᵢ)ᵢ, con ranghi normalizzati in
   (0, 1]. Regressione lineare di u su |R7| e T0 standardizzati, con effetti fissi per ciclo × emisfero. Test congiunto
   delle due pendenze con statistica di Wald W = bᵀ V⁻¹ b, V dalla covarianza bootstrap delle pendenze; p dalla
   distribuzione bootstrap di W ricentrata sulle stime (bᵢ* − b). Associazione «rilevata» se p < 0,05. Ciascuna
   pendenza si riporta con intervallo al 97,5% (Bonferroni sulle due). Il test rileva spostamenti sistematici di rango;
   una discordanza che cresce in modo simmetrico (più dispersione, senza spostamento) può sfuggire: la si riporta come
   descrittivo con la stessa regressione su |u|. Se la covarianza bootstrap delle pendenze è singolare (numero di
   condizione > 10¹²) o non finita, l'esito è «non valutabile».
5. **Descrittivi (senza regola).** ρ entro i terzili di R7 con segno e di T0; pendenze per A bipolo e per Yeates;
   per le sensibilità del § 1 solo ρ di ARISE mappa con intervallo.
6. **Copertura (sensibilità di A).** Terzili di T0 sul perimetro R1 di P0, come in P0; peso = 1/copertura del terzile
   (0,634; 0,545; 0,528 a 4°, da `MATCH_SUMMARY.json`). ρ pesato = correlazione di Pearson pesata dei ranghi medi pesati.
   Il peso riequilibra solo la copertura marginale in T0.

## 5. Lettura fissata prima

- **Concordanza** (A mappa, limite inferiore dell'IC 95% di ρ): «buona» se ≥ 0,6; «moderata» se ≥ 0,3; altrimenti
  «concordanza moderata non dimostrata» (un IC ampio può bastare a questo esito). Gli altri confronti si riportano con la
  stessa scala, come secondari.
- **Dipendenza:** dal test primario del § 4.4, «discordanza associata a |Ṫ| o T rilevata», «non rilevata» o «non
  valutabile». Un'associazione
  indica una discordanza fra procedure di misura che varia con i predittori dell'eq. (8), con origine da accertare; non
  dice quale procedura sia corretta e non dice nulla sulla dinamica.
- Nessuna conclusione su dT/dt e su τ viene da E1.

## 6. Semi, codice, prodotti

- Semi: intervallo `37_500_000–37_509_999` (verificato libero il 15/12, da registrare al congelamento):
  default_rng(37_500_000 + 100·k): k = 0–3 ρ dei quattro confronti; 20–23 pendenze; 30 ρ pesato; 40 + 4·c + j segno
  (confronto c, cella j in ordine alfabetico fra quelle previste); 60–63 regressione descrittiva su |u|; 73 e 76
  sensibilità a 3° e 6°; 80 coppie nette del catalogo.
- Script: `scripts/eq8_arise_efficiency_e1.py` (selftest sintetico del § 3.1 e del bootstrap; lettore ARISE esteso alle
  colonne K, L, N, P; Yeates colonne 6, 8, 11), che legge le coppie dal prodotto congelato di P0 e verifica gli hash
  della sua ricevuta di corsa.
- Prodotti in `results/EQ8_HMI/ARISE_E1/`: `E1_PAIRS.csv` (una riga per regione con le efficienze), `E1_SUMMARY.json`,
  ricevuta di corsa con gli hash. Una sola corsa, come in P0.

## 7. Tolto rispetto alla prima bozza

La parte B (fit dell'eq. 8 con la risposta ARISE sul sottoinsieme) è tolta su indicazione di Codex: sottoinsieme e
risposta riscalata cambiano il disegno su cui si stimerebbe τ. Un eventuale test con risposta alternativa richiede un
protocollo proprio, con potenza.

## 8. Ordine

1. Revisione di Codex di questo testo; poi script e selftest; revisione del codice. Prova a secco (`dry-run`, 15/12) con valori **finti**
   (flussi e dipoli casuali; da ARISE solo le colonne A, B, G, H tramite il lettore di P0, da Yeates solo HARPNUM): corsa
   completa in una cartella temporanea rimossa, stampate solo le dimensioni (1939, 439 e 7 righe), circa 7 minuti.
2. Via di Gianluca, congelamento con ricevuta, corsa (pochi minuti), riconteggio di Codex.
