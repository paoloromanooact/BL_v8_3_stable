# Correzioni delle nostre citazioni trovate dalla lettura del 9/12 (da applicare in blocco; stato: [ ] da fare, [x] fatto)

## Lettore C (Jiao 2021, Jiang 2020, Karak & Miesch 2017, Yeates et al. arXiv 2024)
- [x] README.md:317–318 — SBAGLIATA: Jiao misura solo il coefficiente di tilt, non dipolo né separazione.
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:408 — Karak & Miesch non «richiedono» 1–2°, dicono che bastano; a 15° lo scarto è ≤ ~1°; ~12–13% relativo ≈ 3° di γ₀, non 4–8°.
- [x] docs/T5_FEASIBILITY_NOTE_DRAFT.md:93–96 — conversione 16–32% imprecisa: nel modello ≤ ~12–13% (e ≈ −0,05).
- [e] docs/PROTOCOL_P2F_VALIDATED_TEST.md:94–96 — stessa riserva sul 16–32% (protocollo: annotare, non riscrivere se congelato).
- [x] docs/RISULTATI_E_CONSIDERAZIONI.md:47–48 — «quelli che i modelli di dinamo usano (Jiang 2020…)» → «1–2° (≈10–13 % del tilt di Joy), che nel modello di Karak & Miesch 2017 bastano a limitare la crescita».
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:115 — dal ciclo 21 al 24 +35 % (0,36 → 0,49), non +25 %.
- [x] stesso file:45 — Jiao attribuisce MW −0,79 (p 0,10) e KK −0,93 (p 0,02) a «Dasi-Espuig 2010 (as well as their corrigendum)», non «dopo la correzione».
- [x] stesso file:163 — incertezze ∝ Φ^−1/2, quindi pesi ∝ Φ.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:145 (e 1387, 1527, 1569, 1596, 1606, 1634) — «Yeates & Bertello 2025» → «Yeates, Bertello, Pevtsov & Pevtsov (arXiv 2024)».
- [x] docs/PROTOCOL_HMI_FOLLOWUPS_DRAFT.md:36 — −2,4° → −2,3° (come nel protocollo congelato).
- [x] riserva: docs/PROTOCOL_P1_ACTIVITY_DRAFT.md:23 — in Jiang il latitude quenching nasce da emersione e trasporto.
- Nota: Dasi-Espuig usa ⟨α⟩/⟨λ⟩ per ciclo, non pendenze per ciclo («corretta con riserva»).

