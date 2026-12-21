# Equazione (8), C lungo — resa polare su scala secolare, 1907–2016 (BOZZA rev. 2)

**Rev. 2 (21/12):** recepito il MODIFICO di Codex (`reviews/REVISIONE_MUTUA_EQ8_20261217/RISPOSTA_CODEX_C_LUNGO_R1.txt`):
epoche native delle facole, finestre per emisfero, anni facolari mancanti e raccordi, segni e minimi senza SSN, ordine
dei tagli, stesso supporto per area e predittori, generatore fisico con traiettoria polare unica, regola conservativa,
potenza in unità fissate, semi completi, controlli di fase, scala e rapporto.

Bozza di Claude, 21/12/2026. Programma § 22 (Gianluca, 21/12: «sì, ferma il timer e parti con C lungo»). Ordine: revisione
con Codex fino ad ACCETTO, congelamento (via permanente), corsa unica, riconteggio di Codex, riga D.

**Quando arriva la risposta:** il calcolo richiede pochi minuti; l'esito arriva entro uno o due giorni dall'ACCETTO.

## 0. Domanda e stato

- **Punto della nota:** test 5 (§ 7.5, prima forma dell'eq. 23; previsione 5 del § 11). La resa polare per unità di
  sorgente cala quando l'attività cambia in fretta, a parità di ampiezza? Il primario risponde al test 5 sulla resa; il
  confronto delle due forme dell'eq. (8) per ε_BL resta la domanda prioritaria del programma e qui è solo secondario (§ 6.3).
- **Perché su un secolo:** cicli 14–24, il primo e l'ultimo parziali, per emisfero; su HMI e MDI (C, C esteso, test 5
  ricalibrato) i cicli erano uno o due, con esito indeciso o non decidibile per potenza.
- **Cecità parziale, dichiarata:**
  - le serie polari emisferiche sono già state usate nel repository MWO (H1, SINDy);
  - C e C esteso hanno già esaminato la resa nell'era HMI/MDI, che qui ricade negli anni 1996–2016;
  - T dalle aree è già stato usato in H6 aree come predittore dell'efficienza regionale;
  - la resa in funzione di |Ṫ| su queste serie non è mai stata calcolata.
  Prima del congelamento si leggono solo metadati e predittori: celle, T, |Ṫ|, Ā, segni, minimi, epoche, fonti. Della
  serie H1 si leggono solo le colonne polari (`cr`, `year`, `a_N*`, `a_S*`). La corsa calcola soglie, verifiche e potenza
  prima di scrivere le stime osservate.
- **Nessuna SSN.** Le colonne toroidali `b_N`, `b_S` di H1 non si leggono, perché la conversione aree → SSN è stimata
  contro SSN. T e Ṫ vengono dalle aree. Non si usano `SIGNED_CR_FINAL` né date di minimo pubblicate basate su SSN.

## 1. Dati (sola lettura, impronte SHA-256 registrate al congelamento)

- **Facole (1907–1966):** conteggi calibrati per polo `cN_Polar_Fac_Calibrated_North_2.0.dat`,
  `cS_Polar_Fac_Calibrated_South_2.0.dat` (Muñoz-Jaramillo et al. 2012, `data/external/MWO_POLAR_FACULAE/` del
  repository MWO) e k_F, σ_k di F2 (`F2_FACULAE_CALIBRATION.csv`).
  - a_N(y + 0,67) = k_F · c_N e a_S(y + 0,17) = −k_F · c_S, come H1 § 2, con l'incertezza di H1 per polo.
  - Il selftest verifica che questi valori coincidano con H1 alle epoche native.
  - **Anni mancanti:** un'epoca con conteggio NaN non ha valore. Non si interpola: sono il nord 1964–1966 e il sud 1913 e
    1963–1966. Una differenza polare vale solo se entrambe le epoche hanno un conteggio misurato.
- **Magnetografi (1967–2026):** `HEMISPHERIC_SERIES_BY_CR.csv` (`a_N_1e22Mx`, `a_S_1e22Mx` con incertezze e fonti),
  scala HMI, convenzione nord (a_S = −Φ_S). Lo strumento per CR viene da `POLOIDAL_SERIES_EXTENDED_1906_BY_CR.csv`
  (colonna `instrument`: MWO_POLFIL, MDI, HMI, WSO_fill_local, interpolated).
- **Aree:** `SUNSPOT_AREA_HEMI/daily_area.txt` (NASA MSFC; Greenwich 1874–1976, USAF/NOAA 1977–2016, fino al 31/10/2016),
  con la stessa impronta di H6 aree.
  - **Unità:** Ā in μHem, cioè l'area media giornaliera dell'emisfero. L'area osservata nel tempo è un proxy del flusso
    emerso e include le macchie ricorrenti, che dai totali giornalieri non si possono separare.
  - La resa così definita integra anche il trasporto e i contributi di altre annate.

