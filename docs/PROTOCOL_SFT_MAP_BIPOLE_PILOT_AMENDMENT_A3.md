# Pilota SFT mappa–bipolo — emendamento A3 (solo riconteggio, memoria)

Stato: **congelato** il 6 dicembre 2026 (commit di congelamento, SHA di questo testo e dello script del riconteggio nella
ricevuta `docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_AMENDMENT_A3_FREEZE.json`). Scritto da Claude dopo la revisione mutua con Codex
(`reviews/REVISIONE_MUTUA_20261206/RISPOSTA_CODEX.txt`, punto 2; `reviews/NOTE_CODEX/3A_RISPOSTA_CODEX_2.txt`, A2); rilievo
bloccante di Codex corretto (`RISPOSTA_CODEX_3_A3.txt`), via tecnico di Codex (`RISPOSTA_CODEX_7_A3_FINALE.txt`), via
dell'utente il 6/12 alle 15. Emenda la **sola implementazione del riconteggio**
indipendente (`scripts/sft_map_bipole_pilot_recount.py`), con l'A2 congelato come genitore
(testo SHA 3532fc1f…, ricevuta SHA e0350c77…). Protocollo, A1, A2, runner, nucleo `sft_core` e prodotti della corsa
restano intatti. Non autorizza nuove corse del pilota: autorizza solo il riconteggio della corsa A2 già fatta.

## 0. Perché (non cieco, dichiarato)

La corsa A2 del 6 dicembre (09:30–09:58, unità `bl-mapbip-a2-20261206`) è terminata e si è dichiarata valida
(`numerical status ok; manifest unchanged True; run valid True`; META git_head a4cdfe4, SHA del META b066d46e…).
Il riconteggio `--check` (unità `bl-mapbip-a2-recount-20261206`, tetto 14 GB) ha superato tutti i controlli di
provenienza e il PREFLIGHT (N 800 = 800). Poi l'OOM killer lo ha fermato alle 10:04, prima di scrivere una ricevuta
(`reviews/SFT_MAP_BIPOLE_A2_RECOUNT_20261206.log`).

Causa: la funzione `gauss_effective` del riconteggio calcola le misure effettive del campo gaussiano sommato sulla
calotta comune (raggio mezza separazione + 8 σ_max, passo σ_min/10) **materializzando tutte le celle in un colpo solo**.
È lo stesso problema che l'A2 ha corretto nel runner (`sft_core.gaussian_bipole_effective`), ma che l'A2 non aveva
corretto nel riconteggio. Per la HARP 7511 sono 186 897 672 celle: a 180 byte per cella, la **stima** è circa 34 GB,
contro 31 GB di RAM della macchina (diagnosi del 4/12, `reviews/SFT_MAP_BIPOLE_MEMORY_DIAG_20261204/DIAGNOSI.md`;
confermata dalla lettura del codice di Codex il 6/12). Il log si ferma dopo il PREFLIGHT e non dice in quale regione è
arrivato l'OOM; secondo la diagnosi è probabile la 2303 (28ª regione, circa 21 GB stimati).

Che cosa è stato letto della corsa A2 prima di questa bozza: il log del runner (ultima riga), il log del riconteggio
(controlli di provenienza e PREFLIGHT), il campo `git_head` del META e le impronte dei prodotti. **Nessuna lettura
umana** dei valori di REGIONS, DIPOLES, CURVES, SUMMARY, RATIOS, CONVERGENCE e DENOMINATORS: il `--check` del 6/12 li
aveva caricati in memoria prima del PREFLIGHT, ma non li ha stampati né confrontati. Nessun rapporto mappa–bipolo è stato
interpretato.

## 1. Che cosa cambia (solo il riconteggio)

- `gauss_effective` calcola la quadratura della calotta comune **a blocchi di anelli radiali interi**
  (`RECOUNT_BLOCK_CELLS` = 2 000 000), in **due passaggi**:
  1. le normalizzazioni delle due componenti **sull'intera calotta**, prima della sovrapposizione;
  2. il campo sommato, i flussi delle due polarità e le somme dei versori dei centroidi.
- Le celle sono le stesse di `cap()`: stessi assi, anelli, settori, aree sferiche esatte e stesso ordine. Il generatore
  `cap_blocks` le produce a blocchi; concatenati, i blocchi sono **identici bit per bit** a `cap()` (verificato nel
  selftest).
- Cambia solo l'ordine delle somme in virgola mobile.
- L'implementazione resta **indipendente dal runner**: non importa `sft_core`, è riscritta sulla funzione `cap()` del
  riconteggio. La versione a griglia intera resta nello script come `gauss_effective_dense`, usata **solo** come
  riferimento del selftest.
- Il controllo di provenienza sostituisce "questo riconteggio = `recount_sha256` della ricevuta A2" con
  "questo riconteggio = `recount_sha256` della ricevuta A3". Tutti gli altri controlli restano: protocollo, A1, A2,
  nucleo e runner al commit della corsa, prodotti, catalogo, seme.

