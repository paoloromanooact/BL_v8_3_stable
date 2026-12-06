# Filone 1 — tilt e flusso dentro la stessa regione HMI (versione per il congelamento locale)

Bozza di Claude, 4 dicembre 2026, sulla traccia di Codex (`/tmp/bl_tilt_fase_20261204/BOZZA_CONFRONTO_APPAIATO.md`) e con
la scelta dell'utente del 4/12: epoche giornaliere scaricate apposta. Pilastro: quenching / tilt. Si congela con ricevuta
(SHA-256, via dell'utente) **prima di leggere qualunque tilt delle epoche giornaliere**.

**Non cieca, dichiarato:** scritta dopo BQ-D, A1–A4, R1–R5 (R1 +8,32 ± 3,28; R2 +7,90 ± 3,44, cioè +2,18 ± 0,95° a 16° per
decade; R3a −0,65 ± 4,33; R3b appaiato −8,88 ± 10,35 su 476 HARP a 40°) e dopo A3 (4 coppie complete su 10, nessuna classifica).

## 1. Domanda e grandezza principale

Vicino al meridiano le regioni con più flusso hanno tilt più alto (R1, R2). È una differenza **fra regioni** oppure il tilt
cambia anche **dentro la stessa regione** quando il suo flusso cambia nel tempo?

Due equazioni distinte (revisione Codex 4/12: un termine costante per HARP è collineare con le intercette fisse).
Unità: gradi; ℓ = log10 del flusso P1 dell'epoca; s_h = sin|λ| della HARP; disco = termini della §3.

- **Dentro la regione (principale):** tilt_he = α_h + β_w · s_h · (ℓ_he − ℓ̄_h) + disco_he + ε_he, con intercetta fissa
  per HARP α_h (assorbe la legge di Joy della regione e tutto ciò che è costante nella regione). **C_w = β_w · sin 16°.**
- **Fra regioni:** regressione delle medie per HARP, peso uguale per regione: t̄_h = a + β_b · s_h · ℓ̄_h + legge di Joy
  (s_h per ciclo ed emisfero) + attività emisferica + |LON| medio + e_h. **C_b = β_b · sin 16°.**
- Stesso campione finale per le due equazioni; l'incertezza di C_w, C_b e C_w − C_b viene dagli **stessi ricampionamenti**
  (bootstrap a cluster congiunto), che conservano la dipendenza fra le stime. Un modello congiunto a effetti casuali, se
  usato, è una specificazione distinta.
- **Momento della misura (seconda domanda, in evidenza; precisazione dell'utente del 4/12):** l'associazione flusso–tilt
  stimata **sulle stesse regioni** cambia a seconda di quando vengono misurate? Parametrizzazione iniziale: prima/dopo il
  massimo di USFLUX osservato della HARP (entro ±60°, metadati orari; non assegna da sola una fase fisica).
  tilt_he = α_{h,fase} + β_pre · s_h · ℓ̃_he · (1 − A_he) + β_post · s_h · ℓ̃_he · A_he + disco_he + ε_he, con **effetti
  fissi per HARP × fase** (revisione Codex del 4/12: un cambio di livello del tilt fra le fasi, diverso in ogni regione,
  non deve entrare nelle pendenze; caso di prova di Codex recuperato esattamente: −1,929461° a 16°). A_he = 1 dopo il
  massimo, 0 all'epoca del massimo e prima; HARP senza massimo fuori dal modello di fase.
  **Principale: C_timing_same = C_post − C_pre sulle stesse regioni**, cioè sulle HARP con almeno 2 epoche valide da
  ciascuna parte del massimo (sui metadati, a 40°: 120 HARP, 729 epoche; errore indicativo di Codex 4,25° o 8,49° a 16°
  per σ 10° o 20°: un esito compatibile con zero dirà poco). **Descrittivo:** C_pre, C_post e C_timing su tutte le HARP
  (comprese quelle viste da un solo lato), che confrontano anche regioni diverse. Si riportano leve e rango per fase.
  Il cambio del tilt medio con la fase e la pendenza media C_w sono grandezze distinte e si riportano a parte.
- Contrasti a 16° per una decade di flusso, con intervalli. Nessuna soglia di «successo».

Il punto 1 della traccia di Codex (record primario contro record al massimo di flusso sulle stesse HARP) coincide con R3b,
già eseguito: non si ripete, si richiama come confronto.

## 2. Dati

- **HARP:** campione S di BQ (`bq_design.py`: cicli 24/25, `valid_bl = 1`, npos e nneg ≥ 20, record non di controllo,
  Φ ≥ 10²¹ Mx, `cycle_state` non AMBIGUOUS): 2485 HARP.
- **Epoche:** una al giorno alle 12:00 TAI, `QUALITY` ∈ {0, 0x80}, USFLUX > 0, |LON_FWT| ≤ 50°, dai metadati orari
  (selezione `reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv`, 17 976 record, scritta senza leggere tilt).
  Scaricamento Br + bitmap da JSOC in `data/sharp/fits_daily` (manifest con SHA-256 prima del congelamento).
- **Finestra principale |LON_FWT| ≤ 40°**: 14 580 epoche selezionate, 14 572 dopo il filtro di almeno due epoche per
  HARP (2475 HARP, mediana 6); sensibilità 30° e 50°.
- **Misure:** ricetta P1 identica per ogni epoca (`measure_v84`, stesse soglie e maschere, confine di ciclo P1, flusso P1).
  Filtri per epoca: misura riuscita, `valid_bl = 1`, npos e nneg ≥ 20 (regole P2), |LON_FWT| entro la finestra; HARP del
  campione S con almeno 2 epoche. Esclusioni contate per HARP (`EXCLUSIONS_BY_HARP.csv`). Sensibilità: ℓ da USFLUX.
- **Regressione fra HARP:** medie per HARP a peso uguale; pendenze di Joy per cella ciclo × emisfero (s_h), s_h · ℓ̄_h,
  attività s_h · (A_monthly − 1) del record primario, |LON| medio, costante.

## 3. Posizione sul disco e fase (da contare sui metadati prima di leggere i tilt)

- Dentro una HARP il flusso misurato cambia sia per l'evoluzione sia per la proiezione (distanza dal centro del disco).
  Termini fissati: LON con segno e LON² dell'epoca, entrambi centrati entro HARP, in `disco_he`; sensibilità con μ =
  sin B₀ sin λ + cos B₀ cos λ cos LON (B₀ = `CRLT_OBS` dal sidecar dell'epoca), tenendo il termine in LON con segno.
- Prima dei fit, dai soli metadati: correlazione dentro HARP fra Δℓ e LON; frazione di HARP in crescita, in decadimento e
  con massimo dentro la finestra; leva Σ s_h² (ℓ − ℓ̄_h)² per finestra. Se Δℓ è spiegato quasi tutto da LON, C_w non separa
  evoluzione e proiezione e si dice così.
- Descrittivo, non principale: C_w separato per epoche prima e dopo il massimo di USFLUX osservato entro ±60°.
- **Conteggi già fatti (4/12, solo metadati, USFLUX, peso uniforme per epoca; da rifare sul campione P1 valido):**
  dentro le HARP, LON e LON² centrati spiegano il 10,7 % (30°), 13,1 % (40°) e 12,8 % (50°) della varianza del solo
  log-USFLUX (`DISK_PHASE_COUNTS.csv`); questo non esclude una distorsione del tilt legata al disco. Nella finestra di
  40°: 741 HARP viste solo prima del massimo, 1376 solo dopo, 358 con il massimo dentro. Per la leva del regressore
  s_h · ℓ dopo aver tolto HARP e disco (calcolo di Codex, `/tmp/bl_tilt_fase_20261204/phase_leverage.py`) i tre gruppi
  danno 44,9 %, 29,0 % e 26,1 %: il numero di regioni non dice quale fase pesa di più.

## 4. Incertezza, rumore e calibrazione (revisione Codex 2, 4/12)

- **Cluster:** emisfero × blocco di 10 CR del primo record primario della famiglia: 45 cluster, nessuna famiglia divisa
  (verificato anche da Codex). Lo stesso schema in calibrazione.
- **Intervallo e test allineati (principale):** bootstrap a coppie sui cluster, B = 999 per le stime e 399 in calibrazione,
  le due equazioni sugli stessi ricampionamenti, cluster duplicati con nuove etichette di HARP; intervallo al 95 % e test
  di C = 0 dal **pivot simmetrico** q95 di |C* − Ĉ| (rifiuto se |Ĉ| > q95). Confronti riportati, senza verdetto:
  intervallo percentile; **wild cluster ristretto e studentizzato** (Rademacher per cluster, CR1) per C_w.
- **Fit degeneri:** matrice a rango ridotto → NaN; una grandezza con più dell'1 % di ricampionamenti NaN, o stima NaN, è
  «non_valido».
- **Rumore, sulle famiglie tenute fuori** (10 %, 215 su 2149, seme 36_750_000; non entrano nelle stime): disco (LON, LON²)
  e salto di fase tolti con un fit a effetti fissi senza flusso; poi σ_w e ρ dal semivariogramma delle differenze dentro
  la HARP, γ(Δ) = σ_w²(1 − ρ^Δ), Δ = 1…6 giorni, solo ritardi con ≥ 30 coppie (almeno 3, altrimenti arresto); soluzione
  al bordo (ρ = 0 o 0,98) segnalata; si registrano coppie e γ per ritardo. σ_h: DS delle medie per HARP attorno alle celle
  di Joy, meno la varianza media di campionamento di una media AR(1) (minimo 0). Sintetico con disco e salto presenti:
  σ_w 7,6, ρ 0,45, σ_h 15,1 contro 8, 0,5, 15. I parametri servono solo come scala dei generatori.
- **Generatori sul disegno effettivo** (Joy 30° · s, effetto HARP σ_h, AR(1) in giorni σ_w, ρ): G0 (ρ stimato); G0 con
  ρ = 0; 0,5; 0,8; G0 con shock AR(1) giornaliero (0,8) condiviso dalle HARP di un cluster, 3°; distorsione di disco dentro
  il modello (0,03°/° · LON + 2° · (LON/40)²) e fuori (2° · (LON/40)³ + 1,5° · |LON/40|³); salto di 3° dopo il massimo;
  G_b (solo fra regioni, β_b 7,90); G_alt (β_pre = β_post = 7,90); G_prepost (β_pre 0, β_post 7,90); G_eq (β_w = β_b = 7,90).
- **Nulli per contrasto** (tutti obbligatori, 200 repliche valide ciascuno, ≤ 16 rifiuti):
  C_w: G0, ρ 0/0,5/0,8, cluster variabile, disco dentro e fuori, salto comune e diverso per HARP, G_b;
  C_timing_same e C_timing: G0, ρ 0,8, cluster variabile, disco fuori, salto comune, salto diverso per HARP (media 3°, DS 4°),
  G_b, G_alt (pendenze uguali e non nulle);
  C_w − C_b: G0, G_eq (pendenze uguali e non nulle).
  Potenza: C_w sotto G_alt, C_timing sotto G_prepost, C_w − C_b sotto G_b. Costo: ~22 ms per ricampionamento, ~6,4 h
  su un processo (circa 2 h con 4 processi).
- **Nulli esatti e prove di robustezza (revisione Codex 3):** per ogni generatore si calcola il valore vero di ogni
  contrasto sulla parte strutturale senza rumore, sul disegno effettivo. Fra i nulli elencati, quelli con valore vero 0
  sono **nulli esatti** e decidono la calibrazione (tutte le 200 repliche valide, ≤ 16 rifiuti); quelli con valore indotto
  diverso da 0 (sul sintetico: salto di fase → C_w ≈ +0,13°; disco fuori modello → C_timing ≈ +0,08°) sono **prove di
  robustezza**: si riportano valore indotto, copertura di quel valore e rifiuti di 0, senza criterio. Per ogni generatore
  si riportano repliche valide, rifiuti e copertura del valore vero; la potenza con il numero di repliche valide.
- **Qualifica dei risultati:** nella finestra principale un contrasto è «calibrato» solo se la sua calibrazione è superata
  e la stima è valida; altrimenti «descrittivo». Le sensibilità (30°, 50°, USFLUX, μ, entrambe le fasi) e C_pre, C_post
  presi singolarmente sono sempre descrittivi.

## 5. Confronto con la letteratura

Schunker et al. 2020 (tilt durante l'emersione, stesse regioni seguite nel tempo), Will et al. 2024 (stadi di emersione,
una misura per regione), Sreedevi et al. 2024 e Nogueira et al. 2026 (flusso e tilt fra regioni): per ciascuno, stadio
osservato, selezione sul disco, misura del flusso, pendenza continua o classi, latitudine comune.

## 6. Prodotti e lettura

Tabella delle epoche e delle esclusioni, conteggi della §3, calibrazione, C_w, C_b, C_w − C_b nelle tre finestre e con
USFLUX, confronto con R2 e R3b. Lettura neutra (nessuna attribuzione causale; intervalli che includono lo zero detti tali).

## 7. Decisioni (revisione Codex del 4/12, accolte)

1. Disco: LON con segno e LON² centrati entro HARP (principale); μ con LON con segno come sensibilità.
2. C_b: regressione sulle medie per HARP a peso uguale, stesso campione e stessi ricampionamenti di C_w.
3. Sottoinsieme per σ_w e ρ: circa 10 % delle famiglie intere, seme da registrare in `docs/SEED_REGISTRY.md`.
4. Attività emisferica nella regressione fra HARP. Per C_w: contare dai metadati le HARP la cui finestra attraversa un
   cambio della media mensile; se la variazione lo permette, sensibilità con l'attività centrata entro HARP.

**Sequenza (revisione Codex 2):** `--manifest` (SHA-256 di Br, bitmap e keys.json di ogni record completo, prima del
congelamento) → ricevuta con SHA del protocollo, del codice, della selezione, del manifest dei file, dei metadati orari e
delle dipendenze di misura e input (`measure.py`, `geometry.py`, `cycle.py`, `cycle_boundary.py`, `download_records.py`,
`bq_design.py`, `run_p2.py`, catalogo P1, confini di ciclo, SILSO emisferico), semi dichiarati e via dell'utente →
`--measure` (bloccata dal gate; ogni file ricontrollato contro il manifest) → `--run` (rifiutato se le epoche non sono
state misurate con questa ricevuta): rumore sulle famiglie tenute fuori → calibrazione di tutti i contrasti → stime
principali e sensibilità (30°, 50°, USFLUX, μ, HARP in entrambe le fasi) → `results/TILT_WITHIN_HARP/RESULT.json`.
I conteggi della §3 sul campione P1 valido si fanno dopo la misura e si riportano come descrittivi.
Semi: zona 36_750_000–36_769_999 (famiglie tenute fuori 36_750_000; calibrazione 36_751_000 + 1000 · generatore + replica;
stime 36_766_000 + i; wild 36_765_000), da registrare al congelamento.
Non incluso in questa versione: la sensibilità con l'attività centrata entro HARP (punto 7.4), da decidere.
Codice: `scripts/tilt_within_harp.py`, selftest sintetico 26/26 (compreso il caso di prova di Codex con livelli diversi per HARP fra le fasi); via tecnico di
Codex al quarto giro, poi modello di fase con effetti HARP × fase dopo la sua revisione di pranzo.


## Versione locale e accelerazione del bootstrap

Congelamento locale con ricevuta SHA-256 prima di leggere i tilt, secondo la regola operativa di Codex. Il programma locale usa la stessa selezione e gli stessi ingressi BL. La ricevuta identificherà le impronte del codice, della selezione, delle mappe, dei metadati e delle dipendenze. I semi del confronto sono registrati nel registro locale della corsa.

La valutazione di ciascun sorteggio usa la decomposizione QR dei dati per cluster. Formule, modelli, ricampionamenti, criteri e semi sono quelli del protocollo. Verifica sui tredici generatori e 1.040 ricampionamenti accoppiati: differenza massima 2,64 × 10⁻¹¹ gradi e identiche decisioni di rango e valori finiti. Selftest 26/26. Il conteggio di 120 HARP escludeva l'epoca del massimo. La convenzione del fit include quell'epoca nella fase precedente e corrisponde a 123 HARP nei metadati prima dei filtri P1.

Via dell'utente per procedere, riportato alla lettera nella ricevuta: «ok procedi».
