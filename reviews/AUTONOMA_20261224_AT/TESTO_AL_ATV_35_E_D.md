# Bozza di testo — esiti di A-L (P6) e A-T-V (P5b): §§ 35.2 e 35.4 del programma generale, righe della tabella D

Claude, 27/12/2026. Da rivedere con Codex prima di inserirla in `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 35.2 sostituisce il punto
«Da scrivere dopo A-T…»; nuovo § 35.4 dopo il § 35.3) e in `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md` (§ 3 della nota, due righe dopo
quella di A-T; § 7, una riga dopo quella di C lungo). Numeri dai riconteggi indipendenti di Claude (`RICONTEGGIO_AL_CLAUDE.json`,
`RICONTEGGIO_ATV_CLAUDE.json`, 0 differenze) e di Codex (CONFERMO per entrambi).

## Testo per il § 35.2 (sostituisce il punto «Da scrivere dopo A-T…»)

- **Protocollo** `docs/PROTOCOL_EQ8_AL.md`, congelato il 24/12 alle 20:05 (rev. 4.1; Codex MODIFICO ×3, ACCETTO al giro 4 sul
  protocollo, ACCETTO al giro 3 sul codice); codice `scripts/eq8_al_bayes.py`; semi 45_600_000–45_899_999. Resa polare della prima forma
  dell'eq. (23) (test 5, § 7.5 della nota), 127 celle del primario di C lungo (cicli 14–24, N e S, 1907–2016), Δ = 1 anno; T e Ṫ dalle
  aree (eq. 5, 15–16), senza SSN. Rumore primario: errori d'osservazione di G2 propagati alle rese più una componente solare con prior
  proprio; prior proprio comune su α; calibrazione sotto G1 (residui) e G2 (traiettoria polare con la verità iniettata nella sorgente).
  Post hoc (la resa era già stata aperta in C lungo).
- **Corsa:** primo tentativo fermato il 25/12 alle 06:38:53 (codice 1, prima di ogni calcolo e senza aprire la risposta: il gancio
  d'audit congelato rifiutava il percorso del lock di S5); rilancio dopo ACCETTO di Codex con il lanciatore
  `scripts/eq8_al_launch.py` (nota `docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md`; protocollo e codice invariati), 06:43:26–22:24:34, codice 0;
  247 000 analisi. Il controllo numerico ha cambiato classificazioni in alcune repliche → procedura fine (81 nodi di σ_s, Brent) su
  tutte le statistiche e sull'osservato; calibrazione scritta prima dell'osservato (impronta `38fcaa7a…`). **Riconteggi
  indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_al_claude.py`) 0 differenze; Codex **CONFERMO** (impronte,
  ordine calibrazione → osservato, soglie, conteggi, realizzazione G2 per ruolo, O2, O3, letture, Brier).
- **Realizzazione in G2** (contrasto rispetto a M0, per ruolo): 31 verità su 59 non realizzate nel ruolo dinamico, fra cui **M2 a
  δ = 20 % e 30 % (c = 0,10)** e tutte le frontiere di O2 a δ = 10–30 %: i criteri che ne dipendono restano chiusi sotto G2 (§ 5 del
  protocollo).
