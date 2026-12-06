# B1 — Bozza Claude (3 dicembre 2026, consegna delle 15:20)

**Stato:** bozza non congelata. Non contiene fit, simulazioni né somme sulle risposte osservate (d_axial_g, S_BL, tilt). Il catalogo P1 l'ho letto solo nelle intestazioni e nelle definizioni. La parte SFT dipende dalla lettura del pilota mappa–bipolo, prevista per il 4/12 mattina. Il congelamento richiede il via dell'utente.

## 1. Domanda e quantità

La domanda è quanto pesano le regioni HMI del Nord, e in particolare quelle orientate in modo anomalo, nel campo polare Nord debole del 2025–26 descritto da Wang 2026 (arXiv:2512.17359).

Le due quantità restano separate in tutto il documento:
- **(a) Diagnosi:** la somma dei dipoli assiali iniziali `d_axial_g` (in G, dipolo geografico con il Nord positivo) per classe. Serve solo come diagnosi. Wang mostra che lo stesso dipolo può corrispondere a campi polari diversi (Flow 1 contro Flow 2, scarto di circa ±3–4 G dal 2023, valore letto dalla figura).
- **(b) Attribuzione:** il campo polare all'epoca t₁ prodotto dal trasporto SFT di ciascuna coorte, più il fondo iniziale trasportato. Il confronto si fa con la stessa serie HMI.

Il ciclo 25 costruisce un D geografico negativo: Nord negativo, Sud positivo (Wang: Nord −1,7 → −0,72 G; Sud +1,96 G). Il «surge» positivo N1 di Wang corrisponde quindi a contributi con `d_axial_g` > 0 delle regioni del ciclo 25.

## 2. Coorti

| Coorte | Definizione | Ruolo |
|---|---|---|
| **F – fondo** | Campo presente sulla mappa iniziale a t₀ (inizio del CR 2285) | Termine di fondo trasportato senza nuove sorgenti |
| **W – finestra** | HARP Nord con record primario (`role` ∈ {primary, both}), CR 2285–2295 calcolato da `T_REC` | Coorte principale: **303 record** (299 primary + 4 both) secondo `CENSIMENTO_LOCALE.json` |
| **P – dopo la finestra** | Record primari Nord dei CR 2296–2316 | Sorgenti successive fino a t₁, attribuite a parte |
| **S – Sud** | Record primari Sud degli stessi CR | Termine separato: le regioni a bassa latitudine del Sud agiscono sul Nord attraverso la cancellazione all'equatore |
| **R – residuo** | Valore osservato meno la somma del modello | Comprende il flusso non coperto dalle HARP e gli errori di trasporto |

**Significato delle date (punto D2).** `PROTOCOL_P1_SBL_SERIES.md:111` dice: «CR dalla data T_REC del record primario». Il record primario è quello vicino al meridiano centrale (`EXPLORATORY_RESULTS.md:149–150`, |lon| mediano 0,2°). La colonna CR indica quindi il **passaggio al meridiano centrale, non l'emergenza**. Nessuna colonna di P1 contiene la data di emergenza. `first_seen_on_disk` vale 1 solo se la longitudine alla prima osservazione è > −60° (`run_p1.py:92`): è un indizio, non una data. Propongo di dichiarare la finestra come «CR 2285–2295 al passaggio al meridiano centrale del record primario» e di non parlare di emergenza.

**Bordi (calcolo mio, approssimato, da verificare su una tabella ufficiale dei CR).** Con JD₀ = 2398140,23 e un periodo di 27,2753 d, il CR 2285 inizia verso il 6 maggio 2024 e il CR 2295 finisce verso il 2 marzo 2025. Il periodo di Wang (giugno 2024 – marzo 2025) corrisponde meglio ai CR 2286–2296. Propongo:
- confermare 2285–2295 come censimento primario, come da programma;
- aggiungere una sensibilità sui CR 2286–2296;
- riportare a parte le regioni del CR 2285 e del CR 2296.

