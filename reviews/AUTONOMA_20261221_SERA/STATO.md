# Stato della sessione autonoma del 21/12 sera (chiusura di S2)

- **16:50 — Claude (interattiva):** su richiesta di Gianluca («perché non la fai partire ora S2?») la corsa S2 parte subito come unità `bl-s2-power-ora` (stesso comando, MemoryMax 12G); timer delle 18:05 annullato; sessione serale anticipata alle 19:30 (`bl-claude-autonoma-sera-21dic-b`).
- **17:20 — Claude (interattiva):** scritto e compilato (solo compilazione, nessun calcolo) il filtro C di D-L `scripts/eq8_dl_filter.c` (stato a, b, catene della sorgente e del poloidale, discrepanze, scale; simulatori `sim_latent` e `sim_grid`). Non ancora rivisto da Codex né provato: va rivisto e collaudato dalla sessione serale dopo S2. Gianluca: «non rallentiamo S2, non lo fare adesso»: nessun altro lavoro su D-L finché S2 gira.

## Sessione autonoma serale (avvio 19:30)

- **19:30 — Passo 1, fine di S2 verificata.** Unità `bl-s2-power-ora` terminata (16:49 → 19:07, 32 h di CPU; non più
  elencata), nessun processo `eq8_s2_ssn_forms.py` attivo. `power.log` termina con «finished in 8258 s» (24 119 repliche più
  le 200 della verifica preliminare, 24 319 righe in `REPLICATES_S2.jsonl`), nessun traceback; `summary.log` senza errori;
  i cinque `SUMMARY_S2_*.json` si leggono. Prima lettura (da riconteggiare): MONTH_N e MONTH_S calibrati; **O1 non superato**
  in entrambi (potenza a δ = 20%: N 0,205, S 0,165, Wilson inferiore ≪ 80%; falsi positivi entro il 10%); **O2: nessun
  margine dichiarabile**; **O3 non superato**; `fit_access` = false in entrambi → nessun fit («fit non ammesso»).
- **19:35 — Passo 2:** riconteggio di Codex (round `S2_RICONTEGGIO`).
- **19:33 — Passo 2 chiuso.** Codex (`RISPOSTA_CODEX_S2_RICONTEGGIO.txt`): tutti i numeri confermati (18/18 impronte,
  24 319 repliche, soglie, involucri, tabelle dei cinque riepiloghi); **CORREGGO solo sulla mia lettura proposta**: al Nord
  due angoli superano il 10% di falsi positivi (Wilson superiore 10,80% e 10,19%), quindi O1 al Nord fallisce anche per gli
  angoli. Mio riconteggio indipendente (`claude_riconteggio_s2.py`, `.out`): nessuna discordanza in soglie, involucro,
  tabelle (41 + 41 + 3 × 9 celle) e criteri; stessi numeri di Codex. Codex non ha potuto salvare il suo script (sandbox
  in sola lettura): eseguito in memoria.
- **19:35 — Passo 3:** nessun emisfero con accesso effettivo (`fit_access` = false, sintetico false, precheck true) →
  **fit non ammesso**, nessun `fit` eseguito.
- **19:40 — Passo 4:** scritti programma § 28 e righe D (nuova riga § 3 «forme 1–2 e τ nella definizione letterale (S2)»;
  τ; § 7.1; § 10.4; § 10.5; previsione 1; eq. 24; voci aperte, con D-L dichiarato estensione e non prossimo passo della
  nota). Revisione di Codex: round `S2_TESTO`.
- **19:50 — Codex `S2_TESTO`: MODIFICO** (10 punti di precisione: falsi positivi negli angoli, campione Sud 92/174,
  pubblicabilità di τ per emisfero, verifica preliminare e τ nella riga S2, lettura «indecisa per potenza» della
  previsione 1, provenienza dei fit precedenti, diciture di stato obsolete di S1, S3, K, «Estensione autorizzata» e § 23).
  Tutti recepiti; secondo giro `S2_TESTO_R2`.
- **19:58 — Codex `S2_TESTO_R2`: ACCETTO.** S2 chiuso: forme dell'eq. (8) non decidibili per potenza al Nord e al Sud,
  fit non ammesso, τ non stimato; tutti i punti della nota hanno una riga. Commit della chiusura di S2 (sorgenti e testi;
  i prodotti in `results/` restano fuori da Git come da regola).
- **20:00 — Passo 6, D-L iniziato.** Filtro C: propagazione ottimizzata (punti sigma delle colonne lineari integrati una
  volta, deviazioni precalcolate): log-verosimiglianza e innovazioni **bit per bit identiche** alla versione delle 17:20 su
  4 casi di prova, 20 ms invece di 25 ms per verosimiglianza (n = 4).
