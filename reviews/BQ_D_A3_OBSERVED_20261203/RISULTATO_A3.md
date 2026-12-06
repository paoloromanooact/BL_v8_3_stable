# BQ-D A3 — esito della corsa osservata (predizione fuori campione D1 contro D3)

Nota di Claude, 4 dicembre 2026. Ricevuta locale f0f3464c… (schema bq-d-a3-local-v1), commit di congelamento 189c9fb.

## Deviazione operativa dichiarata

- **Notte:** la ricevuta prevedeva la notte 4→5 dicembre; la corsa è stata fatta la notte 3→4 (via dell'utente del 3/12).
- **Copia di lavoro:** nel repository principale il gate ha rifiutato 20/20 avvii (`docs/SEED_REGISTRY.md` esteso dopo il
  congelamento con i semi di R1–R5; gli altri file vincolati invariati; uscite del rifiuto in
  `reviews/BQ_D_A3_REFUSED_20261203_registry_changed`). La corsa è stata eseguita da un worktree pulito al commit di
  congelamento 189c9fb (`/home/gianluca/BL_wt_a3`), con gate verificato. Deviazione accettata da Codex il 3/12.
- Unità `bl-a3-20261203b` (systemd utente, MemoryMax 12 G), avvio 19:10, fine 00:16 del 4/12; 20/20 job con exit 0.

## Riconteggio (`scripts/bq_d_a3_recount.py` al commit 189c9fb, SHA 5a946d91…; tutti i 20 job rc 0)

| Blocco | D1 | D3 | Coppia completa |
|---:|---|---|:---:|
| 0 | established | established | sì |
| 1 | score_not_established | score_not_established | no |
| 2 | established | technical_failure | no |
| 3 | technical_failure | established | no |
| 4 | established | technical_failure | no |
| 5 | established | established | sì |
| 6 | established | established | sì |
| 7 | score_not_established | technical_failure | no |
| 8 | established | established | sì |
| 9 | technical_failure | technical_failure | no |

I 6 `technical_failure` sono il controllo di convergenza del training non superato (soglie `bq_diag.py`: R̂ ≤ 1,01, ESS bulk
e tail ≥ 400, 4 catene): cinque per ESS bulk 338–388 (2-D3 anche tail 397), uno (7-D3) per R̂ 1,0146 con ESS 406.

## Esito

**Coppie complete 4 su 10, sotto il minimo di 8: nessuna classifica.** Per la regola concordata (10 complete, 8–9 parziale,
meno di 8 nessuna classifica) il vantaggio predittivo del flusso resta **senza verdetto**; la fase 2 di BQ-D resta chiusa.
I punteggi dei quattro blocchi completi sono negli archivi del riconteggio e non si interpretano.

## Archivi

- Corsa completa (compresi `TRAINING.npz`, 308 MB): `/storage/shared/gianluca/SHARP_BL/run_archives/BQ_D_A3_OBSERVED_20261203/`,
  verificata contro `SHA256SUMS_FULL_RUN.txt`.
- In questa cartella: JOB.json e RESULT.json di ogni job, log `.out`/`.err`, riconteggi (`RECOUNT/`), log della coda (`QUEUE/`).