## 2. Epoche, finestre e grandezze per emisfero

- **Epoche polari** in tutte le ere, per allineare facole e magnetografi: t_N(y) = y + 0,67 e t_S(y) = y + 0,17.
- **P_h(t):**
  - era delle facole: il valore all'epoca nativa;
  - era dei magnetografi: media di a_h sulle 7 CR il cui punto medio è più vicino a t, valida con almeno 5 CR misurate.
    Le CR `WSO_fill_local` e `interpolated` non contano come misurate nel primario.
  - Lo strumento di P_h(t) è quello della maggioranza delle CR usate; le facole costituiscono un proprio strumento.
- **Finestra sorgente** della cella (h, y): le CR con punto medio in [t_h(y) − 0,5; t_h(y) + 0,5) anni.
- **Aree, T e Ṫ per CR:** come H6 aree, ma dalla CR 275 (1874) invece che dalla 1895.
  - CR valida con almeno l'80% dei giorni;
  - T_raw = √(Ā/100 μHem);
  - filtro SG quadratico su 7 CR consecutive valide, con valore e derivata per giorno;
  - T negativo posto a 0.

  Le routine di H6 si adattano al calendario secolare. Il selftest verifica che coincidano con H6 dalla CR 1895 in poi.
- **Supporto comune:** le CR della finestra con area valida e SG valido. La cella vale con almeno 10 di queste CR. Sullo
  stesso supporto si calcolano:
  - Ā_h(y): media delle aree;
  - T_h(y) e |Ṫ|_h(y): medie pesate con l'area.
