# BL–HMI · Consegna Codex consolidata del 3 dicembre 2026

**B1.** Il censimento riproduce **303 record primari Nord, uno per HARP distinta**, nei CR 2285–2295. La finestra è definita dal record selezionato vicino al meridiano centrale. L’attribuzione del campo polare richiede il trasporto SFT e un bilancio con fondo iniziale esplicito.

**B2.** Il valore pubblicato da Wang, Jiang e Luo è **−0,72 ± 0,21 G intorno a marzo 2026**, come media areale del campo radiale tra 60° e 75° Nord. Le tabelle locali consultate danno il flusso di calotte da diverse soglie fino al polo. Il confronto quantitativo resta aperto. [Wang et al., §§3.1–3.3, fig. 4 e tab. 1](/home/gianluca/BL_v8_3_stable/literature/pdf/2512.17359.pdf) · [Tabella emisferica HMI](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/S1/05_CONTROLLI_EMISFERICI/MWO_MDI_HMI/TABLES/ALL_HEMISPHERIC_DATA_BY_CR.csv)

## B1 · Censimento, bordi e attribuzione

| CR | `primary` | `both` | Primari totali |
|---:|---:|---:|---:|
| 2285 | 30 | 1 | 31 |
| 2286 | 26 | 0 | 26 |
| 2287 | 23 | 0 | 23 |
| 2288 | 33 | 0 | 33 |
| 2289 | 32 | 0 | 32 |
| 2290 | 25 | 1 | 26 |
| 2291 | 26 | 1 | 27 |
| 2292 | 28 | 1 | 29 |
| 2293 | 24 | 0 | 24 |
| 2294 | 25 | 0 | 25 |
| 2295 | 27 | 0 | 27 |
| **Totale** | **299** | **4** | **303** |

- **Selezione.** Il codice assegna `CR = floor(key_CAR_ROT)` ed emisfero dal segno della latitudine media misurata sulla maschera. Ho ricalcolato dai metadati orari tutti i 303 primari e le quattro coincidenze `both`. I candidati hanno `QUALITY ∈ {0, 0x80}` e `USFLUX > 0`. Per il primario si minimizza `|LON_FWT|` entro 30°, per il controllo si massimizza `USFLUX` entro 60°. A parità prevale il record più antico. Le 302 righe `control` nella stessa finestra sono contate con il proprio CR, fuori dal totale dei primari. Delle quattro `both`, le HARP 11441 e 12234 hanno `valid_bl = 0` e `NO_NEGATIVE`, mentre 12292 e 12421 hanno `valid_bl = 1`. [Catalogo P1](/home/gianluca/BL_v8_3_stable/results/P1/P1_SBL_CATALOG_BY_HARP.csv) · [Costruzione del catalogo](/home/gianluca/BL_v8_3_stable/python/sharpbl/run_p1.py:104) · [Selezione dei record](/home/gianluca/BL_v8_3_stable/python/sharpbl/select_records.py:29)
- **Significato delle date.** `T_REC` è l’istante TAI della misura selezionata. Preciso un dato della bozza. Rispetto alla prima riga oraria disponibile, il ritardo ha mediana **95 ore** e massimo **221 ore**. Limitando il primo record alle righe con `LON_FWT` finita si ottengono le **71 e 200 ore** della bozza. La prima riga con longitudine finita della HARP 11301 è del 27 maggio 2024 alle 23:00 TAI. `first_seen_on_disk` indica che la prima longitudine disponibile supera −60°. Per delimitare una coorte per emergenza fisica serve un criterio osservativo distinto. [Metadati orari SHARP](/home/gianluca/BL_v8_3_stable/data/sharp/metadata) · [Definizione di `first_seen_on_disk`](/home/gianluca/BL_v8_3_stable/python/sharpbl/run_p1.py:88)
- **Bordi.** I 303 primari vanno dal **2 giugno 2024 alle 20:00** al **28 marzo 2025 alle 05:00 TAI**. La convenzione locale colloca l’inizio dei CR 2285 e 2296 rispettivamente intorno al 2 giugno e al 29 marzo. È recepita la correzione alla bozza Claude sulle date. L’intervallo giugno 2024–marzo 2025 di Wang riguarda le emergenze e offre un riferimento fisico approssimativo. Usando `T_REC` nei dieci mesi interi si ottengono 310 primari Nord. Ho verificato i sette ingressi aggiuntivi, due dal CR 2284 (11287, 11315) e cinque dal CR 2296 (12995, 12961, 13012, 13015, 13001). Propongo di mantenere 2285–2295 e documentare separatamente i bordi adiacenti e questi sette record. [Catalogo P1](/home/gianluca/BL_v8_3_stable/results/P1/P1_SBL_CATALOG_BY_HARP.csv) · [Convenzione temporale locale](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/src/calibration/W1_WSO_BRIDGE.py:32)
- **Selezione per l’analisi.** Dei 303 primari, 208 hanno `NOAA_NUM = 0`, 19 più di un numero NOAA, 145 `valid_bl = 0` e 17 sono candidate ricomparse P1e. Con `valid_bl = 1` restano 158 HARP, di cui 144 con `family_rank = 0`. Sono conteggi di copertura per le possibili selezioni. Tutte le 303 HARP hanno ciclo 25 e `cycle_state = DATE`. Le regioni vicine all’equatore vanno documentate a parte con una soglia prefissata. La HARP 11448, per esempio, ha latitudine media +1,81°. [Catalogo P1](/home/gianluca/BL_v8_3_stable/results/P1/P1_SBL_CATALOG_BY_HARP.csv) · [Protocollo P1e](/home/gianluca/BL_v8_3_stable/docs/PROTOCOL_P1E_CANDIDATE_RECURRENCES.md)

