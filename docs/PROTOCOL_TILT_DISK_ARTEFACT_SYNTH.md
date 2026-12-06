# Controllo sintetico: artefatti di misura legati alla distanza dal meridiano e contrasto tilt entro/tra regioni (3a)

Stato: **congelato** il 6 dicembre 2026 con il via dell'utente (commit di congelamento e SHA di questo testo nella ricevuta
`docs/PROTOCOL_TILT_DISK_ARTEFACT_SYNTH_FREEZE.json`); scritto da Claude, revisione Codex `reviews/NOTE_CODEX/3A_RISPOSTA_CODEX.txt`. Proposta da Claude nella revisione
della consegna Codex del 5/12 (punto 3a) e precisata da Codex (`reviews/BL_HANDOFF_CODEX_20261205/RISPOSTA_CODEX_20261206.txt`).
Via dell'utente al controllo il 6/12. Script `scripts/tilt_disk_artefact_synth.py`.

## 0. Non cieco (dichiarato)

Sono già noti: il risultato giornaliero calibrato (P1, ±40°: C_w − C_b = +3,81 [+1,30; +6,33], C_w = +5,47, C_b = +1,65), la
sensibilità a ±50° sulle stesse 2.217 regioni (+1,65) e lo spostamento appaiato −2,17 [−4,01; −0,32]
(`reviews/BL_HANDOFF_CODEX_20261205/sensibilita_pilota/SENSIBILITA.json`). Prima di scrivere questo testo Claude ha
guardato sul campione principale (famiglie non riservate, ±50°, stesse regioni) tre profili descrittivi rispetto a |LON|:
(i) log10 P1 centrato entro HARP sale di circa 0,11 dex dal centro a 40–45° con forma a U simmetrica est/ovest;
log10(P1/USFLUX) centrato entro HARP scende di circa 0,10 dex; (ii) la deviazione standard delle differenze di log10 P1 fra
epoche consecutive (≤ 1,1 giorni) passa da 0,12 a 0,15 dex; (iii) la deviazione standard dei residui del tilt (effetti
fissi HARP, LON, LON²) passa da 14° a 20°. Nessun fit sintetico è stato eseguito. Per non tarare le ampiezze sullo stesso
campione, i **profili usati come ancore sono ricalcolati sulle famiglie riservate** (10 %, le stesse usate per i parametri
di rumore della corsa giornaliera); quelli del campione principale entrano solo nello scenario `C1_main`, dichiarato.

Prima del congelamento Claude ha anche eseguito il selftest (10/10) e una **prova breve di 8 repliche** (solo tempi; gli
stessi numeri casuali delle repliche 0–7 della corsa) e ne ha visto l'uscita: parti strutturali di tutti gli scenari
entro ±0,17° a ±40° e ±0,13° nello spostamento; medie su 8 repliche di C_w − C_b a ±40° fra 0,7° e 1,2° in tutti gli
scenari, P(≥ 3,81) = 0/8 ovunque e P(Δ ≤ −2,17) fra 0/8 e 1/8. Le ancore delle famiglie riservate risultano: f da −0,061 a
+0,083 dex (0–50°), σ_F fino a 0,064 dex, σ_T fino a 9,5° (40–50°). Le regole del §6 sono state scritte prima della prova
e non sono cambiate.

## 1. Domanda

Sotto un contrasto vero nullo (pendenza entro regione = pendenza tra regioni), errori casuali e distorsioni sistematiche
di P1 e del tilt che crescono con la distanza dal meridiano, di ampiezza plausibile, producono:
- **R1** un contrasto C_w − C_b a ±40° di segno e ordine osservati (≥ +3,81°)?
- **R2** uno spostamento passando da ±40° a ±50° sulle stesse regioni simile a quello osservato (≤ −2,17°)?
Unità: gradi di tilt a 16° per decade di flusso (fattore sin 16°).

## 2. Disegno (riuso integrale del giornaliero)

