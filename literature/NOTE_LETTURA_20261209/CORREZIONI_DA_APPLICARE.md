# Correzioni delle nostre citazioni trovate dalla lettura del 9/12 (da applicare in blocco; stato: [ ] da fare, [x] fatto)

## Lettore C (Jiao 2021, Jiang 2020, Karak & Miesch 2017, Yeates et al. arXiv 2024)
- [ ] README.md:317–318 — SBAGLIATA: Jiao misura solo il coefficiente di tilt, non dipolo né separazione.
- [ ] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:408 — Karak & Miesch non «richiedono» 1–2°, dicono che bastano; a 15° lo scarto è ≤ ~1°; ~12–13% relativo ≈ 3° di γ₀, non 4–8°.
- [ ] docs/T5_FEASIBILITY_NOTE_DRAFT.md:93–96 — conversione 16–32% imprecisa: nel modello ≤ ~12–13% (e ≈ −0,05).
- [ ] docs/PROTOCOL_P2F_VALIDATED_TEST.md:94–96 — stessa riserva sul 16–32% (protocollo: annotare, non riscrivere se congelato).
- [ ] docs/RISULTATI_E_CONSIDERAZIONI.md:47–48 — «quelli che i modelli di dinamo usano (Jiang 2020…)» → «1–2° (≈10–13 % del tilt di Joy), che nel modello di Karak & Miesch 2017 bastano a limitare la crescita».
- [ ] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:115 — dal ciclo 21 al 24 +35 % (0,36 → 0,49), non +25 %.
- [ ] stesso file:45 — Jiao attribuisce MW −0,79 (p 0,10) e KK −0,93 (p 0,02) a «Dasi-Espuig 2010 (as well as their corrigendum)», non «dopo la correzione».
- [ ] stesso file:163 — incertezze ∝ Φ^−1/2, quindi pesi ∝ Φ.
- [ ] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:145 (e 1387, 1527, 1569, 1596, 1606, 1634) — «Yeates & Bertello 2025» → «Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024)».
- [ ] docs/PROTOCOL_HMI_FOLLOWUPS_DRAFT.md:36 — −2,4° → −2,3° (come nel protocollo congelato).
- [ ] riserva: docs/PROTOCOL_P1_ACTIVITY_DRAFT.md:23 — in Jiang il latitude quenching nasce da emersione e trasporto.
- Nota: Dasi-Espuig usa ⟨α⟩/⟨λ⟩ per ciclo, non pendenze per ciclo («corretta con riserva»).

## Lettore A (Jha 2020, AutoTAB 2024, Sreedevi 2024/2025/2025b, Qin 2025, Will 2024)
Verificate corrette: Jha 2020 calo ≥ ~15° sopra ~2 kG (p. 4); B0 2,9 ± 0,1 kG, n 5,8 ± 0,8, χ²rid 30,9 (forma f ∝ 1/[1+(B/B0)^n], MDI/HMI non specificato); AutoTAB calo sopra 2,5 kG (dichiarato «very preliminary», ⟨γ/sinθ⟩ in bin di 500 G, poggia su due punti); Qin nessuna dipendenza da Bmax (1–3 kG; Bmax su sinottiche); Sreedevi 2024 +3,19 ± 0,75 = pendenza di ⟨γ⟩/⟨sin λ⟩ per 10²² Mx (Fig. 6a), ≈ 0,9° di tilt a 16°.
- [ ] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:259 — SBAGLIATA: la saturazione di Bmax non è in Jha 2020 (è in Sreedevi 2024).
- [ ] stesso file:252 e :438 — «conteggi ripetuti» non dichiarato da Jha 2020 (lo dice Jha 2024); aggiungere «entro 0,9 R⊙, lisciatura FWHM 3 px».
- [ ] stesso file:258 — ora verificabile: Fig. 4b MDI decrescente (≈38,5° → 26,7°), HMI non monotono.
- [ ] stesso file:12 — Qin non è una rassegna: «nell'introduzione di Qin et al.».
- [ ] stesso file:469 — Will (2023) e Sreedevi (2023) → Will et al. 2024 e Sreedevi et al. 2024.
- [ ] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:32, 41–42 — Jha 2020 non usa AutoTAB; separare da Jha 2024; «Kodaikanal con l'area» fonte da verificare; periodo AutoTAB non 1996–2018.
- [ ] docs/PROTOCOL_HMI_FOLLOWUPS.md:86 (congelato: solo errata) e _DRAFT:82 — mescola Jha 2020 e AutoTAB.
- [ ] docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:19 — scrivere «f ∝ 1/[1+(B/2,9 kG)^5,8], χ² ridotto 30,9».
- [ ] docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:14 e docs/RISULTATI_E_CONSIDERAZIONI.md:74 — «+3,19 ± 0,75° di ⟨γ⟩/⟨sin λ⟩ per 10²² Mx (≈ 0,9° di tilt a 16°)». Controllato (Claude, 9/12): A4 usa la stessa definizione (scripts/bq_d_a4.py righe 16–18: γ0 = ⟨γ⟩/⟨sin|lat|⟩ in bin di 10²² Mx fino a 7·10²², fit pesato), quindi +0,76 ± 0,97 è nella stessa unità.
- [ ] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:131 — «σα cala con area e flusso (validati: −1,62 log A + 19,49; −4,38 log F + 114,05; r fra −0,66 e −0,83 col flusso)».
- [ ] docs/PROTOCOL_BQ_D_R5_CONTAMINATION_PHASE_DRAFT.md:10–11 — «basta a creare una dipendenza positiva» è nostra deduzione, non di Sreedevi 2025; aggiungere Fig. 3c.
- [ ] docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:27–28 — il 27 % è delle 3080 BMR retro-tracciate; aggiungere γ0 con errori.
- [ ] docs/RISULTATI_E_CONSIDERAZIONI.md:141 — Will confronta i cicli 23, 24, 25; «24 contro 25» solo per HMI.
- Riviste da bibliografie (da confermare): Sreedevi 2024 ApJ 966, 112; Qin 2025 ApJ 986, 114; Will 2024 ApJ 976, 20.

