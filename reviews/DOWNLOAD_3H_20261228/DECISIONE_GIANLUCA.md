# Decisione di Gianluca (28/12/2026, ~15:55): scaricare le mappe a 3 ore mentre procede l'analisi giornaliera

Testo: «nel frattempo che facciamo questa analisi giornaliera potremmo già scaricare le mappe a 3 ore».
Contesto: esito L0 (`reviews/QUENCHING_LOCALE_20261228/ESITO_L0.md`): criterio D-L1 «no» per il conteggio, cadenza non valutabile
(R su 3 HARP per ramo); scale osservate t_ev ≈ 12 giorni in mediana, 4 giorni al 10° percentile: alle giornaliere τ_loc di ore
non è visibile. La decisione di acquisizione spetta a Gianluca (§ 9 del protocollo L0); è un'acquisizione di dati, non un'analisi:
nessun uso nelle analisi L1/L2 senza un protocollo che lo preveda.

- Selezione: `selection_3h.py` → `SELECTION_3H.csv`: stesse 2 483 HARP di DAILY_SELECTION; T_REC alle 00, 03, …, 21 TAI;
  |LON_FWT| ≤ 60°, USFLUX > 0; nessun filtro su QUALITY (registrata in keys.json; 103 845 su 148 464 con QUALITY 0/0x80: le ore
  06 e 18 TAI sono di norma segnalate); escluse le mappe giornaliere delle 12:00 già presenti. Prima i record del ramo di
  crescita (≤ primo massimo orario di USFLUX): 55 519.
- 148 464 record, ~159 GB stimati, ~2–3 giorni al ritmo del download del 4/12 (19,3 GB in ~7 h). Spazio libero 2,7 TB.
- Download: `download_3h.py` (copia di download_daily.py, metodo «as-is» senza job di export), `run_download.sh` (ripresa
  automatica, fino a 20 passaggi), servizio `systemd-run --user --unit=bl-download-3h` (MemoryMax 4G), log `download.log`.
  Destinazione `data/sharp/fits_3h/` (= /storage/shared/gianluca/SHARP_BL/fits_3h). Avvio 28/12 15:57.
- Limite noto da fissare prima di qualsiasi uso infra-giornaliero: oscillazione orbitale di SDO a 12/24 h (correzione con la
  velocità orbitale o differenze a 24 h esatte, da decidere prima dell'analisi; nota di Codex).
