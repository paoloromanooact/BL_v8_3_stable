# Equazione (8), P10a — predittori T e Ṫ su HMI 03: filtro di riferimento e sensibilità su segnali sintetici con derivata nota (BOZZA rev. 1)

Bozza di Claude, 27/12/2026 (sessione autonoma `reviews/AUTONOMA_20261224_AT/`). **Non congelata.** Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo **P10a** e § 7; programma statistico R2
(`reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/PROGRAMMA_EQ8_STAT_R2.md`, § 1). Per il programma **Codex propone la specifica dei predittori e
Claude la rivede**: la proposta di Codex (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10A_PROPOSTA_R1.txt`, punti 1–12) è **parte
integrante** di questo protocollo e si congela con esso (impronta SHA-256 nella ricevuta); questo documento la riassume, la rende
operativa e vi applica le modifiche della revisione di Claude (§ 9). Dove questo testo e la proposta differiscono, prevale questo testo.

## 0. Punto della nota, domanda, stato

- **Punti della nota.** Eq. (5) (T), (15) (T con segno per ciclo, in quadratura con il dipolo polare), (16) (Ṫ), (17) (χ = τṪ); § 9.5
  (lisciatura di T prima della derivata), § 9.6 (Ṫ come nella ricostruzione SINDy, Savitzky–Golay), § 9.7 (robustezza al filtro); prepara il
  confronto delle due forme dell'**eq. (8)** (test 1, eq. 18 contro 19) e la **stima di τ** di P10b e P10c.
- **Domanda.** Con il proxy B_r HMI mascherato (versione 03 del passo A), quanto bene il filtro di riferimento (Savitzky–Golay quadratico
  centrato su 7 rotazioni, SG7, quello di A) e una spline cubica di sensibilità ricostruiscono T e Ṫ **su segnali sintetici con derivata
  nota**, con e senza errore del proxy grezzo, sul campione e ai tempi del disegno C2 (primario) e R1 (sensibilità)?
- **Stato.** Approfondimento post hoc (pilastro quenching BQ-HMI). P10a **non legge l'efficienza ε** né residui o statistiche di confronto
  fra modelli: usa solo chiavi, tempi, pesi di flusso e il proxy grezzo. Esito descrittivo-operativo del filtro; nessun verdetto sull'eq. (8).
  Sintesi P7 (`reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`): forme non decidibili, τ non identificato, P10b necessario.

## 1. Dati, campione, chiavi (proposta §§ 2–3)

- Proxy grezzo: `results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv`, righe `method == "source_mask"`, `status == "ok"`, colonna `raw_activity_g`
  (G), per emisfero sulla griglia intera delle CR; U = √A (√G); buchi lasciati buchi (nessun riempimento). Arresto per duplicati, tempi
  incoerenti o valori negativi.
- Campione: righe R1 congelate del passo A (`results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv`) e celle C2
  (`ROWS_C2_sqrt_masked.csv`), lette **con `usecols` esplicito** (chiavi, `x`, CR, emisfero, ciclo, famiglia, flusso, `T0`, `R7`, e per C2
  le colonne di ritardo e memoria `T1`–`T6`, `M1`–`M8`), mai le colonne di risposta. Controllo atteso: **1938 regioni R1, 255 celle C2**;
  la ricostruzione SG7 dal proxy grezzo deve riprodurre `T0` e `R7` esportati (tolleranza 10⁻¹⁰(1 + |y|), più metà dell'ultima cifra se
  arrotondati); una divergenza ferma la dichiarazione di equivalenza al passo A.
- C2: cella CR × emisfero con almeno tre regioni, predittore al centro x = k + 0,5; R1: ogni regione al suo `x` congelato. Interpolazione
  lineare separata di livello e derivata fra centri consecutivi (come `eq8_hmi_r1_prechecks.interp_at`). Campione comune = chiavi
  identiche per SG7, spline, verità e repliche entro ciascun livello; nessuna esclusione dipendente dalla replica.

## 2. Segno, scala, colonne (proposta § 4)

- s(x) = +1 per ⌊x⌋ < 2223, −1 da CR 2223 (inizio del ciclo 25 della serie mascherata, `eq8_hmi_r1.CYCLE_START_CR`), uguale nei due
  emisferi; il segno si applica **dopo** filtro e interpolazione: T = s L, Ṫ_ramo = s L̇ (L, L̇ = livello e derivata filtrati di U).
- Colonne del fit: u = T/√10 G, v = Ṫ_ramo/√10 G per giorno (scala di A). **P10b e P10c usano solo u² e v²** (denominatore 1 + a u² + b v²),
  invarianti per il segno: il segno serve all'eq. (15), al confronto con S5 e alle metriche firmate, non al test. Al cambio di segno si
  riporta il ramo destro; la derivata classica del segnale firmato non si usa.

## 3. Filtri prefissati (proposta § 5)

- **SG7 (riferimento):** grado 2, 7 CR consecutive valide, `savgol_coeffs(7, 2, deriv, delta=27.2753, use="dot")`, pesi verificati
  w₀ = (−2, 3, 6, 7, 6, 3, −2)/21 e w₁,ⱼ = j/(28Δ); primi e ultimi tre centri di ogni segmento continuo scartati.
- **Spline cubica di sensibilità:** per segmento continuo di almeno 7 CR, `scipy.interpolate.make_smoothing_spline` in z = t/Δ con
  λ = (12/2π)⁴ (guadagno ≈ 1/2 a 12 CR nel limite continuo), pesi unitari, derivata analitica f′/Δ, stessi centri ammessi da SG7; si
  registra il guadagno effettivo sulla griglia discreta. **Nessuna scelta o taratura con ε o con gli esiti sintetici.**
- Verifiche deterministiche (costante, retta, quadratica, impulso, buco, bordi, cambio di ciclo, CR frazionaria) come nella proposta § 5.3.

## 4. Verità sintetiche e scenari d'errore (proposta §§ 6–7)

- **Verità:** cicli sin²(π p(q)) con salita e discesa asimmetriche (r ∈ {0,50; 0,35; 0,65}), periodi P ∈ {120, 147, 174} CR, minimo fra
  i cicli 24 e 25 a CR 2223, F_h = Q₁₀(U_h), B_h = Q₉₀(U_h) − Q₁₀(U_h) dai centri grezzi validi; moltiplicatori d'ampiezza (1, 1),
  (0,7; 1,3), (1,3; 0,7); due disegni emisferici (fasi coincidenti; Nord −4 CR e Sud +4 CR con B_N × 1,15, B_S × 0,85): **54 verità**,
  di cui **9 primarie** ((1, 1), fasi coincidenti); più 9 verità con modulazione rapida del 10 % su 12 CR: **63 verità**. Derivata
  analitica come nella proposta § 6.1 (regola del prodotto per la modulazione).
- **Errore del proxy (sensibilità dichiarata, non calibrazione osservativa):** S_h = MAD(Δ²A)/(0,67448975 √6) sulle terne consecutive
  valide di `raw_activity_g` (almeno 30, scala > 0; include evoluzione solare reale, quindi tende a sovrastimare l'errore); in mancanza,
  S_h = 0,05 · mediana(A_h), dichiarato convenzionale. A_rep = max(0, A_* + c S_h g Z), Z AR(1) bivariato; scenari **E0** (c = 0), **E1**
  (0,5; bianco), **E2** (1; bianco; riferimento), **E3** (1; ρ = 0,6; correlazione N–S 0,3), **E4** (2; g = √(A_*/mediana); ρ = 0,6; 0,3).
  In ogni replica: rumore sulla griglia completa, maschera reale, radice, filtro, derivata, interpolazione, segno, scala; una sola
  realizzazione per i due filtri e i due livelli; vietato perturbare direttamente `R7` o aggiungere rumore per regione.

## 5. Metriche e criteri (proposta § 8)

- Per T (guadagno sull'ampiezza senza segno; metriche firmate a parte) e Ṫ_ramo: errore medio, MAE, RMSE, correlazione, rapporto delle
  deviazioni standard, guadagno G_Y ed errore normalizzato E_Y = RMSE_w/sd_w(Y*) (pesi: 1 per cella C2; Φ_i/ΣΦ per R1); errori su u², v²,
  correlazione dei due errori, frequenza di segno errato di Ṫ dove |Ṫ_*| ≥ 0,25 RMS(Ṫ_*).
- **Copertura del campione:** 100 % delle chiavi congelate per entrambi i filtri e tutte le repliche.
- **Controllo di propagazione** (proposta § 8.3): per verità × E1–E4, 1000 repliche di costruzione e 2000 di verifica; intervalli dai
  quantili empirici 2,5 % e 97,5 % degli errori di costruzione, copertura misurata sulle repliche di verifica; sono intervalli condizionati
  alla verità e allo scenario e verificano la riproducibilità della propagazione, non la validità di intervalli solari.
- **Tolleranze di SG7, su ciascuna delle 9 verità primarie, C2, N e S separati** (fissate qui prima delle prove):

  | Criterio | T | Ṫ |
  |---|---:|---:|
  | E0, guadagno | 0,98–1,02 | 0,95–1,05 |
  | E0, errore normalizzato massimo | 0,05 | 0,10 |
  | E2, guadagno | 0,90–1,10 | 0,80–1,20 |
  | E2, errore normalizzato massimo | 0,25 | 0,50 |
  | E2, copertura media dell'intervallo nominale 95 % (controllo di propagazione) | 0,92–0,98 | 0,92–0,98 |
  | E2, ampiezza mediana dell'intervallo / sd della verità, massimo | 1,0 | 2,0 |

  Precisione Monte Carlo con la replica intera come unità; stima entro due errori standard dalla soglia → «incerto». Nessuna estensione
  adattiva delle repliche. Le altre combinazioni (R1, spline, E1/E3/E4, cicli sbilanciati, fasi diverse, modulazione rapida; per ciclo,
  salita/discesa, centri entro 3 CR dal cambio di segno o vicini ai buchi) si riportano con le stesse tabelle, esiti separati.
- **Letture:** E0 fallito → SG7 inadeguato per la ricostruzione primaria; E2 fallito → recupero insufficiente sotto quel rumore; «incerto»
  → verifica aperta; un fallimento della copertura di propagazione è un **errore tecnico** da diagnosticare (non un giudizio sul filtro).
  **Nessun passaggio automatico alla spline**; P10b resta con SG7 come predittore primario e le prove sintetiche conservate; P10c resta
  obbligatorio. Un fallimento limita le conclusioni fisiche sul predittore latente.

## 6. Consegna a P10b e P10c (proposta §§ 9–10)

- Predittore primario di P10b: C2, `T0` e `R7` SG7 di A (u, v come al § 2); R1 e spline come sensibilità appaiate. Due disegni per P10b:
  **a predittore fissato** (colonne osservate congelate per generare e per adattare; risultato condizionato al disegno 03) e **con errore
  del proxy** (risposta generata dalla verità latente; costruzione completa dal proxy grezzo rumoroso ripetuta in ogni replica, colonne
  ricostruite nel fit; anche per M0 e ogni intensità di M1, compreso M1 forte). P10a consegna generatore ripetibile, operatori di filtro,
  chiavi, posizioni, pesi e le regole per rigenerare le colonne di ritardo (M3) e memoria (M5). Per P10c lo stesso generatore in ogni punto
  della griglia di Neyman. I dettagli di P10b e P10c si fissano nei loro protocolli.

## 7. Semi, costo, esecuzione (proposta §§ 11–12)

- **Semi 47_830_000–47_839_999** (verificati liberi con grep su `scripts/` e `docs/` il 27/12; da registrare al congelamento in
  `docs/SEED_REGISTRY.md`): `numpy.random.Generator(PCG64(SeedSequence([base + r, j, e])))`, j = 0–62 nell'ordine delle verità (54 in
  ordine lessicografico (P, r, ampiezze, disegno emisferico), poi le 9 rapide), e = 1–4; basi 47_830_000 (costruzione, r = 0–999),
  47_832_000 (verifica, r = 0–1999), 47_835_000 (timing e controlli, r = 0–99); ogni riga registra (base, r, j, e); appaiamento fra filtri
  e livelli intenzionale. Prova a secco con basi spostate di +50_000_000 (fuori registro).
- **Costo:** 63 × 4 × 3000 = 756 000 repliche bivariate più 63 casi deterministici; operatori lineari precalcolati e verificati; un
  processo, un thread BLAS; memoria ≤ 1 GiB. Il tempo per replica si misura con il comando `timing` **prima del congelamento** e si scrive
  qui; nessuna riduzione delle repliche per il costo.
- **Esecuzione:** parte appena congelato e con la macchina libera (nessuna finestra oraria, decisione di Gianluca del 24/12), unità
  systemd con `MemoryMax=12G`, `MemorySwapMax=0`, una corsa pesante alla volta, ripresa per blocchi chiusi con impronte.
- **Codice nuovo** (importa senza modificarli `eq8_hmi_r1_prechecks` per `sg`, `interp_at`, costanti, ed `eq8_hmi_r1` per
  `CYCLE_START_CR`): `scripts/eq8_p10a.py` con comandi `selftest` (pesi SG7, verifiche deterministiche, riproduzione di `T0`/`R7`, chiavi
  1938/255, derivate analitiche contro differenze finite delle verità, semi distinti, nessuna colonna di risposta letta), `design` (tabella
  di supporto ed esclusioni, F_h, B_h, S_h), `timing`, `freeze`, `run`, `run --dry --out /tmp/...`; riconteggio indipendente in file
  separato. Prodotti in `results/EQ8_P10A/`: manifest con impronte, supporto, confronto con A, parametri delle verità, diagnostica del
  rumore, metriche per scenario (non per replica, salvo le prime tre repliche di ogni scenario), coperture, riepilogo delle tolleranze,
  ricevute `FREEZE_P10A.json`, `RUN_RECEIPT_P10A.json`.

## 8. Ordine

Revisione di Codex di questa bozza fino ad ACCETTO → codice, selftest, prova a secco, timing (un processo) → revisione del codice fino ad
ACCETTO → congelamento (ricevuta, semi registrati, copia congelata `docs/PROTOCOL_EQ8_P10A.md`, via permanente di Gianluca dopo l'ACCETTO)
→ corsa → riconteggi indipendenti di Claude e di Codex → testo (programma della nota § 35.3, addendum datato a P7 e P8), rivisto da Codex.

## 9. Revisione di Claude della proposta di Codex (modifiche recepite qui)

1. **Nessuna finestra notturna** (proposta § 11.4): la corsa parte appena congelata e con la macchina libera (Gianluca, 24/12: «togli le
   scadenze per le simulazioni e falle girare sempre»).
2. **Timing prima del congelamento** (proposta § 11.4 lo poneva dopo): il costo si scrive nel protocollo prima di congelare, come in A-L e
   A-T-V; le prove di timing usano solo verità sintetiche e i semi di controllo.
3. **Copertura di propagazione come controllo tecnico** (proposta § 8.3–8.4): resta nella tabella, ma un suo fallimento è un errore da
   diagnosticare, non una valutazione del filtro (gli intervalli sono costruiti e verificati sotto lo stesso scenario).
4. **Segno esplicitamente irrilevante per P10b/P10c** (proposta § 4): il test e la regione usano u² e v²; le colonne firmate servono all'eq.
   (15) e al confronto con S5.
5. **Lettura dei file di A con `usecols` e controllo d'accesso**: il selftest verifica che nessuna colonna di risposta (efficienza,
   tilt, segno di Hale) venga letta; `eq8_a_bayes.hmi_levels()` non si chiama (legge C2 per intero).
6. **Semi:** intervallo verificato libero; ogni riga registra (base, r, j, e); prova a secco fuori registro.
