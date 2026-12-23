# Equazione (8), fit di dinamo D3-R — terza famiglia: dinamica D-L (eq. 1–2 della nota sulla sorgente BL), legge delle osservazioni estesa con errori a code pesanti

**CONGELATO il 23/12/2026, rev. 2** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_D3_CONGELAMENTO.txt`, dopo MODIFICO ai giri sulla scelta e sul codice, ACCETTO sulla preparazione, su D0 corretto e sui costi). Testo identico alla bozza rev. 2 (`docs/PROTOCOL_EQ8_D3_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in `docs/SEED_REGISTRY.md`.

**BOZZA rev. 2** (Claude, sessione autonoma del 22/12/2026 sera; rev. 2 dopo il MODIFICO di Codex al giro 2,
`reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_D3_SCELTA_R2.txt`), da rivedere con Codex fino ad ACCETTO; poi copia congelata
`docs/PROTOCOL_EQ8_D3.md`. Compito: `reviews/AUTONOMA_20261222_SERA/COMPITO.md`, passo 3. Scelta della famiglia:
`docs/EQ8_D3_SCELTA_FAMIGLIA.md`. Programma: `docs/PROGRAMMA_EQ8_NOTA_20261215.md` §§ 27.1, 29–31.

**Estensione dichiarata, non un punto della nota; nuova e separata** (programma § 31): non riapre gli esiti di D-L
(§ 29) e di M-AQ (§ 30), i cui codici, protocolli e ricevute restano invariati. **Post hoc e non cieco:** scritto dopo D1 di
D-L e di M-AQ, il pilota sulla scala degli errori e la curtosi per blocco.

## 0. Punti della nota, domanda, stato

- **Punti** (come D-L): § 1, eq. (1)–(2); § 2, eq. (4), χ = τ ∂ₜB_φ; § 3, eq. (5) (T = ±√SSN) ed eq. (8) nelle due forme; § 12.
- **Domanda:** nella serie accoppiata toroidale (b, √SSN firmato) e poloidale (a, flusso polare) 1874–2026, con una legge
  delle osservazioni che descrive scala, persistenza **e code** degli errori, un modello ridotto di Babcock–Leighton adeguato
  preferisce la sorgente con α_eff dell'eq. (2) rispetto a quella dell'eq. (1)? Con quale potenza? τ è identificabile?
- **Vincolo di Gianluca (§ 27.1):** chiusura letterale delle eq. (1)–(2) sulla sorgente BL, B_φ ↔ T = ±√SSN.
- **SIGNED solo come dato** (osservazione di b), mai per calibrare; repository MWO in sola lettura.

## 1. Modello (dinamica e chiusura di D-L rev. 6, invariate)

In anni; a = flusso polare (10²² Mx, scala HMI); b = toroidale nelle unità di √SSN firmato.

```
s(t)   = α_eff(t) · b(t)                         sorgente BL all'emersione (eq. 3, 9 della nota)
da/dt  = −s_d(t) − a/τ_a + σ ξ(t)                la sorgente arriva ai poli dopo la catena di ritardo T_BL
db/dt  = +ω a_d(t) − b/τ_b                       effetto Ω con il poloidale ritardato di T_Ω
M1 (eq. 1):  α_eff = α₀ / (1 + q b²)
M2 (eq. 2):  α_eff = α₀ / (1 + q b² + r ḃ²),     r = q τ²,  ḃ = ω a_d − b/τ_b dallo stato
```

Tutto come D-L rev. 6 §§ 1–2: quenching all'emersione con b e ḃ dello stesso istante; segno della rev. 4 (ḃ = +Ω a nei dati);
catene di Erlang con **n = 4**; rumore additivo sulla sorgente che arriva ai poli; limite singolare q = 0, r > 0 ammesso
(τ non finito); condizione caratteristica e regimi (ciclo limite / oscillazioni sostenute dal rumore) dichiarati; periodo
magnetico di b fra 16 e 30 anni; limiti α₀ ∈ [0,003; 0,5], ω ∈ [0,2; 30], α₀ω ∈ [0,01; 2] anni⁻², τ_a, τ_b ∈ [1; 30] anni,
T_BL, T_Ω ∈ [0,5; 8] anni, q ∈ [0; 0,12], r ∈ [0; 2], σ ∈ [0; 1,5]; ammissibilità deterministica (300 anni deterministici da
(b, a) = (5, 0) più 1000 anni con rumore a seme fisso **44_999_000**, nessuna divergenza, periodo dominante 16–30 anni, sd di b
3–30), controllata **alle partenze e al punto d'arrivo**; degenerazione armonica e alternative ad ampiezza pareggiata.

