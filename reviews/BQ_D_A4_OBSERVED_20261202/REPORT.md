# BQ-D A4 — confronto di definizioni con Will 2024 e Sreedevi 2024: esito (2 dicembre 2026)

Ricevuta locale `reviews/BQ_D_A4_FREEZE_20261202/RECEIPT.json` (SHA-256 0c677ea1…, commit 16987ea, via dell'utente),
corsa 15:00:16–15:01:08, 51 s, modalità completa (`quick: false`). Analisi **descrittiva**, non cieca, fuori da ogni
verdetto. Contrasti di tilt a |λ| = 16° fra classi grandi e piccole; «±» = errore raggruppato per famiglia salvo dove
indicato. Per il §5 il confronto L1 di BQ-D non si legge come rilevazione (G_floor oltre soglia).

## C0, sequenza (D2 in L1 salvo S5)
| Passo | HARP | β_ℓ (gradi per decade) | Ottimo |
|---|---:|---|---|
| S0 BQ-D D3, primari | 2485 | +9,48 ± 3,34 | confermato |
| S1 senza multi-NOAA (A2b) | 1944 | +6,95 ± 4,55 | confermato |
| S2 D2, senza attività | 1944 | +5,78 ± 4,50 | confermato |
| S2c insieme comune | 1937 | +5,50 ± 4,52 | confermato |
| S3 record di controllo (USFLUX massimo) | 1937 | −2,98 ± 4,43 | **non confermato** |
| S4 USFLUX come misura | 1937 | −2,00 ± 4,14 | **non confermato** |
| S5 Joy per classi alla Will (cicli 24–25) | 1937 | contrasto +0,07 ± 1,33 gradi | — |

## C1, Will (record di controllo, senza multi-NOAA, classi per ciclo ed emisfero)
| Variante | Contrasto a 16° | Lettura |
|---|---|---|
| ciclo 24, con intercetta (principale) | +1,34 ± 1,53 (OLS 1,52) | non distinguibile da zero |
| ciclo 24 N / S | +1,01 ± 2,10 / +2,10 ± 2,31 | non distinguibile da zero |
| ciclo 24 senza anti-Hale | +2,45 ± 1,55 | non distinguibile da zero |
| ciclo 25 | +1,66 ± 1,66 | non distinguibile da zero |
| cicli 24–25 | +1,68 ± 1,11 | non distinguibile da zero |
| ciclo 24 forzato / cicli 24–25 forzato | +1,59 ± 1,41 / **+2,23 ± 0,99** | non distinguibile / supplementare oltre 2 errori |

## C2, Sreedevi (finestra ±55°, 80 % del picco)
- 3701 HARP; 2064 con un solo record valido nella finestra; media su due record per 204 (P1) e 111 (USFLUX).
- **Fig. 6, rapporto delle medie:** a = +0,76 ± 0,97 °/10²² Mx (P1), +1,12 ± 0,88 (USFLUX), contro (3,19 ± 0,75) di Sreedevi.
- **Fig. 7, Joy per terzili con intercetta:** contrasto +1,49 ± 1,14 (P1), +1,73 ± 1,15 (USFLUX): non distinguibili da zero.

## C3, contrasti previsti dai coefficienti BQ (classi di Will del ciclo 24)
S0 +1,76 ± 0,62; S1 +1,29 ± 0,85; A1 +1,03 ± 0,47 (errore equivalente dall'intervallo); A2a +1,99 ± 0,62;
S2 +1,07 ± 0,84; S2c +1,02 ± 0,84; S3 −0,65 ± 0,97; S4 −0,47 ± 0,98 (S3, S4 con ottimo non confermato).

## Lettura descrittiva
- Con le definizioni di Will il contrasto sul nostro campione è positivo ma non distinguibile da zero (+1,34 ± 1,53),
  come riportato da Will. Il contrasto implicito nel coefficiente BQ-D sugli stessi gruppi (+1,76 ± 0,62) è compatibile
  con esso e più preciso sotto il modello BQ-D. I due confronti usano record e metodi diversi: dai soli errori standard
  non si può attribuire la differenza di conclusione al raggruppamento per classi.
- Con le definizioni di Sreedevi la pendenza del rapporto delle medie è minore della loro e non distinguibile da zero.
- **Il fit sul record di controllo** (massimo di USFLUX, fino a 60° dal meridiano) **è inconclusivo**: S3 e S4 danno
  stime puntuali negative, ma gli ottimi non sono confermati; il cambio di segno resta un esito provvisorio. Effetti di
  proiezione lontano dal meridiano non sono separati da questa analisi.
- Nel complesso, l'associazione positiva fra flusso e pendenza di Joy non è robusta: non è una rilevazione per il §5,
  si riduce senza HARP multi-NOAA, e sul record di controllo il fit è inconclusivo.

## Rilievi di Codex arrivati dopo la corsa (2 dicembre)
1. Il controllo della ricevuta accetta `approval`/`not_blind` nulli e `inputs_sha256` vuoto, e non copre tutte le
   dipendenze (es. `bq_cv_psi_smc.py`, `bq_observed.py`). In questa corsa la ricevuta aveva tutti i campi compilati;
   lo stato completo dei file è comunque fissato dal commit 16987ea.
2. `--quick` non è rifiutato con una ricevuta osservativa; questa corsa non l'ha usato (`quick: false`).
3. S5 usa l'insieme comune sui cicli 24–25, mentre i contrasti C3 di S2–S4 usano le classi di C1 del ciclo 24: la
   sequenza S0–S5 non è riferita allo stesso insieme e alle stesse classi. Emendamento non cieco (contrasti S0–S4
   ricalcolati sulle classi di S5) **in coda**: non risolverebbe la mancata conferma degli ottimi. Per ora C3 (ciclo 24)
   e S5 (cicli 24–25) si presentano come **confronti separati**.

Correzioni di formulazione di Codex alla lettura (2 dicembre, dopo la prima versione di questo rapporto): compatibilità
dei due contrasti senza attribuzione al raggruppamento; fit sul record di controllo inconclusivo.
