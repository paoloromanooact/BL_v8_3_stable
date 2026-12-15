# Equazione (8), pilota P0 — abbinamento ARISE ↔ HARP sui soli metadati

Protocollo congelato il 15/12/2026 con il via di Gianluca («via»), dopo quattro giri di revisione con Codex
(MODIFICO ×3, ACCETTO; `reviews/REVISIONE_MUTUA_EQ8_20261215/`). Testo e codice di Claude. Richiesta di Gianluca (15/12): «poi passa al pilota di abbinamento ARISE
HMI», con revisione di Codex. Base: `literature/NOTE_LETTURA_20261214/CONTINUAZIONE_CLAUDE_EQ8_20261214.md` § 1.3 e la
scheda `WangJiangLuo_ARISE_v4.md`. Serve al § 6 dei protocolli C e C1: un confronto regione per regione fra la nostra
eᵢ e una eᵢ «ARISE» è sensato solo se la stessa regione si ritrova in modo affidabile, senza scelte guidate
dall'efficienza.

## 0. Domanda e limiti

- **Domanda.** Quante delle nostre HARP primarie (e quante delle 1938 regioni del campione R1 dell'eq. 8) si abbinano
  1:1, in modo netto e senza ambiguità, a una regione di ARISE v4.0, usando solo CR e posizione? Con che errore, stimato
  su un catalogo che ha la chiave HARP (Yeates 2020)? La copertura è bilanciata fra le fasi del ciclo?
- **Che cosa non fa.** Non confronta efficienze, Dᵢ, flussi o tilt. Non produce una risposta ε per R1/C2. Il confronto
  delle efficienze richiede un protocollo a parte (§ 7), scritto dopo l'esito di P0.
- **Stato di cecità.** Le nostre eᵢ sono note (fit della tappa B). I valori ARISE di Dᵢ, D_f, flussi, aree e posizioni
  delle polarità non sono stati analizzati. Il 15/12 sono state lette le sole intestazioni dei due file xlsx, e con esse
  la prima riga di dati (CR 1909, era MDI, fuori dal perimetro) di `database_remove_repeat_ARs.xlsx`. Per Yeates 2020
  il 15/12 sono state lette solo le colonne 1–5 (verifica della chiave, § 2).

## 1. Dati

| Fonte | File | Colonne lette da P0 |
|---|---|---|
| ARISE v4.0 (Zenodo 10.5281/zenodo.18830004; copia GitHub `v4.0`, SHA-256 tar `2e8a44b6…`) | `/storage/shared/gianluca/ARISE/…-4.0/database_remove_repeat_ARs.xlsx` (primario), `database_allARs.xlsx` (stadio) | `CR`, `Label`, `Lat(whole)`, `Lon(whole)` (colonne A, B, G, H) |
| Yeates 2020 (Dataverse 10.7910/DVN/1Z7YMT, file 4008403) | `/storage/shared/gianluca/YEATES2020/bmrsharps_evol.txt`, SHA-256 `483c078b1b7ff9b3ced58ba318d0b436764c3a164763f71770cd879ff03e6dd9` | colonne 1–5: SHARP, NOAA, CM time, Latitude, Carr-Longitude |
| Nostro catalogo | `results/P1/P1_SBL_CATALOG_BY_HARP.csv`, righe `role` ∈ {primary, both} | `HARPNUM`, `T_REC`, `key_CAR_ROT`, `key_CRLN_OBS`, `lat_mean_deg`, `lon_mean_stony`, `NOAA_AR`, `NOAA_ARS`, `family_id`, `family_rank`, `first_seen_on_disk`, `cycle` |
| Campione R1 | `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv` | `HARPNUM`, `T_REC` (solo appartenenza) |

Il lettore xlsx estrae dal file soltanto le colonne A, B, G, H (analisi XML del foglio, senza leggere le altre celle
nell'output). Le posizioni delle polarità sono escluse da entrambe le parti, perché implicano il tilt.

## 2. Chiave di Yeates (verificata il 15/12, solo metadati)

1090 regioni; la colonna «SHARP» è l'HARPNUM: 1066 sono nel nostro catalogo primario, il NOAA concorda in 1066 su 1066
(NOAA = 0 contato come concorde), le posizioni distano −0,4/+0,4° in latitudine e −0,7/+1,0° in longitudine
(5°–95° percentile). La data di Yeates coincide con il nostro T_REC o lo precede di un giorno (545 e 520 casi; 1 caso
+1): da spiegare, non incide sull'abbinamento per posizione.

## 3. Coordinate e distanza

- **Tempo di Carrington al passaggio al meridiano centrale.** Per una nostra HARP:
  X = `key_CAR_ROT` + 1 − (`key_CRLN_OBS` + `lon_mean_stony`)/360, senza modulo nella somma (`key_CAR_ROT` è il
  numero intero della rotazione del record, durante la quale la longitudine del meridiano centrale scende da 360 a 0;
  verificato: concorda con il CR frazionario dal T_REC entro 0,006 rotazioni); L = (`key_CRLN_OBS` +
  `lon_mean_stony`) mod 360. La rotazione sinottica è ⌊X⌋. Correzione di Codex del 15/12 (la bozza trattava
  `key_CAR_ROT` come frazionario).
- Per ARISE: X_A = CR + (1 − Lon/360), dove `CR` è la rotazione della sinottica e Lon la longitudine di Carrington del
  baricentro dell'intera regione. Per Yeates: L = Carr-Longitude; con c = CR frazionario a mezzogiorno UTC della data CM time
  (costanti CR_EPOCH_JD, CR_SYNODIC di `eq8_hmi_r1_prechecks.py`) e f = 1 − L/360, X = round(c − f) + f, cioè la
  rotazione che mette X più vicino alla data (regola unica, anche al bordo 0/360).
- **Distanza.** ΔL = 360·(X − X_A) (asse delle longitudini svolto: nessun problema al bordo 0/360 e fra rotazioni
  adiacenti); θ = angolo di cerchio massimo fra (lat, 0) e (lat_A, ΔL). Candidati solo con |ΔL| ≤ 30°.

## 4. Abbinamento

1. **Candidati.** Un arco HARP–ARISE esiste se θ ≤ θ_max. θ_max = **4°** (primario); sensibilità 3° e 6°.
2. **Classi dal numero di archi** (nessuna assegnazione a costo minimo: le sole coppie usate sono quelle senza
   alternative). Una HARP con due o più ARISE entro θ_max è **1:n**; una HARP il cui unico ARISE ha due o più HARP
   entro θ_max è **n:1** (tipico delle fusioni di ARISE); una HARP e un ARISE con un solo arco ciascuno, fra loro,
   formano una coppia **1:1**; senza archi: **senza corrispondente**. Gli ARISE seguono la stessa regola.
3. **Separazione.** Una coppia 1:1 è **netta** se il secondo candidato più vicino (entro la finestra di 30°) dista
   almeno θ₁ + 2° sia dal lato HARP (secondo ARISE più vicino) sia dal lato ARISE (seconda HARP più vicina);
   altrimenti è **ambigua**. L'analisi successiva usa solo le coppie nette.
4. **Fase 0 (calibrazione su Yeates).** Lo stesso abbinatore, con gli stessi parametri, fra Yeates (col. 3–5) e le
   nostre HARP primarie, ignorando la colonna SHARP. Poi si confronta con la chiave vera: errore = frazione delle coppie
   nette con HARP sbagliata; mancati = Yeates con HARP vera nel catalogo ma senza coppia netta. È una calibrazione dell'abbinatore fra due cataloghi costruiti sulle SHARP: non garantisce un limite inferiore dell'errore su ARISE, che segmenta in altro modo (Codex, 15/12).
5. **Perimetro ARISE.** CR 2097–2303 (HMI; ARISE v4.0 si ferma al 2303), nostre HARP con ⌊X⌋ nello stesso intervallo.

## 5. Stadio evolutivo (solo metadati)

- Per ogni coppia netta (solo per le nette): `family_rank`, `first_seen_on_disk`, ⌊X⌋ − ⌊X⌋ del primo passaggio della
  famiglia, calcolato sull'intero catalogo primario prima del filtro di perimetro.
- Passaggi rimossi: regioni di `database_allARs.xlsx` senza alcuna regione di `database_remove_repeat_ARs.xlsx` della
  stessa CR entro θ_max (la soglia del giro: 4°, 3° o 6°) (per posizione, non per `Label`, perché ARISE rinumera le etichette dopo rimozioni e fusioni).
- Per ogni ARISE netto: se un passaggio rimosso con CR = CR_ARISE ± 1 (vincolo esplicito) sta entro θ_max dalla stessa
  posizione, riportata di una rotazione, cioè una ripetizione o una regione «non completamente emersa».
- Distribuzione di `family_rank` fra coppie nette e HARP senza corrispondente.

## 6. Uscite e criterio di fattibilità (fissato prima)

**Uscite** in `results/EQ8_HMI/ARISE_P0/`: `MATCH_TABLE_HARP.csv` (una riga per HARP primaria del perimetro: classe,
θ₁, θ₂ dei due lati, ⌊X⌋, ARISE abbinato, stadio), `MATCH_TABLE_ARISE.csv` (una riga per ARISE del perimetro: classe,
θ₂), `YEATES_PHASE0.csv`, `MATCH_SUMMARY.json` (conteggi per classe e θ_max, copertura per strato). Una sola corsa: all'avvio lo script crea in modo esclusivo `RUN_STARTED_P0` e si ferma se esiste già o se c'è un
prodotto; una corsa interrotta lascia il segnale e la ripetizione richiede la decisione di Gianluca. A fine corsa `RUN_RECEIPT_P0.json` registra lo SHA-256 dei quattro prodotti e della ricevuta di congelamento, prima di aprire
qualunque altra colonna di ARISE.

**Strati per la copertura** (solo predittori HMI del campione R1, nessun SSN): terzili di T0 (ampiezza) e terzili di
R7 (tasso Ṫ con w = 7), dalle colonne `T0` e `R7` di `ROWS_R1_sqrt_masked.csv`, letti solo per le regioni R1 del
perimetro; in più emisfero e ciclo (24, 25).

**Fattibile** il confronto delle efficienze (§ 7) se, con θ_max = 4°:
- (a) fase 0: errore fra le coppie nette ≤ 5% (limite superiore Wilson 95% ≤ 8%);
- (b) le coppie nette coprono almeno il 50% delle regioni R1 del perimetro;
- (c) la copertura di (b) non differisce di più di 15 punti percentuali fra i terzili di R7, né fra i terzili di T0,
  né fra emisferi.

Il punto (c) conta per l'eq. 8: una copertura che dipende dal tasso o dall'ampiezza correlerebbe l'abbinamento con i
predittori della seconda formula. Le differenze fra cicli si riportano senza soglia.
Se (a)–(c) non valgono, si riporta «abbinamento non affidabile» e il confronto con ARISE si ferma; resta possibile il
solo confronto con Yeates (chiave HARP, ciclo 24).

## 7. Dopo P0 (non parte di P0)

Un protocollo separato fissa, prima di aprire le colonne ARISE: eᵢ^ARISE = σ_c · 8πR³·Dᵢ/(3Φ) (mappa) e
8πR³·Dᵢᴮ/(3Φ) (bipolo), Φ = F₊ + |F₋| (§ 1.2 della nota di prosecuzione), concordanza di rango e di segno con la
nostra eᵢ con bootstrap a blocchi per CR, e la stessa analisi su Yeates. D_f resta fuori (trasporto).

## 8. Ordine

1. Revisione di Codex di questa bozza e dello script `scripts/eq8_arise_match_p0.py` (selftest sintetico superato).
2. Selftest sintetico dell'abbinatore (conversione delle coordinate, classi, separazione, passaggi rimossi). Prova del
   codice a secco (`dry-run`, 15/12): corsa completa in una cartella temporanea creata e rimossa dallo script, stampate solo dimensioni e righe dei
   quattro prodotti (6554, 1633, 1091 e 412 righe), cartella cancellata senza leggere i contenuti.
3. Via di Gianluca, congelamento con ricevuta, corsa (secondi), riepilogo; poi revisione di Codex dell'esito.