## 2. Che cosa non cambia

Le calotte proprie delle componenti per il deposito in s (8σ, passo σ/10; circa 40 000 celle ciascuna), i propagatori,
i trasporti, i tempi, le soglie, le rappresentazioni, le definizioni delle misure, i confronti e le loro tolleranze
(relative 1e-9 più 1e-12 della scala di colonna; criteri di convergenza entro 1e-8 assoluti), la cartella della ricevuta
`results/SFT_MAP_BIPOLE_PILOT_A2_RECOUNT` e la regola "la ricevuta è completa solo sul percorso reale e solo se tutti
i requisiti sono soddisfatti".

## 3. Equivalenza e memoria (verifiche sintetiche, fissate prima del --check)

Requisiti fissati da Codex il 6/12, controllati nel selftest (`selftest_a3_blocks`):

- **Casi:** polarità separate; fortemente sovrapposte; σ molto disuguali; attraversamento di 0/360°; equatore; vicino
  al polo (calotta che lo attraversa); σ e separazione piccoli; cancellazione esatta (stessa posizione e stesso σ).
- **Dimensioni di blocco:** produzione (2 000 000) e un anello per blocco.
- **Tolleranze:** stesso numero di celle (blocchi concatenati = `cap()` esatti); stessa valutabilità (centroidi
  finiti o NaN negli stessi posti); flussi entro 1e-9 Φ̄; angoli entro 1e-8° (longitudine con distanza circolare).
  Il riconteggio non calcola D, D_bal né il leading nelle misure effettive, quindi qui non si confrontano.
- **Esito della prova rapida del 6/12 (20/20):** differenze massime 1,05·10⁻¹⁵ Φ̄ sui flussi e 9,6·10⁻¹² gradi sugli
  angoli. Con il blocco di produzione tutti i casi stanno in un solo blocco (differenza 0); la prova vera è quella da
  un anello per blocco.
- **Memoria, geometria tipo HARP 7511** (σ 0,012/0,771°, mezza separazione 0,36°; solo a blocchi): picco tracciato
  0,30 GiB con blocchi da 2 000 000 e 0,07 GiB con blocchi da 500 000, circa 110 s ciascuno; le due dimensioni di
  blocco concordano entro 9,2·10⁻¹⁶ Φ̄ e 5,7·10⁻¹⁴°.
- **Ricevuta A3** (`selftest_a3_receipt`): campi mancanti, dichiarazioni non testuali, impronte malformate, genitore
  sbagliato, altra corsa, commit di congelamento non discendente della corsa: tutti rifiutati.
- **Selftest completo del riconteggio** (script SHA 4fe1b446…, dopo la correzione della ricevuta chiesta da Codex): **62/62**, uscita 0, 6 dicembre 14:06–14:51, un processo
  (`reviews/SFT_MAP_BIPOLE_A3_20261206/SELFTEST_COMPLETO_RICONTEGGIO_4fe1b446.log`).

## 4. Ricevuta A3 e provenienza

`docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_AMENDMENT_A3_FREEZE.json` con campi obbligatori; valori mancanti o malformati sono
rifiutati prima di qualsiasi confronto:

- `sha256`: questo testo (versione congelata `docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_AMENDMENT_A3.md`);
- `parent_sha256`, `parent_receipt_sha256`: testo e ricevuta dell'A2;
- `recount_sha256`: `scripts/sft_map_bipole_pilot_recount.py` congelato;
- `run_git_head` (a4cdfe43…) e `run_meta_sha256` (b066d46e…): la sola corsa a cui l'A3 si applica;
- `freeze_commit`: contiene questo testo **e lo script del riconteggio** con gli SHA della ricevuta (`sha256`,
  `recount_sha256`) ed è **discendente stretto** del commit della corsa (non lo stesso commit). Così script e ricevuta
  non si possono sostituire insieme lasciando lo stesso commit di congelamento (obiezione di Codex del 6/12). L'A3 è
  scritto dopo la corsa A2; per questo è dichiarato non cieco al §0;
- `not_blind`: testo non vuoto.

## 5. Esecuzione

Dopo la revisione di Codex, il selftest completo e il via dell'utente: congelamento (testo, ricevuta, commit), poi
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python scripts/sft_map_bipole_pilot_recount.py --check`
**da solo**, senza Joy né altre
corse pesanti, in un'unità `systemd-run --user` con MemorySwapMax=0 e lo stesso tetto di 14 GB del 6/12. Si registra il picco
RSS. Si lancia dopo la fine della coda Joy (lunedì 7 dopo le 09:00, oppure la sera se Joy è già finito); un lancio di
giorno resta soggetto alla regola giorno/notte e alle condizioni del piano comune. I prodotti A2 si interpretano solo dopo una ricevuta completa del riconteggio.
