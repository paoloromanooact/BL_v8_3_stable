# Equazione (8), C lungo — resa polare su scala secolare, 1907–2016 (CONGELATO il 21/12/2026, rev. 7; Codex ACCETTO su protocollo e codice)

**Rev. 7 (21/12):** recepito il sesto MODIFICO di Codex (`…/RISPOSTA_CODEX_C_LUNGO_R6.txt`): il flag H1 prevale nel
gruppo di scala delle CR ricostruite; la ricerca di a copre anche l'intervallo fra 0 e il primo valore positivo, con
confronto esplicito dei bordi in dati e repliche.

**Rev. 6 (21/12):** recepito il quinto MODIFICO di Codex (`…/RISPOSTA_CODEX_C_LUNGO_R5.txt`): gruppi di scala dai
coefficienti effettivi del composito, CR ammesse nelle medie magnetografiche, anni della mediana d'area, bordi e tetto del
profilo, bootstrap di a con riselezione di τ.

**Rev. 5 (21/12):** recepito il quarto MODIFICO di Codex (`…/RISPOSTA_CODEX_C_LUNGO_R4.txt`): κ pre-campione vincolati,
campionamento di G2 alle epoche con la stessa maschera dei dati, centro di z_k e segno della taratura, ricerca del profilo
su griglia completa con insieme di τ per inversione del test, selftest H6 sui bordi corretti, fase di K1 definita.

**Rev. 4 (21/12):** recepito il terzo MODIFICO di Codex (`…/RISPOSTA_CODEX_C_LUNGO_R3.txt`): copertura simulabile di G2,
inizio della traiettoria e κ senza supporto, blocchi di calibrazione effettivi per CR, potenza G2 con taratura lineare e
bersaglio irraggiungibile, ricetta facolare di H1 esplicita, semi dedicati a K3, limiti e insieme d'incertezza del profilo.
Dove contrasta con le rev. 2–3, vale questa nota e il testo modificato.

**Rev. 3 (21/12):** recepito il secondo MODIFICO di Codex (`…/RISPOSTA_CODEX_C_LUNGO_R2.txt`): guardia esplicita dei
minimi su SG e intervalli polari, provenienza uniforme ai tre estremi, G2 specificato (stato iniziale, CR senza area,
κ per minimi quadrati, decadimento per CR, gruppi di scala per blocco, termine comune di k_F, σ solare), potenza G2 tarata
senza rumore, K2 moltiplicativo, K3 come contrasto sotto G2, innovazioni e bootstrap di G1, rango, profilo della
secondaria 3. Dove contrasta con il testo della rev. 2, vale il testo qui sotto.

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
  - **Ricetta di H1** (`src/calibration/H1_HEMISPHERIC.py`, funzione `counts` e § 2), replicata:
    - per ogni riga, c = media (NaN esclusi) dei valori assoluti delle colonne di conteggio (dispari), se = media delle
      colonne di errore (pari), segno = segno della media delle colonne di conteggio;
    - le righe con c, se o segno non definiti si scartano; l'anno è la parte intera della prima colonna;
    - a_N(y + 0,67) = k_F · segno · c e a_S(y + 0,17) = −k_F · segno · c;
    - incertezza u = √[(k_F se)² + (σ_k c)² + 2 s_res²], con k_F, σ_k, s_res di F2.
  - Selftest sui conteggi nativi: i nodi così calcolati, interpolati linearmente sui punti medi delle CR come in H1 § 2,
    riproducono `a_N_1e22Mx` e `a_S_1e22Mx` delle CR `faculae_annual` (scarto relativo ≤ 10⁻⁶). Come in H1
    (`np.interp`), oltre l'ultimo nodo valido il valore resta costante: il selftest lo replica.
  - **Anni mancanti:** un'epoca scartata dalla ricetta non ha valore e non si interpola. Una differenza polare vale solo se
    entrambe le epoche sono nodi della ricetta. L'elenco delle epoche mancanti per polo è registrato nell'audit.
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
    Entrano solo CR ≥ 1516 (composito); le CR facolari fra le 7 si scartano e non contano.
    Le CR `WSO_fill_local` e `interpolated` non contano come misurate nel primario.
  - **Provenienza:** per ogni CR usata si leggono la fonte H1 dell'emisfero (`a_N_source` / `a_S_source`) e lo strumento
    (`instrument`). Un'epoca è monostrumento solo se tutte le sue CR hanno lo stesso strumento e la fonte `composite`.
    Le facole sono un proprio strumento.
