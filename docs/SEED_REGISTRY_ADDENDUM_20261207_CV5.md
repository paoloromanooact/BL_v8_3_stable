# Registro dei semi — aggiunta del 7 dicembre 2026, potenza della previsione a cinque blocchi

| Zona | Uso | Regola | Stato |
|---|---|---|---|
| 36_830_000–36_833_199 | Potenza del confronto predittivo D3 − D1 a cinque blocchi temporali, versione economica L1 (`scripts/bq_d_cv5_power.py`, punto B2 dell'accordo del 7/12) | default_rng(36_830_000 + 1000·k + r), k ∈ {0, 1, 2, 3} moltiplicatore dell'effetto del flusso, r = 0–199 | registrata il 7 dicembre, prima della corsa |
| 36_841_000–36_844_199 | Stessa simulazione di potenza con 20 blocchi (`--blocks 20`) | default_rng(36_841_000 + 1000·k + r), k ∈ {0, 1, 2, 3}, r = 0–199 | registrata il 7 dicembre, prima della corsa |
| 36_859_000 | B4, risposta sintetica L2 (t4) a 20 blocchi (`scripts/bq_d_cv20_b4.py`) | default_rng(36_859_000 + replica), replica 0 | registrato il 7 dicembre, prima della corsa |
| 36_860_000–36_899_809 | B4, job di `bq_d_a3.evaluate_block` a 20 blocchi: catene seme + c, estrazioni del punteggio seme + 10 + 2i | seme = 36_860_000 + 1000·(2·blocco + modello), modello 0 = D1, 1 = D3, blocchi 0–19 (flussi verificati disgiunti) | registrata il 7 dicembre, prima della corsa |
| 36_839_999, 36_840_999 | Selftest dello stesso script (r = 9999 con k = 0 e k = 1) | come sopra | usati il 7 dicembre |

Tutte fuori dalla concordanza Joy (36_835_000–36_835_013, 36_839_000–36_839_011), dalle zone del 3e (36_820_000–36_829_999), del 3a (36_800_000–36_800_999) e della bozza tilt–flusso–LON
(36_810_000–36_810_999).
