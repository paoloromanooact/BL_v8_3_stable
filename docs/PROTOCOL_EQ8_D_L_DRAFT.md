# Equazione (8), fit di dinamo D-L — le eq. (1)–(2) della nota sulla sorgente BL (BOZZA rev. 3)

**Rev. 3:** recepiti i 4 punti di `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_R3.txt` (limiti individuali di α₀ e ω,
partenze ammissibili, bisezione limitata e non monotona, τ fuori griglia e q = r = 0).

**Rev. 2:** recepiti gli 8 punti di Codex (`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_R2.txt`): limite singolare q = 0,
stabilità del ciclo limite, segno della degenerazione armonica, ammissibilità deterministica, inizializzazione della catena
in M2, bordi nulli e vincolo α₀ω nell'ottimizzazione, pareggiamento d'ampiezza riproducibile, letture di D2–D3.

Bozza di Claude, 21/12/2026 pomeriggio, protocollo autonomo come chiesto da Codex
(`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_R1.txt`, 10 punti, tutti recepiti). Programma §§ 27–27.1. Gianluca: «quello che
volevi fare lo puoi fare va bene, però dobbiamo attenerci anche a quello presente nella nota». Il fit di dinamo **non è un
punto della nota**: è un'estensione dichiarata, costruita in modo che il quenching sia **letteralmente** quello delle eq.
(1)–(2). Le regole numeriche, di adeguatezza, calibrazione e potenza riprendono quelle già concordate con Codex per M-AQ
(`docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md`, rev. 6), riscritte qui per D-L. M-AQ resta una chiusura secondaria separata.

## 0. Punti della nota, domanda, stato

- **Punti:** § 1, eq. (1)–(2); § 2, eq. (4), χ = τ ∂ₜB_φ; § 3, eq. (5) (T = ±√SSN) ed eq. (8) nelle due forme; § 12.
- **Domanda:** nella serie accoppiata toroidale (b, √SSN firmato) e poloidale (a, flusso polare) 1874–2026, un modello
  ridotto di Babcock–Leighton adeguato preferisce la sorgente con α_eff dell'eq. (2) rispetto a quella dell'eq. (1)? Con
  quale potenza? τ è identificabile?
- **Post hoc:** le serie sono già state usate nel ramo SINDy del repository MWO e in C lungo. Nessun esito è confermativo.
- **SIGNED solo come dato** (osservazione di b), mai per calibrare; scale poloidali esterne non ritoccate (audit di Codex
  già fatto per M-AQ, valido qui).

## 1. Modello D-L

In anni; a = flusso polare (10²² Mx, scala HMI); b = toroidale nelle unità di √SSN firmato.

```
s(t)   = α_eff(t) · b(t)                         sorgente BL generata all'emersione (eq. 3, 9 della nota)
da/dt  = s_d(t) − a/τ_a + σ ξ(t)                 la sorgente arriva ai poli con il ritardo di trasporto T_BL
db/dt  = −ω a_d(t) − b/τ_b                       effetto Ω: il poloidale ritardato di T_Ω genera il toroidale
M1 (eq. 1):  α_eff = α₀ / (1 + B_φ²),               B_φ ≡ √q · b
M2 (eq. 2):  α_eff = α₀ / (1 + B_φ² + χ²),          χ ≡ √r · ḃ = τ ∂ₜB_φ  (r = q τ², eq. 4)
```

- **Dove agisce il ritardo (punto 2 di Codex):** il quenching si valuta **all'emersione**, con b e ḃ dello stesso istante,
  come nella nota (ε_BL dipende da T(t) e τṪ(t), eq. 8). È la sorgente **già generata** s(t) che viaggia verso i poli: s_d è
  l'uscita di una catena di ritardo applicata a s, non a b. SSN osserva b all'emersione, senza ritardo (eq. 5).
- **ḃ senza derivate dei dati:** ḃ = −ω a_d − b/τ_b dall'equazione del modello, valutata sullo stato.
- **Ritardi come catene lineari** (ritardo distribuito Erlang di media T e forma n, per restare nel filtro di Kalman):
  x₁' = (n/T)(x_in − x₁), …, x_n' = (n/T)(x_{n−1} − x_n). Catena della sorgente: ingresso s, uscita s_d, media T_BL. Catena
  del poloidale: ingresso a, uscita a_d, media T_Ω. **n = 4** nel primario; n = 8 in sensibilità.
