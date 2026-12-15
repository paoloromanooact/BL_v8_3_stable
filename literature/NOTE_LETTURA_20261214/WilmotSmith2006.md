# Scheda di lettura — WilmotSmith2006 (Wilmot-Smith, Nandy, Hornig & Martens 2006)

**Livello di lettura:** testo integrale letto. Data 14 dicembre 2026; PDF dell'editore (IOP, ApJ 652:696–708, accesso
libero «bronze» indicato da Semantic Scholar), 13 pagine. Viste come immagini le pagine 699, 701, 702 (eq. 1–7,
Fig. 2, Fig. 4); il resto (eq. 8–9, didascalie Fig. 3, 5–14) dal testo estratto. Le lettere greche mancano nel testo
estratto; le equazioni sono state ricostruite dalle immagini.
**Passaggio documentato:** sorgente all'emersione e trasporto (ritardi fra strati sorgente; modello ridotto).

## 1. Riferimento completo (verificato)

A. L. Wilmot-Smith (St Andrews), D. Nandy (Montana State), G. Hornig (Dundee), P. C. H. Martens (Montana State), «A
Time Delay Model for Solar and Stellar Dynamos», The Astrophysical Journal 652, 696–708 (20 novembre 2006), DOI
10.1086/508013. **Nessuna versione arXiv trovata**: ricerche per titolo e per frasi dell'abstract nell'API arXiv senza
risultato; Semantic Scholar elenca solo DOI e MAG, non arXiv. Verifica: Crossref (titolo, rivista, volume, pagine
696–708), Semantic Scholar, PDF dell'editore. PDF salvato come `literature/pdf/WilmotSmith2006.pdf`.

## 2. Che cosa misurano o modellano

Un modello di dinamo a due equazioni differenziali con ritardo (DDE). I ritardi rappresentano il trasporto fra lo
strato dell'effetto Ω e quello dell'effetto α, spazialmente separati (Fig. 1). Studiano soluzioni periodiche, modulate e
irregolari nei regimi «flux transport–dominated» (τ > T₀ + T₁) e «diffusion-dominated» (τ < T₀ + T₁) (§1–3).

## 3. Dati e periodo (o modello e parametri)

- Valori fisici indicativi (§2, p. 699): T₀ (trasporto poloidale verso la tachoclina) dell'ordine di **10 anni** per la
  circolazione meridiana; T₁ (risalita del toroidale) dell'ordine di **3 mesi**; τ = L²_SCZ/η con L_SCZ = 0,3 R⊙ ≈
  2,1×10⁸ m e η ≈ 10¹² cm² s⁻¹, quindi **τ ≈ 13,8 anni**; B_max ≈ 10⁵ G.
- «we make no attempts here to reproduce actual solar or stellar values» (§2, p. 699): risultati adimensionali.
- Regime di trasporto: τ = 15, B_min = 1, B_max = 7, T₀ = 2, T₁ = 0,5 (Fig. 3–5, 7); Fig. 6 con T₀ = 4T₁ variabile.
- Regime diffusivo: τ = 1, T₀ = 10, T₁ = 4 (Fig. 8–12); Fig. 13 τ = 0,5; Fig. 14 τ = 100, T₀ = 40, T₁ = 10.

## 4. Metodo ed equazioni chiave (numerate come nel testo)