- **Finestra sorgente** della cella (h, y): le CR con punto medio in [t_h(y) − 0,5; t_h(y) + 0,5) anni.
- **Aree, T e Ṫ per CR:** come H6 aree, ma dalla CR 275 (1874) invece che dalla 1895.
  - CR valida con almeno l'80% dei giorni;
  - T_raw = √(Ā/100 μHem);
  - filtro SG quadratico su 7 CR consecutive valide, con valore e derivata per giorno;
  - T negativo posto a 0.

  Le routine di H6 si adattano al calendario secolare. Il selftest verifica che le aree coincidano con H6 dalla CR 1895 e
  T, Ṫ dalla CR 1898 (H6 perde le prime tre CR per il bordo del filtro).
- **Supporto comune:** le CR della finestra con area valida e SG valido. La cella vale con almeno 10 di queste CR. Sullo
  stesso supporto si calcolano:
  - Ā_h(y): media delle aree;
  - T_h(y) e |Ṫ|_h(y): medie pesate con l'area;
  - Ṫ_h(y), con il segno: media pesata con l'area della derivata firmata, usata solo per la fase di K1.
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
  2. **guardia dei minimi:** la CR del minimo emisferico non cade
     - né nel supporto SG della finestra, cioè dalla prima CR della finestra − 3 all'ultima + 3,
     - né nell'intervallo polare, cioè dalla prima CR della media polare a t all'ultima CR della media polare a t + 2
       (nell'era delle facole: da t − 0,5 a t + 2,5 anni);
  3. Ā_h(y) ≥ 20% della mediana emisferica di Ā_h; la mediana si calcola sulle celle con y fra 1907 e 2016 che superano
     1–2, prima dei tagli polari;
  4. P_h valido a t, t + 1 e t + 2: campione comune ai due ritardi; inoltre l'ultima CR della media polare a t + 2 non
     supera l'ultima CR con area valida (2182), così ogni cella è simulabile da G2;
  5. nel primario, i tre estremi polari sono monostrumento e dello stesso strumento;
  6. ciclo fra 14 e 24.

  Il numero di celle per emisfero e per taglio, 2016 compreso, è registrato nell'audit di disegno prima del congelamento.

## 3. Modelli e statistiche

- **M0:** YP = α_{c,h} + β₁T + β₂T², con un'intercetta per ciclo ed emisfero. Il confronto è dentro i cicli.
- **M5:** M0 + γ z, con z = |Ṫ| standardizzato. La deviazione standard è calcolata a pesi uguali sulle celle del
  campione comune, in unità di T per giorno, e viene registrata.
- **Stima:** minimi quadrati pesati con w = Ā / media(Ā); accanto, descrittivo, il fit a pesi uguali.
- **Statistiche:** γ₁ (Δ = 1, primaria) e γ₂ (Δ = 2, controllo), con intervallo bootstrap a blocchi di anni.
  - Blocchi mobili di 3 anni civili sull'intero arco, anni senza celle compresi, N e S insieme, 2000 ricampionamenti
    (come `boot_sets` di C, in anni).
  - Gli intervalli sono descrittivi; la decisione usa le soglie simulate.
- **Rango:** `wls_map` toglie le colonne di intercetta assenti dal campione. Un ricampionamento in cui M5 resta senza rango
  pieno sulle colonne rimaste (tolleranza di `numpy.linalg.matrix_rank`) è invalido ed escluso; si riporta il numero. Oltre
  il 5% di invalidi, l'intervallo è «non affidabile». Il disegno delle repliche simulate è quello osservato, a rango pieno
  per l'audit.
- **Resa media:** Ȳ₁ e Ȳ₂, medie pesate, con lo stesso intervallo bootstrap.
- **Audit di disegno**, registrato al congelamento senza resa:
  - rango e numero di condizione di M5;
  - leva massima;
  - sovrapposizione delle distribuzioni di T fra i terzili di |Ṫ| dentro ciascun ciclo.

## 4. Generatori, calibrazione, decisione

- **G1, residui (calibrazione e verifica primarie):** YP_syn = predizione di M0 + residuo di M0 della stessa cella × m_y,
  con m_y = Σ_{a=0}^{L−1} z_{y−a}/√L e L = 3 anni.
  - z_y gaussiane standard indipendenti, una per anno civile dal primo anno di cella − L + 1 all'ultimo.
  - Lo stesso m_y vale per N, S e per i due ritardi.
  - È un controllo condizionato ai residui osservati.
- **G2, traiettoria polare fisica (verifica e potenza):** una sola traiettoria per CR e per emisfero, da cui si ricavano
  P_h alle epoche e quindi entrambi i ritardi, con gli estremi condivisi.
  - **Accumulo:** P_h(k) = P_h(k−1) · e^{−Δt/τ_d} + s_{c(k)} κ_{c(k),h} A_h(k) / 100, con Δt = 27,2753 giorni e τ_d in giorni.
    - La traiettoria parte con P_h = 0 alla CR del primo minimo emisferico; prima non ci sono sorgenti. Con τ_d = ∞ le
      differenze non dipendono dallo stato iniziale.
    - Una CR senza area valida dopo il primo minimo ha A_h interpolato linearmente fra le CR valide vicine, solo come
      sorgente di G2.
    - c(k) è il ciclo della CR k, dai minimi del § 2.
    - τ_d = ∞ nel primario di G2, 10 anni in sensibilità.
  - **κ:** senza rumore, la resa sintetica di ogni cella è lineare nel vettore κ, anche quando più cicli contribuiscono
    alla stessa differenza. κ si ottiene per minimi quadrati pesati (pesi w) fra la resa sintetica a Δ = 1 e la predizione di
    M0 sulle celle del primario. Si calcola in corsa, prima di scrivere le stime, con controllo di rango.
    - **κ pre-campione:** i cicli che precedono il primo ciclo con celle nell'emisfero hanno lo stesso κ di quel ciclo
      (vincolo, nessuna colonna propria). Con decadimento finito le loro code entrano così senza colonne collineari.
    - Un ciclo successivo senza celle riceve il κ del ciclo precedente con celle nello stesso emisfero.
  - **Campionamento alle epoche:** la traiettoria è definita ai punti medi delle CR.
    - Epoche facolari: interpolazione lineare fra i due punti medi che le racchiudono.
    - Epoche dei magnetografi: media sulle stesse CR usate per i dati, con la stessa maschera (anche nella variante K4).
  - È una nulla di sola ampiezza, con trasporto e accumulo e senza dipendenza da |Ṫ|.
  - **Errori di osservazione**, aggiunti alle epoche:
    - **facole:** un fattore comune per replica N(1, σ_k / k_F) su tutte le epoche facolari (errore di k_F), più un errore
      per epoca N(0, s_h²), dove s_h² è l'incertezza di H1 per polo al quadrato meno il termine (σ_k |c_h|)²;
    - **magnetografi:** un fattore di scala per gruppo e replica, N(1, incertezza relativa totale). I gruppi sono i
      coefficienti effettivi del composito a 60° (`FINAL_COMPOSITE_HMI_SCALE_BY_CR.csv`): CR con la stessa terna
      (`instrument`, `k_used`, `k_total_rel_uncertainty`) formano un gruppo, contigue o no. Una CR ricostruita secondo il
      flag H1 dell'emisfero (`WSO_fill_local`, `interpolated`) eredita il gruppo dell'ultima CR misurata che la precede,
      anche quando compare in quel file: il flag H1 prevale sulla riga del composito.
      HMI è la scala di riferimento, senza fattore. I fattori si applicano per CR prima della media d'epoca.
    - **termine solare**, in entrambe le ere: N(0, σ_sol²) per epoca. σ_sol = DS robusta (1,4826 × MAD) dei residui di M0
      sulle celle dei magnetografi × mediana(Ā/100) / √2, calcolata in corsa.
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
    - Ȳ₁ è la resa media pesata osservata, la stessa per G1 e G2.
    - Sotto G2: κ_{c,h} moltiplicato per (1 + g z_k) per CR, con z_k = (|Ṫ|_k − m)/DS, dove m e DS sono media e deviazione
      standard a pesi uguali di |Ṫ| sulle celle; z_k = 0 dove SG manca.
    - Senza rumore, γ₁(g) − γ₁(0) è lineare in g. Si fissa g = −0,20 · Ȳ₁ / [γ₁(1) − γ₁(0)], in corsa e prima di scrivere
      le stime; si registrano g e la γ₂ indotta.
    - Perché l'iniezione riduca la sorgente al crescere di |Ṫ| (g < 0 con Ȳ₁ > 0) si richiede γ₁(1) − γ₁(0) > 10⁻⁹ |Ȳ₁|.
    - **Bersaglio irraggiungibile** se questa condizione manca (zero compreso), o se 1 + g z_k < 0 per qualche CR usata.
      La potenza G2 è allora «non valutabile» e l'adeguatezza si giudica solo sotto G1, dichiarandolo.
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

- **K1 fase:** M5 + δ · 1[Ṫ_h(y) > 0], con Ṫ_h(y) la media pesata firmata del § 2, per separare salita e declino.
- **K2 scala moltiplicativa:** la resa di ogni segmento ciclo × emisfero × strumento è divisa per la sua media pesata.
  Poi M5 si stima con intercette per segmento. Un segmento con media pesata ≤ 0 o con meno di 4 celle si esclude e si
  conta.
- **K3 rapporto:** contrasto appaiato sotto G2. Media e quantili 2,5–97,5% di γ₁ e γ₂ in 1000 repliche nulle G2 con il
  blocco di semi dedicato (39_009_000 + r), distinte da quelle di verifica, nelle unità di γ. È quanto contrasto produce la sola area, condivisa da denominatore e predittori, con
  trasporto e accumulo.
- **K4:** differenze fra strumenti incluse, anche fra facole e magnetografi (estremi nelle due ere); CR `WSO_fill_local`
  e `interpolated` contate come misurate. Le medie d'epoca restano limitate alle CR ≥ 1516.

## 6. Analisi secondarie (dichiarate, non decisive)

1. **Ere separate:** facole 1907–1966 e magnetografi 1967–2016, ciascuna con soglie e verifiche proprie (G1).
2. **Fra cicli:** intercette per emisfero e strumento invece che per ciclo. Usa la variazione fra cicli (effetto Waldmeier)
   ed è esposta agli errori di scala.
3. **Forme dell'eq. (8) sulla resa:**
   - modello: YP = α_{c,h} · Σ_k A_k ε_k / Σ_k A_k, con ε_k = 1/(1 + a(T_k² + τ² Ṫ_k²)) per CR, aggregato sul supporto della
     cella;
   - τ in anni, Ṫ per anno, griglia τ ∈ {0; 0,25; 0,5; 1; 2; 3; 5}, con τ = 0 = forma 1;
   - Δ = 1, pesi w; α_{c,h} si ottiene in forma chiusa (minimi quadrati pesati per gruppo) dati a e τ;
   - **ricerca:** per ogni τ, griglia di 200 valori di a log-equispaziati in [10⁻⁴; 10²]/max(T²) più a = 0; si prende il
     minimo globale della griglia e lo si raffina con sezione aurea, in scala lineare, fra i due punti vicini della
     griglia ordinata 0 < a₁ < … < a₂₀₀:
     - se il minimo è in a = 0 o in a₁, il raffinamento copre [0; a₂];
     - se è in a₂₀₀, copre [a₁₉₉; a₂₀₀];
     - dopo il raffinamento si confrontano esplicitamente SSE(a = 0), il minimo raffinato e SSE(a₂₀₀), e vince il più
       basso (a parità, a = 0). La stessa procedura si applica nei dati e in ogni replica;
   - **tetto:** se il migliore a è al tetto (100/max(T²)), τ è «non identificabile (saturazione)»;
   - **statistica:** il massimo su τ > 0 di ΔSSE rispetto a τ = 0, con soglia dal quantile 95% di 1000 repliche nulle
     generate attorno al fit di τ = 0 (residui come G1), con la stessa ricerca su tutta la griglia;
   - **identificabilità:** τ è «non identificabile» se il migliore a è al bordo 0, oppure se l'intervallo bootstrap di a
     include 0. In ogni ricampionamento del bootstrap di a si rifà l'intero profilo, con la riselezione di τ;
   - **insieme d'incertezza di τ, per inversione del test:** per ogni τ_j della griglia si generano 1000 repliche attorno
     al fit vincolato a τ_j (residui come G1, semi 39_040_000 + 1000 j + r, j = 0–6). c₉₅(τ_j) è il quantile 95% di
     SSE(τ_j) − SSE_min nelle repliche. τ_j entra nell'insieme se nei dati SSE(τ_j) − SSE_min ≤ c₉₅(τ_j). Se l'insieme
     contiene 0 o 5 anni, o tutta la griglia, τ non è stimato: si riporta solo l'insieme;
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
  | secondaria 3: insieme d'incertezza di τ | 39_040_000 + 1000 j + r, j = 0–6 |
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
