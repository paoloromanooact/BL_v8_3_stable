# Studio su testo completo: Wang et al. 2026, Chatterjee & Hazra 2026, Nogueira et al. 2026 — confronti e proposte

2 dicembre 2026, sera. Tre letture complete affidate ad agenti di Claude su richiesta dell'utente («studia bene tutti i
riferimenti bibliografici e prendi spunto per fare comparazione dei risultati, analisi e controlli coi dati e modelli»).
Numeri con la loro posizione; «[lettura da figura]» = stima dalla figura; [NON VERIFICATO] = non letto sul testo completo.
I numeri vanno riverificati alla fonte prima di citarli in un testo.

## 1. Wang, Jiang & Luo 2026, ApJ, doi:10.3847/1538-4357/ae4d38 (arXiv:2512.17359v2)

- **Modello:** SFT con rotazione differenziale di Snodgrass, η = 450 km²/s, flusso meridiano «Flow 1»
  u = u0·erf⁸(2,25 sinθ)·erf(3 cosθ), u0 = 13 m/s (picco circa 12 m/s a 29° [lettura da figura]), ottimizzato sul campo HMI
  60–75°; **nessun termine di decadimento**. Confronto: Flow 2 (van Ballegooijen 1998, u0 = 15 m/s, η = 300) riproduce lo
  stesso dipolo ma sbaglia il campo polare dal 2023 di circa ±3–4 G [lettura da figura]: **lo stesso dipolo può
  corrispondere a campi polari diversi**.
- **Validazione:** CR 2225–2303 con mappe sinottiche HMI con poli riempiti, regioni ARISE assimilate; hindcast 2023–2024 da
  CR 2266. Non cieca (parametri ottimizzati sullo stesso intervallo).
- **Campo polare:** media pesata per cos λ su 60–75° e 60–90° (eq. 4). Incertezze σ_HMI ≈ 0,059 G (flusso netto su 3 CR),
  σ_smt ≈ 0,175 G (60–75°); totale 0,185 G (la Tab. 1 riporta ±0,21 G senza spiegare la differenza).
