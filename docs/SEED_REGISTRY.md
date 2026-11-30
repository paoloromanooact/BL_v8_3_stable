# Registro dei semi (BL, codice in `scripts/` e `python/`)

**Ultimo aggiornamento:** 30 novembre 2026 (prima versione, Claude; voce del piano `docs/BL_HMI_WORK_PLAN.md`).

Regola: ogni nuovo seme, o nuova formula di semi, si registra qui **prima** del lancio, in una zona libera; un riuso
voluto (per esempio numeri casuali comuni nei confronti appaiati) si dichiara come tale. Ricerca usata per questa
versione: `grep -rnE "36_[0-9]{3}_[0-9]{3}" scripts python`.

## Zone in uso

| Zona | Script | Formula / valori | Uso |
|---|---|---|---|
| 36_100_000 | sft_map_bipole_pilot.py, …_recount.py | 36_100_000 | permutazione per il campionamento del pilota mappa–bipolo (A1) |
| 36_200_000–001 | sft_observed_pilot.py | 36_200_000 (estrazione), 36_200_001 (divisione) | pilota SFT osservativo |
| 36_300_001–002 | sft_c_repeatability.py, …_recount.py | 36_300_001 (bootstrap per componenti), 36_300_002 (blocchi di 6 CR) | C, congelato |
| 36_300_901–902 | sft_c_repeatability_selftest.py | valori fissi | selftest C |
| 36_400_001 | bq_woodbury_benchmark.py | valore fisso | benchmark |
| 36_400_101 | bq_core_selftest.py | | selftest |
| 36_400_201 | bq_prior_predictive.py | | |
| 36_400_301 | bq_identifiability_pilot.py | SEED + 1000·gen + rep (e + 7 + rep) | pilota identificabilità |
| 36_400_401 | bq_l3_branch_diagnostic.py | | |
| 36_400_501 (+2, +3, +10+k) | bq_bridge_selftest.py, bq_bridge_paired_check.py | disegno e risposta del test 4 | bridge (riuso voluto) |
| 36_400_701 | bq_diag_selftest.py | | |
| 36_400_801, 812, 813 | bq_cvpred_selftest.py | | |
| 36_400_901 | bq_smc_selftest.py | | |
| 36_400_960–961 | bq_cv_psi_smc.py (risposte "bench"), bq_psi_average_check.py | | risposte sintetiche del benchmark SMC (riuso voluto) |
| 36_400_960 + 1000·k + 100·b + rep | bq_smc_stability.py | k likelihood 0–2, b blocco 0–9, rep | stabilità SMC; arriva fino a ~36_402_9xx |
| 36_400_970 + 100·b + c | bq_psi_average_check.py | | |
| 36_400_991 | bq_export_selftest.py | | |
| 36_401_000 + 1000·g + 100·r + 10·f + c (+99 risposta) | bq_sizing_pilot.py | g 0–3, r < 9, f 0–1, c 0–3 | pilota S-ID da 64 catene (sospeso); arriva a 36_404_9xx |
| 36_402_500 + 100·config + 10·rep + k | bq_smc_particles_vs_reps.py | | confronto particelle/repliche (non ancora eseguito) |
| 36_403_000 + 10·c | bq_cv_psi_smc.py | catene del fit | driver ψ (tutte le corse: numeri casuali comuni fra M0/MQ, voluto) |
| 36_403_500 + 100_000·r + i | bq_cv_psi_smc.py | replica SMC r, estrazione i | driver ψ |
| 36_403_900 | bq_cv_psi_smc.py | disegno sintetico piccolo | prove rapide |
| 36_404_000 (SEED0 sostituito a mano) | bq_sizing_pilot.py tramite run.sh | come la zona 36_401, con base 36_404_000 | prove brevi S-ID G1, G2, G3 del 27/11 |
| 36_405_000 + 1000·g + rep | bq_cv_psi_smc.py | g: G0=0 … G4=4 | risposte dei generatori (weekend e blocchi); arriva a 36_409_999 |
| 36_411_000–989 | bq_bridge_paired_check.py | riferimenti, catene, proposte (MQ 900+r, M0 950+r) | verifica dell'errore appaiato |
| 36_411_990–992 | bq_bridge_selftest.py | test 5, 6, 7 | selftest bridge |
| 36_500_000 + 4000·g + 40·r + 4·f + c | bq_sid_study.py | studio S-ID completo (non lanciato) | |

**Zona libera per i prossimi lavori:** da 36_412_000 a 36_499_999. Prossima assegnazione: 36_412_000.

## Sovrapposizioni note

Nessuna sovrapposizione cambia un risultato già ottenuto: gli stessi numeri casuali compaiono in usi diversi. Vanno
però evitate d'ora in poi.

1. **Driver ψ contro studio S-ID.** Le repliche SMC del driver con r = 1 usano 36_503_500 + i, che cade nella zona
   g = 0 dello studio S-ID (36_500_000–36_503_999). Prima di lanciare lo studio S-ID va spostato uno dei due. Non si
   cambia il driver mentre girano le corse dei blocchi.
2. **Stabilità SMC e particelle/repliche: zone vicine ma senza valori in comune**, verificato. I semi della stabilità
   finiscono in 60–69 (rep < 10), quelli del confronto in 00–51 (6 ripetizioni). Se il confronto viene ampliato
   (più ripetizioni o configurazioni), conviene comunque una base nella zona libera.
3. **Prove brevi S-ID (base 36_404_000) contro pilota S-ID sospeso (g = 3, cioè G4).** Coincidono i semi delle catene
   e della risposta di G1 nella prova breve con quelli di G4 r0 nel pilota sospeso; i generatori sono diversi. Il
   pilota sospeso non va ripreso con questi semi.
4. **Prova breve G2 (base 36_404_000, g = 1) contro risposte del driver.** 36_405_000 è sia un seme di catena della
   prova breve G2 sia il seme della risposta G0 del driver.
5. **Risolte il 27/11:** selftest del bridge spostato da 36_406_000/001 (risposte G1 del driver) a 36_411_99x;
   verifica appaiata spostata da 36_407_xxx (risposte G2) a 36_411_xxx.