- **Esito sulla resa polare secolare** (condizionato ai prior e al modello di rumore; post hoc, nessun esito confermativo):
  - **Fattori di Bayes:** log₁₀ BF₂₁ = +1,27 → **«favore apparente a M2, non calibrato»**: log₁₀ BF₂₁ > 1 accade anche sotto le
    nulle in 613–818 repliche su 1000 con G1 e 941–980 con G2 (M0 e M1 con c = 0,05–0,45; mediana sotto M0 1,35 e 2,66), e in 1000/1000
    nella secondaria con decadimento τ_d = 10 anni; sotto M0 il valore osservato è superato in 529/1000 repliche G1 e 907/1000 G2.
    M2 non migliora il massimo di M1: il vantaggio viene dal modo in cui la verosimiglianza si distribuisce nel volume dei parametri
    integrato, non da un fit migliore. Il valore osservato dipende inoltre dai prior (log₁₀ BF₂₁ da 0,53 a 1,70 con i 18
    prior di c e τ; 0,35 con α ~ N(0,10; 0,10²), 3,78 con α ~ N(0; 1)). log₁₀ BF₁₀ = +0,02 → «evidenza non decisiva; non decidibile per
    potenza» (falsi favori sotto M0 249 e 158 per mille; sotto M1 al 10 % log₁₀ BF₁₀ > 1 in 324 e 258 repliche su 1000).
  - **Rapporti di verosimiglianza:** i massimi profilati di M0, M1 e M2 coincidono (massimo a c = 0): Λ₂₁ = Λ₁₀ = 0; ΔBIC(M1 − M0) =
    ΔBIC(M2 − M1) = +4,84 (descrittivo). Λ₂₁ calibrato (rifiuti erronei ≤ 46/1000 nelle dieci nulle), potenza a δ = 20 % 173/1000 (G1) e
    29/1000 (G2), a δ = 30 % 249 e 33, con gli scenari non realizzati in G2 → **«nessun rifiuto della forma 1; non decidibile per
    potenza»**. Λ₁₀ calibrato (49 e 3 per mille sotto M0), potenza sotto M1 al 10 % 74 e 3 per mille → **«nessun rifiuto di M0; non
    decidibile per potenza»**. O1 non valutato con calibrazione (§ 4 del protocollo).
  - **O2:** Λ_up rifiuta a cascata δ ≥ 0,30 e δ ≥ 0,50, ma nessun δ₀ è calibrato (frontiere non realizzate in G2) → **«nessun margine
    dichiarabile»**; O2 non superato; accesso al fit chiuso.
  - **τ (eq. 2, 4, 17):** O3 non superato (0/1000 repliche con rilevazione e τ identificato in tutti e tre gli scenari, con G1 e con
    G2, per entrambe le vie, bayesiana e per inversione; copertura fra le selezionate non verificabile, denominatore zero). Sull'osservato
    l'insieme d'inversione contiene tutti gli 11 nodi (τ = 0 compreso) e il profilo (a, b) tocca assi o bordi; con i quattro prior di
    A-T l'intervallo 5–95 % è troppo largo con il corto e il lungo e la mediana col corto dista più di 0,15 dex → **«τ non identificato sul
    dato»**: posteriore e prior affiancati, nessuna stima (prior primario 0,1–5 anni: posteriore 5–50–95 % 0,90/3,13/4,78 anni contro
    0,12/0,71/4,11 del prior; P(τ < 1 anno) 0,06 contro 0,59; descrittivo, condizionato a M2).
  - **Affidabilità di P(M | dati)** (descrittiva): P(M | y) osservate 0,05/0,05/0,91 (M0/M1/M2); nella miscela nella forma del modello
    la classe 0,9–1 di P(M2) è affidabile (385 casi, 0,99 previsto, 0,99 vero), ma con i generatori G1 e G2 la stessa classe raccoglie
    2125 e 2889 repliche su 3000 con frequenza vera 0,39 e 0,35 (Brier 0,37 nella forma del modello, 1,11 con G1, 1,27 con G2): sotto
    modelli d'errore diversi da quello assunto P(M2 | y) è molto troppo sicura, e la P(M2 | y) osservata non si legge come probabilità
    calibrata (sotto M0 la P(M2 | y) media è 0,79 con G1 e 0,97 con G2): è una probabilità condizionata ai modelli, ai prior e al
    rumore assunti, non un'affidabilità del 90 % della forma dinamica.
  - **Controlli:** Δ = 2 anni: log₁₀ BF₁₀ +1,28 («favore apparente a M1, non calibrato»), log₁₀ BF₂₁ −0,07 non decisivo, nessun rifiuto di Λ;
    ere separate (facole 73 celle, magnetografi 54): BF non decisivi e Λ senza rifiuti (Λ₁₀ delle facole non calibrato: 67/1000 rifiuti erronei sotto M0 con G2).
- **Lettura per l'eq. (8) e per il test 5 (eq. 23):** sulla resa polare secolare, verifica indiretta dell'efficienza dell'eq. (8), il
  confronto fra le due forme è **non decidibile** (BF₂₁ non calibrato; Λ₂₁ e Λ₁₀ non decidibili per potenza), O2 non ha margini
  dichiarabili e **τ non è identificato sul dato**. Il protocollo (§ 0) indicava in anticipo questo esito possibile. La conclusione sulla
  scelta fra le due forme e sull'identificabilità di τ concorda con la secondaria 3 di C lungo (§ 22.1: ΔSSE sotto soglia, tutta la
  griglia di τ 0–5 anni ammessa).

