# Errata delle citazioni bibliografiche (10 dicembre 2026)

Questo file raccoglie le correzioni delle citazioni bibliografiche per i file che non si possono modificare perché
congelati (protocolli definitivi), sotto impronta SHA-256 in una ricevuta di congelamento, in attesa di congelamento o
file di codice. Le correzioni sono state trovate dalla lettura integrale dei lavori del 9–10 dicembre 2026 (schede in
`literature/NOTE_LETTURA_20261209/`, elenco in `CORREZIONI_DA_APPLICARE.md`). I file citati restano identici; il testo
corretto qui sotto vale come errata.

## docs/PROTOCOL_P2F_VALIDATED_TEST.md (protocollo definitivo)

- **Riga:** 95–96.
- **Testo attuale:** «−0,2·γ0 per ΔÂ = 1 vale circa −1,2° a quella latitudine (16–32 % sarebbe 1–2°). Il «bastano 1–2°»
  citato da Jiang (2020) da Karak & Miesch (2017) è una proprietà di quel modello di dinamo, non una soglia universale
  né una variazione per unità di Â.»
- **Testo corretto:** «−0,2·γ0 per ΔÂ = 1 vale circa −1,2° a quella latitudine. Il «bastano 1–2°» citato da Jiang (2020)
  da Karak & Miesch (2017) è una proprietà di quel modello di dinamo (Run B9, regime diffusivo), dove 1–2° si
  raggiungono fra circa 20° e 30° di latitudine e la riduzione relativa è ≤ ~12–13 % del tilt di Joy (non 16–32 %); non è
  una soglia universale né una variazione per unità di Â.»
- **Fonte:** scheda `1706.08933.md` (Karak & Miesch 2017), §9; Fig. 10 del lavoro.
- **Motivo:** la corrispondenza «16–32 %» applica a 15° di latitudine uno scarto che nel modello si raggiunge a 20–30°;
  la riduzione relativa del modello è al massimo ~12–13 %.

## docs/PROTOCOL_BQ_D_R5_CONTAMINATION_PHASE_DRAFT.md (sotto impronta in reviews/BQ_D_R5_FREEZE_20261202/RECEIPT.json)

- **Riga:** 10–11.
- **Testo attuale:** «(Sreedevi et al. 2025, arXiv:2509.17157, §4.1): frammenti e regioni in decadimento hanno flusso
  basso e γ0 vicino a zero; la loro presenza basta a creare una dipendenza positiva della pendenza dal flusso.»
- **Testo corretto:** «(Sreedevi et al. 2025, arXiv:2509.17157, §4.1): secondo gli autori frammenti e regioni in
  decadimento hanno flusso più basso a T0 e nella fase matura (ma partono più alti nella finestra T_e–T0, Fig. 3c) e
  nessuna legge di Joy (γ0 da −31 ± 22° a −0,6 ± 19°). **Deduzione nostra**, non degli autori: la loro presenza a basso
  flusso potrebbe creare da sola una dipendenza positiva della pendenza dal flusso.»
- **Fonte:** scheda `2509.17157.md` (Sreedevi et al. 2025), §5, §7 e §9; Sez. 4.1–4.2, p. 5, Fig. 3c e Fig. 4.
- **Motivo:** il lavoro non analizza la dipendenza del tilt dal flusso; la dipendenza positiva è una nostra deduzione.
  La Fig. 3c contraddice in parte il «flusso più basso».

## docs/PROTOCOL_HMI_FOLLOWUPS.md (protocollo definitivo, sotto impronta in docs/PROTOCOL_HMI_FOLLOWUPS_FREEZE.json)

- **Riga:** 85–86.
- **Testo attuale:** «Jha et al. (MDI/HMI, AutoTAB) trovano una pendenza di Joy che cresce con il campo massimo e poi
  decresce sopra circa 2–2,5 kG.»
- **Testo corretto:** «Jha et al. 2020 (MDI/HMI) trovano una pendenza di Joy che cresce con il campo massimo e poi
  decresce sopra circa 2 kG; Jha et al. 2024 (AutoTAB) un calo sopra circa 2,5 kG, molto preliminare.»
- **Fonte:** schede `1912.13223.md` (Jha et al. 2020, Fig. 4a, p. 4) e `2401.04255.md` (Jha et al. 2024, «very
  preliminary»), §9.
- **Motivo:** Jha 2020 non usa AutoTAB (rivelazioni per magnetogramma, HMI 2010–2018); AutoTAB è il lavoro del 2024, con
  calo sopra ~2,5 kG. I due lavori vanno citati separatamente. La stessa correzione è stata applicata alla bozza
  `docs/PROTOCOL_HMI_FOLLOWUPS_DRAFT.md` (righe 82–83).

## Attribuzione dei parametri di trasporto di riferimento (η = 466,8 km²/s, D_u = 0,025 km/s, p = 2,33)