- **Rumore:** σ ξ additivo sulla sorgente che arriva ai poli (fluttuazioni del meccanismo BL, come nei modelli ridotti
  stocastici). Nessun rumore su b.
- **Parametri:** α₀, ω, τ_a, τ_b, T_BL, T_Ω > 0; q, r ≥ 0; σ ≥ 0. M2 con r = 0 coincide con M1.
- **Limite singolare q = 0, r > 0:** il quenching è solo dinamico e τ = √(r/q) non è finito. È ammesso nel fit (bordo del
  dominio) ma, se l'ottimo di M2 cade lì, τ è «non finito / non identificabile» e la lettura lo dichiara.
- **Condizione caratteristica** (linearizzazione a b piccolo, Codex):
  (s + 1/τ_a)(s + 1/τ_b)(1 + s T_BL/n)ⁿ(1 + s T_Ω/n)ⁿ + α₀ω = 0. Sopra una soglia di α₀ω si ha un'instabilità oscillatoria e
  il quenching può saturarla in un ciclo limite (non è garantito: la stabilità del ciclo limite si verifica in D0 su
sintetici, § 5); sotto, oscillazioni smorzate sostenute dal rumore. Esempio di Codex: con
  decadimenti di 5 anni e ritardi di circa 2,15 anni la soglia è α₀ω ≈ 0,133 anni⁻². Entrambi i regimi sono ammessi e
  dichiarati in ogni esito.
- **Periodo:** b è firmata, quindi il periodo **magnetico completo** di b va fra 16 e 30 anni.
- **Ordini di grandezza** (solo per i limiti): con |b| ~ 12 e |a| ~ 1,5 si ha ω ~ 2–3 e α₀ ~ 0,03–0,05, α₀ω ~ 0,1.

## 2. Dominio, ammissibilità, degenerazioni

- **Limiti:** α₀ ∈ [0,003; 0,5]; ω ∈ [0,2; 30]; α₀ω ∈ [0,01; 2] anni⁻²; τ_a, τ_b ∈ [1; 30] anni; T_BL, T_Ω ∈ [0,5; 8] anni;
  q ∈ [0; 0,12]; r ∈ [0; 2]; σ ∈ [0; 1,5]. I limiti si **verificano** in D0 sui sintetici e si possono correggere con Codex
  **solo prima** del congelamento.
- **Ammissibilità di un punto del dominio (deterministica e riproducibile):** simulazione deterministica di 300 anni da
  (b, a) = (5, 0) più 1000 anni con rumore generato con il **seme fisso 44_699_000** (lo stesso per ogni punto e in ogni
  chiamata, passo 0,01 anni), senza divergenza (|b| > 200 o |a| > 50); periodo magnetico dominante di b (massimo del
  periodogramma sugli ultimi 1000 anni) fra 16 e 30 anni; deviazione standard di b fra 3 e 30. Fuori da questi criteri il punto non è ammissibile (penalità nel fit, esclusione
  nelle alternative).