## 2. Dati

Come D-L e M-AQ (impronte della ricevuta, `scripts/eq8_d_dynamo.py` non modificato): b da `SIGNED_CR_FINAL` (CR 275–2312,
2038 CR); a dalle facole F2 (1907–1966, 58 anni) e dalla serie poloidale per SINDy (CR 1516–2312, 787 CR; 10 CR interpolate
escluse); errori esterni σ_a,i, fattori di scala c_j per blocco strumentale (S27), σ_b = 1,503.

## 3. Legge delle osservazioni (M-AQ rev. 3 § 4 più code pesanti)

```
b_obs = b + u_b + w_b + e_b,          e_b ~ (1 − π_b) N(0, κ_b² σ_b²) + π_b N(0, ν_b² κ_b² σ_b²)
a_obs = c_j · a + u_a + w_a + e_a,    e_a ~ (1 − π_a) N(0, κ_g(i)² σ_a,i²) + π_a N(0, ν_a² κ_g(i)² σ_a,i²)
```

- **κ (M-AQ § 4.1):** κ_b e un κ per blocco strumentale S27 con almeno 50 osservazioni (HMI, MDI, MWO_b0, MWO_b1 con il
  riempimento WSO, MWO_b2 con MWO_b3, facole); κ ∈ [0,05; 4], coordinata logaritmica.
- **Discrepanze (M-AQ § 4.2):** OU lunghe u (ℓ ∈ [0,5; 6] anni) e brevi w (ℓ ∈ [0,02; 0,5] anni) per b e per a; ampiezze
  s_u,b, s_w,b ∈ [0; 3], s_u,a, s_w,a ∈ [0; 0,5]; stazionarie all'inizio, discretizzate esattamente; c_j stati statici N(1, s_j²).
- **Nuovo: normale contaminata** sugli errori bianchi: π_b, π_a ∈ [0; 0,2] (coordinata lineare: il bordo π = 0, legge gaussiana
  di M-AQ, è raggiungibile e si registra) e ν_b, ν_a ∈ [1,5; 10] (fattore della deviazione standard, coordinata logaritmica).
  Un solo (π_a, ν_a) per tutte le osservazioni di a (la scala per blocco è nei κ). **Degenerazione dichiarata:** con π = 0, ν
  non è identificato; con ν vicino a 1,5 e π grande la miscela si confonde con un κ più grande.
- **Parametri liberi:** M1: 8 dinamici (α₀, ω, τ_a, τ_b, T_BL, T_Ω, q, σ) + 8 delle discrepanze + 7 κ + 4 di contaminazione =
  27; M2: 28 (con r). Uguali in M1 e M2 tutti tranne r.

## 4. Filtro e quasi-verosimiglianza

- **Stato:** (a, b, s₁…s₄, g₁…g₄, u_b, w_b, u_a, w_a, c_j): 2 + 8 + 4 + J = 21 componenti (J = 7).
- **Divergenza:** un punto sigma divergente (|b| > 200 o |a| > 50) **prima** dell'integrazione rende la verosimiglianza non
  finita (controllo di M-AQ rev. 3), come una traiettoria divergente durante l'integrazione.
- **Inizializzazione e propagazione:** come D-L rev. 6 § 4 (filtro di Kalman unscented, Heun sui punti sigma con passo
  ≤ 0,02 anni, rumore di processo σ²Δ aggiunto alla varianza di a alla fine di ogni intervallo fra eventi; la variante «a ogni
  passo» resta nel codice per D0); OU lunghe e brevi discretizzate esattamente.
- **Aggiornamento a due componenti con collasso (nuovo):** per ogni osservazione scalare con media predittiva ŷ, varianza
  predittiva dello stato P_yy, covarianza incrociata P_xy e varianza bianca R: S₁ = P_yy + R, S₂ = P_yy + ν²R; verosimiglianza
  predittiva (1 − π) N(ν̃; 0, S₁) + π N(ν̃; 0, S₂) con ν̃ = y − ŷ; pesi a posteriori w₁, w₂; aggiornamento di ciascuna
  componente e **collasso esatto dei momenti** in una gaussiana: x += P_xy ν̃ g, g = w₁/S₁ + w₂/S₂;
  P −= P_xy P_xyᵀ [g − ν̃²(w₁(1/S₁ − g)² + w₂(1/S₂ − g)²)]. Con π = 0 coincide con l'aggiornamento gaussiano di D-L/M-AQ.
