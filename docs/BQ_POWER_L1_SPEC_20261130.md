# BQ-HMI — sensibilità del disegno HMI per il confronto L1: specifica (30 novembre 2026, prima della corsa)

Prima stima della frequenza con cui il confronto L1 congelato rileverebbe un quenching di ampiezza nota sul disegno
HMI. Solo dati sintetici; nessuna risposta osservata. Il riferimento per il confronto L1 resta la bozza congelata
(ricevuta 187d5d6).

- **Generatore:** quello del pilota di identificabilità (`bq_identifiability_pilot.simulate`, parametri TRUE, residui
  individuali gaussiani, senza v) sul disegno HMI, con β ∈ {0; −1; −2,5; −5}.
- **Repliche:** 20 per ampiezza; risposte `default_rng(36_469_000 + 100·indice dell'ampiezza + replica)`.
- **Fit:** il confronto L1 di `scripts/bq_bic_l1.py` (stessi limiti, stesse 20 partenze da `default_rng(36_468_000)`,
  stessi controlli dell'ottimo). Codice: `scripts/bq_power_l1.py`.
- **Rilevazione** (Codex): tutte e tre le Δ BIC (N_CR, N_regioni, N_record) < 0 **e** β̂ < 0.
- **Prodotto:** per ampiezza conteggio, frequenza, intervallo di Clopper–Pearson al 95 %, ottimi non confermati, media
  e deviazione standard di β̂. A β = 0 il tasso di falsi positivi.
- **Lettura:** misura la capacità di rilevazione sotto questo generatore; con 20 repliche è una prima stima.
  - Rilevazioni frequenti a β = −2,5 non autorizzano a dire che un eventuale effetto reale sia più debole di così.
  - Rilevazioni rare darebbero una ragione concreta per valutare un disegno più informativo (decisione su BQ-M,
    separata).
- **Calendario:** finestra 18:00–09:00, dopo le corse BQ della notte (coda `reviews/QUEUE_20261130`), un processo,
  scadenza 09:00 con ripresa per replica. Costo stimato circa 40–60 s per replica, cioè 80 repliche in 1–1,5 ore.