**Selezione dentro W (solo con metadati):**
- `valid_bl` = 1, con conteggio degli esclusi;
- `family_rank` = 0 per l'iniezione SFT. Nell'SFT una ricomparsa iniettata come flusso nuovo **conterebbe due volte lo stesso flusso**: è il rilievo più importante per (b). Per la sola diagnosi (a) si riportano entrambe le varianti;
- strati da riportare: `cycle_state` (AMBIGUOUS a parte), `NOAA_NUM` (0, 1, >1), `first_seen_on_disk`;
- i 4 record `both` hanno un solo record, che vale sia da primario sia da controllo.

## 3. Definizioni da fissare prima del calcolo

- **Anti-Hale:** `hale_sign` = −1, cioè polarità precedente opposta a `expected_leading_sign` per il ciclo assegnato. La convenzione dei segni va verificata in `measure.py:120–136`, che non ho letto. Le regioni con `cycle_state` = AMBIGUOUS vanno in una classe «Hale indeterminato», perché il segno atteso dipende dal ciclo.
- **Anti-Joy:** regione Hale con tilt orientato al contrario, cioè `sintilt` di segno opposto a quello della legge di Joy per l'emisfero Nord.
- **Banda indeterminata:** |sin α| < sin 5° si classifica come «indeterminato» e non come anomalo. La soglia va fissata prima del calcolo, con sensibilità a 0° e a 10°.
- **Classi esclusive:** normale, anti-Hale, anti-Joy, indeterminato, Hale indeterminato, non valido.
- **Attenzione:** `sintilt`, `s_bl` e `d_axial_bal_g` sono colonne vietate in `bq_design.py:22`. La classificazione usa variabili di risposta, quindi si calcola solo dopo il congelamento.
- **Misura della calotta:**
  - principale: media areale di B_r pesata per cos λ su 60–75° N, come l'eq. 4 di Wang, per comparabilità con B2;
  - secondaria: flusso netto sopra 60° N, la grandezza delle serie MWO.
  - L'SFT globale permette entrambe le misure.
- **Serie osservata:** il repository MWO in sola lettura contiene serie per CR fino a 2312: `results/calibration/HEMISPHERIC_SERIES_BY_CR.csv` (colonne `a_N_1e22Mx`, `a_N_uncertainty_1e22Mx`) e `FINAL_COMPOSITE_HMI_SCALE_BY_CR.csv` (colonna `latitude_deg`, flusso in 10²² Mx). Sono **flussi di calotta in Mx, non medie in G sulla banda 60–75°**. Il significato esatto di `a_N` e il taglio di latitudine vanno confermati; la verifica spetta a Codex per B2. Per B1 il confronto va fatto con la stessa grandezza calcolata sull'SFT.
- **Unità:** B in G (Mx cm⁻²), Φ in Mx, D in G. Il fattore HMI → MDI (1,36–1,4) **non** si applica.

## 4. Fondo iniziale

- **Mappa a t₀:** mappa sinottica HMI con i poli riempiti, al CR 2284 o all'inizio del CR 2285. **Non ho verificato che sia disponibile in locale.**
- **Fondo trasportato:** B_F(t) è l'evoluzione della mappa a t₀ con lo stesso trasporto e senza sorgenti. Comprende tutte le regioni precedenti alla finestra.
- **Decadimento:** Wang non usa un termine di decadimento, quindi il fondo persiste. Sensibilità con τ = 5 anni, 10 anni e ∞, come al punto 5 dello studio bibliografico.
- **Polo Nord:** il riempimento è sensibile all'angolo B₀ (polo Nord visibile intorno a settembre). Il fondo eredita questa incertezza, che va dichiarata.

## 5. Bilancio del trasporto

**Linearità.** L'SFT è lineare in B. Il bilancio ha quindi questa forma:

B_cap(t₁) = B_F(t₁) + Σ_classi ΔB_W,c(t₁) + ΔB_P(t₁) + ΔB_S(t₁) [+ R osservato]