- **Innovazioni standardizzate** (statistiche di D1): ν̃ / √((1 − π)S₁ + πS₂), varianza totale della miscela predittiva; i
  record simulati dal modello hanno le code del modello, quindi il criterio confronta osservato e simulato senza cambiare
  statistiche.
- **Quasi-verosimiglianza:** il filtro (unscented e collasso) è un'approssimazione; la soglia di Λ si calibra simulando e
  rifittando con lo stesso filtro, e il livello si verifica anche in due nulli perturbati (D1b).

## 5. Ottimizzazione e regole numeriche (lezioni di D-L rev. 6 e M-AQ rev. 3)

- L-BFGS-B nel cubo unitario: coordinate di D-L per la dinamica ((log α₀, log α₀ω), limiti individuali di ω con penalità
  quadratica 10⁶·violazione², violazione residua > 10⁻⁶ → partenza non convergente), di M-AQ per la legge delle osservazioni,
  § 3 per la contaminazione; ftol 1e-10, gtol 1e-6, 500 iterazioni e **un riavvio**; penalità 10¹⁰ solo per verosimiglianze
  non finite e traiettorie divergenti.
- **Partenze:** 4 punti di Sobol ammissibili (seme fisso; al più 1024 estrazioni, poi «fit fallito»); per M2 anche l'ottimo
  di M1 con r = 0. **Convergenza:** successo al riavvio, punto d'arrivo ammissibile, verosimiglianza finita, nessuna penalità
  attiva; punti d'arrivo non ammissibili contati a parte.
- **Ripartenze strutturate (M-AQ rev. 3):** due ripartenze dal miglior punto con le discrepanze brevi in due modi fissati,
  (s_w,a, ℓ_w,a, s_w,b, ℓ_w,b) = (0,05; 0,05; 0,5; 0,05) e (0,15; 0,2; 1,0; 0,2); stabilità giudicata su tutte le partenze.
- **Stabile** se le due migliori partenze convergenti distano ≤ 0,5 di log-verosimiglianza; altrimenti **riserva:** i 4 punti
  ammissibili successivi della stessa sequenza (con meno di 4 entro 1024 estrazioni, «riserva incompleta»).
- **Limiti per famiglia:** fit falliti > 5% → «non calibrato»; instabili > 10% → «non calibrato (metodo instabile)»;
  divergenze > 5% (anche col seme di riserva offset + 500 + r) → «irrealizzabile» (per D1 e i nulli: «non calibrato»).
- **Λ = 2(ℓ₂ − ℓ₁):** Λ < −1 è un fallimento dell'ottimizzazione di M2 (conta fra i falliti); −1 ≤ Λ < 0 si pone a 0 e si conta.
- **Simulatore:** Heun stocastico (passo ≤ 0,01 anni), 300 anni deterministici e 100 con rumore, poi gli istanti delle
  osservazioni; u e w stazionarie; c_j una volta per record; errori bianchi dalla **normale contaminata** con gli sd scalati
  dai κ (componente larga con probabilità π, deviazione standard ν volte quella di base).

## 6. Tappe