### Classificazione proposta per dopo il congelamento

Anti-Hale corrisponde a `hale_sign = −1`. Al Nord, con la convenzione P1 da *leading* a *following*, anti-Joy corrisponde a `sintilt < 0` fuori dalla banda di indeterminazione. Accolgo l’incrocio proposto dalla revisione. [Convenzioni P1](/home/gianluca/BL_v8_3_stable/python/sharpbl/measure.py:183)

| Polarità | Tilt conforme a Joy | Tilt anti-Joy |
|---|---|---|
| Hale | Hale e Joy | Hale e anti-Joy |
| Anti-Hale | Anti-Hale e Joy | Anti-Hale e anti-Joy |

Terrei distinti i casi a geometria invalida, tilt indeterminato e Hale indeterminato, conservando l’etichetta dell’altro asse quando definibile. La soglia proposta è \(|\sin\alpha| < \sin 5^\circ\), con sensibilità a 0° e 10° e tilt esattamente nullo comunque indeterminato. Con `cycle_state = AMBIGUOUS` resta indeterminata la polarità Hale attesa. L’inversione dei segni fra le due classi anti-Hale vale per il dipolo di un bipolo bilanciato. Nel `d_axial_g` misurato può incidere anche lo sbilanciamento. [Definizioni del tilt e del dipolo P1](/home/gianluca/BL_v8_3_stable/docs/PROTOCOL_P1_SBL_SERIES.md:45)

**Divergenza sul perimetro BQ.** `bq_design.py` vieta `sintilt`, `s_bl` e `d_axial_bal_g` nel disegno BQ. Il codice delimita quel divieto al proprio disegno. Per B1, il programma concordato rinvia la classificazione e le aggregazioni osservate al via esplicito. Mantengo `d_axial_g` come diagnosi iniziale e `d_axial_bal_g` come sensibilità da approvare nel protocollo B1. [Disegno BQ](/home/gianluca/BL_v8_3_stable/python/sharpbl/bq_design.py:15) · [Programma](/tmp/bl_revisione_reciproca_20261203/PROGRAMMA.md)

### Attribuzione dopo il pilota

Per l’attribuzione propongo di confrontare, alla stessa epoca, il campo SFT con e senza la coorte. Fondo iniziale, altre sorgenti e trasporto devono essere identici nelle due corse. Il bilancio deve esplicitare il fondo trasportato e le altre sorgenti, incluse quelle del Sud e quelle successive alla finestra ammesse entro l’epoca di confronto. Con un solutore globale lineare si controlla la chiusura fra la somma dei termini simulati e la corsa congiunta. Il residuo osservativo è \(B_{\mathrm{obs}}-B_{\mathrm{mod}}\). Le 19 coppie dello sviluppo su riquadri locali documentano lo stato del pilota numerico e lasciano aperta la validazione del trasporto globale fino ai poli. [Solutore globale 1D](/home/gianluca/BL_wt_sft/python/sharpbl/sft_core.py:7) · [Solutore locale](/home/gianluca/BL_wt_sft/python/sharpbl/sft_local.py:86)