## Testo per il nuovo § 35.4 (dopo il § 35.3)

### 35.4 A-T-V (P5b; eq. 1, 2, 8; τ: eq. 2, 4, 17) — verosimiglianza calibrata con T da SSN mensile (01b) e dalle aree (09)

- **Protocollo** `docs/PROTOCOL_EQ8_ATV.md`, congelato il 24/12 alle 20:32 (rev. 2; Codex MODIFICO, ACCETTO; codice
  `scripts/eq8_atv_lik.py` MODIFICO, ACCETTO); semi 45_900_000–46_199_999. Stessi dati, livelli, verosimiglianza a rumore fisso e
  generatore E-b di A-T (eccezione dichiarata alla regola (i) del § 16); test Λ₂₁ e Λ₁₀ calibrati, O2 e O3 per inversione, BIC
  descrittivo. Post hoc.
- **Corsa** in catena dopo A-L, 25/12 22:25:32–22:34:14, codice 0, 244 000 analisi; calibrazione scritta prima della risposta
  (impronta `a60a14e2…`). **Riconteggi indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_atv_claude.py`) 0 differenze;
  Codex **CONFERMO** (impronte, ordine calibrazione → osservato, soglie, conteggi, cascata O2 replica per replica, O3, BIC).
- **Esito, per proxy** (verdetti separati; C2 primario, R1 sensibilità; condizionato al rumore fisso e al generatore E-b; post hoc):
  - **SSN mensile (01b), C2:** Λ₂₁ = 0 e Λ₁₀ = 0,06; test calibrati (rifiuti erronei ≤ 50/1000 in tutte le nulle); potenza di Λ₂₁ a
    δ = 20 % 237/1000, a 30 % 388/1000; di Λ₁₀ sotto M1 al 10 % 65/1000 → per entrambi **«nessun rifiuto; non decidibile per potenza»**.
    R1: stessa lettura (potenza di Λ₂₁ 399/1000 a δ = 20 %).
  - **Aree (09), C2:** Λ₂₁ = 0, **non calibrato** (M1 con c = 0,45: 66/1000 rifiuti erronei, soglia 62); Λ₁₀ = 0,12, calibrato, potenza
    88/1000 → «nessun rifiuto; non decidibile per potenza». R1: Λ₂₁ calibrato, nessun rifiuto, non decidibile per potenza (153/1000).
  - **O2 (calo dinamico δ fra i quartili di |Ṫ| a T mediano):** in C2, per entrambi i proxy, Λ_up rifiuta a cascata δ ≥ 0,20, 0,30 e 0,50
    con tutti i δ₀ calibrati → **«δ < 0,20 (95 % calibrato sul reticolo verificato)»**; in R1 «δ < 0,30». **O2 non è superato**: sotto M1 al
    10 % il rifiuto di δ ≥ 0,20 accade in 393/1000 (01b) e 259/1000 (09) repliche in C2 (soglia: limite inferiore di Wilson ≥ 80 %), quindi
    l'accesso al fit resta chiuso. Il limite vale per la verosimiglianza a rumore fisso e sul reticolo di verità verificato (δ e τ come
    parametri iniettati nelle singole regioni R1 prima dell'aggregazione C2; generatore E-b congelato), non come limite fisico
    generale; riguarda il calo a T mediano fra il primo e il terzo quartile di |Ṫ| di ciascun proxy. In 09 R1 il δ₀ = 0,10 non è
    calibrato (65/1000), il che non tocca il limite a 0,30 (la cascata procede dai margini maggiori).
  - **τ (eq. 2, 4, 17):** O3 non superato (0/1000 repliche con rilevazione e τ identificato in tutti i 12 casi; copertura prima della
    selezione 964–993/1000); sull'osservato l'insieme d'inversione contiene tutti gli 11 nodi, τ = 0 compreso, e il profilo (a, b) tocca
    assi o bordi → **«τ non identificato sul dato»** per entrambi i proxy e livelli. Nodi d'inversione non calibrati: τ = 0 in 09 C2
    (come Λ₂₁), τ = 0,25 e 10 anni in 09 R1 (80 e 71 esclusioni erronee su 1000): l'insieme di 09 non si qualifica come calibrato al
    95 % su tutti i nodi.
  - **BIC (descrittivo):** ΔBIC(M1 − M0) e ΔBIC(M2 − M1) fra +4,2 e +5,2 in tutti i casi: M0 preferito, come nei §§ 6.3–6.4 del resoconto
    (stesso segno e stessa preferenza per M0 con la loro definizione, basata sulla SSE del runner; le due definizioni differiscono).
  - **Accanto ad A-T** (§ 35.1): i fattori di Bayes calibrati danno «evidenza non decisiva; non decidibile per potenza»; Λ e BF concordano
    nel non decidere fra le due forme, senza regola congiunta.
- **Lettura per l'eq. (8):** con T da SSN mensile e dalle aree, sull'efficienza HMI il confronto fra le due forme resta **non decidibile
  per potenza** (per le aree in C2 Λ₂₁ non è calibrato) e **τ non è identificato sul dato**; la sola informazione calibrata nuova è il
  limite di O2 (δ < 0,20 in C2, δ < 0,30 in R1), che non apre il fit perché O2 non è superato.

## Righe per la tabella D

### § 3 della nota, dopo la riga di A-T

| Forme 1–2 e τ con T da SSN mensile (01b) e dalle aree (09), verosimiglianza calibrata (A-T-V) | Post hoc, efficienza HMI, C2 primario, R1 sensibilità, rumore fisso e generatore E-b. Λ₂₁ = 0 in tutti i casi. In C2, con SSN (01b), Λ₂₁ dà «nessun rifiuto; non decidibile per potenza» (237/1000 a δ = 20 %); con le aree (09), Λ₂₁ è non calibrato (66/1000 falsi rifiuti sotto M1 con c = 0,45, soglia 62). Λ₁₀ = 0,06 e 0,12 rispettivamente, per entrambi «nessun rifiuto; non decidibile per potenza». O2: «δ < 0,20 (95 % calibrato sul reticolo verificato)» in C2 per entrambi i proxy (δ < 0,30 in R1), O2 non superato (potenza sotto M1 393 e 259 per mille), fit chiuso. O3 non superato (0/1000); τ non identificato sul dato. ΔBIC descrittivi positivi (M0 preferito) | A-T-V, programma § 35.4 | riconteggi di Claude (0 differenze) e di Codex (CONFERMO), 27/12 |
| Forme 1–2 e τ sulla resa polare secolare, confronto bayesiano e di verosimiglianza calibrato (A-L) | Post hoc, 127 celle 1907–2016, T dalle aree. log₁₀ BF₂₁ = +1,27: «favore apparente a M2, non calibrato» (log₁₀ BF₂₁ > 1 sotto le nulle in 613–980 repliche su 1000; P(M2 \| dati) molto troppo sicura con G1 e G2). log₁₀ BF₁₀ = +0,02: non decisivo, non decidibile per potenza. Λ₂₁ = Λ₁₀ = 0 (massimo a c = 0), test calibrati, potenza ≤ 25 %, M2 a δ = 20 % e 30 % non realizzati in G2: «non decidibile per potenza». O2 nessun margine dichiarabile; O3 non superato; τ non identificato sul dato. Condizionato ai prior e al modello di rumore | A-L, programma § 35.2 | riconteggi di Claude (0 differenze) e di Codex (CONFERMO), 27/12 |

### § 7 della nota, dopo la riga «§ 7.5, test 5 su scala secolare (C lungo, 1907–2016)»

| § 7.5, test 5 su scala secolare, forme dell'eq. (8) calibrate (A-L) | Versione bayesiana e di verosimiglianza calibrata della secondaria 3 di C lungo sulla prima forma dell'eq. (23): forme non decidibili (log₁₀ BF₂₁ +1,27 non calibrato; Λ₂₁ e Λ₁₀ non decidibili per potenza), nessun margine O2, τ non identificato sul dato; esito previsto fra quelli possibili dal protocollo | A-L, programma § 35.2 | riconteggi di Claude e di Codex (CONFERMO), 27/12 |