Ogni termine è una corsa con campo iniziale nullo e solo la propria sorgente; il fondo è una corsa senza sorgenti. Controllo di chiusura: la somma delle corse separate deve coincidere con la corsa unica entro la tolleranza numerica. L'attribuzione così non dipende dall'ordine dei termini.

**Iniezione:**
- istante: `T_REC` del record primario;
- forma (mappa, bipolo, bilanciata o grezza): si sceglie **dopo il pilota mappa–bipolo**. Le varianti `raw`, `p1_source` e `balanced` sono già nel dev run;
- flusso preesistente: incluso e dichiarato, come in P1 (`PROTOCOL_SFT_MAP_BIPOLE_PILOT_DRAFT.md:94`).

**Trasporto:**
- i quattro trasporti del dev run: η ∈ {350; 466,8} km²/s, du ∈ {0,025; 0,041} km/s. Riferimento η = 466,8, du = 0,025, p = 2,33 (META.json);
- sensibilità aggiuntiva con il modello di Wang: η = 450, Flow 1 con u₀ = 13 m/s;
- il **significato di `du_kms` va verificato** prima di confrontarlo con u₀.

**Limite tecnico.** Le colonne di MAIN.csv (`area_C`, `t1_pixels_outside_box`, `unsigned_flux_outside_box_t1_rel`) indicano che il dev run lavora su **riquadri locali**. B1 richiede invece un trasporto **globale fino ai poli** su circa 1,5–2,5 anni. Va verificato se `sft_core.py` supporta il dominio globale, perché da questo dipende la fattibilità di (b).

**Incertezze:**
- bootstrap sulle regioni all'interno di ogni classe (nuovo seme, da registrare);
- dispersione fra i quattro trasporti;
- σ della serie HMI.

**Epoca t₁:** marzo 2026, per allinearsi a B2, più la serie completa fino al CR 2312.

## 6. Bordi e distorsioni di selezione (da verificare a parte)

1. **Passaggio al meridiano centrale o emergenza:**
   - le regioni emerse sul disco precedono T_REC di circa una settimana;
   - con `first_seen_on_disk` = 0 la regione è misurata già evoluta, con flusso in parte disperso.
2. **Ricomparse:** con `family_rank` > 0 la stessa regione viene conteggiata due volte (vedi §2).
3. **Bordi della finestra:** spostamento di ±1 CR e regioni a cavallo di due CR.
4. **Emisfero:** si assegna dal segno di λ (`PROTOCOL_P1_SBL_SERIES.md:111`); le regioni a cavallo dell'equatore vanno contate a parte.
5. **Flusso fuori dalle HARP:** finisce nel residuo R e non nelle classi.
6. **Sud:** le regioni anomale del Sud vicine all'equatore possono influire sul Nord.

## 7. Limiti

- Il dev run è parziale: 19 coppie su 24. La convergenza ha 31 casi superati su 57 (`convergence_passes` 31 su `convergence_ok` 57). Al controllo precedente (10 coppie, 30 casi) i fallimenti riguardavano tilt, separazione e baricentri, non D, flussi o L2. Il trasporto non è validato sulle coppie riservate.
- Le regioni anomale non sono identificate da Wang, quindi manca un confronto diretto regione per regione.
- La banda 60–75° in G non è disponibile nelle serie MWO che ho visto.
- L'attribuzione vale solo dentro il modello: R contiene tutto ciò che il modello non spiega.

## 8. Inventario dei 19 prodotti SFT (`BL_wt_sft/reviews/SFT_DEV_RUN_20261201/`)

**File della cartella:** `META.json`, `MAIN.csv`, `CONVERGENCE.csv`, `TIMING.csv`, `progress.log`, `PAIRS/<HARP>.json` (19 file).

**META.json:**
- status `partial`, set `development`;
- `config_sha256` 0cb72361…;
- `receipt_sha256` 8c9e8403…, `sample_meta_sha256` 8db559e5…;
- hash di 6 file di codice e di 3 prodotti;
- `boundary_passes` 57 su 57; `convergence_passes` 31 su 57;
- mancano le coppie 2735, 3845, 4383, 4549, 9519.

