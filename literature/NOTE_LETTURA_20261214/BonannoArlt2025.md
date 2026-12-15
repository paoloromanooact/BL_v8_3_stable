# Scheda di lettura — BonannoArlt2025 (Bonanno & Arlt 2025)

**Livello di lettura:** testo integrale letto. Data 14 dicembre 2026; PDF della rivista (Solar Physics, open access
CC BY 4.0), 10 pagine, copia locale dell'utente `~/Downloads/s11207-025-02531-y.pdf` (non copiata). Viste come immagini
le pagine 4–8 (Fig. 1–4, eq. 5–19). **Nessuna versione arXiv** trovata (API arXiv per autori e titolo; Semantic Scholar
non elenca un identificativo arXiv), quindi nessun PDF in `literature/pdf/`.
**Passaggio documentato:** dipendenza dal tasso (teoria/modello: termine B_φḂ_φ² in un oscillatore ricostruito dal
numero di macchie, interpretato come quenching di α che dipende da ḃ²). Nessun passaggio BL osservato.

## 1. Riferimento completo (verificato)

Alfio Bonanno (INAF – Osservatorio Astrofisico di Catania; AIP Potsdam), Rainer Arlt (AIP Potsdam), «Data-Driven
Reconstruction of a Low-Order Dynamo Model from Sunspot Data», Solar Physics **300**, 116 (2025), doi
10.1007/s11207-025-02531-y. Ricevuto 6 luglio 2025, accettato 5 agosto 2025, online 20 agosto 2025 (p. 1). Fonti: PDF
(intestazione e metadati) e Crossref (volume 300, articolo 116).

## 2. Che cosa misurano o modellano

Ricostruiscono con SINDy un sistema dinamico a due variabili (B_φ, Ḃ_φ) dal numero di macchie e lo interpretano come
dinamo di ordine ridotto. Tesi: origine instabile, ciclo limite non lineare, non linearità cubica dominata da B_φḂ_φ²,
spazio delle fasi «not necessarily of the Van der Pol universality class» (abstract, p. 1).

## 3. Dati e periodo (o modello e parametri)

- **Dati (§3, p. 4):** numero di macchie mensile internazionale (SILSO V2, Clette & Lefèvre 2015) «from 1749 to the
  present»; dati mancanti interpolati. Fig. 1 (p. 4): serie mensile 1749–circa 2024 (lettura grafica).
- **Durata dichiarata, incoerente:** «275 years» (abstract, p. 1) contro «250 years of sunspot data spanning Solar Cycles
  1 – 24» (§1, p. 2).
- **Filtro e variabile (§3, p. 4):** Savitzky–Golay con finestra di **4 anni** (ordine non dato); minimi locali della serie
  filtrata; serie alternata **±√SSN**, assunta proporzionale a B(t) (Mininni et al. 2000; Passos & Lopes 2008). Fig. 2
  (p. 4): B(t) fra circa −17 e +17 (lettura grafica).
- **Regressione (§3, p. 4–5):** PySINDy, ottimizzatore **SR3**; threshold e ν descritti ma **valori non dati**. Librerie
  polinomiali fino al sesto grado «have been considered» (p. 5).
- **Robustezza (p. 5):** convoluzione con **kernel gaussiano** di σ variabile, scelto minimizzando l'errore quadratico
  fra dinamica ricostruita e dati; σ adottato non dato.
- **Unità:** il tempo non è definito nel testo («in our units», p. 6). Fig. 3 ha l'asse t da 0 a circa 275 (lettura
  grafica), coerente con anni. L'autore ha poi confermato tramite il notebook che t è in anni (decimale − 1749,04) e
  B = ±√SSN con fattore 1 (risposte del 3/11/2026, `MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/docs/QUESTIONS_FOR_AUTHORS.md`,
  risposta 5; sola lettura).
- **Metodo di riferimento, secondo l'autore:** il notebook (filtro gaussiano σ = 11 mesi, derivata `np.gradient`,
  libreria di grado 6, STLSQ con soglia 10⁻⁵, cioè minimi quadrati su 27 termini), non SG + SR3 come scritto nel testo
  (stesso file, risposte 1 e 7). L'eq. 6 viene da una variante non registrata.

