# Revisione di Claude della bozza Codex (`01_bozza_codex.md`)

La bozza Codex esiste ed è completa. Ho controllato i numeri principali direttamente sugli artefatti locali, in sola lettura. Il censimento B1 è corretto. In B2 la frase di apertura va riformulata: trascura l'effetto dell'angolo B₀ e il risalire del flusso al CR 2310. Codex ha anche ragione sulle date dei CR, mentre la bozza di Claude va corretta su questo punto.

## 1. Fatti verificati

**Censimento B1**
- **Totali:** 303 primari Nord nei CR 2285–2295, cioè 299 `primary` e 4 `both`, più 302 `control`. Il conteggio coincide con `CENSIMENTO_LOCALE.json`.
- **Come si assegnano CR ed emisfero:** il CR è `floor(key_CAR_ROT)` (`run_p1.py:104`). I controlli sono contati con il proprio CR.
- **Righe `both`:** due delle quattro cadono nei CR 2285 e 2290.

**Selezione**
- Le regole indicate da Codex coincidono con il codice (`select_records.py:18-36`): `QUALITY ∈ {0, 0x80}`, `USFLUX > 0`, minimo `|LON_FWT|` entro 30° per il primario. Il controllo è il massimo `USFLUX` entro 60°. A parità vince il record più antico.

**Strati della coorte** (conteggi ricontrollati sul catalogo)

| Strato | Conteggio |
|---|---:|
| `NOAA_NUM = 0` | 208 |
| `NOAA_NUM > 1` | 19 |
| `valid_bl = 0` | 145 |
| candidate ricomparse (`recurrence_of` non vuoto) | 17 |

**Bordi della finestra**
- Il primo primario della finestra è la HARP 11301, il 2 giugno 2024 alle 20:00. L'ultimo è la HARP 12976, il 28 marzo 2025 alle 05:00.
- Con le date di `T_REC` limitate a 1–2 giugno 2024 e 29–31 marzo 2025 si aggiungono 7 primari Nord dei CR 2284 e 2296. Il totale torna con 303 + 7 = 310. La ripartizione 2 + 5 è plausibile (HARP 11287 e 11315 il 1–2 giugno), ma non l'ho controllata riga per riga.
- `first_seen_on_disk` significa «LON_FWT del primo record > −60°» (`PROTOCOL_P1E_CANDIDATE_RECURRENCES.md:25-27`).

**Convenzioni**
- **Anti-Hale:** `hale_sign = −1` (`PROTOCOL_P1_SBL_SERIES.md:52-54`).
- **Tilt:** sin α > 0 se la following è a nord della leading (`geometry.py:100-119`). Quindi anti-Joy al Nord equivale a `sintilt < 0`, come scrive Codex.
- **Dipolo:** `d_axial_g` non dipende da Hale né dal ciclo (`PROTOCOL_P1_SBL_SERIES.md:56-59`).

**B2**
- **Copertura:** la tabella ha 216 righe HMI per soglia (CR 2097–2312), alle soglie 55, 60, 65 e 70°.
- **Valori Nord da 60° al polo:** CR 2303 −6,66, CR 2308 −4,67, CR 2309 −4,74 × 10²¹ Mx. Coincidono con quelli di Codex.
- **Calendario:** il centro del CR 2308 cade al 2026,174 e quello del CR 2309 al 2026,249 (`HEMISPHERIC_SERIES_BY_CR.csv`). Il passaggio fra i due cade intorno al 18–19 marzo, e il centro del CR 2312 intorno al 22 giugno.
- **Media sulla calotta:** POLFIL calcola la media aritmetica sui pixel con sin λ ≥ sin(soglia), su una griglia uniforme in sin λ. Questo equivale alla media pesata per cos λ, come dice Codex. Inoltre il flusso è area × media (`MDI_HMI_POLFIL_POLAR_FLUX.py:51-81`).
- **Serie H1:** usa la soglia 60° e arriva al CR 2312 (`H1_HEMISPHERIC.py:28`). `a_N` è uguale a Φ_Nord(60°).
- **PDF di Wang:** è la versione arXiv v2, datata 28 marzo 2026. L'abstract fa partire la simulazione dalla mappa HMI più recente e copre ottobre 2025–ottobre 2026. Il Nord vi «declina bruscamente fino a marzo 2026» a causa di regioni con polarità anomala.
- **Incertezze:** 0,059 G, 0,175 G e 0,185 G contro ±0,21 G, con lo scarto non spiegato. Coincide con la sintesi locale (`LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md:17-18`).
- **SFT:** `sft_dev_run.out` riporta `partial`, 19 coppie fatte e 5 mancanti (2735, 3845, 4383, 4549, 9519).

