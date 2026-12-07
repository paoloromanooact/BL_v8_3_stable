# BQ-M — terne MWO–MDI–HMI quasi simultanee: confronto del tilt fra strumenti

Stato: **bozza**, 7 dicembre 2026, Claude da solo (Codex senza token; revisione di Codex al suo rientro). Nessuna misura delle
terne nuove è stata fatta. **Non cieca:** sono noti il secondo campione MDI–HMI (20 confronti B, mediana d_γ −0,21°), il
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

## 5. Acquisizione

12 terne da scaricare (le 13 certificate meno NOAA 11068, già locale): SMARP 96 min (MDI) e SHARP CEA 720 s (HMI) alle epoche della
lista, con il trasporto del secondo campione MDI–HMI; MWO dall'archivio locale del 2010. Da fare: generalizzare
selezione, disponibilità, scaricamento e confronto del secondo campione a un terzo campione, con lo stesso conteggio
delle richieste e gli stessi limiti; collaudo; via di Gianluca per lo scaricamento.
