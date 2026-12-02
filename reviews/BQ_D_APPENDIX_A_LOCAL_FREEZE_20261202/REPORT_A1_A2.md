# Appendice A BQ-D — A1, A2a, A2b

2 dicembre 2026. Fit osservativi avviati alle 11:21:51 e conclusi alle 11:49:26, ora italiana.
Congelamento locale alle 11:19:58, ricevuta SHA-256
`1014aecb36414627753b6e4962e8318a7dbe024cbe131107439cf17d7d0a4396`.

| Verifica | Record | Coefficiente del flusso (gradi per decade) | Risultato, sotto il modello |
|---|---:|---|---|
| A1, L2 Student t₄ | 2485 | +5,56, IC credibile 95% [+0,64; +10,49], P(βₗ > 0) = 0,9867 (MCSE 0,00044) | Il segno positivo regge nella t₄. D1 e D3 superano 6/6 diagnostiche. P2 giudica entrambi non adeguati. |
| A2a, L1 con USFLUX nel termine sulla media | 2485 | +9,19 ± 2,85 (errore standard GLS condizionato) | D3 favorito con tutte le penalità (ΔBIC euristico −4,80 / −4,22 / −2,38). |
| A2b, L1 escludendo HARP con più numeri NOAA | 1944 | +6,95 ± 4,55 (errore standard GLS condizionato) | D1 favorito con tutte le penalità (ΔBIC euristico +3,07 / +3,65 / +5,25). |

In A1 P2 segnala persistenza e code per D1 (p 0,0025 e 0,004) e per D3 (p 0,0025 e 0,006).
In A2a/A2b gli ottimi di D1 e D3 sono confermati. In A2b il coefficiente puntuale resta positivo, con incertezza
maggiore, e il confronto tra modelli cambia. Il sottocampione mantiene le HARP senza numero NOAA, la cui
molteplicità resta ignota. La sensibilità al campione resta parte del risultato.

Le impronte dei tre prodotti in RESULTS.sha256 coincidono. Tutti usano la ricevuta locale e la stessa risposta
della fase 1 (A2b applica poi la selezione registrata). Il confronto resta preliminare fino alle prove
sintetiche §5. A3 risponderà separatamente alla domanda predittiva e attende la sua ricevuta.

Per il deposito successivo, vedere FROZEN/LOCAL_FREEZE_PROCEDURE.md e conservare insieme questa nota, la ricevuta,
RUN.log, le impronte e i tre risultati.