| HARP | sha256 (prefisso) | Durata totale (h) | RSS max (MB) | Sessione |
|---|---|---|---|---|
| 384 | d8d050b6 | 2,94 | 6701 | notte 2→3 |
| 833 | 7efc92af | 3,41 | 6731 | notte 2→3 |
| 1641 | e3708386 | 0,27 | 1607 | notte 1→2 |
| 2109 | 2a2b0284 | 2,07 | 4029 | notte 1→2 |
| 3012 | f872b1c4 | 1,37 | 3129 | notte 1→2 |
| 3291 | 14738e3e | 3,71 | 8060 | notte 2→3 |
| 4131 | b55991ac | 1,17 | 2238 | **giorno 2/12** |
| 4580 | 6010071a | 10,61 | 12747 | notte 1→2 |
| 4888 | 657d9e21 | 3,03 | 6752 | notte 2→3 |
| 5944 | 4af113c5 | 1,67 | 4472 | notte 1→2 |
| 7602 | f59dfd79 | 2,35 | 4005 | notte 1→2 |
| 9200 | 9e9b7a48 | 0,82 | 2470 | notte 1→2 |
| 9220 | 22c7905b | 0,30 | 1611 | **giorno 2/12** (tentativo notturno interrotto alle 09:00, nulla salvato) |
| 9904 | 1f9e268d | 1,51 | 3449 | notte 1→2 |
| 10358 | 670205e0 | 0,89 | 2200 | **giorno 2/12** |
| 10466 | 9d043741 | 1,58 | 3243 | **giorno 2/12** |
| 10558 | 0af9e832 | 0,88 | 2685 | notte 2→3 (fine dedotta, intorno alle 07:59) |
| 12341 | 162e4168 | 0,28 | 1482 | notte 1→2 |
| 13009 | 854e320c | 1,70 | 3488 | notte 1→2 |

Le coppie salvate sono 10 + 4 + 5 = 19. La durata totale dei processi è circa 146 000 s, cioè 40,6 h.

**Rilievi sull'inventario:**
1. **Corsa diurna non documentata nella consegna.**
   - `progress.log` (righe 37–45) e `QUEUE_20261202/sft_dev_day.log` registrano una sessione il 2/12 dalle 15:12 alle 17:16 con 4 coppie, con la stessa configurazione 0cb72361.
   - Lo STATO del 3/12 riporta «10 coppie su 24» per la notte 1→2 senza citare la sessione diurna.
   - Nessuno script di avvio della sessione diurna è archiviato nella cartella.
   - Le notti di sviluppo erano concordate come «esclusive»: va chiarito chi ha avviato la sessione e con quale autorizzazione.
2. **Doppio armamento.** `QUEUE_20261202/sft_dev_night.log` contiene due righe «armed» (09:18:43 e 09:18:51) ma un solo avvio alle 18:00. Probabilmente una sola istanza è sopravvissuta: da confermare.
3. **Coppie mancanti.** Le 5 coppie sono state saltate per mancanza di tempo in entrambe le notti (`skip_time`, righe 8–12 e 55–59). Sono probabilmente le più pesanti. La notte 2→3 ha girato in pratica con un solo processo per il vincolo di memoria (`--mem-gb 5.8`). Per la notte libera dal 5/12 servono le stime dello script, che non ho letto, e la regola del margine 1,3–2,5×.
4. Non ho letto `progress.log` oltre la riga 60.

**Le altre cartelle:**
- `QUEUE_20261201/`: `sft_dev_night.sh`, `sft_dev_run.out` (10 coppie, convergenza 17 su 30), `sft_dev_night.log` (fine 09:00:01, codice 0);
- `QUEUE_20261202/`: `sft_dev_night2.sh`, `sft_dev_day.log`, `sft_dev_run.out` (19 coppie), `sft_dev_night.log`.

## 9. Proposta di archiviazione con verifica di integrità (la esegue Claude, non in questa sessione)