## 2. Rilievi da correggere, in ordine di importanza

1. **La frase di apertura di B2 non è neutra e trascura un fattore confondente.**
   - La bozza dice: «La serie locale mostra un indebolimento del flusso negativo … tra ottobre e marzo».
   - Sequenza completa Φ_Nord(60°), in 10²¹ Mx: CR 2303 −6,66 · 2304 −6,93 · 2305 −6,90 · 2306 −6,43 · 2307 −5,84 · 2308 −4,67 · 2309 −4,74 · **2310 −6,01** · 2311 −4,99 · 2312 −4,28.
   - L'andamento non è monotono: al CR 2310 il flusso torna vicino ai valori di ottobre.
   - Tra ottobre e marzo B₀ passa da circa +6° a circa −7°. Il polo Nord è quindi visto peggio, e la calotta da 60° al polo dei prodotti POLFIL dipende di più dal riempimento polare.
   - Correzione: riportare tutta la sequenza 2303–2312 in forma descrittiva, con l'avvertenza su B₀ e sul riempimento. Se esistono, citare anche le frazioni `north_valid_fraction` dell'output POLFIL per CR.
2. **Mancano le fasce già ricavabili tra i dati disponibili.**
   - Codex scrive giustamente che sopra 75° il contributo resta indistinto. Però sullo stesso prodotto le differenze di soglia danno già fasce 60–70°, 60–65° e 65–70° (per esempio Φ(60°) − Φ(70°)).
   - La fascia 60–70° è la più vicina a quella di Wang ed è probabilmente meno sensibile al riempimento polare. Va però dichiarata come approssimazione descrittiva, non equivalente alla 60–75°.
   - Per la 60–75° vera serve aggiungere la soglia 75° e rifare la riduzione sulle mappe. Questo va registrato tra i dati mancanti.
   - Di proposito non ho calcolato valori di fascia, per non anticipare il confronto prima del protocollo.
3. **Le definizioni usano colonne vietate dal disegno BQ e le classi vanno incrociate.**
   - `bq_design.py:22` vieta `sintilt`, `s_bl` e `d_axial_bal_g`. Codex propone `d_axial_bal_g` come sensibilità e `sintilt` per la classe anti-Joy, ma non menziona il divieto.
   - Va scritto che la classificazione si calcola solo dopo il congelamento. Va anche confermato se il divieto vale pure per B1.
   - Anti-Hale e anti-Joy vanno presentate come tabella 2 × 2, non come etichette sovrapposte. Per esempio, una regione anti-Hale con tilt normale e una anti-Hale anti-Joy danno segni opposti di `d_axial_g`.
   - Mancano due elementi: una fascia di tilt indefinito fissata in anticipo (la bozza di Claude propone |sin α| < sin 5°, con sensibilità a 0° e 10°) e la classe `cycle_state = AMBIGUOUS`, che rende indeterminato il segno Hale atteso.

## 3. Rilievi minori

- **Emisfero:** `hemisphere` deriva da `lat_mean_deg` misurata sulla maschera, non da `LAT_FWT` (`run_p1.py:105`). Le regioni vicine all'equatore (per esempio la HARP 11448, a circa 1,8°) vanno contate a parte.
- **Fonte degli zeri di incertezza:** `FINAL_COMPOSITE_HMI_SCALE_BY_CR.csv` contiene Φ_polare per entrambi gli emisferi, (N − S)/2, non la calotta Nord. Lo zero di incertezza HMI compare anche in `a_N_uncertainty_1e22Mx = 0.0` di H1, ed è la fonte giusta da citare per il Nord.
- **Possibile scambio numerico:** `a_S_1e22Mx` al CR 2303 vale −0,7206 × 10²² Mx (Sud, con la convenzione del Nord). Coincide per caso con −0,72 G di Wang, ma emisfero, grandezza e unità sono diversi. Conviene un avviso nella nota B2.
- **Righe `both`:** le due che ho ispezionato (HARP 11441 e 12234) sono unipolari (`NO_NEGATIVE`, `valid_bl = 0`). Vale la pena dirlo per il trattamento di queste righe.
- **Data del PDF:** l'intestazione dice «Draft version March 31, 2026», mentre arXiv v2 è del 28 marzo. È irrilevante, ma va citata una sola data.

## 4. Punti da confermare