- **Resa (prima forma dell'eq. 23, in area):**
  YP_h(y; Δ) = s_c [P_h(t + Δ) − P_h(t)] / (Ā_h(y) / 100 μHem), in 10²² Mx per 100 μHem.
  - Δ = 1 anno è il primario, Δ = 2 anni il controllo.
- **Segno di ciclo:** s_c = (−1)^c nella convenzione nord di H1, la stessa nei due emisferi (s₂₃ = −1, s₂₄ = +1).
  - L'audit del segno polare (resa media del ciclo) si fa dopo il congelamento, solo come rapporto.
  - Nessuna cella si rifirma in base all'esito.
- **Minimi emisferici e cicli, solo dalle aree:**
  - Ā_h liscia è la media mobile su 13 CR, valida con almeno 10 CR valide.
  - Un minimo è una CR in cui Ā_h liscia è la più bassa entro ± 54 CR (≈ 4 anni), con supporto completo su ± 54 CR. A
    parità di valore vale la CR più precoce.
  - Numerazione dei cicli: il minimo emisferico più vicino al 1996,5 (entro ± 2 anni) apre il ciclo 23; gli altri si
    contano in ordine. La data di ancoraggio serve solo alla numerazione.
  - Controllo di disegno: minimi consecutivi distanti fra 8 e 15 anni, altrimenti la corsa si ferma prima del calcolo.
  - Una cella appartiene al ciclo aperto dall'ultimo minimo emisferico che precede il centro della finestra.
- **Tagli, in quest'ordine:**
  1. finestra con almeno 10 CR di supporto comune;
  2. finestra che non contiene la CR di un minimo emisferico (vi si mescolano due cicli);
  3. Ā_h(y) ≥ 20% della mediana emisferica di Ā_h sulle celle che superano 1–2 (la guardia dei minimi vale così anche
     per il supporto SG, che richiede CR valide consecutive);
  4. P_h valido a t, t + 1 e t + 2: campione comune ai due ritardi;
  5. nel primario, nessuna differenza polare fra strumenti diversi (facole, MWO, MDI, HMI), per nessuno dei due ritardi;
  6. ciclo fra 14 e 24.

  Il 2016 non ha 10 CR di supporto comune (11 CR con area valida, 8 con SG) ed esce in entrambi gli emisferi.

## 3. Modelli e statistiche

- **M0:** YP = α_{c,h} + β₁T + β₂T², con un'intercetta per ciclo ed emisfero. Il confronto è dentro i cicli.
- **M5:** M0 + γ z, con z = |Ṫ| standardizzato. La deviazione standard è calcolata a pesi uguali sulle celle del
  campione comune, in unità di T per giorno, e viene registrata.
- **Stima:** minimi quadrati pesati con w = Ā / media(Ā); accanto, descrittivo, il fit a pesi uguali.
- **Statistiche:** γ₁ (Δ = 1, primaria) e γ₂ (Δ = 2, controllo), con intervallo bootstrap a blocchi di anni.
  - Blocchi di L = 3 anni, N e S insieme, 2000 ricampionamenti.
  - Gli intervalli sono descrittivi; la decisione usa le soglie simulate.
- **Resa media:** Ȳ₁ e Ȳ₂, medie pesate, con lo stesso intervallo bootstrap.
- **Audit di disegno**, registrato al congelamento senza resa:
  - rango e numero di condizione di M5;
  - leva massima;
  - sovrapposizione delle distribuzioni di T fra i terzili di |Ṫ| dentro ciascun ciclo.

## 4. Generatori, calibrazione, decisione

- **G1, residui (calibrazione e verifica primarie):** YP_syn = predizione di M0 + residuo di M0 della stessa cella × m_y,
  con m_y = Σ_{a=0}^{L−1} z_{y−a}/√L e L = 3 anni.
  - Lo stesso m_y vale per N, S e per i due ritardi.
  - È un controllo condizionato ai residui osservati.
- **G2, traiettoria polare fisica (verifica e potenza):** una sola traiettoria per CR e per emisfero, da cui si ricavano
  P_h alle epoche e quindi entrambi i ritardi, con gli estremi condivisi.
  - **Accumulo:** P_h(k) = P_h(k−1) · e^{−1/τ_d} + s_c κ_{c,h} A_h(k).
    - τ_d = ∞ nel primario di G2, 10 anni in sensibilità.
    - κ_{c,h} è fissato in corsa, prima di scrivere le stime, in modo che la resa senza rumore riproduca la predizione
      media di M0 del ciclo-emisfero a Δ = 1.
    - È una nulla di sola ampiezza, con trasporto e accumulo e senza dipendenza da |Ṫ|.
  - **Errori di osservazione:**
    - facole: gaussiani con l'incertezza di H1 per epoca;
    - magnetografi: un fattore di scala per strumento e replica, N(1, incertezza relativa di calibrazione), più un errore
      per epoca con deviazione standard σ_era.
    - σ_era = DS robusta dei residui di M0 × mediana(Ā/100) / √2, per era (facole, magnetografi), calcolata in corsa.
- **Regola direzionale** (confronti stretti, soglie da 1000 repliche di calibrazione di G1):
  - «resa minore associata a |Ṫ|» se γ₁ < c₁⁻ e γ₂ < c₂⁻;
  - «resa maggiore associata a |Ṫ|» se γ₁ > c₁⁺;
  - altrimenti «indeciso».
- **Soglie:**
  - c₁⁺ è il quantile 97,5% di γ₁ nulle (`method="higher"`).
  - La coppia inferiore: con γ₁ e γ₂ nulle ordinate in modo crescente, si sceglie il **più grande** indice comune i per cui
    «γ₁ < γ₁,(i) e γ₂ < γ₂,(i)» dà al più 25 casi su 1000. Così un salto da 24 a 26 resta conservativo.
- **Verifica:** 1000 repliche nulle distinte sotto G1 e 1000 sotto G2. Calibrato solo se entrambe danno ≤ 62 verdetti
  direzionali su 1000. Si riportano i falsi verdetti per coda.
- **Potenza:**
  - **Unità:** γ* = −20% significa una pendenza unica −0,20 · Ȳ₁ per una deviazione standard di |Ṫ|, iniettata a entrambi
    i ritardi.
    - Sotto G1: aggiunta alla resa sintetica.
    - Sotto G2: κ_{c,h} moltiplicato per (1 − 0,20 z_k) per CR, con z_k = |Ṫ| standardizzato per CR.
  - 1000 repliche a −20% per ciascun generatore; adeguata se il limite inferiore di Wilson è ≥ 80% in entrambi.
  - −10, −30 e −50% con 400 repliche sotto G1, descrittive.
  - **Condizione:** l'intervallo bootstrap di Ȳ₁ deve essere interamente positivo, altrimenti la potenza relativa è «non
    valutabile».
- **Lettura** (γ₁ e γ₂ con intervalli sempre riportati):
  - non calibrato: «non decidibile per mancata calibrazione»;
  - calibrato e verdetto direzionale: «resa minore (maggiore) associata a |Ṫ|»;
  - calibrato, «indeciso», potenza adeguata: «nessuna associazione al livello rilevabile» (con la potenza);
  - calibrato, «indeciso», potenza non adeguata o non valutabile: «non decidibile per potenza».

## 5. Controlli prefissati (descrittivi, non decisivi)

- **K1 fase:** M5 + δ · 1[Ṫ > 0], per separare salita e declino.
- **K2 scala:** intercette per ciclo × emisfero × strumento.
- **K3 rapporto:** risposta non divisa, con l'area dentro il modello:
  s_c ΔP = Ā (α_{c,h} + β₁T + β₂T² + γ′z).
  Lo stesso controllo si fa sotto G2: quanto contrasto in γ produce la sola area condivisa da denominatore e predittori.
  Lo si riporta come γ medio e quantili sotto la nulla G2.
- **K4:** differenze fra strumenti incluse; CR `WSO_fill_local` e `interpolated` contate come misurate.

## 6. Analisi secondarie (dichiarate, non decisive)

1. **Ere separate:** facole 1907–1966 e magnetografi 1967–2016, ciascuna con soglie e verifiche proprie (G1).
2. **Fra cicli:** intercette per emisfero e strumento invece che per ciclo. Usa la variazione fra cicli (effetto Waldmeier)
   ed è esposta agli errori di scala.
3. **Forme dell'eq. (8) sulla resa:**
   - modello: YP = α_{c,h} · Σ_k A_k ε_k / Σ_k A_k, con ε_k = 1/(1 + a(T_k² + τ² Ṫ_k²)) per CR, aggregato sul supporto della
     cella;
   - τ in anni, Ṫ per anno, griglia τ ∈ {0; 0,25; 0,5; 1; 2; 3; 5}, con τ = 0 = forma 1;
   - **statistica:** il massimo su τ > 0 di ΔSSE rispetto a τ = 0, con soglia dal quantile 95% di 1000 repliche nulle
     generate attorno al fit di τ = 0 (residui come G1);
   - si riporta a con intervallo bootstrap: se include 0, τ è «non identificabile» comunque;
   - sotto l'anno la risoluzione annuale non distingue τ;
   - anche un profilo interno alla griglia non basta a stimare la memoria della sorgente.
4. **Sensibilità:** pesi uguali; L = 2 e 5; soglia delle celle al 10% e al 30%; τ_d = 10 anni in G2.

## 7. Semi, codice, ordine

- **Semi:** 39_000_000–39_099_999, verificati liberi con grep il 21/12, da registrare al congelamento. RNG
  `numpy.random.default_rng(seme)`, un seme per replica. Dentro una replica, lo stesso vettore z serve ai due ritardi e
  ai due emisferi: è l'accoppiamento voluto.

  | Uso | Semi |
  |---|---|
  | G1 calibrazione | 39_000_000 + r, r = 0–999 |
  | G1 verifica | 39_001_000 + r |
  | G1 potenza −20% | 39_002_000 + r, r = 0–999 |
  | G1 potenza −10, −30, −50% | 39_003_000–39_004_199, blocchi da 400 nell'ordine |
  | G2 verifica | 39_005_000 + r |
  | G2 potenza −20% | 39_006_000 + r |
  | bootstrap a blocchi di anni | 39_007_000 + b, b = 0–1999 |
  | K3 sotto G2 | 39_009_000 + r |
  | secondaria 1, facole: calibrazione, verifica | 39_010_000 + r, 39_011_000 + r |
  | secondaria 1, magnetografi: calibrazione, verifica | 39_012_000 + r, 39_013_000 + r |
  | secondaria 2: calibrazione, verifica | 39_014_000 + r, 39_015_000 + r |
  | secondaria 3: nulle | 39_016_000 + r |
  | secondaria 3: bootstrap di a | 39_017_000 + b, b = 0–1999 |
  | sensibilità L = 2: calibrazione, verifica | 39_020_000 + r, 39_021_000 + r |
  | sensibilità L = 5: calibrazione, verifica | 39_022_000 + r, 39_023_000 + r |
  | sensibilità soglia 10%, 30%, pesi uguali: calibrazione, verifica | 39_024_000 … 39_029_999, coppie in quest'ordine |
  | sensibilità τ_d = 10 anni (G2): verifica | 39_030_000 + r |

- **Codice:** `scripts/eq8_c_long.py`.
  - Riusa `wls_map`, `wilson`, `interval` di `eq8_c_test5.py` e le costanti di calendario di `eq8_h6_areas.py`.
  - Le routine di area e SG sono adattate alla CR 275, con un selftest di coincidenza con H6 dalla CR 1895.
  - Selftest dei valori facolari contro H1, prova a secco su resa sintetica e audit di disegno, senza mai leggere la
    resa osservata.
- **Ordine:** revisione con Codex fino ad ACCETTO del protocollo e del codice → congelamento → corsa unica → riconteggio
  indipendente di Codex → riga D → D (fit di dinamo).
