# BQ-HMI — resoconto del pilota sintetico del 27–29 novembre 2026

Sul blocco 8 da 395 record, il limite di 200 estrazioni di ψ ha lasciato i quattro punteggi predittivi sotto il requisito di ESS dei pesi. La diagnostica successiva per L2 ha superato le soglie per M0 e MQ a 320 estrazioni e le ha confermate a 400. I risultati servono a dimensionare il calcolo sul disegno HMI con risposte simulate.

## Disegno e limite di 200 estrazioni

Blocco 8 (indici 177–198 del disegno), generatore G1, replica 0, M0 e MQ senza variazione temporale di Joy (`v=none`), likelihood L2 e L3. Le quattro corse si sono svolte in serie, con 1.000 particelle per stima SMC e una seconda stima ogni dieci estrazioni di ψ. Il gate richiedeva fit di training valido, ESS dei pesi ≥ 100 e MCSE del log score ≤ 0,10.

| Likelihood | Modello | ESS dei pesi | MCSE | Fit (min) | SMC (h) | Tempo di parete |
|---|---|---:|---:|---:|---:|---:|
| L2 | M0 | 64,47 | 0,1037 | 6,07 | 4,355 | 4 h 27 min 43 s |
| L2 | MQ | 77,18 | 0,0931 | 5,83 | 4,215 | 4 h 19 min 13 s |
| L3 | M0 | 79,99 | 0,0854 | 5,89 | 4,283 | 4 h 23 min 13 s |
| L3 | MQ | 66,10 | 0,1003 | 6,07 | 4,312 | 4 h 25 min 14 s |

Tutti i fit hanno superato la diagnostica del training. L'ESS è rimasto sotto 100 in tutte le corse e due MCSE hanno superato 0,10. I driver sono arrivati al tetto con `score_not_established`. I due gate sono rimasti chiusi e il supervisore ha ammesso zero blocchi di estensione. La coda ha occupato 17 h 35 min di parete (23,9 min di fit e 17,17 h di SMC nei timer interni). [Log della coda](../reviews/BQ_WEEKEND_20261127/RUNS/queue.log) · [Metadati e checkpoint](../reviews/BQ_WEEKEND_20261127/RUNS/) · [Resoconto del supervisore](../reviews/BQ_WEEKEND_20261127/SUPERVISOR_COPY/RESOCONTO.jsonl)

## Diagnostica L2 con tetto a 400 estrazioni

Il supervisore ha rilanciato da zero i due fit L2 sullo stesso disegno e con gli stessi semi e parametri SMC. I punteggi, gli ESS e gli MCSE a 200 coincidono con quelli del pilota. A 240 l'MCSE era già sotto soglia per entrambi, con ESS 80,35 (M0) e 95,73 (MQ). Il primo checkpoint utile per entrambi è stato 320.

| Modello | ESS a 320 | MCSE a 320 | ESS a 400 | MCSE a 400 | Fit (min) | SMC fino a 400 (h) |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 114,05 | 0,0677 | 149,70 | 0,0635 | 5,72 | 8,574 |
| MQ | 127,29 | 0,0602 | 163,63 | 0,0539 | 5,88 | 8,365 |

A 400 i due driver riportano `ok` e gli hash dei sorgenti risultano invariati durante ciascuna corsa. La diagnostica ha impegnato 16,94 h di SMC e 11,6 min di fit. Il supervisore ha registrato circa 17 h 8 min dalla decisione di eseguirla al termine. L'intera sequenza del weekend è andata dalle 17:02 del venerdì alle 03:45 della domenica (circa 34 h 44 min, ora locale). I tempi SMC della tabella provengono dai metadati finali. [Checkpoint M0](../reviews/BQ_WEEKEND_20261127/SUPERVISOR_COPY/L2_M0_400/CHECKPOINTS.csv) · [Checkpoint MQ](../reviews/BQ_WEEKEND_20261127/SUPERVISOR_COPY/L2_MQ_400/CHECKPOINTS.csv) · [Resoconto del supervisore](../reviews/BQ_WEEKEND_20261127/SUPERVISOR_COPY/RESOCONTO.jsonl)

## Implicazioni per le decisioni successive

- Il risultato L2 riguarda la precisione numerica su una risposta simulata G1 del blocco 8. La precisione L3 a 400 rimane da misurare. Il confronto osservativo del quenching resta una fase successiva.
- Per L2, il confronto del 30 novembre parte dal blocco 5, con G0/G1 × M0/MQ, una corsa alla volta e arresto al primo checkpoint valido fra 240, 320 e 400. Il blocco 6 si apre solo se tutte e quattro le corse del 5 superano il riconteggio e le soglie. L'ammissione dipende dalla precisione e dalla validità tecnica. Il costo si misura sulle quattro corse effettive di ciascun blocco a chiusura. [Runner dei blocchi](../reviews/BQ_BLOCKS_L2_20261130/run_blocks.py)
- A macchina libera, la prova rapida precede il confronto L2 fra 500 e 1.000 particelle. Il confronto misura tempo per stima e contributo del rumore SMC a parità di estrazioni di ψ sul blocco 8. Le 1.000 particelle restano il riferimento del pilota in corso. [Script del confronto](../scripts/bq_smc_particles_500.py) · [Ripresa operativa](CODEX_NEXT_SESSION_20261130.md)
