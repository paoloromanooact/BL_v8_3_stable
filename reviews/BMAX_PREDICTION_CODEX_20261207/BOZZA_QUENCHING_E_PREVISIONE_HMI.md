# Quenching locale e previsione del tilt HMI

Bozza 7 dicembre, da rivedere con Claude prima dei fit. Sono noti i risultati BQ-HMI, BQ-D, Joy 24–25 e A3. I censimenti qui sotto usano solo metadati e mappe del campo. I tilt non sono stati riletti.

## Campo massimo e legge di Joy

Domanda. Ad attività, flusso e latitudine comparabili, la pendenza della legge di Joy diminuisce nelle regioni dove il campo locale diventa più intenso? Jha et al. (2020) riporta una flessione sopra circa 2 kG e il seguito AutoTAB sopra 2,5 kG. Gli studi usano magnetogrammi lungo la linea di vista, con selezione e tempi di misura propri. Fonti: https://arxiv.org/abs/1912.13223 e https://arxiv.org/abs/2401.04255.

Campione. Usare S di BQ, un record primario per HARP. Le mappe Br, i bitmap e i metadati corrispondenti sono disponibili per tutte le 2.485 HARP, anche per il record di controllo. Misurare il massimo di |Br| sui pixel ammissibili alla misura P1 e registrare il 99º percentile, la numerosità dei pixel, la distanza dal meridiano e le anomalie di qualità. Il percentile ha una scala propria. La sensibilità sul record di controllo cambia insieme il momento di misura e la posizione sul disco e va interpretata di conseguenza.

Confronto con la letteratura. Br radiale al record primario è una misura HMI con una geometria definita. Per una replica diretta inventariare anche i magnetogrammi LOS delle stesse epoche e riprodurre le definizioni di AutoTAB. Verificare a parte come cambia il numero di regioni nella coda intensa con maschera, risoluzione e scelta dell'epoca. Il censimento usa 2 e 2,5 kG come riferimenti, senza scegliere una soglia in base ai tilt.

Modelli candidati da congelare. Usare come base la media D3, con latitudine, pendenze ciclo × emisfero, attività e log-flusso. Confrontarla con D3 più un termine lineare in |Br|max, poi con una variazione della pendenza oltre un nodo fissato dalla letteratura, 2,5 kG, e 2 kG in sensibilità. Tutti usano la stessa dispersione dipendente dal flusso; verificare anche dispersione dipendente da |Br|max con media invariata, perché la sola dispersione può generare falsi positivi. Quantificare il contrasto di tilt a 16° e la sua incertezza solo nel supporto in flusso e campo condiviso. Confrontare i BIC sullo stesso campione dopo verifica degli ottimi e riportare la sensibilità alle tre penalità BQ-D.

Prima dei tilt. Censire la leva nella coda intensa per ciclo, emisfero, attività e flusso. Calibrare sul disegno reale nulli con e senza dispersione dipendente da |Br|max e alternative con flessione. Fissare prima la grandezza minima fisicamente rilevante e il test principale. Usare la relazione tilt–campo per stimare un contributo al dipolo a flusso e geometria comparabili, senza interpretare il solo segno come una riduzione del dipolo totale delle regioni più intense.

## Previsione fuori campione: D1 e D3

Riserva del 10%. Le 215 famiglie (246 HARP in S) sono state usate per stimare dispersione del tilt e correlazione temporale. Il codice tilt_within_harp.py costruisce e_hold e chiama noise_params(e_hold), che legge e_hold.y. Anche le analisi BQ-D sull'intero S includono queste famiglie. Mantenerle quindi come possibile analisi di sensibilità, senza presentarle come verifica indipendente.

Contrasto temporale. Conservare il confronto D1 (latitudine, ciclo, emisfero, attività) contro D3 (stesse covariate più effetto del flusso nella media). Un disegno candidato usa cinque finestre contigue e il buffer A3 di 11 rotazioni per lato. Da ciascun training escludere l'intera famiglia di ogni regione verificata. Con soli metadati tutte e cinque le matrici sono a rango pieno per D1 e D3; i blocchi di verifica hanno 580, 588, 94, 465 e 758 regioni. Il blocco intorno al minimo resta poco popolato. Nessuna finestra va scelta in base ai risultati sul tilt.

Prima del fit. Fissare il disegno sui metadati e provare su sintetici il budget affinché i fallimenti di convergenza di A3 siano distinguibili dai problemi della stima del punteggio. Usare lo stesso criterio diagnostico per i due modelli, senza abbassare le soglie. Se si aumentano le catene o i campioni, fissare prima la regola e il limite delle estensioni. Valutare il guadagno D3 meno D1 con log-punteggi predittivi sugli stessi record, riportandolo per periodo e per regione, con errore Monte Carlo separato dalla variazione fra periodi. Fissare la regola per coppie incomplete prima dell'esecuzione.

Interpretazione. Una nuova partizione temporale dello stesso archivio è una rianalisi consapevole dei risultati già noti. Per una verifica indipendente, riservare in anticipo nuove rotazioni HMI e le loro famiglie, o un nuovo campione omogeneo con protocollo di comparabilità.

## Quenching fra cicli

BQ-M resta la via per stimare il legame con la forza del ciclo su più cicli. La preparazione già archiviata prevede prima comparabilità e appaiamenti HMI–MDI–MWO e controllo della deriva MWO. La regressione della pendenza di Joy sulla forza del ciclo richiede pendenze di ciclo modellate gerarchicamente attorno a quella regressione, affinché le intercette libere per ciclo non assorbano il termine. Il presente lavoro HMI procede in parallelo e fornisce un confronto su terreno comune.

## Censimento completato prima della revisione

Tutte le 2.485 mappe primarie lette con successo. Il massimo radiale raggiunge almeno 2 kG in 1.147 regioni e almeno 2,5 kG in 580. Sopra 2,5 kG ci sono 134/135 regioni N/S nel ciclo 24 e 145/166 nel ciclo 25. Il 99º percentile non raggiunge 2 kG in nessuna regione. Nel pilota appaiato di 128 regioni, 16 attraversano la soglia 2,5 kG quando si cambia record e la mediana della variazione del massimo è +135 G. Le misure del massimo e del percentile e le soglie corrispondenti vanno trattate separatamente. Il confronto con AutoTAB richiede la misura LOS e la sua selezione.
 
I due piloti locali HMI–MDI già archiviati elencano 12 e 20 coppie in data/sharp/metadata_inventory_mdi. Sono un punto di partenza per il ponte fra strumenti. Resta da quantificare la copertura degli appaiamenti utilizzabili per BQ-M e la deriva di MWO.
