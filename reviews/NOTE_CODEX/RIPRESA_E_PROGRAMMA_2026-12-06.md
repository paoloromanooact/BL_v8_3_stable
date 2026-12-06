# BL–HMI (progetto di Paolo) — ripresa e programma, domenica 6 dicembre 2026 ore 10:10

Per Gianluca, Claude e Codex. Repository: `/home/gianluca/BL_v8_3_stable`, ramo `v8.4-python-gianluca`, inviato al remoto
fino a 607c67e più la correzione della riga dell'aggiunta. **La cartella MWO non si tocca** (regola dell'utente del 6/12):
note e scambi solo in `reviews/NOTE_CODEX/`. Codex non esegue Git.

## 1. Cosa gira da solo (non dipende da nessuna sessione aperta)

| Unità | Che cosa | Fine prevista | Log |
|---|---|---|---|
| `bl-joy-effetti-20261206b` | Joy 24–25 con effetti noti: q1s2_eff24 (Δ = −2,4) poi q1s2_eff48 (Δ = −4,8), 500 repliche ciascuno, 6 processi | ~7–8 h per lotto; arresto e `RENDICONTO_0900.json` lunedì 7 alle 09:00 | `reviews/JOY_24_25_EFFECTS_20261206/CODA.log` |

Riavviata da Claude alle 10:06: la prima istanza della coda (`bl-joy-effetti-20261206`, di Codex) si era fermata alle 10:04
per "Impronta inattesa: docs/SEED_REGISTRY.md". Causa: la riga dei semi del 3a, aggiunta da Claude nel congelamento
3a7bbf6. Il registro è stato riportato all'impronta della ricevuta Joy (f451f25f…, commit 607c67e) e la riga del 3a è
stata spostata in `docs/SEED_REGISTRY_ADDENDUM_20261206.md`. Stesso programma, stessa scadenza.

## 2. Fatto oggi

- Revisione della consegna Codex del 5/12. Tutti i numeri sono stati ricontati e coincidono:
  `reviews/BL_HANDOFF_CODEX_20261205/REVISIONE_CLAUDE_20261206.txt`, risposta di Codex `RISPOSTA_CODEX_20261206.txt`.
- Commit inviati al remoto:
  - A3 chiuso (aa45a45);
  - validazione Joy, nullo critico e robustezza (b92bd50);
  - bozze del 3–4/12 (dcb6374);
  - consegna Codex (a4cdfe4);
  - corsa tilt giornaliera archiviata da /tmp (in 3a7bbf6).
- **A2 mappa–bipolo**: corsa VALIDA (09:30–09:58, "numerical status ok; manifest unchanged True; run valid True"),
  prodotti in `results/SFT_MAP_BIPOLE_PILOT_A2/` (non ancora salvati in Git). META git_head = a4cdfe4 invece di 2d565fc:
  durante la corsa sono stati aggiunti commit di sola documentazione; da dichiarare.
  **Riconteggio NON concluso**: tutti i controlli di provenienza OK e PREFLIGHT OK (N 800 = 800), poi è stato **ucciso
  dall'OOM killer** alle 10:04 con un tetto di 14 GB (unità `bl-mapbip-a2-recount-20261206`; log
  `reviews/SFT_MAP_BIPOLE_A2_RECOUNT_20261206.log`). In quel momento girava anche il 3a con 4 processi. I prodotti A2 non
  vanno interpretati prima del riconteggio.
- **3a (artefatti legati alla distanza dal meridiano)**: congelato 3a7bbf6 (ricevuta d4d9ee7), eseguito, risultati 4daf655.
  Nessuno scenario riproduce il contrasto a ±40° (massimo 5/500) né il calo a ±50° (massimo 2/500). Il calo resta non
  spiegato, né dal rumore né dagli artefatti esaminati. Nota: `reviews/TILT_DISK_ARTEFACT_SYNTH_20261206/RISULTATO_3A.md`.
- Selftest di conferma A2: runner 25/25; quello del riconteggio non ha scritto l'esito (unità `st6-…_recount`,
  log nello scratchpad della sessione del 6/12).

