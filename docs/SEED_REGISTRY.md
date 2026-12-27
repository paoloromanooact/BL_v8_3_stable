# Registro dei semi (BL, codice in `scripts/` e `python/`)

**Ultimo aggiornamento:** 30 novembre 2026, riserva della zona dei fit HMI (prima versione nello stesso giorno, Claude).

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
| 36_504_500 + 4000·g + 40·r + 4·f + c (fino a 36_600_499) | bq_sid_study.py | studio S-ID completo (non lanciato); base spostata da 36_500_000 il 30/11 | |
| 36_412_000–003 (catene), 36_405_099 (risposta, riuso voluto) | reviews/BQ_SID_WARMUP_20261130/run.sh | stesse catene per i due riscaldamenti (riuso voluto); risposta = quella della prova breve G2 | confronto riscaldamento 300 / 1000 su G2 con v (preparato) |
| 36_413_000 + 500·config + 10·draw + rep (36_413_000–36_413_579) | scripts/bq_smc_particles_500.py | config 0 = 1000, 1 = 500 particelle; draw 0–7; rep 0–9 | confronto 500 / 1000 particelle; la prima formula (1000·config) toccava la zona HMI, corretta il 30/11 prima della corsa |

| 36_414_000–36_443_999 (riservata) | BQ-HMI, fit di validazione incrociata (bozza rev. 5.1, §6quater.3) | SMC 36_414_000 + 3000·b + 1000·r + i; M0/MQ appaiati per blocco e sensibilità sugli stessi blocchi (riusi voluti) | dati reali, dopo il congelamento |
| 36_444_000–36_444_999 (riservata) | BQ-HMI, catene del training | 36_444_000 + 100·variante + 10·b + c (variante 0–9) | |
| 36_445_000–36_445_099 (riservata) | BQ-HMI, fit sull'intero campione | 36_445_000 + 10·variante + c | |
| 36_446_000–36_457_999 (riservata) | BQ-HMI, confronto solo in avanti | SMC 36_446_000 + 3000·b + 1000·r + i (b 0–3) | |

| 36_458_000–36_460_999 (selftest) | bq_cv_psi_smc_selftest.py | catene 36_458_000 + c, SMC 36_459_000 + 1000·r + i | selftest del driver rev. 5.1 |

| 36_461_000–36_461_999 (selftest) | bq_full_posterior_selftest.py | 36_461_000 (+1 disegno, catene 36_461_000 + c) | selftest del fit sull'intero campione |

(30 novembre: la prova del fit sull'intero campione a 3000 iterazioni ha usato la base 36_461_100, catene 36_461_100 + c,
dentro questa zona di selftest e senza sovrapposizioni con 36_461_000–36_461_003.)

| 36_462_000–36_466_999 (riservata, proposta) | BQ-HMI tappa 1, pacchetto sintetico P1 (§00) | catene 36_462_000 + 1000·caso + 10·replica + c (caso 0–4, replica 0–19, c 0–3); risposte G1/G2 dei generatori del driver 36_405_000 + 1000·indice + replica | non ancora usata |
| 36_467_000–36_467_999 (riservata, proposta) | BQ-HMI tappa 1, risposte del nullo t₄ G0t4 | 36_467_000 + replica (0–19) | non ancora usata |

| 36_468_000 (usato) | BQ-HMI confronto L1 (§00, `scripts/bq_bic_l1.py`) | partenze dell'ottimizzazione: default_rng(36_468_000), 19 perturbazioni | |

| 36_469_000–36_469_399 (riservata) | BQ-HMI sensibilità L1 (`scripts/bq_power_l1.py`) | risposte 36_469_000 + 100·ampiezza + replica (ampiezze 0–3, repliche 0–19) | |

