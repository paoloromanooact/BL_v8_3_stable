# Terza famiglia di modelli di dinamo (D3): scelta della famiglia — bozza rev. 2 (Claude, 22/12/2026 sera; rev. 2 dopo il MODIFICO di Codex al giro 1, `reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_D3_SCELTA_R1.txt`), da rivedere con Codex

**Estensione dichiarata, non un punto della nota.** Decisione di Gianluca (22/12, 19:50): «Chiudi D, passa ai punti della
nota di 5 pagine che restano e poi apri una terza famiglia di modelli». Il fit di dinamo D è chiuso nelle famiglie D-L e
M-AQ (programma § 31); D3 è un'estensione **nuova e separata** e **non riapre** i loro esiti. La scelta è **post hoc e non
cieca**: è fatta dopo aver visto D1 di D-L e di M-AQ, il pilota sulla scala degli errori e la curtosi per blocco (§§ 29.1, 30).
Vincolo di Gianluca (§ 27.1): la chiusura resta quella **letterale delle eq. (1)–(2) sulla sorgente BL**,
α_eff = α₀/(1 + B_φ²) contro α₀/(1 + B_φ² + τ²(∂ₜB_φ)²), con B_φ ↔ T = ±√SSN (eq. 5); la novità va nel rumore e nelle osservazioni.

## 1. Perché D-L e M-AQ falliscono in D1

Statistiche con |z| maggiore nel criterio congiunto (`results/EQ8_D_L/D1_ADEQUACY.json`, `results/EQ8_D_MAQ/D1_ADEQUACY.json`):

| Statistica | D-L (Z = 23,44, soglia 3,39) | M-AQ, legge estesa (Z = 7,14, soglia 3,22) |
|---|---|---|
| curtosi delle innovazioni di a | z = 23,4 | z = 7,1 (1,15 contro −0,03 ± 0,17) |
| deviazione standard delle innovazioni di a | z = −19,9 | sotto soglia |
| autocorrelazione a 1 CR delle innovazioni di a | z = 16,3 | z = 4,2 (0,088 contro 0,003) |
| autocorrelazione a 1 CR delle innovazioni di b | z = 15,1 | sotto soglia |
| deviazione standard delle innovazioni di b | z = −13,3 | sotto soglia |
| curtosi delle innovazioni di b | z = 5,7 | z = 6,9 (0,68 contro 0,01 ± 0,10) |

- **D-L** (dinamica letterale, legge delle osservazioni semplice: errori esterni, una discrepanza OU lunga per serie) sbaglia
  la **scala** e la **persistenza** degli errori (sd e autocorrelazioni a 1–2 CR di a e b) e le **code** di a; inoltre non è
  calibrato (31 fit falliti su 200).
- **M-AQ con la legge estesa** (κ per blocco, discrepanze OU lunghe e brevi) **toglie** le discrepanze di scala e quasi tutta
  la persistenza; restano le **code pesanti** delle innovazioni di a e di b e una piccola autocorrelazione a 1 CR di a. È
  calibrato (nessun fit fallito).
- **Dove stanno le code di a** (descrittivo, M-AQ al fit di D1): curtosi in eccesso per blocco 2,9 in MWO_b0, 2,8 in MWO_b1,
  1,4 in MDI, ma ≈ 0 in HMI (0,03), MWO_b2 (−0,5) e facole (−0,35), con deviazioni standard per blocco fra 0,90 e 1,07. Code
  limitate ad alcuni strumenti ed epoche rendono **plausibile** un'origine osservativa più che un processo solare comune a
  tutte le epoche, **senza identificarla univocamente**. Per b (una sola serie, SSN) le due origini non si separano.

## 2. Candidate (tutte con la dinamica D-L: chiusura letterale sulla sorgente BL)

- **(A) D-L con la legge delle osservazioni estesa di M-AQ, gaussiana.** κ_b e un κ per blocco strumentale di a, discrepanze OU
  lunghe e brevi per a e b; filtro di Kalman unscented invariato. *Pro:* semplice; corregge scala e persistenza (lo ha fatto
  in M-AQ). *Contro:* non tocca le code, che restano la discrepanza principale anche in M-AQ: un D1 inadeguato è probabile.