Correzione comune: i valori η = 466,8 km²/s e D_u = 0,025 km/s stanno in Yeates 2020 §3.1 (p. 11), ma sono quelli di
Whitbread, Yeates & Muñoz-Jaramillo 2018 tarati sui cicli 21–23; Yeates 2020 li cita e **non li adotta** (con gli ingressi
del ciclo 24 danno un campo polare troppo forte) e usa η = 350 km²/s, D_u = 0,041 km/s, con p = 2,33. Fonte: scheda
`2008.03203.md` (Yeates 2020), §9; Yeates 2020 §3.1, p. 11. Motivo: attribuzione imprecisa della provenienza dei valori.
Resta aperta, da decidere con Codex e Gianluca prima del congelamento di B1, la scelta della coppia principale.

### python/sharpbl/sft_core.py (codice; entra nell'impronta di B1 e di più ricevute)

- **Riga:** 35 (commento).
- **Testo attuale:** `# Yeates 2020 §3.1, pre-HMI cycles 21-23`
- **Testo corretto:** `# Whitbread et al. 2018 (cycles 21-23), as quoted in Yeates 2020 §3.1, which did NOT adopt eta
  and Du (too strong a polar field with cycle-24 input) and used eta=350, Du=0.041; p=2.33 adopted`

### docs/PROTOCOL_BT_HMI.md (protocollo definitivo, sotto impronta in docs/PROTOCOL_BT_HMI_FREEZE.json)

- **Riga:** 44.
- **Testo attuale:** «(η = 466,8 km²/s, D_u = 0,025 km/s; Yeates 2020)»
- **Testo corretto:** «(η = 466,8 km²/s, D_u = 0,025 km/s: valori dei cicli 21–23 di Whitbread et al. 2018 riportati in
  Yeates 2020 §3.1)». La stessa correzione è stata applicata a `docs/PROTOCOL_BT_HMI_REV2_DRAFT.md:31`.

### docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md (in attesa di congelamento)

- **Riga:** 112.
- **Testo attuale:** «parametri di riferimento `REFERENCE` (η 466,8 km²/s, Yeates 2020)»
- **Testo corretto:** «parametri di riferimento `REFERENCE` (η 466,8 km²/s, D_u 0,025 km/s: valori dei cicli 21–23 di
  Whitbread et al. 2018 riportati in Yeates 2020 §3.1, che non li adotta e usa η 350, D_u 0,041)»

### docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT.md e docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_DRAFT.md (sotto impronta in docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_FREEZE.json)

- **Riga:** 141 in entrambi.
- **Testo attuale:** «**Riferimento (Yeates 2020, §3.1, eq. 12–13, insieme pre-HMI dei cicli 21–23):** η = 466,8 km²/s;»
- **Testo corretto:** «**Riferimento (Yeates 2020, §3.1, eq. 12–13, insieme pre-HMI dei cicli 21–23: valori di
  Whitbread et al. 2018 riportati da Yeates 2020, che non li adotta perché con il ciclo 24 danno un campo polare troppo
  forte):** η = 466,8 km²/s;»

## docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md (sotto impronta in docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json)

- **Riga:** 58–60.
- **Testo attuale:** «Nei primi giorni le variazioni osservate possono essere dominate da processi che l'SFT non contiene
  (Gottschling et al. 2021, arXiv:2111.01896, A&A 2022).»
- **Testo corretto:** «Finché non è emerso il 90 % del flusso massimo (t₉₀% = istante in cui il flusso non segnato in un
  disco di 5°, in medie di 12 ore, raggiunge il 90 % del suo massimo entro circa ±7 giorni dall'emersione), uno SFT
  avviato dalla mappa non può seguire il flusso osservato, che deve ancora emergere; dopo, lo SFT riproduce il flusso non
  segnato entro 5° per 5 giorni su 17 regioni deboli (Gottschling et al. 2022, arXiv:2111.01896, Sez. 4.3 e Fig. 6).
  Non confrontano lo SFT con la persistenza.»
- **Fonte:** scheda `2111.01896.md` (Gottschling et al. 2022), §9; Sez. 4.3 e Fig. 6.
- **Motivo:** la frase attuale riporta la premessa dell'articolo, non il risultato (dopo t₉₀% lo SFT funziona; prima il
  disaccordo è dovuto al flusso non ancora emerso); l'anno 2021 è incoerente con le altre citazioni (A&A 2022).

## reviews/NOTE_CODEX/SFT_FASE_COPPIE_RISPOSTA_CODEX.txt (note per Codex: non modificabili)

- **Riga:** 5.
- **Testo attuale:** «(USFLUX orario SHARP, proxy della definizione di Gottschling et al. 2022)»
- **Testo corretto:** «(USFLUX orario SHARP, proxy della definizione di Gottschling et al. 2022, che usano il flusso non
  segnato in un disco di 5°, medie di 12 ore di magnetogrammi in linea di vista corretti per μ, massimo entro circa
  ±7 giorni dall'emersione, e avviano le simulazioni a t₉₀% + 0,5 giorni)»
- **Fonte:** scheda `2111.01896.md` (Gottschling et al. 2022), §9.
- **Motivo:** il proxy è dichiarato, ma le differenze dalla definizione originale vanno scritte.
