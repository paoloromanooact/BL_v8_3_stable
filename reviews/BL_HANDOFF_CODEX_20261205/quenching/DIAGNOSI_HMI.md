# Quenching HMI — diagnosi predittiva dai fit salvati

5 dicembre 2026. Riconteggio descrittivo di 2.000 estrazioni predittive per modello. M0 ha pendenza di Joy senza dipendenza dall’attività emisferica. MQ aggiunge tale dipendenza. Il conteggio confronta la replica con il valore sui dati per ciascuna estrazione.

| Modello | Statistica | Mediana sui dati | Mediana nelle repliche | Repliche ≥ dati |
|---|---|---:|---:|---:|
| M0 | Persistenza | 0.187 | 0.000 | 6/2000 |
| M0 | Code (%) | 2.213 | 1.328 | 3/2000 |
| MQ | Persistenza | 0.188 | -0.006 | 6/2000 |
| MQ | Code (%) | 2.213 | 1.328 | 4/2000 |

La persistenza e la frequenza dei residui estremi sono simili sui dati con entrambi i modelli. Le repliche raggiungono raramente i valori osservati. Il termine di attività, nella forma già stimata, lascia visibili entrambi gli scarti predittivi. Il conteggio riproduce le probabilità di coda registrate nei SUMMARY.json.

Il diagnostico separato al fit centrale M0 indica che i residui estremi si concentrano nei due terzili di flusso superiori (0/829 nel terzile basso, 15/828 nel medio, 19/828 nell’alto). Questo risultato è descrittivo e riguarda M0. La stratificazione per flusso serve a localizzare lo scarto tra dati e repliche in una successiva diagnosi.

Fonti locali: BQ_HMI_OBSERVED_20261130/L2_M0/PPC.csv, L2_MQ/PPC.csv, rispettivi SUMMARY.json e JOY_SLOPES_AND_RESIDUALS.json. Nessun fit è stato rilanciato e non sono state modificate le regole del protocollo.
