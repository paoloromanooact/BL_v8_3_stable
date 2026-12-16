# Equazione (8), passo H5 — cataloghi di tilt del § 8.2: test 3 della nota (eq. 21) con i tilt MWO e DPD

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H5_TILT_CATALOGUES/FREEZE_H5.json`) con il via permanente di
Gianluca (15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, ACCETTO al terzo
giro (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H5_R1..R3.txt`). Testo identico alla bozza rev. 3
(`docs/PROTOCOL_EQ8_H5_TILT_CATALOGUES_DRAFT.md`).

**BOZZA rev. 3** (Claude, sessione autonoma del 16/12/2026; rev. 2 recepisce i cinque punti del MODIFICO del primo giro
di Codex, `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H5_R1.txt`; rev. 3 i due del secondo, `RISPOSTA_CODEX_H5_R2.txt`), da
rivedere con Codex prima del congelamento (via permanente di
Gianluca dopo l'ACCETTO di Codex). Passo H5 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 9 riga H5): «§ 8.2
cataloghi di tilt (Debrecen, Mount Wilson, Kodaikanal): DPD/sDPD locali con una regola geometrica per il tilt e confronto
dei residui di Joy sul periodo comune a E-a2». Nota `docs/sharp_bl_diagnostics.pdf`: § 8.2 («Debrecen, Mount Wilson, or
Kodaikanal sunspot/tilt catalogs») come complemento quando SHARP non basta; § 7.3, eq. (21): Δαᵢ = αᵢ − α_Joy(λᵢ), «test
whether the distribution of Δαᵢ, or of the signed quantity Φᵢ dᵢ sin αᵢ, correlates more strongly with T or with χ».

## 0. Che cosa c'è già e che cosa aggiunge H5

**Correzione del programma.** Il § 9 del programma dice «cataloghi di tilt MWO e Kodaikanal da verificare (sul PC ci sono
solo prodotti polari)». In realtà sul PC c'è il **catalogo di tilt magnetici MWO** costruito dal progetto (T3 MWO, R4,
chiuso il 23/11 come descrittivo; `results/MWO_TILT_CATALOGUE_RELEASE/`, controllo indipendente 115/115): un tilt
magnetico (Fe I, 150-ft) per gruppo DPD, 1974–2012, 5223 gruppi isolati e 5942 in tutto, con polarità di testa, segno di
Hale atteso, flusso, separazione; e, per gli stessi gruppi, il **tilt in luce bianca DPD** con una regola geometrica già
congelata in T3 (`COMPARISONS/WL_TILTS.csv`, `gamma_wl`). Il catalogo Kodaikanal non è sul PC (si registra, non si
scarica).
**Che cosa è già stato fatto:** T3 ha stimato la pendenza del coefficiente di Joy contro l'**ampiezza** dell'attività
emisferica DPD (β₃ = −4,93 [−10,21; +0,34], descrittivo, `docs/T3_MWO_FINAL_RESULTS.md`). **Che cosa aggiunge H5:** il
confronto della nota fra **T e χ** (eq. 21), mai fatto su questi tilt, con i predittori magnetici E-a2 (MDI+HMI,
`results/EQ8_E/PREDICTORS_MDI_HMI.csv`) nel periodo comune 1996–2012 (cicli 23 e inizio del 24), con la stessa statistica
del test 3 di B su SHARP (G₃, G₃′; `docs/PROTOCOL_EQ8_B_FORM1_TESTS234.md` § 4) e due misure di tilt: magnetica (MWO) e in
luce bianca (DPD).