## 4. Metodo ed equazioni chiave (numerate come nel testo)

- Eq. 1–4 (§2, p. 3): ẋ = f(x); libreria Θ(X); Ẋ ≈ Θ(X)Ξ; regressione con penalità ℓ₁ (LASSO).
- **Eq. 5–6 (§3, p. 5), filtro SG:** ẋ₀ = 1,000x₁;
  ẋ₁ = −0,012x₀ + 0,110x₁ − 0,004x₀x₁ − 0,002x₁² − 0,001x₀³ − 0,004x₀²x₁ − 0,016x₀x₁² + 0,001x₁³.
- **Eq. 7–8 (p. 5), filtro gaussiano:** ẋ₀ = 1,000x₁;
  ẋ₁ = 0,020x₀ + 0,173x₁ − 0,002x₀² − 0,003x₀x₁ + 0,002x₁² − 0,001x₀³ − 0,005x₀²x₁ − 0,022x₀x₁² + 0,002x₁³.
  x₀ = B_φ, x₁ = Ḃ_φ (p. 6). «the dominant cubic nonlinearity remains the x₀x₁² term» (p. 6).
- **Eq. 9–10 (p. 6):** forma ridotta ẋ₁ = ω²x₀ + ax₁ − bx₀x₁ − cx₁² − dx₀x₁² (senza il termine x₀³).
- **Eq. 11 (p. 6):** λ = (a ± √(a² + 4ω²))/2; «λ₁ = 0.178 and λ₂ = −0.068», detto «unstable node» (l'abstract dice
  «unstable saddle point»). [nostro calcolo] Questi autovalori seguono da ω² = +0,012 e a = 0,110 (0,1776 e −0,0676);
  con il −0,012 stampato nell'eq. 6 l'origine sarebbe un fuoco instabile (0,055 ± 0,095i). Già segnalato agli autori
  (domanda 3 del progetto MWO).
- **Eq. 12–16 (§4, p. 7):** induzione di campo medio; decomposizione assisimmetrica; termine di galleggiamento
  −Γ(B)B con Γ = γ(θ)B²; ansatz WKB; limite n = l = 0.
- **Eq. 17 (p. 7):** b̈ = −ω²b − 4β ḃ + 2 α(b)Ω₀ b/ℓ + λb³ + 3γ₀b² ḃ, con β = η_T/r², ω² = −v_p²/r² + β², λ = γ₀(v_p/r + β)
  (p. 8). ℓ non è definito nel testo.
- **Eq. 18 (p. 8):** α = α₀/(1 + δb² + τ²ḃ²) ≈ 1 − δb² − τ²ḃ² (a destra manca α₀ nella stampa). «τ is a characteristic
  timescale. This form implies that rapid changes in the magnetic field suppress the α-effect». Forma **pari** in ḃ.
- **Eq. 19 (p. 8):** ℰ ∝ α(B + τ_c Ḃ + O(τ_c²Ḃ²)), τ_c «the (large but finite) correlation time of the turbulent eddies»,
  da una risposta turbolenta non istantanea in SOCA (Rüdiger & Kichatinov 1993).
- **Fonti citate per il meccanismo (p. 8):** Simard et al. 2016 (le correzioni dovrebbero apparire nelle simulazioni LES
  se la f.e.m. include i termini dell'eq. 19); Muñoz-Jaramillo et al. 2011 (diffusività con quenching «dynamically via a
  time-dependent form, η_mq»); Kitiashvili & Kosovichev 2009 (α non lineare dipendente dal tempo). Questi tre sono
  presentati come meccanismi che, **combinati con τ_c**, possono produrre b ḃ² e ḃ³. L'**alternativa** esplicita è
  Passos et al. 2017: coppie magnetiche sulla circolazione meridiana, che darebbero ḃ² tramite v_p² in ω².

## 5. Risultati numerici (con incertezze e posizione)

