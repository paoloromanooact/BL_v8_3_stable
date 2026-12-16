# Stato della sessione autonoma (16/12 sera)

- 19:16 compito rivisto da Codex (MODIFICO, MODIFICO, ACCETTO al terzo giro); avvio dell'unità bl-claude-autonoma-sera.
- 19:25 letti COMPITO, AGENTS/CLAUDE, programma §§ 9–14, tabella D, STATO del mattino, note TAU_E_FORME e C_ESTESO
  (REV. 2–3), protocolli E, E1, B, C1 e runner. Aree emisferiche: impronte SHA256 verificate (OK); nessun giorno mancante
  fra il 1995 e il 2016; ultima CR completa 2182 (la 2183 ha 11 giorni). Macchina libera (16 CPU, 13 GB disponibili);
  `bl-fetch-mdi-unfilled` ancora attiva. Prossimo: bozza del protocollo H6 aree + codice, poi revisione di Codex.
- 20:05 H6 aree: bozza `docs/PROTOCOL_EQ8_H6_AREAS_DRAFT.md` + `scripts/eq8_h6_areas.py`; Codex MODIFICO (6 punti) →
  MODIFICO (3 punti; accolta la mia controproposta: primario `mdi` = solo ciclo 23, 1184 regioni / 186 celle) → **ACCETTO**
  al terzo giro (`RISPOSTA_CODEX_H6A_R1..R3.txt`, tutti «exit 0»). Prova a secco da 40 repliche in /tmp: catena completa,
  potenza simulata bassa (mdi R1 G₂ 8/40 a δ = 20 %): esito atteso «non decidibile per potenza», dichiarato prima.
  Nota di trasparenza: leggendo l'intestazione di `HEMISPHERIC_SERIES_BY_CR.csv` (per preparare H6 SSN) ho visto le prime
  due righe di dati (CR 275–276, anno 1874, sorgente `sunspot_area_scaled`, non SILSO, fuori dal periodo ARISE).
  Congelamento: protocollo finale `docs/PROTOCOL_EQ8_H6_AREAS.md`, semi 37_740_000–37_749_999 registrati (con la nota sulla
  sovrapposizione già avvenuta fra i semi non registrati di E-b e quelli di H3).
- 20:12 H6 aree **congelato** (437313d, ricevuta 807b96a) e **in corsa** (unità `bl-h6-areas`, 14 processi, log
  `reviews/EQ8_H6_AREAS_RUN.log`); più lenta della stima: ≈ 3 h (fine prevista verso le 23:00).
- 20:45 H6 SSN: bozza `docs/PROTOCOL_EQ8_H6_SSN_DRAFT.md` + `scripts/eq8_h6_ssn.py` (importa senza modificarlo il codice
  congelato di H6 aree). Codex MODIFICO (5 punti) → MODIFICO (sensibilità d'era solo sul campione intero: in C2 il training
  che esclude le CR 2088–2099 perde le due celle del ciclo 24 dell'era MDI) → **ACCETTO** subordinato alla prova a secco dopo
  H6 aree (`RISPOSTA_CODEX_H6S_R1..R3.txt`, tutti «exit 0»). Nota per la lettura di H6 aree: la sensibilità congelata
  `both_era/C2` fuori blocco ha lo stesso difetto e sarà dichiarata non interpretabile.
  Prossimo: progetto di A (protocollo e codice) mentre H6 aree gira; poi prova a secco SSN, congelamento e corsa SSN.
- 20:39 (orario corretto: le due voci precedenti segnate «20:12» e «20:45» erano in realtà verso le 19:40 e le 19:57)
  **A (confronto bayesiano), stadio hmi:** bozza `docs/PROTOCOL_EQ8_A_BAYES_DRAFT.md` + `scripts/eq8_a_bayes.py`; Codex
  MODIFICO (5 punti: rumore fissato prima della risposta e calibrato con la stessa scelta, supporti esatti di τ, profilo
  (a, b) con β profilato, letture, ricevute) → MODIFICO (4 punti) → **ACCETTO** (`RISPOSTA_CODEX_A_R1..R3.txt`, «exit 0»).
  Prova a secco (100 repliche per verità): discriminazione bassa (BF₂₁ > 10 in 26/100 sotto M2 a δ = 20 %; BF₁₀ > 10 in
  0/100 sotto M1 al 10 %): esito atteso «non decisivo; non decidibile per potenza», dichiarato prima. Congelato lo stadio hmi
  (protocollo finale `docs/PROTOCOL_EQ8_A_BAYES.md`, semi 37_760_000–37_779_999 registrati; 37_750_000–37_759_999 prenotati
  per H6 SSN). La corsa A hmi (pochi minuti) parte a macchina libera, dopo H6 aree (in corsa, 550/1500 alle 20:30).
- 21:00 **C esteso, audit cieco:** inventario verificato (unità `bl-fetch-mdi-unfilled` non attiva; PROVENANCE e SHA256SUMS
  presenti; 193 file, CR 1938–1940 mancanti; `sha256sum -c` 193/193 OK). Script `scripts/c_ext_mdi_audit.py` rivisto da
  Codex prima dell'esecuzione: MODIFICO ×3 → **ACCETTO** al quarto giro (`RISPOSTA_CODEX_CEXT_AUDIT_R1..R4.txt`). Eseguito
  (nessun valore di B_r letto): identità della serie (DRMS_ID univoci `mdi.synoptic_Mr_96m:RECNUM:data`, INSTRUME MDI,
  CONTENT «Carrington Synoptic Chart Of Mr Field», BUNIT Mx/cm^2, CALVER64 = 0 registrato senza dedurne la versione), nessuna
  parola chiave di riempimento, griglia unica (fascia 60–75° = 71 righe per emisfero). Copertura f_cop ≥ 95 %: 179/193 mappe
  per emisfero (le 14 non valide sono le lacune di osservazione già note in E-a: 1909–1910, 1937, 1941, 1944–1946, 1986,
  2004–2005, 2011, 2015, 2052, 2086; copertura identica N/S). Ammissibilità per copertura polare: 151 centri per emisfero a
  Δ = 13 (1912–2088), 128 a Δ = 26 (1948–2075), 128 comuni. Prodotti in `results/C_EXTENDED_MDI_AUDIT/`.
- 20:54 (correzione: la voce precedente «21:00» era delle 20:48) **C esteso, bozza del protocollo**
  `docs/PROTOCOL_EQ8_C_EXTENDED_DRAFT.md`: Codex MODIFICO (conteggi con k ≥ 1916: 81 N / 88 S a Δ = 13, 75 N / 82 S a Δ = 26;
  raccordo con pendenza congiunta; semi per scenario; diagnostica del rumore) → MODIFICO (copertura, fattore 10²², sensibilità
  MDI) → **ACCETTO** (`RISPOSTA_CODEX_CEXT_PROT_R1..R3.txt`). **Fermo qui per C esteso:** congelamento, codice
  `scripts/eq8_c_extended.py`, pendenza del raccordo e corsa restano alla sessione con Gianluca. H6 aree in corsa (700/1500).