1. **Prima:**
   - nessun processo `sft_observed_dev_run.py` attivo;
   - spazio libero e dimensione delle cartelle misurati.
2. **Elenco di partenza:** sha256 di ogni file nelle tre cartelle (`find -type f | sort`) in `MANIFEST_SOURCE.sha256`.
3. **Verifica contro META.json:**
   - i 3 `products_sha256` contro MAIN, CONVERGENCE e TIMING;
   - i 19 `pairs_sha256` contro `PAIRS/<n>.json`. Se non coincidono, prima di dichiarare un errore va controllato come lo script calcola l'hash, che potrebbe riguardare il contenuto canonico;
   - i 6 hash di codice contro i file del worktree al commit f0edd38;
   - `receipt_sha256` e `sample_meta_sha256` contro i file corrispondenti, ancora da individuare.
4. **Copia, non spostamento,** negli stessi percorsi relativi del repository principale (`reviews/…`). **Il worktree resta intatto:** la ripresa delle 5 coppie legge le coppie già salvate in `OUT`.
5. **Controllo d'arrivo:** nuovo elenco degli hash alla destinazione e `diff` con quello di partenza, che deve essere vuoto.
6. **README di archivio:**
   - stato parziale 19 su 24;
   - sessione diurna del 2/12 e doppio armamento;
   - comando e configurazione;
   - elenco delle coppie mancanti.
7. **Commit nel repository principale** (Claude), con l'elenco degli hash nel commit.
8. **Dopo le 5 coppie:** seconda archiviazione e verifica che gli hash delle 19 coppie già archiviate siano invariati.

## 10. Posizione sui punti D1–D4 (per la revisione)

- **D1:** d'accordo con B1 → B2. La parte SFT di B1 si legge dopo il pilota.
- **D2:** finestra in CR al passaggio al meridiano centrale, con sensibilità 2286–2296. Niente «emergenza».
- **D3:** le 5 coppie vanno dopo la lettura del pilota, nella prima notte libera dal 5/12. La notte 4→5 è occupata da A3.
- **D4:** nessuna obiezione alla separazione fra diagnosi e attribuzione. Aggiungo l'obbligo della chiusura lineare e della corsa separata del fondo.

## Resoconto dei controlli realmente eseguiti

**File letti:**
- `PROGRAMMA.md`, `STATO_3_DIC_PER_CODEX.txt`, `META.json`;
- `CENSIMENTO_LOCALE.json`, `CONTROLLO_CODE.md`, `coordinamento.log`, `run.py`;
- intestazione di `P1_SBL_CATALOG_BY_HARP.csv`;
- `LITERATURE_STUDY_POLAR_SFT_SCALING_20261202.md`, `MEMORIA_BL_CAMPO_POLARE_20261202.txt`;
- `PROTOCOL_P1_SBL_SERIES.md` righe 90–119, `EXPLORATORY_RESULTS.md` righe 140–159, `run_p1.py` righe 60–99;
- `PROTOCOL_SFT_MAP_BIPOLE_PILOT_DRAFT.md` righe 55–99;
- `TIMING.csv`, `progress.log` righe 1–60, intestazione e prima riga di `MAIN.csv` (dati di sviluppo, non usati);
- i log, gli script e gli output in `QUEUE_20261201/` e `QUEUE_20261202/`;
- le intestazioni di due serie MWO.

**Ricerche:** grep delle definizioni nel repository BL e ricerca dei file con il CR 2312 in MWO/results.

**Non fatto:**
- nessuna somma sulle risposte e nessun calcolo di hash;
- nessuna lettura di `measure.py:120–136` né di `sft_core.py`;
- nessuna verifica delle date dei CR su una tabella ufficiale;
- nessuna verifica della mappa iniziale.

La bozza Codex era vuota quando l'ho controllata e non l'ho usata. Ho usato solo file locali e non ho usato i connettori claude.ai. I connettori Gmail e Google Drive risultano da autorizzare nelle impostazioni di claude.ai, ma qui non servono.