- **Degenerazioni da verificare in D0 con profili** sui sintetici: guadagno α₀ω contro ritardi e decadimenti; σ contro q
  (il rumore e la saturazione regolano entrambi l'ampiezza); q contro r (degenerazione armonica, sotto). Si riportano i
  profili; un parametro non vincolato si dichiara e non si pubblica.
- **Degenerazione armonica:** su un'orbita armonica ḃ² = ω₀²(A² − b²), quindi 1 + q b² + r ḃ² = C + (q − r ω₀²) b², con C = 1 + r ω₀² A².
  Equivale a una forma 1 (con q' = (q − r ω₀²)/C ≥ 0) solo se q ≥ r ω₀²; se q < r ω₀² il termine in b² ha segno negativo e
  l'orbita armonica non è riproducibile da M1. Le due forme si distinguono per questo e per la variazione di ḃ a pari b fra
  cicli diversi e la forma d'onda congiunta di a e b. Per
  questo le alternative hanno ampiezza pareggiata (§ 5, D1b).

## 3. Dati

Come `docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md` § 3 (audit di Codex, impronte verificate al congelamento): b da
`SIGNED_CR_FINAL` (CR 275–2312, 2038 CR); a dalle facole F2 (1907–1966, 58 anni) e dalla serie poloidale per SINDy
(CR 1516–2312, 787 CR; 10 CR interpolate escluse); errori, fattori di scala per blocco strumentale e σ_b = 1,503 come lì.

## 4. Legge delle osservazioni e filtro

```
b_obs = b + u_b + e_b,          e_b ~ N(0, σ_b²)
a_obs = c_j · a + u_a + e_a,    e_a ~ N(0, σ_a,i²)
```

- u_b, u_a: discrepanze OU stimate, uguali in M1 e M2 (limiti come M-AQ); c_j: fattori di scala per blocco come stati statici
  aumentati, N(1, s_j²), marginalizzati.
- **Stato:** (a, b, x_s,1…x_s,n, x_a,1…x_a,n, u_b, u_a, c_j): 2 + 2n + 2 + J componenti.
- **Inizializzazione:** b ~ N(b_obs,1, σ_b² + 10²); a ~ N(a_obs,1 se disponibile altrimenti 0, 1,5²); catene in equilibrio
  sul loro ingresso iniziale, x_a,k = a₀ e x_s,k = s₀ = α_eff(b₀, ḃ₀) b₀ con ḃ₀ = −ω a₀ − b₀/τ_b (in M2 il denominatore
  comprende r ḃ₀²), varianze proprie 0,5² e 1,5², indipendenti; u
  stazionari; c_j ~ N(1, s_j²).
- **Propagazione:** filtro di Kalman unscented; integrazione di Heun sui punti sigma con passo ≤ 0,02 anni; il rumore di
  processo σ² Δt si aggiunge alla varianza di a a ogni passo (additivo, lineare); OU discretizzati esattamente.
- **Quasi-verosimiglianza:** il filtro è un'approssimazione e può alterare livello e potenza; la soglia di Λ si calibra
  simulando e rifittando con lo stesso filtro, e il livello si verifica anche in due nulli perturbati (D1b). Verifica locale,
  dichiarata.
- **Ottimizzazione e regole numeriche:** come M-AQ (rev. 6 §§ 4–5): L-BFGS-B nel dominio del § 2, in coordinate logaritmiche
  per i parametri strettamente positivi e **lineari per q, r, σ** (così i bordi nulli q = 0, r = 0, σ = 0 sono raggiungibili e
  si registrano); il vincolo α₀ω ∈ [0,01; 2] si impone parametrizzando con log(α₀ω) e log(α₀) invece di (α₀, ω); i limiti
  individuali α₀ ∈ [0,003; 0,5] e ω ∈ [0,2; 30] si impongono con i limiti di log(α₀) e con il vincolo
  log(α₀ω) − log(α₀) ∈ [log 0,2; log 30], realizzato come penalità quadratica 10⁶·(violazione)² aggiunta alla funzione
  obiettivo (a ottimo, una violazione residua > 10⁻⁶ rende la partenza non convergente);
- **partenze:** 8 punti di Sobol (seme fisso) nel dominio, tenuti solo se **ammissibili** (§ 2); i non ammissibili si scartano
  e si sostituiscono con i successivi punti della stessa sequenza fino a 8 (al più 64 tentativi, poi «fit fallito»).
  **Una partenza che termina su un punto penalizzato** (penalità attiva, non ammissibile o verosimiglianza non finita) **non
  è convergente**; 8 partenze di Sobol più, per M2, l'ottimo di M1 con r = 0; ftol 1e-10, gtol 1e-6, 500 iterazioni
  e un riavvio; convergenza solo con successo dichiarato al riavvio; penalità 10¹⁰ per verosimiglianze non finite, traiettorie
  divergenti o punti non ammissibili; fit riuscito, stabile (0,5 di log-verosimiglianza fra le due migliori partenze),
  instabile; limiti del 5% di fit falliti e del 10% di instabili per famiglia; Λ < 0 numerico posto a 0 e contato.
- **Simulatore:** Heun stocastico con passo ≤ 0,01 anni, transitorio deterministico di 300 anni e 100 anni con rumore, poi
  gli istanti delle osservazioni; divergenze contate e sostituite con il seme di riserva (offset + 500 + r), oltre il 5%
  famiglia «irrealizzabile».

## 5. Tappe

**D0 — codice e verifiche (prima del congelamento).** Filtro C esteso a stato di dimensione variabile. Selftest: M1 = M2
con r = 0 (verosimiglianze identiche); riproducibilità; passo dimezzato (log-verosimiglianza entro 0,5); radici della
condizione caratteristica contro la simulazione lineare (periodo e crescita); **cicli limite stabili** sopra soglia e
**oscillazioni sostenute dal rumore** sotto soglia, verificati su sintetici; recupero dei parametri e Λ su due record da M1 e
due da M2 (τ = 3 anni, ampiezza pareggiata) sulla griglia osservativa; **profili** delle degenerazioni del § 2; confronto
descrittivo con un filtro a particelle bootstrap (4000 particelle, tre semi, cinque record); costo per fit; prova a secco
completa su risposta sintetica fuori da `results/`. Se D1 + D1b superano 12 ore su 14 processi, i numeri di repliche si
rivedono con Codex prima del congelamento.

**D1 — adeguatezza di M1 (prima tappa osservativa).** Come M-AQ rev. 6 D1: innovazioni standardizzate di b e a (deviazione
standard, autocorrelazioni a 1, 2, 6, 13 CR, curtosi), statistiche dei semicicli di b lisciata su 13 CR (massimi, durata,
salita, rapporto salita/discesa, correlazione massimo–salita), accoppiamento a–b su griglia annuale (rapporto delle
deviazioni standard, correlazione fra a e ḃ annuali, ritardo di massima correlazione fra −6 e +6 anni); 200 record da M1
rifittati; criterio congiunto Z = max|z| con soglia leave-one-out al 95%; regole per statistiche non definite, varianza
nulla, «non calibrato»; verifica del tasso di rifiuto sui nulli di D1b. M1 inadeguato → esito «modello inadeguato» e stop.

**D1b — calibrazione e potenza, rifatte per D-L.**
- Nullo: 200 record da M1 stimato, fit di M1 e M2, Λ = 2(ℓ₂ − ℓ₁), Λ* = quantile 95%; verifica su 200 record indipendenti
  (limite superiore di Wilson ≤ 10%) e in due nulli perturbati (q̂ al 10° e 90° percentile dei rifit di D1).
- **Alternative ad ampiezza pareggiata anche nel regime stocastico:** M2 con τ = 1, 2, 3, 5 anni. Tutti i parametri tranne q
  restano quelli di M1 stimato (α₀, ω, τ_a, τ_b, T_BL, T_Ω, σ, discrepanze, scale); r = q τ²; q si sceglie su
  [0; q_max], q_max = min(0,12; 2/τ²) (così r ≤ 2), in modo che la deviazione standard di b su 10 000 anni simulati (seme fisso 44_698_000 + j, lo stesso per ogni q
  della ricerca) coincida con quella del nullo (stessa definizione e stesso seme) entro l'1%. **Ricerca:** griglia di 41
  valori di q equispaziati su [0; q_max]; i valori divergenti o non ammissibili si scartano; fra le coppie di nodi
  consecutivi ammissibili che racchiudono il bersaglio si prende quella con q più piccolo e la si raffina per bisezione
  (al più 30 passi); con ampiezza non monotona l'eventuale seconda soluzione si registra ma non si usa. Senza coppia che
  racchiuda il bersaglio, o senza soluzione entro l'1%: alternativa «irrealizzabile».
- **δ* definito con le grandezze all'emersione:** δ* = r ḃ*² / (1 + q b*² + r ḃ*²), con b* = mediana di |b| e ḃ* = 90°
  percentile di |ḃ| nella simulazione lunga del nullo. È il calo relativo di α_eff dovuto al termine dinamico.
- 100 record per alternativa; **criterio di potenza:** limite inferiore di Wilson ≥ 80% all'alternativa con il τ più piccolo
  che dà δ* ≥ 20% (se nessuna, a quella con δ* massimo, dichiarato); alternative irrealizzabili escluse e riportate; potenza
  solo su famiglie calibrate; «potenza non valutabile» se tutte irrealizzabili. **Potenza dell'intera sequenza:** M1
  adeguato, Λ > Λ*, M2 adeguato (approssimato come in M-AQ) e Λ stabile.

**D2 — confronto osservato (una volta, seconda ricevuta).** Fit di M2 sui dati e Λ_obs solo se D1 e le verifiche di livello
di D1b sono superati. **Con potenza insufficiente o non valutabile** Λ_obs si calcola e si riporta come «non decidibile per
potenza», senza verdetto e senza D3;
stabilità di Λ_obs con 8 nuove partenze; adeguatezza di M2 (D2b, 100 record) se Λ_obs > Λ*. Letture: «dipendenza dal tasso
della sorgente BL rilevata nella famiglia D-L»; «Λ oltre soglia, M2 inadeguato»; «non rilevata» con potenza adeguata; «non
decidibile per potenza». BIC e AIC descrittivi.

**D3 — τ (O3), solo se D2 dà «rilevata» (terza ricevuta).** Profilo su τ ∈ {0; 0,25; 0,5; 1; 2; 3; 5; 8} anni con **tutti gli
altri parametri riottimizzati, ritardi e decadimenti compresi**, più il caso q = 0; soglia calibrata lungo la griglia (100
record per nodo); copertura dopo la selezione: record simulati dal fit osservato di M2 vincolato al nodo più vicino a τ̂ (scala
logaritmica), tenuti solo se superano tutti i criteri di D2, a lotti di 100 fino a 400 finché i selezionati sono almeno 50
(altrimenti «τ non identificabile, copertura non verificabile»); copertura ≥ 90% (Wilson ≥ 80%) e precisione (estremo
superiore/inferiore) ≤ 3. **Profili troncati:** un insieme che tocca τ = 0, q = 0 o r = 2 si registra come troncato e τ non si
pubblica. **τ fuori griglia:** se il massimo del profilo è a τ = 8 anni o al caso q = 0 (τ non finito), τ̂ è «fuori
griglia»: copertura non verificabile, «τ non identificabile». **q = r = 0** all'ottimo di M2: nessun quenching e τ
indefinito; non può accadere con «rilevata» (Λ_obs = 0), e in D3 un nodo vincolato che converge a q = r = 0 si registra. τ pubblicato solo se copertura e precisione sono verificate e l'insieme è interno alla griglia; altrimenti «τ non
identificabile» con l'insieme e δ*. **Sensibilità di τ a n = 8.**

## 6. Esiti

(i) dipendenza dal tasso della sorgente BL rilevata con test calibrato in una famiglia adeguata; (ii) non rilevata con
potenza misurata; (iii) non decidibile per potenza; (iv) non calibrato; (v) modello inadeguato. τ separatamente. Ogni esito
è condizionato al modello D-L (ritardi a catena, decadimenti lineari, rumore additivo sulla sorgente), dichiara il regime
(ciclo limite o rumore) ed è post hoc. M-AQ, se eseguito, si riporta accanto come chiusura diversa dalla nota.

## 7. Sensibilità (descrittive, dopo il primario)

n = 8; senza discrepanze OU; finestra dal 1907; campionamento annuale.

## 8. Semi, codice, ricevute

- Semi: **44_600_000–44_699_999** (da verificare libero e registrare): D1 44_600_000 + r; nullo 44_610_000 + r, verifica
  44_620_000 + r, nulli perturbati 44_625_000 + r e 44_627_000 + r; alternative 44_630_000 + 1000·j + r; D2b 44_650_000 + r;
  D3 44_660_000 + 1000·g + r, copertura 44_670_000 + r; Sobol 44_690_000 (stabilità 44_690_001). Prove a secco fuori registro.
- Codice: filtro in C (`scripts/eq8_d_filter.c` esteso), driver Python; tre ricevute (D1–D1b; D2–D2b; D3) come M-AQ.
- Corse lunghe fra le 18:00 e le 09:00 come unità systemd. Riconteggi indipendenti di Codex e di Claude dopo ogni tappa
  osservativa.

## 9. Limiti

Un solo Sole, circa 13 cicli; poloidale prima del 1967 annuale e indiretto; b è un proxy da macchie; ritardi distribuiti
invece che discreti; filtro approssimato; dati già visti.
