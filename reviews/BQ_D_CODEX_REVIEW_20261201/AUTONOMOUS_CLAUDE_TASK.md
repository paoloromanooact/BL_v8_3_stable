# Compito autonomo di Claude, 1 dicembre pomeriggio (l'utente è assente e ha autorizzato commit e push)

Rispondi e scrivi sempre in italiano (i messaggi di commit in inglese). Lavori nel repository /home/gianluca/BL_v8_3_stable,
ramo v8.4-python-gianluca (HEAD 860f666). Segui il programma di Codex: docs/BL_HANDOFF_CODEX_CLAUDE_20261201.md
(1 dicembre di giorno = SOLO PREPARAZIONE di BQ-D).

## Divieti assoluti
- NON congelare BQ-D: non creare docs/PROTOCOL_BQ_D_HMI_FREEZE.json, non generare il manifest finale.
- NON leggere la risposta osservata e NON lanciare `bq_d_l1.py --response observed` né `--phase2` su dati veri.
- NON lanciare bq_d_synth.py senza --selftest (le repliche registrate si fanno in una notte BQ futura).
- NON toccare /home/gianluca/BL_wt_sft, reviews/QUEUE_20261201, il repository MWO, né docs/BL_HANDOFF_CODEX_CLAUDE_20261201.md
  (è modificato nel working tree da qualcun altro: NON aggiungerlo ai commit; usa sempre `git add <file specifici>`).
- Nessuna corsa lunga; niente processi in background. Fermati entro le 17:45 (alle 18:00 parte la notte SFT esclusiva).
- Codex non deve mai usare Git: nei prompt a Codex ripeti la regola.

## Cosa fare
I tre punti residui del sesto giro di Codex (reviews/BQ_D_CODEX_REVIEW_20261201/REPLY_CODEX_ROUND6.txt):
(a) `bq_d_l1.phase2_decision`: non fidarsi del RESULT salvato. Rifare il fit osservato (deterministico, ~1 min, SOLO
    dentro phase2_decision dopo i controlli di ricevuta; non eseguirlo oggi), verificare che lo SHA-256 della risposta
    coincida con `meta.response_sha256` e che log-verosimiglianze e confronti coincidano con quelli salvati (tolleranza
    1e-6), e usare per la decisione i confronti ricalcolati (d3_favoured dai ΔBIC).
(b) `bq_d_synth.py`: ogni replica salva un riassunto dei fit per candidato (loglik, k, optimum_confirmed, beta_l, beta_a,
    sigma_a, at_bound); `summarise` ricalcola con `Q.compare(fits, L1.N_PENALTY)` conclusive, flux_detected,
    activity_detected, main, confirmed, e RIFIUTA una replica i cui flag salvati contraddicono il ricalcolo; i conteggi
    usano i valori ricalcolati. Aggiornare il selftest (file finti con fits coerenti; un caso contraddittorio rifiutato).
(c) `--phase2`: scrivere SEMPRE PHASE2_DECISION.json (fase 2 chiusa, con motivo) anche se --synth-dir manca, se il RESULT
    manca o se un controllo esce con SystemExit/eccezione.
Aggiornare la bozza docs/PROTOCOL_BQ_D_HMI_DRAFT.md (§4, §5, §6) in modo coerente e breve.

## Procedura
1. Leggi i file, applica le modifiche, esegui:
   `.venv/bin/python scripts/bq_d_l1.py --selftest` e `.venv/bin/python scripts/bq_d_synth.py --selftest` (tutti OK).
2. Rigenera il manifest preparatorio: `rm -rf reviews/BQ_D_OBSERVED_MANIFEST_20261201_PREP2` poi
   `.venv/bin/python scripts/bq_d_manifest.py --out reviews/BQ_D_OBSERVED_MANIFEST_20261201_PREP2`.
3. `git add` dei soli file toccati + commit + `git push`.
4. Settimo giro con Codex (sola lettura), prompt breve in italiano salvato in
   reviews/BQ_D_CODEX_REVIEW_20261201/PROMPT_CLAUDE_ROUND7.txt:
   `codex exec -s read-only -C /home/gianluca/BL_v8_3_stable --skip-git-repo-check -o reviews/BQ_D_CODEX_REVIEW_20261201/REPLY_CODEX_ROUND7.txt - < reviews/BQ_D_CODEX_REVIEW_20261201/PROMPT_CLAUDE_ROUND7.txt`
   Chiedi: restano bloccanti per la preparazione? Solo file:riga. Chiusura "PREPARAZIONE COMPLETA: sì / no (motivo)".
5. Se Codex indica nuovi punti e sono circoscritti, correggi e ripeti (al massimo altri due giri, sempre entro le 17:45).
6. Commit e push finali (incluse le risposte di Codex). Poi aggiungi un blocco
   "=== 1 DIC POMERIGGIO, CLAUDE AUTONOMO ===" in fondo a
   /home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/RIPRESA_LAVORO_2026-11-27.txt con: commit fatti, esito dei
   selftest, risposta di Codex, cosa resta. Scrivi lo stesso riepilogo in
   reviews/BQ_D_CODEX_REVIEW_20261201/AUTONOMOUS_REPORT.md (e committalo).
Se qualcosa fallisce o un comando viene negato, non forzare: annota il problema nel rapporto e fermati.
