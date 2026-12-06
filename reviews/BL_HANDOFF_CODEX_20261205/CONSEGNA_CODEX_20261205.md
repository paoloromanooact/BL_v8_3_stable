# BL–HMI · consegna a Claude del 5 dicembre 2026

**Stato della sessione, circa 19:29 CET.** L'utente vuole rivedere con Claude i risultati e decidere dopo la revisione se acquisire altre mappe per migliorare il contrasto appaiato prima/dopo il massimo di flusso. Il download del bacino intero resta una decisione aperta. In questa sessione sono stati acquisiti e misurati due campioni a 12 ore, è stata verificata la sensibilità del contrasto dentro/tra regioni, sono stati ricontati i controlli predittivi del quenching e sono stati preparati il rapporto SFT di sviluppo e la bozza del registro di verifica.

**Aggiornamento dopo la consegna iniziale.** Su richiesta dell’utente è stato eseguito anche il fit esplorativo del tilt a 12 ore sulle mappe del campione stratificato. I risultati e gli intervalli sono al [§6](#6-aggiornamento-fit-esplorativo-del-tilt-a-12-ore). La proiezione del §2 e il fit del §6 rispondono a domande diverse: precisione attesa nel bacino e precisione osservata nel campione effettivamente misurato.

**Secondo aggiornamento.** Verificati sulle 48 regioni gli indicatori USFLUX di copertura P1. La minore escursione tra i due lati anticipa meglio le regioni utili al contrasto di pendenza. Vedi [§7](#7-indicatori-per-una-eventuale-acquisizione-mirata).

I risultati, le selezioni, gli script, i protocolli esplorativi e i manifest delle mappe sono raccolti in [reviews/BL_HANDOFF_CODEX_20261205](reviews/BL_HANDOFF_CODEX_20261205). Le note locali in quella cartella sono copie di consegna. Per i risultati già congelati prevalgono i depositi originali BL. La nota distingue i risultati calibrati dai controlli descrittivi e dalle proiezioni di fattibilità.

## 1. Risultato scientifico sul tilt da preservare

Il fit giornaliero usa il massimo **osservato di USFLUX** nei metadati orari entro ±60° e la finestra principale di misura entro ±40°. L'epoca esatta del massimo conta con il «prima». Il flusso principale nelle regressioni è **P1**, ricostruito dalle mappe. Le unità dei contrasti sono gradi di tilt a 16° per un aumento di una decade del flusso.

| Contrasto nella finestra principale | Stima e intervallo al 95% | Qualifica |
|---|---:|---|
| Pendenza entro la stessa regione | +5,47° [ +3,13°; +7,80° ] | Descrittiva |
| Pendenza tra regioni | +1,65° [ +0,35°; +2,96° ] | Descrittiva |
| **Entro meno tra regioni** | **+3,81° [ +1,30°; +6,33° ]** | **Calibrato per la specificazione principale** |
| Dopo meno prima, confronto esteso anche a regioni osservate da un solo lato | −0,92° [−5,30°; +3,47°] | Descrittivo |
| **Dopo meno prima sulle stesse regioni** | **+17,20° [−19,47°; +53,87°]** | Descrittivo. Scarsa precisione e calibrazione non superata |

Il −0,92° apparso nei primi aggiornamenti è il contrasto esteso. Il confronto principale sul momento della misura è +17,20° con l'intervallo ampio sopra. Nel sintetico della procedura giornaliera, il contrasto principale prima/dopo è stato rilevato in **17 casi su 200** nello scenario di potenza specificato. Il disegno giornaliero a ±40° conta 14.081 epoche e 2.462 regioni prima di separare le famiglie usate per calibrare il rumore. Il fit principale con P1 usa 12.679 epoche di 2.217 regioni. Il massimo osservato è una definizione operativa della fase, quindi le due parti della serie si chiamano «prima» e «dopo il massimo».

Fonti e verifica indipendente [protocollo giornaliero](tilt_giornaliero/PROTOCOLLO.md) · [risultato originale](tilt_giornaliero/risultati/RESULT.json) · [calibrazione originale](tilt_giornaliero/risultati/CALIBRATION.csv).

### Sensibilità ricalcolata in questa sessione

Il riconteggio riutilizza stimatori e bootstrap a cluster giornalieri. A parità di epoche si cambia solo il regressore del flusso. Per confrontare le finestre, a ±50° si aggiungono prima le epoche periferiche delle **stesse** 2.217 regioni di ±40°. Solo nell'ultima riga si ammettono altre regioni.

| Finestra e popolazione | Regioni | Epoche | P1, entro meno tra | USFLUX, entro meno tra |
|---|---:|---:|---:|---:|
| ±40° | 2.217 | 12.679 | +3,81° [ +1,30; +6,33 ] | +1,73° [ −0,33; +3,79 ] |
| ±50°, stesse regioni | 2.217 | 15.664 | +1,65° [ −1,08; +4,38 ] | +0,03° [ −2,24; +2,31 ] |
| ±50°, tutte le regioni valide | 2.229 | 15.691 | +1,55° [ −1,03; +4,13 ] | −0,02° [ −2,24; +2,19 ] |

- Sulle stesse regioni, aggiungere le epoche tra 40° e 50° sposta il contrasto P1 di **−2,17° [−4,01; −0,32]** e quello USFLUX di **−1,70° [−3,17; −0,22]**. L'aggiunta delle altre 12 regioni cambia il contrasto P1 di circa −0,10°.
- A ±40° sulle stesse epoche, il contrasto P1 supera quello USFLUX di **+2,09° [+0,96; +3,21]**. Cambia soprattutto la pendenza entro regione, 5,47° con P1 e 3,51° con USFLUX. La pendenza tra regioni è 1,65° e 1,78° rispettivamente.
- Il risultato calibrato resta quello della specificazione giornaliera principale. I nuovi intervalli appaiati sono descrittivi. Il confronto localizza la sensibilità nella scelta del flusso e nelle epoche più lontane dal meridiano. Geometria residua del disco ed evoluzione effettiva restano entrambe spiegazioni possibili.

Fonti [tabella e intervalli appaiati](sensibilita_pilota/SENSIBILITA.json) · [script](sensibilita_pilota/sensibilita.py) · [protocollo esplorativo](sensibilita_pilota/PROTOCOLLO_ESPLORATIVO.md).

## 2. Quanto P1 è confrontabile prima e dopo

### Dati giornalieri già disponibili

Fra le 104 regioni del campione principale con almeno due misure valide per lato, l'escursione mediana P1 è **0,222 dex prima** e **0,086 dex dopo**, cioè fattori massimo/minimo di 1,67 e 1,22. **70/104** hanno un intervallo P1 comune di ampiezza positiva. **20/104** raggiungono 0,10 dex in comune, circa un fattore 1,26 di flusso. Tra le 70 con sovrapposizione, l'ampiezza mediana è 0,074 dex, pari al 19% dell'unione degli intervalli. Escludendo l'epoca al massimo, i conteggi sono 68/101 con sovrapposizione positiva e 20/101 con almeno 0,10 dex. Sulle stesse epoche, **USFLUX conta 40/104** regioni con almeno 0,10 dex in comune. Questo confronto motivava la verifica diretta su P1.

La prima proiezione sui soli metadati era utile per fattibilità ma ottimistica per P1. Contava 123 regioni candidate a 24 ore e 280 a 12 ore con almeno due epoche per lato, includendo il massimo nel «prima». Di queste 280, 257 avevano supporto USFLUX comune positivo. Le corrispondenti stime indicative dell'errore standard erano 6,9° e 3,9° nel modello con correlazione giornaliera 0,37. Per decidere sulle nuove mappe conta la proiezione successiva basata su P1 misurato.

Fonti [supporto P1 giornaliero](supporto_giornaliero/SUPPORTO_P1.json) · [dati per regione](supporto_giornaliero/SUPPORTO_PER_HARP.csv) · [prima proiezione dai metadati](supporto_giornaliero/PROIEZIONE.json).

### Pilota arricchito di 24 regioni

Sono state scelte 12 regioni già appaiabili nominalmente a 24 ore e 12 rese appaiabili dalla cadenza a 12 ore. In ogni gruppo la selezione favoriva il guadagno previsto della sovrapposizione USFLUX. Sono state acquisite **129 epoche nuove**. Delle 265 epoche esaminate, 245 passano i criteri P1.

| Misura sullo stesso pilota | 24 ore | 12 ore |
|---|---:|---:|
| Regioni appaiabili con P1 | 9/24 | 24/24 |
| Regioni con ≥ 0,10 dex di P1 comune | 1/24 | 21/24 |

A 12 ore la sovrapposizione mediana è 0,225 dex nel primo gruppo e 0,248 dex nel secondo. Il pilota dimostra fattibilità nel gruppo arricchito. La quota 21/24 non stima la resa sull'intero bacino. La selezione è stata fatta dai soli metadati e nessun nuovo fit del tilt è stato eseguito.

Fonti [nota del pilota](sensibilita_pilota/NOTA_PILOTA_12H.md) · [selezione](sensibilita_pilota/PILOTA_SELEZIONE.csv) · [esito per gruppo](sensibilita_pilota/PILOTA_RISULTATO.json).

### Campione stratificato di 48 regioni, concluso

Dal bacino di **233** candidate a 12 ore, escluse le 24 del pilota e le famiglie riservate alla calibrazione del rumore, sono state estratte 8 HARP in ciascuno di sei strati. Gli strati distinguono appaiabilità nominale a 24 ore e tre fasce di guadagno previsto USFLUX. Il disegno include anche le regioni con guadagno basso o supporto USFLUX nullo. Sono state scaricate tutte le **267 epoche mancanti** rispetto alle 308 disponibili. Tutte le 575 epoche sono state elaborate e **538** superano i criteri P1.

| Misura nello stesso campione | 24 ore | 12 ore |
|---|---:|---:|
| Almeno due misure P1 valide per lato | 21/48 | 46/48 |
| Almeno 0,10 dex P1 in comune | 6/48 | 20/48 |
| Quota stimata nel bacino, pesata per strato | 10,9% | 40,0% |

Il guadagno pesato e appaiato è **29,0 punti percentuali**, intervallo approssimato al 95% **[18,2; 39,9]**. A 12 ore la quota pesata ha intervallo **[28,5%; 51,4%]**. La stima si riferisce al bacino di 233 regioni, già condizionato all'appaiabilità nominale a 12 ore e alla finestra ±40°. La resa varia tra strati. Tra le regioni non appaiabili nominalmente a 24 ore, i tre strati di guadagno crescente danno 0/8, 2/8 e 5/8 con almeno 0,10 dex comune in P1.

Usando P1 misurato, la proiezione al bacino con AR(1) entro regione, scala 17,27° e correlazione giornaliera 0,37, dà un errore standard indicativo di **14,4° a 24 ore**, **6,3° a 12 ore** sulle regioni appaiabili, e **9,6° a 12 ore** restringendo a quelle con almeno 0,10 dex in comune. Nell'ultima proiezione cambia anche la popolazione. Per un cambio di 4° la potenza gaussiana indicativa a 12 ore è intorno al **10%** sulle appaiabili. La proiezione assume indipendenza tra regioni e non è una calibrazione con il bootstrap a cluster. In questa fase non era ancora stato eseguito il fit osservativo del tilt sui dati a 12 ore. Il fit richiesto in seguito è riportato al §6.

Fonti [disegno fissato prima dell'estrazione](campione_12h/DISEGNO.md) · [selezione e pesi](campione_12h/REGIONI.csv) · [risultato e scenari AR](campione_12h/RISULTATO.json) · [supporto per regione](campione_12h/SUPPORTO_P1.csv).

![Supporto comune a 24 e 12 ore e sensibilità del contrasto dentro/tra regioni](CONTRASTI_E_SUPPORTO.png)

*Nella figura, a sinistra quote pesate e intervalli approssimati al 95%. A destra stime e intervalli bootstrap al 95%, con lo stesso insieme di regioni in entrambe le finestre. Il punto P1 a ±40° riproduce il risultato calibrato, gli altri confronti sono descrittivi.*

### Decisione rimandata e opzioni da rivedere con Claude

1. **Fissare l'effetto minimo di interesse e la precisione richiesta per il contrasto originale.** Per orientarsi, con un'approssimazione gaussiana un effetto di 4° richiederebbe un errore standard intorno a 1,4° per raggiungere circa l'80% di potenza a due code. È un riferimento discusso a posteriori, da sostituire con una calibrazione coerente col disegno se si prepara una nuova analisi.
2. **Prima di un download generale, verificare la leva delle epoche aggiuntive.** Usare tutte le 48 regioni già misurate per distinguere il contributo di nuove regioni appaiabili da quello di una maggiore escursione P1 su ciascun lato. Valutare sui metadati un disegno mirato che aggiunga misure vicino ai livelli di flusso sovrapponibili, con copertura di longitudine confrontabile. Stimare precisione e costo e includere un controllo esplicito di quanto USFLUX anticipa la resa P1. Una selezione arricchita restringe la popolazione a cui si riferisce il risultato.
3. **Se proseguire con la stessa domanda, calibrare prima sui sintetici.** Conservare il contrasto delle pendenze dopo meno prima, gli effetti fissi regione × fase e la diagnostica della geometria sul disco. Simulare correlazione nel tempo, dipendenza tra regioni della stessa famiglia o blocco e possibili salti di livello al massimo. Separare i disegni da 24 h, 12 h generalizzato e acquisizione mirata. Congelare ogni nuova regola prima di applicarla ai tilt, dichiarando quali risultati erano già noti.
4. **Considerare anche un contrasto a flusso simile, con domanda distinta.** Confrontare il livello di tilt prima/dopo in una fascia P1 comune richiede meno leva di flusso per lato e misura un cambio di livello a pari flusso. Il contrasto originale chiede una differenza di pendenze. Se si introduce il confronto di livello, dichiararlo come analisi separata e definirne supporto, correzione geometrica e calibrazione prima del fit.
5. **Linea per l'articolo adesso.** Il risultato osservativo principale è *dentro meno tra regioni* con le sensibilità. Il prima/dopo attuale resta inconclusivo. La resa a 12 ore è un risultato sul disegno osservativo. Dati i 6,3° di errore standard proiettato, il download integrale non è il mio primo investimento per un effetto moderato. La decisione resta da prendere insieme.

## 3. Quenching, Joy e letteratura

**Attività emisferica.** M0 è il riferimento con pendenza di Joy per ciclo ed emisfero. MQ aggiunge il termine di attività. Sul campione HMI di 2.485 regioni, L1 gaussiano stima β = −2,78 ± 2,32, errore standard. L2 t₄ stima media β = −2,44, intervallo credibile al 95% [−5,88; +1,06]. Il contrasto interquartile dell'attività a 16° è −0,64° [−1,55; +0,28], e con pendenza di Joy variabile HN20 −0,65° [−1,63; +0,34]. Nel sintetico L1, β = −2,5 è rilevato 3/20 volte e β = −5 è rilevato 13/20 volte. L'effetto osservato resta compatibile con zero e la bassa potenza dello studio circoscrive l'interpretazione.

**BIC.** È già calcolato sui fit L1 come sensibilità a tre numerosità, rotazioni, celle e record. ΔBIC MQ−M0 = +4,05 / +4,63 / +6,47. ΔBIC D3−D1 = −2,65 / −2,07 / −0,23. D2−D0 = −0,79 / −0,22 / +1,63. D3−D2 = +2,20 / +2,78 / +4,62. I pesi effettivi della penalità sono incerti con dati correlati. D2 stima β flusso +8,12 ± 3,24. D3 stima β flusso +9,48 ± 3,34 e β attività −4,47 ± 2,41. D6 ha il pavimento di dispersione al bordo zero. D4 e D5 saturanti non sono stati stimati. Il nullo sintetico con pavimento produce 1 falso e 3 inconclusivi su 20 e supera la soglia degli eventi. A3 ha 4 confronti validi su 10 a fronte di un minimo di 8. La fase saturante resta chiusa. Vicino al meridiano, R1 e R2 danno +8,32 ± 3,28 e +7,90 ± 3,44 sulla pendenza di Joy per decade di flusso. Al massimo osservato R3a dà −0,65 ± 4,33. Il test appaiato R3b è poco potente.

**Diagnosi fatta in questa sessione.** Sulle 2.000 repliche di ciascun modello L2, solo 6 raggiungono la persistenza osservata. Le code oltre tre scale sono circa 2,21% nei dati e 1,33% nelle repliche, come mediane. Il ricontrollo per terzile usa i residui del fit centrale M0 L1 e il riferimento teorico t₄ standardizzato, che prevede circa 11 estremi per fascia. Se ne osservano 0/829, 15/828 e 19/828. Le repliche L2 conservano le code aggregate e non le precisioni latenti per estrazione necessarie a riprodurre il P2 per fascia. Questo confronto resta descrittivo. Può motivare una diagnosi di dispersione tipica contro forma delle code e un controllo sintetico di recupero di β. Non sono stati rilanciati fit BQ.

**Joy 24–25.** Dai fit L1 il contrasto descrittivo a 16° è +1,57° [−0,90; +4,03] in M0 e +1,69° [−0,67; +4,04] in MQ ad attività fissa. Il nuovo metodo su finestra di fase comune ha superato il nullo critico con 23 falsi su 1.000, 977 intervalli coprenti e zero invalidi. Il log resta attivo. All'ultimo controllo in sessione, circa le 19:29, lo scenario t₄ aveva scritto 324 delle 500 repliche. Il piano prevede lo scenario di dispersione dipendente dal flusso e una pausa prima di A2 secondo il programma weekend.

Fonti [fit e BIC HMI](/home/gianluca/BL_v8_3_stable/docs/BQ_HMI_FIRST_RESULT_20261130.md) · [BQ-D e sintesi](/home/gianluca/BL_v8_3_stable/docs/RISULTATI_E_CONSIDERAZIONI.md) · [fit D0–D6](/home/gianluca/BL_v8_3_stable/reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json) · [A3](/home/gianluca/BL_v8_3_stable/reviews/BQ_D_A3_OBSERVED_20261203/RISULTATO_A3.md) · [riconteggio P2](quenching/DIAGNOSI_HMI.md) · [code per flusso](quenching/CODE_PER_FLUSSO.md) · [Joy L1](/tmp/bl_joy_q1_20261204/ESITO_DESCRITTIVO.md) · [log Joy in corso](/tmp/bl_weekend_20261204/JOY_ROBUSTEZZA.log).

### Posizionamento dell'articolo

- Schunker et al. seguono l'evoluzione del tilt durante l'emersione e la rapportano al flusso massimo finale. Will et al. confrontano la legge di Joy e il tilt medio campionando ogni regione una volta, in momenti diversi. Il contributo HMI è la **stima diretta sullo stesso campione della differenza fra pendenza rispetto al flusso istantaneo entro regione e pendenza tra regioni**. Le sensibilità vanno nel testo o nella figura principale. [Schunker et al. 2020](https://doi.org/10.1051/0004-6361/201937322) · [Will et al. 2024](https://arxiv.org/abs/2310.20171)
- Dacie et al. separano crescita e decadimento a flusso normalizzato per studiare la distribuzione del campo. Qui quantifichiamo il supporto comune per confrontare la **pendenza tilt–flusso** sulle stesse HARP. Sreedevi e Nogueira riportano un andamento positivo in statistiche diverse. Applicando la definizione alla Sreedevi, A4 stima +0,76 ± 0,97° per 10²² Mx, contro +3,19 ± 0,75°. Il segno concorda, l'ampiezza non è riprodotta. La soglia di Jha et al. oltre circa 2 kG riguarda il campo massimo. [Dacie et al. 2016](https://doi.org/10.1051/0004-6361/201628948) · [Sreedevi et al. 2024](https://prints.iiap.res.in/jspui/bitstream/2248/8481/1/Analysis%20of%20BMR%20Tilt%20from%20AutoTAB%20Catalog.pdf) · [Nogueira et al. 2026](https://doi.org/10.1051/0004-6361/202659071) · [Jha et al. 2020](https://doi.org/10.3847/2041-8213/ab665c)
- I risultati tra cicli di Dasi-Espuig e Jiao riguardano il legame con la forza del ciclo. La nostra analisi dell'attività emisferica riguarda la variabilità **entro i cicli**, con contrasto interquartile, intervallo e potenza espliciti. Questo è un contributo quantitativo anche con un esito inconclusivo. Per restringere l'incertezza su quel quenching servono soprattutto più rotazioni e cicli comparabili. [Dasi-Espuig et al., corrigendum](https://doi.org/10.1051/0004-6361/201014301e) · [Jiao et al. 2021](https://doi.org/10.1051/0004-6361/202141215)

## 4. Stato dei tre filoni e passaggi operativi

1. **Tilt, Joy e quenching.** Stime, potenza e sensibilità disponibili. La distinzione entro/tra regioni ha il risultato calibrato principale. Il contrasto prima/dopo ha un buon studio di fattibilità e una proiezione di potenza ancora bassa. La nuova validazione Joy prosegue. La decisione su ulteriori dati per il prima/dopo si prende dopo la revisione di questa consegna.
2. **Sorgente BL e SFT.** P1 è costruito. Lo sviluppo SFT è completo alle 12:27 del 5 dicembre con 24/24 coppie. Ricontate 27/27 impronte dei prodotti. Tutte le 72 righe passano coerenza interna e bordo. La convergenza 0,06°–0,03° passa in 39/72, con 33 scarti sopra soglia su 14 regioni, principalmente geometria e tilt. Il dipolo è entro tolleranza. Il picco di sviluppo è 12,45 GiB e include la convergenza. Le 48 coppie riservate restano intatte. La bozza del registro attende le decisioni su ripetibilità, risorse, uso congiunto con BT e ricevuta. A2 mappa–bipolo su 72 HARP è pronto. Il passaggio operativo prevede una sola partenza con Claude dal 6 dicembre alle 09:15 CET, poi il riconteggio. Il runner congelato usa verifiche Git. Il pilota P1–attività ha solo validazione sintetica di sviluppo, con 320 fit e copertura calibrata 79/80 in ciascuno dei due scenari di verifica. Il fit osservato resta subordinato alla verifica e alla ricevuta. [Rapporto SFT](sft/RAPPORTO_SFT_SVILUPPO.md) · [Bozza del registro](sft/REGISTRO_SCELTE_SFT_BOZZA.md) · [Prontezza A2](stato_weekend/MAPPA_BIPOLO_PRONTA.json) · [Pilota P1–attività](/tmp/bl_p1_activity_20261204/DIRECT_20261204/ESITO.md)
3. **Sorgente → campo polare.** B2 verifica un punto per emisfero della previsione di Wang al CR 2308. Nord osservato −0,65 G, previsto −0,72 ± 0,21 G. Sud osservato +1,70 G, previsto +1,96 G. La previsione è più vicina della persistenza al Nord, la persistenza è più vicina al Sud. B1, attribuzione del Nord debole, è in bozza con prova numerica di linearità. Il confronto predittivo andrà esteso a più origini contro la persistenza, usando mappe disponibili all'epoca di ogni previsione. Le polfil rigenerate possono incorporare informazione futura. [B2](/home/gianluca/BL_v8_3_stable/reviews/B2_WANG_CHECK_20261203/RISULTATO_B2.md) · [B1](/home/gianluca/BL_v8_3_stable/docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md) · [Prova di linearità](/tmp/bl_b1_linearita_20261204/RESULT.json) · [Versioni delle mappe e piano](/home/gianluca/BL_v8_3_stable/docs/RISULTATI_E_CONSIDERAZIONI.md)

## 5. Riconteggio e provenienza per Claude

- I depositi originali della sessione sono `/tmp/bl_sft_rapporto_20261205`, `/tmp/bl_quenching_diagnosi_20261205`, `/tmp/bl_tilt_quando_12h_20261205`, `/tmp/bl_tilt_due_controlli_20261205` e `/tmp/bl_tilt_12h_campione_20261205`. Le mappe acquisite restano nelle sottocartelle `maps` degli ultimi due. Nel deposito della consegna ci sono i risultati, i CSV di selezione e gli SHA delle mappe. I FITS non sono duplicati.
- Gli script archiviati conservano i percorsi originali. Nel deposito originale, il riconteggio usa l'interprete `/home/gianluca/BL_v8_3_stable/.venv/bin/python`, con `OPENBLAS_NUM_THREADS=1`. Per rivederlo partire da `sensibilita.py`, `pilota_12h.py measure`, `estrai.py` e `misura.py`. I file `FLUSSI_P1.csv` e `SUPPORTO_P1.csv` consentono di ricontare anche se i FITS temporanei non fossero più disponibili.
- Nel pilota sono state rimisurate 132 mappe con SHA registrato, 129 scaricate e tre già disponibili nelle cache locali. Nel campione stratificato sono state verificate tutte le 267 nuove epoche. I conteggi 6 e 20 e le quote pesate sono stati ricontati indipendentemente da `SUPPORTO_P1.csv`. Il download è stato pubblico da JSOC e ha richiesto il permesso di rete. I prodotti scientifici originali, le scelte congelate SFT e le 48 coppie riservate restano separati da questa consegna.
- Il file `SHA256SUMS` nella cartella della consegna copre il materiale copiato. Il controllo si esegue dalla cartella della consegna. Il programma weekend e i log in quella cartella sono fotografie della sessione. Per lo stato corrente valgono i log originali.

**Prima decisione da discutere:** vogliamo stimare la differenza delle pendenze o aggiungere una domanda sul livello di tilt a parità di P1? Per la prima abbiamo già misurato il guadagno da 12 ore e il limite residuo. La scelta successiva è tra un disegno mirato con maggiore leva su entrambi i lati e il completamento dell'articolo con il prima/dopo dichiarato inconclusivo.

La verifica del manifest generale, eseguita prima di creare la consegna, segnalava il solo `AGENTS.md`. Il manifest è stato rigenerato dagli stessi percorsi già elencati, senza ricorrere a Git. La consegna locale ha un elenco di impronte separato.


## 6. Aggiornamento. Fit esplorativo del tilt a 12 ore

L’utente ha autorizzato il fit breve sulle mappe già acquisite. Prima della misura dei nuovi tilt è stato fissato il disegno esplorativo. Si riusano il massimo USFLUX, la finestra ±40°, il flusso P1, gli effetti fissi regione × fase e i termini LON con segno e LON² del fit giornaliero. Si sono riusate le misure di tilt giornaliere archiviate e rilette le mappe delle epoche aggiuntive, verificando SHA dei file, flusso P1 e latitudine rispetto ai prodotti del campione stratificato. Le 538 epoche P1 valide forniscono tutte un tilt utilizzabile. I fit sono non pesati come nel disegno giornaliero. Il campione stratificato serviva a stimare la resa mediante pesi, mentre questi contrasti osservativi si riferiscono alle rispettive regioni analizzate.

Il contrasto è **pendenza dopo meno pendenza prima**, a 16° e per una decade di flusso. I valori tra parentesi sono intervalli bootstrap descrittivi al 95%, da 999 ricampionamenti a cluster con estrazioni comuni. La verifica con minimi quadrati diretti riproduce le cinque stime e il calcolo dagli estratti riproduce le larghezze riportate.

| Disegno | Regioni | Epoche | Cluster | Contrasto e intervallo | Larghezza |
|---|---:|---:|---:|---:|---:|
| 24 ore, regioni comuni e tutte le giornaliere appaiabili | 21 | 129 | 14 | −56,0° [−109,4°; −2,7°] | 106,7° |
| 12 ore, stesse 21 regioni | 21 | 248 | 14 | −10,1° [−61,3°; +41,2°] | 102,5° |
| 12 ore, tutte le appaiabili | 46 | 528 | 23 | +12,3° [−27,0°; +51,5°] | 78,5° |
| 12 ore, HARP con ≥0,10 dex P1 comune | 20 | 226 | 17 | −13,6° [−68,3°; +41,2°] | 109,5° |

Sulle stesse regioni la cadenza a 12 ore quasi raddoppia le epoche, ma riduce la larghezza dell’intervallo di circa **4%**. La stima cambia di **+46,0° [−9,2°; +101,1°]** passando da 24 ore a 12 ore sulle stesse regioni, con intervallo appaiato. L’intervallo più stretto viene includendo le altre 25 regioni a 12 ore, con una riduzione della larghezza di circa **26%** e una composizione diversa. Il fit sulle 20 HARP con supporto P1 comune è una sensibilità a livello di regione. Usa tutte le loro epoche, quindi non impone che la regressione sia limitata alla banda di flusso comune.

L’intervallo giornaliero delle 21 regioni sfiora lo zero da un solo lato e va interpretato nel contesto di un confronto descrittivo, 14 cluster e stime molto diverse con la cadenza. Nessuno di questi confronti nuovi ha una propria calibrazione. Il fit a 12 ore su tutte le regioni appaiate nel campione lascia aperti sia un aumento sia una diminuzione della pendenza. La proiezione di 6,3° nel §2 riguarda l’intero bacino ipoteticamente completato. Il fit effettivo delle 46 regioni ha errore standard bootstrap **19,6°**. Il risultato del fit non sostituisce la proiezione al bacino.

**Per la decisione sul download**, sappiamo ora che il beneficio osservato viene soprattutto da nuove regioni appaiabili, mentre densificare le epoche delle stesse 21 regioni ha dato un guadagno contenuto. Prima di ampliare il download, rivedere con Claude come trovare regioni con variazione P1 sufficiente **su entrambi i lati** e stimare il guadagno con il disegno e la precisione obiettivo concordati. Non è stato necessario alcun download per questo fit.

Fonti [disegno fissato prima del fit](fit_12h/DISEGNO_FIT.md) · [risultato completo](fit_12h/RISULTATO_FIT.json) · [estrazioni bootstrap](fit_12h/BOOTSTRAP_CONTRASTI.csv) · [epoche misurate](fit_12h/EPOCHE_TILT.csv) · [script](fit_12h/fit.py).


## 7. Indicatori per una eventuale acquisizione mirata

Su richiesta dell’utente, controllo esplorativo sulle 48 regioni stratificate già misurate. Si usano tutte le epoche a 12 ore ammesse dai metadati per costruire gli indicatori USFLUX. L'esito usa solo le epoche P1 valide. Erano già noti gli esiti aggregati del supporto e il fit del §6. I riferimenti 0,10 e 0,20 dex sono descrittivi. Nessun nuovo fit del tilt e nessuna nuova acquisizione.

Sono stati distinti due obiettivi pratici:

- **Confronto a flusso simile.** Almeno 0,10 dex di P1 comune tra prima e dopo, soddisfatto da 20/48 HARP, quota pesata 40,0%.
- **Leva per confrontare le pendenze.** Almeno 0,10 dex P1 comune e almeno 0,20 dex di escursione P1 su ciascun lato, soddisfatto da 8/48 HARP, quota pesata 16,5%. Il criterio fotografa il supporto sulla variabile esplicativa. La precisione finale dipende anche da correlazione, geometria e co-variazione residua con i termini di disco.

| Indicatore dai metadati | AUC pesata per supporto P1 comune | AUC pesata per supporto e leva P1 |
|---|---:|---:|
| Sovrapposizione USFLUX prima/dopo | 0,805 [0,684; 0,916] | 0,797 [0,594; 0,969] |
| **Minore delle escursioni USFLUX prima e dopo** | 0,800 [0,684; 0,908] | **0,914 [0,812; 0,985]** |
| Minimo del numero di epoche dei due lati | 0,632 [0,488; 0,779] | 0,502 [0,291; 0,704] |
| Somiglianza della longitudine assoluta mediana | 0,660 [0,512; 0,803] | 0,706 [0,531; 0,859] |

L'AUC è la probabilità pesata che l'indicatore ordini un caso utile sopra uno non utile. Gli intervalli al 95% sono bootstrap stratificati descrittivi. La misura del disco è la distanza tra le mediane di |LON_FWT| dei due lati e va tenuta come diagnostica di geometria.

- Chiedendo **≥0,10 dex USFLUX comune**, risultano selezionate 27 HARP su 48. Si ritrovano 18 dei 20 casi con supporto P1 comune. Resa pesata 66,7%.
- Chiedendo anche **≥0,20 dex di escursione USFLUX su ciascun lato**, restano 12 HARP. **6** soddisfano entrambi i criteri P1, resa pesata 52,0% contro il 16,5% di partenza. La regola intercetta il 75% dei casi utili pesati. Tra le 24 HARP che i metadati non davano appaiabili a cadenza giornaliera, ne seleziona 4 e ne recupera 3 delle 4 con supporto e leva P1 sufficienti. L'altra metà del campione contribuisce con 3 recuperi su 8 selezionate.
- Risultato operativo da discutere: per cercare **nuove regioni con leva sulle pendenze**, dare priorità all'escursione USFLUX del lato più debole, insieme al supporto comune. Contare le epoche sui due lati da solo non discrimina i casi utili. I numeri provengono dallo stesso campione esplorativo, con 8 soli casi positivi per la risposta più esigente. Serve una prova separata su nuove regioni prima di adottare i tagli come regola di acquisizione o di proiettare un guadagno di precisione. Resta aperto se questa selezione valga il costo di ulteriori mappe.

Fonti [disegno fissato prima del controllo](indicatori_12h/DISEGNO.md) · [indicatori per regione](indicatori_12h/INDICATORI_PER_HARP.csv) · [risultato con pesi e intervalli](indicatori_12h/RISULTATO.json) · [script](indicatori_12h/indicatori.py).
