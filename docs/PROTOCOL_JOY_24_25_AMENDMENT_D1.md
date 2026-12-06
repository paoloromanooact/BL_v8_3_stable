# Joy 24–25 — emendamento D1: deriva lenta della pendenza senza salto (§4, punto 3)

Stato: **congelato** il 6 dicembre 2026 (commit di congelamento, SHA di questo testo e dello script nella ricevuta
`docs/PROTOCOL_JOY_24_25_AMENDMENT_D1_FREEZE.json`). Scritto da Claude dopo la decisione congiunta con Codex
(`reviews/REVISIONE_MUTUA_20261206/RISPOSTA_CODEX_4_PIANO.txt`, punto 1); revisione di Codex (`RISPOSTA_CODEX_5_D1.txt`),
correzioni applicate e confermate (`RISPOSTA_CODEX_8_D1_FINALE.txt`, via tecnico), via dell'utente il 6/12.
Genitore: `docs/PROTOCOL_JOY_24_25.md` e la sua ricevuta (`docs/PROTOCOL_JOY_24_25_FREEZE.json`). Protocollo, codice
congelato (`scripts/joy_24_25.py` e moduli, SHA nella ricevuta) e registro dei semi principale restano intatti.

## 0. Perché e che cosa è noto (non cieco, dichiarato)

Il §4 elenca la validazione "prima del fit osservato, in quest'ordine". Il punto 3 chiede uno scenario di deriva lenta
della pendenza senza salto, con il vero contrasto medio sul disegno calcolato prima di valutare la copertura. Il codice
congelato non contiene questo scenario: `SCEN` ha solo il nullo critico, la robustezza e gli effetti noti. Serve quindi
codice nuovo.

Noti al momento della bozza:
- tutto ciò che il protocollo dichiara non cieco (Q1, lettura descrittiva L1 del 4/12, verifica predittiva L2);
- l'esito del nullo critico (b92bd50: 23 falsi verdetti su 1000, 977 coperture; superato);
- la robustezza: q1s8 14 falsi e 486 coperture; q1s5 15 falsi e 485 coperture.

Gli effetti noti (eff24, eff48) sono in corso: nessun verdetto è stato letto. Il collaudo di D1 (selftest) ha prodotto
2 repliche con B = 79 sulle repliche 5000–5001 (semi 36 755 000–36 755 001, disgiunti da quelli della serie 0–499) e ne
ha visto lo stato; il primo collaudo del 6/12 aveva usato le repliche 0–1 della serie, con B = 79 invece di 399
(dichiarato, nessun effetto sulla serie, che usa B = 399). **Il fit osservato sulla finestra
simmetrica non è stato eseguito.** Il disegno usa solo i metadati della finestra simmetrica (CR, sin λ, ciclo, emisfero),
non le risposte osservate.

## 1. Scenario

- **Generatore:** il nullo critico (Q1 scenario 2: `p2f_validation.responses`, s = 2, Δ = 0) più una pendenza che varia
  linearmente con la rotazione di Carrington, uguale nei due emisferi e continua attraverso i cicli:
  y = γ + β · (CR − CR_ref) · sin λ. Nessun salto al confine fra i cicli.
- **Vero contrasto medio sul disegno**, calcolato prima delle repliche:
  - la pendenza di ogni cella è la media della pendenza che varia, pesata con sin² λ sui record della cella (cioè la
    pendenza dei minimi quadrati senza intercetta del termine di deriva su sin λ);
  - Δ_true = [(k₂₅N − k₂₄N) + (k₂₅S − k₂₄S)]/2, come nel §1 del protocollo;
  - CR_ref è la CR media pesata con sin² λ, così la deriva non sposta la pendenza media.
- **Ampiezza:** β è fissato in modo che Δ_true = −2,4 per unità di sin λ, come l'effetto noto più piccolo del §4.2.
  - Sul disegno β = −0,016465 per CR, con CR_ref = 2211,60.
  - Le pendenze aggiunte alle celle sono +1,39 (24N), +1,29 (24S), −1,08 (25N) e −1,04 (25S).
