# Bozza di testo — esito di A-T (P5): § 35.1 del programma generale e riga della tabella D

Claude, 25/12/2026. Da rivedere con Codex prima di inserirla in `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 35.1, sostituisce il punto
«Corsa … armata») e in `docs/TABELLA_D_EQ8_NOTA_BOZZA_20261216.md` (§ 3 della nota, nuova riga dopo quella del passo A).

## Testo per il § 35.1

- **Corsa** (25/12, 06:34:53–06:38:48, codice 0; `bl-at-corsa` partita alla fine di S5, lock di S5 tenuto): 32 000 compiti in 210 s;
  calibrazioni scritte prima dell'osservato (impronte 01b `b6000631…`, 09 `c89cef1d…`); valori osservati uguali al § 6.6 entro
  1,3 · 10⁻¹² (soglia 10⁻⁹). **Riconteggi indipendenti:** Claude (`reviews/AUTONOMA_20261224_AT/riconteggio_at_claude.py`) 0 differenze;
  Codex **CONFERMO** (impronte, conteggi, O3, letture, punteggi di Brier).
- **Esito, per proxy** (verdetti separati, perché le due analisi condividono la risposta HMI; C2 primario, R1 sensibilità; tutto
  condizionato ai prior e al rumore fisso; post hoc, nessun esito confermativo):
  - **SSN mensile (01b), C2, 254 celle:** log₁₀ BF₂₁ −0,051 e log₁₀ BF₁₀ −0,062 → per entrambi «evidenza non decisiva; non decidibile
    per potenza». Falsi favori di BF₂₁ 10, 19, 15 e 32 per mille sotto M0, M1, M0 e M1 con famiglia (soglia 62); discriminazione a
    δ = 20 % 269/1000 (Wilson inferiore 24,2 %, soglia 80 %), a δ = 30 % 392/1000; BF₁₀ > 10 sotto M1 al 10 %: 0/1000. R1 (1931
    regioni): −0,017 e −0,167, stessa lettura (279/1000 a δ = 20 %).
  - **Aree (09), C2, 125 celle:** −0,124 e −0,053 → stessa lettura; discriminazione a δ = 20 % 54/1000 (Wilson inferiore 4,2 %), a
    δ = 30 % 116/1000; BF₁₀ > 10 sotto M1 al 10 % in 0/1000 repliche. R1 (920 regioni): −0,156 e −0,007 (112/1000 a δ = 20 %).
  - **Forma 1 e forma 2 dell'eq. (8)** (eq. 1 contro eq. 2): non decidibili per potenza con entrambi i proxy. Per entrambi i proxy,
    anche il confronto della forma 1 con M0 dà evidenza non decisiva ed è non decidibile per potenza: sotto M1, con un calo del 10 %
    a T mediano, BF₁₀ supera 10 in 0/1000 repliche per ciascun proxy in C2 e in 7/1000 (01b) e 5/1000 (09) in R1.
  - **τ (eq. 2, 4, 17):** O3 non superato in nessuno dei tre scenari (δ = 20 %, 30 %, τ = 1 anno) né livello: 0/1000 repliche con
    rilevazione e τ identificato insieme (Wilson 0–0,38 %); copertura tra le repliche con rilevazione e τ identificato non
    verificabile (denominatore zero). Sull'osservato **«τ non identificato sul
    dato»** per entrambi i proxy e livelli (intervallo 5–95 % più largo di metà del prior con tutti e quattro i prior di τ; mediana
    col prior lungo a 0,34–0,41 dex da quella col prior primario; profilo (a, b) su assi o bordi): posteriore e prior affiancati,
    nessuna stima. τ impliciti delle verità: 01b 2,75 e 3,64 anni, 09 1,43 e 1,88 anni (dentro il prior primario 0,1–5 anni).
  - **Affidabilità di P(M | dati)** (descrittiva, classe per classe): P(M2 | dati) **troppo sicura** nelle classi da 0,8 a 1 in
    entrambe le miscele, per entrambi i proxy e livelli (C2, classe 0,9–1: 01b previsione media 96,2 % contro frequenza vera 73,4 %
    nella miscela nella forma del modello e 94,1 % contro 80,0 % con il generatore E-b; 09 95,8 % contro 70,9 % e 93,3 % contro
    84,0 %); in C2 P(M1) sottostimata nelle classi sotto 0,3; con E-b P(M0) troppo prudente nella classe 0,5–0,6. Brier in C2: 01b
    0,660 (forma del modello) e 0,619 (E-b), 09 0,637 e 0,613. Le P(M | dati) osservate (01b C2 0,38/0,33/0,29; 09 C2 0,39/0,35/0,26)
    restano descrittive.
  - **Lettura per l'eq. (8):** per 01b e 09, separatamente, il verdetto sull'efficienza BL di HMI (eq. 7, 13) coincide con quello del
    passo A con T da B_r (§ 20): il confronto fra le due forme dell'eq. (8) è **non decidibile per potenza** e **τ non è identificato
    sul dato**.

## Riga per la tabella D (§ 3 della nota, dopo «Forme 1–2 e τ, confronto bayesiano M0/M1/M2 (A)»)

| Forme 1–2 e τ con T da SSN mensile (01b) e dalle aree (09), confronto bayesiano calibrato (A-T) | Post hoc, efficienza HMI, C2 primario (01b 254 celle, 09 125 celle), R1 sensibilità; verdetti separati per proxy. In C2 log₁₀ BF₂₁ −0,051 (01b) e −0,124 (09), log₁₀ BF₁₀ −0,062 e −0,053: «evidenza non decisiva; non decidibile per potenza» per entrambe le forme dell'eq. (8) e per entrambi i proxy (discriminazione di BF₂₁ a δ = 20 % 26,9 % e 5,4 %, Wilson inferiore 24,2 % e 4,2 %, soglia 80 %; falsi favori ≤ 32/1000 in tutte le nulle; BF₁₀ > 10 sotto M1 al 10 %: 0/1000); in R1 il verdetto è lo stesso per ciascun proxy. O3 non superato in nessuno scenario (0/1000 repliche con rilevazione e τ identificato); τ non identificato sul dato, nessuna stima. P(M2 \| dati) troppo sicura nelle classi alte (descrittivo). Condizionato ai prior e al rumore fisso | A-T, programma § 35.1 | riconteggi di Claude (0 differenze) e di Codex (CONFERMO), 25/12 |