**D0 — codice e verifiche (prima del congelamento, solo sintetici).** Selftest: M1 = M2 con r = 0; riproducibilità; passo
dimezzato (entro 0,5); verità meglio di punti sbagliati (q, T_BL, κ_b, κ_HMI, (π_a, ν_a) = (0,2; 10), ν_b); con π = 0 la
verosimiglianza non dipende da ν; curtosi delle estrazioni contaminate contro la formula teorica; **collasso dei momenti**
confrontato con il calcolo diretto della miscela delle due gaussiane aggiornate (200 casi casuali, osservazioni anche a 6
deviazioni standard, casi con c < 0 compresi; errore massimo ≤ 10⁻⁹; richiesta di Codex); coordinate andata e ritorno; segno
(correlazione positiva fra a e ḃ annuali); lista delle statistiche identica a D-L/M-AQ; regole di D1b e casi limite del criterio
congiunto (test congelati di M-AQ); pareggiamento d'ampiezza entro l'1%. Verifiche D0: **regimi** (sopra e sotto soglia, M2 con
τ = 3 anni); **rumore di processo** a fine intervallo contro a ogni passo (6 record); **recupero** dei parametri e di Λ su due
record da M1 e due da M2 (τ = 3 anni, ampiezza pareggiata), con contaminazione nella verità (π = 0,05, ν = 3) e κ diversi da 1;
**profili** unidimensionali (q, r, σ, T_BL, κ_b fino al bordo 0,05, κ_MWO0, discrepanze, π_a, ν_a, π_b, ν_b) e
**degenerazioni** (profilo di π_b con κ_b = 0,05; 0,2; 0,4; 0,8; 1,6 e con s_w,b = 0; 0,8; 1,6; di π_a con κ_MWO0 = 0,75; 1,5; 3 e
con σ = 0,1; 0,2; 0,4; di ν_b con κ_b come sopra; π–ν per b e per a; **discrepanze lunghe contro q, r e σ** sullo stesso record,
per un record M1 e uno M2 con τ = 3 anni pareggiato, come in M-AQ: uno spostamento del massimo segnala la degenerazione,
descrittivo; attenzione a κ_b, al bordo inferiore in M-AQ); costo per coppia di fit; **prova a secco completa** fuori da
`results/` (D1 ridotto, D1b ridotto eseguito anche se il piccolo D1 non passa), semi fuori registro. Il confronto con un filtro
a particelle di D-L e M-AQ non si ripete (in M-AQ la dispersione fra semi era di centinaia di unità: solo descrittivo, nessun
criterio), dichiarato. **Costo:** se D1 + D1b superano quattro notti (18:00–08:55), i numeri di repliche si rivedono con Codex
prima del congelamento, motivando.

**D0 come eseguito (22/12, solo sintetici, `/tmp/eq8_d3_d0`, dichiarato).** Selftest superato (collasso dei momenti: errore
massimo 7·10⁻¹⁵, 7 casi con c < 0 su 200). *Regimi:* sopra soglia ciclo limite stabile (anche con q alto e in M2 con τ = 3
anni), sotto soglia oscillazioni smorzate sostenute dal rumore; i casi «q alto» e «sotto soglia» hanno periodo dominante 31,25
anni, fuori dall'intervallo d'ammissibilità (16–30 anni): non ammissibili, servono solo come controllo dei regimi. *Rumore di processo* a fine intervallo contro a ogni passo, 6
record: |Δℓ| ≤ 0,114, |Δ(2Δℓ)| ≤ 0,088. *Profili* centrati vicino ai valori veri (q 0,004 contro 0,005; σ 0,26 contro 0,2;
κ_b 0,85 contro 0,8; π_a 0,075 e π_b 0,05 contro 0,05; ν_a 3,9 e ν_b 3,1 contro 3). *Degenerazioni* (descrittive): π_b e ν_b
fortemente legati a κ_b (con κ_b ≤ 0,4 il massimo di π_b va al bordo 0,2; quello di ν_b va a 10 con κ_b ≤ 0,2 e a 4,91 con
κ_b = 0,4; con κ_b = 1,6 π_b va a 0); π e ν
legati fra loro (legge di miscela); π_a moderatamente legato a κ_MWO0 e a σ; le discrepanze lunghe non spostano il massimo in q
(0,004–0,005) e poco quello in r (0,043–0,051 contro 0,034 nel record M2); σ si sposta con le discrepanze (0,11–0,23). *Recupero*
(4 coppie, tutte stabili, nessuna riserva; 66–106 minuti per coppia con 6–14 processi attivi): nei record M1 Λ = 6,5 e 1,1 (la
soglia calibrata di D1b ne tiene conto) e **anche M1 simulato dà τ̂ finiti** (√(r̂/q̂) ≈ 3,0 e 1,7 anni); nei record M2 (τ = 3 anni pareggiato, r = 0,034, q = 0,0038) Λ = 2,8 e 2,4, r̂ = 0,030 e
0,047, q̂ = 0,0019 e 0,0068 (τ̂ ≈ 3,9 e 2,6 anni contro 3): **per l'eq. (8) un τ̂ finito non distingue da solo le due
forme; calibrazione (D1b) e copertura (D3) restano indispensabili**; contaminazione recuperata (π̂_a 0,02–0,08, π̂_b 0,02–0,06 contro 0,05); κ_HMI e κ_MDI sottostimati
(0,20 e 0,23 contro 0,3 e 0,5) in un record. *Costo:* verosimiglianza 26 ms (M-AQ 7 ms); fit di M1 21 minuti a macchina scarica e
≈ 36 sotto carico; coppia M1/M2 66–106 minuti. Con le repliche invariate D1 ≈ 9 h (una notte), D1b ≈ 95–115 h più i rifit di
stabilità (≈ 7–8 notti): **deroga approvata da Codex** (`reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_D3_COSTI.txt`): D1 una notte
con ripresa la sera dopo; D1b fino a 8 notti, solo se D1 passa; ricalcolo del costo dopo la prima notte di D1b, nuova revisione
con Codex se la previsione supera otto notti. *Prova a secco* (`/tmp/eq8_d3_dry1`, semi fuori registro, 22–23/12): D1 ridotto
(10 repliche) e D1b ridotto (nullo 10, verifica 2, perturbati 2 + 2, alternative 2 × 4, tutte realizzabili con δ* 0,06–0,48)
senza errori: tutti i fit riusciti e stabili, nessuna sostituzione né riserva; «non calibrato» atteso (meno di 20 repliche in
D1, soglia di Λ infinita con 10 nulli); un rifit di stabilità con il secondo seme di Sobol, eseguito a parte su alt0:0, è
riuscito e stabile (richiesta di Codex: con soglia infinita la prova a secco non esercita quel passaggio).

