# BQ-HMI con pendenza di Joy variabile nel tempo (v HN20): esito (2 dicembre 2026)

Fit L2 sull'intero campione (2485 HARP) autorizzati dal manifest congelato di BQ-HMI (`reviews/BQ_OBSERVED_MANIFEST_20261130_R3`,
righe full_sample variante 1), catene da 36_445_010, 4 catene, riscaldamento 300, 3000 iterazioni, thinning 6. Avvio alle
15:35 (un primo avvio alle 15:35 è stato rifiutato dal controllo d'ingresso per un albero Git non pulito; registri
`refused_*.log`). Fine 17:08. Lettura con `scripts/bq_hmi_hn20_readout.py` (`READOUT.txt`).

| Modello | Diagnostica | Controllo predittivo P2 | β (attività) | Contrasto di tilt a 16°, 25º→75º percentile |
|---|---|---|---|---|
| MQ senza v (riferimento, 30 nov) | 6/6 | non adeguato (persistenza, code) | −2,45 [−5,88; +1,06], P(β<0) = 0,916 | −0,64° [−1,55; +0,28] |
| **MQ con v HN20** | **9/9** | non adeguato (persistenza, code) | **−2,48 [−6,19; +1,28], P(β<0) = 0,905** | **−0,65° [−1,63; +0,34]** |
| M0 con v HN20 | 9/9 | non adeguato (persistenza, code) | — | — |

## Lettura

- Lasciando variare la pendenza di Joy da una rotazione all'altra nei due emisferi, il contrasto dell'attività **non cambia**
  (−0,65° contro −0,64°) e l'intervallo si allarga solo dell'8 %. Il quenching con l'attività emisferica resta **non
  rilevato**, e la stima non dipende dal permettere una variazione temporale della legge di Joy: con HMI, effetto
  dell'attività e variazione temporale della pendenza si separano senza perdita apprezzabile di precisione.
- La variazione temporale **non spiega** la persistenza dei residui e le code segnalate dal controllo predittivo: il
  modello resta «non adeguato» anche con v.
- Nessun confronto BIC con v (non autorizzato nel manifest e non supportato dal codice BIC; emendamento rinviato su
  indicazione di Codex finché HN20 non avesse dato l'esito).

**Formulazione concordata (Codex, 2 dicembre):** «il quenching non è rilevato in nessuna delle due specificazioni e la
stima è stabile alla variante HN20». −1,63° è l'estremo inferiore dell'intervallo credibile del contrasto, non un limite
superiore all'effetto. La capacità di separare in generale attività e variazione temporale di Joy resta una domanda di
identificabilità; P2 continua a segnalare persistenza e code. Nessun emendamento BIC con HN20.
