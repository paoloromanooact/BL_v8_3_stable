# Code dei residui per terzile di flusso HMI

Diagnosi esplorativa del 5 dicembre 2026. Si usano i residui standardizzati del fit centrale M0 L1 già pubblicati in JOY_SLOPES_AND_RESIDUALS.json e il rumore predittivo indipendente t₄ standardizzato a varianza unitaria del modello L2. Un estremo ha |r| > 3.

Per le repliche L2 la probabilità di superamento è uguale in ogni fascia dopo la standardizzazione. Vale P(|t₄| > 3√2) = 1.324%. Per un terzile di n record la distribuzione predittiva del conteggio è binomiale. Come controllo, la frequenza media nelle 2.000 repliche aggregate registrate è circa 1,3% in entrambi i modelli.

| Terzile di flusso | Estremi M0 L1 | Frequenza (%) | Conteggio medio L2 | Intervallo predittivo centrale 95% L2 |
|---|---:|---:|---:|---:|
| Basso | 0/829 | 0.00 | 10.97 | 5–18 |
| Medio | 15/828 | 1.81 | 10.96 | 5–18 |
| Alto | 19/828 | 2.29 | 10.96 | 5–18 |

Nel fit centrale M0 il terzile alto mostra un eccesso rispetto al riferimento t₄ e il terzile basso un difetto. Il terzile medio è entro l'intervallo centrale. Questa localizzazione usa un confronto descrittivo tra residui del fit centrale L1 e riferimento teorico L2. Gli intervalli descrivono i conteggi attesi nelle repliche e non misurano l’incertezza del fit né costituiscono un nuovo test calibrato.

Il controllo predittivo L2 originale usa le precisioni latenti della stessa iterazione. DRAWS.npz conserva psi, chain e iteration. PPC.csv conserva le statistiche aggregate delle code. Questi prodotti non permettono di ricostruire il confronto osservato L2 per terzile o di attribuire la stessa struttura a MQ. Nessun fit è stato rilanciato.