| 36_470_000 (usato) | diagnosi descrittiva dei residui BQ-HMI (`reviews/BQ_HMI_OBSERVED_20261130/joy_slopes_and_residuals.py`) | default_rng(36_470_000), 200 estrazioni dei latenti | |
| 36_471_000–36_471_499 (usata solo per la replica 0) | BQ-D prova breve del 1° dicembre (collaudo, risultati letti) | risposte 36_471_000 + 100·generatore (replica 0) | non entra nelle prove registrate |
| 36_472_000–36_472_499 (riservata) | BQ-D prove sintetiche registrate (`scripts/bq_d_synth.py`, revisione di Codex del 1° dicembre) | risposte 36_472_000 + 100·generatore + replica (generatori 0–4, repliche 0–19) | dopo il congelamento |
| 36_471_900 (riservato) | BQ-D controllo delle code per terzili (`scripts/bq_d_l1.py`) | default_rng(36_471_900), 200 estrazioni dei latenti | |
| 36_461_400 (selftest) | `bq_d_l1.py --selftest` | disegno sintetico piccolo | |

| 36_475_000–36_494_999 (riservata) | BQ-D A3, validazione predittiva L2 (10 blocchi × D1/D3) | base 36_475_000 + 1000·(2·blocco + indice del modello); catene base+c; SMC base+10+2·i+r (i 0–399, r 0 principale o 1 controllo) | indipendenti fra modelli e blocchi; non ancora usata |

| 36_474_000–36_474_999 | BQ-D R1, calibrazione sintetica degli errori robusti (`scripts/bq_d_r1.py`) | default_rng(36_474_000 + 200·generatore + replica), generatori nell'ordine di `bq_d_l1.GENERATORS`, repliche 0–199 | usata il 2 dicembre prima del congelamento R1 (pilota a 20 repliche nel selftest con gli stessi semi) |
| 36_495_000–36_495_999 | BQ-D R2 rev. 1, calibrazione con test t CR1 (`scripts/bq_d_r2.py`) | default_rng(36_495_000 + 200·generatore + replica), repliche 0–199 | usata il 2 dicembre; calibrazione fallita (G_a 19/200), conservata |
| 36_496_000–36_496_999 | BQ-D R2 rev. 2, calibrazione con wild cluster bootstrap | risposte default_rng(36_496_000 + 200·generatore + replica); bootstrap di ogni replica default_rng((seme, 1)) | usata il 2 dicembre. **Collisione dichiarata:** il bootstrap osservato di R2 ha usato default_rng(36_496_999), lo stesso seme della risposta sintetica G_floor replica 199 |

