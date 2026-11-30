# Ripresa operativa SHARP BL — 30 novembre 2026

Repository `/home/gianluca/BL_v8_3_stable`, branch `v8.4-python-gianluca`. BQ-HMI è la priorità operativa. Per il pilota sintetico di blocco 8, i tempi misurati e il passaggio da 200 a 400 estrazioni di ψ sono nel [resoconto del weekend](BQ_WEEKEND_PILOT_REPORT_20261130.md).

## Blocchi L2

Situazione rilevata il 30 novembre alle 09:41 (ora locale). Il blocco 5, avviato alle 09:22, ha superato i controlli per G0/M0 e G0/MQ a 240 estrazioni. Era in corso G1/M0, con G1/MQ a seguire. Consultare `reviews/BQ_BLOCKS_L2_20261130/REPORT.jsonl` alla ripresa. Il blocco 6 è subordinato a quattro `run_check` validi del 5. Il runner procede in serie e si ferma al primo checkpoint valido fra 240, 320 e 400. Dopo ciascun `block_end`, ricavare il costo dalle quattro voci `run_end` di quel blocco e riportare anche checkpoint e stato dei controlli. [Runner](../reviews/BQ_BLOCKS_L2_20261130/run_blocks.py)

## Prove già preparate e ordine concordato

1. Attendere la conclusione del blocco 5 e dell'eventuale blocco 6. A macchina libera, eseguire la prova rapida del confronto particelle in una directory distinta, poi il confronto a 500 e 1.000. Lo script usa la stessa risposta G1 r0 e otto estrazioni fissate dal fit MQ del weekend (posizioni 0 e 125 di ciascuna delle quattro catene). Semi SMC `36_413_000 + 1000·config + 10·draw + rep`, con `config=0` per 1.000 particelle e `config=1` per 500. Registrare i semi della prova rapida e ogni eventuale riuso prima del lancio. [Script](../scripts/bq_smc_particles_500.py)
2. In una prova separata, dopo il confronto sulle particelle, eseguire il controllo rapido del runner S-ID (`--smoke`) e poi il confronto fra 300 e 1.000 iterazioni di riscaldamento. G2 con `v`, quattro catene per variante, 1.500 estrazioni salvate per catena. Risposta della prova breve G2 (`36_405_099`) e semi di catena `36_412_000+c` condivisi intenzionalmente fra i due riscaldamenti. [Runner](../reviews/BQ_SID_WARMUP_20261130/run.sh)
3. Conservare le tre catene `G1_r0_MQ_v_hn20_c0–c2.npz` in `reviews/BQ_SIZING_PILOT_20261127/CHAINS/` e lasciare sospesi i 13 processi del vecchio pilota. La base del futuro studio S-ID è `36_504_500`, spostata per evitare la sovrapposizione con le repliche SMC del driver. Prossima zona libera da `36_414_000`. [Registro dei semi](SEED_REGISTRY.md) · [Disegno S-ID](BQ_STUDY_DESIGN_DRAFT_20261127.md)

## SFT osservativo — verifica di copertura da concordare

Priorità successiva alla consegna BQ. Lo scopo è verificare quante coppie coprono le quattro celle della bozza con la differenza effettiva fra i `T_OBS` dei due header. Concordare il controllo prima di eseguirlo. Partire dal bacino primario–controllo prima del taglio sul tempo nominale, usare i `T_OBS` in TAI degli header locali e registrare mancanti e incongruenze con i `keys.json`. Applicare i criteri del §4, inclusi l'intervallo di 1–4,5 giorni, la divisione a 3 giorni, la molteplicità NOAA e il requisito geometrico. Riepilogare entrate, uscite e cambi di cella rispetto al conteggio nominale (22 / 19 / 174 / 158), con attenzione alle due celle corte rispetto all'obiettivo di 18 coppie. Per questa verifica bastano catalogo e metadati locali, senza pixel, estrazione del campione o simulazioni. [Bozza del pilota osservativo, §1 e §4](PROTOCOL_SFT_OBSERVED_EVOLUTION_DRAFT.md)

Il [riepilogo del 25 novembre](CODEX_NEXT_SESSION_20261125.md) conserva lo stato precedente e i riferimenti alle altre linee.
