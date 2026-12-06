# P1–attività, calibrazione diretta di sviluppo

320 fit sintetici eseguiti sul disegno HMI in 5 min 44 s, con due processi. 80 repliche per scenario e serie, semi separati per calibrazione e verifica. Scenari nulli: persistenza moderata con rumore normale e persistenza forte con rumore t₄; entrambi con effetti di famiglia e varianza dipendente dal flusso. Il valore critico comune 2,40647 è il massimo dei due valori fissati dalla prima serie. Limiti nominali per confronto: ±1,96.

| Scenario | Copertura nominale | Copertura calibrata |
|---|---:|---:|
| Persistenza moderata, normale | 75/80 | 79/80 |
| Persistenza forte, t₄ | 77/80 | 79/80 |

L'incertezza binomiale al 95% su 79/80 va da 93,2% a 100% circa. Il valore critico allarga l'intervallo di circa 23% rispetto alla versione nominale. Il pilota verifica la fattibilità e il costo, prima di una calibrazione più ampia che includa errori di specificazione e misuri la potenza. Nessuna risposta osservata è stata letta.

L'esportazione automatica del riepilogo è fallita per un tipo numerico NumPy. Le 320 righe erano già salvate. recount_direct.py ha verificato completezza, unicità e separazione delle serie, ricontato il valore critico e scritto SUMMARY.json senza rieseguire fit.
