# Deposito nel repository del congelamento locale dell'appendice A (A1, A2a, A2b)

- **Congelamento locale:** 2 dicembre 2026, 11:19:58 (Europe/Rome), metodo `local_sha256`, ricevuta
  `FROZEN/LOCAL_RECEIPT.json`, SHA-256 `1014aecb36414627753b6e4962e8318a7dbe024cbe131107439cf17d7d0a4396`
  (`RECEIPT.sha256`). Via dell'utente: «si vai con A1 e A2» (2 dicembre 2026); procedura in `FROZEN/LOCAL_FREEZE_PROCEDURE.md`.
- **Esecuzione:** 11:21:51–11:49:26 dello stesso giorno (`RUN.log`, `EXIT_STATUS` = 0), eseguita da Codex.
- **Deposito:** 2 dicembre 2026 pomeriggio, da Claude, nel commit che aggiunge questo file. Il deposito non retrodata
  la ricevuta e non comporta nuovi fit.

## Verifiche al deposito
- `sha256sum -c RESULTS.sha256`: A1, A2a, A2b OK.
- `sha256sum FROZEN/LOCAL_RECEIPT.json` coincide con `RECEIPT.sha256`.
- Testo dell'appendice e manifest: `FROZEN/docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_DRAFT.md` e `FROZEN/MANIFEST/*` sono identici
  byte per byte a `docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_DRAFT.md` e a `reviews/BQ_D_APPENDIX_A_MANIFEST_20261202_PREP2/` in
  questo commit. Le sorgenti in `FROZEN/scripts` e `FROZEN/python` sono identiche a quelle del repository in questo commit.
- **Input non duplicati:** le copie congelate del catalogo P1 (14,6 MB) e di SILSO non sono depositate; sono identiche
  ai file già tracciati:
  - `results/P1/P1_SBL_CATALOG_BY_HARP.csv` SHA-256 `67dc6a74a27b44f9ddd958f5a5dcc972a564300af89444c781665926ca0488af`;
  - `ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv` SHA-256 `32690e4372ab6355d05f54d9ccd96158564029892a62128db42eb3fa8b79292f`.
- `RUN.lock` (vuoto) non è depositato.
- Prima del deposito, Claude aveva modificato tre commenti di `scripts/bq_d_appendix.py` e aggiunto testo su A3/A4 alla bozza
  dell'appendice senza sapere del congelamento; entrambi i file sono stati ripristinati alla copia congelata prima del
  commit. Il testo su A4 è ora in `docs/BQ_D_A4_LITERATURE_COMPARISON_NOTE.md`; lo stimatore MCSE di A3 è in
  `docs/BQ_D_A3_IMPLEMENTATION_DRAFT.md` (Codex).
