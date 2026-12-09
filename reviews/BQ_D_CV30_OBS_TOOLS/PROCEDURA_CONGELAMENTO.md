# D3–D1 a 30 blocchi: procedura di congelamento di giovedì 10 dicembre

Ordine fisso, nessun tilt letto prima del punto 6.

1. Collaudo B4-30 30/30 e potenza completa (`reviews/BQ_D_CV30_B4_RUN.log`, `reviews/BQ_D_CV30_POWER_RUN_20261209.log`); commit
   dei prodotti e del log del collaudo.
2. Riconteggio delle 800 repliche (automatico alle 9:05, `reviews/BQ_D_CV30_POWER_20261209/RICONTEGGIO.json`): soglia T
   candidata, quantili del nullo, potenza a k = 1, 2, 3.
3. `docs/PROTOCOL_BQ_D_CV30.md` = la bozza con il §3 completato (quantili e potenze) e il §4 con la riga
   «**Soglia T = x,x nat**»; addendum dei semi `docs/SEED_REGISTRY_ADDENDUM_20261210_CV30OBS.md` (zona 37_130_000–37_189_999).
4. Revisione di Codex sul testo con T; via di Gianluca (testuale, in chat).
5. Commit di congelamento del testo e dell'addendum; poi
   `.venv/bin/python reviews/BQ_D_CV30_OBS_TOOLS/scrivi_ricevuta_cv30.py --T x.x --freeze-commit <SHA> --approval "<via>"`
   (rifiuta se il riconteggio è incompleto, se T non coincide o se il testo non la riporta); commit della ricevuta; albero
   pulito.
6. Corsa: automatica alle 18:00 (`bl-cv30-oss-notte`), con i cancelli della ricevuta ripetuti da ogni job.
