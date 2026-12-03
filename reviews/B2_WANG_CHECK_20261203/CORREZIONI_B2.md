# B2 — correzioni (3 dicembre 2026, sera, Claude; concordate con Codex)

`DEFINIZIONI_B2.md` resta invariato: è la dichiarazione scritta prima del calcolo, con SHA-256 055fbf6b…
Le correzioni sotto valgono per quel file e per `RISULTATO_B2.md`. Scambio con Codex: `CODEX_CORREZIONI_20261203/`.

## C1. Data della v2 (errore)
La v2 di arXiv:2512.17359 è stata depositata il **28 marzo 2026** (08:53 UTC), non il 31 marzo. Codex l'aveva già segnalato.

## C2. La v1 è verificata: la previsione precede il mese bersaglio
- arXiv:2512.17359**v1**, depositata il **19 dicembre 2025** (08:55 UTC). Copia per uso interno: `literature/pdf/2512.17359v1.pdf`.
  Il suo SHA-256 è in `SHA256SUMS.txt` di questa cartella.
- Pagina 6, Tabella 1 (B_t=6y, media 60°–75°, ciclo 25 previsto): Nord **−0,72 ± 0,21 G**, Sud **1,96 ± 0,21 G**,
  come nella v2.
- §3.3 della v1: «by March 2026, the northern polar field averaged over 60°−75° remains weak at only −0.72 ± 0.21 G».
  Riassunto della v1: il campo Nord «is expected to decline sharply until March 2026».
- La previsione è quindi stata resa pubblica circa tre mesi prima del mese bersaglio. Il limite 2 di `RISULTATO_B2.md`
  («v1 non verificata») è **rimosso**.

## C3. Condizione iniziale: esistono due versioni della mappa CR 2303
- La copia locale usata in B2 (`hmi.synoptic_mr_polfil_720s.2303.Mr_polfil.fits`) ha DATE 2026-04-21, con N_EXTRAP = 1
  e S_EXTRAP = 0.
- L'archivio statico JSOC (`jsoc1.stanford.edu/data/hmi/synoptic/hmi.Synoptic_Mr_polfil.2303.fits`, scaricato il 3/12/2026)
  ha DATE 2025-11-08, con N_EXTRAP = 1 e S_EXTRAP = 1. Differenza massima pixel per pixel: 0,6 G.
- La versione di novembre 2025 è plausibilmente quella disponibile a Wang («most recent HMI synoptic magnetogram»).
  Non è dimostrato. L'effetto sulla persistenza è riportato in `CONTROLLI_POSTERIORI_B2.md`.
