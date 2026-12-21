# Equazione (8), fit di dinamo D-L — le eq. (1)–(2) della nota sulla sorgente BL (CONGELATO, rev. 6)

**CONGELATO il 21/12/2026, rev. 6** (Claude e Codex; ACCETTO di Codex al quarto giro sul codice e sul protocollo,
`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_CODICE_R4.txt`, dopo MODIFICO ai giri 1–3; rev. 3 accettata per
l'implementazione in `RISPOSTA_CODEX_D_L_R4.txt`). Testo identico alla bozza rev. 6 (`docs/PROTOCOL_EQ8_D_L_DRAFT.md`),
salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in
`docs/SEED_REGISTRY.md`. Estensione dichiarata della nota (programma § 27.1), non uno dei suoi punti.

**Rev. 6 (Claude, 21/12 sera, dopo la prova a secco `/tmp/eq8_dl_dry3` col codice rev. 5; al round 2 Codex aveva dato
MODIFICO minore, recepito; al round 3 ha approvato la regola 12 con correzioni operative, recepite):** (12) **ripartenze strutturate.** Nella prova a secco 7 coppie di calibrazione
su 21 erano instabili anche con la riserva. Diagnosi su un record (cal:9, M1, 6 partenze): 5 partenze finiscono a
ℓ = −3790,40 con la discrepanza OU di a spenta (s_a = 0, λ_a non identificato), una sola trova l'ottimo migliore
ℓ = −3787,92 con s_a ≈ 0,06 e λ_a al bordo inferiore (discrepanza quasi bianca): il bacino di quel modo è piccolo e la
regola «due partenze entro 0,5» lo segna instabile. In M2 (cal:4) le 4 partenze di Sobol concordano entro 0,03 e
l'instabilità viene dall'ottimo di M1 in quel modo. Regola: dopo le partenze di Sobol (e, per M2, l'ottimo di M1), due
ripartenze dal miglior punto con (s_a, λ_a) = (0,05; 0,05) e (0,15; 0,10), gli altri parametri invariati; la stabilità si
giudica su tutte le partenze; poi l'eventuale riserva del punto 11. Stessa regola per i record osservati e simulati.
(13) **Costo misurato in parallelo:** 11,7 min per coppia di fit in media su 14 processi (20 coppie col codice rev. 6;
≈ 6 min da sola), quindi D1 + D1b ≈ 18–20 h su 14 processi: la corsa occupa due notti (18:00–08:55) con la ripresa per chiave; i numeri di repliche restano
quelli della rev. 3.

**Rev. 5 (Claude, 21/12 sera):** recepiti i 10 punti di `reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_L_CODICE_R1.txt` e una
regola nuova emersa dalla prova a secco. (1) ḃ₀ = +ω a₀ − b₀/τ_b nell'inizializzazione (§ 4). (2) **Rumore di processo:** si
aggiunge σ²·Δ alla varianza di a una volta alla fine di ogni intervallo fra eventi (Δ ≤ 0,075 anni), non a ogni passo di
integrazione; il codice conserva la variante «a ogni passo» (nuovi punti sigma e σ²h a ogni passo, ≈ 3 volte più lenta) e
D0 la confronta su 6 record sintetici, con verosimiglianze valutate ai parametri veri fissati di M1 e M2 (senza rifit): ℓ
cambia di 0,2–0,7, 2Δℓ fra M2 e M1 di al più 0,09 (dichiarato; la soglia di Λ è
calibrata con lo stesso filtro). (3) **Λ < −1** (M2, che parte anche dall'ottimo di M1, finisce chiaramente sotto M1) è un
fallimento dell'ottimizzazione e si conta fra i fit falliti; −1 ≤ Λ < 0 si pone a 0 e si conta. (4) D0 completato: verifica
del tasso di crescita lineare oltre al periodo, caso sotto soglia ammissibile, caso M2 con τ = 3 anni corretto, quattro
recuperi. (5) **Regime al parametro stimato** (D1): ciclo limite stabile se il modo lineare cresce e il massimo di |b|
deterministico coincide entro l'1% in due finestre successive di 500 anni; «oscillazioni smorzate sostenute dal rumore» se il
modo decresce; altrimenti «ciclo limite non verificato». D1 procede a D1b solo se, oltre ad adeguatezza e calibrazione, il fit osservato di M1 è
stabile (dopo l'eventuale riserva del punto 11); i rifit di stabilità di D1b registrano riserva, partenze fallite e Λ
negativo (R2 di Codex). (6) **Potenza:** riportata sui record con fit riuscito e
sull'intera procedura programmata (record falliti o divergenti contano come non rilevazioni); **il verdetto usa l'intera
procedura**; si conservano i conteggi delle partenze fallite e dei punti d'arrivo non ammissibili. (7) **Ripresa:** famiglie
(nulli perturbati, alternative) calcolate una volta, salvate in `D1B_FAMILIES.json` e riutilizzate; nulli perturbati scelti
sui rifit di D1 ordinati per indice; riepiloghi scritti in modo atomico. (8) Prova a secco con 20 record di calibrazione
(soglia finita) e prova sintetica mirata delle regole di D1b, percorso di stabilità compreso. (9) Prova a secco con semi
fuori registro (90_470_000 + scarto); intervallo D-L 44_600_000–44_699_999 registrato al congelamento in
`docs/SEED_REGISTRY.md`. (10) Impronta del driver M-AQ prima di D-L: `scripts/eq8_d_dynamo.py` SHA-256 `89109a1b…72d5`,
invariato rispetto al commit `d71bac0`; la ricevuta D-L ne registra l'impronta. **(11) Partenze di riserva:** nella prova a
secco 4 fit di M1 su 20 risultavano instabili con 4 partenze (limite del 10%); se un fit non è stabile, si aggiungono i
successivi 4 punti ammissibili della stessa sequenza di Sobol e la stabilità si giudica su tutte le partenze; stessa regola
per i record osservati e simulati; il ricorso alla riserva si registra.

**Rev. 4 (Claude, sessione autonoma del 21/12 sera, dopo la scrittura e le prime prove del codice; da rivedere con
Codex):** (a) **convenzione di segno** corretta (§ 1): nei dati ḃ = +Ω a e ȧ = −k b + … (ramo SINDy del repository MWO,
S0–S25, e M-AQ), quindi il modello si scrive con a → −a rispetto alla rev. 3; dinamica di b, condizione caratteristica e α₀ω
invariati; (b) **ammissibilità nel fit** (§ 4) controllata alle partenze e al punto d'arrivo, non dentro la funzione
obiettivo: con la penalità discontinua L-BFGS-B si ferma («ABNORMAL») dopo 2–3 iterazioni (prova del 21/12 su un record
sintetico); (c) **partenze:** 4 punti di Sobol ammissibili su al più 1024 estrazioni (ne sono ammissibili circa il 3%:
34 su 1024 nella prova; con 64 estrazioni se ne trovavano 3); (d) **costo** (§ 5): il disegno
rev. 3 costava ≈ 23 h su 14 processi, oltre le 12 h previste: con 4 partenze una coppia di fit costa ≈ 6 min e il disegno
**con i numeri di repliche della rev. 3, invariati,** costa ≈ 130 h di CPU (≈ 9–10 h su 14 processi) più le eventuali
verifiche di stabilità; corsa ripresa per chiave su più notti; (e) varianze iniziali delle catene esplicite (§ 4);
(f) profili di D0 come scansioni unidimensionali, filtro a particelle solo descrittivo e prova a secco ridotta, dichiarati
(§ 5).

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
da/dt  = −s_d(t) − a/τ_a + σ ξ(t)                la sorgente arriva ai poli con il ritardo di trasporto T_BL
db/dt  = +ω a_d(t) − b/τ_b                       effetto Ω: il poloidale ritardato di T_Ω genera il toroidale
M1 (eq. 1):  α_eff = α₀ / (1 + B_φ²),               B_φ ≡ √q · b
M2 (eq. 2):  α_eff = α₀ / (1 + B_φ² + χ²),          χ ≡ √r · ḃ = τ ∂ₜB_φ  (r = q τ², eq. 4)
```

- **Dove agisce il ritardo (punto 2 di Codex):** il quenching si valuta **all'emersione**, con b e ḃ dello stesso istante,
  come nella nota (ε_BL dipende da T(t) e τṪ(t), eq. 8). È la sorgente **già generata** s(t) che viaggia verso i poli: s_d è
  l'uscita di una catena di ritardo applicata a s, non a b. SSN osserva b all'emersione, senza ritardo (eq. 5).
- **ḃ senza derivate dei dati:** ḃ = ω a_d − b/τ_b dall'equazione del modello, valutata sullo stato.
- **Convenzione di segno (rev. 4):** nei dati ḃ = +Ω a e ȧ = −k b + … (ramo SINDy MWO S0–S25: «ḃ = Ω a robust»; M-AQ:
  a = ḃ/Ω). La rev. 3 (ȧ = +s_d, ḃ = −ω a_d con a_obs = c_j a) avrebbe avuto a di segno opposto ai dati; la rev. 4 è la rev. 3
  con a → −a: stesse orbite di b, stessa condizione caratteristica, α₀ω invariato, a_obs = c_j a. Il selftest verifica sul
  record sintetico la correlazione positiva fra a annuale e ḃ.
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
  sul loro ingresso iniziale, x_a,k = a₀ e x_s,k = s₀ = α_eff(b₀, ḃ₀) b₀ con ḃ₀ = +ω a₀ − b₀/τ_b (in M2 il denominatore
  comprende r ḃ₀²), varianze proprie 0,5² per gli stadi della sorgente e 1,5² (come a) per gli stadi del poloidale, indipendenti; u
  stazionari; c_j ~ N(1, s_j²).
- **Propagazione:** filtro di Kalman unscented; integrazione di Heun sui punti sigma con passo ≤ 0,02 anni; il rumore di
  processo σ² Δ si aggiunge alla varianza di a alla fine di ogni intervallo Δ fra eventi (additivo, lineare; rev. 5, con la
  verifica di D0 contro la variante a ogni passo); OU discretizzati esattamente.
- **Quasi-verosimiglianza:** il filtro è un'approssimazione e può alterare livello e potenza; la soglia di Λ si calibra
  simulando e rifittando con lo stesso filtro, e il livello si verifica anche in due nulli perturbati (D1b). Verifica locale,
  dichiarata.
- **Ottimizzazione e regole numeriche:** come M-AQ (rev. 6 §§ 4–5): L-BFGS-B nel dominio del § 2, in coordinate logaritmiche
  per i parametri strettamente positivi e **lineari per q, r, σ** (così i bordi nulli q = 0, r = 0, σ = 0 sono raggiungibili e
  si registrano); il vincolo α₀ω ∈ [0,01; 2] si impone parametrizzando con log(α₀ω) e log(α₀) invece di (α₀, ω); i limiti
  individuali α₀ ∈ [0,003; 0,5] e ω ∈ [0,2; 30] si impongono con i limiti di log(α₀) e con il vincolo
  log(α₀ω) − log(α₀) ∈ [log 0,2; log 30], realizzato come penalità quadratica 10⁶·(violazione)² aggiunta alla funzione
  obiettivo (a ottimo, una violazione residua > 10⁻⁶ rende la partenza non convergente);
- **partenze (rev. 4):** 4 punti di Sobol (seme fisso) nel dominio, tenuti solo se **ammissibili** (§ 2) e dentro i limiti
  individuali di ω; i non ammissibili si scartano e si sostituiscono con i successivi punti della stessa sequenza fino a 4
  (al più 1024 estrazioni, poi «fit fallito»). **Ammissibilità fuori dall'obiettivo (rev. 4):** durante l'ottimizzazione la
  penalità 10¹⁰ si applica solo a verosimiglianze non finite e traiettorie divergenti del filtro; l'ammissibilità si
  controlla al punto d'arrivo. **Una partenza che termina su un punto penalizzato** (penalità attiva, non ammissibile,
  violazione di ω > 10⁻⁶ o verosimiglianza non finita) **non è convergente** e si conta; 4 partenze di Sobol più, per M2,
  l'ottimo di M1 con r = 0; ftol 1e-10, gtol 1e-6, 500 iterazioni
  e un riavvio; convergenza solo con successo dichiarato al riavvio; fit riuscito, stabile (0,5 di log-verosimiglianza fra le due migliori partenze; dopo le due ripartenze strutturate della rev. 6;
  se non lo è, si aggiungono i 4 punti ammissibili successivi della stessa sequenza di Sobol e si giudica su tutte, rev. 5),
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
**D0 come eseguito (rev. 4, dichiarato):** i profili delle degenerazioni sono scansioni unidimensionali della
quasi-verosimiglianza su un record sintetico di M1 (gli altri parametri al vero), più i fit di recupero, che mostrano
direttamente le direzioni mal vincolate; profili con riottimizzazione completa non si fanno (costo). Il filtro a particelle
con 4000 particelle ha una dispersione fra semi dell'ordine di decine di unità di log-verosimiglianza su questo stato di
dimensione 10 + 2 + J: il confronto resta descrittivo, senza criterio. La prova a secco è ridotta (20 record in D1, 3 per
famiglia in D1b, D1b eseguito anche se il piccolo D1 non passa) e serve a esercitare tutte le fasi del codice. Costo
misurato: ≈ 6 min per coppia di fit con 4 partenze, quindi con i numeri di repliche sotto (invariati dalla rev. 3) D1 + D1b
≈ 9–10 h su 14 processi più le verifiche di stabilità delle alternative sopra soglia. **Corsa su più notti:** unità
systemd fra le 18:00 e le 08:55, ripresa per chiave (i record già scritti non si rifanno; una riga troncata dall'arresto si
scarta e il record si rifà con lo stesso seme).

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
  (al più 30 passi); con ampiezza non monotona l'eventuale seconda soluzione si registra ma non si usa. Un punto medio
  della bisezione non ammissibile o divergente rende l'alternativa «irrealizzabile» (rev. 4, registrato); la bisezione si
  ferma appena la deviazione standard è entro l'1% del bersaglio. Senza coppia che
  racchiuda il bersaglio, o senza soluzione entro l'1%: alternativa «irrealizzabile».
- **δ* definito con le grandezze all'emersione:** δ* = r ḃ*² / (1 + q b*² + r ḃ*²), con b* = mediana di |b| e ḃ* = 90°
  percentile di |ḃ| nella simulazione lunga del nullo. È il calo relativo di α_eff dovuto al termine dinamico.
- 100 record per alternativa; **criterio di potenza:** limite inferiore di Wilson ≥ 80% all'alternativa con il τ più piccolo
  che dà δ* ≥ 20% (se nessuna, a quella con δ* massimo, dichiarato); alternative irrealizzabili escluse e riportate; potenza
  solo su famiglie calibrate; «potenza non valutabile» se tutte irrealizzabili. **Potenza dell'intera sequenza:** M1
  adeguato, Λ > Λ*, M2 adeguato (approssimato come in M-AQ) e Λ stabile. La potenza si calcola sul numero programmato di record della famiglia (fit falliti e
  simulazioni divergenti anche col seme di riserva contano come non rilevazioni) e decide il verdetto; quella sui soli fit riusciti si riporta (rev. 5).

**D2 — confronto osservato (una volta, seconda ricevuta).** Fit di M2 sui dati e Λ_obs solo se D1 e le verifiche di livello
di D1b sono superati. **Con potenza insufficiente o non valutabile** Λ_obs si calcola e si riporta come «non decidibile per
potenza», senza verdetto e senza D3;
stabilità di Λ_obs con 4 nuove partenze (seme di Sobol 44_690_001); adeguatezza di M2 (D2b, 100 record) se Λ_obs > Λ*. Letture: «dipendenza dal tasso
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
