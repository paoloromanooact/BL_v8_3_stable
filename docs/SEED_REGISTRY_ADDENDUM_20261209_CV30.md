# Addendum al registro dei semi — potenza del confronto D3 − D1 a 30 blocchi (9 dicembre 2026)

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 37_110_000–37_113_199 | Potenza del confronto predittivo D3 − D1 con 30 blocchi temporali, versione L1 (`scripts/bq_d_cv5_power.py --blocks 30`; disegno del B4-30) | default_rng(37_110_000 + 1000·k + r), k ∈ {0, 1, 2, 3} moltiplicatore dell'effetto del flusso, r = 0–199 | registrata il 9 dicembre, prima della corsa |
| 37_119_999, 37_120_999 | Selftest dello stesso script (r = 9999 con k = 0 e k = 1) | come sopra | usati il 9 dicembre |

Zona riservata 37_110_000–37_120_999, libera al 9/12: nessun intervallo registrato o usato nei codici (controllato con grep su
`scripts/`, `docs/`, `python/`); fuori dalle zone del B4-30 (37_020_000–37_079_999), del 3f (37_090_000–37_090_999) e del 3g
(37_100_000–37_100_999).
