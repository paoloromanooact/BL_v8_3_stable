# SFT, evoluzione osservata — rapporto tecnico sullo sviluppo (24 coppie), 7 dicembre 2026

Claude, da solo (Codex senza token). Segue lo schema scritto prima di aprire le mappe
(`docs/SFT_OBSERVED_DEV_REPORT_SCHEMA_20261130.md`, A.1–A.5). Lo script `scripts/sft_dev_technical_report.py` legge solo le
colonne dei controlli d'implementazione: **nessun errore dei modelli (`err_*`, `corr_*`) e nessuna previsione dei modelli è
stata caricata o guardata** (A.4). Numeri in `REPORT.json`, tabelle in `CONVERGENCE_CHECKS.csv` e `DOMAIN_BOUNDARY_CHECKS.csv`.

## A.1 Provenienza
- Corsa: `/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201/` (worktree pulito al commit f0edd38), stato `complete`,
  24/24 coppie; `config_sha256` 0cb72361…, ricevuta del protocollo 8c9e8403…, META del campione 8db559e5…; SHA di MAIN,
  CONVERGENCE e TIMING ricontrollati contro il META.
- Notti 1→2, 2→3, 3→4, 4→5 dicembre più il riavvio del 5/12 mattina per l'ultima coppia (9519); coppie fermate alla scadenza
  e rifatte nella finestra successiva (progress.log), nessuna coppia saltata o fallita.

## A.2 Stato per coppia e tipo di campo
- 24/24 `ok` per raw, p1_source e balanced: nessun `not_evaluable`, `balance_unavailable` o `deposition_out_of_range`.
- Area di C: mediana 54,6 deg², minimo 25,7 deg² (sopra la soglia di 25). Pixel di t₁ fuori dal riquadro: 0 in tutti i casi.
- Nessun avviso di copertura (A.5.3).

## A.3 Controlli d'implementazione
| Controllo | Esito |
|---|---|
| Coerenza interna (`same_as_main`) | vera in 72/72 |
| Prova del bordo (≤ 1e-6) | **72/72 passano**; scarto massimo 9,4·10⁻¹¹ |
| Fascia di bordo a t₁ (descrittivo) | flusso nella fascia: mediana ~0,1 % (raw, balanced), 0,009 % (p1_source), massimo 0,52 %; flusso unsigned fuori dal riquadro ≤ 2,7·10⁻⁶ |
| Convergenza (≤ 1e-3) | **39/72 passano** (raw 14/24, p1_source 14/24, balanced 11/24) |
| Campo debole (p1_source, descrittivo) | flusso unsigned fuori dai pixel P1 a t₁: mediana 23,5 %, massimo 80 % |
| Risorse | 63,0 ore-CPU (stima 38,5); mediana 1,8 h per coppia, massimo 10,6 h (HARP 4580); memoria massima 12,4 GiB (stima 8; una sola coppia sopra 9 GiB, la 4580) |

**Convergenza, per osservabile (A.5.2).** Gli scarti oltre 10⁻³ riguardano solo osservabili geometriche: tilt (26 casi
sui tre tipi di campo), separazione (13), longitudini e latitudini dei baricentri delle polarità (16). Dipolo D, flussi e
norma L² convergono in tutti i casi (scarti massimi 4,1·10⁻⁵, 7,7·10⁻⁵ e 1,4·10⁻⁴). Scarto del tilt: mediana 6·10⁻⁴,
90° percentile 0,018, massimo 0,47 (nelle scale del §5). Osservabili non valutabili (fisicamente indefinite): 12 in
p1_source, 8 in raw, separate dai problemi tecnici (A.5.4).

## Azioni (A.5)
- Nessun errore di codice (A.5.1): nessuna correzione e nessuna coppia da rifare.
- Convergenza (A.5.2): nella verifica tilt, separazione e posizioni dei baricentri si riportano con l'avvertenza che, a
  0,06°, la discretizzazione può spostarli oltre 10⁻³ delle scale del §5 in circa metà dei casi; griglia, riquadro e
  criteri restano quelli fissati. D, flussi e L² senza avvertenza.
- Risorse: la memoria di una coppia ha superato la stima; registrato nel registro delle scelte (esecuzione).