## Lettore A (Jha 2020, AutoTAB 2024, Sreedevi 2024/2025/2025b, Qin 2025, Will 2024)
Verificate corrette: Jha 2020 calo ≥ ~15° sopra ~2 kG (p. 4); B0 2,9 ± 0,1 kG, n 5,8 ± 0,8, χ²rid 30,9 (forma f ∝ 1/[1+(B/B0)^n], MDI/HMI non specificato); AutoTAB calo sopra 2,5 kG (dichiarato «very preliminary», ⟨γ/sinθ⟩ in bin di 500 G, poggia su due punti); Qin nessuna dipendenza da Bmax (1–3 kG; Bmax su sinottiche); Sreedevi 2024 +3,19 ± 0,75 = pendenza di ⟨γ⟩/⟨sin λ⟩ per 10²² Mx (Fig. 6a), ≈ 0,9° di tilt a 16°.
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:259 — SBAGLIATA: la saturazione di Bmax non è in Jha 2020 (è in Sreedevi 2024).
- [x] stesso file:252 e :438 — «conteggi ripetuti» non dichiarato da Jha 2020 (lo dice Jha 2024); aggiungere «entro 0,9 R⊙, lisciatura FWHM 3 px».
- [x] stesso file:258 — ora verificabile: Fig. 4b MDI decrescente (≈38,5° → 26,7°), HMI non monotono.
- [x] stesso file:12 — Qin non è una rassegna: «nell'introduzione di Qin et al.».
- [x] stesso file:469 — Will (2023) e Sreedevi (2023) → Will et al. 2024 e Sreedevi et al. 2024.
- [x] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:32, 41–42 — Jha 2020 non usa AutoTAB; separare da Jha 2024; «Kodaikanal con l'area» fonte da verificare; periodo AutoTAB non 1996–2018.
- [e] docs/PROTOCOL_HMI_FOLLOWUPS.md:86 (congelato: solo errata) e _DRAFT:82 — mescola Jha 2020 e AutoTAB. — congelato in errata; _DRAFT:82–83 corretto [x]
- [x] docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:19 — scrivere «f ∝ 1/[1+(B/2,9 kG)^5,8], χ² ridotto 30,9».
- [x] docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:14 e docs/RISULTATI_E_CONSIDERAZIONI.md:74 — «+3,19 ± 0,75° di ⟨γ⟩/⟨sin λ⟩ per 10²² Mx (≈ 0,9° di tilt a 16°)». Controllato (Claude, 9/12): A4 usa la stessa definizione (scripts/bq_d_a4.py righe 16–18: γ0 = ⟨γ⟩/⟨sin|lat|⟩ in bin di 10²² Mx fino a 7·10²², fit pesato), quindi +0,76 ± 0,97 è nella stessa unità.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:131 — «σα cala con area e flusso (validati: −1,62 log A + 19,49; −4,38 log F + 114,05; r fra −0,66 e −0,83 col flusso)».
- [e] docs/PROTOCOL_BQ_D_R5_CONTAMINATION_PHASE_DRAFT.md:10–11 — «basta a creare una dipendenza positiva» è nostra deduzione, non di Sreedevi 2025; aggiungere Fig. 3c.
- [x] docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:27–28 — il 27 % è delle 3080 BMR retro-tracciate; aggiungere γ0 con errori.
- [x] docs/RISULTATI_E_CONSIDERAZIONI.md:141 — Will confronta i cicli 23, 24, 25; «24 contro 25» solo per HMI.
- Riviste da bibliografie (da confermare): Sreedevi 2024 ApJ 966, 112; Qin 2025 ApJ 986, 114; Will 2024 ApJ 976, 20.