**Stato e cecità: post hoc, descrittivo.** I tilt MWO e DPD sono già stati visti in T3 (contro l'ampiezza DPD), i
predittori E-a2 in E; la relazione dei residui con χ non è mai stata calcolata. Nessuna SSN.

## 1. Dati (impronte verificate prima della corsa)

- `results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv` (primario) e `..._ALL_1974_2012.csv`
  (sensibilità), `COMPARISONS/WL_TILTS.csv`: impronte uguali a quelle di `META.json` del rilascio (`products_sha256`).
- `results/EQ8_E/PREDICTORS_MDI_HMI.csv` (E-a2): impronta uguale a `RUN_RECEIPT_E_A.json`, ricevuta di corsa legata a
  `FREEZE_E_A.json` (stage `EQ8_E_A2`). Righe con `status = ok` e T, Ṫ finiti.
- Unione per (`carrington_rotation`, `hemisphere`) del catalogo con (cr, hemisphere) dei predittori (molti a uno,
  verificato nel codice; chiavi (noaa, giorno) uniche; unione 1:1 con `WL_TILTS`, nessuna riga isolata senza `WL_TILTS`).
  Periodo: le CR con predittori validi fino alla fine del catalogo (2012-12); prima CR effettiva del campione 1916.

## 2. Variabili

- **Tilt magnetico (MWO):** αᵢ = `joy_gamma_deg` (sign(λ) asin(sin tilt), positivo con la testa più vicina
  all'equatore), λᵢ = `lat_flux_weighted_deg`; Hᵢ = +1 se `leading_polarity_sign` = `hale_expected_sign`, −1
  altrimenti (§ 9.3: le anti-Hale restano, con Hᵢ). Peso: flusso `flux_window_mx` normalizzato alla media.
- **Tilt in luce bianca (DPD):** αᵢ = `gamma_wl` con `wl_status = ok`, λᵢ = `dpd_lat_deg`; nessuna polarità. Peso: area
  DPD `dpd_area_msh` normalizzata. **L'emisfero è quello MWO (`hemisphere`, segno della latitudine pesata per flusso)
  anche per DPD** (tre gruppi hanno latitudine DPD di segno opposto): una sola unione con i predittori.
- **Predittori (E-a2):** T e Ṫ (`Tdot_per_day`) della CR e dell'emisfero del record; χ_s = s_c·Ṫ con s_c = −1 nel ciclo 23 e
  +1 nel 24 (alternanza di Hale, coerente con s = +1 nel 24 di B), ciclo = colonna `cycle` del catalogo (minimi 1996-08,
  2008-12). τ moltiplica χ e non cambia i modelli lineari.

## 3. Statistica (come il test 3 di B)

Blocchi fuori campione di 12 CR con **origine fissa CR 1916** (prima CR del campione primario, comune a tutte le misure
e varianti), guardia di 3 CR. Per ogni blocco:
- **legge di Joy** α_Joy = a_{c,h}·sin|λ| (per l'origine, **non pesata**, come SHARP) rifatta sull'addestramento (fuori dal blocco e dalla guardia),
  per ciclo × emisfero, con almeno 10 righe; per MWO solo le regioni orientate secondo Hale (H = +1), come SHARP; per DPD
  tutte; residui Δα = α − a·sin|λ| per addestramento e blocco;
- modelli dei residui, WLS: composizione (indicatori ciclo × emisfero) + T; + χ_s; + T + χ_s; adattati sui residui
  d'addestramento e valutati sul blocco. Le righe del blocco il cui gruppo ciclo × emisfero non ha righe d'addestramento
  si escludono da tutti e tre i modelli e si contano, anche nei blocchi che restano senza righe valutabili (questi blocchi
  restano fuori dalla statistica e dal bootstrap).
**G₃ = 1 − SSE(χ)/SSE(T)** (confronto diretto del § 7.3, primaria); **G₃′ = 1 − SSE(T + χ)/SSE(T)** (secondaria).
**Intervallo:** bootstrap sulle SSE appaiate dei blocchi occupati, rapporto delle somme, 2000 repliche, percentili 2,5 e
97,5 (descrittivo, a fit fissati); SSE(T) nulla → «n.d.»; repliche con SSE(T) nulla scartate e contate. SSE per blocco
salvate (`H5_BLOCKS.csv`). **Lettura** (G₃): «residui descritti meglio da χ che da T» se il limite inferiore > 0; «meglio da
T» se il limite superiore < 0; altrimenti «indeciso». G₃′: «χ aggiunge capacità predittiva a T» se il limite inferiore
> 0; «SSE fuori blocco maggiore aggiungendo χ» se il limite superiore < 0 — è una perdita predittiva compatibile col nullo
(nella prova a secco con tilt sintetici senza dipendenza accade nelle tre varianti `equal_weights` di MWO, DPD e
d sin α H, e negli stessi gruppi a pesi uguali; la risposta Φ d sin α H ha invece G₃′ positivo con intervallo che include
lo zero), senza implicazioni
sul segno fisico del quenching; altrimenti «indeciso». Fasi (salita Ṫ > 0, declino Ṫ < 0) descrittive.

**Ramo alternativo della nota (Φᵢ dᵢ sin αᵢ), secondario e descrittivo, solo MWO, senza legge di Joy:**
- y = dᵢ sin αᵢ Hᵢ, proxy firmato **per unità di flusso**, con il flusso come peso della SSE: è un confronto diverso da
  quello sulla risposta Φᵢ dᵢ sin αᵢ dell'eq. (21), dichiarato come tale;
- y = (Φᵢ/Φ̄) dᵢ sin αᵢ Hᵢ, la risposta dell'eq. (21) (scalata), a pesi uguali, solo nella configurazione primaria.

**Descrittivi:** pendenze di Joy per ciclo × emisfero sull'intero campione (pesata e non pesata); correlazioni di Pearson
e Spearman **non pesate** del residuo (rispetto alla legge di Joy non pesata dell'intero campione) con T e con χ_s.

## 4. Sensibilità (una alla volta)

Pesi uguali; tabella `ALL` al posto di `ISOLATED` (solo MWO: `WL_TILTS` esiste solo per gli isolati); sole regioni Hale
(MWO); era MDI (CR ≤ 2096); blocchi di 24 CR; **stessi gruppi e pesi uguali** per MWO e DPD (righe con entrambi i tilt), per
confrontare i due cataloghi. La sensibilità per epoca strumentale MWO è **non valutabile**: tutti i record del periodo comune
sono nell'epoca E8 (si registra nel riepilogo).

## 5. Limiti dichiarati

Copertura MWO rada nel 2005, 2008 e nel minimo 2008–2010; ciclo 24 solo fino a fine 2012; selezione dei gruppi misurabili
dipendente dall'attività (README del catalogo); tilt in luce bianca senza polarità; nessun legame fra gruppi ricorrenti
(nessuna famiglia); un solo ciclo completo nel periodo comune; dati già visti (§ 0). Kodaikanal non disponibile sul PC.

## 6. Codice, prodotti, ordine

- Script `scripts/eq8_h5_tilt_catalogues.py`: `selftest` (sintetico: residui rispetto a una legge di Joy nota, χ che
  spiega i residui dà G₃ > 0 e T che li spiega dà G₃ < 0, bootstrap per blocchi, unione per CR × emisfero, segno di
  Hale, ricevute), `freeze --approval` (ricevuta atomica ed esclusiva), `run` (una corsa), `dryrun --out` (tilt sintetici
  al posto di quelli osservati: le colonne dei tilt osservati non vengono lette (`usecols`); cartella nuova fuori da
  `results/`). Semi default_rng(37_720_000 + 100·k), intervallo
  **37_720_000–37_729_999** registrato in `docs/SEED_REGISTRY.md` al congelamento.
- Prodotti in `results/EQ8_HMI/H5_TILT_CATALOGUES/`: `H5_TABLE.csv` (una riga per misura × variante × fase),
  `H5_BLOCKS.csv` (SSE per blocco), `H5_JOY.csv`, `H5_SUMMARY.json` (con i conteggi delle unioni), ricevuta di corsa. Costo: secondi.
- Ordine: revisione di Codex fino ad ACCETTO → congelamento → corsa → riconteggio di Codex → sezione nel programma e riga D
  (§ 8.2 e test 3 sui cataloghi) rivista da Codex.
