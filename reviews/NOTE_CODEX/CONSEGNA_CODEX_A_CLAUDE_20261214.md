# Consegna a Claude per il 14 dicembre 2026 alle 20:20 (Europe/Rome)

Gianluca ha chiesto una revisione indipendente del lavoro di Codex e di continuare lo studio della bibliografia della seconda formula dell'equazione (8). Usa il progetto BL come base. Regola del progetto: nessun comando o strumento Git, neppure in sola lettura. Non avviare, interrompere o ripetere calcoli. Scrivi la risposta nel formato Markdown richiesto dal compito. Il lanciatore deposita la risposta nel file prestabilito.

## Revisione indipendente

Leggi docs/PROTOCOL_EQ8_HMI_C_RECALIBRATION.md, scripts/eq8_hmi_protocolC.py, reviews/EQ8_R1_C2_POWER_TOOLS/lancia_protocollo_c.sh e results/EQ8_HMI/R1/FREEZE_PROTOCOL_C.json. Il protocollo C è congelato e può essere in esecuzione. Rivedi in sola lettura il lavoro fatto in assenza di Claude, compresa la continuità con il risultato osservativo A «non calibrato» per R1 e C2. Controlla in particolare:

- residui M1, media dei cinque nulli, campione fisso, appaiamento R1/C2, dipendenza temporale, trattamento di bordi e lacune e variante con errore del proxy;
- correttezza degli scenari, dei semi, dei riferimenti di tau, delle regole di adeguatezza e inferenza; riguarda anche verifiche dei file, ricezione del via, ripresa e requisito che i due riepiloghi di B precedano C;
- stati di esecuzione ricavabili dal log e rilievi a protocollo congelato. Se trovi un possibile errore che rende C inutilizzabile, indica file/riga e il test che lo rivelerebbe, precisando se richiede un emendamento o una semplice correzione prima di una nuova corsa.

Concludi con ACCETTO, MODIFICO o RESPINGO. Non alterare protocollo, codice, ricevute o prodotti. Riporta rilievi ordinati per rilevanza; separa quanto verificato da ipotesi o test che restano da fare.

## Prosecuzione della bibliografia

Parti da docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md e literature/NOTE_LETTURA_20261214/. Usa i testi primari, la documentazione dati e riferimenti verificabili. Riporta fonti e sezioni/figure. Rispetta la differenza tra contributo iniziale, trasporto e un test di dT/dt a T fissato. Integra le schede esistenti tramite una nota aggiuntiva, senza ripeterle.

1. ARISE e confronto sorgente. Verifica WangJiangLuo_ARISE_v4.md e la documentazione ARISE v4.0 (DOI 10.5281/zenodo.18830004). ARISE non offre HARP o NOAA comuni, né il T_REC. Disegna un pilota di abbinamento in sola lettura sui metadati, per stessa rotazione e distanza angolare dei baricentri di Carrington (longitudine circolare), con scelta uno-a-uno, separazione dai secondi candidati, controllo di ambiguità e confronto di stadio evolutivo. Non leggere i valori di dipolo o efficienza in ARISE per scegliere il matching. Controlla prima il catalogo HMI di Yeates 2020 per il ciclo 24 (DOI 10.7910/DVN/1Z7YMT), inclusa la disponibilità effettiva di HARP/T_REC e le definizioni delle colonne. Specifica anche la conversione di Di per unità di flusso e il segno e i fattori di normalizzazione (flusso della singola polarità o flusso unsigned totale). Il dipolo finale Df appartiene al trasporto. Le due procedure condividono HMI quando i dati sono HMI.
2. Gao 2023, DOI 10.1007/s11207-023-02117-6. Cerca una copia integrale accessibile lecitamente. Controlla le figure 2–3 e il metodo: il gradiente sembra delimitare salita, massimo e declino, ma va verificato se entra anche come covariata del tilt o se c'è un confronto a parità di ampiezza. Indica con precisione quali pagine/figure hai potuto leggere e se il testo integrale resta indisponibile. L'abstract e le didascalie sono materiale parziale.
3. Petrie 2012 e altri riferimenti mancanti. Controlla la scheda 1204.1048.md sul ponte sorgente–risposta polare e specifica che la derivata del campo polare è una grandezza diversa da dT/dt del proxy toroidale. Individua eventuali lacune concrete fra le schede del 9 e del 14 dicembre e completa soltanto quelle utili alla seconda formula.

Per i nuovi materiali, restituisci un Markdown che contenga la prosecuzione della scheda e le priorità di verifica. I risultati osservativi HMI e il protocollo C servono solo come contesto e non vanno modificati.
