# BQ-D R5 — contaminazione a basso flusso e offset di fase (BOZZA, non congelata)

2 dicembre 2026, Claude, con le scelte di Codex dello stesso giorno, a partire dall'aggiornamento bibliografico
`docs/LITERATURE_UPDATE_TILT_FLUX_20261202.md`. Si congela con una ricevuta locale prima di leggere i tilt.

**Non cieca, dichiarato:** scritta dopo R1 (+8,32 ± 3,28; bootstrap p = 0,012) e R2 (+7,90 ± 3,44, p = 0,025) sugli stessi dati.

## Domande (dalla letteratura)

1. **Contaminazione a basso flusso** (Sreedevi et al. 2025, arXiv:2509.17157, §4.1): frammenti e regioni in decadimento hanno
   flusso basso e γ0 vicino a zero; la loro presenza basta a creare una dipendenza positiva della pendenza dal flusso.
   La dipendenza di R1 regge alzando la soglia di flusso?
2. **Offset di fase additivo** (Will et al. 2024, Tab. 1 e §3.2): il tilt medio cresce di circa 3,5° durante l'emersione,
   mentre la pendenza cambia poco. Il nostro modello non ha intercetta: un offset di fase correlato al flusso potrebbe
   passare in β_ℓ. La dipendenza regge con un'intercetta per classe di fase?

## Varianti (un fattore alla volta; inferenza come R2)

| Variante | Campione | Modello | Ruolo |
|---|---|---|---|
| **R5a** | Φ_P1 ≥ 3×10²¹ Mx (1771 HARP) | D3 (come R1) | principale per la domanda 1 |
| R5a-5 | Φ_P1 ≥ 5×10²¹ Mx (1377 HARP) | D3 | sensibilità |
| **R5b** | senza le HARP misurate dopo il massimo di flusso osservato (classe «dopo» di R2) | D3 | controllo separato per la domanda 1 |
| **R5c** | intero (2485) | D3 + termini di pendenza di fase di R2 + **intercette per classe di fase** (1[in emersione], 1[dopo il massimo]; riferimento «vicino al massimo») | principale per la domanda 2 |

Le soglie e l'esclusione sono controlli di sensibilità: Sreedevi identifica frammenti e regioni in decadimento dalle
traiettorie del flusso, che noi non abbiamo (dichiarato).

## Inferenza e calibrazione (come R2)

OLS, wild cluster bootstrap ristretto (999 repliche, gruppi emisfero × 10 rotazioni, β_ℓ = 0 imposto), p bilaterale.
Calibrazione prima della ricevuta per **ciascuna** variante sul proprio disegno: generatori del §5 sul disegno completo,
poi le righe della variante; semi `default_rng(36_499_000 + 200·indice del generatore + replica)`, repliche 0–199, bootstrap
di ogni replica `default_rng((seme, 1))`; soglia ≤ 16 rifiuti su 200 sotto G_none, G_a, G_floor. Bootstrap del dato
osservato `default_rng(36_498_950)` (fuori da ogni zona usata). Verdetto ricontato dal CSV (p < 0,05 e flag coincidenti).

## Lettura (fissata ora)

Per ciascuna variante calibrata: «dipendenza dal flusso rilevata» se p < 0,05 (con il segno), altrimenti «non rilevata»
(non «assente»); si riporta sempre β̂_ℓ ± errore e la variazione rispetto a R1 (+8,32). Variante non calibrata: nessuna
lettura. Per R5c si riportano anche le intercette di fase (gradi di tilt), da confrontare con l'offset di circa 3,5° di Will.

## Calibrazione eseguita (2 dicembre, prima di ogni ricevuta, nessun dato letto)

`reviews/BQ_D_R5_CALIBRATION_20261202`, rifiuti su 200 (G_none / G_a / G_floor; potenza G_l a β_ℓ = −5 / G_l_small a −2,5):
- R5a (3×10²¹): 10 / 7 / 9; potenza 77 / 31 — calibrata;
- R5a_5 (5×10²¹): 8 / 11 / 13; potenza 50 / 13 — calibrata;
- R5b (senza «dopo il massimo»): 11 / 12 / 13; potenza 58 / 23 — calibrata;
- R5c (intercette di fase): 9 / 8 / 12; potenza 124 / 42 — calibrata.
Nei sottocampioni la potenza scende (meno HARP e meno leva sul flusso): un esito «non rilevata» in R5a_5 o R5b sarà poco
informativo e va letto con la stima e l'errore.

## Ricevuta

Schema `bq-d-r5-local-v1`, controlli come R2–R4 (campi non vuoti, elenco esatto di codice con dipendenze e input, CSV e
JSON della calibrazione). Costo: calibrazione alcuni minuti, dato osservato secondi.
