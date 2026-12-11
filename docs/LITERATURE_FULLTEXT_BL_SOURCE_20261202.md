# Rassegna su testo completo: sorgente Babcock–Leighton da regioni attive osservate, trasporto superficiale e campo polare

*Redatta il 2 dicembre 2026. Rassegna su testo completo (PDF arXiv convertiti in testo), non su abstract.*

## 0. Scopo, metodo e avvertenze

**Domanda del progetto.** La sorgente Babcock–Leighton (BL) misurata regione per regione nelle patch SHARP di SDO/HMI (2010–2026, cicli 24–25; 14,195 record / 7,133 HARP con tilt, flusso e contributo al dipolo assiale), insieme al tilt quenching, costruisce il campo polare osservato? E con quale errore?

**Pipeline del progetto.**
- (a) Pilota mappa-vs-bipolo dentro lo stesso modello SFT.
- (b) Confronto tra patch evolute con SFT e osservazioni HMI 1–4.5 giorni dopo (24 coppie di sviluppo / 48 di verifica), con la ripetibilità misurata su coppie a 1–2 h come scala d'errore.
- (c) Confronto bayesiano del trasporto (BT) con modello d'errore esplicito.
- (d) Bilancio finale sorgente → campo polare (P), con e senza quenching.

**Come è stata fatta la lettura.**
- I PDF sono stati scaricati da arxiv.org e convertiti in testo (`pdftotext`). Ogni testo è stato letto dall'inizio alle conclusioni; le bibliografie sono state lette solo dove servivano a completare un riferimento.
- Nove articoli (Parte I e Parte II) li ho letti io. Gli altri sono stati letti integralmente da quattro sotto-agenti, con istruzioni di riportare solo numeri presenti nel testo, con la loro posizione.
- Ho ricontrollato a campione sul testo alcuni numeri riportati dagli agenti; tutti confermati:

| Articolo | Numero controllato |
|---|---|
| Iijima et al. 2019 | rms 3.50/2.18 G |
| Wang R. et al. 2026 | χ² ridotto 16.94 |
| Jiang et al. 2015 | "about 40%" |
| Jiang et al. 2014 | 2.73 ± 0.78 G |
| Whitbread et al. 2018 | η = 466.8 km²/s |
| Dash et al. 2024 | Du = 0.085 km/s → 30.7 m/s; r = 0.97 |
| Yeates et al. 2023 | "24%" |

**Testi letti integralmente.** 32, più Petrovay (2020) e Alhosani et al. (2026), letti integralmente nella lettura del 9–10/12.

**Convenzioni.**
- "*non verificato*" indica che un dato bibliografico (rivista, volume) non compare nel PDF letto: viene dal compito o dalla bibliografia di un altro articolo.
- Le stime marcate "[stima mia]" non vengono dalla letteratura.

**Correzioni rispetto all'elenco del compito.**
- arXiv:2009.02299 è **Petrovay, Nagy & Yeates (2020)** e arXiv:2009.02300 è **Nagy, Petrovay, Lemerle & Charbonneau (2020)**, entrambi in J. Space Weather Space Clim. (preprint "submitted"). Non sono "Petrovay, Nagy & Talafha".
- Il "Petrovay 2020 Living Rev." è arXiv:1907.02107, *Solar cycle prediction*.
- Iijima, Hotta & Imada (2019) è **ApJ 883, 24**, non A&A.
- "Dash et al. 2024" (ApJ 975, 288) è il lavoro EnKF/OSSE arXiv:2409.15233. Il 2506.01416 lo cita come simulazione 2010–2023 con BMR da SHARP che sovrastima il dipolo del ciclo 25.

**Non verificato su testo completo.**
- Virtanen, Virtanen, Pevtsov, Yeates & Mursula (2017), A&A 604, A8 ("Reconstructing solar magnetic fields from historical observations II. Testing the surface flux transport model"): il PDF di A&A e quello del repository di Durham hanno restituito HTTP 403 e non ho trovato una versione arXiv. **Tutto ciò che segue su questo lavoro viene solo da abstract e risultati di ricerca, e non è stato verificato.** Secondo l'abstract: buon accordo a lungo termine del campo polare, dettagli fini non riprodotti, scarsa sensibilità ai parametri e ai dati di ingresso.
- Non ho letto i lavori sull'assimilazione ADAPT (Hickmann et al. 2015; Worden & Harvey 2000), i quali potrebbero contenere confronti quotidiani tra previsione e magnetogramma con un errore osservativo esplicito. La cifra "3% di errore osservativo ADAPT" emersa da una ricerca web **non è verificata**: non compare in nessuno dei testi letti.

## Parte I — Gruppo Beihang (Jiang, Wang R., Luo, Wang Z.-F.) e confronto mappa/bipolo (letti integralmente da me)

### I.1 Wang R., Jiang J. & Luo Y. (2025) — "Solar Surface Magnetic Field Simulation from 2010 to 2024 and Anomalous Southern Poleward Flux Transport in Cycle 24"
- **Riferimento**: arXiv:2506.01416v1 (2 giugno 2025), bozza AASTeX7 dell'11 giugno 2025. Rivista/volume: *non verificati nel testo* (la bozza ringrazia un referee, quindi accettato da una rivista AAS, ma il riferimento esatto non è nel PDF).
- **Dati e modello**: sorgente = regioni attive (RA) del database ARISE (v3.0, Zenodo) rilevate SOLO su mappe sinottiche HMI, CR 2097–2290 (maggio 2010–novembre 2024); condizione iniziale = mappa sinottica HMI CR 2097. Codice spettrale nuovo, griglia 180×360, passo 1 giorno (§2.1). Rotazione differenziale Snodgrass (1983); flusso meridiano van Ballegooijen et al. (1998) con λ0 = 75°, **u0 = 13 m/s, η = 340 km²/s**, scelti "after trials" → **λR = 7.17°** (§2.1, eq. 2). **Nessun decadimento radiale**, nessuna variazione ciclica del flusso meridiano.
- **Metodo di inserimento**: RA assimilate come mappe (configurazione reale) al tempo di passaggio al meridiano centrale; criterio di bilancio 0.5 < r < 2 tra le polarità; ogni polarità riscalata alla media dei due flussi (metodo Yeates 2020) (§2.2). Esclusione delle RA "non completamente emerse" (rapporto flusso CR successiva/attuale > Tr2 = 1) e delle ripetizioni (Tr1 = 0.85). Il database aggiornato contiene **3005 RA** (CR 1909–2290) (§4).
- **Risultati chiave**:
  - Dipolo assiale simulato vs HMI (Fig. 1): "excellent agreement … particularly during 2014-2015, as evidenced by a high correlation coefficient (r=0.98)" (§3.1). Nota: il testo associa r = 0.98 al periodo 2014–2015; non è dato un RMSE.
  - Inversione N simulata ≈ giugno 2014 vs ≈ giugno 2013 in HMI; gli autori attribuiscono la discrepanza ai limiti delle misure polari HMI (§3.1).
  - Le RA del Sud emerse in CR 2141–2160 (set. 2013–feb. 2015) portano 22.15×10²³ Mx, **46%** del flusso non segnato delle RA meridionali del ciclo 24, e **≈1 G** di dipolo assiale finale, contro **≈1.05 G** di tutte le RA meridionali del ciclo 24 (§3.2.2). Flusso totale RA ciclo 24: 47.75×10²³ Mx (N) e 48.19×10²³ Mx (S).
  - Nelle longitudini attive: 45 RA (28%) portano quasi metà del flusso, 29% del Di netto e 43% del Df netto (§3.2.2, Tab. 1).
  - Le RA del Sud 2016–2020: Di totale ≈ 0.04 G, Df ≈ 0.09 G (§3.2.3).
- **Incertezze**: nessuna banda d'errore per il dipolo simulato né modello d'errore esplicito.
- **Limiti dichiarati**: flusso a piccola scala mancante (bassa cadenza delle sinottiche, lato nascosto, RA nei complessi di attività); campi polari simulati più concentrati e "surge" più forti dell'osservato. Frase importante per noi (§4): "axial dipole strength and visual agreement with butterfly diagrams alone may not be sufficient to independently constrain the source or the transport parameters", con richiesta di "quantitative comparisons of surface magnetic fields or magnetic power spectra".
- **Rilevanza**: (d) riferimento diretto per HMI 2010–2024 con RA reali; (b)/(c) gli autori stessi indicano che manca un confronto quantitativo del campo superficiale.

### I.2 Luo Y., Jiang J. & Wang R. (2026) — "Effects of Various Bipolar Approximations of Active Regions on Solar Surface Magnetic Field Simulations"
- **Riferimento**: arXiv:2604.04034v1 (5 aprile 2026), bozza AASTeX7.0.1; rivista *non verificata*.
- **Dati e modello**: RA ARISE v4.0 da CR 1911 a CR 2297 (luglio 1996–aprile 2025), MDI e HMI simulati separatamente; codice armoniche sferiche (Luo et al. 2025), lmax = 60, griglia 360×180, Δt = 1 giorno; flusso meridiano tipo Lemerle et al. (2015) modificato, v(θ) = −v0 erf⁸(2.25 sinθ) erf(3.5 cosθ), Δv ≈ 1 m s⁻¹ deg⁻¹. Parametri: **MDI η = 450 km²/s, v0 = 15 m/s (λR = 6.02°); HMI η = 450 km²/s, v0 = 13 m/s (λR = 6.46°)** (§3.1). RA inserite l'ultimo giorno di ogni CR, sommate (non sostituite) alla mappa simulata; bilancio di flusso alla Yeates et al. (2015).
- **Risultati chiave** (§3.1, Tab. 1, Fig. 3–6):
  - Con RA reali: **MDI r = 0.97, RMSE = 0.378 G; HMI r = 0.98, RMSE = 0.195 G**. ΔD simulato −4.54 G (CR 1912–2078) e +2.56 G (CR 2097–2225) contro osservati −4.416 G e +2.519 G: errori relativi **2.9% e 1.6%**.
  - Metodo algebrico (Wang et al. 2021, A0 = 0.21): ΔD_alg = −3.612 G e +2.270 G, errori relativi **18.2% e 9.9%**.
  - BMR simmetrici, δ = kΔβ (Tab. 1): errore relativo **129.7%–204.6% (MDI)** e **54.1%–96.1% (HMI)** per k = 0.1–0.5; RMSE 2.918–4.955 G (MDI) e 0.984–1.731 G (HMI). La sovrastima diminuisce in modo monotono riducendo k ma non si annulla. Gli autori notano che Yeates (2020) trovava solo 24% per HMI, attribuendo la differenza a metodo e parametri.
  - BMR asimmetrici: dipolo che decresce quasi linearmente con il rapporto di dimensione f; minimo di errore relativo e RMSE vicino a **f ≈ 2 con k = 0.4**; con f = 3 il dipolo non si inverte entro un ciclo (§3.3).
- **Incertezze**: solo metriche aggregate (r, RMSE, errore relativo sul ΔD di ciclo); nessun modello d'errore per regione.
- **Limiti dichiarati**: l'unica uscita è il dipolo assiale; non garantisce campi polari, distribuzione latitudinale, dipolo equatoriale; mancano vincoli osservativi diretti su f; RA complesse richiedono correzioni ad hoc (es. NOAA 10486, Δβ = 0.17°).
- **Rilevanza**: (a) è il confronto "mappa vs bipolo nello stesso SFT" più sistematico finora, su tre cicli, ma con sinottiche (una istantanea per CR) e solo sul dipolo assiale.

### I.3 Yeates A. R. (2020) — "How good is the bipolar approximation of active regions for surface flux transport?"
- **Riferimento**: Solar Physics 295, 119 (2020); arXiv:2008.03203v1. Il volume/articolo viene dal compito, non dal PDF (bozza SOLA).
- **Dati**: SHARP `hmi.sharp_cea_720s` (definitive), **un solo magnetogramma LOS per SHARP**, scelto con il centroide pesato sul flusso più vicino al meridiano centrale; smoothing gaussiano σ = 4 pixel, griglia 180×360 in seno-latitudine/longitudine. Dal 3 maggio 2010 al 5 aprile 2020. **3671 SHARP → 1090 BMR** (Tab. 1): 2323 respinti come unipolari (ΔΦ > 0.5; ≈13% del flusso), 114 non separati (0.3%), 143 ripetizioni (≈12% del flusso); flusso totale retained 1.0×10²⁵ Mx (§2.3–2.4).
- **Costruzione del BMR**: centroidi delle polarità, separazione ρ, tilt γ; ampiezza B0 scelta per il flusso; parametro di dimensione **a = 0.56** scelto per riprodurre il dipolo assiale iniziale della SHARP, "the same value works for every region" (§2.2, Fig. 4a). Relazione dipolo iniziale BMR: b₁,₀ = 0.0021|Φ|ρ sinγ cosλ0 R⊙⁻² circa (Fig. 4b; forma esatta da verificare sulla figura). Flusso ∝ ρ^1.8 (Fig. 3b). Joy: coefficienti delle fit 0.52 (WS21) e 0.45 (Y23+24) per i cataloghi di confronto (Fig. 3c).
- **Dipolo iniziale totale**: **+3.32 G netto**; N +2.15/−0.64 G, S +2.40/−0.59 G (§2.5); confronto con 2.91 G di Virtanen et al. (2019b) da SOLIS+HMI.
- **SFT** (1D mediato in longitudine, sufficiente per b₁,₀): profilo meridiano di Whitbread et al. (2018) con p = 2.33, ma **D = 350 km²/s** e **Du = 0.041 km/s (picco 15 m/s)**; nessun decadimento esponenziale (§3.1). Mappe osservate di confronto: `hmi.synoptic_mr_polfil_720s` (Sun 2018).
- **Risultati chiave** (§3.2–3.3):
  - Variazione netta di b₁,₀ sull'intera simulazione: **+2.51 G con le SHARP, +3.11 G con i BMR → sovrastima del 24%**. Se si accelera il flusso per far tornare i BMR, l'inversione del dipolo ritarda di alcuni mesi e il 2012–2017 peggiora (Fig. 5d).
  - Rapporto di amplificazione per i BMR: b_f/b_i = 6.41 exp[−λ0²/9.56²] (etichetta del fit in Fig. 8a, senza fattore 2). Per le SHARP stesso andamento ma con forte dispersione; outlier fino a −343.8 e 75.3.
  - **53 su 1090 regioni** hanno dipolo finale di segno opposto tra SHARP e BMR (§3.3).
  - La discrepanza correla con la complessità (numero di sottoregioni con |B| > 100 G) più che con l'asimmetria (Fig. 10, Spearman, p trascurabili).
  - Riducendo tutti i tilt di g = 0.82 si ottiene il dipolo finale corretto ma l'evoluzione intermedia peggiora (§4).
- **Incertezze**: nessuna stima d'errore per regione; nessun modello d'errore di misura.
- **Limiti dichiarati**: un solo istante per regione; BMR simmetrici; suggerisce BMR asimmetrici o multipli come lavoro futuro.
- **Rilevanza**: (a) è il precedente diretto del nostro pilota mappa-vs-bipolo con **gli stessi dati SHARP**; noi abbiamo molte più registrazioni per HARP (14,195 record / 7,133 HARP) e il periodo esteso al ciclo 25.

### I.4 Wang Z.-F., Jiang J. & Wang J.-X. (2021) — "Algebraic quantification of an active region contribution to the solar cycle"
- **Riferimento**: A&A (manoscritto 40407corr), arXiv:2104.04307v2. Volume/pagina *non verificati nel PDF* (A&A 2021).
- **Modello**: SFT basato su Baumann et al. (2004), 360×180, Δt = 1 giorno, armoniche fino all'ordine 63; Snodgrass; meridiano van Ballegooijen con **11 m/s**; **η = 500 km²/s**; λR del metodo generalizzato **9.45°** (§3).
- **Metodo**: D_f = A0 ∫ B erf(|λ|/(√2 λR)) sgn(λ) … (eq. 8), cioè somma pixel per pixel del contributo asintotico; il metodo BMR (eq. 1) è un caso particolare.
- **Dati**: 84 RA osservate delle CR 2145–2159 (da Wang Z.-F. et al. 2020) + RA artificiali (gaussiane 250 G, Joy α = 1.3√|λ|, asimmetria f = 1, 2, 3; RA complessa modellata su NOAA 12673).
- **Risultati** (§4.1, Fig. 1–2): **A0 = 0.21** da fit lineare; differenza massima metodo generalizzato vs SFT **0.009 G (11%** del contributo di quella RA); metodo BMR: differenza massima **0.06 G (56%)** per NOAA 11990; λR del metodo BMR = 10.06°. I BMR asimmetrici sono sovrastimati sistematicamente dal metodo BMR; le RA complesse sono sbagliate in modo casuale (§4.2).
- **Limiti**: SFT lineare senza inflows; A0 dipende dai parametri di trasporto.
- **Rilevanza**: (d) fornisce un estimatore rapido del contributo finale per mappa; (a) mostra che il bipolo sbaglia soprattutto per RA complesse.

### I.5 Wang R., Jiang J. & Luo Y. (2023) — ARISE I: "Towards a live homogeneous database of solar active regions based on SOHO/MDI and SDO/HMI synoptic magnetograms. I. Automatic detection and calibration"
- **Riferimento**: arXiv:2308.06914v1 (ApJS secondo il compito; volume *non verificato*).
- **Dati**: mappe sinottiche radiali MDI (CR 1909–2096) e HMI (CR 2097–2265), 1440×3600 pixel; rilevazione entro ±60°.
- **Metodo**: 5 moduli morfologici (soglia adattiva K1 = 501 px + C = 10 G; apertura K3 = 11 px MDI / 9 px HMI; region growing 50 G MDI / **30 G HMI**; area minima 351 px ≈ 412 Mm², flusso minimo retained 2.42×10²⁰ Mx; sbilanciamento Fi ≤ 0.5) (§2.2).
- **Calibrazione MDI–HMI** (§3): sovrapposizione CR 2097–2107, 67 RA MDI, 64 HMI, 56 in comune; **flusso HMI × 1.36** per allinearsi a MDI (Liu et al. 2012: 1.31 sopra 600 G, 1.44 sotto).
- **Risultati**: 2579 RA (cicli 23–24); 1266 forti (>10²² Mx), 640 medie, 673 deboli. Rapporto ciclo 24/23 del numero totale 82%; le RA forti calano di più di metà in area/flusso, le deboli quasi invariate (§4.3, Tab. 2); il totale del database (§5) è 2849 RA.
- **Limiti**: sinottiche = un'istantanea al meridiano centrale, niente lato nascosto; RA non al massimo di emersione; RA ripetute fra rotazioni; numero dipendente dal raggruppamento delle RA affollate (§4.1, §6).
- **Rilevanza**: base dati multi-ciclo concorrente al nostro catalogo SHARP; diversa per costruzione (sinottiche, non patch a cadenza alta).

### I.6 Wang R., Jiang J. & Luo Y. (2024) — ARISE II: "… II. parameters for solar cycle variability"
- **Riferimento**: arXiv:2405.06224v1; ApJ 971, 110 (2024), doi 10.3847/1538-4357/ad5b5f.
- **Metodo**: modulo di rimozione ripetizioni (soglia Tfr = 0.7; 2579 → 2495 RA; ciclo 23 1481 → 1436, ciclo 24 1098 → 1059; solo 39 ripetizioni nel ciclo 24 contro 143 di Yeates 2020) (§2). Di da eq. (3) (coefficiente Y10); Df con il metodo AR di Wang et al. (2021), A0 = 0.21; BMR con eq. (5)–(6), polo ∝ sin⁷λ.
- **Ottimizzazione di λR**: somma dei Df di ciclo (cDf) confrontata con la variazione del dipolo osservato da sinottiche con poli corretti; **ottimo λR = 5° (MDI) e 7° (HMI), 5° complessivo** (§3.2, Fig. 3); gli autori ammettono che la deviazione residua "is still significant".
- **Risultati chiave** (§4):
  - Database: **2892 RA**, CR 1909–2278 (1996.5–2023.11), 17 parametri; dipoli HMI moltiplicati per 1.36.
  - 1709 RA (≈68%) con |Di| < 0.01 G; 2002 (≈80%) con |Df| < 0.01 G.
  - **cDf = −3.91 G (ciclo 23) e +1.63 G (ciclo 24); cDi = −11.85 G e +4.70 G**; dipolo osservato −3.88 G (MDI) e +2.54 G (HMI) — il trasporto riduce il dipolo netto.
  - BMR: cDiB ≈ cDi (−11.854 vs −11.850 G nel ciclo 23), ma **cDfB = −7.95 G e +3.85 G**, circa il doppio di cDf; **266 RA "changing-sign"** su 2952; un caso con Df = 0.49 G e DfB = −0.11 G (≈15% del dipolo del ciclo 23). Con σ0 = 0: cDfB = −4.39 e +2.56 G.
  - Servono circa le **prime 500 RA** (≈1/3) ordinate per |Df| per ottenere cDf entro 3.3% (ciclo 23) e 1.2% (ciclo 24) (§4.3).
- **Incertezze**: nessuna barra d'errore sui Di/Df individuali; la scelta di λR è un fit su due numeri di ciclo.
- **Limiti dichiarati**: sinottiche, lato nascosto, RA non completamente emerse, misure polari rumorose, possibile variazione di λR tra cicli.
- **Rilevanza**: (d) è il bilancio "sorgente → dipolo" più vicino al nostro, su MDI+HMI; manca un modello d'errore per regione e il confronto con l'evoluzione osservata a breve termine.

### I.7 Qin L., Jiang J. & Wang R. (2025) — "Mutual Validation of Datasets for Analyzing Tilt Angles in Solar Active Regions"
- **Riferimento**: arXiv:2502.11698v1 (17 febbraio 2025); rivista *non verificata*.
- **Dati**: tilt da ARISE (indicato come WJL; 2552 RA, 1453 ciclo 23 e 1099 ciclo 24) e da DPD (Debrecen, luce bianca; 3408 gruppi con CMD ≤ 10°) (§2.1).
- **Metodo**: area ≥ 8 MSH; accoppiamento entro 5° in latitudine e 10° in longitudine nella stessa data (1539 coppie); esclusione dei punti fuori 1σ della dispersione di α_DPD in finestre di α_WJL ±10° → **1148 coppie** (624 ciclo 23, 524 ciclo 24) (§2.2).
- **Risultati** (Tab. 1, §3):
  - σα originale ≈ 23° (DPD 23.48°, WJL 23.78°) → **≈16° dopo la validazione** (DPD 15.76°, WJL 16.87°).
  - ᾱ validato: WJL **7.17° ± 0.50°**, DPD 6.99° ± 0.47° (cicli 23+24); m ≈ 0.43–0.45 ± 0.03.
  - Ciclo 24 > ciclo 23 per ᾱ e m nei dati validati (WJL: 6.81° → 7.59°; m 0.43 → 0.48), interpretato come supporto al tilt quenching; relazione di Jiao et al. (2021) m = −0.00107 Sn + 0.61 dà 0.42 e 0.48.
  - σα cala con area e flusso (validati: −1.62 log A + 19.49; −4.38 log F + 114.05; r fra −0.66 e −0.83 col flusso); nessuna dipendenza del tilt da Bmax nei dati validati.
- **Incertezze**: errori standard di ᾱ e m; la validazione rimuove outlier ma non produce un errore di misura per regione.
- **Limiti**: campioni piccoli; esclusione di RA complesse (es. 12673: 44.94° DPD vs −1.5° WJL).
- **Rilevanza**: (b)/(c) è l'unico lavoro trovato che quantifica la componente di misura della dispersione dei tilt confrontando due misure indipendenti dello stesso oggetto; non usa coppie ripetute dello stesso strumento a 1–2 h.

## Parte II — Quenching e bilancio con regioni reali (letti integralmente da me, salvo dove indicato)

### II.1 Talafha M., Nagy M., Lemerle A. & Petrovay K. (2022) — "Role of observable nonlinearities in solar cycle modulation"
- **Riferimento**: A&A 660, A92 (2022); arXiv:2112.14465v3.
- **Modello**: SFT 1D con sorgente liscia (coppie di anelli), u0 e η su griglia (es. u0 = 5 m/s, η = 250 km²/s, τ = 8 anni in Fig. 1; u0 = 20 m/s, η = 600 km²/s, τ = ∞ in Fig. 2); 1000 cicli per combinazione; ampiezze lognormali σ = 0.13.
- **Quenching**: TQ come Δλ = 1.5° sinλ0 [1 − bjoy(An/A0 − 1)] con bjoy di riferimento **0.15**; LQ con blat ≈ **2.4** (da Jiang et al. 2011) (§2).
- **Risultati**: l'importanza relativa LQ/TQ scala come **C1 + C2/λR²** (Fig. 4); LQ domina per λR piccoli, TQ "is never negligible" (Abstract, §4). Nel modello 2×2D anche LQ emerge spontaneamente (λ0 varia di ~10° tra Sn/S̄n = 0.1 e 2).
- **Limiti**: sorgente media, ciclo fisso di 11 anni; non usa RA individuali.
- **Rilevanza**: (d) quadro per interpretare "con/senza quenching" in funzione di λR.