Prima di scegliere le iniezioni servono l’epoca e la disponibilità del fondo, una regola per il campo già presente e il trattamento delle ricomparse. Il filtro `family_rank = 0` riduce il rischio di reiniezione e lascia da verificare la sovrapposizione con il fondo. La mappa CR 2303 di Wang contiene già il flusso preesistente che alimenta N1. Wang lo collega a un insieme di regioni, alcune con polarità anomala, senza identificarle singolarmente. La somma dei dipoli iniziali resta una diagnosi e non identifica le HARP responsabili di N1. [Wang et al., §3.2](/home/gianluca/BL_v8_3_stable/literature/pdf/2512.17359.pdf) · [Revisione della bozza B1](/tmp/bl_revisione_reciproca_20261203/02_revisione_codex.md)

## B2 · Nota dati e comparabilità con Wang

La tabella HMI POLFIL contiene **216 CR consecutivi, da 2097 a 2312**, per ciascuna soglia 55°, 60°, 65° e 70°. Riporto i valori già tabulati per la calotta 60–90° Nord, in \(10^{21}\) Mx. [Tabella emisferica HMI](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/S1/05_CONTROLLI_EMISFERICI/MWO_MDI_HMI/TABLES/ALL_HEMISPHERIC_DATA_BY_CR.csv)

| CR | 2303 | 2304 | 2305 | 2306 | 2307 | 2308 | 2309 | 2310 | 2311 | 2312 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Flusso Nord | −6,66 | −6,93 | −6,90 | −6,43 | −5,84 | −4,67 | −4,74 | −6,01 | −4,99 | −4,28 |

- **Andamento e visibilità.** Ai CR 2308–2309 il flusso è meno negativo che al CR 2303 e torna più negativo al CR 2310. Accolgo il rilievo sulla formulazione iniziale. Nei metadati SHARP, `CRLT_OBS` è circa +6° l’11 ottobre e −7° il 5 e il 19 marzo. La minore visibilità del polo Nord a marzo aumenta la dipendenza dal riempimento polare. Dai dati consultati resta indeterminata l’entità di questo effetto sulla sequenza. Il riduttore POLFIL produce `north_valid_fraction`, ma il campo è assente nella tabella emisferica e non ho trovato il CSV dettagliato nelle cartelle consultate. Un pixel finito nel prodotto può essere già riempito. [Metadati SHARP](/home/gianluca/BL_v8_3_stable/data/sharp/metadata) · [Riduzione POLFIL](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/src/MWO_and_inputs/MDI_HMI_POLFIL_POLAR_FLUX.py:60)
- **Fascia e unità.** L’eq. 4 di Wang usa il peso areale \(\cos\lambda\) su tutte le longitudini, equivalente a pesi uguali su una griglia uniforme in \(\sin\lambda\). Dividere il flusso a soglia 60° per l’area dà la media in G su 60–90°. Le differenze fra flussi di calotte annidate permettono di ricavare 60–65°, 65–70° e 60–70° se prodotto e copertura sono compatibili. La 60–70° può servire come confronto descrittivo. Per ottenere la 60–75° servono la riduzione diretta della fascia oppure il flusso 75–90° sullo stesso prodotto, con maschere compatibili e aree coerenti. La disponibilità delle mappe idonee resta da accertare. [Wang et al., eq. 4](/home/gianluca/BL_v8_3_stable/literature/pdf/2512.17359.pdf) · [Riduzione POLFIL](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/src/MWO_and_inputs/MDI_HMI_POLFIL_POLAR_FLUX.py:50)
- **Epoca e persistenza.** I CR 2308 e 2309 intersecano marzo, con passaggio intorno al 19 marzo. I loro centri convenzionali cadono intorno al 5 marzo e al 1º aprile. Il centro del CR 2312 cade intorno al 22 giugno. La v2 locale, depositata il **28 marzo 2026**, colloca il valore intorno a marzo senza un giorno preciso. Resta da documentare il valore disponibile prima del mese bersaglio. Prima del confronto vanno scelti l’epoca o intervallo, la regola di associazione alle sinottiche e il trattamento dello smussamento. Wang mostra anche una media mobile su nove CR nel confronto storico. La persistenza va valutata a partire dal CR 2303 sulla stessa fascia 60–75° Nord, con la stessa convenzione temporale e un trattamento coerente dello smussamento. [Serie H1 per CR](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv) · [Wang et al., figg. 3–4 e tab. 1](/home/gianluca/BL_v8_3_stable/literature/pdf/2512.17359.pdf)
- **Incertezza.** Ho verificato direttamente il §3.1. Nel confronto retrospettivo, 0,059 G per il termine HMI e 0,175 G per le fluttuazioni rispetto alla serie smussata danno circa 0,185 G in quadratura sulla fascia 60–75°. Il passaggio a ±0,21 G della tabella 1 resta senza una derivazione esplicita nel PDF locale. Per il Nord, il riferimento corretto è `a_N_uncertainty_1e22Mx` di H1. Lo zero riguarda il trasferimento di scala a HMI. Il confronto richiede una stima dell’incertezza osservativa della fascia e un trattamento dei termini HMI condivisi. Il valore simile `a_S_1e22Mx = −0,7206` del CR 2303 è invece un flusso Sud con segno invertito, espresso in \(10^{22}\) Mx. [Wang et al., §3.1 e tab. 1](/home/gianluca/BL_v8_3_stable/literature/pdf/2512.17359.pdf) · [Serie H1](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv) · [Calcolo H1](/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/src/calibration/H1_HEMISPHERIC.py:83)

