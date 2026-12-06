# P1–attività, pilota sintetico di sviluppo

Usato il disegno BQ privo di risposte, 2.485 HARP, 221 CR, quattro intercette, quattro termini di latitudine, quattro pendenze di attività. 400 repliche per tre generatori nulli, seme locale di sviluppo 2026120401. Soglia nominale 5%; non è una calibrazione finale. Il generatore comprende effetti di famiglia e di rotazione ed emisfero; nello scenario peggiore AR(1) 0,9, correlazione emisferica 0,5, code t₄ e varianza dipendente dal flusso.

- La chiusura transitiva unendo famiglie e blocchi di 10 CR con entrambi gli emisferi produce solo nove componenti, e le due maggiori hanno 1.212 e 914 righe. Riportare questo limite prima di proporre il bootstrap su componenti.
- Come confronto preliminare con soli blocchi temporali, a persistenza 0,9 il sandwich a 10 CR produce 64 falsi verdetti su 400; l'HAC a ritardo 9 dà 81 su 400. La covarianza generatrice nota, usata soltanto come riferimento sintetico, dà 24 su 400. Risultati nelle altre ipotesi e dimensioni in PILOT_NULL.txt.
- Sviluppo successivo: stimare covarianza AR condivisa fra emisferi e famiglie, poi calibrare il metodo con ristima dei parametri. Il confronto con covarianza nota non convalida tale metodo. Il pilota non ha aperto dipoli o tilt osservati.
