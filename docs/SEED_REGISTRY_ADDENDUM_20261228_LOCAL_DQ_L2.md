# Addendum al registro dei semi — programma L, passi L2 (calibrazione sintetica) e L4 (apertura), 28 dicembre 2026

- **Codice:** `scripts/local_dq_l14.py`, `scripts/local_dq_l14_kernels.py`, `scripts/local_dq_l14_campaign.py` (L2),
  `scripts/local_dq_l14_l4.py` (L4, ricevuta propria). **Protocolli:** `docs/PROTOCOL_LOCAL_DQ_L1.md`, `docs/PROTOCOL_LOCAL_DQ_L2.md`
  (L2 § 7.8).
- **Riserva:** 962 000 000–962 099 999. Ricerca di sovrapposizioni (28/12, prima dell'addendum) in `scripts/`, `python/`, `docs/`
  e nel registro: solo occorrenze del programma L (bozze, pilota e codice qui sopra), nessun seme già assegnato; P11b/P11c usano
  le bande 874 M e 875 M, L0 la banda 961 M (961 000 000–961 099 999).
- **Campagna L2 e L4:** 962 000 000–962 098 999. Ogni flusso casuale è `numpy.random.default_rng(chiave)` con chiave
  `[962000000, codice scenario, fase, replica, versione, flusso, HARPNUM]` (chiave unica a sette campi, L2 § 7.8):
  - codici scenario: nulli statistici 1–8 (`stat_a0_s4_iid` = 1, `stat_a0_s4_ar1` = 2, `stat_a0_s10_iid` = 3,
    `stat_a0_s10_ar1` = 4, `stat_a20_s4_iid` = 5, `stat_a20_s4_ar1` = 6, `stat_a20_s10_iid` = 7, `stat_a20_s10_ar1` = 8);
    geometrici 11 (tempi dimezzati), 12 (DS 15°), 13 (nominale DS 10°, scala primaria), 14 (nominale, scala alternativa: solo
    le perturbazioni), 15 (LON×2), 16 (tempi raddoppiati), 17 (DS 5°), 18 (costante); L4 usa il codice 99 (fase 2);
  - fase 0 calibrazione, 1 verifica, 2 apertura L4; replica = indice di replica (statistici) o di geometria (geometrici);
  - versione 0 per livelli, geometria, errori e bootstrap dei nulli statistici e per livelli e geometria dei nulli geometrici;
    perturbazioni: versione 1…5 in calibrazione e 1 in verifica, con il codice 13 per la scala primaria e 14 per quella
    alternativa; bootstrap delle versioni perturbate: codice dello scenario (13 anche per la scala alternativa) e versione pari
    all'indice della versione nel compito (calibrazione 1…5 primaria e 6…10 alternativa; verifica 1 primaria e 2 alternativa),
    lo stesso indice registrato nelle righe dei risultati;
  - flussi: 1 livelli (copula di Joy, HARPNUM = 0), 2 geometria o errori (HARPNUM della sequenza; errori dei nulli statistici
    con HARPNUM = 0), 3 perturbazione (HARPNUM della sequenza), 4 bootstrap (HARPNUM = 0);
  - per ogni compito le perturbazioni della scala alternativa usano il codice 14 con le stesse geometrie e mappe pulite del codice
    13 (riuso intenzionale); iniezioni e griglia τ_loc riusano geometrie, perturbazioni e pesi bootstrap delle repliche di
    verifica del nominale (riuso intenzionale, L2 § 7.8).
- **Pilota, tarature e benchmark (già usati, fuori dalla campagna):** 962 099 000 + k: 962 099 000 pilota e benchmark
  (`SEED_SCRATCH`, `SEED_BENCH`, codici 11–18 e 77 per il confronto B = 1000/2000); 962 099 017 equivalenza a tre vie; 962 099 031/032 taratura e conferma del rumore;
  962 099 041/042 taratura e conferma di Joy; 962 099 051 confronto con L0-A1; 962 099 061 equivalenza sul disegno intero.