- **Previsione (sorgente nulla):** Nord 60–75° da circa −1,7 G a **−0,72 ± 0,21 G a marzo 2026** [lettura da figura per
  l'andamento], per un «surge» positivo N1 vicino a 50°N da regioni emerse fra giugno 2024 e marzo 2025, «alcune con
  polarità anomala»; Sud +1,96 ± 0,21 G a 6 anni dal minimo. **Nessun contributo per singola regione** e regioni anomale
  non identificate.
- **Confronto fra cicli (Tab. 1, WSO ricalibrato):** campo a 6 anni dal minimo / al minimo, Nord e Sud, cicli 21–25.

## 2. Chatterjee & Hazra 2026, ApJL (arXiv:2509.23959v2)

- **Non è un SFT 2D:** dinamo cinematica 3D (STABLE) guidata da magnetogrammi LOS MDI+HMI 1996–2025 (cadenza 24 h, B_r
  con correzione centro-bordo), HMI ×1,4 (scala **MDI**). Sorgente poloidale dalla mappa osservata estrapolata a 0,98 R☉.
- **Trasporto fisso, non stimato:** η superficiale 300 km²/s, flusso meridiano con picco 19 m/s, rotazione da eliosismologia;
  nessun decadimento τ. **Nessun fit dei parametri e nessuna incertezza.**
- **Validazione solo visiva:** campo polare (cap ±55°) contro WSO, scarti di circa 1–1,5 G [lettura da figura]; la cadenza di
  assimilazione di 1 giorno conserva il flusso non segnato, a 2 giorni se ne perde circa metà [lettura da figura].
- **Cosa resta nuovo da noi:** errore osservativo dalla ripetibilità a 1–2 h; confronto con persistenza e sola rotazione;
  coppie di verifica riservate; stima del trasporto con incertezze e sensibilità a τ; separazione fra sorgente BL misurata e
  quenching del tilt (assimilando le mappe intere il quenching è implicito e non separabile); bilancio polare per regione.

## 3. Nogueira, Erdélyi, Wang & Petrovay 2026, A&A 710, A188 (arXiv:2602.13677v2)

- **Leggi di scala (mediane in bin di 0,25 in log Φ):** area–flusso k = 0,836 ± 0,005; separazione–flusso
  ⟨d⟩ = m_d log(Φ/Φ0) con **m_d = 3,32 ± 0,11°**, Φ0 = 1,6×10²⁰ Mx; Joy senza intercetta **m_J = 28,62 ± 1,44°**; per classi di
  flusso (tagli a 2 e 7×10²¹ Mx) 26,1 ± 3,0 / 28,4 ± 2,1 / 33,1 ± 2,2, crescente a circa 1σ (circa 1,9σ fra la prima e la
  terza classe secondo l'agente); Φ^{1/4} escluso.
- **Dispersione dei tilt:** σ_J = a + b log(Φ/10²¹) con a = 25,57 ± 0,51, **b ≈ −3,75 ± 0,61 per decade** (l'articolo stampa
  +3,75 ma la Fig. 8 mostra un calo: errore di segno secondo l'agente), significativa a 6σ; anche σ_J contro separazione.
- **Residui normalizzati:** gaussiana rigettata (curtosi +2,8), **t di Student con ν ≈ 3,7** accettabile: coerente con la
  nostra scelta L2 (t₄) e con le code segnalate dal nostro controllo predittivo.
- **Latitudine e flusso:** «the tilt angle γ is primarily determined by heliographic latitude λ», con un possibile ruolo
  secondario del flusso (§3.3); nessuna scomposizione quantitativa.
- **ARISE:** mappe sinottiche, un record per regione **al passaggio al meridiano centrale** (come il nostro record
  primario), Φ = (|Φ_N| + |Φ_S|)/2; i flussi HMI vanno moltiplicati per 1,36 (scala MDI) secondo il README; non chiaro se
  l'articolo lo applichi [NON VERIFICATO]. Non-Hale 4,7 % nella v1.

## 4. Proposte di analisi e controlli con i nostri dati e modelli (in ordine di priorità)

### Catena sorgente BL → trasporto → campo polare (priorità)

1. **Attribuzione del campo polare Nord debole del 2025–26 (nuovo; dati già disponibili).** Wang 2026 attribuisce il calo a
   regioni anomale emerse fra giugno 2024 e marzo 2025 ma non le quantifica. Noi abbiamo il catalogo P1 fino a settembre 2026
   (303 record primari del Nord nei CR 2285–2295) con il contributo al dipolo assiale per HARP, e la serie HMI del flusso
   polare per emisfero fino a CR 2312 (repository MWO, sola lettura). Misura: la somma dei contributi al dipolo delle HARP
   del Nord di quel periodo, separando quelle con orientazione anomala (anti-Hale, anti-Joy), confrontata con la variazione
   osservata del flusso polare Nord; poi l'evoluzione con il nostro SFT fino al 2026. **Pezzo del piano:** bilancio polare (P).
2. **Verifica a posteriori della previsione di Wang 2026** con i dati HMI ottobre 2025 – giugno 2026: campo medio 60–75° Nord
   atteso circa −0,72 ± 0,21 G a marzo 2026; confronto con la persistenza.
3. **Mappa–bipolo con anche il campo polare 60–75°** (non solo il dipolo), perché Wang mostra che lo stesso dipolo può dare
   campi polari diversi: descrittivo aggiunto alla lettura del pilota, senza toccare la corsa congelata.
4. **Ritenzione del flusso R(Δt) e abilità rispetto alla persistenza per fasce di latitudine** nelle coppie SFT (dalla
   validazione di Chatterjee & Hazra): diagnostica prima della verifica sulle 48 coppie e base per BT.
5. **Bilancio con sola sorgente HARP nel ciclo 24** (ΔD_BL/ΔD_osservato con τ = 5, 10, ∞ anni) e la sua sensibilità a una
   variazione di tilt pari all'intervallo del quenching (−0,65° [−1,63; +0,34]).

### Tilt (rapidi, metadati e dati già letti)

6. **Legge separazione–flusso** sui nostri record (m_d atteso 3,32°): controllo dei nostri centroidi e della scala del flusso
   (fattore 1,36).
7. **Dispersione contro flusso:** confrontare la nostra dispersione dipendente dal flusso (parametro q di L1) con b ≈ −3,75
   per decade; **code**: il ν ≈ 3,7 di Nogueira sostiene la nostra scelta L2 t₄.
8. **Joy per le classi di Nogueira** (tagli 2 e 7×10²¹ Mx, convertiti con il fattore 1,36 se applicato), tilt euclideo,
   non-Hale inclusi: replica diretta di 26,1 / 28,4 / 33,1 (descrittiva, come A4).
9. **Frazione di non-Hale** nel nostro campione contro il 4,7 % di ARISE, ed effetto della loro esclusione su β_ℓ.
EOF
cd /home/gianluca/BL_v8_3_stable && git add docs/LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md && git commit -q -m "Full-text study of Wang et al. 2026 (ApJ, polar fields 2026), Chatterjee & Hazra 2026 (ApJL, 3D dynamo driven by MDI/HMI magnetograms) and Nogueira et al. 2026 (A&A, AR scaling laws), with prioritised analyses for our data and models: attribution of the weak 2025-26 northern polar field to HMI regions, a posteriori check of Wang's prediction, map-bipole with the 60-75 deg polar field, SFT flux retention and skill vs persistence, HARP-only budget; tilt checks (separation-flux law, dispersion vs flux, Nogueira flux classes, non-Hale fraction)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q 2>&1|tail -1; git log --oneline -1; echo "R4: $(ls reviews/BQ_D_R4_CALIBRATION_20261202 | grep -c rep)/100"