## Lettore B (Gottschling 2022, Yeates 2020, Luo 2026, Wang v1/v2)
**Punto sostanziale:** η = 466,8 km²/s e D_u = 0,025 km/s sono in Yeates 2020 §3.1 ma sono i valori di Whitbread et al. 2018
tarati sui cicli 21–23; Yeates li cita e **non li adotta** (con gli ingressi del ciclo 24 danno un campo polare troppo forte);
adotta p = 2,33 con **η = 350 e D_u = 0,041**. Il nostro REFERENCE (466,8 / 0,025 / 2,33) mescola le due cose; il punto
(350, 0,041) è nella nostra griglia 2 × 2 di sensibilità. Da decidere con Codex e Gianluca prima del congelamento di B1.
- [ ] attribuzione «Yeates 2020» di η e D_u: python/sharpbl/sft_core.py:35 (commento; il file entra nell'impronta di B1),
  docs/PROTOCOL_BT_HMI.md:44 e REV2_DRAFT:31 (congelato: errata), docs/PROTOCOL_POLAR_MULTI_ORIGIN_DRAFT.md:35–36,
  docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md:112, WANG_METODO.md:14, README.md:338,
  docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT.md:141 (+ _DRAFT), docs/HANDOFF.md:228.
- [ ] docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md:58–60 — Gottschling: prima del 90 % il flusso non è ancora emerso; dopo,
  lo SFT riproduce il flusso in 5° per 5 giorni; anno 2022; nessun confronto con la persistenza. Definizione: t₉₀% = 90 % del
  massimo del flusso non segnato in un disco di 5°, medie di 12 ore, massimo entro circa ±7 giorni dall'emersione.
- [ ] docs/SINTESI_RISULTATI_20261209.md:64–67 — Yeates 2020 mostra già la dispersione per regione (53 su 1090 di segno
  opposto); nostra aggiunta: quantili per classe di flusso e tipo a tre anni.
- [ ] docs/LITERATURE_BL_SOURCE_TO_POLAR_FIELD_20261125.md:27 (24 % = variazione netta del dipolo assiale 2010–2020, +3,11
  contro +2,51 G) e 83–84 (solo Yeates 2020).
- [ ] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:83 — 6,41 exp[−λ₀²/9,56²] senza fattore 2; :62 titolo con «Simulations».
- [ ] Wang Eq. 2: stampata erf(3 cos θ) → picco 31°, gradiente 0,76; testo (29°, ~0,9) e Fig. 1 ↔ erf(3,5 cos θ); v1 e v2
  uguali. Periodo di taratura non dichiarato (dedotto). v1 = v2 nei numeri. Aggiornare WANG_METODO.md e la bozza polare.
- [ ] docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:8, 10–14, 19–21, 57–58 (vedi scheda 2512.17359.md).
- [ ] reviews/NOTE_CODEX/SFT_FASE_COPPIE_RISPOSTA_CODEX.txt:5 — scrivere le differenze dalla definizione di Gottschling.
- Corrette: B2 «previsione genuina dalla v1», +24 % e +54–96 %, tabella 1, numeri di Luo 2026 (54,1–96,1 % HMI con bipoli
  simmetrici, 1,6 % con mappe realistiche).