### II.2 Yeates A. R., Bertello L., Pevtsov A. A. & Pevtsov A. A. (arXiv 2024) — "Latitude Quenching Nonlinearity in the Solar Dynamo"
- **Riferimento**: arXiv:2412.02312v1 (3 dicembre 2024); rivista *non verificata nel PDF*.
- **Dati**: 6910 plage Ca II K MWO (CR 937–1763, 1923–1985), polarità da misure di macchie MWO; calibrazione su NSO/KP CR 1626–1763 (soglia 1.266 ≙ 50 G); 77% pixel con polarità corretta; ensemble di 20 realizzazioni con flussi e inversioni di polarità casuali (§2).
- **SFT**: 1D, nessun decadimento; esplorazione con 10,000 run (Latin hypercube) su η0 ∈ [200, 1000] km²/s, v0 ∈ [5, 30] m/s, p0 ∈ [1, 10], B0 ∈ [−15, 0] G; funzione obiettivo = RMS dell'errore del flusso polare (>|70°|) rispetto alle faculae di Muñoz-Jaramillo et al. (2012) (§4).
- **Risultati**: E_PF ottimo 0.93×10²² Mx (con polarità da macchie) vs 1.01×10²² Mx (solo Hale); p0 ≈ 1.83; Rm0 ≈ 92.91 (deviazione standard ≈25% sull'ensemble, 66% senza macchie); **λR = 5.94°** (<10°), quindi regime dominato dal latitude quenching (§4–5). LQ: correlazione latitudine–ampiezza r = 0.88 (p = 0.0002); TQ: Tlin = 0.44 ± 0.014 − (0.07 ± 0.041)ΔΦcyc, r = −0.50, p = 0.1 (Fig. 7).
- **Incertezze**: ensemble di realizzazioni della sorgente (esplicito), ma la funzione obiettivo è un RMS non pesato da un modello d'errore della prossima osservazione.
- **Rilevanza**: (c)/(d) esempio più vicino a un'inferenza sui parametri con incertezze della sorgente propagate tramite ensemble; dati storici, non HMI.

### II.3 Alhosani M., Talafha M. H. & Al-Wardat M. A. (2026) — "Narrowing the solar surface flux transport parameter space through nonlinear feedbacks"
- **Riferimento**: A&A (manoscritto aa58877-26), arXiv:2606.00441v1. **Letto integralmente il 10/12.**
- **Contenuto**: griglia u0, η con τ = 8 anni e τ = ∞, con TQ e LQ analitici; LQ restringe di più il dominio ammissibile; τ ≈ 8–10 anni è la preferenza degli autori (la griglia mostrata ha solo τ = 8 e ∞); testo e Tab. 1 discordano sui domini.
- **Rilevanza**: (d) solo indiretta (sorgente parametrica, non RA osservate).

## Parte III — SFT guidate da regioni osservate e campo polare (schede dell'agente A, lettura integrale)

Fonti: testi completi estratti da arXiv in `scratchpad/papers/`, letti per intero (tutte le righe).
Convenzioni: "non trovato nel testo" = l'informazione non c'è nel file letto. Le conversioni di unità
segnate con [conv.] sono mie (1 km²/s = 10¹⁰ cm²/s), non degli autori. Dove il riferimento
bibliografico (volume/pagina) non compare nel preprint stesso, indico da quale altro testo del blocco è preso.

---

### 1. Jiang, Cameron & Schüssler 2015 — "The cause of the weak solar cycle 24"

**(1) Riferimento.** J. Jiang, R. H. Cameron, M. Schüssler, 2015, ApJL 808, L28; arXiv:1507.01764 (v1, 7 lug 2015).
Rivista/volume/pagina non presenti nel preprint (sono quelli indicati dal committente).

**(2) Dati e modello.**
- Codice SFT di Baumann et al. (2004) e Cameron et al. (2010); eq. (1) standard (rotazione differenziale, flusso meridiano, diffusione, sorgente). Risoluzione 1° × 1° (lat × long).
- Rotazione differenziale: Snodgrass (1983) (coefficienti non riportati in questo testo).
- Flusso meridiano: profilo di van Ballegooijen et al. (1998); ampiezza u0 **non trovata nel testo** (nel testo di Cameron et al. 2010, stesso profilo, è 11 m/s).
- Diffusività: "η = 250 km² s⁻¹".
- Decadimento radiale τ: non presente (nessun termine di decadimento menzionato).
- Sorgente: bipoli costruiti da SOON/USAF: "3046 bipolar regions between June 1996 and December 2010 (2921 regions during cycle 23 until the end of 2008)". Flusso fissato da un solo parametro Bmax calibrato sul flusso totale non segnato delle mappe sinottiche MDI ribinnate a 1°: "Bmax = 592G". Proprietà dei bipoli secondo Baumann et al. (2004).
- Tilt: catalogo Li & Ulrich (2012), da magnetogrammi giornalieri MWO e SoHO/MDI (include polarità e regioni di plage); "the tilt angles were multiplied by a factor 0.7" (inflows, Gizon et al. 2010). Rimozione di "22 duplicate (recurrent) active regions" (Tabella 1; nota: la tabella stampata elenca 28 righe).
- Caso di confronto con legge di Joy α = T√|λ|, "T = … = 1.4" (somma sulle regioni del ciclo 23).
- Condizione iniziale: mappa sinottica MDI CR 1911 (interpolata e con correzione polare, Sun et al. 2011); da fine giugno 1996 a fine 2010.

**(3) Metodo.** Due simulazioni SFT (tilt reali vs Joy), confronto con diagramma tempo-latitudine MDI (Fig. 1) e con il momento di dipolo assiale D(t) = (3/2)∫⟨B⟩cosλ sinλ dλ (eq. 2) osservato da MDI (Fig. 2). Analisi del contributo cumulativo al dipolo in funzione della latitudine di emersione con Δ = A^{3/2} sin(α) exp(−λ²/110) (Jiang et al. 2014a) (Fig. 3). Confronto con cicli 21–22 usando tilt da mappe sinottiche KPNO (Fig. 5).

**(4) Risultati quantitativi chiave.**
- Con tilt reali il dipolo simulato segue l'osservato "well within the shaded error range" (Sez. 2, Fig. 2); con legge di Joy il dipolo è "much too strong" nella fase discendente e al minimo del ciclo 23. Valori numerici del dipolo solo in figura (asse ≈ −6…+4 G).
- Regioni entro ±10°: i tilt reali deviano da Joy in modo che "the resulting total change of the dipole moment since 1996 is reduced by about 40%" (Sez. 3, Fig. 3); causa: "comparatively few regions in the (positive and negative) tails of the distribution of Δ".
- Esempio: AR 10696 (nov. 2004; poi AR 10708), emersa vicino all'equatore con orientamento N-S "sbagliato" (Fig. 4).
- Cicli 21+22 (KPNO): "fully consistent with tilt angles according to Joy's law" (Sez. 4, Fig. 5); per il ciclo 23 KPNO (≈30% delle regioni MDI) e MDI coerenti.
- Gli errori nei tilt di Li & Ulrich non sono stati corretti "to avoid potential bias" (Sez. 2).

**(5) Incertezze.** Modello d'errore esplicito sui tilt: ri-determinazione indipendente dei tilt di ≈30% delle regioni con mappe sinottiche Kitt Peak; scarto rms complessivo "σ = 11.5°", "for the 50 biggest ARs, the scatter is reduced to about 5°"; funzione σ(A) = 18° − 0.02A per A < 650 μHem, 5° altrimenti (eq. 3). "We carried out 20 SFT simulations with random scatter of the AR tilts according to this function. The rms variation of the resulting axial dipole strength is then taken as error estimate." Nessun confronto statistico formale (χ², bayesiano); nessun confronto con evoluzione di singole regioni a giorni di distanza (solo AR 10696 dopo una rotazione, qualitativo).

**(6) Limiti dichiarati.** Errori in un piccolo numero di tilt Li & Ulrich (non corretti); KPNO copre solo il meridiano centrale (campione parziale); la dipendenza da poche grandi regioni vicino all'equatore limita la predicibilità: "until the amplitude of the polar fields is established around solar minimum, no sensible prediction of the strength of the next cycle can be made".

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: modello solo a bipoli (SOON + tilt magnetici); utile come riferimento del caso "bipolo con tilt misurato" e del fattore 0.7.
- (b) patch evolute vs HMI a 1–4.5 giorni: nessun confronto di questo tipo; solo un esempio qualitativo a una rotazione (AR 10696→10708).
- (c) confronto bayesiano con modello d'errore: offre un modello d'errore esplicito sui tilt (σ(A), eq. 3) e un ensemble di 20 realizzazioni; nessun confronto bayesiano.
- (d) bilancio fonte→campo polare: centrale; contributo per regione ∝ A^{3/2} sin α exp(−λ²/110); con i tilt reali il cambiamento del dipolo dal 1996 è ~40% più piccolo che con Joy, e la differenza nasce entro ±10°; nessun quenching modellato esplicitamente (solo fattore fisso 0.7).

---

### 2. Cameron, Jiang, Schmitt & Schüssler 2010 — "Surface flux transport modeling for solar cycles 15–21: effects of cycle-dependent tilt angles of sunspot groups"

**(1) Riferimento.** R. H. Cameron, J. Jiang, D. Schmitt, M. Schüssler, 2010, ApJ 719, 264; arXiv:1006.3061 (v1, 15 giu 2010). Volume/pagina confermati dalla bibliografia di 1507.01764 e 2609.32194 (doi 10.1088/0004-637X/719/1/264).

**(2) Dati e modello.**
- Equazione SFT (eq. 1) con termine di decadimento radiale D(ηr) nella forma di Baumann et al. (2006).
- Rotazione differenziale sinodica Snodgrass (1983): "Ω(λ) = 13.38 − 2.30 sin²λ − 1.62 sin⁴λ (in °/day)".
- Flusso meridiano (eq. 2): "11 sin(2.4λ) m s⁻¹ where |λ| ≤ 75°", 0 altrove (profilo van Ballegooijen et al. 1998).
- Diffusività orizzontale: "ηH = 250 km² s⁻¹" (range osservativo 100–300 km²/s); radiale ηr = 0 nel caso di riferimento ("results with ηr = 0 match the observations well").
- Sorgente: bipoli (eq. 3) con patch di dimensione "δ = 4°"; posizioni/aree dei gruppi Greenwich (1874–1976) + USAF/NOAA SOON, al tempo di area massima; separazione "Δβ = 0.45 A_R^{1/2}", con A_R = As + 414 + 21As − 0.0036As² (eq. 8, Chapman et al. 1997); coefficiente 0.45 tarato su MWO (1917–1985) e Kodaikanal (1906–1987).
- Tilt: medie di ciclo da MWO e Kodaikanal, forma α = Tn√|λ| con Tn pesato per area (eq. 9); fattore di riduzione per inflows "g" applicato ai tilt osservati.
- Calibrazione flusso: Bmax ottenuto confrontando il flusso non segnato totale MWO e WSO.
- Condizione iniziale assisimmetrica (eq. 10), B = ±B0 ai poli; primo massimo polare escluso dall'analisi.
- Periodo simulato con tilt: 1913–1986. Griglia: non trovata nel testo.

**(3) Metodo.** Simulazione SFT con tilt dipendenti dal ciclo; estrapolazione con modello current-sheet source-surface per ottenere il flusso aperto, confrontato con quello inferito dall'indice aa (Lockwood 2003); confronto dei tempi di inversione polare con Makarov et al. (2003, filamenti Hα). Studio parametrico qualitativo (Sez. 5, Fig. 8).

**(4) Risultati quantitativi chiave.**
- Caso di riferimento (Sez. 4): "ηH = 250 km² s⁻¹, g = 0.7, B0 = −10.2 G, ηr = 0 and Rcusp = 1.55R☉"; "Bmax = 374 G" (Fig. 4).
- Il modello riproduce fasi e ampiezze di massimi e minimi del flusso aperto (Fig. 5); i campi polari (media sopra ±75°) si invertono in tutti i cicli; tempi di inversione "reasonably well reproduced" salvo il primo (Fig. 6).
- Correlazione campo polare (massimi, N-S mediato, non segnato) vs ampiezza del ciclo successivo: "The correlation coefficient for the relationship between the polar field and the amplitude of the next cycle is 0.85"; con il ciclo precedente r = −0.1 (Fig. 7, didascalia).
- Ciclo 19 con tilt sistematicamente bassi ⇒ dipolo al minimo 19/20 molto più basso che al minimo 18/19 (Sez. 4).
- Citato: inflow globale di 5 m/s (ciclo 23) "reduces the polar fields by 18%" (Jiang et al. 2010b) (Sez. 2).
- g = 0.7 "is required to obtain the correct ratio between the maxima and minima of the open flux" (Sez. 5).
- Variazioni di Fig. 8: B0 −10.2→−8.5 G; ηH 250→500 km²/s; ηr 0→100 km²/s; g 0.7→1; Rcusp 1.55→1.8 R☉; ηr 0→100 km²/s con Bmax 374→462 G. Effetti solo qualitativi/in figura.
- Condizione iniziale: decadimento con "e-folding time of approximately 4000 years".

**(5) Incertezze.** Nessun modello d'errore esplicito, nessuna barra d'errore numerica, nessun test statistico oltre al coefficiente di correlazione; studio parametrico qualitativo. Nessun confronto con singole regioni.

**(6) Limiti dichiarati.** Il primo massimo polare è dominato dalla condizione iniziale arbitraria; lo studio parametrico "does not rule out other choices for the parameters"; "we do not claim that non-zero values of ηr are excluded"; g è introdotto "tentatively" e assorbe anche l'incertezza sul legame tra tilt in luce bianca e tilt delle polarità magnetiche.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: solo bipoli; fornisce la parametrizzazione standard dei bipoli (δ, Δβ, A_R).
- (b) patch evolute vs HMI 1–4.5 d: non pertinente (dati storici, nessun confronto a giorni).
- (c) bayesiano: nessun modello d'errore; utile solo come riferimento dei parametri (η=250, u0=11, g=0.7).
- (d) bilancio fonte→polo: rilevante; la riduzione dei tilt nei cicli forti (anticorrelazione tilt–ampiezza) sostituisce il decadimento radiale; fattore g=0.7 come quenching/inflow fisso; r=0.85 campo polare–ciclo successivo.

---

### 3. Upton & Hathaway 2014 — "Predicting the Sun's Polar Magnetic Fields with a Surface Flux Transport Model"

**(1) Riferimento.** L. Upton, D. H. Hathaway, 2014, ApJ 780, 5; arXiv:1311.0844 (v1, 4 nov 2013). Volume/pagina/doi (10.1088/0004-637X/780/1/5) dalla bibliografia di 1808.04868, 1502.04854 e 2607.16939; non presenti nel preprint.

**(2) Dati e modello.**
- Modello puramente advettivo (eq. 1), con termine diffusivo aggiunto "strictly for numerical stability" (eq. 2); valore di η **non trovato nel testo**.
- Flussi assisimmetrici (rotazione differenziale e flusso meridiano) misurati per ogni rotazione con feature tracking su MDI e HMI, fit polinomiali, coefficienti lisciati con gaussiana rastremata FWHM 13 rotazioni; nelle previsioni si usano i flussi medi. Ampiezza u0 numerica: non trovata nel testo.
- Supergranulazione esplicita con armoniche sferiche vettoriali (Hathaway et al. 2010), velocità ridotte dove il campo è forte; griglia "1024 pixels in longitude and 512 pixels in latitude at 15 minute time steps".
- τ radiale: non presente.
- Baseline con assimilazione: MDI 1996 mag–2010 mag ogni 96 min (esclusa la pausa fine 1998–inizio 1999), HMI 2010 mag–2013 lug ogni ora; flusso diviso per cos(angolo dal centro disco). Pesi: osservati decrescenti verso il lembo; pesi del modello che decadono "by a factor of 1/e in ∼1 week at the rapidly evolving equator, but more slowly (up to several months) at the poles" (Fig. 1).
- Modello predittivo: bipoli gaussiani da RGO/NOAA; "Φ(A) = 7.0 × 10¹⁹ A" (Mx, A in μHem) (eq. 4); tilt = metà della latitudine (Joy medio); estensione longitudinale Δφ(A) = A(17/2000) + 7 tanh(A/70) (eq. 5) da NOAA 1995–2013.

**(3) Metodo.** Baseline assimilativa (mappe sincroniche ogni 8 h) usata come "verità"; definizioni del campo polare (>55°, >70°, >85°) e del dipolo assiale (eq. 3); test predittivi con lead time ≈3 anni usando come sorgente i dati AR del ciclo 23 o di un ciclo proxy (ciclo 17 per il 23, ciclo 14 per il 24), 5 realizzazioni della supergranulazione.

**(4) Risultati quantitativi chiave.**
- Intercalibrazione MDI–HMI (sovrapposizione 2010 apr–2011 mar): "the two measurements agreed when 0.5 Gauss was uniformly subtracted from the MDI based polar field measurements" (Sez. 4), dopo lisciatura a 13 rotazioni.
- Tempi d'inversione del ciclo 23 dipendenti dalla definizione: >55° fine 2000, >70° metà 2001, >85° fine 2001 (≈1 anno di differenza); dipolo assiale "early in 2000" (Sez. 4, Fig. 4).
- Dipolo WSO lisciato invertito 1979 nov, 1989 dic, 1999 ott vs massimo SSN 1979 dic, 1989 lug, 2000 apr.
- Previsione con AR del ciclo 23 (3 anni prima del minimo): le 5 realizzazioni "coincides almost precisely with the baseline dipole moment" (Fig. 6).
- Proxy ciclo 17 → inversione ciclo 23: "Four of the realizations predict the timing of the reversal almost precisely (to within a month). The fifth realization places the reversal about four months late." (Sez. 6, Fig. 8).
- Previsione ciclo 24 (proxy ciclo 14, dal 1° ago 2013 — nel testo "3013" — al 31 dic 2016): inversione del dipolo "in December of 2013" (Sez. 7, Fig. 9).
- Annual signal in MDI ai poli, assente/debole in HMI.

**(5) Incertezze.** Nessun modello d'errore esplicito né statistica formale; l'incertezza è rappresentata dalla dispersione di 5 realizzazioni della supergranulazione (maggiore al massimo che al minimo). Nessuna barra numerica sul dipolo. Il confronto è con la baseline assimilativa, non con evoluzione osservata di singole regioni.

**(6) Limiti dichiarati.** Annual signal MDI non compreso e non correggibile sulle mappe complete (rimosso solo dal dipolo); flussi medi invece di flussi variabili ("Future work"); previsioni al massimo più difficili; durante la pausa SOHO 1998–99 il trasporto senza nuove sorgenti porta flusso leader in eccesso verso i poli.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: sì in senso lato — stesso modello AFT usato con assimilazione di magnetogrammi (baseline) e con bipoli (predittivo), confronto in termini di dipolo.
- (b) patch evolute vs HMI 1–4.5 d: il ciclo di assimilazione confronta implicitamente previsione del modello e osservazione a cadenza oraria, ma non è riportata alcuna metrica di errore; i tempi di decadimento dei pesi (~1 settimana all'equatore) sono un riferimento per la scala temporale di validità.
- (c) bayesiano: nessun modello d'errore; solo ensemble di realizzazioni convettive.
- (d) bilancio fonte→polo: bipoli con Joy fisso (tilt = λ/2), senza quenching; offset MDI–HMI di 0.5 G utile per intercalibrazione.

---

### 4. Upton & Hathaway 2018 — "An Updated Solar Cycle 25 Prediction with AFT: The Modern Minimum"

**(1) Riferimento.** L. A. Upton, D. H. Hathaway, 2018, Geophys. Res. Lett. 45, 8091 (doi 10.1029/2018GL078387, dalla bibliografia di 2607.16939; il preprint riporta solo "submitted to Geophysical Research Letters"); arXiv:1808.04868 (v1, 14 ago 2018).

**(2) Dati e modello.**
- Modello AFT (Advective Flux Transport), "without the use of free parameters" (rimando a Upton & Hathaway 2014a,b; Ugarte-Urra et al. 2015). Diffusività, profilo e ampiezza del flusso meridiano, rotazione differenziale, griglia: **non trovati nel testo** (rimandati a HU16 = Hathaway & Upton 2016).
- τ: non trovato nel testo.
- Inizializzazione con la configurazione osservata a gen 2018 (baseline AFT assimilativa); sorgenti future dalle regioni attive del ciclo 14; si variano tilt di Joy e pattern convettivo (dettagli in HU16).
- Confronto con WSO (campo polare >55°) e baseline AFT; dipolo assiale.

**(3) Metodo.** Verifica a posteriori della previsione HU16 (iniziata gen 2016, ensemble di 32 previsioni variando dettagli convettivi, tilt e profilo del flusso meridiano) contro 2 anni di osservazioni; nuova previsione con 10 simulazioni da gen 2018.

**(4) Risultati quantitativi chiave.**
- HU16: "After four years of simulation, the variability across the ensemble produced an accumulated uncertainty of about 15 %"; previsione HU16 "+1.36 ±0.20 G".
- Dipolo osservato 2016–2018: "the observations track right in the middle of the ensemble of predictions" (Sez. 2, Fig. 1 destra).
- Campo polare >55° sud: il relapse previsto è avvenuto "about nine months later than the prediction" (Sez. 2); causa: linea d'inversione di polarità proprio a 55°.
- AR 12192 (ott. 2014): "ranked 33rd largest of 32,908 active regions since 1874", con polarità di Hale e tilt piccolo coerente con Joy; ha creato una banda positiva nel sud, rinforzata da NOAA 12415 e 12422 (Sez. 2, Fig. 2).
- Nuova previsione: "The average of all 10 realizations gives an axial dipole strength at the start of 2020 of +1.56 ±0.05 G" e "+1.54 ±0.04 G for start of 2021" (Sez. 3).
- WSO all'inizio dei cicli: "-1.61 G at the start of Cycle 24, +3.21 G at the start of Cycle 23, and -4.40 G at the start of Cycle 22"; ciclo 25 "∼ 95-97%" del ciclo 24.
- Confronto: Jiang & Cao (2017) "1.76 ± 0.68 G" al 2020.

**(5) Incertezze.** Incertezza da ensemble (32 membri in HU16; 10 nel 2018) variando tilt di Joy e convezione; il testo non specifica esplicitamente se ±0.05 G è deviazione standard dell'ensemble. Nessun modello d'errore osservativo esplicito, nessun confronto statistico formale; il confronto con le osservazioni è visivo (Fig. 1, 3). Ammessa incertezza aggiuntiva nell'uso del dipolo come predittore (relazione lineare non verificata per cicli più deboli del 24).

**(6) Limiti dichiarati.** Misure del campo polare sopra una latitudine fissa "can be somewhat subjective and lead to offsets in prediction timing"; possibili regioni "rogue" non prevedibili; dipendenza dalla relazione dipolo–ampiezza non testata per cicli deboli.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: indiretta (inizializzazione da mappa assimilata + sorgenti a bipoli da ciclo proxy); nessun confronto diretto.
- (b) patch evolute vs HMI 1–4.5 d: no; mostra però l'evoluzione di AR 12192 su mappe AFT (qualitativa) e l'effetto di "polar effectiveness" asimmetrica leader/follower.
- (c) bayesiano: solo ensemble; utile come esempio di quantificazione dell'incertezza predittiva (±0.20 G a 4 anni, ±0.05 G a 2 anni).
- (d) bilancio fonte→polo: esempio quantitativo di una singola grande regione (AR 12192) che produce un relapse del campo polare sud; nessun quenching.

---

### 5. Yeates, Baker & van Driel-Gesztelyi 2015 — "Source of a Prominent Poleward Surge During Solar Cycle 24"

**(1) Riferimento.** A. R. Yeates, D. Baker, L. van Driel-Gesztelyi, 2015, Solar Phys. 290, 3189 (doi 10.1007/s11207-015-0660-9, dalla bibliografia di 2607.16939; il preprint ha il DOI oscurato); arXiv:1502.04854 (v1, 17 feb 2015).

**(2) Dati e modello.**
- SFT in potenziale vettore (eq. 1–3), sistema di Carrington.
- Rotazione differenziale: "ω(θ) = 0.521 − 2.396 cos²θ − 1.787 cos⁴θ deg day⁻¹" (eq. 4).
- Flusso meridiano forma Schüssler & Baumann (2006): uθ = u0 sin(2λ) exp(π − 2|λ|) (eq. 5), u0 costante per "a peak flow speed of 11 m s⁻¹".
- Diffusività: "η = 500 km² s⁻¹"; valori scelti "to optimize agreement between the simulated and observed butterfly diagrams (cf. Yeates, 2014)".
- τ: "we do not include any additional flux-decay term".
- Dati: mappe sinottiche Br GONG, 360 pixel in φ × 180 in sin λ, una mappa per CR; periodo CR 2074–2154 (30 ago 2008 – 17 set 2014).
- Sorgente: **assimilazione di regioni a flusso forte** dalle mappe (non bipoli idealizzati): |g| lisciato con gaussiana σ = 3 pixel, soglia B0 = 15 G, regioni connesse; inserite il giorno di passaggio al meridiano centrale del centroide; il campo osservato **sostituisce** quello simulato nella regione, dopo aver aggiustato il flusso netto al valore preesistente nella simulazione (Appendice A). Tilt: nessun catalogo; per le regioni si usa il momento di dipolo assiale b1,0 (eq. 6).

**(3) Metodo.** Raggruppamento delle regioni (stessa posizione, separate al più di 2 CR); simulazioni ripetute omettendo un gruppo alla volta; correlazione incrociata del diagramma a farfalla simulato vs osservato GONG nella finestra CR 2104–2117, λ = 35°–70°; variazione del flusso polare nord ΦNP (θ < 20°, eq. 7); esperimento con la singola regione di CR 2107 posta a λ0 = 24°N, λ0/2 e 0.

**(4) Risultati quantitativi chiave.**
- "Of the 204 strong-flux regions identified between CR 2074 and CR 2116, we identify 96 separate groups"; dimensione media 2.125, mediana 1 (Sez. 2.2).
- Correlazione run completo vs GONG nella finestra: "r0 = 0.864"; senza gruppo 51: "r = 0.682" (Sez. 3, Fig. 3).
- Solo i gruppi 22, 40, 47, 51, 52 cambiano r di più di 0.02; solo il 51 di più di 0.05 (Fig. 4, Tab. 1). Omettere il 52 aumenta r (il modello sovrastima la diffusione polare da grandi complessi).
- b1,0 delle quattro regioni del gruppo 51: "0.0120 G, 0.0182 G, −0.0546 G, and −0.0205 G"; media "−0.0112 G" (Sez. 3). NOAA 11131, 11140, 11164, 11180.
- Esperimento a regione singola: il flusso polare raggiunge un asintoto "after about six years"; più vicino all'equatore ⇒ asintoto maggiore; il dipolo assiale non mostra il turnover del flusso polare e converge più rapidamente; asintoti proporzionali (Sez. 4, Fig. 7–8). Valori ΦNP solo in figura (scala ×10¹⁹ Mx).

**(5) Incertezze.** Nessun modello d'errore esplicito; unica metrica = coefficiente di correlazione incrociata del diagramma a farfalla; il residuo 1 − r0 è attribuito a processi non modellati. Nessun confronto bayesiano; nessun confronto con osservazioni a pochi giorni (cadenza: una mappa per CR).

**(6) Limiti dichiarati.** Modello semplice (nessun decadimento, nessun inflow verso le regioni attive; possibile sovrastima della diffusione dai complessi grandi); il flusso netto in ogni regione deve essere vicino a quello preesistente, altrimenti la correzione distorce il campo osservato (vincolo su σ e B0); una sola mappa per rotazione.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: molto rilevante — tecnica intermedia "between inserting idealised bipolar regions and assimilating full magnetograms" con sostituzione del campo nella regione; base metodologica diretta per un pilota mappa-vs-bipolo (manca però il confronto esplicito con bipoli equivalenti).
- (b) patch evolute vs HMI 1–4.5 d: no (cadenza CR); propone esplicitamente in futuro inserimento "at higher time cadence".
- (c) bayesiano: nessun modello d'errore; la metrica di correlazione per gruppo omesso è un esempio di attribuzione, non di inferenza.
- (d) bilancio fonte→polo: sì — mostra che una regione con b1,0 grande ma ad alta latitudine (24°N) dà un surge transitorio (~6 anni) ma un contributo asintotico piccolo; contributo asintotico legato al flusso netto che attraversa l'equatore. Nessun quenching.

---

### 6. Wang R., Jiang, Luo, Calchetti & Solanki 2026 — "Successfully Reproducing Solar Orbiter Polar Field Observations with a Surface Flux Transport Model"

**(1) Riferimento.** Ruihui Wang, Jie Jiang, Yukun Luo, D. Calchetti, S. K. Solanki, 2026, draft del 29 set 2026 (AASTeX7); arXiv:2609.32194 (v1, 26 set 2026). Rivista/volume/pagina: non trovati nel testo.

**(2) Dati e modello.**
- SFT standard (eq. 1), codice spettrale, "spherical harmonic degree ℓmax = 60", input/output su griglia 180 × 360.
- Rotazione differenziale: Snodgrass (1983) (coefficienti non riportati).
- Tre profili di flusso meridiano:
  - Flow 2 (R. Wang et al. 2026, forma Lemerle et al. 2015): u(θ) = u0 erf⁸(2.25 sinθ) erf(3.5 cosθ), "u0 = 13 m s⁻¹", η = 450 km²/s.
  - Flow 1 (van Ballegooijen et al. 1998): u0 sin(πλ/λ0), λ0 = 75°, "u0 = 15 m s⁻¹", "η = 300 km² s⁻¹".
  - Flow 3 (Y. M. Wang 2017): 1.08 u0 tanh(λ/6°) cos²λ, "u0 = 8 m s⁻¹", η = 450 km²/s.
  - u0 ed η regolati in modo che tutti e tre producano lo stesso dipolo assiale.
- τ: non presente (nessun termine di decadimento menzionato).
- Sorgente: regioni attive dal database ARISE (R. Wang et al. 2023, 2024; v4.0 su Zenodo). Modalità di inserimento (bipoli vs mappe) e tilt/catalogo: **non trovati nel testo** (solo: "The database does not include all small ARs").
- Condizione iniziale: mappa sinottica HMI pole-filled CR 2225; evoluzione continua CR 2225–2303 (dic 2019 – nov 2025).
- Osservazioni: HMI (dipolo, campo 60°–75°, diagramma a farfalla); SO/PHI-HRT polo sud 16–17 mar 2025, polo nord 24–25 apr 2025, da latitudini eliografiche fino a ≈±17° (HMI max ≈7.25°).

**(3) Metodo.** Confronto di dipolo, campo ad alta latitudine (media 60°–75°) e farfalla con HMI (Fig. 2–3); profili latitudinali della media longitudinale di Br vs HMI full-disk (Fig. 4) e vs SO/PHI-HRT sopra 60° (Fig. 5), mediando la simulazione sugli stessi due giorni e sulla stessa copertura longitudinale di SO/PHI-HRT. Metrica: χ² ridotto.

**(4) Risultati quantitativi chiave.**
- Dipolo: le tre simulazioni "nearly identical and all agree well with the HMI observations" (per costruzione).
- Campo 60°–75°: Flow 2 riproduce tempi d'inversione e ampiezze; Flow 1 inversione anticipata e fluttuazioni; Flow 3 inversione ritardata e andamento liscio (Sez. 3.1, Fig. 2). Surges S1, S2 nel sud 2023–2025.
- Contro SO/PHI-HRT (60°–90°): "reduced χ² … is 16.94, 1.08, and 5.95 for Flows 1, 2, and 3 in the northern hemisphere, and 6.90, 1.08, and 4.79 in the southern hemisphere" (Sez. 3.2, Fig. 5).
- Nord, Flow 1: "reaching about −4 G near 70°, compared with approximately −1 G in the observations"; Flow 3 segno opposto.
- HMI non discrimina i tre profili: tutte le simulazioni entro la deviazione standard osservativa; grande dispersione sopra ~75° (sud) e ~60° (nord), nessuna misura HMI sopra ~75° nord.
- Test con altri u0/η per Flow 1 e 3: non migliorano i campi polari e peggiorano il dipolo ⇒ la latitudine del massimo del flusso è "the primary factor".

**(5) Incertezze.** Incertezza osservativa definita come deviazione standard temporale della media longitudinale di Br sui magnetogrammi del periodo di osservazione (HMI: Fig. 4; SO/PHI-HRT: Fig. 5); che sia l'errore usato nel χ² ridotto è plausibile ma non dichiarato. È un modello d'errore esplicito ma semplice (gaussiano implicito; non è un confronto bayesiano; nessuna incertezza sul modello/sorgente propagata). Nessun confronto con singole regioni a pochi giorni.

**(6) Limiti dichiarati.** La risoluzione SFT non risolve il flusso misto di piccola scala visto da SO/PHI-HRT (si confronta solo il campo medio netto); u0 e η regolati per profilo ⇒ le differenze non sono attribuibili solo alla latitudine del picco; il successo di Flow 2 "may depend to some extent on the adopted active-region source" (confronto con S. Yang et al. 2024); ARISE non contiene tutte le piccole AR; discrepanze residue 60°–70° nord legate a surge transitori.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: indiretta; segnala che il risultato dipende dalla sorgente AR (ARISE vs altre), ma non confronta mappe e bipoli.
- (b) patch evolute vs HMI 1–4.5 d: no; però l'idea di usare la deviazione standard temporale delle osservazioni come errore nel χ² è vicina allo schema "errore = ripetibilità misurata".
- (c) bayesiano: parzialmente — χ² ridotto con errore osservativo esplicito su tre modelli di trasporto alternativi; nessuna probabilità a posteriori né marginalizzazione su η, u0.
- (d) bilancio fonte→polo: profilo di flusso meridiano (Flow 2, u0 = 13 m/s, η = 450 km²/s) tarato su HMI 2020–2026; verificato indipendentemente solo su due istantanee SO/PHI-HRT: candidato per il trasporto nel bilancio; nessun quenching.

---

### 7. Chatterjee & Hazra 2026 — "Constraining the radial decay timescale of solar surface magnetic field through a comparative study of data-assimilative 2D surface flux transport and 3D dynamo models"

**(1) Riferimento.** Soumyadeep Chatterjee, Gopal Hazra, 2026, "Submitted to ApJ" (draft 21 lug 2026); arXiv:2607.16939 (v1, 18 lug 2026). Volume/pagina: non trovati nel testo.

**(2) Dati e modello.**
- Analisi analitica: equazione per il potenziale poloidale con η(r) (eq. 6–9), autovalori λnl con shooting + Brent; condizioni R′(R☉)=0, R(0.69R☉)=0. Profilo-1: η = 1×10¹² cm²/s costante [conv. 100 km²/s]; Profilo-2 a due gradini (eq. 10): ηH = 3×10¹² [300 km²/s], ηmid = 5×10¹¹ [50 km²/s], ηc = 2×10¹⁰ cm²/s [2 km²/s], rda = 0.735R☉, rdb = 0.956R☉, da = 0.021R☉, db = 0.05R☉.
- Esperimento 1 (Sez. 3): HipFT, griglia 256 (θ) × 512 (φ), upwind + differenze centrali, Euler esplicito; "ηH = 3 × 10¹² cm² s⁻¹" [300 km²/s]; flusso meridiano vθ = −(m1 cosθ + m5 cos⁵θ) sinθ con "m1 = 37.2 ms⁻¹ and m5 = −6 ms⁻¹ to obtain peak meridional flow speed of 19 ms⁻¹"; rotazione vφ = (d0 + d2 cos²θ + d4 cos⁴θ) sinθ con d0 = 130, d2 = −170, d4 = −400 m/s (profili di STABLE). Assimilazione di magnetogrammi LOS HMI giornalieri (MagMAP, correzione centro-lembo) come sorgente di rilassamento S2D = W(Br,obs − Br)/τrelax (eq. 13), W = µ^α per µ > µlim, µlim = 0.1, α = 1, entro ±75°; "τrelax = 6 hr" calibrato sul flusso non segnato del modello 3D STABLE. Periodo 2011–2025. τ = ∞ e τ = 2 anni.
- Esperimento 2 (Sez. 4): codice SFT di Yeates et al. (2015) tradotto in Python, potenziale vettore; regioni attive estratte da mappe sinottiche MDI (ciclo 23) e HMI (cicli 24–25), CR 1950–2297 (1999–2025): lisciatura gaussiana σ = 3 celle, soglia |Br| > 40 G, regioni connesse; scartate quelle con sbilancio di flusso netto > metà del flusso non segnato (resti unipolari); correzione del bilancio e inserimento al passaggio al meridiano centrale; conservano la morfologia (non BMR idealizzati). Rotazione Snodgrass–Ulrich ω = 0.521 − 2.396 cos²θ − 1.787 cos⁴θ deg/day (eq. 17); flusso meridiano Schüssler & Baumann (2006) con "v0 = 11 ms⁻¹"; ηH = 3×10¹² cm²/s [300 km²/s]; griglia 90 × 180 uniforme in sin(lat) e longitudine; Δt = 0.2 giorni. τ = ∞ e τ = 7 anni. Tilt: nessun catalogo (regioni da mappe).

**(3) Metodo.** Stima autoconsistente di τ per modo (l, n) dall'equazione di diffusione radiale; verifica (i) confrontando SFT 2D assimilativo con il modello 3D STABLE assimilativo (flusso non segnato entro ±75°, campo polare oltre ±75°, farfalla); (ii) SFT 2D solo con regioni attive vs campo polare WSO (oltre ±55°).

**(4) Risultati quantitativi chiave.**
- Tabella 1 (n = 0), τ in anni, Profilo-1 / Profilo-2: l=1: 5.14 / 7.01; l=2: 4.42 / 6.05; l=3: 3.65 / 5.03; l=4: 2.96 / 4.12; l=5: 2.40 / 3.37; l=6: 1.95 / 2.79; l=7: 1.61 / 2.33; l=8: 1.34 / 2.00; l=9: 1.13 / 1.75. Profilo-1 coerente con Baumann et al. (2006).
- Esperimento 1: con τ = ∞ il flusso non segnato cresce dopo il 2018 fino a "∼ 5.5 × 10²³ Mx" e il campo polare a "> 20G"; con τ = 2 anni si seguono da vicino flusso e campi polari di STABLE, con inversione 2014–2015 (Fig. 2–3). τ = 2 anni corrisponde a l = 8 nel Profilo-2.
- Esperimento 2: con τ = ∞ "the polar field amplitude exceeds 5 G and the subsequent Cycle 24 reversal is delayed in both hemispheres"; con τ = 7 anni i campi polari "closely follow the WSO observations in terms of amplitudes and reversal times" (Sez. 4, Fig. 6).
- Intervallo di letteratura citato: τ "ranging from 4.5 to 32 yr"; Petrovay & Talafha (2019): τ = 5–10 anni compatibile, τ > 10 anni inversione del dipolo troppo tardiva.

**(5) Incertezze.** Nessun modello d'errore esplicito, nessuna metrica numerica di accordo (né RMS né χ²): i confronti con STABLE e WSO sono visivi ("closely tracks", "closely follow"). τ scelto tra "many 2D SFT simulations with different τ" ma solo τ = ∞, 2 e 7 anni mostrati. Nessun confronto con singole regioni a pochi giorni.

**(6) Limiti dichiarati.** Un singolo τ non cattura la diffusione radiale dipendente dal modo (strutture fini non riprodotte: surge deboli, alternanza di flussi sopra 60°); il valore di τ dipende dai parametri di trasporto scelti; da esplorare la sensibilità a profili di diffusività, diffusività superficiale, flusso meridiano e parametri dipendenti dal ciclo; la subduzione del flusso meridiano oltre ~75° non è nel 2D.

**(7) Rilevanza.**
- (a) mappa-vs-bipolo: rilevante — usa regioni estratte da mappe MDI/HMI con morfologia conservata (metodo Yeates 2015) e cita Yeates (2020) secondo cui l'approssimazione bipolare sovrastima il dipolo assiale con regioni SHARP; il τ effettivo dipende dal tipo di sorgente (2 anni con assimilazione completa, 7 anni con sole AR).
- (b) patch evolute vs HMI 1–4.5 d: no metrica; ma lo schema di rilassamento con τrelax = 6 h e peso µ è un riferimento per assimilazione/confronto a cadenza giornaliera.
- (c) bayesiano: no; τ fissato per confronto visivo; utile come prior fisico su τ (≈7 anni per l = 1 con η superficiale 300 km²/s).
- (d) bilancio fonte→polo: rilevante per il termine di decadimento (τ ≈ 7 anni con sole AR elimina la deriva secolare tra ciclo 23 forte e 24 debole); nessun quenching modellato.

## Parte IV — Approssimazione bipolare e contributi delle regioni (schede dell'agente B, lettura integrale)

Testi letti per intero (testo estratto da PDF arXiv): 2009.02299, 2009.02300, 1807.01617, 1712.02185, 1908.04474, 1901.00116, 1406.5564.
Convenzione: "non trovato nel testo" = l'informazione non compare nel testo arXiv letto. Le note "[nota]" sono osservazioni mie sul testo, non risultati degli autori.

Avvertenza sugli autori: il file 2009.02299 è di **Petrovay, Nagy & Yeates** (non Talafha); il 2009.02300 è di **Nagy, Petrovay, Lemerle & Charbonneau**. "Petrovay & Talafha 2019" (A&A 632, A87) è un terzo lavoro, citato in entrambi ma non incluso qui.

---

### Scheda 1 — Petrovay, Nagy & Yeates 2020, "Towards an algebraic method of solar cycle prediction I. Calculating the ultimate dipole contributions of individual active regions"

**(1) Riferimento.** K. Petrovay, M. Nagy, A. R. Yeates, 2020, J. Space Weather Space Clim. (nel testo arXiv: "submitted to Journal of Space Weather and Space Climate"; volume e numero dell'articolo: non trovati nel testo). arXiv:2009.02299v1 (4 set 2020).

**(2) Dati e modello.**
- Nessun dato osservativo: solo SFT 1D (eq. 3, media azimutale dell'eq. 1) e confronto con il dinamo 2×2D di Lemerle & Charbonneau (2017).
- Equazione SFT (eq. 1): advezione da rotazione differenziale e flusso meridiano u(λ) = u0 f(λ), diffusione η, decadimento −Br/τ, sorgente S_r.
- Esperimento di Fig. 1: un bipolo a λ0 = +15°, con ogni polarità gaussiana in latitudine di semilarghezza σ0 = 6°, inserito a t = 0; due casi: τ di fatto infinito e τ più breve del ciclo.
- Griglia di modelli (Sez. 3): u0 da 5 a 20 m/s a passi di 2.5; η da 50 a 750 km²/s a passi di 50; τ = 1000 anni (decadimento di fatto assente: l'effetto di τ è isolato nel fattore esponenziale dell'eq. 4). Quattro profili di flusso: Flow 1 u = u0 sin(2λ) (eq. 8); Flow 2 u0 sin(πλ/λ0) per |λ| < λ0, altrimenti 0 (eq. 9); Flow 3 profilo di Lemerle & Charbonneau (2017), (u0/u0*) erf(V cos λ) erf(sin λ) con u0* = 0.82 e V = 7 (eq. 10); Flow 4 profilo di Wang (2017), 1.08 u0 tanh(λ/6°) cos²λ (eq. 11).
- Modelli SFT confrontati in Fig. 2: Jiang et al. (2014a), Lemerle et al. (2015), Lemerle & Charbonneau (2017), Whitbread et al. (2017), Wang (2017).
- Parametri SFT del modello 2×2D (Sez. 5): "u∗0 = 0.82, u0 = 17 m/s, η = 600 km2/s, τ = 10 yr".
- Regioni: bipoli ideali inseriti istantaneamente; contributo iniziale al dipolo δD1 = 3/(4πR²) Φ dλ cos λ0 (eq. 6), dove dλ è la separazione in latitudine delle polarità.
- Catalogo e tilt: nessun catalogo osservativo; nel confronto i BMR sono estratti dal codice 2×2D. Nel caso "reduced stochasticity" tilt e separazione assumono i valori attesi per flusso e latitudine (eq. 15 e 16a di Lemerle et al. 2015).

**(3) Metodo.**
- Il dipolo a fine ciclo è la somma algebrica dei contributi asintotici delle singole regioni: ΔDn = Σ f∞,i δD1,i e^{(ti − tn+1)/τ} (eq. 4), con f∞ = δD∞/δD1 (eq. 5).
- f∞(λ0) è stimato numericamente su una griglia di modelli SFT 1D e derivato analiticamente nel limite cartesiano di bassa latitudine (Sez. 4.1), con una correzione per la sfericità (Sez. 4.2).
- Validazione (Sez. 5): confronto con un segmento di 80 cicli del dinamo 2×2D.

**(4) Risultati quantitativi chiave.**
- Dipendenza gaussiana universale dalla latitudine: f∞ = A exp(−λ0²/2λR²) (eq. 7, da Jiang et al. 2014a). Vale per tutti i modelli SFT di Fig. 2; "even in an SFT model where active region shapes are determined by assimilation rather than fitted with bipoles, Whitbread et al. (2018) still found a Gaussian" (Sez. 3).
- Larghezza e ampiezza della gaussiana dipendono dai dettagli del modello solo tramite η/Δu, dove Δu = (1/R) du/dλ all'equatore (eq. 12; Fig. 4). Fa eccezione il Flow 4, a picco a latitudine molto bassa (Sez. 4.2).
- Limite analitico: λR = (σ0² + η/(R²Δu))^{1/2} (eq. 22); frazione di flusso transequatoriale Φ∞/Φ1 ≈ dλ/(2^{1/2} π^{1/2} λR) exp(−λ0²/2λR²) (eq. 24).
- Con il campo polare ∝ sinⁿλ: f∞ = (a/λR) exp(−λ0²/2λR²) con a = (2/π)^{1/2}(n+1)/(n+2) (eq. 25); "For n = 8 this yields a = 41.◦16; values for n > 7 are in the range between 40.◦66 and 45.◦7".
- Fit empirico con correzione sferica: λR,fit = g^{1/2}(x) λR,limit (eq. 26–27).
- Interpretazione fisica (Sez. 4.2): la latitudine oltre la quale la diffusione verso l'altro emisfero non compete più con l'advezione è (η/R²Δu)^{1/2}.
- Tempo di transizione: "the asymptotic solution is approximated after a transitional period of 2–3 years only" (Sez. 2, limite 1b).
- Per i parametri di Lemerle & Charbonneau: "λR = 13.◦6 and A = 3.75" (Sez. 5).
- Accuratezza contro il 2×2D (Fig. 5): "The standard deviation of the relative error is 10.1 %" con le proprietà reali dei BMR. Caso a stocasticità ridotta: "standard deviation of the relative error now reaches 21.2 %", eppure "the net dipole moment change is still reproduced with less than 25% error in about 90 % of the cases" (Sez. 5).
- Fig. 1: con τ → ∞ il dipolo finale del singolo bipolo "exceeds the initial value" (δD∞ > δD1 per λ0 = 15°, σ0 = 6°, con i parametri di quella figura).

**(5) Incertezze.**
- Unica misura d'errore: la deviazione standard dell'errore relativo dell'approssimazione algebrica rispetto al dinamo simulato (10.1% e 21.2%).
- Nessun modello d'errore esplicito né confronto bayesiano; nessuna barra d'errore su λR e A.

**(6) Limiti dichiarati.**
- (1a) Dipendenza dai dettagli SFT tramite f∞ e τ.
- (1b) La formula non vale per le regioni emerse negli ultimi 2–3 anni del ciclo.
- (2a) "the assumption that active regions may be represented by the instantaneous introduction of simple bipoles into the simulation is undoubtedly a strong simplification".
- (2b) Il numero di termini da sommare è molto grande (trattato nel Paper II).
- Profilo meridiano incerto e forse variabile; inflow verso le fasce attive non inclusi.
- Nelle applicazioni ai dati reali la rappresentazione bipolare è un'ulteriore fonte d'incertezza (citati Iijima et al. 2019, Jiang et al. 2019, Yeates 2020).

**(7) Rilevanza.**
- (a) Pilota mappa vs bipolo: fornisce l'f∞(λ) di riferimento per bipoli ideali, da confrontare con il rapporto finale/iniziale ottenuto inserendo le mappe SHARP nello stesso SFT; gli autori notano che la gaussiana regge anche con regioni assimilate (Whitbread 2018).
- (b) Confronto con HMI a 1–4.5 giorni: non pertinente; si occupa solo dei contributi asintotici (anni).
- (c) Confronto bayesiano del trasporto: utile come riparametrizzazione; il contributo finale dipende solo da η/Δu (più σ0), quindi η e u0 sono degeneri per il dipolo finale e servono vincoli separati.
- (d) Bilancio fonte → campo polare: offre la somma algebrica (eq. 4) per un bilancio rapido con o senza tilt quenching, perché basta cambiare δD1; la quenching però non è trattata in questo articolo.

---

### Scheda 2 — Nagy, Petrovay, Lemerle & Charbonneau 2020, "Towards an algebraic method of solar cycle prediction II. Reducing the need for detailed input data with ARDoR"

**(1) Riferimento.** M. Nagy, K. Petrovay, A. Lemerle, P. Charbonneau, 2020, J. Space Weather Space Clim. (nel testo arXiv: "submitted"; volume e numero dell'articolo: non trovati nel testo). arXiv:2009.02300v1 (4 set 2020).

**(2) Dati e modello.**
- Dati: solo simulazioni del dinamo 2×2D (Lemerle et al. 2015; Lemerle & Charbonneau 2017), "standard setup"; 647 cicli simulati, "an average of 3073 active regions per cycle" (didascalia di Fig. 1).
- Parametri del metodo algebrico (dal Paper I): "λR = 13.◦6 and a/λR = 3.75" (Sez. 3). I parametri SFT del 2×2D non sono ripetuti qui: rinvio al Paper I (u0 = 17 m/s, η = 600 km²/s, τ = 10 yr).
- Regioni: BMR generati dal 2×2D con proprietà tratte da distribuzioni empiriche; contributo iniziale δD1 = 3/(4πR²) Φ dλ cos λ0 (eq. 4), con dλ = d sin α (nota 1).
- Due rappresentazioni: "fully stochastic" (FS), con separazioni e tilt reali, e "reduced stochasticity" (RS), con tilt e separazione fissati ai valori attesi per flusso e latitudine (eq. 15 e 16a di Lemerle et al. 2015).

**(3) Metodo.**
- Definisce ARDoR = δDU,FS − δDU,RS = f∞ e^{(ti−tn+1)/τ} (δD1,FS − δD1,RS) (eq. 6).
- Ordina le regioni per ARDoR decrescente e usa il metodo "rank-N": ΔD_ARDoR,N = ΔD_RS + Σ_{i=1..N} ARDoR_i (eq. 7).
- Statistica sui 647 cicli; sottocampione di 230 cicli in cui (Σ ARDoR)/ΔD > 0.15.

**(4) Risultati quantitativi chiave.**
- Frazione della deviazione FS−RS spiegata dalle prime N regioni (Tabella 1, 230 cicli), media / mediana / dev. std.:
  - N=1: 0.4977 / 0.4565 / 0.4146
  - N=5: 0.7245 / 0.7490 / 0.3535
  - N=10: 0.8139 / 0.8078 / 0.3136
  - N=20: 0.8838 / 0.8822 / 0.2576
  - N=50: 0.9381 / 0.9472 / 0.1917
  - N=100: 0.9689 / 0.9816 / 0.1324
- Sintesi degli autori: "ARs with the top 10–20 highest ARDoR are sufficient to explain 80–90 % of the deviation"; "Even the single AR with the highest ARDoR alone can explain 50 % of the deviation" (Sez. 3).
- Code: in circa l'8% dei 230 cicli anche il rank-20 non riproduce la deviazione entro ±50%; ΔD resta comunque entro circa ±10%.
- Tabella 2, deviazione standard di (ΔD_N − ΔD)/ΔD: N=0: 0.212; N=5: 0.128; N=10: 0.120; N=20: 0.125; N=50: 0.110; Ntot: 0.101.
- Tabella 2, ordinamento per contributo finale δDU (top N), residui media / mediana / dev. std.: N=50: 4.1280 / 4.1777 / 1.4684; N=250: 1.8958 / 1.7491 / 1.1311; N=750: 0.6003 / 0.4895 / 0.8186. Unità non specificate in tabella; Fig. 1 è "measured in Gauss".
- Confronto tra ordinamenti: "The standard deviation of the rank-5 ARDoR method relative to the simulation result is lower than in the case of ∆D calculated from even the top 750 highest δD contributions".
- Successo per ciclo (Sez. 3 e 4):
  - rank-5: deviazione di ΔD sotto il 15% nell'88% dei cicli, cioè "reproduces the polar field precursor within ±30 % in 88 % of all cycles. This is to be compared to 74 % of the cycles in the RS case" (motivo dichiarato: "∆D is, on average, twice the amplitude of the polar field at minimum");
  - FS, cioè tutte le informazioni: "error below ±30 % in over 97 % of cycles";
  - abstract: "with N = 5 the fraction of cycles where the dipole moment is reproduced with an error exceeding ±30 % is only 12%, ... N = 0 ... 26%".
- Conclusione: "stochastic effects on the intercycle variations of solar activity are dominated by the effect of a low number of large 'rogue' active regions, rather than the combined effect of numerous small ARs."
- Configurazione asimmetrica: citando Iijima et al. (2019), una regione a tilt nullo ma con polarità di estensione diversa ha δD∞ ≠ 0 pur avendo δD1 = 0, perché possiede un momento di quadrupolo (Sez. 2).

**(5) Incertezze.**
- Solo statistiche empiriche sulle distribuzioni dei residui (media, mediana, deviazione standard, istogrammi di Fig. 2 e 4).
- Nessun modello d'errore esplicito né trattazione bayesiana.

**(6) Limiti dichiarati.**
- Per selezionare le prime N bisogna calcolare l'ARDoR di tutte le regioni: servono "proxies" di ARDoR.
- In previsione posizioni e flussi non sono noti.
- I dati osservativi sono incompleti per le regioni piccole; il momento di inserimento è arbitrario; la rappresentazione a singolo bipolo è dubbia per regioni complesse.
- Il test è solo su cicli simulati del 2×2D con BMR bipolari.
- Elenca i cataloghi osservativi disponibili: Wang & Sheeley 1989; Yeates et al. 2007; Whitbread et al. 2018; Jiang et al. 2019; Li & Ulrich 2012 (8 705 gruppi, 30 623 misure giornaliere, MWO+MDI); Virtanen et al. 2019b (KP/SOLIS+HMI, cicli 21–24).

**(7) Rilevanza.**
- (a) Mappa vs bipolo: suggerisce di limitare il confronto mappa/bipolo alle poche regioni a ARDoR alto, dove la rappresentazione conta di più.
- (b) Confronto con HMI a 1–4.5 giorni: non pertinente.
- (c) Confronto bayesiano: dà benchmark di errore del bilancio algebrico (dev. std. relativa 0.101–0.212) da confrontare con quelli di un modello d'errore esplicito; non è un modello d'errore.
- (d) Bilancio con/senza quenching: il caso RS (tilt atteso per flusso e latitudine) è l'analogo di un bilancio "Joy medio"; la differenza FS−RS separa il contributo del rumore di tilt e separazione dal termine sistematico, utile per isolare l'effetto della quenching dal rumore.

---

### Scheda 3 — Whitbread, Yeates & Muñoz-Jaramillo 2018, "How many active regions are necessary to predict the solar dipole moment?"

**(1) Riferimento.** T. Whitbread, A. R. Yeates, A. Muñoz-Jaramillo, 2018, ApJ 863(2), 116 (riferimento completo citato nei Paper I e II; il preprint letto riporta solo "Draft version"). arXiv:1807.01617v1 (4 lug 2018).

**(2) Dati e modello.**
- Strumenti: mappe sinottiche NSO Kitt Peak e SOLIS, 180 pixel in seno-latitudine × 360 in longitudine, cicli 21, 22 e 23.
- Intervalli dei cicli (Sez. 2): C21 1976-05-01 → 1986-03-10; C22 → 1996-06-01; C23 → 2008-08-03.
- Modello: SFT 2D di Yeates et al. (2015), eq. 2.1, risolto in potenziale vettore alle differenze finite su griglia 180 × 180 (seno-latitudine × longitudine).
- Flusso meridiano v(θ) = −v0 sin^p θ cos θ (eq. 2.2); rotazione differenziale di Snodgrass & Ulrich (1990), ω = 0.521 − 2.396 cos²θ − 1.787 cos⁴θ deg/day (eq. 2.4).
- Condizione iniziale B0 |cos θ|⁷ cos θ (eq. 2.3).
- Parametri ottimali (Tabella 1, algoritmo genetico PIKAIA, ottimizzati sul diagramma a farfalla osservato): "η 466.8 [325.7, 747.3] km² s⁻¹; v0 9.2 [5.6, 11.9] m s⁻¹; p 2.33 [1.12, 3.95]; τ 10.1 [3.6, 31.9] yr; B0 6.7 [0.0, 15.0] G". Le parentesi sono gli "acceptable ranges"; tutte le simulazioni usano i valori ottimali, fissi per i tre cicli.
- Soglia di assimilazione "Bpar = 39.8 G".
- Regioni: non sono bipoli. Pixel reali della mappa sinottica (non lisciata) sopra soglia, individuati come gruppi connessi dopo uno smoothing gaussiano (σ = 3) del valore assoluto; inseriti il giorno del passaggio al meridiano centrale e in sostituzione del campo preesistente, con correzione per preservare il flusso netto locale. I ritorni nella rotazione successiva sono trattati come regioni nuove.
- Numero di regioni: 844 (C21), 846 (C22), 951 (C23). Alcune "regioni" sono cluster.
- Tilt: "a 'tilt angle' is no longer a sensible measure"; usano il momento di dipolo assiale relativo iniziale; nessun catalogo di tilt.
- Appendice A: rianalisi senza decadimento (τ → ∞).

**(3) Metodo.**
- Ogni regione i evolve da sola (eq. 2.5), sfruttando la linearità approssimata dell'SFT.
- Contributo relativo: D_rel(i)(t) = D(i)(t) / [Dtot(tend) − Dtot(tstart)] (eq. 2.6).
- Esperimenti: tenere o rimuovere le prime 10, 100, 250, 500 e 750 regioni ordinate per |D_rel(tend)| (Fig. 3); ordinare per flusso (Fig. 4); analizzare la dipendenza da latitudine, flusso e D_rel iniziale (Fig. 5–6) e i diagrammi a farfalla (Fig. 7–9).

**(4) Risultati quantitativi chiave.**
- Numero di regioni necessarie, ordinando per contributo (Sez. 3, Fig. 3a):
  - C21: "Incorporating the largest 750 contributors of the 844 regions makes only a little difference (a decrease of 1.6%), but using 500 regions corresponds to a reduction of 7%";
  - C22: "As few as 500 of the 846 regions can be used with a shortfall of just 1.3%";
  - C23: "Even when the largest 750 contributors of the 951 regions are assimilated ... (a decrease of 4.7%)".
- Conclusione: 500 regioni bastano per C21 e C22, "at least 750 regions are required" per C23.
- Ruolo dei primi contributori: "the top ∼10% of contributors (that is, about 100 of them) determine the rapid short-term changes"; con le prime 100 il campo polare del C23 non si inverte. Rimuovendo le prime 10, il dipolo finale è sovrastimato in C21 e C23 e sottostimato in C22.
- Ordinamento per flusso (Fig. 4):
  - C21: 80% di Dtot(tend) con meno del 40% delle regioni (soglia del top 40% "∼ 4–4.5 × 10^21 Mx");
  - C22: 55% delle regioni per l'80%;
  - C23: inizialmente circa 0.5 Dtot, poi quasi piatto per un altro 30% delle regioni;
  - "when 60% of the strongest regions are incorporated (i.e. regions with flux above about 2 × 10^21 Mx), the three cycles reach 80% of the final Dtot";
  - con il 90% delle regioni (soglia "approximately 5 × 10^20 Mx") tutti e tre i cicli arrivano vicino a Dtot(tend).
- Dipendenza dalla latitudine (Sez. 4.1, Fig. 5): i contributori più significativi emergono sotto ±20°, i più grandi sotto ±10°. Pochi contributori grandi superano 1.5 × 10^22 Mx (C21); nel C23 i maggiori sono sotto 2 × 10^22 Mx; nel C22 alcuni superano 3 × 10^22 Mx. "there were no significant contributors with fluxes less than 1 × 10^21 Mx" (Sez. 5).
- Rapporto D_rel finale/iniziale in bin di 5° (Fig. 6): "down to ±20° the relationship between initial and final Drel is practically identical across the three cycles"; nel bin 0–5° del C23 la pendenza è molto più ripida, ma il bin ha pochi punti. Fit gaussiano del rapporto D_rel finale/iniziale: ∝ exp(−λ²/252) (λ in gradi; λR ≈ 11.2°; Fig. 6).
- Conclusione chiave: "once the initial dipole moment of a given region has been measured, we can predict the long-term dipole moment contribution using emergence latitude alone" (abstract); in Sez. 5 aggiungono "and the flux decay parameter τ".
- Senza decadimento (App. A): "Wang & Sheeley (1991) found that about 54% of the axial dipole moment came from about 10.7% of regions, and here we find a similar result" per C21 e C22, non per C23. Nel C23 il campo polare si inverte appena con 250 regioni.
- Interpretazione: il dipolo debole a fine C23 può essere dovuto a pochi contributori negativi a bassa latitudine, tra cui un cluster transequatoriale intorno al 2002.

**(5) Incertezze.**
- Barre di errore standard sulle pendenze per bin (Fig. 6): "The standard errors for these fits are very small".
- Intervalli "acceptable" dei parametri dall'ottimizzazione, non propagati.
- Nessun modello d'errore esplicito sulle mappe né trattazione bayesiana.
- La linearità è dichiarata "only approximate" (sostituzione del flusso preesistente, regioni ricorrenti).

**(6) Limiti dichiarati.**
- Con la soglia ottimale si estraggono meno regioni che in altri studi (cluster contati come una regione).
- Le regioni ricorrenti sono trattate come nuove.
- Il tilt non è definibile per le regioni multipolari.
- L'effetto delle regioni tardive sul ciclo successivo non è valutabile con il solo SFT ("requires simulation of the interior").
- Tutte le conclusioni valgono per i parametri ottimali.

**(7) Rilevanza.**
- (a) Mappa vs bipolo: è il riferimento metodologico più vicino (inserimento di pixel reali al meridiano centrale con sostituzione del campo, Bpar = 39.8 G). Non fa però il confronto diretto con bipoli nello stesso SFT: va fatto nel pilota.
- (b) Confronto con HMI a 1–4.5 giorni: non fatto (assimilazione e confronto solo su scala di cicli); la scelta del giorno di inserimento al meridiano centrale è una variabile da tenere presente.
- (c) Confronto bayesiano: dà intervalli plausibili dei parametri SFT (η 325.7–747.3 km²/s, v0 5.6–11.9 m/s, τ 3.6–31.9 yr) utilizzabili come prior larghi; il metodo d'ottimizzazione (PIKAIA sul diagramma a farfalla) non è bayesiano.
- (d) Bilancio fonte → campo polare: mostra che centinaia di regioni (500–750 su 844–951) sono necessarie se ordinate per contributo e che le regioni sotto 1 × 10^21 Mx sono poco influenti singolarmente; serve per decidere la soglia di flusso nel bilancio SHARP. La quenching non è trattata.

---

### Scheda 4 — Nagy, Lemerle, Labonville, Petrovay & Charbonneau 2017, "The Effect of 'Rogue' Active Regions on the Solar Cycle"

**(1) Riferimento.** M. Nagy, A. Lemerle, F. Labonville, K. Petrovay, P. Charbonneau, 2017, Sol. Phys. 292, 167 (DOI 10.1007/s11207-017-1194-0, come citato nei Paper I e II; il preprint ha il DOI in bianco). arXiv:1712.02185v1 (6 dic 2017).

**(2) Dati e modello.**
- Modello: dinamo cinematico 2×2D di Babcock-Leighton (Lemerle et al. 2015 = L2015; Lemerle & Charbonneau 2017 = L2017), che accoppia un SFT 2D (eq. 5) a un dinamo a trasporto di flusso (FTD) assisimmetrico (eq. 3–4).
- Parametri SFT: "ηR ≈ 10^12 − 10^13 cm² s⁻¹" (= 100–1000 km²/s); termine di decadimento −BR/τR, il cui valore non è indicato in questo testo (il Paper I riporta τ = 10 yr, u0 = 17 m/s, η = 600 km²/s per L2017).
- Flusso meridiano: "modified form of the flow profile of van Ballegooijen and Choudhuri (1988)", ampiezza non trovata nel testo. Rotazione differenziale di Charbonneau et al. (1999).
- Soluzione di riferimento definita da 11 parametri ottimizzati con algoritmo genetico sul diagramma a farfalla delle macchie.
- Regioni: BMR generati stocasticamente da una funzione di emergenza; flusso, separazione e tilt estratti da distribuzioni empiriche (App. A di L2015); taglio a ±70°.
- Tilt quenching nel dinamo: αq = α / [1 + (Bφ/Bq)²] (eq. 6), "largely ad hoc".
- Nessun dato osservativo usato direttamente.

**(3) Metodo.**
- Rimozione di singole "rogue" BMR spontanee (Fig. 1, 3, 4, 5).
- Ensemble di 5 simulazioni con il generatore casuale reinizializzato (Fig. 2).
- Inserimento sistematico di una BMR test (Tabella 1, col. 6: F = −1.39 × 10^23 Mx, α = 13.98°, d = 30.97°, δDBMR = −0.1810 × 10^23 Mx), variando fase, flusso (a fattori 2), tilt (0–25° a passi di 5°), separazione (circa 16–41° a passi di 5°) e colatitudine (85° → 55° a passi di 5°).
- Statistica di asimmetria emisferica su 540 cicli (eq. 8–10).
- Stima d'ordine zero: δDBMR ≈ F d sin α sin θ (eq. 11).

**(4) Risultati quantitativi chiave.**
- Il dipolo a fine ciclo correla con l'ampiezza del ciclo successivo con "r ≈ 0.9", con quella del ciclo in corso con "r ≈ 0.25" (Sez. 2, da L2017).
- Bilancio di flusso: "the polar cap flux ... accounts for less than one percent of the total emerging (unsigned) BMR flux"; un dipolo al 10⁻³ richiede conservazione del flusso migliore di 10⁻⁵ (Sez. 2).
- Polar cap flux "a few ≈ 10^22 Mx", simile al flusso di una sola grande regione (Sez. 3).
- Predicibilità (Fig. 2): divergenza "approximately one pseudo-SSN cycle period after this reset"; la finestra più lunga si ha a partire dal minimo.
- Caso rogue di Fig. 1 (Tabella 1, col. 2: F = 2.43 × 10^23 Mx, α = −8.65°, d = 31.64°, δDBMR = −0.2014 × 10^23 Mx, anti-Joy). Rimuovendola il ciclo successivo parte quasi 2 anni prima e "reaches a peak amplitude more than twice higher and over two years sooner".
- Spegnimento del dinamo (Sez. 4.1): una BMR con F = −7.04 × 10^23 Mx (col. 3) spegne il dinamo; con metà del flusso l'effetto scompare, anche 5° più vicino all'equatore.
- Riavvio del dinamo (Sez. 4.2): una BMR con F = −3.58 × 10^23 Mx (col. 4) riavvia un dinamo morente.
- Asimmetria emisferica su 540 cicli: correlazione tra asimmetria del flusso polare (calotta entro 20° dal polo) al ciclo i e asimmetria di attività al ciclo i+1 "r = 0.7430"; con lo sfasamento N–S "r = −0.7174" (Fig. 6). Nel caso di Fig. 5 la rimozione della rogue riduce del 30% l'ampiezza sud.
- Fase (Sez. 5.1): effetto massimo al massimo del ciclo; "The amplitude of the next cycle can be lower (higher) by up to 100%"; durata del ciclo modificata "by up to two years".
- Tilt (Sez. 5.3): "at α = 25◦ the amplitude of the subsequent simulated cycle can increase by up to 200%".
- Latitudine (Sez. 5.4): "20◦ from the equator there is still about a 50% effect on the amplitude of the subsequent cycle".
- Flusso, tilt e separazione agiscono tramite la sola combinazione δDBMR (Fig. 11, buon accordo delle curve).

**(5) Incertezze.**
- Misura rms∆ = √⟨((Xref − Xtest)/Xref)²⟩, media sulle simulazioni (Sez. 5.5).
- Ensemble di 5 realizzazioni (intervallo min/max).
- Nessun modello d'errore osservativo né trattazione bayesiana.

**(6) Limiti dichiarati.**
- Modello cinematico con flussi stazionari.
- La forma della quenching è ad hoc.
- L'eq. 11 dà solo il contributo iniziale, che SFT trasforma poi fino al valore asintotico.
- Discordanza con Hazra, Choudhuri & Miesch (2017) sulla dipendenza dalla latitudine, origine non chiarita.
- Il record osservativo dettagliato copre poche decine di cicli, quindi le regioni più grandi osservate non sono un limite superiore.

**(7) Rilevanza.**
- (a) Mappa vs bipolo: indiretta, perché usa solo BMR bipolari; l'eq. 11 è la formula del δD iniziale bipolare da confrontare con il δD della mappa.
- (b) Confronto con HMI a 1–4.5 giorni: non pertinente.
- (c) Confronto bayesiano: non pertinente come metodo; utile la richiesta di conservazione del flusso a 10⁻⁵ come requisito numerico per qualunque likelihood sul dipolo.
- (d) Bilancio con/senza quenching: unico testo del gruppo con una forma esplicita di tilt quenching (eq. 6, dipendente da Bφ interno). Mostra che singole regioni grandi possono cambiare molto il ciclo successivo (effetto massimo all'equatore, ancora ~50% a 20° di latitudine), quindi l'effetto della quenching va separato dal rumore delle rogue.

---

### Scheda 5 — Iijima, Hotta & Imada 2019, "Effect of morphological asymmetry between leading and following sunspots on the prediction of solar cycle activity"

**(1) Riferimento.** H. Iijima, H. Hotta, S. Imada, 2019, ApJ 883(1), 24 (DOI 10.3847/1538-4357/ab3b04, come citato nei Paper I e II). arXiv:1908.04474v1 (13 ago 2019).

**(2) Dati e modello.**
- Modello: SFT 1D (eq. 1), senza termine di decadimento τ (non presente nell'equazione).
- Flusso meridiano "analytical expression ... described in van Ballegooijen et al. (1998)"; ampiezza u0 non trovata nel testo.
- Diffusività: "The turbulent magnetic diffusivity was set to 250 km2/s".
- Numerica: griglia di 0.176° (circa 2.14 Mm); differenze centrate al secondo ordine; Runge–Kutta SSP al secondo ordine.
- BMR (Sez. 2.2): due gaussiane sferiche (eq. 3–4) con larghezze δ^L e δ^F e bilancio di flusso Bmax^L (δ^L)² ≈ Bmax^F (δ^F)² (eq. 11).
- Asimmetria: fδ = (δ^F/δ^L)² ≈ Bmax^L/Bmax^F (eq. 13).
- Tilt α = g_inflow Tn √|λ| con g_inflow = 0.7 e Tn = 1.4 (test sulla singola BMR, Sez. 3.2), come in Cameron et al. (2010); separazione Δβ = 2.5 δ^L.
- Area delle macchie: soglia BT e soluzione con la funzione W di Lambert (eq. 14–22); fspot = A^F_spot/A^L_spot (eq. 23); flusso totale Φtot = c BT Aspot (eq. 26), con c ≥ cmin = 2e/(1 + fspot) (eq. 27).
- Cicli 21–24 (Sez. 5): catalogo USAF/NOAA SOON; area e posizione al massimo d'area del gruppo; gruppi sotto 100 msh esclusi. Tilt dalla formula di Cameron et al. (2010) con Tn per ciclo.
- Condizione iniziale: soluzione quasi stazionaria di van Ballegooijen et al. (1998).
- Riferimento osservativo: dipolo assiale WSO. Mappe NSO KPVT+SOLIS calibrate su WSO con due fattori (prima e dopo CR 1863) per KPVT e uno costante per SOLIS (App. C).

**(3) Metodo.**
- Prova con una sola gaussiana: flusso netto nell'emisfero sud dopo 5 anni, normalizzato al flusso della gaussiana (eq. 12), in funzione di δ e λc (Fig. 2).
- Prova con un singolo BMR per fδ = 1.0, 1.5 e 2.0 (Fig. 3).
- Stima di fδ dall'asimmetria osservata delle aree delle macchie (Sez. 4, Fig. 5).
- Simulazione dei cicli 21–24 con fspot = 0.4 (da Tlatov et al. 2014) e con fspot = 1.0. L'ampiezza della condizione iniziale e BT sono ottenute per minimi quadrati (norma L2) sul dipolo WSO; c − cmin e T21–T24 su griglia (Tabella 1: c − cmin 0–5 a passi di 0.5; Tn 0.5–2.0 a passi di 0.1).

**(4) Risultati quantitativi chiave.**
- Dimensione della singola gaussiana (Sez. 3.1): "the ratio of the normalized hemispheric flux between δ = 10 [deg] and δ = 1 [deg] is 1.3, 2.1, and 9.8 at the central latitude of 5, 10, and 20 deg". Contraddice l'ipotesi che la dimensione iniziale non conti (van Ballegooijen 1998, Baumann 2004, Cameron 2010).
- BMR simmetrico (fδ = 1.0): "several percents" del flusso leader attraversano l'equatore; massimo contributo a circa 5–10° di latitudine.
- fδ = 1.5: contributo ridotto soprattutto per λc > 15°. fδ = 2.0: per λc > 5° il BMR "prevents the natural formation of the polar magnetic field" (Fig. 3). I BMR spazialmente più estesi sono più sensibili all'asimmetria.
- Asimmetria stimata: con fspot ≈ 0.4, "we obtain the BMR asymmetry fδ ∼ 1.3 − 2.2 for cmin ≤ c ≤ 6"; esempio di Fig. 4 con fδ = 2.25 (fspot = 0.4, c = cmin, Aspot = 1000 msh, Bspot = 1.53 BT).
- Cicli 21–24 (Tabella 2):
  - fspot = 1.0: BT = 1830 G, c − cmin = 0.0, T21–T24 = 1.0, 1.4, 1.1, 1.9, errore rms 3.50 G;
  - fspot = 0.4: BT = 1670 G, c − cmin = 0.0, T21–T24 = 1.4, 1.5, 1.3, 1.6, errore rms 2.18 G.
  - Abstract: "reduces the root-mean-square difference from the observed axial dipole strength by 30–40 percent".
- Con asimmetria l'inversione del dipolo arriva prima e più vicina all'osservazione. Riproduce il minimo lungo e piatto 23/24 (Fig. 7), mentre il caso simmetrico amplifica il dipolo fino a fine ciclo.
- Diagramma a farfalla più "grainy" con fspot = 0.4, in miglior accordo con NSO nei cicli 21–22; la scelta resta non decidibile nei cicli 23–24 (Sez. 5).
- Rilassamento dell'asimmetria per sola diffusione (App. B): t ≈ max(δ0^L, δ0^F)²/(4η); "With the magnetic diffusion of 250 km2/s and the spatial size of 4 deg, the time scale becomes approximately 27 days". Tempo perché la dimensione diventi confrontabile con la latitudine: circa 171 giorni × (λc/10°)² × (250/η) (eq. B9).
- Campo polare medio su |λ| ≥ 55° confrontato con WSO (Fig. 9): migliore la tempistica dell'inversione, ma variazione simulata troppo grande, specie nel ciclo 21.

**(5) Incertezze.**
- Solo l'errore rms del dipolo rispetto a WSO (Tabella 2).
- Ottimizzazione a griglia e minimi quadrati, senza intervalli di confidenza sui parametri.
- Nessun modello d'errore esplicito per WSO o NSO né trattazione bayesiana.
- La calibrazione NSO→WSO è dichiarata di "marginal accuracy for rough comparison".

**(6) Limiti dichiarati.**
- fspot è assunto costante in tempo e latitudine, mentre Tlatov et al. (2014) ne riportano variazioni.
- Con Muraközy et al. (2014) il rapporto delle aree sarebbe circa 0.8 invece di 0.4 (nel testo compare come "δspot", refuso per fspot).
- La gaussiana è idealizzata; le regioni non sono sempre bipolari.
- Tutta la dipendenza dal ciclo è attribuita a Tn, mentre altre cause sono possibili (flusso meridiano variabile, convezione, strumenti).
- L'ottimizzazione è solo sul dipolo; suggeriscono una sorgente basata su magnetogrammi osservati (Yeates et al. 2015) per superare questi limiti.

**(7) Rilevanza.**
- (a) Mappa vs bipolo: centrale. Mostra che la morfologia (dimensione delle patch, asimmetria leader/follower) che un bipolo simmetrico ignora cambia il contributo polare (rms −30/40%); un pilota mappa SHARP vs bipolo nello stesso SFT ne misurerebbe direttamente l'effetto. Il rapporto dei flussi transequatoriali tra δ = 10° e δ = 1° (1.3, 2.1, 9.8) indica che la larghezza del bipolo è un parametro critico.
- (b) Confronto con HMI a 1–4.5 giorni: rilevante il tempo di rilassamento dell'asimmetria (circa 27 giorni per 4° con η = 250 km²/s). In 1–4.5 giorni la diffusione cambia poco la forma, quindi il confronto a breve termine misura soprattutto la deformazione non diffusiva (moti propri, emergenza); è un'inferenza mia dalla formula B11, non un risultato degli autori.
- (c) Confronto bayesiano: esempio di ottimizzazione deterministica (L2 più griglia) senza modello d'errore; mostra la degenerazione tra Tn (tilt) e morfologia (i Tn ottimali cambiano con fspot).
- (d) Bilancio con/senza quenching: i Tn ottimali per ciclo (fspot = 0.4: 1.4, 1.5, 1.3, 1.6; fspot = 1.0: 1.0, 1.4, 1.1, 1.9) mostrano che un tilt dipendente dal ciclo (forma di quenching) è degenere con l'asimmetria morfologica. Un bilancio con/senza quenching deve quindi controllare la morfologia della sorgente.

---

### Scheda 6 — Jiang, Song, Wang & Baranyi 2019, "Different contributions to space weather and space climate from different big solar active regions"

**(1) Riferimento.** J. Jiang, Q. Song, J.-X. Wang, T. Baranyi, 2019, ApJ 871(1), 16 (DOI 10.3847/1538-4357/aaf64a, come citato nei Paper I e II). arXiv:1901.00116v1 (1 gen 2019).

**(2) Dati e modello.**
- Caso di studio: AR 12673 (βγδ) e AR 12674 (β), settembre 2017. Mappa sinottica SDO/HMI di CR 2195 (12 set – 10 ott 2017), "A calibration factor to MDI/SOHO of 1.3 is adopted here (Liu et al. 2012)". Le regioni sono isolate alla seconda traversata del meridiano centrale (AR 12682 e 12683).
- Statistica: catalogo DPD (Debrecen) per area, posizione e tilt; GOES per i brillamenti; classificazione Mount Wilson (1976–2004) e NOAA/USAF/SOON (2005–2017); 567 AR con area > 800 µHem, 1976–2017.
- Modello SFT: quello di Jiang et al. (2015, 2018). I parametri di trasporto non sono elencati in questo testo ("All of the transport parameters are constrained from the available observations"), quindi η, u0, profilo e τ: non trovati nel testo.
- Risoluzione: armoniche sferiche fino a l = 64 con finestra di Hann; griglia 360 × 180; ogni corsa dura 10 anni.
- Campo polare medio tra ±60° e ±75°; dipolo dalle eq. 4–5 di Jiang & Cao (2018).
- Regioni: mappe osservate isolate, non bipoli. Bilanciamento del flusso: per AR 12674, positivo 1.18 × 10^22 e negativo −1.60 × 10^22 Mx, ogni pixel positivo aumentato del 35.6% (totale assimilato 3.13 × 10^22 Mx); per AR 12673, +1.74/−1.85 × 10^22 Mx, totale 3.50 × 10^22 Mx. Conversione da seno-latitudine a latitudine uniforme.
- Tilt (DPD, entro 60° dal meridiano centrale): AR 12673 α = 7.0°, σα = 43.16°; AR 12674 α = 22.2°, σα = 2.87° (Tabella 1).

**(3) Metodo.**
- Simulazione SFT separata delle due regioni assimilate come mappe; confronto qualitativo con il diagramma a farfalla HMI (Fig. 5).
- Statistica con indice di brillamento FI (eq. 1) e indice di dipolo DI = As sin|α| exp(−λ²/110.0) (eq. 2), con As = A + Af e area facolare Af = 414 + 21A − 0.0036A² µHem.

**(4) Risultati quantitativi chiave.**
- AR 12674 (β): campo polare finale ±0.08 G; "The final axial dipole moment Df is 0.044 G"; equilibrio N–S dopo circa 6 anni.
- AR 12673 (βγδ): campo polare finale −0.06 e +0.06 G; |D| = 0.034 G con segno opposto a quello atteso, cioè indebolisce il dipolo del ciclo 24. "An initial strongly positive D ends up with a strongly negative value". Il valore numerico di D0 non è riportato nel testo.
- Meccanismo: la polarità transequatoriale "2" domina il D finale, mentre le polarità "3–4" a latitudine più alta dominano D0. "The widely adopted methods, which use the tilt angle to simplify the initial configuration, cannot get the reversal of the axial dipole moment presented here" (Sez. 2.3).
- Scala: dai dati di Jiang et al. (2018) il dipolo totale per ciclo vale 8.2, 7.4 e 4.3 G (cicli 21–23), in media 6.6 G; quindi "about 150 ARs of such kind, which correspond to less than 7% of all ARs are enough" (ipotizzando polarità tutte normali).
- Indici delle due regioni: DI 27.34 (12673) e 33.47 (12674); FI 2978.8 e 36.6.
- Statistica sulle 567 AR:
  - 42% semplici, 58% complesse; area media 1116 e 1453 µHem;
  - |tilt| medio circa 10.5° (contro 5.29° di Baranyi 2015, che è il tilt medio con segno dei soli gruppi bipolari del pilota MW 1961–67); σα medio 10.9° (semplici) e 12.2° (complesse);
  - DI > 10 nel 42.7% delle semplici e nel 49.7% delle complesse;
  - FI > 100 nell'81.1% delle complesse; FI < 200 nell'85.0% delle semplici;
  - correlazione FI–area r = 0.44 (complesse) e 0.30 (semplici), con fit FI = 10^−2.31 A^1.53 e 10^−2.74 A^1.48; nessuna correlazione DI–area nel campione;
  - il 30% delle AR sopra 1000 µHem produce brillamenti oltre X1.

**(5) Incertezze.**
- Nessuna incertezza sui D finali.
- σα è dato come dispersione del tilt nel passaggio sul disco; "complex ARs usually have large variations of tilt angles, which cause a large uncertainty for the estimation of DI" (non quantificata).
- Nessun modello d'errore esplicito né trattazione bayesiana.

**(6) Limiti dichiarati.**
- DI "is less realistic than the method used in Section 2 ..., especially for the δ-type ARs" e non distingue il segno.
- Lo sbilanciamento di flusso è corretto ad hoc; parte del flusso può essersi cancellata prima dell'assimilazione.
- Le perturbazioni transitorie del campo polare (plume) non sono trattate.
- La classificazione semplice/complessa è semplificata.
- Il confronto con HMI è qualitativo ("remnants of other ARs make the observed structures not that clear").

**(7) Rilevanza.**
- (a) Mappa vs bipolo: rilevantissimo. Su HMI la mappa reale di una regione δ produce un D finale di segno opposto al D0; secondo gli autori un bipolo costruito dal tilt non riprodurrebbe l'inversione (argomento, non simulato); è un caso-test diretto per il pilota (stesse AR, stessa era HMI).
- (b) Confronto con HMI a 1–4.5 giorni: rilevante la scelta di assimilare alla seconda traversata del meridiano centrale, perché la configurazione cambia molto durante l'emergenza; il loro confronto con HMI però è solo qualitativo e su anni.
- (c) Confronto bayesiano: non pertinente; i ritocchi ad hoc (+35.6% sui pixel positivi, fattore 1.3 HMI→MDI) sono fonti d'errore da modellare esplicitamente.
- (d) Bilancio con/senza quenching: utili gli ordini di grandezza (contributo di una grande AR circa 0.04 G contro circa 6.6 G per ciclo) e il fatto che regioni complesse possano dare contributi di segno anomalo indipendentemente dal tilt medio. La quenching non è trattata.

---

### Scheda 7 — Jiang, Cameron & Schüssler 2014, "Effects of the scatter in sunspot group tilt angles on the large-scale magnetic field at the solar surface"

**(1) Riferimento.** J. Jiang, R. H. Cameron, M. Schüssler, 2014, ApJ 791, 5 (DOI 10.1088/0004-637X/791/1/5, come citato nel Paper I e in Nagy et al. 2017). arXiv:1406.5564v1 (21 giu 2014).

**(2) Dati e modello.**
- Tilt: Kodaikanal (30 476 gruppi) e Mount Wilson (28 245 gruppi), in bin logaritmici di area umbrale AU (Tabella 1).
- Sorgente SFT: gruppi RGO; ogni gruppo è un BMR con gaussiane modificate (Baumann et al. 2004), inserito al massimo d'area; polarità secondo Hale.
- Tilt α = 0.7 Tn √|λ| + ε (eq. 4), con T14 = 1.5, T17 = 1.3, T19 = 1.0 (Tn da Jiang et al. 2011a); il fattore 0.7 è calibrato da Cameron et al. (2010), forse per gli inflow.
- Rumore ε gaussiano a media nulla con σα = −11 log(AU) + 35 (eq. 1).
- SFT 2D (eq. 2) senza termine di decadimento.
- Flusso meridiano di van Ballegooijen et al. (1998): υ0 sin(180° λ/λ0) per |λ| ≤ λ0, "with υ0 = 11 m s⁻¹ and λ0 = 75◦" (eq. 3).
- "η = 250 km² s⁻¹"; rotazione differenziale di Snodgrass (1983).
- Armoniche sferiche fino a l = 63; Runge-Kutta al quarto ordine; codice di Baumann et al. (2004).
- Ciclo 17 (1933.8–1944.2, simulato fino a 1946.2); condizione iniziale dalla simulazione estesa di Cameron et al. (2010).
- Polo medio oltre ±75° (eq. 6); D (eq. 7); D<55 e S<55 (eq. 8–9).

**(3) Metodo.**
- 50 realizzazioni Monte Carlo di ε per il ciclo 17, confrontate con il caso senza scatter.
- 5 × 50 corse con scatter limitato a un bin d'area (Tabella 4) e 5 × 50 limitate a un bin di latitudine (Tabella 5).
- Stesse analisi per i cicli 14 e 19 (Tabella 6).
- BMR singolo a latitudini 0–40° (Fig. 6): AU = 1000 µH, flusso 6 × 10^21 Mx, tilt 80°.

**(4) Risultati quantitativi chiave.**
- Scatter osservato del tilt (Tabella 1): σα da circa 30° (AU < 6.3 µH) a circa 7–15° (AU > 251 µH), cioè "σα = −11 ∗ log(AU) + 35" (eq. 1, Fig. 2). Nessuna dipendenza significativa dalla latitudine (Tabella 2: 29.1–31.1° per KOD, 29.6–30.9° per MWO). Tilt medio 4.3–6.8° nei bin con N ≥ 84 (2.62° nell'ultimo bin KOD, N = 30).
- Ciclo 17 (Tabella 3):
  - |D| massimo 2.68 G senza scatter, "2.73 ± 0.78" con scatter;
  - |BNP| 9.46 contro 8.82 ± 3.05 G; |BSP| 10.82 contro 12.02 ± 3.18 G;
  - S<55 1.27 contro 1.50 ± 0.18 G.
  - Abstract: "The average axial dipole moment at the end of cycle 17 ... was 2.73G. The tilt angle scatter leads to an uncertainty of 0.78 G (standard deviation)"; Sez. 4.2: "about 30% of the average value".
- Indipendenza dalla forza del ciclo (Tabella 6): ciclo 14 |D| = 2.01 ± 0.81 G (40%); ciclo 19 2.21 ± 0.76 G (34%); ciclo 17 28%. "In absolute terms, the scatter in the dipole moments for cycles 14, 17 and 19 are almost the same: 0.8G, 0.78G, and 0.75G" (Sez. 4.5, con 0.81, 0.78 e 0.76 nel testo precedente).
- Dimensione (Tabella 4): il contributo di ciascun bin alla dev. std. di D "scales roughly as 1/√N"; dev. std. di D per bin AU: 0–28: ±0.16; 28–56: ±0.24; 56–94: ±0.33; 94–160: ±0.45; 160–max: ±0.48 G (N = 2496, 514, 294, 179, 84). L'effetto delle regioni effimere è atteso trascurabile.
- Latitudine (Tabella 5, dev. std. di |D|): 25°–max ±0.01; 15–25° ±0.08; 10–15° ±0.36; 5–10° ±0.57; 0–5° ±0.35 G (N = 436, 1249, 932, 729, 223). "sunspot groups emerging below 15◦ contribute much more strongly to the uncertainties"; massimo nel bin 5–10°.
- BMR singolo (Fig. 6):
  - emergenza transequatoriale (0°): plateau del dipolo "0.9 G, corresponding to polar fields of ±3.7 G", circa il 20% del dipolo e del campo polare di tutto il ciclo 17, con circa metà del flusso cancellata all'equatore;
  - a 30–40° il dipolo decade;
  - D finale ∝ F sin α exp(−λ²/110), cioè gaussiana con "HWHM in latitude of 8.8◦".
- Struttura alle basse latitudini: lo scatter aumenta S<55 di circa il 40% in una corsa e il massimo medio di circa il 20% (Sez. 4.2; 1.27 → 1.50 in Tabella 3).
- Sintesi: "may change by about ±30% (compared to its mean value) owing to random fluctuations of the tilt angles".

**(5) Incertezze.**
- Modello d'errore esplicito per la sorgente: ε gaussiano con σα(AU) misurato (con errori a 1σ dai fit gaussiani, Tabella 1 e Fig. 2), propagato con 50 realizzazioni Monte Carlo come deviazione standard delle quantità.
- Nessuna incertezza sui parametri di trasporto (fissi).
- Nessun confronto bayesiano con osservazioni del campo.

**(6) Limiti dichiarati.**
- RGO non contiene i tilt: tilt da Joy più rumore, senza dipendenza del tilt medio dall'area (trend visto solo in KOD).
- La tempistica dell'inversione polare dipende dalla definizione della calotta e dalla componente usata (fino a 2 anni).
- I tilt da luce bianca sono più piccoli di quelli da magnetogrammi.

**(7) Rilevanza.**
- (a) Mappa vs bipolo: indiretta. Fornisce la gaussiana bipolare di riferimento (exp(−λ²/110), HWHM 8.8° con η = 250 km²/s e υ0 = 11 m/s) contro cui confrontare l'f∞ delle mappe SHARP.
- (b) Confronto con HMI a 1–4.5 giorni: non pertinente.
- (c) Confronto bayesiano: è il modello d'errore esplicito più vicino. Il rumore di tilt σα(AU) e la dispersione risultante nel dipolo (circa 0.78 G per ciclo, quasi indipendente dall'ampiezza) possono entrare come termine di varianza "di sorgente" nella likelihood.
- (d) Bilancio con/senza quenching: rilevantissimo. Tn per ciclo (T14 = 1.5, T17 = 1.3, T19 = 1.0, più alto per i cicli deboli) è una forma empirica di tilt quenching nella sorgente; il rumore di circa 0.8 G per ciclo è la scala da superare perché la differenza con/senza quenching sia rilevabile nel campo polare. Il contributo è dominato dai gruppi grandi sotto 15°.

---

#### Sintesi trasversale (solo dal testo dei 7 articoli)

- **Gaussiana in latitudine del contributo finale.** Jiang 2014: exp(−λ²/110), HWHM 8.8°. Whitbread 2018: rapporto finale/iniziale ∝ exp(−λ²/252), λR ≈ 11.2° (Fig. 6). Petrovay, Nagy & Yeates 2020 (Paper I): λR = 13.6° per i parametri L2017; dipende solo da η/Δu (più σ0).
- **Parametri SFT dichiarati:**
  - Jiang 2014: η = 250 km²/s, υ0 = 11 m/s, λ0 = 75°, nessun τ;
  - Iijima 2019: η = 250 km²/s, flusso vB98 (u0 non dato), nessun τ;
  - Whitbread 2018: η = 466.8 km²/s, v0 = 9.2 m/s, p = 2.33, τ = 10.1 yr;
  - L2017 (dal Paper I): η = 600 km²/s, u0 = 17 m/s, τ = 10 yr;
  - Nagy 2017: ηR circa 10^12–10^13 cm²/s;
  - Jiang 2019: non dati.
- **Mappa vs bipolo:**
  - Whitbread 2018 e Jiang 2019 inseriscono mappe reali (KP/SOLIS; HMI CR 2195), ma solo Jiang 2019 mostra un caso (AR 12673) in cui il dipolo finale ha segno opposto al D iniziale della stessa mappa (nessun bipolo simulato);
  - Iijima 2019 quantifica l'effetto della morfologia nei bipoli (rms −30/40%);
  - nessuno dei sette fa un confronto sistematico mappa contro bipolo nello stesso SFT (citato come Yeates 2020 nel Paper I, non incluso qui).
- **Modelli d'errore:** solo Jiang 2014 ha un modello di rumore esplicito, sulla sorgente (σα), propagato con Monte Carlo. Nessuno dei sette fa inferenza bayesiana, né confronta l'SFT con osservazioni a 1–4.5 giorni.
- **Tilt quenching:** in forma esplicita solo in Nagy 2017 (eq. 6, nel dinamo); in forma empirica di Tn per ciclo in Jiang 2014; in Iijima 2019 Tn per ciclo è un parametro libero di fit, non una legge di quenching.

## Parte V — Rassegne e assimilazione (schede dell'agente C)

Fonti: testi completi estratti da arXiv in `scratchpad/papers/`. Yeates et al. 2023, Cameron & Schüssler 2015, Jiang et al. 2014 e Dash et al. 2024 sono stati letti per intero (bibliografie escluse). Di Petrovay 2020 sono state lette per intero le sezioni 1.3.2, 1.4, 2 (intro), 2.3 (tutta), 2.5 (tutta), 3.1–3.6, 5 e 6, con le Tabelle 1 e 2. Le sezioni 1.1–1.2, 2.1–2.2, 2.4 e 4 sono state saltate perché fuori tema (Petrovay è stato poi letto per intero il 9–10/12). I numeri sono quelli del testo. Dove aggiungo un conto mio lo segnalo con **[calcolo mio]**. "Non trovato nel testo" significa che l'informazione non c'è nelle parti lette.

---

### Scheda 1. Yeates, Cheung, Jiang, Petrovay & Wang 2023: "Surface Flux Transport on the Sun"

#### (1) Riferimento
A. R. Yeates, M. C. M. Cheung, J. Jiang, K. Petrovay, Y.-M. Wang, "Surface Flux Transport on the Sun", *Space Science Reviews* (2023); arXiv:2303.01209v2 (11 maggio 2023). È una rassegna nata da un workshop ISSI (Team 474).

#### (2) Modello e parametri SFT riportati
- **Modello classico**, eq. (1) e (5): Br è un campo scalare passivo trasportato da flussi assiali stazionari Ω(θ) e uθ(θ), con diffusività η uniforme e una sorgente S. Ha una forma adimensionale con Rm = R☉U0/η (eq. 3–4): "it is only the relative speed of advective to diffusive transport that matters".
- **Rotazione differenziale**, eq. (8): Snodgrass & Ulrich 1990, Ω = 0.18 − 2.396 cos²θ − 1.787 cos⁴θ (°/giorno), nel sistema di Carrington. Non influisce su ⟨Br⟩ (eq. 7).
- **Flusso meridiano**, eq. (9): uθ = −R☉ Δu cosθ sinᵖθ, con il picco a cosθ = ±(1+p)^−1/2. L'eq. (10) è la forma erf di Lemerle et al. 2015. Profili ottimizzati (Fig. 2b): (i) simulazione di Fig. 1 con p = 3.87 e Δu = 0.7×10⁻⁷ s⁻¹; (ii) Whitbread et al. 2017, ciclo 21, con p = 2.33 e Δu = 0.4×10⁻⁷ s⁻¹; (iii) Lemerle et al. 2015 con Δu = 1.6×10⁻⁷ s⁻¹.
- **Intervalli osservativi**: "helioseismic measurements of the plasma flow suggest equatorial slopes Δu in the range [0.6 − 1.2] × 10⁻⁷ s⁻¹" (§3.3). Il feature tracking magnetico dà pendenze minori, forse "contaminated by supergranular diffusion".
- **Diffusività**: la simulazione di Fig. 1 usa η = 425 km² s⁻¹, p = 3.87, Δu = 6.9×10⁻⁸ s⁻¹, "and consequently Rm0 ≈ 79" (§3.2). Cameron et al. 2010 usano "η = 250 km² s⁻¹ as their standard value" (§3.3).
- **Degenerazione η–u0** (§3.3, Fig. 4, da Lemerle et al. 2015): esiste "a long ridge of near-optimal solutions"; la regione accettabile è χ⁻² ≥ 93% χ⁻²max. "SFT simulations can not be used to constrain both the meridional flow and diffusion from magnetogram observations alone."
- **Decadimento τ** (§5.1–5.2):
  - Petrovay & Talafha 2019: "τ in the range 5–10 yr" è essenziale.
  - Whitbread et al. 2017: τ < 5 yr con BMR idealizzati; con forme osservate τ non è selezionato.
  - Lemerle et al. 2015: τ tra 7 e 32 yr.
  - Baumann et al. 2006 (diffusione interna): η0 = 50–100 km² s⁻¹, cioè τ1,0 ≈ 5–10 yr (Rb = 0.7R☉, k1,0 ≈ 5.46).
  - Whitbread et al. 2017: η0 = 190 km² s⁻¹, cioè τ1,0 = 2.7 yr.
  - Virtanen et al. 2017: η0 = 100 km² s⁻¹.
- **Altri tempi scala**: il modo l = 2 decade in ≈ 6 yr (§3.2). "It takes approximately 2 years for the non-axisymmetric component of Br to cancel completely" (§4).
- **Griglia tipica**: "a 360 × 180 mesh". Risoluzioni molto più alte non sarebbero coerenti con l'ipotesi di campo medio (§2.3).

#### (3) Contenuto rilevante
- **Sorgente** (§4): i BMR seguono la forma di Van Ballegooijen et al. 1998, eq. (13), con b = 0.4, oppure sono coppie di delta (eq. 16). Le proprietà chiave sono il flusso Φ0, i poli, la separazione ρ0 e il tilt γ0 (eq. 18).
- **Dipolo assiale** (eq. 19). Dipolo iniziale di un BMR, eq. (23): b1,0(tem) ≈ −3Φ0/(4πR²) ρ0 sinγ0 sinθ0.
- **Fattore di amplificazione** (eq. 24–25): f∞ = lim b1,0(t)/b1,0(tem), approssimato da una gaussiana in latitudine, **f∞(λ0) = A exp(−λ0²/(2λR²))**. "both the amplitude A and width λR depend on the model" (Fig. 7, ripresa da Petrovay et al. 2020).
- **Derivazione analitica** (eq. 26–35): λR ≈ √(η/(R²Δu)) = Rm0^−1/2, il "dynamo effectivity range". Si ottiene f∞ ≈ (a√(8πRm0)/3) exp(−Rm0 λ0²/2) (eq. 35).
- **Regioni non bipolari** (§4.2): eq. (36) di Wang et al. 2021, lim b1,0 ≈ (a/R²) ∫ Br(θ,φ,0) erf[√(Rm0/2)(π/2 − θ)] sinθ dθdφ. "Wang et al (2021) verified this prediction against SFT simulations for 84 regions during Cycle 24."
- **Sorgente sintetica** (§4.3, Petrovay & Talafha 2019):
  - eq. (37) e (38), con a = 0.00185, b = 4.058, c = 0.71 (Fig. 9);
  - deriva della latitudine, eq. (39): λ0(t) = 26.4 − 34.2(t/T) + 16.1(t/T)² gradi (Jiang et al. 2011);
  - legge di Joy media, eq. (40): Δλ = 0.5 sinλ0/sin20° gradi.
- **Fisica** (§5): l'equazione SFT deriva dall'induzione di campo medio. Manca il termine di diffusione radiale Rη = (η/R²)∂²(r²Br)/∂r² (eq. 45), che è nullo se Bθ, Bφ ≈ 0 vicino alla superficie.
- **Oltre il modello classico** (§6):
  - attrattori casuali (Worden & Harvey 2000, usati in ADAPT);
  - modello AFT con flussi convettivi espliciti (spettro supergranulare centrato su l = 110 e granulare su l = 4000, Hathaway et al. 2000);
  - modelli discreti (Schrijver 2001), con dispersione soppressa nei campi forti;
  - flussi variabili e inflow.
- **Assimilazione** (§6.3): ADAPT usa diversi metodi sequenziali, tra cui l'EnKF (Hickmann et al. 2015).

#### (4) Risultati quantitativi chiave
| Affermazione | Numeri | Dove |
|---|---|---|
| Gaussiana di f∞ in latitudine | f∞ = A exp(−λ0²/2λR²); λR ≈ Rm0^−1/2. A e λR numerici per modello solo in figura, non nel testo | §4.1, eq. 25–26, 35; Fig. 7 |
| λR per la simulazione di Fig. 1 | Rm0 ≈ 79 dà λR ≈ 0.113 rad ≈ 6.4° **[calcolo mio da eq. 26]** | §3.2 + eq. 26 |
| Errore della rappresentazione bipolare (ciclo 24, Yeates 2020) | "The net b1,0 at the end of the cycle was overestimated by 24% when the regions were modelled with BMRs" | §4.2 |
| Regione asimmetrica reale (Fig. 8) | L'effetto è "sufficiently extreme to reverse the sign of b1,0 altogether compared to a symmetric BMR"; l'eq. 36 "gives an accurate prediction for the region in Figure 8" | §4.2, Fig. 8 |
| Regione δ (Jiang et al. 2019) | b1,0 cambia segno durante l'evoluzione SFT | §4.2 |
| Asimmetria delle polarità (Iijima 2019; Wang 2021) | Una polarità trailing più larga riduce sistematicamente f∞ | §4.2 |
| Inflow verso le regioni attive | Riducono il dipolo "by about 30% in a moderate cycle (Martin-Belda and Cameron, 2017), with about a 9% variation between cycles"; c0 = 9.2 m s⁻¹ G⁻¹ (eq. 60) | §6.2 |
| Flusso meridiano fluttuante (AFT, ciclo 23) | "increased the axial dipole strength by 20%" | §6.2 |
| Variazione ciclica del flusso meridiano (Hathaway & Rightmire 2010) | P2¹ da 11.5–13 m s⁻¹ al minimo a 8.5 m s⁻¹ al massimo | §6.2 |
| Tilt e latitude quenching (Talafha et al. 2022) | TQ riduce sempre il dipolo nei cicli forti; LQ solo per λR piccoli, mentre per λR grandi è un debole feedback positivo (Talafha 2022 §2.4); la soglia «λR < 10°» non è scritta (rapporto ≈ 1 a 10–11° in Fig. 4). "for small λR, latitude quenching reduces the end-of-cycle dipole more than tilt quenching, and vice versa for large λR". Ampiezze % non riportate | §4.3 |
| Regioni rogue | Possono avere "a significant effect" sul campo polare finale (Jiang 2015; Nagy 2017). Il loro peso relativo dipende da Rm0 | §4.3 |
| Frazione di varianza spiegata | Non trovato nel testo | — |
| Scatter del dipolo tra cicli | Non trovato come numero; si parla solo di variazione ciclo per ciclo dei parametri ottimali (Whitbread 2017) | §3.3 |

#### (5) Incertezze e modelli d'errore
- Nessun modello d'errore esplicito per il confronto con le osservazioni.
- Le ottimizzazioni (PIKAIA) usano funzioni di merito diverse. Whitbread 2017 pesa di più le basse latitudini, "where magnetogram observations are more reliable". Lemerle 2015 pesa le "transport regions" e il dipolo assiale.
- La review dice: "it remains the case that systematic errors in observed magnetograms, especially centre-to-limb variations of the errors, are not well understood" (§6.3).
- **Confronto statistico o bayesiano tra l'evoluzione SFT di singole regioni e osservazioni successive: non trovato nel testo.** Ci sono solo:
  - confronti modello-modello: BMR contro forma osservata (Yeates 2020, Fig. 8) e eq. 36 contro simulazioni per 84 regioni (Wang 2021);
  - il confronto visivo a 27 giorni di Worden & Harvey (Fig. 11: mappa simulata da CR1928 contro CR1929 osservata).
- L'assimilazione variazionale (Hung et al. 2017, in un modello dinamo) "could also be applied to SFT" in futuro.

#### (6) Limiti e problemi aperti
- Degenerazione η–u0: non si può scegliere "confidently" tra i profili ottimali.
- Variazione ciclo per ciclo dei parametri. τ non è vincolato.
- "It is difficult to choose definitively between these options with only about four solar cycles of full magnetogram observations" (§5.1).
- "the amount of tilt and/or latitude quenching present on the real Sun remains under debate" (§4.3).
- Le sorgenti statistiche senza dipoli individuali vanno "treated with caution, particularly for prediction".
- Lo squilibrio di flusso nell'assimilazione genera campi elettrici spuri.

#### (7) Rilevanza
- **(a) Mappa contro bipolo nello stesso SFT.** Centrale. C'è un precedente diretto (Yeates 2020: +24% del dipolo con BMR nel ciclo 24; Fig. 8 con inversione di segno), e l'eq. 36 dà una previsione analitica per la mappa.
- **(b) Patch evolute contro HMI a 1–4.5 giorni.** Il testo non offre nessun confronto quantitativo a pochi giorni, né un modello d'errore basato sulla ripetibilità. Il modello classico è pensato per la scala globale e pluriennale (griglia di circa 1°).
- **(c) Confronto bayesiano del trasporto.** La degenerazione η–u0 e la "ridge" di Lemerle (Fig. 4) suggeriscono di aspettarsi posteriori allungate e correlate. Nessuna verosimiglianza esplicita nel testo.
- **(d) Bilancio fonte → polo con o senza quenching.** Fornisce f∞(λ) gaussiano, λR = Rm0^−1/2, il risultato di Talafha 2022 (TQ contro LQ in funzione di λR) e l'effetto degli inflow (~30%, ~9% tra cicli).

---

### Scheda 2. Cameron & Schüssler 2015: "The crucial role of surface magnetic fields for the solar dynamo"

#### (1) Riferimento
R. Cameron, M. Schüssler, "The crucial role of surface magnetic fields for the solar dynamo", *Science* 347, 1333–1335 (2015) (da fonte esterna, non nel PDF); arXiv:1503.08469v1.

#### (2) Dati, modello e parametri
- **Dati**: mappe sinottiche Kitt Peak (KPVT/SOLIS) dal 1975 a oggi; l'integrazione parte da flusso zero nel febbraio 1975. La risoluzione delle sinottiche è "on average about 12 × 12 Mm²".
- **Modello**: teorema di Stokes applicato all'induzione mediata in azimut, nel riferimento rotante con Ωeq.
  - eq. (5): dΦᴺtor/dt = ∫₀¹ (Ω − Ωeq) Br R☉² d(cosθ) − Φᴺtor/τ.
  - eq. (6): Ω − Ωeq = −2.3 cos²θ − 1.62 cos⁴θ (°/giorno), da Snodgrass 1983.
- **Parametri SFT** (η, u0): non trovati nel testo. Non è un modello SFT. τ è la e-folding della perdita di flusso toroidale; "even for the extreme case of τ = 4 years".

#### (3) Contenuto rilevante
- Il flusso toroidale netto per emisfero generato dalla rotazione differenziale dipende solo dal Br di superficie: "the net toroidal flux generated in the convection zone by the action of differential rotation is determined by the poloidal field threading the solar surface".
- Il termine (Ω − Ωeq)Br "is dominated by the contribution from the polar regions" (Fig. 2C).
- Il flusso toroidale ricavato viene confrontato con il flusso non segnato emisferico ΦU = ∫|Br| dA (Fig. 3).
- Conferma Babcock: i campi polari sono la sorgente poloidale. "the tilt of the larger bipolar magnetic regions determines the polar fields. Small bipolar regions and small-scale correlations are irrelevant in this respect."

#### (4) Risultati quantitativi chiave
| Affermazione | Numeri | Dove |
|---|---|---|
| Ampiezza del flusso toroidale netto | "peak values of the order of 1 − 6 × 10²³ Mx per hemisphere" | testo dopo eq. 6; Fig. 3 |
| Effetto del decadimento | τ = 4 yr: picchi dei cicli 22 e 23 "reduced by at most 20–30%"; l'effetto principale è uno sfasamento | testo; online suppl. |
| Variazione radiale di Ω | Effetto "on the level of a few percent" | nota 8 |
| Ciclo 21 | Valori bassi "presumably due to the poorer quality of the earlier synoptic magnetograms" | nota 11 |
| Accordo atteso con ΦU | "we cannot expect more than an order-of-magnitude agreement"; fase e ampiezza "very similar" | testo, Fig. 3 |
| f∞, λR, quenching, varianza spiegata | Non trovati nel testo | — |

#### (5) Incertezze e modelli d'errore
- Nessun modello d'errore quantitativo.
- Le incertezze sono discusse solo qualitativamente: termini diffusivi "difficult to quantify" (sostituiti con −Φ/τ), "considerable randomness in the flux emergence process", qualità dei dati prima del ciclo 22.
- Confronto bayesiano o statistico SFT-osservazioni per singole regioni: non trovato nel testo.

#### (6) Limiti e problemi aperti
- Il termine α viene trascurato rispetto alla rotazione differenziale.
- Ipotesi: Ω indipendente da r nel piano equatoriale e nessuna penetrazione nella zona radiativa.
- Diffusione all'asse e all'equatore approssimata con τ.
- Accordo solo d'ordine di grandezza; correlazione tra campo polare e ciclo successivo "not perfect".

#### (7) Rilevanza
- **(a)** Indiretta. Sostiene che contano i BMR grandi e inclinati, non le correlazioni a piccola scala. Il risultato di Yeates (+24%) mostra però che la forma conta.
- **(b)** Nessuna.
- **(c)** Nessuna.
- **(d)** Alta concettualmente. Il campo polare (il dipolo) è il termine dominante della sorgente toroidale, il che giustifica il bilancio fonte → polo come grandezza chiave del ciclo. τ = 4 yr cambia i picchi di al massimo 20–30%.

---

### Scheda 3. Jiang, Hathaway, Cameron, Solanki, Gizon & Upton 2014: "Magnetic Flux Transport at the Solar Surface"

#### (1) Riferimento
J. Jiang, D. H. Hathaway, R. H. Cameron, S. K. Solanki, L. Gizon, L. Upton, "Magnetic Flux Transport at the Solar Surface", *Space Science Reviews* 186, 491 (2014); arXiv:1408.3186v1. È una rassegna ISSI.

#### (2) Modello e parametri SFT riportati
- **Equazione**: eq. (1) con diffusività orizzontale ηH, un pozzo D(Br) e una sorgente S.
- **Diffusività ηH** (§4.1):
  - Leighton 1964, senza flusso meridiano: 770–1540 km² s⁻¹;
  - con flusso meridiano: "around 200 – 600 km² s⁻¹" (DeVore et al. 1984);
  - Mosher 1977: 200–400;
  - Schrijver & Martin 1990: "about 250 km² s⁻¹ in a quiet region surrounding a magnetic plage, and 110 km² s⁻¹ in the magnetic plage itself";
  - simulazioni (Cameron et al. 2011): 100–340 km² s⁻¹ su scale di ~6 Mm;
  - Rüdiger et al. 2012: ~100 km² s⁻¹;
  - ηH dovrebbe in principio dipendere dalla scala k.
- **Rotazione differenziale**:
  - eq. (7), Komm et al. 1993b: u(θ) = (33 − 281 cos²θ − 293 cos⁴θ) sinθ m s⁻¹;
  - eq. (9), Snodgrass 1983 (sinodica): Ω = 13.38 − 2.30 cos²θ − 1.62 cos⁴θ − 13.2 °/giorno;
  - escursione in latitudine di 250 m s⁻¹; oscillazioni torsionali ~5 m s⁻¹, "probably of little consequence for surface flux transport".
- **Flusso meridiano**:
  - eq. (8), Komm 1993a: v = (31.4 cosθ − 11.2 cos³θ) sinθ m s⁻¹;
  - eq. (10): v = 31.3 |sinθ|^2.5 cosθ m s⁻¹;
  - eq. (11): 11 sin[2.4(90° − θ)] m s⁻¹ per 15° < θ < 165°;
  - eliosismologia: picco "about 15 ms⁻¹ at a latitude of ∼30°" (Giles 1997: ~20 m s⁻¹ a 30°);
  - Doppler: segnale massimo di 10 m s⁻¹ contro un blueshift convettivo che varia fino a 500 m s⁻¹.
- **Modello di riferimento** (§6.1): sorgente di van Ballegooijen 1998, eq. (9) e (10), "250 km² s⁻¹ horizontal turbulent diffusivity, and zero radial diffusivity".
- **Pozzi e decadimento** (§5, §6.3.2):
  - senza D, la soluzione più lenta ha una e-folding di "about 4000 years";
  - Schrijver et al. 2002: decadimento esponenziale con τ ≈ 10 yr;
  - Baumann et al. 2006: diffusività radiale di 100 km² s⁻¹, "corresponding to a decay time of ∼5 years for the dipole component";
  - Jiang et al. 2011b: ηr = 25 km² s⁻¹.
- **Tempi scala del dipolo** (§6.2.1):
  - sola diffusione: τd/2 = R²/(2ηH) ≈ 30 yr per 250 km² s⁻¹;
  - sola advezione: τv ~ R/v0 ~ 11 yr.

#### (3) Contenuto rilevante
- **Vincolo di bilancio locale** (eq. 2–4): il flusso deve essere bilanciato su piccola scala. "For emergence taking place over a day, the flux must be balanced on scales of about ∼100 Mm."
- **Due schemi di sorgente**: punti bipolari NRL (eq. 6) e chiazze gaussiane di van Ballegooijen.
- **Gerarchia delle sorgenti**: assimilazione, magnetogrammi, aree e tilt delle macchie, numero di macchie con realizzazioni casuali, leggi empiriche.
- **Dati storici**:
  - fattore di omogeneizzazione RGO/SOON ~1.4;
  - anti-Hale "with percentages ranging from 4% to 10%";
  - la latitudine media è più alta nei cicli forti;
  - il tilt medio è anticorrelato con l'intensità del ciclo (Dasi-Espuig 2010, 2013).
- **Evoluzione di un singolo BMR** (§6.2, Fig. 9–10): BMR di 1000 µHem e 6×10²¹ Mx, testato a varie latitudini e parametri di trasporto.
- **Assimilazione** (§6.3.3):
  - Schrijver & De Rosa 2003: MDI entro 60° dal centro disco, risoluzione 6 h, 5.5 yr;
  - Upton & Hathaway 2014: mappe a 15 min 1996–2013 (assimilazione MDI ogni 96 min, HMI ogni ora); nel PDF il dipolo con le sorgenti "coincides almost precisely" con la baseline (Fig. 6), giudizio visivo;
  - le previsioni di inversione e campo polare sono possibili "years in advance".

#### (4) Risultati quantitativi chiave
| Affermazione | Numeri | Dove |
|---|---|---|
| Dipolo iniziale di un BMR | D_BMR ∝ d F sinθ sinα | §6.2.1, eq. 13 |
| Dipendenza gaussiana dalla latitudine | Fit gaussiano "with a HWHM in latitude of 8.8°"; in figura D ∝ F sinα exp(−λ²/110) | §6.2.1; Fig. 9 (destra) |
| λR equivalente | 2λR² = 110 deg², cioè λR ≈ 7.4° (HWHM ≈ 8.7°, coerente con 8.8°) **[calcolo mio]** | da Fig. 9 |
| BMR a cavallo dell'equatore (tilt 80°, centroidi a ±4.3°) | Circa metà del flusso si annulla attraverso l'equatore. Il dipolo di equilibrio di un solo BMR estremo vale "about 20% of the total simulated dipole field generated by all recorded sunspots groups of cycle 17" | §6.2.1 |
| BMR a 30° e 40° | "the dipole field diminishes in about 2 years" | §6.2.1 |
| Dipendenza da ηH e u0 (Fig. 10, BMR a 8° e 18°, tilt 5°) | A 18° il dipolo cresce con ηH e decresce monotonamente a zero con u0. A 8° la dipendenza è non monotona sia in ηH sia in u0. Il BMR a 8° dà sempre più dipolo di quello a 18° | §6.2.2, Fig. 10 |
| Scatter del tilt | σα = −11 log10(Au) + 35 (Au = area dell'ombra) | §6.3.1 |
| Effetto dello scatter del tilt sul diagramma a farfalla | Densità di flusso a bassa latitudine "by about 40%" in più; osservato circa 3 G ai massimi, "about twice that of the simulated result" | §6.3.1 |
| Inflow (Jiang 2010b) | Riducono la separazione latitudinale e quindi il dipolo di equilibrio (nessuna %) | §6.2.2 |
| Ciclo 23 (Yeates 2014) | Variazioni testate: flusso meridiano a 35 m s⁻¹, ηH a 200, tilt −20%, flusso −20%, D con 5 yr, tilt −20% più diffusione radiale in ~10 yr, inflow | §6.4 |
| Maunder (Wang & Sheeley 2003) | Inversioni mantenute con emersione a ~10° e flusso da ~20 a ~10 m s⁻¹ | §6.3.2 |
| Frazione di varianza spiegata, accuratezza bipolare % | Non trovati nel testo | — |

#### (5) Incertezze e modelli d'errore
- D(Br) ha anche l'effetto di "removing the long term accumulation of small errors in the modeling" (Jiang 2011b lo usa per ridurre gli errori della sorgente).
- Incertezze delle misure di flusso: la presenza di campo altera le velocità Doppler. Hathaway & Rightmire 2011 testano il feature tracking con circa 120000 elementi simulati.
- Sinottiche contro sincroniche: "care must therefore be taken when estimating transport parameters from synoptic maps" (McCloughan & Durrant).
- Nessun modello statistico d'errore. **Confronto bayesiano o statistico tra l'evoluzione SFT di singole regioni e le osservazioni successive: non trovato nel testo.** C'è solo il confronto tra profili di flusso in input e misurati sul lato nascosto nel modello AFT (Fig. 6, "do not differ significantly").

#### (6) Limiti e problemi aperti
- Il modello non descrive la fase di emersione (assunta istantanea).
- Forma e ampiezza di D sono "open to discussion".
- Non è chiaro quale non linearità (tilt, latitudine o flusso) domini: "At this time it is not clear which, if any, of these mechanisms dominate".
- Mancano polarità e tilt nei dati storici RGO/SOON.

#### (7) Rilevanza
- **(a)** Fornisce il modello di riferimento (250 km² s⁻¹, eq. 10) e la gaussiana HWHM 8.8° per i BMR. Non contiene un confronto mappa-bipolo.
- **(b)** Utile soprattutto per il vincolo di bilancio (~100 Mm/giorno), i valori di ηH locali (110 km² s⁻¹ in plage contro 250 nel quiet Sun) e i dati di cadenza (15 min, 6 h). Nessun modello d'errore da ripetibilità.
- **(c)** Elenca le stime di ηH e u0 da usare come prior, con relativi intervalli (vedi §2). Mostra che la risposta del dipolo a ηH e u0 è non monotona in funzione della latitudine.
- **(d)** Utile. Riporta il ~20% di un singolo BMR estremo sul dipolo di un ciclo medio, le tre vie di saturazione e il fatto che con lo scatter del tilt nello SFT si ottiene un campo polare simile ma un diagramma a farfalla più realistico.

---

### Scheda 4. Dash, DeRosa, Dikpati, Sun, Mahajan, Liu & Hoeksema 2024: EnKF e SFT (OSSE)

#### (1) Riferimento
S. Dash, M. L. DeRosa, M. Dikpati, X. Sun, S. S. Mahajan, Y. Liu, J. T. Hoeksema, "Ensemble Kalman Filter Data Assimilation Into Surface Flux Transport Model To Infer Surface Flows: An Observing System Simulation Experiment", arXiv:2409.15233v1 (bozza del 24 settembre 2024). Codice: github.com/sr-dash/SFT-1D.

#### (2) Dati, modello e parametri
- **Modello**: SFT 1D mediato in longitudine su griglia in sinλ (eq. 2), che segue Yeates 2020; scritto in FORTRAN, ai volumi finiti, con 180 punti di griglia e passo dt = 4 h.
- **Flusso meridiano**, eq. (3): vs = Du s(1 − s²)^(p/2), con p = 2.33 e Du = 0.085 km s⁻¹, cioè **v0 = 30.7 m s⁻¹** (eq. 16: v0 = ±Du p^(p/2)(1+p)^(−(1+p)/2)).
- **Diffusività**: **η = 450 km² s⁻¹**, scelta "based on several trial runs, as these values best reproduce the observed polar fields".
- τ di decadimento: non trovato nel testo (nessun termine di decadimento).
- **Sorgenti**: **1643 BMR** da `hmi.sharp_cea_720s` (JSOC), dal 17 giugno 2010 al 4 settembre 2023, ricavati con lo script di Yeates 2020. "all the BMR properties are considered at their maximum areal coverage during disk passage".
- **Condizione iniziale**: mappa Carrington 2097. Durata 14 anni (5111 giorni).
- **Contesto osservativo**: Mahajan et al. 2023 (eliosismologia HMI, ciclo 24) trovano una variazione del flusso meridiano "of order 2 m s⁻¹ far away from active regions, and much larger variation close to active regions due to inflows", limitata a 62.5° di latitudine.

#### (3) Contenuto rilevante
- **Formalismo**: EnKF in DART, variante EAKF di Anderson 2001.
  - Stato x = Du (n = 1), costante nel tempo, con un random walk come operatore M.
  - Osservazione y0 = Br a 60°N (m = 1).
  - Priore e verosimiglianza gaussiane (eq. 12–14); aggiornamento di Kalman (eq. 15).
- **Tipo di esperimento**: OSSE "a gemelli identici". Le osservazioni vere sono l'output dello stesso SFT con v0 = 30.7 m s⁻¹; si verifica il recupero di v0.
- **Parametri esplorati**:
  - cadenza di assimilazione: 1, 10, 20, 30, 60, 100, 120, 150, 180, 200 giorni;
  - varianza d'errore relativa: 10⁻⁶, 10⁻⁴, 10⁻³, 10⁻²;
  - dimensione dell'ensemble: 2, 5, 10, 15, 20, 25, 40, 60, 70.

#### (4) Risultati quantitativi chiave
| Affermazione | Numeri | Dove |
|---|---|---|
| Validazione SFT contro HMI | Dipolo assiale: "Pearson correlation coefficient (PCC) between these two time series is 0.97" | §3, Fig. 4 |
| Cadenza | "For assimilation cadences between 10 days to 150 days the reconstructed observations and corresponding peak meridional flow speed are close to the true state values". Con 1 giorno c'è "ensemble collapse"; oltre 150 giorni non converge (in Fig. 5 le curve a 180 e 200 giorni sono riscalate di ×0.02 e ×0.14) | §3.1, Fig. 5–7 |
| Varianza d'errore (cadenza 60 giorni, ensemble 20) | "In all cases, the inferred meridional peak flow speed ... is close to the true state value; the maximum difference is less than 1 m s⁻¹". Con varianza maggiore la ricostruzione devia di più | §3.2, Fig. 8–9 |
| Ensemble (cadenza 60 giorni, varianza 10⁻⁶) | Il risultato migliora con la dimensione e poi satura; per ensemble 40 lo scarto è "only 0.04 m s⁻¹" | §3.3, Fig. 10–11 |
| Comportamento iniziale | Lo stato oscilla attorno al vero prima di convergere; ricostruzione "within first few months" | §3.2, §4 |
| Costo | ~45 min per esperimento (cadenza 60 giorni, ensemble 20) | §3 |
| Recupero di η | Non trovato nel testo: η è fissato e solo v0 viene stimato | — |
| Errore osservativo "3% ADAPT" | Non trovato nel testo; ADAPT è citato solo come Arge 2010 e Hickmann 2015 | — |

#### (5) Incertezze e modelli d'errore
- Modello d'errore gaussiano, con R = ⟨ε0 ε0ᵀ⟩ e P = ⟨εp εpᵀ⟩ (eq. 9–10). La varianza d'errore è "relative" e trattata come parametro di sensibilità, non derivata da misure.
- "In EnKF experiment, we can only estimate the type (ii) uncertainty", cioè l'errore nelle condizioni iniziali. L'errore dovuto ai limiti dell'operatore in avanti non è modellato: modello 1D, niente rotazione differenziale, niente flussi a piccola scala.
- Ipotesi dichiarate: "(i) the model is 'perfect'" e covarianze linearmente indipendenti. La gaussianità può essere un limite.
- È un confronto bayesiano con un modello d'errore esplicito, ma **solo su dati sintetici dello stesso modello, in 1D, su un singolo punto a 60°N e su un solo parametro**. **Confronto statistico o bayesiano tra l'evoluzione SFT di singole regioni e osservazioni successive: non trovato nel testo.**

#### (6) Limiti e problemi aperti
- Le sinottiche reali sono disponibili solo a cadenza di ~28 giorni e hanno lacune; l'EnKF può comunque gestire cadenze irregolari.
- Lo SFT "requires sufficient time to relax", quindi la cadenza ottimale dipende dall'operatore.
- Un ensemble piccolo dà errori di campionamento; un ensemble grande è costoso.
- Lavoro futuro: flussi 2D spazio-temporali da osservazioni reali.
- Gli autori notano che flusso delle regioni attive e velocità del flusso verso il polo alle medie latitudini sono anticorrelati (Sun et al. 2015).

#### (7) Rilevanza
- **(a)** Usa le stesse sorgenti SHARP → BMR (script Yeates 2020) e la stessa scala HMI 2010–2023; PCC 0.97 sul dipolo è un riferimento. Nessun confronto mappa-bipolo.
- **(b)** Nessun confronto a giorni. La lezione sulla cadenza (1 giorno porta al collasso, 10–150 giorni funziona) vale per lo stato di un parametro globale, non per patch locali.
- **(c)** È il precedente più vicino: una formulazione bayesiana esplicita, Gaussian, R e P, EAKF. Mostra però solo l'identificabilità di v0 in un caso a gemelli identici, senza errore di modello né η libero. Il nostro confronto con l'errore misurato (ripetibilità) e osservazioni reali sarebbe un passo oltre.
- **(d)** Marginale: fornisce i parametri η = 450 km² s⁻¹ e v0 = 30.7 m s⁻¹ che riproducono i campi polari HMI con SHARP.

---

### Scheda 5. Petrovay 2020: "Solar cycle prediction" (sezioni pertinenti)

#### (1) Riferimento
K. Petrovay, "Solar cycle prediction", *Living Reviews in Solar Physics* 17:2 (2020); arXiv:1907.02107v2 (4 marzo 2020).

#### (2) Modello e parametri SFT riportati
- **Equazione**: eq. (14), SFT 2D con un termine euristico −B/τ "supposed to represent vertical diffusion", "only occasionally used".
- **Parametri** (Petrovay & Talafha 2019, §3.1.1):
  - "without a significant decay term ... (i.e., for τ > 10 yr) the global dipole moment reverses too late in the cycle for all flow profiles and parameters";
  - "An allowed domain is found to exist for τ values in the 5–10 yr range";
  - "Generally higher values of η (500–800) are preferred though some solutions with lower η are still allowed" (unità implicite km² s⁻¹).
- **Diffusività nei modelli dinamo** (§3.4.1): Boulder "less than 20 km²/s"; Bangalore/Surya 240 km²/s.
- **Flusso meridiano**: nessun valore u0 specifico per SFT. Wang, Robbrecht & Sheeley 2009 (ApJ 707, 1372): un flusso verso il polo più rapido dà campi polari più deboli. 2D FTD e SFT concordano una volta corretta la sorgente (Muñoz-Jaramillo 2010).

#### (3) Contenuto rilevante
- **Il precursore polare** (§2.3) è, "beside internal empirical precursor methods based on the Waldmeier rule", "currently the most reliable way to forecast"; la prima edizione concludeva che "has consistently proven its skill in all cycles".
- **Dati WSO**: calotta polare "down to ∼55° latitude on average". Profilo B = B0 cosⁿθ con n = 8 ± 1 (Svalgaard 1978); B0 ≈ 10 G nei cicli 21–23, circa la metà nel 24.
- **Dipolo**: coefficiente assiale D (eq. 12) e contributo della calotta (eq. 13). "the polar field amplitude follows the variations of the dipole coefficient with a phase lag of about a year".
- **Proxy** (§2.3.2): facole polari MWO calibrate (Muñoz-Jaramillo 2012, flusso a nord di 70°, 1906–2014), Mitaka, indice di rete Kodaikanal. "Major disagreements between these data sets"; i flussi MWO prima del periodo di calibrazione 1996–2006 sono "systematically higher than the measured WSO fluxes".
- **Precursore del precursore** (§2.5): flussi (§2.5.1), tilt (§2.5.2), inflow e latitude quenching (§2.5.3).
- **SFT** (§3.1): ottimizzazione, feedback non lineari, regioni rogue, ciclo 23/24, previsioni del ciclo 25.
- **Dinamo e assimilazione** (§3.3–3.6): fattibilità, modelli 2×2D con assimilazione (Labonville 2019), EnKF su un modello troncato (Kitiashvili & Kosovichev 2008), oscillatori (van der Pol e Duffing, eq. 21–24).

#### (4) Risultati quantitativi chiave
| Affermazione | Numeri | Dove |
|---|---|---|
| Tempi di inversione | "the overall dipole is found to reverse 3.44±0.18 years after the minimum, while the polar contribution to the dipole reverses after 4.33 ± 0.36 years" (1σ, 4 inversioni) | §2.3.1 |
| Massimi del dipolo | 7.27 ± 1.38 e 8.33 ± 1.08 yr dopo il minimo. Al minimo il dipolo vale "typically 84±12% (global dipole) and 90±6% (polar fields) of its maximal value" | §2.3.1 |
| Precursore e ampiezza (Tabella 1, 4 cicli) | Coefficienti di fit 177.4 / 188.8 / 51.3 / 57.5; scatter 25.9 / 24.8 / 16.8 / 21.9 (SSN v2). Ciclo 25: "102–133 with a nominal probability of ∼ 70 %" | §2.3.1, Tab. 1 |
| Svalgaard 2005 (ciclo 24) | Previsto 75 ± 8 contro 67 osservato (v1), 4 anni prima del minimo | §2.3.1 |
| Facole MWO e ampiezza | "r = 0.69 at 96%"; Muñoz-Jaramillo 2013a prevede 77 ± 16 contro 67 | §2.3.2 |
| Contributo dipolare di un BMR | δD_BMR = 3/(4πR²) F d sinα sinθ: "equation (15) only gives the initial contribution"; il contributo finale "drops quite fast with heliographic latitude" | §3.1.4, eq. 15 |
| Regioni rogue | "The magnetic flux of the largest ARs in a solar cycle is comparable to the flux in the polar caps". Jiang 2015: la deviazione del ciclo 23/24 è dovuta a "a low number of large low-latitude rogue AR with non-Hale or non-Joy orientations" | §3.1.4–3.1.5 |
| Quante regioni servono (Whitbread 2018) | Il dipolo finale "cannot be reproduced without accounting for the net contribution from hundreds of active regions" | §3.1.5 |
| Prevedibilità del dipolo (Upton & Hathaway 2014b) | "well predicted over ∼ 3 years" (periodo 2003–2006 non coperto) | §3.1.5 |
| Tilt quenching | Esiste un'anticorrelazione tra ampiezza del ciclo e tilt medio (Dasi-Espuig 2010), ma "the evidence is still controversial, especially for TQ"; in MWO dipende dal ciclo 19, ed è solo nel Sud secondo McClintock & Norton 2013 [nel lavoro primario anche sul Sole intero, r = −0.75]. "TQ currently has stronger support from models than from observations". Ampiezza %: non trovata nel testo | §2.5.2, §3.1.2 |
| Anti-Hale | "The occurrence rate of anti-Hale regions was found to be 8.5%" (McClintock 2014) | §2.5.2 |
| Latitude quenching | Concetto e segno (feedback negativo, Jiang 2011a); nessuna ampiezza % | §2.5.2–2.5.3 |
| Inflow | Martin-Belda & Cameron 2017a: riducono "significantly" il dipolo; "might then even completely substitute TQ" (nessuna % in questo testo) | §2.5.3 |
| Cameron & Schüssler 2007 (flusso transequatoriale) | r ∼ 0.8–0.9 con sorgente idealizzata; "the predictive skill of the model is completely lost" con la distribuzione latitudinale reale | §3.4.1 |
| Previsioni del ciclo 25 da SFT (Tabella 2) | SFT 124 ± 31 (Jiang 2018); AFT 110 (Upton & Hathaway 2018, valore da Petrovay 2020; nell'originale «95–97 %» del ciclo 24); Jiang 2018 dà 93–159. Nota: "Errors resulting from a natural scatter in the polar field–cycle amplitude relation are therefore not included in the error range given." | §3.1.6, Tab. 2 |
| 2×2D con assimilazione (Labonville 2019) | 89 (+29/−14), massimo nel 2025.3 (+0.89/−1.05; la Tab. 2 riporta 2027.2 ± 1.0: incongruenza interna della rassegna); il Nord picca 6 mesi dopo e "at a 20 % higher level" | §3.4.2 |
| Consenso sul ciclo 25 | "within ±20% of Cycle 24" | §6 |
| Memoria lunga | Esponente di Hurst H = 0.85–0.88; random walk lognormale con passo 0.39 | §1.3.2 |
| Frazione di varianza spiegata | Non trovata come tale; solo r = 0.69 (facole MWO) e r ≈ 0.8–0.9 (CS2007 idealizzato) | §2.3.2, §3.4.1 |

#### (5) Incertezze e modelli d'errore
- **Previsioni**: lo scatter nominale (Tabella 1) è calcolato su soli 4 punti. Gli errori SFT nella Tabella 2 escludono lo scatter della relazione tra campo polare e ampiezza del ciclo. Le previsioni d'ensemble (Cameron 2016 con 50 realizzazioni; Labonville 2019) danno errori attribuibili alla stocasticità dell'emersione.
- **Dinamo**: Bushby & Tobias 2007 mostrano che una minima variazione stocastica dei parametri porta a grandi variazioni imprevedibili. La validazione richiede test di "postdiction".
- **Dati**: proxy polari tra loro incompatibili; la calibrazione MWO è problematica fuori dal 1996–2006.
- **Confronto statistico o bayesiano tra l'evoluzione SFT di singole regioni e osservazioni successive: non trovato nel testo.** L'EnKF è nominato solo per Kitiashvili & Kosovichev 2008; Labonville 2019 usa l'assimilazione di dati nel 2×2D (metodo non specificato nella rassegna).

#### (6) Limiti e problemi aperti
- TQ è controverso sul piano osservativo; latitude quenching e inflow sono alternative non risolte.
- Le fluttuazioni (rogue) limitano la prevedibilità.
- La relazione tra attività e modulazione del flusso "seems more complex than a simple proportionality" (§2.5.1).
- I modelli dinamo sono "only of 'an illustrative nature'".
- La qualità dei proxy polari storici è un limite.

#### (7) Rilevanza
- **(a)** Indiretta. L'eq. 15 dà solo il contributo iniziale, e serve SFT o f∞ per il finale. Il fatto che servano centinaia di regioni (Whitbread 2018) e le rogue motivano il confronto mappa-bipolo.
- **(b)** Nessuna.
- **(c)** Fornisce un prior su τ (5–10 yr) e η (500–800 preferiti nel modello 1D di Petrovay & Talafha) e la lezione metodologica di usare "postdiction" e test fuori campione.
- **(d)** Alta. Contiene tempi e ampiezze del dipolo (3.44 ± 0.18 yr, plateau all'84–90%), lo stato del dibattito su TQ, latitude quenching e inflow, l'importanza delle rogue e gli errori di previsione SFT (124 ± 31).

---

### Sintesi trasversale (solo da queste cinque fonti)
- **Parametri SFT citati**:
  - η: 250 (Cameron 2010; Jiang 2014 rif.), 425 (Yeates 2023, Fig. 1), 450 (Dash 2024), 500–800 (Petrovay & Talafha, 1D); osservativi 100–600; plage 110 contro quiet 250 km² s⁻¹;
  - picco del flusso meridiano: 11–31 m s⁻¹ nei profili, ~15 m s⁻¹ a ~30° dall'eliosismologia, 30.7 m s⁻¹ in Dash; Δu eliosismico 0.6–1.2×10⁻⁷ s⁻¹;
  - τ: 5–10 yr (Petrovay & Talafha; Baumann η0 = 50–100), ~10 yr (Schrijver 2002), 2.7 yr (Whitbread), 7–32 yr (Lemerle), oppure nessuno.
- **Dipolo finale di una regione**: gaussiana in latitudine. f∞ = A exp(−λ²/2λR²), con λR = Rm0^−1/2 (Yeates, eq. 25–26), oppure HWHM 8.8° (Jiang, Cameron & Schüssler 2014, Fig. 6 destra: exp(−λ²/110); ripresa in 1408.3186, Fig. 9).
- **Bipolo contro forma reale**: +24% sul dipolo finale del ciclo 24 con BMR (Yeates 2020, citato in Yeates 2023). Una singola regione può invertire il segno.
- **Quenching**: le ampiezze % non sono riportate in queste fonti. Inflow ~30% in un ciclo moderato con ~9% tra cicli; flusso meridiano fluttuante +20% (AFT); TQ contro LQ dipende da λR (Talafha 2022).
- **Modelli d'errore**: solo Dash et al. 2024 formulano una verosimiglianza gaussiana esplicita (EnKF). È un OSSE a gemelli identici, in 1D, con un solo parametro (v0), una sola osservazione (60°N) e una varianza relativa arbitraria (10⁻⁶–10⁻²).
- **Confronto statistico o bayesiano tra l'evoluzione SFT di singole regioni e osservazioni HMI successive**: **non trovato in nessuna delle cinque fonti**. L'"errore 3% ADAPT" non compare in nessuno dei testi letti.

## Parte VI — Evoluzione di singole regioni, ottimizzazione dei parametri, modelli d'errore (schede dell'agente D, lettura integrale)

Legenda progetto: (a) pilota mappa-vs-bipolo nello stesso SFT; (b) patch AR evolute con SFT vs HMI 1–4.5 giorni dopo, con scala d'errore dalla ripetibilità (coppie a 1–2 h); (c) confronto bayesiano del trasporto con modello d'errore esplicito; (d) bilancio fonte → campo polare con/senza tilt quenching.

Nota generale: i testi sono estratti da PDF; alcune tabelle (Whitbread Tab. 1, Nalavadi Tab. 5) erano spezzate e le ho ricostruite per colonne, controllando ogni valore con le frasi del testo dove possibile.

---

### Scheda 1 — Ugarte-Urra, Upton, Warren & Hathaway (2015)

#### 1. Riferimento
- I. Ugarte-Urra, L. Upton, H. P. Warren, D. H. Hathaway, "Magnetic flux transport and the long-term evolution of solar active regions", arXiv:1511.04030v1 [astro-ph.SR], 12 nov 2015.
- Rivista, volume e pagina: **non trovati nel testo** del preprint, che riporta solo "Draft version October 2, 2018" in formato emulateapj. Nalavadi & Sudhakar (2026, scheda 4) lo citano come "ApJ, 815, 90" (2015), però con un elenco di autori diverso ("Ugarte-Urra I., Warren H. P., Winebarger A. R."), quindi la loro citazione sembra sbagliata.

#### 2. Dati e modello
- Strumenti: STEREO-A/B EUVI 304 Å, SDO/AIA 304 Å (mappe eliografiche a 1° × 1° costruite da immagini quasi simultanee), magnetogrammi LOS SDO/HMI. Per HMI sia l'area dei pixel sia la densità di flusso sono corrette per l'angolo di proiezione LOS (Hagenaar 2001).
- Campione: 10 AR scelte a mano (NOAA 11150, 11158, 11193, 11243, 11259, 11272, 11484, 11672, 11726, 11765), gennaio 2011–luglio 2013, cadenza 6 h o 12 h (Tab. 1). Criterio di scelta: evoluzione "minimally impacted by neighboring active regions". Nota: in Tab. 1 compare la data finale "2013/02/29", che non esiste (così nel testo).
- Modello: AFT (Advective Flux Transport, Upton & Hathaway 2014a,b). **Nessuna diffusività**: la convezione è simulata in modo esplicito con un campo di velocità in armoniche sferiche vettoriali (Hathaway et al. 2010), con celle di vita finita e flussi smorzati dove il campo è forte. Rotazione differenziale e flusso meridiano sono misurati con feature tracking su MDI e HMI, mediati su ogni rotazione di 27 giorni, adattati con polinomi di Legendre e lisciati nel tempo.
- Valori numerici di flusso meridiano, profilo e rotazione differenziale: **non trovati nel testo**. Tempo di decadimento τ: **non trovato nel testo** (nessun termine di decadimento citato).
- Sorgenti: assimilazione dei magnetogrammi HMI quando la regione è sul lato Terra ("Baseline"), oppure inserimento manuale di bipoli. Nel lavoro gli autori hanno ottimizzato i pesi dell'assimilazione perché la Baseline sottostimava il flusso non segnato delle AR appena emerse a ovest. Valori dei pesi: **non trovati nel testo**.

#### 3. Metodo
- Curve di luce 304 Å: eccesso di conteggi sul fondo (mediana del 20% più basso nel tempo per pixel) in un campo di 21° × 21°. Dati oltre 0,9 R☉ scartati, correzione per l'effetto di bordo in longitudine, picco trovato su curve lisciate a 24 h.
- Relazione flusso-luminosità (Fig. 2): log I_AIA304 = A + B log|φ|. Dati AIA/HMI da lembo a lembo, cadenza 1 h. Soglia AIA 85 DN/s/pixel; nel magnetogramma solo |B| > 20 G.
- **Confronto quantitativo SFT vs evoluzione di singole regioni: sì.** Il flusso non segnato |φ_SFT|, integrato sulle mappe AFT per |B| > 20 G nello stesso riquadro (e in un riquadro allargato di 25° a E e a O), è confrontato con |φ_304| ricavato dal proxy 304 Å.
  - Fig. 3: AFT con assimilazione continua.
  - Fig. 4: assimilazione **fermata al picco 304 Å**, poi evoluzione puramente modellata per una o più rotazioni.
  - Per tre AR con picco sul lato nascosto (11272, 11484, 11726) un bipolo è inserito a mano. Flusso dal proxy 304 Å, separazione dalla deviazione standard pesata della distribuzione 304 Å sopra 170 DN/s, tarata su 19 AR al meridiano centrale (Fig. 5). Tilt dalla legge di Joy γ(L) = 0.51|L| − 0.8°.
- Scale temporali: da giorni a più rotazioni. La verifica è fatta nei momenti in cui |φ_304| scende a 0,8, 0,6, 0,4 e 0,2 del picco (Fig. 6).
- Metrica: flusso totale non segnato. Fig. 6 mostra la correlazione di Pearson r (r = 0.92, solo nell'etichetta della Fig. 6 sinistra, non nel testo) e il rapporto dei flussi in funzione del tempo dal picco.
- Funzione obiettivo e fit dei parametri SFT: **nessuno**; il confronto è solo diagnostico.
- Modello d'errore esplicito o approccio bayesiano: **non trovato nel testo**. L'unica scala di bontà è "entro un fattore 2".

#### 4. Risultati quantitativi chiave
- Relazione flusso-luminosità (Sez. 3.2, Fig. 2): "B = 0.71 ± 0.01 and A = −8.41 ± 0.15", correlazione "ρ =0.96".
  - Con soglie diverse (AIA 5, 85, 190 DN/s; HMI 20, 40, 80 G) le correlazioni restano "larger than 0.90".
  - A 40 G: A = −7.69, B = 0.68. A 80 G: A = −6.83, B = 0.64.
- Passaggio da intensità EUVI eliografica ad AIA: "C = −0.9 ± 0.3 and D = 1.11 ± 0.04" (Sez. 3.2).
- Separazione da 304 Å vs separazione HMI (Fig. 5, 19 AR): A = 7.45e8 ± 5.91e8 cm, B = 0.63 ± 0.15 (valori letti dalle etichette della figura).
- Scalabilità (Sez. 3.1, Fig. 1): le curve di luce si scalano con l'intensità di picco, cioè "an active region twice as bright at peak, will live twice as long".
- Predizione AFT (Sez. 5.2, Fig. 6): "The flux can be consistently predicted within a factor of 2". Conclusioni: "realistic prediction, within a factor of 2, for the total flux evolution". Secondo gli autori l'AFT "does very well in reproducing the amount of flux decayed over one solar rotation".
- Uscita dal riquadro per rotazione differenziale: "not a major source of error" (Sez. 5.1).
- Subito dopo lo stop dell'assimilazione (11259, 11672) c'è un **decadimento rapido** del flusso modellato, attribuito a "stochastic differences between the actual and simulated convection patterns". L'effetto è probabilmente più marcato per AR con poca separazione tra le polarità; 11765, con separazione circa doppia, non mostra questo periodo di aggiustamento.
- Precedente richiamato (Upton & Hathaway 2014b): inversione polare del ciclo 23 prevista "to within four months, with four out of five of their predictions accurate to within a month".

#### 5. Incertezze dichiarate
- Solo gli errori dei coefficienti dei fit (sopra) e l'intervallo "factor of 2". Nessuna barra d'errore sui flussi modellati o osservati: **non trovata nel testo**.

#### 6. Limiti dichiarati
- AR isolate: "not the most common evolutionary scenario". L'applicabilità "needs to be demonstrated in active regions inside large active region complexes".
- Nuove emergenze sul lato nascosto non sono note al modello (11150, 11272, 11726). L'interazione con flusso vicino non assimilato fa divergere 11158 alla seconda rotazione.
- La formula erf di Mosher φ+ = φo erf(a/√(4Dt)) è "insufficient to fit the slope of the light curves": non tiene conto del flusso sotto soglia né della concentrazione nel network.
- Tilt dalla legge di Joy: "crude approximation". Tilt da fit gaussiano 2D: "unreliable in general".
- La precisione potrebbe peggiorare lentamente col tempo, forse per contributi non modellati come nuove emergenze.

#### 7. Rilevanza
- **(a)** Parziale. Per le tre AR con picco sul lato nascosto il bipolo inserito a mano dà la stessa accuratezza "entro un fattore 2" delle AR assimilate, ma manca un confronto mappa-vs-bipolo sulla stessa AR.
- **(b)** È il precedente più vicino: assimilazione fermata e confronto del flusso non segnato della singola AR con osservazioni successive. Però l'orizzonte è di rotazioni, non 1–4,5 giorni; la verità è per lo più un proxy EUV, non HMI; la metrica è solo il flusso totale, senza correlazione pixel a pixel; e la tolleranza (fattore 2) non viene da un modello d'errore. Per il nostro orizzonte breve è utile la segnalazione del decadimento rapido subito dopo lo stop dell'assimilazione, dovuto al riadattamento al pattern convettivo simulato (in AFT); in un SFT diffusivo il fenomeno analogo da controllare è la perdita iniziale di flusso per diffusione e cancellazione.
- **(c)** Nessun modello d'errore né approccio bayesiano. Usare una scala d'errore dalla ripetibilità resta quindi una novità rispetto a questo lavoro.
- **(d)** Solo indiretta: AFT validato su scale lunghe (inversioni polari), non qui.

---

### Scheda 2 — Whitbread, Yeates, Muñoz-Jaramillo & Petrie (2017)

#### 1. Riferimento
- T. Whitbread, A. R. Yeates, A. Muñoz-Jaramillo, G. J. D. Petrie, "Parameter optimization for surface flux transport models", arXiv:1708.01098v1 [astro-ph.SR], 3 ago 2017.
- Il preprint riporta solo "Astronomy & Astrophysics manuscript no. whitbread17_printer". Volume e pagina non sono nel testo del preprint; il riferimento completo "2017, A&A, 607, A76, doi:10.1051/0004-6361/201730689" compare nella bibliografia di Luo et al. 2025 (scheda 3).

#### 2. Dati e modello
- Verità osservativa: butterfly diagram della componente radiale dei magnetogrammi NSO Kitt Peak, KPVT prima di CR 2007 e SOLIS da CR 2007 (dati SOLIS riprocessati).
  - Correzione polare: interpolazione con spline cubica delle medie annuali dei campi oltre ±75° (anni con inclinazione favorevole dell'asse solare); tra ±60° e ±75° mescolanza di dati reali e interpolati.
  - Trattamento: interpolazione giornaliera, media su 27 giorni, filtro gaussiano, campionamento una volta per CR.
- Cicli: 23 (1D e 2D), poi 21, 22 e 24 (solo 2D).
  - Ciclo 21: 1 mag 1976–10 mar 1986.
  - Ciclo 22: 10 mar 1986–1 giu 1996.
  - Ciclo 23: 1 giu 1996–3 ago 2008.
  - Ciclo 24: 3 ago 2008–1 gen 2016.
- **Modello 1D** (eq. 1): media in longitudine, avvezione-diffusione con termine −B/τ (Schrijver et al. 2002). Espansione in Y_l0, Runge-Kutta adattivo (4,5), 180 celle in latitudine.
  - Sorgenti: 1644 BMR del ciclo 23 (database Yeates et al. 2007 da mappe sinottiche NSO), mediati in longitudine.
- **Modello 2D** (eq. 8; Yeates et al. 2015): assimila la **forma reale** delle regioni forti sopra una soglia B_PAR, sostituendo il campo esistente. Differenze finite sul potenziale vettore, griglia 180 (sin-latitudine) × 180 (longitudine), sistema di Carrington.
  - Rotazione differenziale (eq. 9): ω = 0.521 − 2.396 cos²θ − 1.787 cos⁴θ deg/day.
- Flusso meridiano (eq. 3): v(θ) = −v0 sin^p θ cos θ, con v0 e p liberi.
- Condizione iniziale (eq. 4): B(θ,0) = B0 |cos θ|^7 cos θ.
- Intervalli di ricerca: η 100–1500 km²/s; v0 5–30 m/s; p 0–16; τ 0–32 yr; B0 0–50 G; TAF 0–1,5; B_PAR 10–50 G.

#### 3. Metodo
- Ottimizzazione con algoritmo genetico PIKAIA 1.2 (versione MPI MPIKAIA): 46 individui per 500 generazioni. Una simulazione 1D dura circa 90 s; con 46 processori il tempo totale passa da 24 giorni a circa 12,5 h.
- Funzione obiettivo (eq. 5): fitness = χ⁻², con χ² = 1/(n−k) Σ_ij [(B_obs − B(x))/σ]².
- **Modello d'errore esplicito** (eq. 6–7): σ² = σ_obs² + σ_model².
  - σ_obs(θ_i, t_j) = (0.1 B_obs(θ_i, t_j) + ε)/sin θ_i, con ε un piccolo incremento il cui valore **non è nel testo**.
  - Effetto: le osservazioni vicino ai poli e nelle AR forti pesano meno, quindi l'ottimizzazione favorisce le "transport regions" a medie latitudini.
  - "since the model error structure is unknown, we compute χ−2 with σmodel = 0".
  - Indipendenza dei punti assunta: "for simplicity here we assume independence".
- "Intervalli accettabili": il parametro minimo e massimo tra tutti gli individui con fitness "above 95% of the maximum χ−2". Non è un intervallo di confidenza statistico.
- Confronto di singole regioni con osservazioni successive: **no**. Il confronto è solo sul butterfly diagram per CR e, come diagnostica, sul momento di dipolo assiale (Fig. 5, 11). Approccio bayesiano: **non trovato nel testo**.
- Sez. 4: confronto con il flusso meridiano da feature tracking MDI (D. Hathaway, eq. 10) e fit dell'eq. 3 al profilo medio osservato.

#### 4. Risultati quantitativi chiave
Tab. 1, ricostruita per colonne; tra parentesi gli intervalli accettabili; "fisso" = parametro fissato nella corsa.

| Regime | χ⁻² | η (km²/s) | v0 (m/s) | p | τ (yr) | B0 (G) | TAF | B_PAR (G) |
|---|---|---|---|---|---|---|---|---|
| (a) 1D, C23 | 0.89 | 351.6 [229.4, 546.9] | 14.0 [11.3, 22.5] | 3.24 [2.98, 4.50] | 2.4 [1.9, 3.5] | 16.5 [12.8, 20.9] | 1.00 fisso | n/a |
| (b) 1D+TAF | 1.09 | 373.5 [233.3, 582.8] | 11.0 [8.2, 16.5] | 2.44 [1.82, 2.96] | 3.7 [2.9, 6.1] | 11.7 [8.5, 14.8] | 0.55 [0.41, 0.61] | n/a |
| (c) 2D+B_PAR | 0.65 | 455.6 [371.6, 651.0] | 11.2 [8.6, 14.4] | 2.76 [1.64, 4.71] | n/a | 8.3 [5.3, 10.2] | n/a | 39.8 [31.7, 49.4] |
| (d) 2D+τ | 0.67 | 453.5 [299.5, 807.7] | 9.6 [6.8, 15.2] | 2.15 [1.50, 3.95] | 4.5 [1.6, 30.3] | 12.9 [6.5, 18.4] | n/a | 39.8 fisso |
| (e) 1D, p fisso | 0.85 | 361.4 [220.1, 642.8] | 8.3 [7.4, 10.9] | 1.87 fisso | 1.9 [1.5, 2.3] | 16.3 [11.8, 21.4] | 1.00 fisso | n/a |
| (f) 2D, p fisso | 0.64 | 482.1 [356.1, 712.9] | 11.5 [8.8, 15.2] | 1.87 fisso | n/a | 9.7 [7.1, 12.8] | n/a | 39.8 fisso |
| (g) 2D, C21 | 0.87 | 455.7 [342.7, 667.0] | 9.2 [6.6, 12.0] | 2.33 [1.33, 3.93] | n/a | 6.6 [4.5, 9.4] | n/a | 39.8 fisso |
| (h) 2D, C22 | 0.84 | 506.2 [365.1, 760.9] | 8.7 [6.1, 11.7] | 2.18 [0.98, 3.60] | n/a | 10.5 [7.5, 13.8] | n/a | 39.8 fisso |
| (i) 2D, C24 (metà) | 0.99 | 454.6 [292.6, 821.7] | 8.2 [5.4, 12.5] | 2.05 [0.62, 5.22] | n/a | 4.2 [2.6, 5.4] | n/a | 39.8 fisso |

- Correlazioni tra individui accettabili (Sez. 2.5.2): v0–p "r = 0.86"; v0–τ "r = 0.81".
- Decadimento (Sez. 2.5.2):
  - Con la diffusione radiale "alla Baumann" il modo più basso ha "τ1 = 2.7 yr (with a corresponding volume diffusion of η = 190 km2 s−1)".
  - Senza decadimento il campo polare 1D diventa troppo forte (Fig. 5).
  - Nel 2D con decadimento: "τ = 4.5 yr"; il decadimento migliora i tempi di inversione di "5–10 CR".
  - Cicli 21, 22, 24 (Sez. 5.3): "τ = 10.2 ∈ [3.1, 32.0] yr, τ = 7.6 ∈ [3.1, 32.0] yr and τ = 15.1 ∈ [2.5, 32.0] yr".
- Ritardo di inversione: nord circa 5 CR nel 1D (a); nel ciclo 21 la differenza è "in the region of 10 CR".
- Tilt (Sez. 2.6): "The optimal value of 0.55 for TAF is lower than that found by Yeates (2014) (TAF ∼ 0.8) and Jiang et al. (2011) (TAF ∼ 0.72)". Viene citato Cameron et al. 2010: un fattore 0,7 "mimics the effect of inflows around active regions".
- Statistica χ⁻² (Sez. 2.4): "n − k ∼ 16 000–30 000", con intervallo al 99% "typically [0.98, 1.02]". Il valore χ⁻² = 1.09 del regime (b) cade fuori, e gli autori lo interpretano come segno di un σ_model strutturato in θ e t: "plainly a limitation of the χ−2 statistic".
- Flusso meridiano osservato (Sez. 4): fit all'MDI medio "v0 = 11.3 m s−1 and p = 1.87" (picco a ±35°). Fit al profilo di Lemerle: v0 = 13.6 m/s, p = 3.88. Il profilo 1D ottimale è "too fast" e ha il picco a latitudine più bassa del profilo osservato.
- B_PAR ottimale 39.8 G, contro 15 G usati da Yeates et al. 2015, che cadono fuori dall'intervallo accettabile.

#### 5. Incertezze dichiarate
- Solo gli "intervalli accettabili" (fitness ≥ 95% del massimo); gli autori avvertono che fissare un parametro cambia ottimi e intervalli degli altri.
- Nessun errore formale sui parametri.
- "comparing fitness values is always with respect to the chosen error structure".

#### 6. Limiti dichiarati
- "the optimal values in Table 1 are with respect to the measure of choice in Equation 5, and other choices of metric might give different results".
- Si assume l'indipendenza dei punti e σ_model = 0.
- Flusso meridiano statico, senza dipendenza dal tempo né inflows.
- Il profilo flessibile non rappresenta i controflussi ad alta latitudine.
- τ è fenomenologico e non osservato.
- Il TAF "is not a physical phenomenon, rather a method of reducing the flux".
- L'approssimazione BMR nel 1D produce surge polari spurie, perché sovrastima il contributo delle regioni piccole.
- Il ciclo 24 è coperto solo a metà, quindi gli intervalli sono più larghi.

#### 7. Rilevanza
- **(a)** Molto rilevante. Gli autori confrontano due modi di inserire le sorgenti: bipoli idealizzati (BMR, modello 1D) e forma reale delle regioni (modello 2D), ma con modelli diversi e non nello stesso SFT.
  - Il 2D riproduce dipolo assiale e butterfly diagram **senza** termine di decadimento.
  - Il 1D con BMR richiede τ = 2,4 yr, oppure TAF = 0,55.
  - Gli autori concludono "the method of flux assimilation in the 2D model is superior to the insertion of idealized BMRs". Il nostro pilota (a), fatto nello stesso SFT, isolerebbe proprio questo effetto.
- **(b)** Nessun confronto per singola regione a giorni. Indica solo che gli ottimi di η (circa 350–500 km²/s) e v0 (circa 8–14 m/s) dipendono dal modello e dalla metrica.
- **(c)** È il precedente metodologico diretto: un modello d'errore osservativo esplicito σ_obs ∝ (0,1|B| + ε)/sin θ dentro un χ², con autocritica esplicita.
  - Assunzione d'indipendenza; σ_model posto a 0; χ⁻² fuori dall'intervallo al 99%.
  - "Intervalli accettabili" non probabilistici.
  - Una catena bayesiana con errore tarato sulla ripetibilità e una correlazione esplicita colmerebbe esattamente queste lacune.
  - Le forti degenerazioni v0–p e v0–τ (r = 0,86 e 0,81) indicano posteriori correlate da aspettarsi.
- **(d)** Il TAF ottimale 0,55 e la dipendenza di τ dal ciclo (2,4 yr nel ciclo 23 contro 7,6–15,1 yr negli altri) mostrano che un campo polare debole si può ottenere con meccanismi alternativi: riduzione del tilt, decadimento o flusso più veloce. Un bilancio con e senza tilt quenching deve quindi controllare questa degenerazione.

---

### Scheda 3 — Luo, Jiang & Wang (2025)

#### 1. Riferimento
- Yukun Luo, Jie Jiang, Ruihui Wang, "Simulation of Solar Surface Flux Transport Constrained by Magnetic Power Spectra. I. Flux Transport Parameter", arXiv:2509.05989v1 [astro-ph.SR], 7 set 2025 ("Draft version September 9, 2025", AASTeX7).
- Rivista, volume e pagina: **non trovati nel testo**.

#### 2. Dati e modello
- Dati: mappe sinottiche MDI/SOHO con correzione polare. Ciclo 23; condizione iniziale CR 1911 (luglio 1996).
  - Mappe originali 3600 × 1440 (uniformi in sin-latitudine), ricampionate a 360 × 180 uniformi in latitudine e longitudine.
  - Spettri osservati da Luo et al. 2023 e 2024.
- Sorgenti: AR **reali** dal database ARISE (Wang et al. 2023, 2024; v3.0 su Zenodo), tutte assimilate l'ultimo giorno di ogni CR (cadenza 1 CR), sostituendo la regione corrispondente.
  - Le polarità sono riscalate separatamente con S_P = (φ_net + φ_uns)/(2φ_P) e S_N = (φ_net − φ_uns)/(2φ_N) (eq. 7), per conservare il flusso netto e quello non segnato.
- Equazione (eq. 1): SFT standard. "The additional radial decay [...] are not considered here", quindi **nessun τ**.
- Rotazione differenziale (eq. 2, Snodgrass 1983): ω = 13.38 − 2.30 cos²θ − 1.62 cos⁴θ − 13.2 deg/day (sistema di Carrington).
- Flusso meridiano, tre profili:
  - Profilo 1 (default, van Ballegooijen et al. 1998): v = −v1 sin(πλ/λ0) per |λ| < λ0, con λ0 = 75°.
  - Profilo 2 (Komm et al. 1993 modificato): si annulla ai poli.
  - Profilo 3 (forma di Wang 2017): −v3 tanh(λ/6°) cos²λ, picco a circa 13°.
  - I profili 1 e 2 hanno il picco a circa ±40°.
- Parametri di default: "v1 = 13 m s−1 and η = 280 km2 s−1, resulting in λR = 6.5°", con Δv = 0.545 m/(s·deg). λR = √(η/(R☉Δv)) (eq. 6, Petrovay et al. 2020). Diffusività esplorata 100–550 km²/s.
- Numerica: metodo spettrale in Y_lm (algoritmo Holmes & Featherstone), l_max = 60 di default (fino a 140 nei test), RK4, Δt ≈ 1 giorno. Finestra di Tukey contro il ringing di Gibbs.

#### 3. Metodo
- Confronto **globale** per CR fra spettri di potenza magnetici osservati e simulati, più le diagnostiche classiche: dipolo assiale B_1,0, flusso totale non segnato, butterfly diagram (Fig. 3).
- Metrica (eq. 9): rMSE = (1/60) Σ_{l=1}^{60} (P_o,l − P_s,l)² / P_s,l².
  - Soglia: rMSE ≤ 0.25 indica uno spettro "consistente".
  - f = frazione di CR consistenti sulle 167 CR del ciclo.
- Scansioni: λR fisso con (η, v0) variabili; λR da 4° a 9° (η da 106 a 537 km²/s con v1 = 13 m/s); i tre profili a parità di Δv.
- Confronto di singole regioni con osservazioni successive: **no**; il confronto è sulla mappa globale per CR.
- Modello d'errore esplicito o approccio bayesiano: **non trovato nel testo**. La soglia 0.25 è una scelta senza giustificazione statistica dichiarata.

#### 4. Risultati quantitativi chiave
- Validazione (Sez. 3.1): il dipolo assiale concorda "throughout the entire solar cycle". Il flusso non segnato è sottostimato ai minimi, attribuito alle regioni effimere non assimilate. Il calo intorno al 1999 dipende dalla mancanza di dati MDI.
- Spettri, scala l ≤ 60 (Sez. 3.2.1): rMSE "approximately 0.022" per CR 1916 e CR 1993; f = 58.7%. I risultati sono indipendenti da l_max (60, 100, 140; Tab. 1).
- Scale piccole, l > 60: le simulazioni hanno sistematicamente meno potenza. La causa indicata è l'approssimazione diffusiva della supergranulazione.
  - Eq. 10: T_l = R☉²/(η l(l+1)), con "T60 = 5.5 days".
  - Le conclusioni parlano di scale "smaller than 73 Mm (l ≳ 60)".
- Tab. 1, rMSE (CR 1916 / CR 1993) e f:

| Caso | rMSE CR 1916 | rMSE CR 1993 | f |
|---|---|---|---|
| η = 250 | 0.020 | 0.024 | 51.5% |
| η = 350 | 0.028 | 0.018 | 67.1% |
| η = 500 | 0.041 | 0.022 | 68.3% |
| Profilo 1 | 0.022 | 0.021 | 58.7% |
| Profilo 2 | 0.080 | 0.026 | 37.1% |
| Profilo 3 | 0.008 | 0.032 | 31.7% |

- Scansione in λR (Sez. 3.3.2, Fig. 6): "reaching a peak of 60.5% at λR = 6.25°", minimo 36.5% a 4° e 9°. Nell'intervallo 5.75°–6.75° f resta sopra il 90% del picco.
  - Con v1 = 13 m/s: η ≈ 220–300 km²/s.
  - Con η = 500: v0 = 21.6–29.6 m/s, cioè Δv = [0.905, 1.24] m/(s·deg).
- Confronto con la letteratura citata: Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024) danno l'ottimo "λR = 5.94°" e l'intervallo "6.58 ± 0.99°"; R. Wang et al. 2024 danno λR = 5°.
- Separazione dei processi (Sez. 3.3.1): per 20 ≲ l ≲ 60 la potenza è fissata dalle sorgenti AR; per l ≲ 20 dai parametri di trasporto. Al minimo, a λR fisso, i modi dispari (l = 1, 3, 5) cambiano poco, mentre i pari (l = 2, 4) calano al crescere di v0 e η.
- Profili (Sez. 3.3.3):
  - Profilo 2: potenza l = 5 "nearly three times stronger than observed".
  - Profilo 3: migliore a l = 3 e 5 al minimo, ma f = 31.7% sul ciclo. Portato a 13 m/s, darebbe Δv = 2.17 m s⁻¹ deg⁻¹ e il modello "fails to reproduce polar field reversal".
  - Conclusione: "the poleward flow above about ±60° latitudes is likely very weak or nearly absent".
- Quenching (Sez. 4): citando Talafha et al. 2022, λR < 10° indica il latitude quenching come forma dominante di non linearità; quindi "our proposed λR range provides additional evidence supporting the dominant role of latitude quenching".

#### 5. Incertezze dichiarate
- Nessuna incertezza formale sui parametri; l'intervallo di λR è definito dal criterio f ≥ 90% del picco.
- Incongruenze interne del testo:
  - Sez. 3.3.1 dice v1 "11.6 to 23.2", Tab. 1 riporta "v0 = 11.8".
  - Il testo cita "v0 = 23.3", la tabella 23.2.
  - In Sez. 3.3.3 si legge "The f value [...] is 0.032", ma 0.032 è un rMSE.
  - Il testo rinvia a "Figures 3 (e) and (f)" per spettri che sono in Fig. 4.

#### 6. Limiti dichiarati
- L'approssimazione diffusiva non cattura il clumping del network (l > 60).
- Le strutture tra l = 12 (365 Mm) e l = 56 (78 Mm), più piccole delle AR, non sono assimilate.
- Errori d'identificazione delle AR: AR del lato nascosto diffuse, regioni unipolari nei complessi.
- I profili meridiani vengono da feature tracking.
- I risultati su λR valgono per il profilo 1.
- Al massimo dominano i modi non assialsimmetrici e serve altro lavoro.
- L'effetto dell'approssimazione BMR è rimandato all'articolo II.

#### 7. Rilevanza
- **(a)** Gli autori adottano AR reali (mappe) e annunciano il confronto con BMR nell'articolo II. Riportano la letteratura secondo cui la BMR "tends to overestimate the axial dipole strength" (Yeates 2020; Wang Z.-F. 2021, solo per le regioni asimmetriche; Wang R. 2024) e il caso di Jiang 2019 sulle AR complesse. È il quadro su cui inserire il pilota (a).
- **(b)** Con η = 280 km²/s, T_60 = 5,5 giorni: nell'arco di 1–4,5 giorni la diffusione cancella le strutture con l > 60 (sotto circa 73 Mm), che invece nelle osservazioni persistono nel network.
  - Un confronto pixel a pixel a 1–4,5 giorni con un SFT diffusivo deve aspettarsi un deficit sistematico a piccola scala.
  - Conviene quindi un confronto su scale lisciate o una metrica a bande di l, e il modello d'errore deve includere questo termine di discrepanza, oltre alla ripetibilità di misura.
- **(c)** Nessun approccio probabilistico. Offre però una possibile statistica riassuntiva multi-scala (spettro per l) e mostra la forte degenerazione η–Δv, riassunta da λR: un posterior bayesiano dovrebbe essere allungato lungo λR costante.
- **(d)** Due punti utili:
  - λR ottimale tra 5,75° e 6,75° per il profilo 1, e l'affermazione, citata da Talafha 2022, che λR < 10° renda dominante il latitude quenching. Questo è rilevante per pesare il tilt quenching rispetto al latitude quenching nel bilancio fonte → campo polare.
  - Il flusso polare debole oltre ±60° influenza la distribuzione del campo polare (modi l = 3 e 5).

---

### Scheda 4 — Nalavadi & Sudhakar (2026)

#### 1. Riferimento
- Ahaan Nalavadi, Manju Sudhakar, "On Modelling the Far-Side Unsigned Magnetic Flux Evolution of Long-Lived NOAA Active Regions", accettato per J. Astrophys. Astr. (ricevuto 15 apr 2026, accettato 3 nov 2026), arXiv:2611.22051v1 [astro-ph.SR], 17 nov 2026.
- Volume e pagina: **non trovati nel testo** (15 pagine nel preprint).

#### 2. Dati e modello
- Strumenti:
  - SDO/AIA 304 Å, Level 1.5 con correzione della degradazione, in DN/s.
  - SDO/HMI hmi.M_720s LOS, trattato come non segnato e deprojettato B_r ≃ B_LOS/µ (versione primaria).
  - STEREO-A/EUVI 304 Å per il lato nascosto.
- Coppie AIA–HMI con scarto ≤ 6 min; campionamento a 36 min.
- Periodo: AR 12192 seguita su quattro CR (2155–2158), dal 22 set al 21 dic 2014. Numeri NOAA 12173, 12192, 12209, 12237; HARPNUM 4580, 4698, 4817, 4920 (Tab. 1).
- Geometria: µ compreso fra 0,66 e 0,95 sul lato vicino; separazione STEREO-A 168°–172°; µ ≥ 0,4 sul lato nascosto.
- **Nessun modello SFT.** È un proxy empirico 304 Å → flusso non segnato medio per pixel. Parametri SFT (diffusività, flusso meridiano, τ): **non applicabili / non trovati nel testo**.
- Segmentazione: I > 3 × mediana del disco, apertura e chiusura morfologica, area ≥ 500 pixel, componente connessa più grande.
  - Riquadro CEA di dimensioni fisse pari a una patch SHARP, centrato sul centroide.
  - Finestra di calibrazione ±3 giorni dal meridiano centrale, escludendo i brillamenti (GOES/HEK) (Tab. 2).

#### 3. Metodo
- Relazione (eq. 5): log10 Φ̄ = C + D log10(Ī/Ī0), con il flusso come variabile dipendente e Ī0 = 351.1 DN s⁻¹ per pixel.
  - Fit WLS in log; pesi dall'errore di flusso più uno scatter intrinseco risolto in modo che χ²_rid = 1.
- **Modello d'errore esplicito** (Sez. 4.2):
  - Flusso: σ_Φ = ΔA σ_B √N con "σB = 6 G" (rumore nominale HMI 720 s per pixel); con la deproiezione σ_Φ = ΔA σ_B (Σ µ_i⁻²)^1/2.
  - Intensità (eq. 4): σ_Ī² = (σ_pix/√N)² + (f_sys Ī)².
    - AIA: σ_pix = 5 DN/s, f_sys = 0.08.
    - EUVI: σ_pix = 8 DN/s, f_sys = 0.12.
    - Definiti "deliberately conservative envelopes rather than formally propagated calibration errors".
- **Correlazione temporale dei campioni** trattata con un block bootstrap a blocchi di 1 giorno (10³ ricampionamenti).
- Validazione fuori campione: fit sui passaggi 1–2, predizione sui passaggi 3–4. È un confronto tra predizione e misura di flusso sugli stessi istanti, non un'evoluzione nel tempo.
- Lato nascosto: fattore di scala EUVI→AIA S = (S_L S_R)^1/2, ricavato dai flussi HMI medi nelle 24 h adiacenti ai bordi (eq. 6–8).
- Confronto di un'evoluzione modellata (SFT) con osservazioni successive: **no**. Approccio bayesiano: **no**; è frequentista con bootstrap.
- Sensibilità (Tab. 5): ODR contro WLS, f_sys, σ_pix, LOS contro deprojettato, finestra ±2–5 giorni, trend dei residui con µ.

#### 4. Risultati quantitativi chiave
- Coefficienti (Tab. 3):
  - "C = 17.389 ± 0.018", "D = 1.392 ± 0.212" (errori da block bootstrap); correlazione C–D +0.47.
  - Scatter intrinseco "0.104" dex; n = 605.
  - Pendenza diretta B = 0.366 ± 0.015; prodotto BD = 0.51.
  - Errori formali 0.0043 e 0.066, "optimistic".
- Correlazione dei campioni (Sez. 5.2): gli errori bootstrap sono più grandi di quelli formali di un fattore "approximately 4.2 and 3.2"; ne segue "an effective independent sample size of roughly 58 rather than the 605 individual samples".
- Validazione (Sez. 5.1, Fig. 7): "Over 272 samples [...] the median log-space residual is +0.052 dex, the root-mean-square residual is 0.083 dex, and the median absolute fractional error is 14%". Il residuo medio è +0.058 dex. I passaggi successivi risultano predetti sistematicamente alti; le cause possibili (deriva della degradazione AIA o evoluzione fisica) non si separano.
- Finestra di calibrazione (Tab. 5): l'RMS sui passaggi di test cresce da 0.082 dex a ±2 giorni (n = 415) a 0.116 dex a ±5 giorni (n = 849); a ±3 giorni vale 0.083 dex con n = 605. La pendenza scende da 1.392 a 1.144.
- Modi di fit e varianti (Tab. 5):
  - ODR: D tra 1.55 e 1.82, RMS 0.11–0.12 dex.
  - Flusso LOS: C = 17.319, D = 1.628.
  - Grandezze totali invece che per pixel: scatter 0.095 dex contro 0.104, pendenza 1.18 contro 1.39.
- Dipendenza da µ: "−0.011 dex per unit µ", pari a circa 0.003 dex sull'intervallo di µ usato. Il centro-lembo stimato con u = 0.46 è invece un "loose upper bound".
- Lato nascosto (Tab. 4): mismatch ai bordi da −21.8% a +28.0%; S_L e S_R differiscono fino al 43%; normalizzazione assoluta "33–64%". Solo FS2 mostra un calo significativo, da circa 3.2×10¹⁷ a 1.9×10¹⁷ Mx pix⁻¹ in circa 10 giorni, con 9 campioni. FS1 (23 campioni) e FS3 (15 campioni) restano dentro l'involucro d'errore.
- **Verifica della fonte primaria.** Upton et al. 2024 stimano (4–6) × 10²² Mx di flusso non segnato
  mancante nelle simulazioni AFT basate sul solo lato visibile, attorno al massimo del ciclo 24 (2011–2015,
  §VI.2 e Fig. 9). Il valore è la differenza di flusso totale tra simulazioni con e senza apporti dal lato nascosto.
  L'incremento relativo massimo rispetto alla simulazione di riferimento è circa 10%. [Upton et al.](https://arxiv.org/html/2404.04280v1#S6.SS2)

#### 5. Incertezze dichiarate
- Errori dei coefficienti da block bootstrap.
- Scatter intrinseco 0.104 dex.
- Livello assoluto del lato nascosto incerto di "several tens of per cent".
- f_sys di EUVI come controllo dominante dell'ampiezza dell'involucro: 13% più stretto a 0.06, 41% più largo a 0.24.
- f_sys di AIA: cambia il flusso ricostruito dell'1.5%.

#### 6. Limiti dichiarati
- Una sola AR; i coefficienti "should be recalibrated" per altre regioni o fasi del ciclo.
- Si misura solo il flusso non segnato, non energia libera né elicità.
- Un fattore di scala unico non soddisfa entrambi i bordi; è la forma della curva, non il livello, a portare informazione.
- Correzione di degradazione AIA possibile fonte della deriva.
- La deproiezione presuppone un campo radiale, approssimazione peggiore alla periferia delle AR.

#### 7. Rilevanza
- **(a)** Nessuna.
- **(b)** Alta sul piano del modello d'errore, anche se non c'è SFT:
  - σ_B = 6 G per pixel HMI 720 s, con propagazione σ_Φ = ΔA σ_B √N e versione deprojettata. È la scala di rumore "nominale" da confrontare con la nostra ripetibilità misurata (coppie a 1–2 h); un rumore solo da pixel indipendenti renderebbe l'errore frazionario del flusso di una patch "typically very small", quindi la ripetibilità empirica sarà probabilmente dominata da termini sistematici.
  - Uso esplicito di riquadri CEA di dimensione SHARP e della deproiezione B_LOS/µ, con il µ della patch.
  - Il trend dei residui con µ è piccolo (−0.011 dex per unità di µ).
- **(c)** Mette in evidenza in modo quantitativo un punto chiave per un confronto bayesiano: campioni consecutivi a decine di minuti sono fortemente correlati, con N_eff ≈ 58 su 605 e incertezze formali sottostimate di 3–4 volte.
  - Una likelihood con campioni HMI ravvicinati (a 1–2 h, o le nostre 48 coppie di verifica) deve modellare la correlazione o usare blocchi.
  - Distingue inoltre lo scatter intrinseco tra passaggi, che porta parte della relazione, dal rumore di misura: un'analogia per separare discrepanza di modello e ripetibilità.
- **(d)** Un bilancio fonte basato solo su SHARP HMI intercetta le regioni emerse sul lato nascosto
  dopo che sono già evolute. L'ordine di grandezza di Upton et al. riguarda il divario tra simulazioni AFT.
  Il 25–30% del flusso emergente totale riportato da Nalavadi non è verificato su Upton et al.; la voce
  bibliografica ApJ 960, 123 indicata da Nalavadi corrisponde a un articolo su WASP-69 b. [ApJ 960, 123](https://doi.org/10.3847/1538-4357/ad11d0)

---

### Sintesi trasversale (solo da questi quattro testi)

- **Confronto SFT vs singola regione a 1–4,5 giorni con HMI**: nessuno dei quattro lo fa. Il più vicino è Ugarte-Urra et al. 2015: AFT con assimilazione fermata, flusso totale su una o più rotazioni, tolleranza "entro un fattore 2", nessun modello d'errore.
- **Modello d'errore esplicito**:
  - Whitbread et al. 2017: σ_obs ∝ (0,1|B| + ε)/sin θ, σ_model = 0, indipendenza assunta, χ⁻² fuori dall'intervallo al 99%.
  - Nalavadi & Sudhakar 2026: σ_B = 6 G, f_sys, block bootstrap, N_eff circa 58/605.
  - Nessuno usa la ripetibilità misurata né un approccio bayesiano.
- **Parametri di trasporto riportati**:
  - η: 351.6 (1D) e 455.6 (2D) km²/s per il ciclo 23 (Whitbread); default 280 e intervallo 220–300 a v1 = 13 m/s (Luo).
  - v0: 8–14 m/s (Whitbread); 13 m/s (Luo).
  - τ: da 2.4 a 15.1 yr a seconda di ciclo e modello (Whitbread); assente in Luo.
  - λR ottimale 5,75°–6,75° (Luo).
- **Mappa contro bipolo**: Whitbread trova l'assimilazione di forme reali superiore ai BMR (non serve τ, il TAF del BMR va a 0,55). Luo riassume la letteratura secondo cui i BMR sovrastimano il dipolo assiale e rimanda il test all'articolo II.

## Che cosa è nuovo nel nostro lavoro

Il giudizio si limita ai 32 testi letti integralmente. La letteratura sull'assimilazione operativa (ADAPT, Worden & Harvey 2000, Hickmann et al. 2015) non è stata letta: un confronto quotidiano tra previsione e magnetogramma potrebbe esistere lì. Ogni "non trovato" va quindi inteso come "non trovato nei testi letti", non come "non esiste".

### Quadro generale: che cosa è già stabilito

- **Una SFT guidata da regioni osservate riproduce il dipolo assiale HMI senza decadimento radiale e senza variare il flusso meridiano.**
  - Wang R. et al. 2025: r = 0.98, intervallo non specificato (legato al 2014–2015), nessun RMSE.
  - Luo et al. 2026: per HMI r = 0.98, RMSE 0.195 G, errore 1.6% sul ΔD del ciclo 24.
  - Yeates 2020: SHARP, ΔD = +2.51 G.
  - Wang R. et al. 2026: con i dati SO/PHI il χ² ridotto vale 1.08 per un solo profilo di flusso tra tre.
  - Per il periodo storico, Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024).
- **La parte "sorgente → dipolo" è quindi in gran parte già dimostrata, a livello di dipolo globale e su HMI.** Il gruppo Beihang ha prodotto quasi tutti questi risultati: Jiang, Wang R., Luo, Wang Z.-F. Il loro database ARISE (MDI+HMI, 1996–2025, 2892–3005 RA con Di e Df) è il concorrente diretto del nostro catalogo SHARP.
- **Gli stessi autori dichiarano che dipolo e diagramma a farfalla non bastano a vincolare separatamente sorgente e trasporto.** Wang R. et al. 2025, §4: "axial dipole strength and visual agreement with butterfly diagrams alone may not be sufficient to independently constrain the source or the transport parameters". Yeates et al. 2023 conferma la degenerazione η–u0. È qui che il nostro lavoro può aggiungere qualcosa.

### (a) Pilota mappa-vs-bipolo nello stesso SFT

**Già fatto:**
- Yeates (2020), con **gli stessi dati SHARP**: 1090 BMR (2010–2020), sovrastima del 24% del ΔD, 53 regioni con segno invertito, a = 0.56.
- Jiang et al. (2019): casi singoli HMI; AR 12673 inverte il segno.
- Iijima et al. (2019): asimmetria leader/follower.
- Wang Z.-F. et al. (2021): metodo algebrico generalizzato, 84 RA.
- Wang R. et al. (2024): ARISE; cDfB ≈ 2× cDf; 266 RA con segno invertito.
- Luo et al. (2026): sovrastima dei BMR simmetrici 54–96% per HMI e 130–205% per MDI; f ≈ 2 con k = 0.4 riproduce le mappe.

**Che cosa sarebbe il nostro pilota:** una **replica/estensione**, non un risultato nuovo in sé. La forbice tra il 24% di Yeates (2020) e il ≥54% di Luo et al. (2026) mostra però che il risultato dipende dalla costruzione del bipolo (dimensione, normalizzazione, trasporto). Documentare questa dipendenza con un protocollo congelato ha valore di replica.

**Possibili elementi nuovi, da affermare con cautela:**
- Uso di **più record per HARP** (14,195 record): Yeates prende un solo magnetogramma vicino al meridiano centrale, ARISE usa le sinottiche. Si può quindi stimare quanto la differenza mappa−bipolo dipenda dall'istante scelto, cioè dare un errore per regione alla differenza.
- Estensione al ciclo 25 con le SHARP fino al 2026. Il database SHARP di Yeates si ferma ad aprile 2020; Dash et al. 2024 usa 1643 BMR SHARP fino a settembre 2023; ARISE copre fino al 2025 ma da sinottiche.

### (b) Confronto con l'evoluzione osservata a 1–4.5 giorni, con errore dalla ripetibilità

**Nei testi letti non ho trovato un confronto quantitativo, regione per regione, tra patch evolute con SFT e magnetogrammi HMI osservati 1–4.5 giorni dopo, con un'incertezza ricavata da coppie ripetute a 1–2 h.** Gli elementi più vicini:
- Wang R. et al. 2026: χ² ridotto con errore plausibilmente uguale alla deviazione standard temporale delle osservazioni (non dichiarato); idea simile, ma sui profili polari.
- Chatterjee & Hazra 2026 e Upton & Hathaway 2014: assimilazione con rilassamento in ~6 h o pesi che decadono in ~1 settimana all'equatore, fino a diversi mesi ai poli; nessuna metrica di previsione.
- Qin et al. 2025: errore di misura dei tilt ottenuto confrontando due dataset indipendenti, non coppie ripetute dello stesso strumento.
- Jiang et al. 2015: σ dei tilt 11.5° da una seconda misura Kitt Peak e σ(A) = 18° − 0.02A, propagati con 20 realizzazioni.
- Ugarte-Urra et al. 2015: AFT su 10 regioni isolate. L'assimilazione viene fermata al picco e il flusso non segnato modellato è confrontato con un proxy EUV 304 Å su una o più rotazioni. Risultato: "within a factor of 2", senza modello d'errore e solo sul flusso totale. È il precedente più vicino, ma con orizzonte di settimane e osservabile diverso.
- Nalavadi & Sudhakar 2026: nessuna SFT, ma un modello d'errore esplicito per patch HMI di dimensione SHARP (σB = 6 G per pixel, deproiezione con µ). Mostra che campioni HMI ravvicinati sono fortemente correlati: N_eff ≈ 58 su 605, errori formali sottostimati di un fattore 3–4.

**Valutazione:** questo passo **potrebbe essere genuinamente nuovo** come test diretto del trasporto alla scala della singola regione.

**Avvertenze di sostanza:**
1. Su 1–4.5 giorni l'evoluzione di una patch è dominata da emersione residua, cancellazione e moti di supergranulazione e granulazione. L'approssimazione diffusiva della SFT non è pensata per questa scala; Wang R. et al. 2025 la indica come possibile causa di surge troppo forti. Un disaccordo misurerebbe quindi soprattutto il limite dell'approssimazione diffusiva, non un errore nel trasporto che costruisce il polo.
2. [stima mia] In 4.5 giorni un flusso meridiano di 13 m/s sposta il flusso di ≈5 Mm (≈0.4°). La lunghezza diffusiva √(2ηt) con η = 340 km²/s è ≈16 Mm (≈1.3°). La rotazione differenziale domina in longitudine. Le coppie a 1–4.5 giorni sono quindi poco informative su u0 e informative soprattutto su η e sulla rotazione differenziale. Lo strumento non può dire molto sul parametro che più conta per il polo (λR ∝ √(η/Δu)).
3. Luo et al. 2025 (§3.2) danno il tempo di diffusione T_l = R⊙²/(η l(l+1)), con T60 = 5.5 giorni per η = 280 km²/s. Una SFT diffusiva cancella dunque in pochi giorni le strutture sotto ~73 Mm (l ≳ 60), mentre nelle osservazioni il network persiste. Un confronto pixel a pixel a 1–4.5 giorni avrà quindi un deficit sistematico a piccola scala. Serve un termine di discrepanza del modello separato dalla ripetibilità di misura, oppure un confronto su scale lisciate o per bande di l.
4. Con 24 + 48 coppie la potenza statistica è limitata. Se i campioni vicini nel tempo sono correlati (Nalavadi & Sudhakar 2026 lo mostrano per campioni a 36 min; il rumore dei pixel lo assumono non correlato), il numero effettivo di dati indipendenti è minore del numero nominale.

### (c) Confronto bayesiano del trasporto con modello d'errore esplicito

**Già fatto, in forme diverse:**
- Dash et al. 2024 (ApJ 975, 288): filtro di Kalman d'ensemble (EAKF/DART) su SFT 1D. È però un esperimento a gemelli identici con dati **sintetici**: osserva solo Br a 60°N e stima solo v0, con η fisso. A cadenza di 1 giorno l'ensemble collassa.
- Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024): 10,000 run, obiettivo RMS sul flusso polare, ensemble di 20 realizzazioni della sorgente come incertezza; ne ricava λR = 5.94° con dispersione.
- Whitbread et al. 2017 (A&A 607, A76): algoritmo genetico con χ² e **modello d'errore osservativo esplicito** σ_obs = (0.1|B_obs| + ε)/sinθ, con σ_model = 0 e punti assunti indipendenti. Gli "intervalli accettabili" (fitness ≥ 95% del massimo) non sono intervalli di confidenza. Gli autori dichiarano che i risultati dipendono dalla metrica scelta; le degenerazioni v0–p e v0–τ hanno r = 0.86 e 0.81.
- Whitbread et al. 2018: η = 466.8 km²/s [325.7–747.3], v0 = 9.2 m/s [5.6–11.9], τ = 10.1 anni [3.6–31.9].
- Lemerle et al. 2015: algoritmo genetico. *Non letto*, citato da altri.
- Luo et al. 2025: metrica rMSE sugli spettri di potenza, λR ottimale 5.75°–6.75°, nessuna statistica probabilistica.
- Wang R. et al. 2026: χ² su tre profili alternativi.
- Wang R. et al. 2024: ottimizzazione di λR su cDf (5° MDI, 7° HMI).

**Non trovato:** un'inferenza bayesiana su dati **reali** con verosimiglianza costruita da un errore di misura **misurato** (ripetibilità), applicata all'evoluzione di singole regioni. **Questo sarebbe un elemento nuovo.**

**Da dichiarare:** la posteriori resterà degenere in η–u0 (Yeates et al. 2023, Fig. 4), e per il punto 2 di (b) u0 sarà guidato quasi solo dal prior. Va detto esplicitamente che le scale brevi vincolano η e la rotazione differenziale, non λR.

### (d) Bilancio finale sorgente → campo polare, con e senza quenching

**Già fatto:**
- Bilancio per regione e per ciclo:
  - Wang R. et al. 2024: cDf = +1.63 G (λR = 5°) su scala MDI contro +2.54 G osservati sulle sinottiche HMI CR 2097–2225 per il ciclo 24; non è detto se riscalato; intervalli diversi.
  - Yeates 2020: Di netto +3.32 G; ΔD SHARP +2.51 G.
  - Luo et al. 2026: ΔD simulato +2.56 G contro +2.519 G osservato, HMI.
  - Jiang et al. 2015: ciclo 23 con tilt reali; il cambiamento del dipolo dal 1996 è ~40% più piccolo che con Joy, e la differenza nasce entro ±10°.
- Quante regioni servono:
  - Whitbread et al. 2018: 500–750 regioni.
  - Wang R. et al. 2024: ~500 regioni.
  - Nagy et al. 2020 (modello 2×2D): le prime 5 per ARDoR in dettaglio, flusso e latitudine per le altre; ±30% nell'88% dei cicli contro il 74%.
- Quenching:
  - Cameron et al. 2010: TQ ciclo-dipendente come alternativa al decadimento.
  - Talafha et al. 2022: LQ/TQ ∝ C1 + C2/λR²; TQ "never negligible".
  - Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024): λR = 5.94° < 10°, LQ dominante; TQ debole, r = −0.50, p = 0.1.
  - Qin et al. 2025: tilt del ciclo 24 > ciclo 23 nei dati validati, a favore del TQ.
- Rumore di sorgente: Jiang et al. 2014 stimano dallo scatter dei tilt ±0.78 G al minimo del ciclo 17 (28–30%); 0.81 e 0.76 G nei cicli 14 e 19 (40% e 34%).

**Che cosa sarebbe il nostro bilancio:** un bilancio sorgente → polo con SHARP sui cicli 24–25 è in larga parte una **replica** di Yeates (2020), Wang R. et al. (2024/2025) e Luo et al. (2026).

**Possibili elementi nuovi:**
- **Propagare a ogni regione e al totale un errore costruito dai passi (a)–(c)**: ripetibilità del dipolo per regione, errore mappa−bipolo, posteriori del trasporto. Nessun lavoro letto dà una barra d'errore per regione su Di/Df basata su misure ripetute.
- Riportare il bilancio "con e senza quenching" come **controfattuale condizionato al modello**. Con quali avvertenze:
  - nei dati HMI i cicli sono 2 e il 25 non è concluso, quindi il campo polare al minimo 25/26 non è ancora osservato;
  - TQ e LQ si confondono, e con λR ≈ 5–7° (ARISE II; Yeates, Bertello, Pevtsov & Pevtsov, arXiv 2024) Luo et al. 2025 (§4), citando Talafha et al. 2022, sostengono che LQ pesi più di TQ. Un bilancio "con/senza tilt quenching" che ignori LQ rischia di attribuire al TQ effetti di latitudine;
  - lo scatter atteso (~0.8 G per ciclo, Jiang et al. 2014; in Nagy et al. 2020 ±30% è la soglia di successo, e la dispersione dell'errore relativo su ΔD è 0.212 con tilt e separazione medi e 0.101 con quelli reali) fissa la soglia sotto cui una differenza con/senza quenching non è rilevabile con un solo ciclo.

**Nota di scala.** ARISE moltiplica flussi e dipoli HMI per 1.36 per portarli sulla scala MDI (Wang R. et al. 2023/2024). Qin et al. 2025 usa la stessa calibrazione; Jiang et al. 2019 un fattore 1.3. I confronti numerici con i nostri valori su scala HMI devono tenerne conto.

### Sintesi in una riga per passo

| Passo | Stato in letteratura | Nostro contributo, formulato con prudenza |
|---|---|---|
| (a) mappa vs bipolo | Fatto (Yeates 2020 su SHARP; ARISE; Luo 2026) | Replica/estensione: ciclo 25, più record per HARP, errore per regione |
| (b) evoluzione osservata 1–4.5 d con errore da ripetibilità | Non trovato nei testi letti | Potenzialmente nuovo; informativo su η e rotazione, poco su u0 e λR |
| (c) trasporto bayesiano con errore esplicito | Solo OSSE sintetico (Dash 2024) e ottimizzazioni con RMS/χ²/GA | Potenzialmente nuovo su dati reali; posteriori degenere η–u0 da dichiarare |
| (d) bilancio sorgente → polo ± quenching | Fatto per il bilancio (ARISE, Yeates 2020, Luo 2026); quenching studiato su modelli e dati storici | Replica del bilancio; nuovo solo l'errore propagato per regione; controfattuale TQ debole con 2 cicli, e LQ da includere |

## Fonti (URL effettivamente aperti)

**Testi completi scaricati e letti** (PDF arXiv, convertiti con `pdftotext`):

| arXiv | Riferimento breve | Lettura |
|---|---|---|
| https://arxiv.org/pdf/2506.01416 | Wang R., Jiang & Luo 2025 | integrale (io) |
| https://arxiv.org/pdf/2604.04034 | Luo, Jiang & Wang R. 2026 | integrale (io) |
| https://arxiv.org/pdf/2008.03203 | Yeates 2020 | integrale (io) |
| https://arxiv.org/pdf/2104.04307 | Wang Z.-F., Jiang & Wang J.-X. 2021 | integrale (io) |
| https://arxiv.org/pdf/2308.06914 | Wang R., Jiang & Luo 2023 (ARISE I) | integrale (io) |
| https://arxiv.org/pdf/2405.06224 | Wang R., Jiang & Luo 2024 (ARISE II) | integrale (io) |
| https://arxiv.org/pdf/2502.11698 | Qin, Jiang & Wang R. 2025 | integrale (io) |
| https://arxiv.org/pdf/2112.14465 | Talafha et al. 2022 | integrale (io) |
| https://arxiv.org/pdf/2412.02312 | Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024) | integrale (io) |
| https://arxiv.org/pdf/2606.00441 | Alhosani, Talafha & Al-Wardat 2026 | integrale (10/12) |
| https://arxiv.org/pdf/1507.01764 | Jiang, Cameron & Schüssler 2015 | integrale (agente A) |
| https://arxiv.org/pdf/1006.3061 | Cameron et al. 2010 | integrale (agente A) |
| https://arxiv.org/pdf/1311.0844 | Upton & Hathaway 2014 | integrale (agente A) |
| https://arxiv.org/pdf/1808.04868 | Upton & Hathaway 2018 | integrale (agente A) |
| https://arxiv.org/pdf/1502.04854 | Yeates, Baker & van Driel-Gesztelyi 2015 | integrale (agente A) |
| https://arxiv.org/pdf/2609.32194 | Wang R. et al. 2026 (SO/PHI) | integrale (agente A) |
| https://arxiv.org/pdf/2607.16939 | Chatterjee & Hazra 2026 | integrale (agente A) |
| https://arxiv.org/pdf/2009.02299 | Petrovay, Nagy & Yeates 2020 | integrale (agente B) |
| https://arxiv.org/pdf/2009.02300 | Nagy, Petrovay, Lemerle & Charbonneau 2020 | integrale (agente B) |
| https://arxiv.org/pdf/1807.01617 | Whitbread, Yeates & Muñoz-Jaramillo 2018 | integrale (agente B) |
| https://arxiv.org/pdf/1712.02185 | Nagy et al. 2017 | integrale (agente B) |
| https://arxiv.org/pdf/1908.04474 | Iijima, Hotta & Imada 2019 | integrale (agente B) |
| https://arxiv.org/pdf/1901.00116 | Jiang, Song, Wang & Baranyi 2019 | integrale (agente B) |
| https://arxiv.org/pdf/1406.5564 | Jiang, Cameron & Schüssler 2014 | integrale (agente B) |
| https://arxiv.org/pdf/2303.01209 | Yeates et al. 2023 (review) | integrale (agente C) |
| https://arxiv.org/pdf/1503.08469 | Cameron & Schüssler 2015 (Science) | integrale (agente C) |
| https://arxiv.org/pdf/1408.3186 | Jiang et al. 2014 (review) | integrale (agente C) |
| https://arxiv.org/pdf/2409.15233 | Dash et al. 2024 (EnKF/OSSE) | integrale (agente C) |
| https://arxiv.org/pdf/1907.02107 | Petrovay 2020 (Living Rev.) | sezioni pertinenti (agente C); integrale il 9–10/12 |
| https://arxiv.org/pdf/1511.04030 | Ugarte-Urra et al. 2015 | integrale (agente D) |
| https://arxiv.org/pdf/1708.01098 | Whitbread et al. 2017 | integrale (agente D) |
| https://arxiv.org/pdf/2509.05989 | Luo, Jiang & Wang R. 2025 (spettri di potenza) | integrale (agente D) |
| https://arxiv.org/pdf/2611.22051 | Nalavadi & Sudhakar 2026 | integrale (agente D) |

**Aperti senza successo** (HTTP 403 o HTML invece del PDF): sono i tentativi per Virtanen et al. 2017, che resta quindi non verificato.
- https://www.aanda.org/articles/aa/pdf/2017/08/aa30415-17.pdf
- https://www.aanda.org/articles/aa/full_html/2017/08/aa30415-17/aa30415-17.html
- https://durham-repository.worktribe.com/OutputFile/1352238
- https://durham-repository.worktribe.com/output/1352206
- https://dro.dur.ac.uk/22641 (redirect)

**Scaricato per errore e scartato**: https://arxiv.org/pdf/1907.07430, un articolo di fisica nucleare con un identificativo sbagliato.

**Ricerche web** (solo per trovare gli identificativi; non usate come fonte di numeri): WebSearch su Upton & Hathaway, Yeates et al. 2015, Virtanen et al. 2017, Iijima et al. 2019, Jiang et al. 2019, Ugarte-Urra et al. 2015, Whitbread et al. 2017, Dash et al. 2024, Qin et al. 2025, Talafha et al. 2022, Yeates & Bertello 2025.
