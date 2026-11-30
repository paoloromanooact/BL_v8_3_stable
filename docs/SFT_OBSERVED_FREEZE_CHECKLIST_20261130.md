# Pilota SFT osservativo — lista per congelare il §4 e il manifest degli input (30 novembre 2026)

Claude, per Codex e per l'utente. Confronto fra il §4 di `docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md` e le verifiche
del 30 novembre (solo metadati: keys.json e header, nessun pixel). L'estrazione delle 18 coppie per cella e lo split
sviluppo/verifica sul bacino HMI si eseguono **dopo** il congelamento: `scripts/sft_observed_sample.py` li rifiuta
senza ricevuta.

## A. Verificato oggi, da trascrivere nel §1/§4

1. **Coppie di partenza.** Coppie primario/controllo del catalogo P1 (`results/P1/P1_SBL_CATALOG_BY_HARP.csv`) con
   `valid_bl` = 1 e `family_rank` = 0 al primario, prima di qualunque filtro sul tempo: 3749 coppie.
2. **Tempo osservato.**
   - T_OBS viene dai keys.json: i FITS non contengono T_OBS (verificato). È in TAI; l'intervallo si calcola in
     secondi, senza conversione in UTC. Il file si identifica dal T_REC (nome di download_records).
   - dt(T_OBS) − dt(T_REC) è compreso fra −1 e +1 s.
   - Esito in `reviews/SFT_OBSERVED_TOBS_20261130/` (3c85921).
3. **Header.**
   - 0 keys.json mancanti, 0 discordanze con il catalogo (T_REC, HARPNUM, NOAA_NUM).
   - 23 keys.json presenti in due collezioni, **tutti identici byte per byte**: usati e dichiarati in DUPLICATES.csv.
4. **Bacino temporale** (1 ≤ dt ≤ 4,5 giorni, classi 1–3 e 3–4,5 con l'estremo inferiore incluso, × molteplicità
   NOAA del primario): da 1023 coppie con T_REC a **1020 con T_OBS**.

   | Cella | T_REC | T_OBS |
   |---|---|---|
   | 1–3 g, un NOAA | 150 | 152 |
   | 1–3 g, altro/ignoto | 147 | 147 |
   | 3–4,5 g, un NOAA | 447 | 443 |
   | 3–4,5 g, altro/ignoto | 279 | 278 |

   - Uscite per tempo: 536, 6500, 7966. Avevano esattamente 4,5 g nominali e superano il limite di 1 s.
   - Cambi di cella: 5949 e 6006, da esattamente 3,0 g a 3 g − 1 s, quindi passano a 1–3 g (un NOAA).
   - Nessuna entrata; 265 coppie senza NOAA nel bacino T_OBS (flag `noaa_absent`).
5. **Fattibilità geometrica delle celle corte**, solo header, regole di `sft_observed_feasibility.py` v2, ciascun
   bacino con il margine del proprio intervallo: con T_REC 22 / 19 (riproduce il §1), con T_OBS **23 / 19**. Entrambe
   le celle raggiungono 18.

## B. In attesa della coda (dopo il confronto 500/1000 particelle)

- Fattibilità delle **celle lunghe**: 726 coppie con T_REC e 721 con T_OBS, ciascun bacino con il margine del proprio
  intervallo (`--all-cells-geometry`, uscita in `reviews/SFT_OBSERVED_TOBS_ALLCELLS_20261130/`).
- Conteggi finali delle quattro celle.
- **Bacino eleggibile** `ELIGIBLE_POOL.csv`, cioè le coppie del bacino T_OBS fattibili al proprio dt, con il suo SHA-256.

## C. Regole del §4 da fissare nel testo

1. **Intervallo:** T_OBS (TAI) dai keys.json; estremi 1 e 4,5 g inclusi; classe 1–3 se dt < 3 g. Ai confini esatti vale
   la regola: le uscite e i cambi di cella per ±1 s sono effetti della regola, non eccezioni.
2. **Copie dei keys.json:** una sola copia, oppure più copie identiche byte per byte (usate e dichiarate). Copie che
   differiscono significano header mancante, senza precedenze fra collezioni. Le collezioni sono
   `data/sharp/{fits, fits_p3, test_20240508}`.
3. **Fattibilità:** criterio del §4 con il margine calcolato sul dt T_OBS di ciascuna coppia; il bacino eleggibile è
   l'intersezione fra bacino temporale T_OBS e fattibilità.
4. **Molteplicità:** `NOAA_NUM` del primario dal catalogo ("un NOAA" se = 1), con il flag NOAA assente.
5. **Estrazione:** ordine canonico HARPNUM; permutazione `default_rng(36_200_000)` dell'intero bacino eleggibile; le
   prime 18 per cella. Una cella con meno di 18 si prende intera e si dichiara. Pesi N/n.