- Nessuna incertezza sui coefficienti; tre decimali (eq. 6, 8).
- **Dominanza:** «the nonlinear coupling term bḃ² in Equation 6 dominates over other cubic and quadratic nonlinearities
  by approximately an order of magnitude» (p. 8). Dai coefficienti stampati il rapporto con x₀²x₁ è 4 (eq. 6) e 4,4
  (eq. 8) [nostro calcolo]. L'autore ha poi detto che la frase si basa sui coefficienti stampati ed è enfatica (risposta 8,
  progetto MWO).
- **Figure:** Fig. 3 (p. 5) serie originale, lisciata e SINDy, t = 0–275; la traiettoria SINDy è regolare con ampiezza
  circa ±11 (lettura grafica). Fig. 4 (p. 6) spazio delle fasi: dati con B fino a ±15 e Ḃ fino a ±6; ciclo limite SINDy
  circa ±11 in B e ±4 in Ḃ (lettura grafica; l'asse verticale è etichettato «B» ma è Ḃ).
- **Nessun valore numerico** di τ, δ, τ_c, α₀, Ω₀, ℓ, β, γ₀ o v_p.

### τ implicito [nostro calcolo]

Nella forma della nota, ε ∝ 1/(1 + a(T² + τ²Ṫ²)), il rapporto fra i coefficienti di x₀x₁² e di x₀³ vale τ². Con la
forma dell'eq. 18 lo stesso rapporto vale τ_BA²/δ: coincide con il τ della nota ponendo δ = a. Il rapporto non dipende
dalla scala di B (x₀³ e x₀x₁² scalano allo stesso modo) e ha le dimensioni di un tempo al quadrato (x₁ = dx₀/dt), in anni².

| Fonte dei coefficienti | x₀³ | x₀x₁² | τ (anni) | τ (giorni) |
|---|---:|---:|---:|---:|
| Eq. 6, stampati | −0,001 | −0,016 | 4,00 | 1461 |
| Eq. 6, intervallo d'arrotondamento (±0,0005) | | | 3,21–5,74 | 1174–2098 |
| Eq. 8, stampati | −0,001 | −0,022 | 4,69 | 1713 |
| Eq. 8, intervallo d'arrotondamento | | | 3,79–6,71 | 1383–2450 |
| Notebook degli autori, riprodotto (MWO S0b, run N, dati al 2025,5 e al 2026,6; libreria di grado 6) | −0,00065 | −0,0202 | 5,56 e 5,54 | 2032 e 2023 |
| Stesso, libreria cubica (MWO S0b, run N3) | −0,00028 | −0,0073 | 5,13 e 5,09 | 1874 e 1858 |
| Metodo come descritto nel testo, SG + SR3 (MWO S0b, run A) | 0 (eliminato) | −0,0052 | non definito | — |

Fonte delle righe MWO: `MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/sindy/S0b/S0B_COEFFICIENTS.csv` (sola lettura).

- **Il conto è riproducibile** dai coefficienti stampati: 4,0 anni (eq. 6), 4,7 anni (eq. 8), con gli intervalli sopra.
  I numeri dei nostri documenti sono confermati.
- **Dal fit riproducibile** (il notebook indicato dall'autore) il τ è 5,1–5,6 anni: dentro entrambi gli intervalli
  d'arrotondamento, ma vicino al bordo alto di quello dell'eq. 6. Con il metodo descritto nel testo x₀³ viene eliminato e
  il τ non è definito. Nel grado 6 anche i termini di grado 4–6 contano, quindi il rapporto dei soli termini cubici è
  un'approssimazione.
- **Dipendenza da λ (eq. 17).** Sostituendo l'eq. 18 nell'eq. 17, il coefficiente di b³ è λ − 2α₀Ω₀δ/ℓ e quello di
  b ḃ² è −2α₀Ω₀τ_BA²/ℓ. Allora τ² = 0,016/(0,001 + λ) per l'eq. 6. τ = 4 anni richiede λ = 0. Un galleggiamento con λ > 0
  lo riduce; λ < 0 lo aumenta. Il segno di λ non è vincolato: la corrispondenza termine a termine fra eq. 17 ed eq. 6
  richiederebbe 3γ₀ = −0,004 (quindi γ₀ < 0) e −4β = +0,110 (quindi β < 0), cioè non è letterale.
- **Lettura alternativa del τ (inviluppo).** Per un'oscillazione quasi armonica di pulsazione ω, b² + ḃ²/ω² è il
  quadrato dell'ampiezza r. Un quenching che dipende da r² produce b³ e b ḃ² con rapporto 1/ω²: la forma (2) con
  τ = 1/ω = P/2π. Con P = 22 anni τ ≈ 3,5 anni (1280 d), dentro l'intervallo dell'eq. 6; con il periodo del ciclo limite
  dell'eq. 6 integrata (18,5 anni, MWO S40) τ ≈ 2,9 anni, appena sotto. Il τ ≈ 4 anni è quindi compatibile anche con
  un quenching dall'ampiezza del ciclo, non solo dal tasso. Vedi anche la scheda 2603.29079 (forma normale di Hopf).

## 6. Limiti dichiarati dagli autori (con citazione breve e pagina)

- «ω² in our units does not correspond to the 11-year solar cycle» (p. 6): il periodo nasce dalla non linearità.
- «Although the low-order nature of our model complicates a direct comparison with full MHD equations, the B_φḂ_φ² term
  likely provides a simplified representation of such non-linear dynamics. Further investigation in this direction is
  certainly warranted» (p. 8).
- Il termine in ḃ² è presentato come possibilità: «We can imagine the following quenching function» (p. 8); «could
  arise» (p. 8); «possibly reflecting a dynamic quenching mechanism» (p. 8).
- Lavori futuri (§5, p. 9): perturbazioni stocastiche di α e minimi grandi (Passos & Lopes 2011); PINN con l'eq. 17 come
  vincolo e studi di ablazione del termine B_φḂ_φ².
- Non dichiarati come limiti, ma assenti: incertezze sui coefficienti, valori di threshold e ν, σ del filtro gaussiano,
  data finale dei dati. La sezione «Data Availability» dice «No datasets were generated or analysed» (p. 9).

## 7. Per la seconda formula dell'eq. (8)

- **Isola Ṫ a T fissato?** No. È una regressione di ẍ sul piano (b, ḃ) lungo un ciclo medio; b ḃ² non è stimato a b
  fissato e su un unico proxy (√SSN). Il lavoro non misura α né alcuna sorgente.
- **Comparabilità con il test HMI:** grandezza diversa (accelerazione di √SSN alternato contro ε per unità di flusso
  delle regioni SHARP). Scala temporale: τ in anni, filtro di 4 anni (testo) o σ = 11 mesi (notebook), contro w = 7 CR.
  Campione: 1749–2024, circa 24 cicli, nessuna regione. Il τ si trasferisce al nostro T non segnato perché
  T² + τ²Ṫ² = b² + τ²ḃ² (il segno si elimina al quadrato) [nostro calcolo].
- **Pari o dispari in Ḃ?** Eq. 18: **pari** (ḃ²). Eq. 19: τ_c Ḃ è **dispari**; gli autori le presentano insieme senza
  dire come la parte dispari scompaia. Il sistema ricostruito contiene anche termini dispari in ḃ (x₀²x₁, x₁, x₁³).
- **Separa ampiezza e tasso?** Formalmente sì (δ e τ distinti nell'eq. 18), ma senza stime: δb² e λb³ non si separano.
- **Uso possibile:** riscontro d'ordine di grandezza e origine della forma (2). Il τ dedotto (4,0 anni; 3,2–5,7 anni dai
  coefficienti stampati; 5,1–5,6 anni dal notebook) è condizionato: alla forma, a λ = 0, al filtro e allo stimatore della
  derivata. Alternativa da testare: lettura d'inviluppo, τ ≈ P/2π, che equivale a un quenching dall'ampiezza del ciclo in
  corso (affine al modello con memoria M5).

## 8. Che cosa non dicono o lasciano ambiguo

- Valori numerici di τ, δ, τ_c e loro unità; per l'eq. 18 τ ha le dimensioni di un tempo solo se b è adimensionale.
- Come passare dall'eq. 18 all'eq. 6: il termine x₀³ stampato contiene anche λb³ (galleggiamento) dell'eq. 17.
- Perché l'eq. 10 omette x₀³, che pure compare nelle eq. 6 e 8 con lo stesso ordine di grandezza dei termini tenuti.
- Il segno del termine lineare in x₀ (−0,012 nell'eq. 6, +0,020 nell'eq. 8) e la classificazione «nodo»/«sella».
- La relazione fra il B_φ del modello (campo toroidale profondo) e √SSN (emersione superficiale).
- Nessun riferimento a tilt, legge di Joy, SHARP o test osservativi della sorgente BL.
- Le fonti citate per il meccanismo non contengono un termine in ḃ² (schede del 14/12): Muñoz-Jaramillo et al. 2011
  usano un rilassamento di 30 giorni verso η(B²) (1007.1262, eq. 4); Kitiashvili & Kosovichev 2009 un α magnetico che
  rilassa secondo l'equazione dell'elicità (0807.3192); Passos et al. 2017 una risposta quasi statica della circolazione
  all'ampiezza del campo (1702.02421); Simard et al. 2016 un quenching di α_φφ per fase ed energia magnetica, con fit
  della f.e.m. senza termini in Ḃ (1604.01533). Al primo ordine un rilassamento dà un termine dispari (ritardo)
  [nostro calcolo]. La frase «driven by magnetic field strength variations» (p. 8) è quindi una lettura degli autori.

## 9. Verifica di ciò che i nostri documenti di oggi dicono di questo lavoro

File `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md` (sigla LRD) e `docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md` (sigla BLN).

- LRD:27 — «Letto il testo: nessun valore di τ è dato. τ della nota dedotto dai coefficienti stampati: ≈ 4 anni
  [nostro calcolo]». **CORRETTA**.
- LRD:37–39 — «Dopo Bonanno & Arlt 2025, nessun lavoro testa il termine dinamico sui dati e nessuno stima τ in unità
  fisiche». **CORRETTA** per i tre citanti leggibili (Illarionov et al., Guseva et al., Rüdiger et al.); Chang 2025 non
  è leggibile (vedi scheda Chang2025).
- LRD:98–99 — «Dati: numero di macchie mensile 1749–oggi, filtro Savitzky–Golay di 4 anni, ±√SSN alternato (§3)».
  **CORRETTA** come descrizione del testo. Precisazione proposta: «(come scritto nel §3; il notebook indicato dall'autore
  come metodo di riferimento usa un filtro gaussiano di σ = 11 mesi, risposte del 3/11/2026)».
- LRD:100–101 — coefficienti dell'eq. 6 e, per l'eq. 8, −0,001x₀³ e −0,022x₀x₁². **CORRETTA** (p. 5, verificata anche
  sull'immagine).
- LRD:102–103 — eq. 18, citazione «This form implies that rapid changes...», forma pari. **CORRETTA** (p. 8).
- LRD:104–106 — «Gli autori citano come alternative la diffusività con quenching dinamico (Muñoz-Jaramillo et al. 2011),
  un α dipendente dal tempo (Kitiashvili & Kosovichev 2009) e le coppie magnetiche sulla circolazione meridiana (Passos
  et al. 2017)». **IMPRECISA**: solo Passos et al. 2017 è detto «alternative explanation». Muñoz-Jaramillo et al. e
  Kitiashvili & Kosovichev sono citati come meccanismi che, combinati con τ_c dell'eq. 19, potrebbero produrre b ḃ² e ḃ³;
  manca Simard et al. 2016 (simulazioni LES in cui le correzioni dovrebbero comparire). Testo proposto: «Come possibili
  origini citano il quenching dinamico della diffusività (Muñoz-Jaramillo et al. 2011) e un α non lineare dipendente dal
  tempo (Kitiashvili & Kosovichev 2009), combinati con τ_c; suggeriscono di cercare i termini nelle simulazioni (Simard et
  al. 2016). Come alternativa, le coppie magnetiche sulla circolazione meridiana (Passos et al. 2017), che darebbero ḃ²
  tramite v_p² in ω² (p. 8)».
- LRD:107–108 — «Nessun valore numerico di τ o di δ. L'unità di tempo non è dichiarata (anni secondo la lettura della
  Fig. 3, come annotato nel progetto MWO)». **IMPRECISA (lieve)**: l'unità in anni è ora confermata dal notebook
  (risposta 5 del 3/11/2026). Testo proposto: «L'unità di tempo non è dichiarata nel testo; è l'anno secondo il notebook
  degli autori (risposte del 3/11/2026) e la Fig. 3».
- LRD:110–113 — τ = 4,0 anni ≈ 1460 d, 3,2–5,7 anni (1170–2100 d); eq. 8: 4,7 anni (1710 d), 3,8–6,7 anni. **CORRETTA**
  (ricalcolato: 4,00; 3,21–5,74; 1461; 1174–2098 d; 4,69; 1713 d; 3,79–6,71). Integrazione proposta: «Dal notebook
  riprodotto (MWO S0b) τ = 5,1–5,6 anni; con il metodo descritto nel testo (SG + SR3) x₀³ = 0 e τ non è definito».
- LRD:116–117 — **CORRETTE**.
- LRD:118–121 — riserva su λb³ dell'eq. 17. **CORRETTA**. Integrazione proposta: «In formula, τ² = 0,016/(0,001 + λ):
  λ > 0 abbassa τ, λ < 0 lo alza; il segno di λ non è vincolato».
- LRD:124 — «Il termine lineare in x₀ mescola ω² e l'α lineare». **CORRETTA** (eq. 17: −ω² + 2α₀Ω₀/ℓ).
- LRD:125 — dipendenza dallo stimatore della derivata, «SG di 4 anni su √SSN mensile». **IMPRECISA (lieve)**: nel
  notebook di riferimento è un filtro gaussiano di σ = 11 mesi con `np.gradient`.
- LRD:126–127 — «Nel progetto MWO dell'utente il termine x₀x₁² risulta sempre negativo, ma la sua dominanza non è
  identificabile». **IMPRECISA**: nel riepilogo MWO è «sempre selezionato e negativo» nella forma debole (S6), ma è stabile
  solo in 2/4 configurazioni (S8), compare in circa metà dei fit con i proxy alternativi (A3/S13) e con le aree come
  proxy il κ ottimo ha segno opposto (S38). Testo proposto: «Nel progetto MWO il termine x₀x₁², quando selezionato, è in
  genere negativo (S6), ma non è sempre selezionato (S8, S13), con le aree il segno ottimo si inverte (S38) e la
  dominanza non è identificabile (S5–S39b)».
- LRD:204 e LRD:212–213 — «Unico numero riferito al tasso, dedotto da coefficienti arrotondati». **CORRETTA**;
  aggiungere che il τ è compatibile anche con una lettura d'inviluppo (τ ≈ P/2π ≈ 3,5 anni) [nostro calcolo].
- LRD:214 — «Bonanno & Arlt usano 275 anni e un filtro di 4 anni». **IMPRECISA (lieve)**: il testo dà 275 anni
  (abstract) e 250 anni, cicli 1–24 (p. 2); il filtro di 4 anni è quello del testo, non del notebook (σ = 11 mesi).
- LRD:221–222 — «L'unico riferimento è il nostro ≈ 4 anni ... intervallo d'arrotondamento 3,2–5,7 anni». **CORRETTA**.
- BLN:17 — «Bonanno & Arlt propongono α = α₀/(1+δB²+τ²(dB/dt)²) ... È un'interpretazione di un termine ricostruito in un
  oscillatore da dati di macchie ... A parità di ampiezza, la forma specifica prevede efficienza minore per velocità
  maggiore sia in crescita sia in declino. [§ 4, eq. 18–19]». **CORRETTA**. Precisazione: l'eq. 19 (τ_c Ḃ) è invece
  dispari; la forma pari è solo quella dell'eq. 18.
- BLN:3 — numerazioni indipendenti. **CORRETTA**.
