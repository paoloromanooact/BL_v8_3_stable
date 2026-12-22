# Equazione (8), fit di dinamo M-AQ con legge delle osservazioni estesa — chiusura secondaria, diversa dalla nota (CONGELATO, rev. 3)

**CONGELATO il 22/12/2026, rev. 3** (Claude e Codex). Testo identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_D_MAQ_DRAFT.md`),
salvo questa intestazione; non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in
`docs/SEED_REGISTRY.md`; ricevuta `results/EQ8_D_MAQ/FREEZE_MAQ.json`. Codex: ACCETTO al giro 2 sul protocollo e al giro 4 sul
codice e sulla sequenza di congelamento (`reviews/AUTONOMA_20261222/RISPOSTA_CODEX_MAQ_CODICE_R4.txt`), deroga della quarta
notte approvata.

**Rev. 3 (dal giro 1 di Codex sul codice, `reviews/AUTONOMA_20261222/RISPOSTA_CODEX_MAQ_CODICE_R1.txt`):** (a) **riserva
incompleta:** se la sequenza di Sobol non ha 4 punti ammissibili successivi entro le 1024 estrazioni, la riserva usa quelli
che ci sono e il fit registra «riserva incompleta» (contata per famiglia); (b) **criterio congiunto, statistiche costanti:**
la costanza si decide sui valori (tutti i valori definiti uguali), non su una deviazione standard numerica; il driver della
bozza M-AQ originaria ereditava un difetto (200 repliche uguali a 0,03 davano sd ≈ 10⁻¹⁸ > 0 e il valore identico era
rifiutato): corretto in una copia locale del criterio e del riepilogo di D1b, i driver congelati non cambiano; (c) il
regime «ciclo limite stabile» non richiede un'ampiezza minima (solo l'accordo entro l'1% dei massimi deterministici);
(d) la prova a secco usa semi propri anche per l'ammissibilità (90_699_000) e per il pareggiamento (90_698_000 + j);
(e) un punto sigma già divergente prima dell'integrazione rende la verosimiglianza non finita (penalità). **D0, degenerazioni
(giro 2 di Codex sul codice):** sullo stesso record il massimo in q e in r non si sposta con l'ampiezza delle discrepanze
lunghe di b e di a; quello in σ sì, con la discrepanza lunga di a (s_u,a = 0,4: σ da 0,25 a 0,20 nel record M1, da 0,30 a
0,20 nel record M2): σ e s_u,a sono parzialmente degeneri (dichiarato; nessuno dei due si pubblica).

**Rev. 2** (giro 2 di Codex: ACCETTO): recepiti gli 8 punti del MODIFICO di Codex al giro 1 (`reviews/AUTONOMA_20261222/RISPOSTA_CODEX_MAQ_PROT_R1.txt`):
(1) κ accettati, subordinati al recupero sintetico e alla diagnosi dei bordi (D0); (2) D0 verifica anche le degenerazioni
delle discrepanze lunghe con q e r, sensibilità senza discrepanze lunghe (§ 8); (3) diagnosi della curtosi corretta e meno
categorica (§ 4.3: la miscela fra blocchi ne spiega circa metà); (4) rumore integrato accettato con il confronto D0;
(5) D0 verifica i due regimi e il caso marginale μ = λ; (6) **semi spostati a 44_700_000–44_799_999** (il blocco 44_5…, pur
libero nel registro, era stato usato nella prova a secco della bozza M-AQ originaria `/tmp/eq8_d_dry1`); (7) D2: con potenza
insufficiente o non valutabile l'esito è «non decidibile per potenza» anche con Λ oltre soglia; (8) D3 riscritto per esteso;
in D1b una rilevazione conta solo con fit stabili con entrambi i semi. Inoltre (Claude, dal selftest): griglia **logaritmica**
di q nel pareggiamento d'ampiezza (§ 6, D1b).

Giro 2 di Codex: **ACCETTO** (`reviews/AUTONOMA_20261222/RISPOSTA_CODEX_MAQ_PROT_R2.txt`), con una precisazione redazionale
sul regime marginale, recepita (§ 6, D1).

**Rev. 1** (Claude, sessione autonoma del 22/12/2026). Compito:
`reviews/AUTONOMA_20261222/COMPITO.md`. Gianluca (22/12): «fai il modello alternativo M-AQ revisionandoti mutuamente con
codex e poi eseguilo. e poi puoi fare il fit anche con questo modello»; scelta per M-AQ: **«Legge estesa»** della legge delle
osservazioni. Base: §§ 0–9 di `docs/PROTOCOL_EQ8_D_DYNAMO_DRAFT.md` (rev. 7; M-AQ come chiusura secondaria) con le lezioni
di D-L (`docs/PROTOCOL_EQ8_D_L.md`, rev. 6) e i punti del MODIFICO R5 di Codex su M-AQ
(`reviews/AUTONOMA_20261221/RISPOSTA_CODEX_D_R5.txt`). Dove contrasta con la bozza rev. 7, vale questo testo.

**Non cieco e post hoc (dichiarato).** Il protocollo è scritto **dopo** D1 di D-L (programma § 29: modello inadeguato,
discrepanze soprattutto nelle innovazioni del poloidale), **dopo** il pilota sulla scala degli errori
(`reviews/AUTONOMA_20261222/pilota_scala_errori.py` e `.out`: al fit M1 di D-L, scalando gli sd d'osservazione, ℓ sale da
−3325 a ≈ −3010, l'autocorrelazione a 1 CR delle innovazioni di a scende da 0,41 a 0,07, ma la curtosi cresce) e dopo
un'analisi descrittiva della curtosi per blocco (`reviews/AUTONOMA_20261222/curtosi_per_blocco.py` e `.out`, § 4.3). La
forma della legge delle osservazioni è stata quindi scelta **guardando le innovazioni osservate di D-L**. Nessun fit
osservato di M-AQ è stato fatto prima del congelamento. Nessun esito di questo protocollo è confermativo.

## 0. Punti della nota, domanda, stato

- **Punti:** § 1, eq. (1)–(2); § 2, eq. (4), χ = τ ∂ₜB_φ; § 3, eq. (8) nelle due forme e τ; § 12. M-AQ **non** applica le
  eq. (1)–(2) alla sorgente BL (questo lo fa D-L): satura l'eccitazione netta di un oscillatore ridotto (§ 1). È una chiusura
  **diversa dalla nota**, riportata accanto a D-L e mai al posto suo; non è un punto della nota (estensione dichiarata,
  programma § 27.1).
- **Domanda:** nella serie accoppiata toroidale (b, √SSN firmato) e poloidale (a, flusso polare) 1874–2026, una famiglia
  M-AQ adeguata, con una legge delle osservazioni che lascia liberi la scala degli errori e la loro persistenza, preferisce la
  saturazione che dipende anche dalla velocità di variazione (forma 2) rispetto a quella di sola ampiezza (forma 1)? Con quale
  potenza? τ globale è identificabile?
- **SIGNED solo come dato** (osservazione di b), mai per calibrare; le scale poloidali esterne non si ritoccano (audit di
  Codex, bozza rev. 7 § 3). I fattori κ del § 4 scalano gli **errori** d'osservazione, non le scale della serie.
- **SINDy resta separato:** si riusano solo la definizione del modello M-AQ con decadimento (S25, emendamento A1), i limiti a
  priori di S25 come limiti del dominio e σ_b = 1,503 di S36 come scala di riferimento di κ_b.

## 1. Modello e chiusura (dichiarata)

In anni; a = flusso polare (10²² Mx, scala HMI), b = toroidale (√SSN firmato), v = ḃ:

```
db = v dt
dv = [ −kΩ b + (μ/D − λ) v ] dt + Ω σ dW
M1 (forma 1):  D = 1 + q b²
M2 (forma 2):  D = 1 + q b² + r v²,   r = q τ²
a  = v / Ω   (cioè ḃ = Ω a)
```

k, Ω > 0; μ, λ, q, r, σ ≥ 0. M2 con r = 0 coincide con M1. τ = √(r/q) solo dove q è separato da zero (D3).

- **Chiusura (bozza rev. 7 § 1):** forma normale; al terzo ordine b̈ = −kΩ b + (μ − λ) ḃ − μ q b² ḃ − μ r ḃ³ (Van der Pol in
  M1, termine di Rayleigh in più in M2). Nel caso deterministico un Rayleigh in b equivale a un Van der Pol in ḃ ∝ a:
  l'informazione che distingue le forme sta nella forma d'onda congiunta di a e b e nella variabilità da ciclo a ciclo. Una
  preferenza per M2 **non** identifica il quenching dinamico della sorgente BL delle eq. (1)–(2); τ di M-AQ è un parametro
  efficace globale.
- **Convenzione di segno (lezione di D-L):** nei dati ḃ = +Ω a (ramo SINDy MWO S0–S25; D-L rev. 4). In M-AQ a = v/Ω ha
  già questo segno; il selftest verifica su un record sintetico che la correlazione fra a annuale e ḃ annuale sia positiva
  (> 0,3) e che la statistica `coup_corr_a_bdot` dei dati sintetici abbia lo stesso segno di quella attesa.
- **Teoria lineare:** a b piccolo b̈ = −kΩ b + (μ − λ) ḃ; crescita (μ − λ)/2, periodo magnetico 2π/√(kΩ − (μ − λ)²/4). Con
  μ > λ instabilità oscillatoria saturata dal quenching (ciclo limite, da verificare); con μ ≤ λ oscillazioni smorzate
  sostenute dal rumore. Entrambi i regimi sono ammessi e dichiarati (§ 6).

## 2. Dominio, coordinate, ammissibilità, degenerazioni

- **Limiti (S25 e bozza rev. 7):** k ∈ [0,02; 0,12]; μ ∈ [0; 0,5]; Ω ∈ [1,2; 2,0]; σ ∈ [0; 0,6]; λ ∈ [0; 0,5];
  q ∈ [0; 0,12]; r ∈ [0; 2]. Limiti della legge delle osservazioni al § 4.
- **Coordinate del fit (lezione di D-L):** logaritmiche per i parametri strettamente positivi (k, Ω, tempi OU, κ), lineari
  per quelli con bordo nullo raggiungibile (μ, λ, σ, q, r, ampiezze OU), così che i bordi nulli si raggiungano e si
  registrino.
- **Ammissibilità di un punto (deterministica e riproducibile, lezione di D-L):** simulazione deterministica di 300 anni da
  (b, v) = (5, 0) più 1000 anni con rumore generato con il **seme fisso 44_799_000** (lo stesso per ogni punto e in ogni
  chiamata, passo 0,01 anni), senza divergenza (|b| > 200 o |v| > 200); periodo magnetico dominante di b (massimo del
  periodogramma sugli ultimi 1000 anni) fra 16 e 30 anni; deviazione standard di b fra 3 e 30. L'ammissibilità dipende solo
  dai parametri dinamici (k, μ, Ω, σ, λ, q, r). Si controlla **alle partenze e al punto d'arrivo**, non dentro la funzione
  obiettivo (con la penalità discontinua L-BFGS-B si ferma dopo poche iterazioni: D-L rev. 4).
- **Degenerazione armonica (bozza rev. 7 § 2, verificata da Codex):** su un'orbita armonica 1 + q(b² + τ²v²) = C + q(1 −
  τ²ω²) b²; per τω < 1 lo stesso μ/D si ottiene con un modello statico. Le alternative di D1b hanno quindi **ampiezza
  pareggiata** (§ 6).
- **Degenerazioni della legge estesa (da guardare in D0):** κ contro le ampiezze delle discrepanze brevi (una OU con tempo
  breve è quasi bianca alla cadenza di una CR); discrepanze lunghe contro σ, q **e r** (variabilità d'ampiezza e di velocità
  da ciclo a ciclo: una discrepanza lunga su b può imitare parte della differenza fra le due forme).
  Profili unidimensionali sul sintetico, dichiarati; un parametro non vincolato si dichiara e non si pubblica (nessuno dei
  parametri d'osservazione si pubblica).

## 3. Dati

Come la bozza rev. 7 § 3 (audit di Codex, impronte verificate al congelamento; stesse impronte della ricevuta D-L): b da
`SIGNED_CR_FINAL` (CR 275–2312, 2038 CR); a dalle facole F2 (1907–1966, 58 anni) e dalla serie poloidale per SINDy (CR
1516–2312, 787 CR; 10 CR interpolate escluse); errori esterni σ_a,i, fattori di scala c_j per blocco strumentale (S27) e
σ_b = 1,503 come lì. Il codice importa dati, blocchi e criterio congiunto dal driver M-AQ originario
(`scripts/eq8_d_dynamo.py`, **non modificato**, impronta nella ricevuta).

## 4. Legge delle osservazioni estesa (scelta di Gianluca)

```
b_obs = b + u_b + w_b + e_b,                  e_b ~ N(0, κ_b² σ_b²)
a_obs = c_j v/Ω + u_a + w_a + e_a,            e_a ~ N(0, κ_g(i)² σ_a,i²)
```

### 4.1 Fattori di scala degli errori (κ)

- **κ_b** scala σ_b = 1,503 (S36). **κ_g per gruppo d'osservazione di a**, un fattore per **blocco strumentale S27 con almeno
  50 osservazioni**: HMI (216), MDI (180), MWO_b0 (120, ciclo 20), MWO_b1 (115), MWO_b2 (127), facole (58). I blocchi piccoli
  condividono il κ di un blocco dello stesso strumento o della stessa epoca: MWO_b3 (3 osservazioni) → κ di MWO_b2 (stesso
  strumento, adiacente); riempimento WSO (26) → κ di MWO_b1 (stessa epoca; è la stessa regola di S27 per la sua s_j).
  Sette κ in tutto, uguali in M1 e M2.
- **Limiti:** κ ∈ [0,05; 4] (coordinata logaritmica). κ = 1 riproduce gli errori esterni. Le facole hanno il proprio κ
  perché i loro errori sono costruiti diversamente (σ = √[(k_F F_se)² + s_res²]).
- I κ scalano solo la componente bianca e_a, e_b; i fattori c_j (scale dei blocchi, N(1, s_j²)) restano come nella bozza
  rev. 7, marginalizzati come stati statici.

### 4.2 Discrepanze: due scale di tempo

- u_b, u_a: discrepanze OU **lunghe**, tempo ℓ ∈ [0,5; 6] anni (allargato dal [0,05; 3] della bozza rev. 7: in D1 di D-L
  λ_a era al bordo superiore 3 anni); w_b, w_a: discrepanze OU **brevi**, tempo ℓ ∈ [0,02; 0,5] anni (persistenza a scala di
  CR dell'errore, come chiesto nel compito; in D1 di D-L le innovazioni avevano autocorrelazione a 1 CR 0,28 per b e 0,41
  per a). Gli intervalli disgiunti evitano lo scambio delle etichette.
- Ampiezze (deviazione standard stazionaria): s_u,b, s_w,b ∈ [0; 3]; s_u,a, s_w,a ∈ [0; 0,5] (come la bozza rev. 7).
- Tutte stimate, uguali in M1 e M2; discretizzate esattamente; stato stazionario all'inizio.
- **Parametri liberi:** M1: 6 dinamici (k, μ, Ω, σ, λ, q) + 8 delle discrepanze + 7 κ = 21; M2: 22 (con r).

### 4.3 Curtosi delle innovazioni di a (affrontata esplicitamente; descrittivo, dichiarato, non cieco)

- **Osservazione** (`curtosi_per_blocco.out`, innovazioni del filtro D-L al fit M1 di D1): la curtosi in eccesso delle
  innovazioni di a messe insieme è 4,1, mentre **dentro ciascun blocco** è fra −0,7 e 2,7 (HMI −0,1; MDI 1,9; MWO_b0 2,7;
  MWO_b1 1,3; MWO_b2 −0,7; facole −0,6). La deviazione standard delle innovazioni cambia molto fra blocchi (HMI 0,37; MDI 0,54;
  MWO_b1–b2 ≈ 0,55; MWO_b0 1,04; facole 1,12). **Due origini, di peso simile** (conto di Codex, giro 1): una miscela gaussiana
  con le medie e le varianze osservate per blocco dà una curtosi in eccesso ≈ 2,0 contro 4,1 osservata (≈ 2,6 contro 7,6 con
  κ_a = 0,35); il resto viene da **code pesanti dentro alcuni blocchi** (MWO_b0, 1967–1976, e MDI). Con un solo κ_a comune
  (pilota, κ_a = 0,35) la differenza fra blocchi aumenta e così la curtosi (7,6; dodici |z| > 3,5: nove in MWO_b0, due in
  MWO_b1, uno in MDI).
- **Rimedio compatibile con il filtro, parziale:** i κ per blocco del § 4.1 (varianze diverse per blocco, filtro di Kalman
  invariato) tolgono la parte dovuta alla miscela, non le code dentro i blocchi. Una legge a code pesanti (t di Student) non è
  compatibile con il filtro di Kalman e non si usa. È quindi possibile che la curtosi di a renda M1 inadeguato anche con la
  legge estesa: l'esito si accetta com'è.
- **Il criterio d'adeguatezza non cambia:** la curtosi delle innovazioni di a resta nel criterio congiunto, calcolata su
  **tutte** le osservazioni di a insieme, come in D-L; nessuna statistica si toglie. Le curtosi e le deviazioni standard
  delle innovazioni **per blocco** si riportano accanto in D1, solo come descrizione.

### 4.4 Filtro

- **Stato:** (b, v, u_b, w_b, u_a, w_a, c_j): 6 + J componenti (J = 7).
- **Inizializzazione:** b ~ N(b_obs,1, κ_b²σ_b² + 10²); v ~ N(0, 5²); discrepanze stazionarie; c_j ~ N(1, s_j²).
- **Propagazione:** filtro di Kalman unscented; Heun sui punti sigma con passo ≤ 0,02 anni; OU discretizzati esattamente.
  **Rumore di processo (lezione di D-L):** alla fine di ogni intervallo Δ fra eventi si aggiunge la covarianza del rumore
  integrato, Var v += Ω²σ²Δ, Cov(b, v) += Ω²σ²Δ²/2, Var b += Ω²σ²Δ³/3 (additiva, lineare); il codice conserva la variante «a
  ogni passo» (nuovi punti sigma a ogni passo di integrazione) e D0 la confronta su 6 record sintetici con le
  verosimiglianze ai parametri veri di M1 e M2 (dichiarato; la soglia di Λ è calibrata con lo stesso filtro).
- **Quasi-verosimiglianza:** approssimazione; la soglia di Λ si calibra simulando e rifittando con lo stesso filtro, e il
  livello si verifica anche in due nulli perturbati (D1b). Verifica locale, dichiarata.

## 5. Ottimizzazione e regole numeriche (lezioni di D-L)

- L-BFGS-B nel cubo unitario delle coordinate del § 2; ftol 1e-10, gtol 1e-6, al più 500 iterazioni, poi **un riavvio** dal
  punto d'arrivo; durante l'ottimizzazione la penalità 10¹⁰ si applica solo a verosimiglianze non finite e traiettorie
  divergenti del filtro (|b| > 200 o |v| > 200 in un punto sigma).
- **Partenze:** 4 punti di Sobol (seme fisso) tenuti solo se **ammissibili** (§ 2); i non ammissibili si sostituiscono con i
  successivi della stessa sequenza fino a 4 (al più 1024 estrazioni, poi «fit fallito»); per M2 anche l'ottimo di M1 con
  r = 0 (così ℓ₂ ≥ ℓ₁ a meno dell'ottimizzatore).
- **Convergenza di una partenza:** successo dichiarato al riavvio, punto d'arrivo ammissibile, verosimiglianza finita,
  nessuna penalità attiva; altrimenti la partenza non converge e si conta (punti d'arrivo non ammissibili contati a parte).
- **Ripartenze strutturate (D-L rev. 6, adattate):** dopo le partenze di Sobol (e, per M2, l'ottimo di M1), due ripartenze
  dal miglior punto con le discrepanze brevi in due modi fissati, gli altri parametri invariati:
  (s_w,a, ℓ_w,a, s_w,b, ℓ_w,b) = (0,05; 0,05; 0,5; 0,05) e (0,15; 0,2; 1,0; 0,2). La stabilità si giudica su tutte le
  partenze.
- **Fit riuscito** se almeno una partenza converge; **stabile** se le due migliori partenze convergenti distano al più 0,5
  di log-verosimiglianza; se non lo è, **riserva:** i 4 punti ammissibili successivi della stessa sequenza di Sobol, e la
  stabilità si giudica su tutte (ricorso registrato; con meno di 4 punti disponibili entro 1024 estrazioni, «riserva
  incompleta», rev. 3). Stessa regola per i record osservati e simulati.
- **Limiti per famiglia:** più del 5% di record con fit fallito → «non calibrato»; più del 10% di instabili → «non calibrato
  (metodo instabile)»; più del 5% di simulazioni divergenti (anche dopo il seme di riserva offset + 500 + r) → famiglia
  «irrealizzabile» (per D1 e per i nulli: «non calibrato»).
- **Λ = 2(ℓ₂ − ℓ₁):** Λ < −1 è un fallimento dell'ottimizzazione di M2 e conta fra i fit falliti; −1 ≤ Λ < 0 si pone a 0 e
  si conta.
- **Simulatore:** Heun stocastico con passo ≤ 0,01 anni, transitorio deterministico di 300 anni da (b, v) = (5, 0) e 100
  anni con rumore, poi gli istanti delle osservazioni; discrepanze u e w dal loro stato stazionario; c_j estratti una volta
  per record; rumori bianchi d'osservazione con gli sd **scalati dai κ** del parametro.

## 6. Tappe

**D0 — codice e verifiche (prima del congelamento, solo sintetici).** Selftest: M1 = M2 con r = 0 (verosimiglianze
identiche); riproducibilità; passo dimezzato (entro 0,5); verità meglio di punti sbagliati; coordinate andata e ritorno;
segno (§ 1); teoria lineare contro simulazione lineare (periodo e crescita); regole di D1b su righe sintetiche (percorso di
stabilità compreso); pareggiamento d'ampiezza entro l'1%; criterio congiunto (casi limite del MODIFICO R5 di Codex: soglia
NaN o ∞ → «non calibrato», uguaglianza esatta delle costanti con la stessa esclusione nel leave-one-out, limite del 5% delle
divergenze, potenza solo da famiglie calibrate e con fit riusciti). Verifiche D0: **cicli limite** stabili con μ > λ e
oscillazioni sostenute dal rumore con μ ≤ λ; **rumore di processo** a fine intervallo contro a ogni passo (6 record);
**recupero** dei parametri, κ compresi, e di Λ su due record da M1 e due da M2 (τ = 3 anni, ampiezza pareggiata) sulla griglia
osservativa, con κ diversi da 1 nella verità (κ_b = 0,8; κ per blocco fra 0,3 e 1,5), con la diagnosi dei bordi toccati;
**profili** unidimensionali delle degenerazioni del § 2, comprese le discrepanze lunghe contro q e r (profili di ℓ in q e
in r con la discrepanza lunga di b a zero e a valori crescenti); i due regimi (μ > λ, μ < λ) e il caso marginale μ = λ
(nessuna crescita lineare: né ciclo limite né decadimento, regime dichiarato come tale); confronto descrittivo con un filtro a particelle bootstrap (4000 particelle, tre semi, cinque record);
costo per coppia di fit in parallelo; **prova a secco completa** su risposta sintetica fuori da `results/` (D1 ridotto, D1b
ridotto eseguito anche se il piccolo D1 non passa), semi fuori registro. Se D1 + D1b superano tre notti (≈ 45 h su 14
processi), i numeri di repliche si rivedono con Codex prima del congelamento.

**D0 come eseguito (rev. 3, solo sintetici, `/tmp/eq8_maq_d0`, dichiarato).** Selftest superato. *Regimi:* μ > λ ciclo
limite stabile (anche con q alto e in M2 con τ = 3 anni), μ < λ oscillazioni smorzate sostenute dal rumore (ammissibili con
σ = 0,45, non ammissibili con σ = 0,05: sd di b 0,50), μ = λ «marginale». *Rumore di processo* a fine intervallo contro a
ogni passo, 6 record ai parametri veri: |Δℓ| ≤ 0,0687 ai parametri di M1 e ≤ 0,1221 a quelli di M2, |Δ(2Δℓ)| ≤ 0,30
(dichiarato; la soglia di Λ è calibrata con lo stesso filtro). *Profili e degenerazioni:* sezioni centrate sui valori veri per q, r, σ, μ, κ_b, κ_MWO0 e le discrepanze; sullo
stesso record il massimo in q e in r non si sposta con le discrepanze lunghe; σ e s_u,a parzialmente degeneri (sopra).
*Recupero* (2 record M1, 2 record M2 con τ = 3 anni pareggiato; tutti i fit stabili, nessuna riserva): nei record M1 Λ ≈ 0
(3·10⁻⁵ e 4·10⁻⁷); μ e λ non identificati separatamente (μ al bordo 0,5, λ ≈ 0,43, μ − λ ≈ 0,06 contro 0,066 vero); in un
record κ_b va verso il bordo 0,05 con una discrepanza breve di b quasi bianca (ℓ = 0,03 anni) che ne prende il posto
(degenerazione κ – discrepanze brevi del § 2); κ_HMI poco vincolato. Nei record M2 Λ = 5,0 e 5,6; r̂ = 0,011 contro 0,009
vero in un record, nell'altro il fit di M2 va sul ramo q = 0, r = 1,65 (lontano dal vero). **In entrambi i record M2
q̂ = 0**, anche in quello con r̂ vicino al vero: τ = √(r/q) non è finito e in D3 sarebbe «τ non identificabile» (giro 3 di
Codex). *Filtro a particelle* (4000 particelle, tre semi, cinque record): dispersione fra semi fino a 220 unità di
log-verosimiglianza (gli errori di HMI scalati sono piccoli): confronto solo descrittivo, senza criterio. *Costo misurato:*
verosimiglianza 7 ms; nella prova a secco (13 processi) un fit di M1 ≈ 10 min e una coppia M1/M2 ≈ 30 min. Con i numeri di
repliche del § 6 (invariati: ridurre a 100 i record delle verifiche di livello renderebbe il limite di Wilson del 10%
superabile solo con meno del 5% di rifiuti osservati) D1 ≈ 2,5 h e D1b ≈ 43 h più i rifit di stabilità delle alternative
sopra soglia (≤ 14 h): **≈ 45–60 h, quattro notti** (18:00–08:55) con la ripresa per chiave, oltre il tetto di tre notti
del § 6: **deroga dichiarata, da approvare con Codex prima del congelamento.** *Prova a secco* (`/tmp/eq8_maq_dry1`, semi
fuori registro): vedi la ricevuta.

**D1 — adeguatezza di M1 (prima tappa osservativa).** Fit osservato di M1; statistiche come in D-L e nella bozza rev. 7
(innovazioni standardizzate di b e di a: deviazione standard, autocorrelazioni a 1, 2, 6, 13 CR, curtosi; semicicli di b
lisciata su 13 CR: media e deviazione standard dei massimi, durata, rapporto salita/discesa, correlazione massimo–salita;
accoppiamento a–b su griglia annuale: rapporto delle deviazioni standard, correlazione fra a e ḃ annuali, ritardo di massima
correlazione fra −6 e +6 anni); 200 record da M1 stimato, **rifittati**; criterio congiunto Z = max|z| con soglia
leave-one-out al 95% e le regole della bozza rev. 6–7 (statistiche non definite, varianza nulla, «non calibrato» con soglia
non finita o meno di 20 repliche). **Regime** al parametro stimato (ciclo limite stabile se μ > λ e il massimo di |b|
deterministico coincide entro l'1% in due finestre successive di 500 anni; «oscillazioni smorzate sostenute dal rumore» se
μ < λ; «marginale» se μ = λ entro 10⁻⁹ — marginalità lineare: a ampiezza finita può restare uno smorzamento non lineare
(Codex, giro 2); altrimenti «ciclo limite non verificato»). Descrittivi accanto: sd e curtosi delle innovazioni di a per blocco, κ
stimati. **D1 procede a D1b solo se** M1 è adeguato, la tappa è calibrata (fit falliti ≤ 5%, instabili ≤ 10%, divergenze
≤ 5%, criterio calibrato) e il fit osservato di M1 è stabile. Altrimenti esito «modello inadeguato» o «non calibrato» e stop.

**D1b — calibrazione e potenza (come D-L rev. 6).** Nullo: 200 record da M1 stimato, fit di M1 e M2, Λ* = quantile 95%;
verifica su 200 record indipendenti (Wilson superiore ≤ 10%) e in due nulli perturbati (parametri dei rifit di D1 con q̂ al
10° e al 90° percentile, scelti sui rifit ordinati per indice). Verifica del criterio d'adeguatezza sui nulli di verifica
(tasso di rifiuto con Wilson; «troppo severo» / «inefficace» dichiarati). **Alternative ad ampiezza pareggiata:** M2 con τ =
1, 2, 3, 5 anni; tutti i parametri tranne q restano quelli di M1 stimato (κ e discrepanze compresi); r = qτ²; q su [0; q_max],
q_max = min(0,12; 2/τ²), tale che la deviazione standard di b su 10 000 anni simulati (seme fisso 44_798_000 + j, lo stesso
per ogni q della ricerca e per il nullo) coincida con quella del nullo entro l'1%: griglia di 41 nodi **equispaziati in
log q su [10⁻⁴ q_max; q_max]** (in M-AQ i q sono dell'ordine di 10⁻³, molto sotto q_max = 0,12: una griglia lineare avanza a
passi di 0,003 e il primo nodo q = 0 con μ > λ diverge; differenza dichiarata rispetto a D-L), coppia di nodi consecutivi
ammissibili con q più piccolo che racchiude il bersaglio, bisezione in log q (≤ 30 passi); punto medio non ammissibile o
nessuna soluzione entro l'1% → «irrealizzabile». **δ*** = r v*²/(1 + q b*² + r v*²) con b* = mediana di |b| e v* = 90°
percentile di |ḃ| nella simulazione lunga del nullo. 100 record per alternativa; criterio di potenza: Wilson inferiore ≥ 80%
all'alternativa con il τ più piccolo che dà δ* ≥ 20% (se nessuna, quella con δ* massimo, dichiarato). **Potenza dell'intera
sequenza** (M1 adeguato, Λ > Λ*, M2 adeguato con la regola approssimata, Λ stabile col seme di Sobol 44_790_001: fit di M1 e
di M2 stabili con **entrambi** i semi e |Λ₁ − Λ₂| ≤ 0,5) sul numero
**programmato** di record (fit falliti e divergenze contano come non rilevazioni; decide il verdetto); quella sui soli fit
riusciti si riporta. Potenza solo su famiglie calibrate; «potenza non valutabile» se tutte irrealizzabili. Famiglie
(nulli perturbati, alternative) calcolate una volta e salvate in `D1B_FAMILIES.json`.

**D2 — confronto osservato (una volta, seconda ricevuta).** Solo se D1 e le verifiche di livello di D1b sono superati. Fit
di M2 sui dati (anche dall'ottimo di M1 con r = 0), Λ_obs; stabilità con il seme di Sobol 44_790_001 (fit di M1 e M2 stabili
con entrambi i semi e |Λ₁ − Λ₂| ≤ 0,5, altrimenti «instabile», nessun verdetto); D2b (adeguatezza di M2, 100 record) se
Λ_obs > Λ*. Letture: «dipendenza dal tasso rilevata nella famiglia M-AQ (legge estesa)» (Λ_obs > Λ* stabile, M2 adeguato,
potenza adeguata); «Λ oltre soglia, M2 inadeguato»; «non rilevata» (Λ_obs ≤ Λ* con potenza adeguata); **con potenza
insufficiente o non valutabile l'esito è «non decidibile per potenza», anche con Λ_obs oltre soglia**, senza verdetto e senza
D3. AIC e BIC descrittivi.

**D3 — τ, solo se D2 dà «rilevata» (terza ricevuta).** Profilo su τ ∈ {0; 0,25; 0,5; 1; 2; 3; 5; 8} anni (r = qτ², tutti
gli altri parametri riottimizzati, legge delle osservazioni compresa; τ = 0 è M1), più il caso limite **q = 0** (solo r),
**calibrato come un nodo della griglia** (100 record dal fit osservato vincolato a q = 0). **Soglia calibrata lungo la
griglia:** per ciascun nodo 100 record indipendenti simulati da M2 al parametro osservato vincolato a quel nodo; soglia =
quantile 95% della differenza di profilo al valore vero. **Copertura dopo la selezione:** record simulati dal fit osservato
di M2 vincolato al nodo più vicino a τ̂ in scala logaritmica, tenuti solo se superano **tutti** i criteri di D2 (M1 adeguato,
Λ > Λ* stabile, M2 adeguato con la regola approssimata, fit stabili), a lotti di 100 fino a 400 finché i selezionati sono
almeno 50 (altrimenti «τ non identificabile, copertura non verificabile»); **copertura** ≥ 90% con Wilson inferiore ≥ 80%;
**precisione** (estremo superiore/inferiore dell'insieme) ≤ 3. **Troncamento:** un insieme che tocca τ = 0, q = 0 o r = 2
si registra come troncato e τ non si pubblica. **τ fuori griglia:** massimo del profilo a τ = 8 anni o al caso q = 0 →
«τ non identificabile». **q = r = 0** all'ottimo di M2: τ indefinito (incompatibile con «rilevata»). τ si pubblica solo se
copertura e precisione sono verificate e l'insieme è interno alla griglia; altrimenti «τ non identificabile» con l'insieme
e δ*. Semi 44_760_000 + 1000·g + r, copertura 44_770_000 + r.

**Se D1 non passa** (indicazione di Gianluca del 22/12, fuori protocollo): il fit osservato di M1/M2 si può fare solo come
**deviazione esplorativa** con un documento separato scritto e rivisto da Codex **prima** della corsa, con le regole di
lettura di D-L (`docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md`): esiti del protocollo invariati, Λ non è un test, τ non si
pubblica. Non è parte di questo protocollo e non ne cambia gli esiti.

## 7. Esiti

(i) dipendenza dal tasso rilevata con test calibrato in una famiglia adeguata; (ii) non rilevata con potenza misurata;
(iii) non decidibile per potenza; (iv) non calibrato; (v) modello inadeguato. τ separatamente. Ogni esito è condizionato alla
chiusura M-AQ e alla legge delle osservazioni estesa, dichiara il regime, è **post hoc e non cieco** (§ intestazione) e si
riporta accanto a D-L come chiusura diversa dalla nota. Una legge delle osservazioni più flessibile può rendere adeguato il
modello assorbendo nelle discrepanze parte della dinamica: la potenza misurata in D1b ne tiene conto; l'adeguatezza di M1 non
è una prova della chiusura M-AQ.

## 8. Sensibilità (descrittive, dopo il primario; nessuna soglia del primario vale qui)

Un solo κ per tutti i magnetogrammi (più κ delle facole); senza discrepanze brevi; **senza discrepanze lunghe**; finestra dal
1907; campionamento annuale.

## 9. Semi, codice, ricevute, costi

- **Semi 44_700_000–44_799_999** (rev. 2, proposta di Codex: libero in `docs/SEED_REGISTRY.md` il 22/12; il blocco
  44_500_000–44_599_999 previsto dalla bozza rev. 7 non si usa perché impiegato nella prova a secco della bozza originaria;
  si registra al congelamento): D1 44_700_000 + r; nullo 44_710_000 + r; verifica 44_720_000 + r; nulli perturbati
  44_725_000 + r e 44_727_000 + r; alternative 44_730_000 + 1000·j + r; D2b 44_750_000 + r; D3 44_760_000 + 1000·g + r;
  copertura 44_770_000 + r; Sobol 44_790_000 (stabilità 44_790_001); rumore lungo del pareggiamento 44_798_000 + j;
  ammissibilità 44_799_000; riserva per divergenza offset + 500 + r. Prove a secco: 90_580_000–90_699_999, fuori registro.
- **Codice in file nuovi:** `scripts/eq8_maq_filter.c` (filtro e simulatori) e `scripts/eq8_maq_dynamo.py` (driver);
  `scripts/eq8_d_dynamo.py`, `scripts/eq8_d_filter.c` e `scripts/eq8_dl_*` **non si modificano** (le loro impronte sono
  nella ricevuta di D-L). Tre ricevute (D1–D1b; D2–D2b; D3) come D-L; nessun Λ osservato prima della seconda.
- **Corse lunghe solo fra le 18:00 e le 08:55** come unità systemd (`MemoryMax=12G`, `MemorySwapMax=0`), con ripresa per
  chiave su più notti (righe troncate scartate, record rifatto con lo stesso seme); di giorno solo prove brevi. Riconteggi
  indipendenti di Codex e di Claude dopo ogni tappa osservativa.
- Prodotti in `results/EQ8_D_MAQ/`.

## 10. Limiti

Un solo Sole, circa 13 cicli; poloidale prima del 1967 annuale e indiretto; b è un proxy da macchie; chiusura fenomenologica
diversa dalla nota; legge delle osservazioni scelta dopo aver visto le innovazioni di D-L (non cieca); filtro approssimato;
dati già visti; molti parametri d'osservazione (15), non pubblicati.
