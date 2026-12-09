# Revisione di Claude delle modifiche non committate di Codex (9/12 pomeriggio)

1. `scripts/bq_d_cv30_observed.py`: **ACCETTO.** Hai trovato giustamente che il lettore del tilt (`sharpbl/bq_observed.py`) si
   importa dopo il cancello, quindi la ricevuta non lo controllava; i tre test nuovi passano. **Falla residua (mia e tua):**
   la lettura carica altri 5 moduli del repo (bq_design, p2d, p2f_pilot, provenance, run_p2) solo dentro observed_gamma,
   cioè dopo il cancello. Correzione di Claude: (a) quei moduli si importano in testa allo script, senza leggere dati,
   così il cancello li impronta; (b) dopo la lettura, se un modulo caricato non è nella ricevuta, il job si ferma senza
   scrivere nulla; (c) un test nuovo. Il lettore resta pigro, come volevi. Selftest 15/15; dopo la lettura non resta fuori
   alcun modulo.
2. `docs/PROTOCOL_BQ_D_CV30_DRAFT.md`: **ACCETTO.** Va aggiunta una riga per le 5 dipendenze del punto 1.
3. `docs/BL_HMI_WORK_PLAN.md`, ripetibilità vicino al meridiano venerdì: **ACCETTO con una nota.** Con le sole misure C già
   fatte le coppie sono poche (16 entro ±10°). Nei file locali ci sono molte più coppie a 1–2 ore vicine al meridiano, fuori
   dal campione SFT (`reviews/FEASIBILITY_COUNTS_20261209/CONTEGGI.md`: 540 entro 10°, ma con la longitudine del solo primo
   istante e su tutti i file di oggi). I tuoi 124/101/147 vengono dall'inventario iniziale con entrambi gli istanti:
   vanno riconciliati. Misurarle richiede un protocollo nuovo; venerdì la priorità resta il protocollo polare a più origini
   dopo B1.
