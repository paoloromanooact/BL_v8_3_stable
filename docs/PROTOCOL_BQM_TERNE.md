# BQ-M — terne MWO–MDI–HMI quasi simultanee: confronto del tilt fra strumenti

Stato: **congelato** il 7 dicembre 2026 (ricevuta `docs/PROTOCOL_BQM_TERNE_FREEZE.json`), scritto da Claude con autorevisione
tecnica (Codex senza token; la sua revisione al rientro) e il via di Gianluca. Nessuna misura delle terne nuove è stata fatta
prima del congelamento. **Non cieca:** sono noti il secondo campione MDI–HMI (20 confronti B, mediana d_γ −0,21°), il
pilota MWO–P1 (mediana |d_ax| 4,40°, rapporto di flusso 0,16) e la prima terna NOAA 11068 (MWO − HMI −9,25°, MDI − HMI
−1,40°, flusso MWO 14 % di HMI, polarità MWO sbilanciate 0,39; `reviews/BQM_TERNA_11068_20261207/`).

## 1. Scopo

Misurare, sulle stesse regioni alle stesse ore, gli scarti di tilt fra MWO, MDI e HMI con le definizioni che BQ-M userà,
per distinguere in seguito la deriva strumentale da una variazione reale della legge di Joy fra cicli. Descrittivo.

## 2. Campione

Le 19 terne di Codex (`reviews/CODEX_TMP_20261207_bqm_matching/TERNE_DA_ACQUISIRE.csv`): un HARP univoco per terna, le tre
esposizioni entro un'ora (MDI–HMI ≤ 3,5 min, MWO–HMI 5–44 min), qualità HMI 0. **Campione principale: le 13 terne il cui
arco MDI–HMI è certificato nell'inventario** (`mdi_hmi_second_sample_select.real_arcs`, categoria certified_both: stessa
geometria, μ e impronta dei due campioni precedenti): NOAA 11066, 11067, 11068, 11072, 11073, 11075, 11076, 11092, 11095,
11098, 11102, 11109, 11111 (strati: 12 centrali, 1 laterale; 7 Nord, 6 Sud). Le altre 6 (11083, 11084, 11089, 11097,
11101, 11106) non hanno un arco certificato e restano fuori, con il motivo da registrare. NOAA 11068 è già misurata. Tutte fra maggio e ottobre 2010: l'unica
finestra di sovrapposizione dei tre strumenti, all'inizio del ciclo 24 e vicino al minimo. Il ponte vale per regioni
poco intense di quel periodo: va dichiarato in ogni uso.

## 3. Misure (regole fissate prima)

- **HMI e MDI:** le stesse funzioni e definizioni del secondo campione MDI–HMI (`docs/PROTOCOL_MDI_HMI_SECOND_SAMPLE.md`,
  kernel `run_be1b49e`): confronti A1 (LOS ricostruito/μ contro Br), A2 (LOS misurato/μ contro Br) e B (MDI contro HMI).
- **MWO:** `scripts/mwo_pilot_tilt.measure` invariato (finestra ±6° × ±8°, |B_r| fra 50 e 4.000 G, μ ≥ 0,8), sul
  magnetogramma Fe I dello stesso giorno più vicino all'ora HMI che supera i controlli di effemeride della pipeline MWO.
- **Centro della finestra MWO:** posizione DPD del gruppo se presente; altrimenti centro della regione HMI (latitudine e
  longitudine di Carrington medie della misura P1), come per NOAA 11068.
- **Grandezze per terna:** d_ax per le tre coppie (MDI − HMI, MWO − HMI, MWO − MDI), d_γ = sign(λ_HMI) · d_ax, accordo
  sulla polarità leading, rapporti di flusso, bilanciamento delle polarità MWO (flusso positivo / negativo).

## 4. Sintesi

- **Principale:** tutte le terne valutabili (due polarità in tutti e tre gli strumenti): mediana e media di d_γ con errore
  standard, mediana |d_ax|, per coppia di strumenti; per emisfero se almeno 5 terne per emisfero.
- **Sensibilità dichiarata ora:** solo le terne con polarità MWO bilanciate (rapporto dei flussi fra 0,5 e 2). NOAA 11068
  ne resterebbe fuori: il criterio è stato pensato dopo averla vista ed è quindi solo una sensibilità.
- Nessuna correzione di scala o di offset si stima con 13 terne; i numeri servono a progettare il ponte di BQ-M (quanto
  rumore porta MWO, se c'è uno spostamento sistematico).

## 5. Selezione, acquisizione e codice

- Selezione: `scripts/bqm_triples_select.py` → `data/sharp/metadata_inventory_mdi/bqm_triples_20261207/selection/`
  (`PAIRS.csv` con le colonne del secondo campione, SHA-256 7faab7d8…; `TRIPLES.csv` con l'ora MWO e i motivi di
  esclusione; copia in `reviews/BQM_TERNE_20261207/selection/`).
- Acquisizione delle **13** terne, NOAA 11068 compresa: riscaricata con la stessa catena, fa da **controllo di identità**
  (tilt, flussi e dipoli entro 1e-8 relativi dal secondo campione, slot 12; altrimenti la corsa si ferma e si indaga).
  Disponibilità con `scripts/mdi_hmi_availability.py` (solo metadati); scaricamento con il trasporto A1 del secondo
  campione (`mdi_hmi_patch_download.run_sample`), ogni richiesta HTTP contata, al più **300** richieste, 512 MiB, 32 MiB per
  file, due tentativi per elemento, arresto dopo tre fallimenti consecutivi della stessa classe.
- Confronto HMI/MDI: le funzioni di `scripts/mdi_hmi_comparison_run.py` importate senza modifiche, puntate al campione con
  `mdi_hmi_patch_io.use_sample`. MWO: `scripts/mwo_pilot_tilt.measure` invariato; magnetogramma dall'archivio locale
  `MWO_2010.tar.gz`, scelto come nel pilota MWO (stesso giorno, più vicino all'ora HMI, controlli di effemeride).
- Autorevisione tecnica (Claude): `reviews/BQM_TERNE_20261207/AUTOREVISIONE_CLAUDE.md`.