## Lettore B (Gottschling 2022, Yeates 2020, Luo 2026, Wang v1/v2)
**Punto sostanziale:** η = 466,8 km²/s e D_u = 0,025 km/s sono in Yeates 2020 §3.1 ma sono i valori di Whitbread et al. 2018
tarati sui cicli 21–23; Yeates li cita e **non li adotta** (con gli ingressi del ciclo 24 danno un campo polare troppo forte);
adotta p = 2,33 con **η = 350 e D_u = 0,041**. Il nostro REFERENCE (466,8 / 0,025 / 2,33) mescola le due cose; il punto
(350, 0,041) è nella nostra griglia 2 × 2 di sensibilità. Da decidere con Codex e Gianluca prima del congelamento di B1.
- [x] attribuzione «Yeates 2020» di η e D_u: python/sharpbl/sft_core.py:35 (commento; il file entra nell'impronta di B1), — README, HANDOFF, BT_HMI_REV2_DRAFT corretti; POLAR_MULTI_ORIGIN_DRAFT e WANG_METODO già corretti; sft_core.py, PROTOCOL_BT_HMI.md, B1_DRAFT, SFT_MAP_BIPOLE_PILOT(+_DRAFT) in errata [e]
  docs/PROTOCOL_BT_HMI.md:44 e REV2_DRAFT:31 (congelato: errata), docs/PROTOCOL_POLAR_MULTI_ORIGIN_DRAFT.md:35–36,
  docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md:112, WANG_METODO.md:14, README.md:338,
  docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT.md:141 (+ _DRAFT), docs/HANDOFF.md:228.
- [e] docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md:58–60 — Gottschling: prima del 90 % il flusso non è ancora emerso; dopo,
  lo SFT riproduce il flusso in 5° per 5 giorni; anno 2022; nessun confronto con la persistenza. Definizione: t₉₀% = 90 % del
  massimo del flusso non segnato in un disco di 5°, medie di 12 ore, massimo entro circa ±7 giorni dall'emersione.
- [x] docs/SINTESI_RISULTATI_20261209.md:64–67 — Yeates 2020 mostra già la dispersione per regione (53 su 1090 di segno
  opposto); nostra aggiunta: quantili per classe di flusso e tipo a tre anni.
- [x] docs/LITERATURE_BL_SOURCE_TO_POLAR_FIELD_20261125.md:27 (24 % = variazione netta del dipolo assiale 2010–2020, +3,11
  contro +2,51 G) e 83–84 (solo Yeates 2020).
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:83 — 6,41 exp[−λ₀²/9,56²] senza fattore 2; :62 titolo con «Simulations».
- [x] Wang Eq. 2: stampata erf(3 cos θ) → picco 31°, gradiente 0,76; testo (29°, ~0,9) e Fig. 1 ↔ erf(3,5 cos θ); v1 e v2 — Eq. 2 e periodo già presenti in WANG_METODO e bozza polare; aggiunti v1 = v2 (WANG_METODO:3) e periodo non dichiarato (bozza polare:19)
  uguali. Periodo di taratura non dichiarato (dedotto). v1 = v2 nei numeri. Aggiornare WANG_METODO.md e la bozza polare.
- [x] docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:8, 10–14, 19–21, 57–58 (vedi scheda 2512.17359.md).
- [e] reviews/NOTE_CODEX/SFT_FASE_COPPIE_RISPOSTA_CODEX.txt:5 — scrivere le differenze dalla definizione di Gottschling.
- Corrette: B2 «previsione genuina dalla v1», +24 % e +54–96 %, tabella 1, numeri di Luo 2026 (54,1–96,1 % HMI con bipoli
  simmetrici, 1,6 % con mappe realistiche).

## Lettore D (ARISE I e II, simulazione 2010–2024, spettri di potenza, Solar Orbiter, DSARD)
Nota per il protocollo polare: Beihang usa λR = 7° per HMI (ottimizzato in campione sul dipolo degli stessi cicli); la
simulazione 2010–2024 usa u0 = 13 m/s e η = 340 km²/s «after trials», senza dire su quali dati; Flow 2 di Solar Orbiter è
tarato su HMI 2020–2026 (verifica indipendente solo su due istantanee SO/PHI).
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:109 — SBAGLIATA: ARISE II non è ApJS → «ApJ 971, 110 (2024), doi 10.3847/1538-4357/ad5b5f».
- [x] stesso file:104 — «(§4.3, Tab. 2); il totale del database (§5) è 2849 regioni».
- [x] stesso file:105 — limiti: regioni non al massimo di emersione; ripetute fra rotazioni; numero dipendente dal raggruppamento.
- [x] stesso file:1523 — «r = 0,98, intervallo non specificato (legato al 2014–2015), nessun RMSE».
- [x] stesso file:1585 — «cDf = +1,63 G su scala MDI contro +2,54 G osservati sulle sinottiche HMI CR 2097–2225; non è detto se riscalato; intervalli diversi».
- [x] stesso file:1606 — l'inferenza «LQ > TQ» è di Luo et al. 2025 (§4, citando Talafha 2022), non di ARISE.
- [x] stesso file:372 e :1550 — «deviazione standard usata nel χ²»: plausibile ma non dichiarato.
- [x] stesso file:380 — Flow 2 «tarato su HMI 2020–2026; verificato indipendentemente solo su due istantanee SO/PHI».
- [x] docs/LITERATURE_SYNTHESIS_20261202.md:45–46 e docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:24 — il fattore 1,36 vale per il catalogo ARISE (I e II), non per la simulazione 2010–2024.
- [x] docs/LITERATURE_BL_SOURCE_TO_POLAR_FIELD_20261125.md:48–50 — «parametri calibrati perché numero e area coincidano; flusso HMI × 1,36, area senza fattore».
- [x] dubbio di docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:49 risolto: ARISE I applica 1,36 (§3, p. 7) — da annotare.

## Lettore F (Jiang 2014, Upton & Hathaway 2014 e 2018, Cameron & Schüssler 2015, Jiang 2015, Ugarte-Urra 2015)
Nota per il protocollo polare: Upton & Hathaway 2014 giudicano la previsione «fino a tre anni» solo a vista; Jiang 2014/2015
usano parametri dalla letteratura (η 250) senza taratura; nessuno misura l'errore su più origini.
Tutte IMPRECISE (nessuna sbagliata), in docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:
- [x] :773 — «4,3–6,8° nei bin con N ≥ 84 (2,62° nell'ultimo bin KOD, N = 30)».
- [x] :1175 — «Jiang, Cameron & Schüssler 2014, Fig. 6 destra (ripresa in 1408.3186, Fig. 9)».
- [x] :1598 — «0,78 G al minimo del ciclo 17 (28–30 %); 0,81 e 0,76 G nei cicli 14 e 19 (40 % e 34 %)».
- [x] :200 e :1588 — «con i tilt reali il cambiamento del dipolo dal 1996 è ~40 % più piccolo che con Joy; la differenza nasce entro ±10°».
- [x] :1006 — mappe a 15 min, assimilazione MDI ogni 96 min e HMI ogni ora; frase del PDF «coincides almost precisely» (Fig. 6), giudizio visivo.
- [x] :1551 — «~1 settimana all'equatore, fino a diversi mesi ai poli».
- [x] :1143 — «110» viene da Petrovay 2020; nell'originale «95–97 % del ciclo 24».
- [x] :1211 — r = 0,92 è nell'etichetta della Fig. 6 sinistra.
- [x] :915 — «Science 347, 1333–1335» non è nel PDF: «(da fonte esterna)».
- Corretta: :1193 ApJ 815, 90.

## Lettore E (Nagy 2017, Whitbread 2018, Jiang 2019, Wang Z.-F. 2021, Petrovay 2020, Nagy 2020)
SBAGLIATE:
- [x] docs/LITERATURE_BL_SOURCE_TO_POLAR_FIELD_20261125.md:35 — autori: Petrovay, Nagy & Yeates (I) e Nagy, Petrovay, Lemerle & Charbonneau (II).
- [x] stesso file:30–32 — Wang Z.-F. 2021 non usa SHARP e non trova sovrastima sistematica: solo le regioni bipolari asimmetriche; complesse sbagliate a caso; errore fino al 56 % per regione.
- [x] stesso file:83–84 — il 24 % è solo di Yeates 2020.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:561 e :809 — exp(−λ²/252) (rapporto finale/iniziale, λ_R ≈ 11,2°), non exp(−λ²/25²); a :809 «Petrovay, Nagy & Yeates 2020».
- [x] stesso file:1607 — ±30 % è la soglia di successo di Nagy 2020; dispersione dell'errore relativo su ΔD 0,212 (tilt e separazione medi) e 0,101 (reali).
IMPRECISE:
- [x] stesso file:1592 — prime 5 in dettaglio, flusso e latitudine per le altre; ±30 % nell'88 % dei cicli contro il 74 %.
- [x] docs/PROTOCOL_POLAR_MULTI_ORIGIN_DRAFT.md:37 — Whitbread 2018: v₀ = 9,2 m/s di picco con τ = 10,1 anni; D_u 0,025 km/s è la riscrittura di Yeates 2020.
- [x] docs/LITERATURE_BL_SOURCE_TO_POLAR_FIELD_20261125.md:40 — «dalla sola latitudine e da τ, a parametri SFT fissati»; :44 Nagy 2017: basta una sola regione, risultato di modello.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:637 (a 20° l'effetto è ~50 %), :743 e :818 (segno di AR 12673 rispetto al D iniziale della mappa; nessun bipolo simulato), :1413 (sovrastima solo per le asimmetriche), :622 (formula rms).
- Incoerenza interna Petrovay 2020: A = 3,75 contro Fig. 2 (≈3,55) e Fig. 4.

## Lettore K (Nogueira 2026, Chatterjee & Hazra 2026, Alhosani 2026, Pan 2026, Nalavadi & Sudhakar 2026)
Corretta: Nogueira «circa 1σ secondo gli autori» (p. 6, Fig. 7). Nota: Eq. 8/A.5 stampano +3,75 ma la Fig. 8 mostra un calo (refuso).
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:233 — «σ_J = 25,57 − 3,75 log(Φ/10²¹ Mx); stampato +3,75 nelle Eq. 8 e A.5, Fig. 8 mostra un calo».
- [x] docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:37 («volume non presente nel PDF»), :51 («~5 % citando Muñoz-Jaramillo 2021», non 4,7 %), :67–68 (R(Δt) e confronto con la persistenza: proposta nostra, ispirata ai confronti visivi di Chatterjee & Hazra).
- [x] docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:13 — «Hale e Joy insieme 67,5 %, conformi a Joy 69,8 %; 2616 regioni rilevate, 156 unipolari escluse, ~2415 nei test».
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:155 — Alhosani: griglia con τ = 8 e ∞; 8–10 anni è la preferenza degli autori; testo e tabella discordano; :30, :154, :1635 → «letto integralmente il 10/12».
- [x] stesso file:1563 — Nalavadi: campioni vicini nel tempo (36 min); rumore dei pixel assunto non correlato. Nota a :1473 e :1499: dato di Upton et al. 2024 incoerente (10²² Mx contro 25–30 %), controllare sulla fonte. — nota su :1473/:1499 (Upton et al. 2024) da controllare sulla fonte: non modificata
- Chatterjee & Hazra 2026: τ dipende dal modo l; 2 anni con mappe intere, 7 con sole regioni; confronti solo visivi.

## Lettore J (Weber 2012, Talafha 2022 e 2025, Gao & Xu 2024, Iijima 2019, Petrovay Living Review)
Tutte IMPRECISE (nessuna sbagliata):
- [x] docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:39 — «+3,5 e +5,2 per decade a 100 kG» è nostra conversione della Tab. 1 (0,10/0,16/0,25); a 40 kG la pendenza cala; non monotono. :40 «fra i due regimi»: nessun esponente teorico confrontabile.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:882 — TQ riduce sempre il dipolo; LQ solo per λ_R piccoli, per λ_R grandi debole feedback positivo (Talafha 2022 §2.4); la soglia «λ_R < 10°» non è scritta (rapporto ≈ 1 a 10–11° in Fig. 4).
- [x] stesso file:822 — i T_n per ciclo di Iijima sono parametri liberi di fit, non tilt quenching.
- [x] stesso file:809 — λ_R = 13,6° è di Petrovay, Nagy & Yeates 2020 (Paper I), non della rassegna.
- [x] stesso file:1115 — Wang, Robbrecht & Sheeley 2009 (ApJ 707, 1372).
- [x] stesso file:1118 — aggiungere la riserva «beside internal empirical precursor methods based on the Waldmeier rule»; la seconda frase è della prima edizione.
- [x] stesso file:1153 — EnKF solo per Kitiashvili & Kosovichev 2008.
- [x] stesso file:1144 — incongruenza Labonville (2025,3 nel testo, 2027,2 nella Tab. 2); :30, :826, :1654 → Petrovay letto per intero.
- [x] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:168 — «tilt e dispersione nella fase di declino contro il ciclo successivo (Gao & Xu 2024)».
- [?] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:512 duplica la :505. — nessuna riga duplicata nel file attuale: 2410.21715 compare una sola volta (riga 512), nessun URL ripetuto nell'elenco
- Talafha 2025: incoerenze interne, poco peso. Weber 2012: con la convezione il tilt non dipende dal flusso (Tab. 2).

## Lettore I (Li & Ulrich 2012, Tlatov 2013, McClintock & Norton 2013, Illarionov 2015, Baranyi 2015, Wang Y.-M. 2014)
SBAGLIATA:
- [x] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:37–38 — McClintock & Norton 2013 RIPRODUCONO il quenching a sud (r = −0,83) e sul Sole intero (r = −0,75), non a nord, solo con tilt pesato per area e normalizzato per latitudine (la riga 146 è già corretta).
IMPRECISE:
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:390 «sud e Sole intero (p = 5 %), non il nord»; :68 togliere «primo lavoro con analisi per emisfero»; :287 Illarionov usa direttamente KPVT 1975–2003, MDI 1996–2011, HMI 2010–2013; :425 (e docs/LITERATURE_SYNTHESIS_20261202.md:30) Illarionov: tilt mediano su tutte le latitudini, non pendenza di Joy; :309 «30 623 misure giornaliere di 8 705 gruppi» (prima del 1985 magnetogrammi singoli); :1138 TQ anche sul Sole intero.
- [x] stesso conteggio in docs/MWO_TILT_CATALOGUE_README.md:42–43 (+ _DRAFT:20–21), docs/T3_MWO_REFERENCES.md:31–33, docs/PROTOCOL_T3_DPD_DRAFT.md:82, docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:515.
- [x] docs/LITERATURE_FULLTEXT_BL_SOURCE_20261202.md:724 — 5,29° è il tilt medio con segno dei soli bipolari del pilota MW 1961–67.
- [x] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:163 — «Baranyi 2015» (autrice unica).
- [?] Riferimento di Wang Y.-M. et al. incoerente (ApJ 796, 1 2014 contro ApJ 798, 50 2015): verificare su ADS e uniformare (T3_MWO_REFERENCES.md:51, MWO_TILT_CATALOGUE_README.md:44 e _DRAFT:21, HANDOFF.md:610, LITERATURE_FULLTEXT_QUENCHING:129, T3_MWO_AUTONOMOUS_PREPARATION_20261120.md:88). — richiede la verifica su ADS/editore (non eseguibile dai PDF: il preprint non riporta volume né pagina); nessuna modifica. Proposta provvisoria della scheda 1412.2329: «ApJ 798, 50 (2015) [da verificare]»
- Confermati da bibliografie: MNRAS 432, 2975 (Tlatov 2013), ApJ 758, 115 (Li & Ulrich), Sol. Phys. 287, 215 (McClintock & Norton).

## Lettore L (Stenflo & Kosovichev 2012, Tlatova 2018, Kuzanyan 2019, Kleeorin 2020, Javaraiah 2023)
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:242 — Stenflo: maggio 1996–aprile 2011; 160 079 BMR rimasti su 245 733 dopo r/r☉ < 0,8.
- [x] docs/LITERATURE_SYNTHESIS_20261202.md:63–64 — «mancata rivelazione di una dipendenza» («consistent with independence»), non «assenza di effetto».
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:146 — Tlatova: «gennaio 1917–ottobre 2016, 20 318 giorni»; :148 γ e φ in radianti (ampiezza ~11,5°), manca il termine (−0,00 ± 0,06), massimo a 25–30° solo al Nord; :151 correlazione −0,4 non verificabile (dalla Tab. 3: Spearman −0,12, Pearson −0,30).
- [x] docs/T3_LONG_CATALOGUE_FEASIBILITY_DRAFT.md:28 — dati fino a ottobre 2016, ciclo 24 incompleto.
- [x] docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md:346 — Javaraiah: disco intero anticorrelazione debole e non significativa; asimmetria solo con tilt pesati per area; Kodaikanal non conferma; 7 cicli; :509 → letto integralmente.
- [x] docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:46 — «Javaraiah 2025»: se è questo, 2023; altrimenti riferimento completo. — interpretato come Javaraiah 2023: è l'unico lavoro di Javaraiah nel progetto, con la stessa descrizione (fra cicli, solo riassunto il 2/12)
- [x] «Kosovichev & Stenflo 2008: tilt da ~0 a 6°» (docs/ARTICOLO_RISULTATI_E_NOVITA_20261207.md:18, docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md:31) non è in Stenflo & Kosovichev 2012: [verifica parziale]. — entrambe le righe riportano già «verifica parziale»: nessuna modifica necessaria
- Corretti: i dieci valori di A e τ = −0,409 di Tlatova.