- Stimatore, campionamento, cluster e generatore di base: modulo archiviato della corsa giornaliera
  `reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/tilt_within_harp_local.py` (funzioni `sample`, `estimate`,
  `simulate`), epoche `.../RUN_20261204/risultati/EPOCHS.csv`, parametri di rumore congelati della corsa
  (`RESULT.json`, `noise`: σ_w 17,27°, ρ 0,37 per giorno, σ_h 17,10°).
- Campioni come in `SENSIBILITA.json`: famiglie non riservate; W = ±50° ristretto alle HARP del campione ±40°;
  C = campione ±40° del giornaliero; stessi filtri (ell finito, USFLUX > 0, ≥ 2 epoche per HARP). Controllo d'ingresso:
  lo stimatore sui dati reali riproduce +3,8146 (C, 12.679 epoche) e +1,6450 circa (W, 15.664 epoche) entro 10⁻⁶.
- La risposta sintetica si genera una volta su W (epoche, tempi, longitudini, fasi, cluster reali) e si stima su W e su C
  (le righe di C sono un sottoinsieme di W, unite per HARP e T_REC; s ricalcolato in ciascun campione come nel giornaliero).
- Verità: Joy 30°·s, effetto HARP σ_h, AR(1) giornaliero entro HARP σ_w e ρ, **β_entro = β_tra = β** (contrasto vero 0).
  β = 6,0 (C ≈ +1,65, l'ordine del C_b osservato) nel principale; β = 0 in due scenari di controllo.

## 3. Ancore (famiglie riservate, ±50°, calcolate dallo script prima di simulare)

- f(L): media entro HARP di log10 P1 centrato, in classi di |LON| di 5° (0–50°), interpolata linearmente fra i centri
  delle classi, costante oltre gli estremi.
- σ_F(L): rumore aggiuntivo di P1 = √(max(v(L) − v₀, 0)/2), con v la varianza delle differenze di log10 P1 fra epoche
  consecutive della stessa HARP (≤ 1,1 giorni) in classi di |LON| medio di 10°, v₀ quella della prima classe.
- σ_T(L): rumore aggiuntivo del tilt = √(max(sd(L)² − sd₀², 0)), con sd la deviazione standard dei residui del tilt
  (effetti fissi HARP, LON, LON²) in classi di |LON| di 10°.
Le ancore e i profili del campione principale sono scritti nelle uscite, con le numerosità per classe (epoche per f e σ_T, coppie per σ_F), in particolare a 40–50°. Le ancore sono **scale empiriche di sensibilità**, non stime degli artefatti: profilo di P1, differenze fra epoche e dispersione del tilt possono contenere anche l'evoluzione reale delle regioni. Il fattore ½ di σ_F tratta la varianza aggiuntiva delle differenze come somma di due errori indipendenti. `C1_main` resta una sensibilità dichiarata (revisione Codex del 6/12, `reviews/NOTE_CODEX/3A_RISPOSTA_CODEX.txt`).

## 4. Scenari (19, fissati qui)

Distorsioni del flusso (lo stimatore usa sempre la colonna misurata):
- `FB(a)`: P1 misurato = P1 reale; flusso vero = P1 reale − a·f(L) (con a = 1 tutto il profilo a U è artefatto). a = +1, +0,5, −1.
- `FN(k)`: P1 misurato = P1 reale + k·σ_F(L)·z, z normale indipendente per epoca; flusso vero = P1 reale. k = 1, 2.
Distorsioni del tilt:
- `TN(1)`: tilt misurato = vero + σ_T(L)·z′ indipendente per epoca.
- `TO(±)`: ± [2°·(LON/40)³ + 1,5°·|LON/40|³] (forma fuori modello del giornaliero, `G_disco_out`).
- `TS(±)`: tilt misurato = vero·(1 ∓ 0,10·(|LON|/50)²) (restringimento o allargamento verso il bordo, proporzionale al tilt).
Elenco: `N0` (nessuna), `N0_b0` (β = 0), `FB_p1`, `FB_p05`, `FB_m1`, `FN_1`, `FN_2`, `TN_1`, `TO_p`, `TO_m`, `TS_p`, `TS_m`,
`C1` = FB_p1 + FN_1 + TN_1 (tutte le ancore empiriche come artefatto), `C1_b0` (β = 0), `C2` = C1 + TS_p, `C3` = C1 + TS_m,
`C4` = C1 + TO_p, `C5` = C1 + TO_m, `C1_main` (= C1 con le ancore del campione principale, dichiarato al §0).

## 5. Repliche, semi, uscite

- 500 repliche per scenario, **numeri casuali comuni**: replica r usa default_rng(36_800_000 + r) in tutti gli scenari
  (stessa risposta di base, confronti appaiati). Ordine fisso delle estrazioni: generatore del giornaliero, poi z (flusso),
  poi z′ (tilt), sempre estratti. Zona 36_800_000–36_800_999 da registrare in `docs/SEED_REGISTRY.md` al congelamento.
- Per scenario: media, deviazione standard e quantili 2,5/50/97,5 % di C_w, C_b, C_w − C_b a ±40° e a ±50° e dello
  spostamento Δ = (C_w − C_b)₅₀ − (C_w − C_b)₄₀; P(C_w − C_b ≥ 3,81), P(Δ ≤ −2,17), P(entrambi); parte strutturale (stesse
  distorsioni deterministiche, senza rumore casuale); differenza appaiata da N0 (stesse repliche) di C_w − C_b a ±40° e di Δ, con media e quantili 2,5/97,5 %. Conteggi ed errore Monte Carlo binomiale accanto a ogni probabilità, anche P(R1 e R2) per lo stesso scenario. Le repliche con C40, C50 o Δ non finiti si contano; uno scenario con anche una sola replica non finita è "non valido" e non entra nella lettura.
- Uscite in `results/TILT_DISK_ARTEFACT_SYNTH/` (REPLICHE.csv.gz, SCENARI.csv, ANCORE.json, META.json con SHA-256 di
  protocollo, script, modulo, epoche, RESULT.json e commit).

## 6. Lettura (fissata qui)

- Uno scenario **riproduce R1** se P(C_w − C_b ≥ 3,81) ≥ 0,05; **riproduce R2** se P(Δ ≤ −2,17) ≥ 0,05.
- Scenari ancorati ai dati: FB_p1, FB_p05, FN_1, TN_1, C1 (e C2–C5 come varianti di forma). Gli altri sono controlli.
- Se nessuno scenario ancorato riproduce R1: "artefatti di questa forma e ampiezza non producono il contrasto osservato";
  non è una prova di assenza di altri artefatti. Se almeno uno lo riproduce: "artefatti di ampiezza plausibile possono
  produrre un contrasto dell'ordine osservato; con questo disegno non è separabile da essi". Stessa forma per R2.
- Direzione: il contrasto osservato si dice "conservativo" rispetto a uno scenario solo se la differenza appaiata da N0 di C_w − C_b a ±40° è negativa con il quantile 97,5 % sotto zero; la sola attenuazione di C_w non basta se cambia anche C_b.
- Vicino alla soglia del 5 % si riportano conteggi ed errore Monte Carlo insieme al verdetto.
- P(R1 e R2) nello stesso scenario indica se una stessa ipotesi spiega insieme il contrasto a ±40° e il suo calo a ±50°.
- Il risultato calibrato del giornaliero non cambia; questo controllo ne qualifica l'interpretazione.

## 7. Controlli tecnici (selftest, prima del congelamento)

Riproduzione delle stime reali (§2); senza distorsioni contrasto strutturale nullo a ±50° (|C| < 10⁻⁸) e piccolo a ±40° (< 0,1°: la verità è definita su W, mentre s e la media di ℓ per HARP sono ricalcolati nella finestra di ±40° come nel giornaliero; scostamento misurato nella prova 0,040°, riportato come parte strutturale di N0 e incluso nelle probabilità); una distorsione del tilt
esattamente lineare più quadratica in LON lascia invariato C_w (|ΔC_w| < 10⁻⁸; il flusso non ha questa proprietà perché
x = s·ℓ ha pendenza diversa per HARP); uno spostamento costante per HARP del flusso misurato lascia invariato C_w;
stessa replica → stessi numeri; unione C ⊂ W completa; tempi per replica.