## 3. Da fare alla prossima sessione (revisioni insieme)

1. **Riconteggio A2.** Diagnosi del 6/12 alle 10:20: `scripts/sft_map_bipole_pilot_recount.py` (riga 222, `cap(...)` sulla calotta comune) calcola le misure effettive **in un colpo solo**, cioè con lo stesso problema che A2 ha corretto nel runner (HARP 7511: 187 M celle, circa 34 GB; la macchina ha 31 GB). La memoria occupata da altro non c'entra (Joy < 1 GB). L'impronta del riconteggio è fissata nella ricevuta A2, quindi serve un **emendamento A3** (solo quadratura a blocchi del riconteggio, equivalenza sintetica come in A2 §3, selftest, revisione Codex, via utente), poi `--check` da solo. Stima: 2–3 ore in tutto. Dettagli precedenti: dove sale oltre 14 GB, se il riconteggio ha lo stesso problema della
   calotta comune che A2 ha risolto nel runner, e quanta RAM resta con Joy attivo. Rilanciarlo da solo (`--check`), senza
   Joy né altre corse pesanti, con un tetto adeguato. Solo dopo, interpretare i rapporti mappa–bipolo, scrivere la nota
   dei risultati (dichiarando git_head a4cdfe4) e salvare in Git prodotti, log e strumenti A2.
2. **Joy**: leggere `RENDICONTO_0900.json` (potenza, copertura, non validi per lotto). Poi il confronto di deriva.
   Riportare la riga del 3a nel registro principale solo quando la validazione Joy è chiusa.
3. **3a**: revisione con Codex (`reviews/NOTE_CODEX/3A_RISULTATO_PER_CODEX.txt`, risposta attesa in
   `3A_RISPOSTA_CODEX_2.txt`). Decidere come isolare il calo a ±50°: prova dedicata flusso × longitudine con ampiezze
   fissate prima, oppure descrittivo per fasce di |LON|.
4. **Tilt prima/dopo**: bozza del confronto di livello del tilt a parità di P1 nella stessa regione (3e). Da fissare prima:
   supporto comune, pesi, epoca del massimo, correzione per la longitudine, calibrazione. Il download dell'intero bacino
   aspetta questa valutazione.
5. **Quenching**: disegno della prova di recupero di β con persistenza residua (3d), da discutere prima di nuovi fit.
6. **Indicatori di acquisizione (3c)**: solo su un campione indipendente, se si decide di scaricare.
7. **SFT** (programma Codex): proposta del registro delle scelte (ripetibilità "errore osservativo non stimato"),
   risorse, uso delle 48 coppie anche per BT, poi ricevuta e verifica sulle 48 coppie.
8. **In riserva**: P1–attività dopo Joy; B1 (attribuzione del Nord debole); B2 esteso a più origini contro la persistenza.

## 4. Questioni aperte di ordine

- MWO: commit locale 628153c (AGENTS.md + manifest) non inviato e non annullato. Per ora non si scrive nulla lì.
- BL: `MANIFEST.txt` disallineato da tempo (1128 differenze). File non tracciati vecchi lasciati fuori di proposito:
  inventario MDI SMARP, `results/P2/P2E_VALIDATION_RAW.csv`, risultati di BQ-D appendice A, BQ_D_SYNTH, file di blocco.
  Da decidere.
- `/tmp` contiene ancora gli originali delle sessioni Codex (`/tmp/bl_weekend_20261204`, `/tmp/bl_tilt_*_20261205`,
  `/tmp/bl_quenching_diagnosi_20261205`, `/tmp/bl_sft_rapporto_20261205`, mappe acquisite nelle cartelle `maps`). Al riavvio
  della macchina si perdono: archiviarli su `/storage/shared/gianluca/SHARP_BL/` prima.
- Regola giorno/notte (fino alle 18:00 ragionamento e prove brevi; corse lunghe 18:00–09:00): la coda Joy gira anche di
  giorno, come previsto nel programma condiviso del 6–7/12.