**D1 — adeguatezza di M1 (prima tappa osservativa).** Come D-L e M-AQ, **stesse statistiche, nessuna tolta**: innovazioni
standardizzate di b e di a (deviazione standard, autocorrelazioni a 1, 2, 6, 13 CR, curtosi, a con tutte le osservazioni
insieme); semicicli di b lisciata su 13 CR (media e deviazione standard dei massimi, durata, rapporto salita/discesa,
correlazione massimo–salita); accoppiamento a–b su griglia annuale (rapporto delle deviazioni standard, correlazione fra a e
ḃ annuali, ritardo di massima correlazione fra −6 e +6 anni); 200 record da M1 stimato, rifittati; criterio congiunto
Z = max|z| con soglia leave-one-out al 95% (versione di M-AQ rev. 3 con la correzione per le statistiche costanti); regole per
statistiche non definite e «non calibrato». **Regime** al parametro stimato (regola di D-L). Descrittivi accanto: sd e curtosi
delle innovazioni di a per blocco, κ, π, ν stimati. **D1 procede a D1b solo se** M1 è adeguato, la tappa è calibrata e il fit
osservato di M1 è **stabile**; altrimenti «modello inadeguato» o «non calibrato» e stop.

**D1b — calibrazione e potenza (come M-AQ rev. 3).** Nullo: 200 record da M1 stimato, fit di M1 e M2, Λ* = quantile 95%;
verifica su 200 record indipendenti (Wilson superiore ≤ 10%) e in due nulli perturbati (rifit di D1 con q̂ al 10° e 90°
percentile); verifica del criterio d'adeguatezza sui nulli di verifica. **Alternative ad ampiezza pareggiata:** M2 con τ = 1,
2, 3, 5 anni, tutti i parametri tranne q quelli di M1 stimato (legge delle osservazioni compresa); r = qτ²; q su
[10⁻⁴ q_max; q_max], q_max = min(0,12; 2/τ²), griglia di 41 nodi equispaziati in log q, coppia più piccola che racchiude il
bersaglio (sd di b su 10 000 anni, seme 44_998_000 + j, entro l'1%), bisezione in log q (≤ 30 passi), altrimenti
«irrealizzabile». **δ*** = r ḃ*²/(1 + q b*² + r ḃ*²) (b* mediana di |b|, ḃ* 90° percentile di |ḃ| nella simulazione lunga
del nullo). 100 record per alternativa; potenza dell'**intera sequenza** (M1 adeguato, Λ > Λ*, M2 adeguato, Λ stabile: fit
stabili con entrambi i semi di Sobol e |Λ₁ − Λ₂| ≤ 0,5) sul numero **programmato** di record; criterio Wilson inferiore ≥ 80%
all'alternativa con il τ più piccolo che dà δ* ≥ 20% (se nessuna, quella con δ* massimo). Famiglie salvate in
`D1B_FAMILIES.json`.

**D2, D2b, D3** come M-AQ rev. 3 § 6 (seconda e terza ricevuta, codice scritto e rivisto con Codex solo se D1b è superato).
D2 è ammesso se D1 e le verifiche di livello di D1b (nullo calibrato, verifica, due nulli perturbati) sono superati, **anche con
potenza insufficiente o non valutabile**: in quel caso Λ_obs si calcola e si riporta e l'esito resta «non decidibile per
potenza», senza verdetto e senza D3. Λ_obs con la stabilità a due semi; τ solo con profilo calibrato, copertura dopo la
selezione, precisione ≤ 3, insieme interno alla griglia; q = r = 0 → τ indefinito.