- **Eq. 1** (p. 699): f = [1 + erf(B_φ²(t) − B_min²)][1 − erf(B_φ²(t) − B_max²)]/4: soglia inferiore di galleggiamento e
  superiore (tubi forti senza tilt, D'Silva & Choudhuri 1993).
- **Eq. 2**: dB_φ/dt = (ω/L) A(t − T₀) − B_φ(t)/τ.
- **Eq. 3**: dA/dt = α₀ f(B_φ(t − T₁)) B_φ(t − T₁) − A(t)/τ. Il campo ritardato entra nel fattore lineare e nel
  quenching.
- **Eq. 4**: d²B_φ/dt² + (2/τ) dB_φ/dt + B_φ/τ² = (α₀ω/L) f(B_φ(t − T₀ − T₁)) B_φ(t − T₀ − T₁): conta solo la somma dei
  ritardi. Oscillatore smorzato criticamente forzato dal proprio passato.
- **Eq. 5–7**: analogia con l'oscillatore forzato; Ω T_d = arccot[(Ω²τ − 1/τ)/(2Ω)] e −N_D/(1 + Ω²τ²) = 1.
- **Eq. 8–9** (§4): fattori di perdita e^{−T₀/τ}, e^{−T₁/τ} durante il trasporto.
- Numero di dinamo N_D = α₀ωτ²/L.

## 5. Risultati numerici (con incertezze e posizione)

- Senza ritardi (T₀ = T₁ = 0) nessuna oscillazione: solo decadimento o punto fisso (§3).
- Regime di trasporto, N_D < 0: biforcazione a N_D = −12,696, periodo simulato P = 27,54; previsione analitica 27,58 e
  N_D = −12,67 (§3.1). Per N_D < −17,11 soluzioni periodiche con **salita più ripida del declino** (Fig. 4).
- Ampiezza lineare in |N_D| su più ordini di grandezza; periodo logaritmico (Fig. 5). Periodo e ampiezza crescono con
  T₀ + T₁ fino a ≈ 50 (Fig. 6).
- Fig. 4 (ω/L = −1,5, α₀ = 0,75): periodo ≈ 185 unità (lettura grafica).
- Regime diffusivo: soluzioni irregolari, periodo medio P = 31,6 (Fig. 8); episodi di attività ridotta più lunghi e
  regolari al crescere di |N_D| (Fig. 9–10). Biforcazione prevista a N_D = −1,039, P = 31,95 (§3.2).
- Conclusione degli autori: il Sole è «possibly (in its present state of activity) in the flux transport–dominated
  regime» (§5, p. 707).

**Conversioni [nostro calcolo].** Se τ = 15 corrisponde a 13,8 anni, l'unità vale ≈ 0,92 anni: T₁ = 0,5 ≈ 170 d,
T₀ = 2 ≈ 1,8 anni, ma il periodo di Fig. 4 (≈ 185 unità) diventerebbe ≈ 170 anni. Se invece si tara il periodo su 22
anni, l'unità vale ≈ 43 d e T₁ ≈ 22 d. Le due tarature sono incompatibili: i valori adimensionali non sono solari.

## 6. Limiti dichiarati dagli autori (con citazione breve e pagina)

- Parametri non solari, solo comportamento qualitativo (§2, p. 699).
- Il taglio nello spazio dei parametri con |N_D| crescente «may be artificial because it is not clear how field
  diffusivities are affected by rotation rate» (§4, p. 706).
- Nel regime di trasporto i minimi prolungati «would be hard to explain … without invoking some form of stochasticity»
  (§5, p. 707).

## 7. Per la seconda formula dell'eq. (8)

- **Isola Ṫ a T fissato?** No. Modello ridotto, nessun dato.
- **Primo ordine, dispari o pari?** Dispari: f(B(t − T₁))B(t − T₁) ≈ fB − T₁(fB)′Ḃ. Per unità di campo attuale il
  primo ordine è −T₁ Ḃ(f + Bf′)/(fB) [nostro calcolo]. Al secondo ordine compaiono Ḃ² e B̈.
- **Osservazione [nostro ragionamento].** Come in Jouve et al. 2010, il quenching usa il campo che emerge. Se T misura
  il flusso emerso, T₁ è già incluso in T e l'efficienza per unità di flusso non dipende da Ṫ. T₀ riguarda il ritorno del
  poloidale alla tachoclina: non entra nell'ε all'emersione.
- **Scala in giorni:** solo indicativa nel testo (T₁ ≈ 3 mesi, T₀ ≈ 10 anni, τ ≈ 13,8 anni). Nessuna taratura coerente
  dei parametri adimensionali (vedi sopra).
- **Comparabilità con il test HMI:** grandezza diversa (campi medi in un modello a zero dimensioni).
- **Uso possibile:** interpretazione. Forma con **ritardo netto** al posto del nucleo esponenziale di M5:
  ε = E·f(T(t − ℓ))·T(t − ℓ)/T(t). Sarebbe rilevante solo se T non fosse già il campo emerso. Il risultato «salita più
  ripida del declino» (Fig. 4, 7) nasce dal ritardo e dalla finestra di forzamento, non da un'efficienza dipendente da Ṫ.

## 8. Che cosa non dicono o lasciano ambiguo

- Nessuna corrispondenza fra unità del modello e anni.
- L'asimmetria salita/declino non è quantificata (nessun rapporto dei tempi).
- La funzione f non dipende da Ḃ: il ritardo è l'unica memoria.

## 9. Verifica di ciò che i nostri documenti di oggi dicono di questo lavoro

File A = `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md`; file B = `docs/EQ8_BL_LITERATURE_AND_NEXT_TEST.md`.
- A:164–165 «I modelli con ritardo del 2006–2014 (Wilmot-Smith et al., Jouve et al. 2010, Hazra et al. 2014) … sono già
  in [EQ8_BL_LITERATURE]». **SBAGLIATA** per Wilmot-Smith et al.: il lavoro **non compare** in B (B:18 cita solo Jouve
  et al. 2010 e Hubbard & Brandenburg 2009). Testo proposto: «Jouve et al. 2010 e Hubbard & Brandenburg 2009 sono già in
  EQ8_BL_LITERATURE. Wilmot-Smith et al. 2006 (ApJ 652, 696) e Hazra et al. 2014 (ApJ 789, 5) sono letti nelle schede del
  14/12: ritardo netto nella sorgente, termine dispari al primo ordine.»
- A:166 «un ritardo puro dà al primo ordine un termine dispari in Ṫ». **CORRETTA** anche per questo modello (eq. 3).
