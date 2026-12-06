# P1–attività: collaudo bootstrap-t

Nullo esterno AR(1) φ=0,9, correlazione emisferica 0,5, effetto di famiglia, residui t₄ e varianza dipendente dal flusso. Il bootstrap interno è gaussiano dal modello stimato, così lo stress test resta esterno al modello di lavoro. Nessuna risposta HMI letta. 12 repliche esterne, 39 interne per esterna, quattro processi, 480 fit, nessun fallimento.

Entrambi gli intervalli coprono 0 in 12/12 casi. Le ampiezze mediane sono 3,664 per mille per l'intervallo diretto e 4,202 per mille per il bootstrap, +14,7%. Questi casi non stimano con precisione la copertura e non convalidano la procedura.

Tempo reale del lotto circa 273 s. Se il rendimento aggregato resta lo stesso, un solo scenario a 1.000 esterne e 199 interne richiederebbe circa 32 ore di orologio. È un'estrapolazione sul parallelismo di questo collaudo, non un limite dell'hardware.

Proposta per la revisione: confrontare con l'alternativa studentizzata a calibrazione sintetica diretta, un solo fit per replica con covarianza ristimata. Vedere OPZIONE_CALIBRAZIONE_DIRETTA.md. La validazione richiede semi distinti da quelli di calibrazione e valori critici fissati prima di vedere i dipoli osservati.