**Se D1 non passa** (come D-L e M-AQ): il fit osservato di M1/M2 si può fare solo come **deviazione esplorativa** dichiarata
prima della corsa (documento separato, script separato, ACCETTO di Codex): esiti del protocollo invariati, Λ non è un test, τ
non pubblicabile.

## 7. Esiti

(i) dipendenza dal tasso della sorgente BL rilevata con test calibrato in una famiglia adeguata; (ii) non rilevata con potenza
misurata; (iii) non decidibile per potenza; (iv) non calibrato; (v) modello inadeguato. τ separatamente. Ogni esito è
condizionato alla famiglia D3-R (dinamica D-L, legge delle osservazioni estesa a code pesanti), dichiara il regime, è post hoc
e non cieco. Una legge delle osservazioni più flessibile può rendere adeguato il modello assorbendo nelle discrepanze parte
della dinamica: la potenza misurata in D1b ne tiene conto; l'adeguatezza di M1 non è una prova delle eq. (1)–(2).

## 8. Sensibilità (descrittive, dopo il primario)

π = 0 (legge gaussiana, cioè la candidata A della scelta); **senza discrepanze lunghe** (importante per l'identificabilità del
quenching: una discrepanza lunga su b può imitare parte della differenza fra le due forme); senza discrepanze brevi; n = 8;
finestra dal 1907.

## 9. Semi, codice, ricevute, costi

- **Semi 44_900_000–44_999_999** (da verificare libero e registrare al congelamento): D1 44_900_000 + r; nullo 44_910_000 + r;
  verifica 44_920_000 + r; nulli perturbati 44_925_000 + r e 44_927_000 + r; alternative 44_930_000 + 1000·j + r; D2b
  44_950_000 + r; D3 44_960_000 + 1000·g + r; copertura 44_970_000 + r; Sobol 44_990_000 (stabilità 44_990_001); rumore lungo
  del pareggiamento 44_998_000 + j; ammissibilità 44_999_000; riserva per divergenza offset + 500 + r. Prove a secco e D0
  fuori registro: tappe ridotte 90_800_000–90_890_001 (stessa struttura, spostata), ammissibilità 90_899_000, pareggiamento
  90_898_000 + j, record di selftest e D0 90_895_000–90_895_311, estrazioni contaminate 90_895_900, collasso 90_895_901.
  Selftest, misure di costo e D0 (solo sintetici) usano anche i semi registrati di Sobol (44_990_000), d'ammissibilità
  (44_999_000) e di pareggiamento (44_998_000 + j) per il loro scopo; la prova a secco li sostituisce tutti.
- **Codice in file nuovi:** `scripts/eq8_d3_filter.c` (filtro e simulatori) e `scripts/eq8_d3_dynamo.py` (driver), che importa
  **senza modificarli** `scripts/eq8_d_dynamo.py` (dati, statistiche), `scripts/eq8_dl_dynamo.py` (dinamica D-L sul suo filtro
  C: ammissibilità, simulazioni lunghe, modi lineari, regime; scrittura atomica e ripresa; i semi d'ammissibilità e di
  pareggiamento si sostituiscono in esecuzione con quelli di D3) e `scripts/eq8_maq_dynamo.py` (criterio congiunto, regole di
  D1b e loro test, OU). Tre ricevute (D1–D1b; D2–D2b; D3); nessun Λ osservato prima della seconda.
- **Corse lunghe solo fra le 18:00 e le 08:55** come unità systemd (`MemoryMax=12G`, `MemorySwapMax=0`) con timer giornaliero
  e ripresa per chiave su più notti (righe troncate scartate); di giorno solo prove brevi. Riconteggi indipendenti di Codex e di
  Claude dopo ogni tappa. Prodotti in `results/EQ8_D3/`.

## 10. Limiti

Un solo Sole, circa 13 cicli; poloidale prima del 1967 annuale e indiretto; b è un proxy da macchie; ritardi distribuiti;
filtro approssimato (unscented e collasso); legge delle osservazioni scelta dopo aver visto le innovazioni di D-L e M-AQ (non
cieca); dati già visti; molti parametri d'osservazione (19), non pubblicati.