| 36_497_000–36_497_419 | BQ-D R4, calibrazione BIC con pavimento (`scripts/bq_d_r4.py`) | default_rng(36_497_000 + 100·generatore + replica), repliche 0–19 (4 repliche di una prima corsa senza provenienza conservate a parte) | usata il 2 dicembre; calibrazione non superata, R4 non eseguito sui dati |
| 36_497_500 | BQ-D R3a, 80 partenze aggiuntive del fit L1 a 100 partenze | default_rng(36_497_500) | usato il 2 dicembre |
| 36_497_600–36_498_799 | BQ-D R3b, calibrazione appaiata (`scripts/bq_d_r3.py`) | default_rng(36_497_600 + 200·generatore + replica), 6 generatori (5 del §5 + G_diff), repliche 0–199 | usata il 2 dicembre |
| 36_498_900, 36_498_901 | BQ-D R3, bootstrap del dato osservato (R3b; R3a con +1) | default_rng | usati il 2 dicembre |
| 36_498_950 | BQ-D R5, bootstrap del dato osservato | default_rng | usato il 2 dicembre |
| 36_499_000–36_499_999 | BQ-D R5, calibrazione (`scripts/bq_d_r5.py`) | default_rng(36_499_000 + 200·generatore + replica), repliche 0–199; bootstrap default_rng((seme, 1)) | usata il 2 dicembre |
| 36_700_000–36_749_999 | Joy 24–25, validazione (`scripts/joy_24_25.py`, `docs/PROTOCOL_JOY_24_25.md`) | default_rng(36_700_000 + 10 000·indice scenario + replica esterna), repliche 0–999 (collaudo 5000–5011 del 4/12, disgiunto); bootstrap SeedSequence((seme, 1)); tentativi default_rng(seme·7 + 3 + …) | registrata il 4 dicembre |
| 37_130_000–37_172_999 | Equazione (8) C1 (`scripts/eq8_hmi_compare.py`, `docs/PROTOCOL_EQ8_HMI.md`) | 37_130_000 + 10_000·fase + 1000·scenario + replica | registrata il 13 dicembre (in uso dall'11) |
| 20261212 | Equazione (8) potenza (`scripts/eq8_hmi_power.py`, `docs/PROTOCOL_EQ8_HMI_POWER.md`) | seme base con flussi derivati per proxy e replica | registrata il 13 dicembre (in uso dal 12) |
| 37_250_000–37_250_003 | Campo polare a più origini (`scripts/polar_multi_origin.py`, `docs/PROTOCOL_POLAR_MULTI_ORIGIN.md`) | 37_250_000 + i, i = 0–3 | registrata il 13 dicembre |
| 37_300_000–37_399_999 | Equazione (8) R1 (37_300_000–37_349_999) e C2 (37_350_000–37_399_999), `docs/PROTOCOL_EQ8_HMI_R1_C2.md` (tappa A, 14/12) | seme = base + 1000·slot + r (calibrazione) o + 200 + r (verifica), slot 0–45, r = 0–199; stessi semi per le varianti A e B con il runner | riservata il 13 dicembre, verificata libera |
| 37_400_000–37_449_999 (riservata) | Equazione (8), protocollo C, ricalibrazione empirica post hoc (`scripts/eq8_hmi_protocolC.py`) | default_rng(37_400_000 + 1000·slot + r), slot 0–30, r = 0–198 in calibrazione e 200–399 in verifica; un seme per risposta appaiata R1/C2 | registrata al congelamento il 14 dicembre 2026 |
| 37_450_000–37_499_999 (riservata) | Equazione (8), emendamento C1 al protocollo C, generatore empirico corretto (`scripts/eq8_hmi_protocolC1.py`, `docs/PROTOCOL_EQ8_HMI_C1_AMENDMENT.md`) | default_rng(37_450_000 + 1000·slot + r), slot 0–30, r = 0–198 in calibrazione e 200–399 in verifica (massimo 37_480_399); un seme per risposta appaiata R1/C2 | registrata al congelamento il 15 dicembre 2026, verificata libera |
| 37_500_000–37_509_999 (riservata) | Equazione (8), protocollo E1, confronto dell'efficienza con ARISE e Yeates (`scripts/eq8_arise_efficiency_e1.py`, `docs/PROTOCOL_EQ8_ARISE_EFFICIENCY_E1.md`) | default_rng(37_500_000 + 100·k), k = 0–3, 20–23, 30, 40–55, 60–63, 73, 76, 80 (§ 6 del protocollo); dry-run con default_rng(12345) per valori finti | registrata al congelamento il 15 dicembre 2026, verificata libera |
| 37_510_000–37_519_999 (riservata) | Equazione (8), passo B, forma 1 e test 2–4 della nota (`scripts/eq8_b_form1_tests.py`, `docs/PROTOCOL_EQ8_B_FORM1_TESTS234.md`) | default_rng(37_510_000 + 100·k), k = 1–7, 13 (§ 6 del protocollo); selftest con semi locali fissi su dati sintetici | registrata al congelamento il 15 dicembre 2026, verificata libera |
| 37_530_000–37_539_999 (riservata) | Equazione (8), passo H3, forma 1, intervallo calibrato per a (`scripts/eq8_h3_form1_interval.py`, `docs/PROTOCOL_EQ8_H3_FORM1_INTERVAL.md`) | generatore C1: 37_531_000 + j (griglia), 37_532_000–37_534_999 (copertura), 37_535_000 + j, 37_536_000 + j (sensibilità), j < 1000; bootstrap default_rng(37_537_000 + 100·k), k = 1–2; selftest con semi locali fissi su dati sintetici | registrata al congelamento il 16 dicembre 2026, verificata libera |
| 37_700_000–37_719_999 (riservata) | Equazione (8), passo H2, sorgente cumulata contro momento polare (`scripts/eq8_h2_cumulative_source.py`, `docs/PROTOCOL_EQ8_H2_CUMULATIVE_SOURCE.md`) | default_rng(37_700_000 + 10 000·(ciclo − 24) + 100·Δ + L), ciclo 24–25, Δ ∈ {7, 13, 26}, L ∈ {13, 26, 39} (massimo 37_712_639); bootstrap a blocchi circolari; selftest con semi locali fissi su dati sintetici | registrata al congelamento il 16 dicembre 2026, verificata libera |
| 37_720_000–37_729_999 (riservata) | Equazione (8), passo H5, test 3 sui cataloghi di tilt MWO e DPD (`scripts/eq8_h5_tilt_catalogues.py`, `docs/PROTOCOL_EQ8_H5_TILT_CATALOGUES.md`) | default_rng(37_720_000 + 100·k), k = indice progressivo delle configurazioni (misura × variante, fase «all»; k < 100); bootstrap sulle SSE dei blocchi; selftest con semi locali fissi su dati sintetici | registrata al congelamento il 16 dicembre 2026, verificata libera |
| 37_730_000–37_739_999 (riservata) | Equazione (8), passo H8, previsione 3, contributo dipolare firmato per BMR (`scripts/eq8_h8_per_bmr_contribution.py`, `docs/PROTOCOL_EQ8_H8_PER_BMR_CONTRIBUTION.md`) | default_rng(37_730_000 + 100·k), k = indice progressivo delle varianti (k < 100); bootstrap a blocchi di calendario; selftest con semi locali fissi su dati sintetici | registrata al congelamento il 16 dicembre 2026, verificata libera |
| 37_740_000–37_749_999 (riservata) | Equazione (8), passo H6 con le aree (§ 8.3), efficienza ARISE MDI+HMI contro T dalle aree emisferiche (`scripts/eq8_h6_areas.py`, `docs/PROTOCOL_EQ8_H6_AREAS.md`) | default_rng(37_740_000 + r) calibrazione (r = 0–499), default_rng(37_741_000 + r) verifica (r = 0–999); prova a secco, timing e risposta sintetica 90_740_000 + scarti (fuori registro, solo /tmp) | registrata al congelamento il 16 dicembre 2026 sera, verificata libera |
| 37_760_000–37_779_999 (riservata) | Equazione (8), passo A, confronto bayesiano delle due forme (`scripts/eq8_a_bayes.py`, `docs/PROTOCOL_EQ8_A_BAYES.md`) | stadio hmi default_rng(37_760_000 + 1000·i + r), i = 0–6 (verità), r = 0–999; stadio arise default_rng(37_770_000 + 1000·i + r), i = 0–4; seme scritto in ogni riga di calibrazione; prova a secco 90_760_000 + 1000·i + r e risposta sintetica 90_769_000 (fuori registro, solo /tmp) | registrata al congelamento dello stadio hmi il 16 dicembre 2026 sera, verificata libera |
| 37_750_000–37_759_999 (riservata) | Equazione (8), passo H6 con SSN (§ 8.3, eccezione dichiarata), `scripts/eq8_h6_ssn.py`, `docs/PROTOCOL_EQ8_H6_SSN.md` | default_rng(37_750_000 + r) calibrazione (r = 0–499), default_rng(37_751_000 + r) verifica (r = 0–999); prova a secco 90_750_000 + scarti | prenotata il 16 dicembre 2026 sera; si conferma al congelamento di H6 SSN |
| 37_780_000–37_789_999 | Equazione (8), passo C esteso (test 5, polo MDI non riempito), `scripts/eq8_c_extended.py`, `docs/PROTOCOL_EQ8_C_EXTENDED.md` | bootstrap default_rng(37_780_000 + Δ) primario, + 100 + Δ (L 13), + 200 + Δ (L 39), + 300 + Δ (WSO), + 400 + Δ (combinato), + 500 + Δ (era HMI), + 600 + Δ (ARISE–SHARP); calibrazione e potenza default_rng(37_781_000 + 1000·slot + r) | registrata al congelamento il 17 dicembre, verificata libera |
| 37_860_000–37_869_999 | Equazione (8), test 5 ricalibrato (§ 18), `scripts/eq8_test5_recal.py`, `docs/PROTOCOL_EQ8_TEST5_RECAL.md` | C: calibrazione 37_860_000 + r, verifica 37_861_000 + r, potenza 37_862_000–37_863_599; C esteso: 37_865_000 + r, 37_866_000 + r, potenza 37_867_000–37_869_199 | registrata al congelamento il 17 dicembre |
| 37_900_000–37_999_999 | Equazione (8), passo B1 (Mount Wilson 1976–2012), `scripts/eq8_b1_mwo.py`, `docs/PROTOCOL_EQ8_B1_MWO.md` | seme = 37_900_000 + 400·indice dello slot + (0 calibrazione / 200 verifica) + r, indice ≤ 148 (massimo 37_959_599); bootstrap della stabilità di O2 37_999_000 | registrata al congelamento il 20 dicembre, verificata libera |
| 39_000_000–39_099_999 | Equazione (8), C lungo (test 5, prima forma dell'eq. 23, 1907–2016), `scripts/eq8_c_long.py`, `docs/PROTOCOL_EQ8_C_LONG.md` | tabella del § 7 del protocollo (SEEDS nel codice): G1 39_000_000–39_004_199, G2 39_005_000–39_006_999, bootstrap 39_007_000–39_008_999, K3 39_009_000+r, secondarie e sensibilità 39_010_000–39_030_999, insieme di τ 39_040_000 + 1000 j + r (j = 0–6); prova a secco con seme 38_999_999_000, fuori dal registro | registrata al congelamento il 21 dicembre, verificata libera |
| 44_200_000–44_299_999 | Equazione (8), passo S2, le due forme con T = √SSN mensile (`scripts/eq8_s2_ssn_forms.py`, `docs/PROTOCOL_EQ8_S2_SSN_FORMS.md`) | seme = 44_200_000 + 400·indice dello slot di B1 + (0 calibrazione / 200 verifica) + r, indice ≤ 148 (massimo 44_259_599); bootstrap della stabilità di O2 44_299_000; prova a secco 90_420_000 + scarti, fuori registro | registrata al congelamento il 21 dicembre, verificata libera |
| 44_300_000–44_399_999 | Equazione (8), passo S3, seconda forma eq. (23) (`scripts/eq8_s3_ssn_yield.py`, `docs/PROTOCOL_EQ8_S3_SSN_YIELD.md`) | Analisi a = 0–7, 44_300_000 + 10 000·a + offset + r (0 calibrazione, 1000 V0, 2000 V1, 3000 V2, 4000 V3, 5000–7199 potenza); bootstrap media 44_390_000 + a; prova a secco 90_430_000 + scarti | registrata al congelamento il 21 dicembre, verificata libera |
| 44_400_000–44_409_999 | Equazione (8), passo K, Kodaikanal 1906–1987, test 3 (eq. 21) (`scripts/eq8_k_kodaikanal.py`, `docs/PROTOCOL_EQ8_K_KODAIKANAL.md`) | configurazione i = 0–16: bootstrap di G₃ default_rng(44_400_000 + 100·i), bootstrap delle pendenze default_rng(44_400_000 + 100·i + 50) (massimo 44_401_650); prova a secco 90_440_210 + scarti, fuori registro | registrata al congelamento il 21 dicembre, verificata libera |
| 44_600_000–44_699_999 | Equazione (8), fit di dinamo D-L (estensione dichiarata della nota, programma § 27.1) (`scripts/eq8_dl_dynamo.py`, `scripts/eq8_dl_filter.c`, `docs/PROTOCOL_EQ8_D_L.md`) | D1 44_600_000 + r (riserva + 500); nullo 44_610_000 + r; verifica 44_620_000 + r; nulli perturbati 44_625_000 + r e 44_627_000 + r; alternative 44_630_000 + 1000·j + r; D2b 44_650_000 + r; D3 44_660_000 + 1000·g + r; copertura 44_670_000 + r; Sobol 44_690_000 (stabilità 44_690_001); rumore lungo del pareggiamento 44_698_000 + j; ammissibilità 44_699_000; prova a secco 90_460_000 + scarti e 90_470_000–90_569_999, fuori registro | registrata al congelamento il 21 dicembre, verificata libera |
| 44_500_000–44_599_999 (da evitare) | Bozza M-AQ originaria (`scripts/eq8_d_dynamo.py`, non eseguita sui dati): i semi sono stati usati nella prova a secco `/tmp/eq8_d_dry1` (segnalazione di Codex, 22/12) | — | annotata il 22 dicembre, non si riusa |
| 44_700_000–44_799_999 | Equazione (8), fit di dinamo M-AQ con legge delle osservazioni estesa (chiusura secondaria, diversa dalla nota) (`scripts/eq8_maq_dynamo.py`, `scripts/eq8_maq_filter.c`, `docs/PROTOCOL_EQ8_D_MAQ.md`) | D1 44_700_000 + r (riserva + 500); nullo 44_710_000 + r; verifica 44_720_000 + r; nulli perturbati 44_725_000 + r e 44_727_000 + r; alternative 44_730_000 + 1000·j + r; D2b 44_750_000 + r; D3 44_760_000 + 1000·g + r; copertura 44_770_000 + r; Sobol 44_790_000 (stabilità 44_790_001); rumore lungo del pareggiamento 44_798_000 + j; ammissibilità 44_799_000; prova a secco 90_580_000–90_699_999 (ammissibilità 90_699_000, pareggiamento 90_698_000 + j), fuori registro | registrata al congelamento il 22 dicembre, verificata libera |
| 44_800_000–44_899_999 | Equazione (8), passo S4, test 2, 3, 4 e previsioni 2, 3, 4 con T = ±√SSN mensile (`scripts/eq8_s4_ssn_tests.py`, `docs/PROTOCOL_EQ8_S4_SSN_TESTS.md`) | celle: scenario j = 0–9, replica r = 0–199, 44_800_000 + 1000·j + r; test 3: spostamento 44_820_000 + r, nullo di modello 44_821_000 + r; previsione 3: spostamento 44_830_000 + r (bootstrap 44_850_000 + r), nullo di modello 44_831_000 + r (bootstrap 44_851_000 + r), iniezione 44_840_000 + r (bootstrap 44_860_000 + r); verifica Nord–Sud 44_880_000 + r; osservato 44_890_000, 44_891_000, 44_892_000; prova a secco con i semi spostati di +45_900_000 (90_700_000–90_792_199), fuori registro | registrata al congelamento il 22 dicembre, verificata libera |
| 44_900_000–44_999_999 | Equazione (8), fit di dinamo D3-R, terza famiglia (estensione dichiarata, programma § 31; `scripts/eq8_d3_dynamo.py`, `scripts/eq8_d3_filter.c`, `docs/PROTOCOL_EQ8_D3.md`) | D1 44_900_000 + r (riserva + 500); nullo 44_910_000 + r; verifica 44_920_000 + r; nulli perturbati 44_925_000 + r e 44_927_000 + r; alternative 44_930_000 + 1000·j + r; D2b 44_950_000 + r; D3 44_960_000 + 1000·g + r; copertura 44_970_000 + r; Sobol 44_990_000 (stabilità 44_990_001); rumore lungo del pareggiamento 44_998_000 + j; ammissibilità 44_999_000; prova a secco e D0 fuori registro: 90_800_000–90_890_001, 90_895_000–90_895_311, 90_895_900, 90_895_901, 90_898_000 + j, 90_899_000 | registrata al congelamento il 23 dicembre, verificata libera |
| 45_000_000–45_099_999 (consumato) | Equazione (8), passo S5-SSN, intervallo iniziale: la prima prova a secco del 23/12 (`/tmp/eq8_s5_dry`) ne ha usato 131 semi prima della separazione dei semi di prova (Codex S5_R3) | — | occupato, non si usa |
| 45_100_000–45_199_999 | Equazione (8), passo S5-Br, T dal campo B_r HMI mascherato lisciato con SG55 ordine 3 (`scripts/eq8_s5_br_long_smoothing.py`, `docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md`) | 45_100_000 + 400·indice dello slot di B1 + (0 calibrazione · 200 verifica) + r; bootstrap O2 45_199_000; prova a secco e timing 91_100_000 + …, 91_199_000, 91_199_500, fuori registro | registrata al congelamento il 23 dicembre, verificata libera |
| 45_200_000–45_299_999 | Equazione (8), passo S5-SSN, T = ±√SSN mensile lisciato con SG49 ordine 3 (`scripts/eq8_s5_long_smoothing.py`, `docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md`) | 45_200_000 + 400·indice dello slot di B1 + (0 calibrazione · 200 verifica) + r (massimo 45_259_398); verità incrociata 45_290_000 + 100·j + r; bootstrap O2 45_299_000; prova a secco e timing 91_000_000 + …, 91_090_000 + …, 91_099_000, 91_099_500, fuori registro | registrata al congelamento il 23 dicembre, verificata libera |
| 45_500_000–45_599_999 | Equazione (8), passo A-T, calibrazione bayesiana delle due forme con T da SSN mensile (01b) e dalle aree (09) (`scripts/eq8_at_bayes.py`, `docs/PROTOCOL_EQ8_AT.md`) | proxy p = 0 (01b), 1 (09), B_p = 45_500_000 + 50_000·p; verità i = 0–6: B_p + 1000·i + r (r = 0–999); miscela (i) R1 B_p + 10_000 + r, C2 B_p + 30_000 + r; miscela (ii) B_p + 20_000 + r (r = 0–2999); 32 000 semi espansi, tutti distinti (verificato da `freeze`); prova a secco 92_500_000 + stessi scostamenti e risposta 92_590_000, fuori registro | registrata al congelamento il 24 dicembre, verificata libera (grep di Claude e di Codex) |
| 45_600_000–45_899_999 | Equazione (8), passo A-L, confronto bayesiano e di verosimiglianza calibrato delle due forme sulla resa polare secolare (`scripts/eq8_al_bayes.py`, `docs/PROTOCOL_EQ8_AL.md`) | verità t = 0–58 (ordine del § 5), generatore gen = 0 (G1), 1 (G2), tipo k = 0 (calibrazione), 1 (verifica): 45_600_000 + 4000·t + 2000·gen + 1000·k + r (r = 0–999); miscele (i), (ii) G1, (ii) G2: 45_840_000 + 3000·m + r (r = 0–2999); secondaria τ_d = 10 anni: 45_849_000 + 1000·k + r; 247 000 semi espansi, tutti distinti (verificato da `freeze`); prova a secco 92_600_000 + stessi scostamenti e risposta 92_890_000, fuori registro | registrata al congelamento il 24 dicembre, verificata libera (grep di Claude e di Codex) |
| 45_900_000–46_199_999 | Equazione (8), passo A-T-V, verosimiglianza calibrata delle due forme e di τ con T da SSN mensile (01b) e dalle aree (09) (`scripts/eq8_atv_lik.py`, `docs/PROTOCOL_EQ8_ATV.md`) | proxy p = 0 (01b), 1 (09), verità t = 0–60 (ordine del § 3), tipo k = 0 (calibrazione), 1 (verifica): 45_900_000 + 150_000·p + 2000·t + 1000·k + r (r = 0–999); 244 000 semi espansi, tutti distinti (verificato da `freeze`); prova a secco 93_000_000 + stessi scostamenti e risposta 93_290_000, fuori registro | registrata al congelamento il 24 dicembre, verificata libera (grep di Claude e di Codex) |
| 47_830_000–47_839_999 | Equazione (8), passo P10a, predittori T e Ṫ di HMI 03 su segnali sintetici con derivata nota (`scripts/eq8_p10a.py`, `docs/PROTOCOL_EQ8_P10A.md`) | `PCG64(SeedSequence([base + i, j, e]))`, verità j = 0–62, scenario e = 1–4: costruzione base 47_830_000, i = 0–999; verifica base 47_832_000, i = 0–1999; timing e controlli base 47_835_000, i = 0–99 (selftest j = 0, e = 3; timing j = 2); resto dell'intervallo riservato a P10a; prova a secco con basi +50_000_000, fuori registro | registrata al congelamento il 27 dicembre, verificata libera (grep di Claude e di Codex) |
| 47_850_000–47_999_999 | Equazione (8), passo P10b, test Λ₂₁ calibrato sul nullo composito per HMI 03 (`scripts/eq8_p10b.py`, `docs/PROTOCOL_EQ8_P10B.md`) | `default_rng(seme)`: calibrazione delle nulle 47_850_000 + 2000·t + r (t = 0–8, r < 2000); verifica delle nulle 47_868_000 + 2000·t + r; verifica delle primarie 47_886_000 + 2000·(t − 9) + r; verifica descrittiva 47_890_000 + 1000·(t − 11) + r (t = 11–46, r < 1000); timing 47_926_000–47_926_999; disegno con errore del proxy: E-b 47_930_000 + 1200·l + 200·m + r, proxy E2 `SeedSequence([47_950_000 + 200·l + r, j, 2])`; 76 000 + 10 800 + 1800 semi distinti (selftest); prova a secco con basi +50_000_000, fuori registro | registrata al congelamento il 27 dicembre, verificata libera (grep di Claude e di Codex) |
| 48_000_000–50_199_999 | Equazione (8), passo P10c, regione di Neyman calibrata di (a, b) per HMI 03 e proiezione su τ (`scripts/eq8_p10c.py`, `docs/PROTOCOL_EQ8_P10C.md`) | `default_rng(seme)`: calibrazione del punto g = 43·i_a + i_b (0–1977) 48_000_000 + 1000·g + r (r < 1000; fino a 49_977_999); validazione 50_100_000 + 1000·v + r (v = 0–8); bande del rumore 50_110_000 + 1000·m + r (m = 0, 1); timing 50_120_000–50_120_999; 50_000_000 resta il limite esclusivo di `scripts/hmi_followups.py`; prova a secco con basi +50_000_000 (98_000_000–100_120_999), fuori registro | registrata al congelamento il 27 dicembre, verificata libera (grep di Claude e di Codex) |

**Zone disponibili in questo intervallo:** 36_497_420–36_497_499, 36_498_800–36_498_899, 36_498_902–36_498_949,
36_498_951–36_498_999. La base 36_473_000 è
assegnata alle catene A1 e documentata nella ricevuta locale dell'appendice.

## Sovrapposizioni note

Nessuna sovrapposizione cambia un risultato già ottenuto: gli stessi numeri casuali compaiono in usi diversi. Vanno
però evitate d'ora in poi.

1. **Driver ψ contro studio S-ID: risolta il 30/11.** Le repliche SMC del driver con r = 1 usano 36_503_500 + i (i <
   1000), che cadeva nella zona g = 0 dello studio S-ID. La base dello studio è passata a 36_504_500: valori
   36_504_500–36_600_499, nessuna intersezione con il driver (r 0–3) né con le risposte dei generatori (verificato). Il
   driver resta invariato. I 500 valori oltre 36_599_999 sono liberi.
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
6. **E-b contro H3 (annotata il 16/12 sera, al congelamento di H6).** I semi di E-b (default_rng(37_520_000 + 100·k),
   k = 0–799, `scripts/eq8_e_power.py`) non risultano registrati; la taratura k = 100–199 usa 37_530_000–37_539_900, che cade
   nell'intervallo di H3 (37_530_000–37_539_999: 37_531_000 + j, 37_532_000–37_534_999, 37_535_000 + j, 37_536_000 + j,
   37_537_000 + 100·k). Stessi interi in usi diversi (generatori diversi), nessun risultato cambia; da evitare d'ora in poi.
   L'intervallo 37_520_000–37_599_999 va considerato occupato da E-b.