- **Affermazioni sui metadati orari che non ho rifatto:**
  - la ripetizione completa della selezione;
  - il ritardo rispetto al primo record orario (mediana 2 g 23 h, massimo 8 g 8 h);
  - la HARP con un record orario il 27 maggio;
  - la ripartizione 2 + 5 dei bordi.
- **Conteggi per CR:** ho verificato solo i totali, non le singole righe della tabella.
- **Previsione nota prima di marzo:** quale versione era disponibile prima del mese bersaglio. La v1 è di dicembre 2025 secondo l'identificativo arXiv, ma non è presente in locale.
- **Passaggio da 0,185 a 0,21 G:** l'ho confrontato solo con la sintesi locale, non con le pagine del §3.1 del PDF.
- **Dati per la fascia 60–75°:** se sono disponibili in locale le mappe o l'output POLFIL per CR con la copertura per pixel. Il riscontro vieta ai revisori l'accesso alle mappe di verifica, quindi la decisione spetta a Claude o all'utente.

## 5. Divergenza con la bozza di Claude: Codex ha ragione

La bozza di Claude (§2, «Bordi») colloca l'inizio del CR 2285 verso il 6 maggio 2024 e la fine del CR 2295 verso il 2 marzo 2025. Da qui propone una sensibilità sui CR 2286–2296.

Il catalogo dice altro:
- i primari dei CR 2285–2295 vanno dal 2 giugno 2024 al 28 marzo 2025;
- dal `CRLN_OBS` della HARP 11441 stimo l'inizio del CR 2285 intorno al 2 giugno 2024;
- il centro del CR 2308 in H1 cade al 2026,174, coerente con questa stima.

Quindi i CR 2285–2295 coincidono con il periodo giugno 2024–marzo 2025 di Wang entro pochi giorni. Lo sfasamento di una rotazione viene probabilmente dal «+1» in `cr_of_jd` (`H1_HEMISPHERIC.py:36`).

Nel consolidamento delle 17:20 va eliminata la sensibilità 2286–2296. Al suo posto vanno usati i bordi ±1 CR e i 7 primari dei CR 2284 e 2296 identificati da Codex. Inoltre la definizione operativa del CR è `floor(key_CAR_ROT)` (`run_p1.py:104`), non la sola data `T_REC` citata dal protocollo.

Sui punti D1–D4 le due bozze concordano: ordine B1 → B2, parte SFT dopo la lettura del pilota, cinque coppie nella prima notte libera dal 5 dicembre, separazione tra diagnosi e attribuzione.

## Resoconto dei controlli eseguiti

- **File letti:**
  - documenti di lavoro: `PROGRAMMA.md`, `STATO_3_DIC_PER_CODEX.txt`, `RISCONTRO_CODEX_A_CLAUDE.md`, `CENSIMENTO_LOCALE.json`, `CONTROLLO_CODE.md`, `coordinamento.log`, `run.py`, `01_bozza_codex.md`, `01_bozza_claude.md`;
  - codice BL: `select_records.py`, `run_p1.py:60-149`, `geometry.py:80-129`;
  - protocolli BL: `PROTOCOL_P1E…md:12-27`, `PROTOCOL_P1_SBL_SERIES.md:50-61`;
  - codice MWO: `MDI_HMI_POLFIL_POLAR_FLUX.py:30-99`, `H1_HEMISPHERIC.py:1-60`;
  - fonti B2: pagina 1 del PDF di Wang.
- **Grep e conteggi sul catalogo P1:**
  - ruoli per CR e emisfero;
  - `NOAA_NUM`, `valid_bl` e `recurrence_of`;
  - primari ai bordi di calendario e date dei primi record.
- **Grep sulle serie MWO e SFT:**
  - righe 2303–2312 di `ALL_HEMISPHERIC_DATA_BY_CR.csv` e conteggio delle righe HMI a 60°;
  - intestazione e alcune righe di `FINAL_COMPOSITE_HMI_SCALE_BY_CR.csv` e di `HEMISPHERIC_SERIES_BY_CR.csv`;
  - `sft_dev_run.out`, `bq_design.py` e la sintesi bibliografica.
- **Non fatto:**
  - nessuna somma sulle risposte osservate e nessun calcolo di fasce di flusso;
  - nessun fit e nessuna simulazione;
  - nessun accesso a mappe, metadati orari, Git, credenziali o configurazioni;
  - nessun file scritto.
- **Connettori:** i connettori claude.ai Gmail e Google Drive vanno autorizzati nelle impostazioni dei connettori di claude.ai. Finché non lo sono restano non disponibili. Qui non servivano e non li ho usati.