- **(B) (A) più errori d'osservazione a code pesanti** (normale contaminata, per a e per b):
  e ~ (1 − π) N(0, R) + π N(0, ν²R), con R la varianza bianca della legge estesa (κ²σ²), π ∈ [0; 0,2] e ν ∈ [1,5; 10].
  Compatibile con il filtro: **aggiornamento a somma di due gaussiane con collasso dei momenti** a ogni osservazione
  (verosimiglianza predittiva = miscela delle due gaussiane, pesi a posteriori, aggiornamento per componente, una sola
  gaussiana con media e covarianza della miscela; schema standard dei filtri robusti). La t di Student esclusa in M-AQ
  (§ 4.3) è qui sostituita da una miscela di scala a due componenti, che il filtro tratta senza approssimazioni oltre al
  collasso. *Pro:* mira alle code, che sono la discrepanza residua; coerente con l'origine osservativa del § 1; con π = 0
  si riduce ad (A). *Contro:* quattro parametri in più (π_a, ν_a, π_b, ν_b; ν non identificato quando π = 0, degenerazione
  dichiarata); il collasso è un'altra approssimazione della quasi-verosimiglianza (calibrata simulando e rifittando con lo
  stesso filtro, come in D-L e M-AQ).
- **(C) (A) più rumore di processo della sorgente BL a code pesanti** (normale contaminata sul termine σξ di D-L: rari
  contributi grandi, come le regioni che dominano la sorgente; tabella D § 9.7: il 10 % delle regioni porta il 62–72 % di
  Σ|S_BL|). *Pro:* motivazione fisica legata alla nota (eq. 3, 9: sorgente come somma di contributi regionali). *Contro:* un
  processo solare dovrebbe dare code in tutte le epoche, mentre le code di a sono limitate a MWO_b0, MWO_b1 e MDI; in D-L b
  non ha rumore di processo proprio, e le code di (C) arriverebbero a b solo indirettamente, attraverso l'accoppiamento
  dinamico (filtrate dalle catene di ritardo).

## 3. Scelta: (B), «D3-R» (D-L con legge estesa ed errori d'osservazione robusti)

- **Motivo:** è l'unica candidata che mira direttamente alla discrepanza che resta dopo la legge estesa (code di a e di b)
  senza toccare la chiusura; l'origine osservativa plausibile delle code di a (§ 1) la preferisce a (C); con π = 0 contiene
  (A). D1 verifica l'adeguatezza della famiglia, **non la necessità della contaminazione**: un confronto con (A) richiederebbe
  un test proprio e resta una sensibilità descrittiva (π = 0) dopo il primario.
- **Invariato rispetto a D-L rev. 6:** dinamica e chiusura (M1: α₀/(1 + q b²); M2: α₀/(1 + q b² + r ḃ²), r = qτ², ḃ dallo
  stato), catene di Erlang con n = 4, rumore additivo sulla sorgente, dati, segno (a → −a della rev. 4), dominio dinamico,
  ammissibilità (partenze e punti d'arrivo), ripartenze strutturate, riserva, Λ < −1, stop su fit osservato instabile,
  ripresa per chiave, D0–D3, criterio congiunto Z = max|z| con le **stesse statistiche** (nessuna tolta), alternative ad
  ampiezza pareggiata, potenza dell'intera sequenza.
- **Invariato rispetto a M-AQ rev. 3:** legge estesa (sette κ in tutto: κ_b e sei κ per blocco di a, OU lunghe ℓ ∈ [0,5; 6] e brevi
  ℓ ∈ [0,02; 0,5] anni per a e b), regola dei blocchi piccoli, descrizione per blocco accanto a D1, correzione del criterio
  congiunto per statistiche costanti.
- **Nuovo:** normale contaminata sugli errori bianchi di a e di b, con un solo (π_a, ν_a) per tutte le osservazioni di a
  (il κ per blocco porta già la scala) e un (π_b, ν_b) per b; innovazioni standardizzate con la varianza totale della
  miscela predittiva, (1 − π)S₁ + πS₂, così che le statistiche del criterio restino definite come in D-L e M-AQ e i record
  simulati dal modello abbiano le stesse code del modello. Codice in file nuovi (`scripts/eq8_d3_filter.c`,
  `scripts/eq8_d3_dynamo.py`); D-L e M-AQ non si toccano.
- **Parametri:** M1 = 8 dinamici (α₀, ω, τ_a, τ_b, T_BL, T_Ω, q, σ) + 7 κ + 8 delle discrepanze + 4 di contaminazione = 27; M2 = 28.
- **Costo** (da misurare in D0): lo stato di D-L con n = 4 e le OU brevi ha 2 + 8 + 4 + 7 = 21 componenti; il collasso costa
  poco. Se D1 + D1b superano quattro notti, i numeri di repliche si rivedono con Codex prima del congelamento, motivando.
- **Lettura prevista:** come D-L; un esito di D3-R è condizionato a questa famiglia e non dice nulla sulle eq. (1)–(2) se il
  modello è inadeguato; τ pubblicato solo con O3.

## 4. Non scelte

(A) resta contenuta in (B) per π = 0; (C) non scelta per il § 1 (si può dichiarare come sensibilità solo con un nuovo
protocollo). Nessuna struttura dinamica nuova (ritardi, regimi) è motivata dalla nota oltre alla chiusura già letterale.
