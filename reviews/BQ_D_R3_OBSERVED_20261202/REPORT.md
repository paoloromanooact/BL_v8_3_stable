# BQ-D R3 — la dipendenza dal flusso sul record al massimo di flusso osservato: esito (2 dicembre 2026)

Ricevuta 2804b051… (commit 42a8460, via dell'utente «via R3 e R5»), corsa 17:18–17:20. Non cieca (tilt dei record di
controllo già letti in A4).

## R3a — record di controllo (USFLUX massimo entro ±60°), 1937 HARP comuni senza multi-NOAA

| Stima | β̂_ℓ (gradi per decade) | p bootstrap / ottimo |
|---|---|---|
| OLS D3, flusso P1 | −0,65 ± 4,33 | 0,87 |
| OLS D3, USFLUX | +0,19 ± 4,08 | 0,96 |
| OLS D2, flusso P1 | −0,99 ± 4,42 | 0,81 |
| L1 D2, flusso P1, 100 partenze | −2,98 ± 4,43 | **ottimo confermato** |
| L1 D2, USFLUX, 100 partenze | −2,00 ± 4,14 | ottimo non confermato |

- Il valore di A4 (S3, −2,98) era corretto numericamente: con 100 partenze l'ottimo è confermato allo stesso valore.
- Sui record al massimo di flusso la dipendenza dal flusso è **vicina a zero** (−0,7 ± 4,3 con OLS robusto), mentre sui
  record al meridiano centrale delle stesse HARP è positiva (S2c di A4: +5,50 ± 4,52; R1 sull'intero campione +8,32 ± 3,28).

## R3b — confronto appaiato vicino al meridiano (potenza 13 % a una differenza di 8)

| Soglia sul record di controllo | Coppie | β̂_ℓ primario | β̂_ℓ controllo | Differenza (controllo − primario) | p |
|---|---:|---|---|---|---:|
| 40° (principale) | 476 | −1,72 ± 9,88 | −10,60 ± 10,17 | −8,88 ± 10,35 | 0,41 |
| 30° | 262 | −8,28 ± 10,75 | −27,34 ± 13,09 | −19,06 ± 13,08 | 0,13 |
| 50° | 954 | +3,27 ± 6,71 | −3,38 ± 6,79 | −6,65 ± 8,70 | 0,44 |

Le differenze non sono distinguibili da zero; con questa potenza l'esito dice poco e non sostiene la spiegazione per
proiezione. Nei sottoinsiemi appaiati anche la stima sui record primari è incerta e vicina a zero.

## Lettura

La dipendenza positiva dal flusso si trova con la misura al passaggio al meridiano centrale, non con la misura al
massimo di flusso osservato. Insieme a R5b (stima più bassa senza le HARP misurate dopo il massimo) suggerisce che
**l'associazione dipende dal momento della misura** nella vita della regione. Non è stabilito se per un effetto fisico
(evoluzione del tilt) o di misura (proiezione, centroidi): resta una questione aperta, da dichiarare nell'articolo.
