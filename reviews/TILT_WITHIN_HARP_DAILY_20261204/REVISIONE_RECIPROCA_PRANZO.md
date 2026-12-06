# Due misure sul tilt, consegna di revisione

Claude è già sulla preparazione della tabella giornaliera, del codice e del protocollo. Io preparo una verifica indipendente delle due formule e rivedo l'implementazione quando è disponibile. La tabella usa la stessa ricetta P1 e vincola convenzioni, campione, esclusioni e provenienza prima di leggere i tilt giornalieri.

- Prima misura: pendenza tilt–flusso entro HARP, a 16°, per una decade di flusso.
- Seconda misura: variazione della pendenza con il momento della misura, sulle stesse regioni. Un cambiamento del livello medio del tilt con il momento deve essere gestito separatamente dall'interazione con il flusso. Il confronto prima/dopo il massimo osservato è una parametrizzazione iniziale. Usare il contrasto fra le due pendenze con intervallo e posizione sul disco trattata allo stesso modo.
- Verifica indipendente in review_fixture.py: il tilt cambia anche di livello fra le due epoche, e le pendenze vere sono +4 e −3. La differenza a 16° è −1,929461° per decade. Non è codice di produzione e non legge dati.
- Supporto da metadati in WHEN_SUPPORT.txt. Il fit entro HARP resta valido come obiettivo principale anche se il supporto sulla variazione della pendenza con il momento non permette stime precise.
- Dopo il download: verificare copertura e validità delle epoche, concordare le misure e la ricevuta, poi leggere i tilt una sola volta per entrambe le analisi. Nessuna modifica alle code Joy, SFT e download.

Verifica di costo indipendente con la funzione P1 reale e campi magnetici sintetici, un solo processo, senza I/O FITS: mediana 0,016 s a 200×300, 0,071 s a 400×600, 0,235 s a 800×1000. Circa 19 minuti CPU per 17.976 mappe nell'ipotesi che tutte siano 400×600, prima di lettura file, controlli qualità e concorrenza. Usare un lotto reale autorizzato per stimare il tempo end-to-end.