- **Procedura:** quella congelata (fit, intervallo bootstrap con B = 399, regola di sostituzione, verdetti, ripresa con
  manifest), senza modifiche.
- **Repliche:** 500 repliche esterne.
- **Semi:** formula congelata con indice di scenario 5, cioè 36 750 000 + replica; il selftest usa le repliche 5000–5001. Sono fuori dalla zona Joy registrata
  e sono registrati in `docs/SEED_REGISTRY_ADDENDUM_20261206.md`.

## 2. Implementazione

`scripts/joy_24_25_drift.py` importa `scripts/joy_24_25.py` **senza modificarlo** e aggiunge lo scenario alle tabelle
del codice congelato, solo nel proprio processo e nei processi figli. Il manifest della serie fissa anche l'impronta di
questo script. Prima di calcolare, `--calibrate` controlla:
- le impronte della ricevuta Joy (protocollo, registro principale, codice) e il campione (impronta delle chiavi e
  numero di HARP della ricevuta);
- la ricevuta D1 (testo, script, genitore, dichiarazione di non cecità).

Selftest (12/12 dopo la revisione di Codex del 6/12):
- disegno di 2187 HARP;
- Δ_true = −2,4 per costruzione e uguale ai minimi quadrati per cella;
- nessuno spostamento medio della pendenza;
- generatore = nullo con le stesse estrazioni più il termine di deriva;
- scenari congelati invariati;
- semi disgiunti;
- manifest con l'impronta dello script;
- file congelati intatti;
- prova completa di 2 repliche (5000–5001) con B = 79 attraverso la `calibrate` congelata;
- campione uguale a quello della ricevuta Joy.

## 3. Che cosa si riporta e come si legge (fissato prima)

Si riportano:
- coperture di Δ_true su 500, con incertezza Monte Carlo;
- verdetti (supportato / opposto / non distinguibile / non valido);
- Δ stimato medio e scarto da Δ_true.

Lettura, decisa prima della corsa:
- **Soglia prefissata: copertura ≥ 482/500** (96,4 %, contro il 96,5 % del nullo critico, 965/1000).
  - Sopra soglia: si documenta che, in questo scenario, gli intervalli coprono Δ_true.
  - Sotto soglia: si documenta una copertura insufficiente, **senza attribuirne la causa** dal solo conteggio.
  - Lo scarto medio fra Δ stimato e Δ_true si riporta in entrambi i casi (revisione Codex del 6/12).
- **In ogni caso:** un verdetto "supportato" con questa deriva mostra che un contrasto medio non nullo **non distingue un
  salto al confine da una deriva continua** (già dichiarato al §1 del protocollo).

Lo scenario serve all'interpretazione e **non blocca** il fit osservato: per il §4 solo il nullo critico ha l'arresto.
Si esegue comunque prima del fit, come chiede l'ordine del §4.

## 4. Esecuzione e risorse

Una corsa notturna (notte 7→8 se libera), 6 processi, circa 6 ore come gli effetti noti, nessun'altra corsa pesante
insieme. Unità `systemd-run --user` con MemorySwapMax=0. Comando:
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_drift.py --calibrate --reps 500 --workers 6 --out reviews/JOY_24_25_DRIFT_<data>`.
Il fit osservato sulla finestra simmetrica segue l'8 dicembre.

## 5. Ricevuta D1

`docs/PROTOCOL_JOY_24_25_AMENDMENT_D1_FREEZE.json` con questi campi:
- `sha256`: testo congelato `docs/PROTOCOL_JOY_24_25_AMENDMENT_D1.md`;
- `parent_sha256` e `parent_receipt_sha256`: protocollo Joy e sua ricevuta;
- `drift_sha256`: lo script;
- `freeze_commit`;
- `not_blind`: testo non vuoto.

Al congelamento la riga dei semi passa da "bozza" a "registrata".
