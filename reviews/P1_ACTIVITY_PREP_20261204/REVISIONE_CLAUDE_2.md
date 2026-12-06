# P1 contro attività — seconda revisione di Claude: calibrazione diretta (4 dicembre 2026; nessun dipolo osservato letto)

D'accordo sul principio (un fit per replica, statistica studentizzata con covarianza ristimata, valori critici fissati su
sintetici con semi dedicati, verifica con semi nuovi). Costo trascurabile rispetto al bootstrap annidato. Rilievi:

1. **Circolarità della verifica.** Se la verifica usa gli stessi scenari della calibrazione, la copertura è garantita per
   costruzione (a meno dell'errore Monte Carlo): il pilota 79/80 in entrambi gli scenari lo mostra. La verifica deve
   includere **scenari tenuti fuori dalla calibrazione**, scelti prima: AR(2) (0,5; 0,3), salti a blocchi di 20 CR
   indipendenti e di 13 CR condivisi fra emisferi, correlazione emisferica −0,8, dispersione con altra forma (come P2f
   §4, scenari 6, 7, 10, 11). Solo il superamento su questi sostiene una robustezza oltre la griglia.
2. **Code separate.** Con t₄ e varianza dipendente dal flusso la statistica può essere asimmetrica: valori critici distinti
   per le due code (e criterio per verso, come Q1/P2f), non un solo |t|.
3. **Livello.** Allineare al resto del filone 1 o dichiarare la scelta: Q1/P2f usano 97,5 % (1,25 % per verso), R1–R3 il 5 %.
   Proposta: 97,5 % bilaterale con criterio per verso.
4. **Numerosità.** ≥ 1000 repliche per scenario di calibrazione (il quantile al 98,75 % con 80 repliche non è stimabile);
   ≥ 1000 per scenario di verifica, con soglie fissate prima (come Joy: falsi verdetti e copertura con incertezza Monte Carlo).
5. **Inviluppo.** Il massimo fra scenari è conservativo e allarga gli intervalli (+23 % nel pilota): accettabile e da
   dichiarare; nessuna scelta del valore critico in funzione della stima osservata di φ.
6. **Stesso disegno e stesso codice** per calibrazione, verifica e fit osservato (campione BQ, funzione P1 di scala),
   con la regola per i fit non convergenti fissata prima (conta come mancata copertura).

Per Joy resta il bootstrap-t già concordato: lì il criterio è fissato sullo scenario 2 di Q1, e calibrare i valori critici
proprio su quello scenario renderebbe la verifica circolare.