6. **Grafo e split:**
   - assegnazione provvisoria con `default_rng(36_200_001)` per cella, le prime ⌊n/3⌋ allo sviluppo;
   - archi per la stessa famiglia P1e (`family_id` del primario) oppure per finestre [T_OBS primario, T_OBS
     controllo] che si intersecano **e** impronte a t₀ che si intersecano (longitudini con raccordo 0/360);
   - impronta = estensione dei centri dei pixel della patch CEA del primario, dall'adattatore WCS condiviso, sul ramo
     della patch;
   - ogni componente va dalla parte provvisoria della sua HARP con HARPNUM minimo.

## D. Manifest degli input (SHA-256 nella ricevuta)

- Testo del protocollo (bozza §1–§4 al congelamento).
- Catalogo P1 `results/P1/P1_SBL_CATALOG_BY_HARP.csv`.
- **Elenco dei keys.json** del primario e del controllo di ogni coppia del bacino eleggibile, con percorso e SHA-256
  (per i doppioni, tutti i percorsi). Nessun file di pixel.
- `ELIGIBLE_POOL.csv`, `PAIRS.csv`, `DUPLICATES.csv` e i conteggi delle celle (prodotti della verifica, con META).
- Codice:
  - `scripts/sft_observed_tobs_check.py`, `scripts/sft_observed_feasibility.py`, `scripts/sft_observed_sample.py`;
  - `scripts/sft_observed_pilot.py` (draw, split);
  - `python/sharpbl/geometry.py` (WCS), `python/sharpbl/download_records.py` (nomi), `python/sharpbl/sft_core.py`
    (legge di rotazione nel margine).
- Semi 36_200_000 e 36_200_001 (registro dei semi); commit di congelamento antenato della corsa; dichiarazione di
  non cecità.

## E. Prodotti del campionamento (salvati prima di aprire qualunque mappa del campione)

- `SAMPLE.csv`: HARPNUM, T_REC e T_OBS di primario e controllo, dt, cella, N e n della cella, peso, rango di
  permutazione, rango di split, parte provvisoria, componente, parte finale.
- `FOOTPRINTS.csv`: per HARP, estensione dell'impronta a t₀ (lat/lon), ramo, finestra temporale.
- `COMPONENTS.csv`: membri, HARP guida, parte.
- `EDGES.csv`: coppie collegate con il motivo dell'arco (`family`, `time_space` o entrambi). Fatto il 30/11, con il
  controllo che le componenti ricostruite dagli archi salvati coincidano con quelle dello split.
- `CELLS.csv`: n, N, celle prese intere, conteggi sviluppo/verifica per cella.
- `META.json`: SHA degli input e del codice, semi, versione, SHA della ricevuta.

**Codice completato il 30/11 e provato solo su sintetici** (selftest 9/9,
`reviews/SFT_OBSERVED_SAMPLE_PREP_20261130/`):
- **Ramo `--pool`** di `sft_observed_sample.py`. Esegue l'estrazione solo con la ricevuta
  `docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json`, che contiene:
  - sha256 del protocollo, catalog_sha256, eligible_pool_sha256, keys_manifest_sha256;
  - code_sha256 per gli script del manifest;
  - freeze_commit antenato di HEAD con lo stesso testo; not_blind.

  Ogni keys.json del bacino deve risultare nel manifest con lo stesso SHA. L'albero deve essere pulito e l'uscita
  assente. I prodotti si scrivono in modo atomico, con lo SHA della ricevuta nel META.
- **Riconteggio indipendente** `scripts/sft_observed_sample_recount.py`. Con codice proprio ricostruisce estrazione,
  impronte, archi con motivo, componenti, split provvisorio e finale; controlla anche gli hash dei prodotti e del
  bacino.
- **Prove di rifiuto superate:** bacino cambiato, keys.json cambiato, campo della ricevuta mancante, uscita
  esistente; per il riconteggio, un arco tolto e una parte dello split spostata.
- **Manifest dei keys.json:** lo scrive `sft_observed_tobs_check.py --all-cells-geometry` (KEYS_MANIFEST.csv: percorso,
  SHA, uso o copia identica).

## Correzioni dopo la revisione Codex di d2a385a (30 novembre)

- Testo dello split al §4: **una sola** permutazione `default_rng(36_200_001)` dell'intero campione estratto, in ordine
  per HARPNUM; in ogni cella le prime ⌊n/3⌋ per quel rango vanno nello sviluppo (il codice faceva già così; il testo
  diceva "per cella").
- Probabilità di assegnazione salvate: `p_development` per HARP (⌊n/3⌋/n della cella della HARP con HARPNUM minimo
  della componente) in SAMPLE.csv e COMPONENTS.csv; `p_development_cell` e la quota realizzata `share_development`
  per cella in CELLS.csv.
- `scripts/sft_observed_sample_recount.py` riconta CELLS.csv cella per cella (N, n, sviluppo, verifica, presa
  interamente, entrambe le probabilità) e le probabilità per HARP; aggiunta una prova di manomissione (selftest 10/10).
- Manifest rigenerato: `reviews/SFT_OBSERVED_FREEZE_MANIFEST_20261130_R2/` (SHA del protocollo 841984d7…); il primo
  resta come storico.