## Sintesi per l’utente

- **D1.** Confermare B1 → B2. La preparazione dei dati B2 può avanzare. La parte SFT di B1 attende la lettura del pilota mappa–bipolo, prevista il 4 dicembre.
- **D2.** Usare i **CR 2285–2295** per il censimento dei **303 primari Nord**. Registrare a parte i sette ingressi della finestra per mesi interi. Per una finestra di emergenza serve una misura apposita.
- **D3.** Lo sviluppo SFT è `partial`, con **19 coppie su 24** completate. Le coppie 2735, 3845, 4383, 4549 e 9519 restano candidate alla prima notte libera dal 5 dicembre, dopo la lettura del pilota. La notte 4→5 è assegnata ad A3. I lanciatori e l’archiviazione sono in carico a Claude. [Esito dello sviluppo SFT](/home/gianluca/BL_wt_sft/reviews/QUEUE_20261202/sft_dev_run.out) · [Programma](/tmp/bl_revisione_reciproca_20261203/PROGRAMMA.md)
- **D4 e B2.** Tenere distinti il dipolo iniziale e l’attribuzione SFT con fondo esplicito. Il dato decisivo per B2 è una serie HMI omogenea della **media radiale 60–75° Nord in G**, con epoca, copertura, smussamento e incertezza documentati. Il congelamento delle definizioni e dei protocolli richiede il via esplicito.

## Controlli eseguiti

Ho letto programma, consegna locale, bozze, revisione e riscontro. Ho ricontato il catalogo per CR, controllato i sette record ai bordi e ripetuto in memoria la selezione oraria dei 303 primari. Ho verificato i valori HMI già tabulati, il calendario locale, `CRLT_OBS` nelle date indicate, il codice POLFIL e H1, il PDF locale di Wang e il riepilogo SFT. Per i lanciatori, l’ultimo riscontro consultato è il controllo locale registrato alle **14:19 CET**, che riportava entrambi i processi presenti. Nessuna verifica in tempo reale dei lanciatori durante questo consolidamento. [Controllo registrato dei lanciatori](/tmp/bl_revisione_reciproca_20261203/CONTROLLO_CODE.md)

Nessuna aggregazione delle risposte osservate, calcolo di flussi per fascia, apertura di mappe di verifica, esecuzione di fit o simulazioni. Ho usato soltanto file locali, senza accedere a Git, credenziali o configurazioni, avviare altre sessioni o scrivere file.
