# Joy 25 meno 24 a 16° dai fit L1 archiviati

4 dicembre 2026. Media dei due emisferi a peso uguale, sull'intero campione BQ di 2485 regioni. Il calcolo usa i coefficienti già archiviati e la loro covarianza GLS con i parametri di covarianza fissati al fit. Gli errori e i contrasti per emisfero sono stati verificati contro JOY_SLOPES_AND_RESIDUALS.json.

| Fit | Differenza di pendenza per unità di sin latitudine | Differenza di tilt a 16° (intervallo nominale 95%) |
|---|---:|---:|
| M0 | +5,69 ± 4,56 | +1,57° [−0,90°; +4,03°] |
| MQ, ad attività fissata | +6,11 ± 4,35 | +1,69° [−0,67°; +4,04°] |

Le stime puntuali indicano una legge di Joy più ripida nel ciclo 25. Entrambi gli intervalli includono zero. Le finestre di fase del campione intero differiscono fra i due cicli. Gli intervalli non incorporano l'incertezza sulla covarianza né una calibrazione specifica del contrasto. Il risultato è descrittivo e distinto da Q1, che usa pesi di flusso e una finestra di fase ristretta. La nuova verifica nella finestra simmetrica è definita nella bozza.

Script readout_l1.py, risultato numerico JOY_L1_READOUT.json. Il calcolo non legge tilt né riesegue i fit.
