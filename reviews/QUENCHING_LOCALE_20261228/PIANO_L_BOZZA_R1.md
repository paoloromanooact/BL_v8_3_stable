# Programma L — quenching dinamico nella singola regione (bozza rev. 1, Claude, 28/12/2026)

Richiesta di Gianluca (28/12, 15:00): «dobbiamo fare questo», con la proposta incollata (Codex, TUI). Priorità sopra P11
(P11 in pausa dalle 15:03, timer `bl-sorveglia-p11` fermato). Studio distinto dall'eq. (8) emisferica e da P11.

## Domanda

Nella stessa regione HMI, a parità di campo locale T_i, l'efficienza BL è più bassa quando T_i cambia più rapidamente?
- M1 locale: q = 1 / (1 + T_i²/T_q²) (forma 1 della nota con il campo della regione);
- M2 locale: q = 1 / (1 + (T_i² + τ_loc² Ṫ_i²)/T_q²) (forma 2);
- M0: q costante.
τ_loc è la scala dell'evoluzione della regione (ore–giorni), non il τ emisferico dell'eq. (8).
Quantità primaria (interpretabile anche con τ_loc incerto): calo percentuale dell'efficienza ad alto |Ṫ_i| rispetto a
basso |Ṫ_i|, a parità di T_i, dentro la stessa regione.

## Dati esistenti (inventario dell'agente, 28/12)

- Epoche: `reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/risultati/EPOCHS.csv`: 17 976 righe, 2 483 HARP,
  **una epoca al giorno alle 12:00 TAI**, |LON_FWT| ≤ 50°, ~7 epoche per HARP (max 17). Campione W (±50°) = 15 664 epoche,
  2 217 regioni dopo i filtri (`scripts/tilt_disk_artefact_synth.py:76-93`). Colonne: tilt, d_cm, phi_mx, lat, LON, B0, hale.
- Mappe Br + bitmap per le stesse epoche: `/storage/shared/gianluca/SHARP_BL/fits_daily/` (19 GB). Altre mappe: `fits/`
  (P1 + record di controllo, ~2 per HARP a ore diverse), `fits_p3/`. **Nessuna mappa oraria o a 12 min.**
- Metadati orari SHARP 2010-05…2026-09 (`data/sharp/metadata/`): USFLUX, AREA_ACR, NPIX, LAT/LON, posizione delle polarità.
- Definizione già adottata di Bmax (`reviews/BMAX_JHA_SCALE_20261207/campo_jha.py`): Br con non finiti = 0, gaussiana FWHM 3 px
  sul campo con segno, poi |·|, massimo sulla maschera P1 (bitmap ≥ 33, |Br| ≤ 10 kG), × 1,4 (scala MDI di Jha).
- Efficienza: e = d cos λ sin γ H (Mm) = sign(λ)·s_bl/Φ (`docs/PROTOCOL_EQ8_HMI_R1_C2.md:105-107`, `python/sharpbl/measure.py`).
- Precedenti: test Bmax statico (una mappa per regione, 7/12): quenching non rilevato, segno opposto (+3,5° ± 1,4° a 16°
  fra 2 e 3,5 kG). 3f: salto di fase δ = −0,03° [−2,05; +1,77] con LON e LON² rimossi; dopo il massimo di flusso le regioni
  sono in media 35° più a ovest. 3a-b: pendenza tilt–flusso dentro la regione cala verso il bordo (+7,2/+3,5/+2,0 a 0–20/
  20–40/40–50°). Eq. (8) N–S (S4): Nord non decidibile per potenza, Sud contrasto opposto; asimmetria non calibrata.

## Passi

**L0 — fattibilità, senza leggere l'efficienza** (né tilt, d, s_bl: solo campo, flusso, area, tempi, posizione).
1. Misurare su ogni mappa di `fits_daily` Bmax (definizione adottata) e il 99,9° percentile di |Br| sulla stessa maschera.
2. Rumore di misura di T alla cadenza disponibile: coppie di mappe della stessa regione vicine nel tempo (`fits/` P1 + controllo,
   `tmp_archive`), oppure il disaccordo fra Bmax e p99,9; se non basta, una piccola richiesta JSOC (dichiarata) di mappe a
   12 min/1 h per un sottoinsieme casuale, solo per il rumore.
3. Ṫ_i per differenze centrate sulle epoche giornaliere consecutive (e Φ̇, Ȧ dai metadati orari).
4. Conteggi per emisfero: regioni con ≥ 3 epoche consecutive; coppie nella stessa regione con |ΔT|/T ≤ soglia e
   |ΔṪ| > k·σ_Ṫ; quante coppie hanno Ṫ di segno opposto (crescita vs decadimento) a T simile.
5. Copertura dell'emersione: dai metadati orari, frazione della salita di USFLUX (fino al massimo) che cade dentro
   |LON| ≤ 50° e frazione campionata dalle epoche delle 12:00. Se l'emersione è osservata soprattutto fuori dal campione o
   tra due epoche, la cadenza giornaliera non misura Ṫ dove è grande → **decisione D-L1** (scaricare mappe a cadenza più fitta,
   p. es. 1–3 h, nelle finestre di emersione su disco; spazio libero /storage 2,7 TB).

**L1 — definizioni e modello** (nel protocollo): T_i primario = Bmax; robustezza = p99,9; Φ e area come controlli (campo
stabile con Φ̇ grande = allargamento). Modello per epoca, con effetto fisso di regione (identifica solo la variazione dentro la
regione), controlli LON, LON², B0, latitudine della regione: e_it = e_i·q(T_it, Ṫ_it) + ε_it, ε con varianza per epoca e
correlazione nella regione. Stime separate N e S e differenza N−S con intervallo (un solo modello).

**L2 — sensibilità (iniezione e recupero)**: regioni sintetiche agli stessi orari, vuoti, longitudini e B0 osservati; T e Ṫ
osservati con rumore riprodotto (errori nelle variabili: Ṫ per differenze amplifica il rumore; T e tilt dalle stesse mappe);
scenari: nullo, cali noti (10, 20, 30 %), effetto solo verso il bordo, effetto solo in emersione (asimmetrico). Esiti:
falsi positivi, potenza, calo minimo rilevabile (MDE80) per N, S e N−S, bias da attenuazione. Se MDE80 > soglia fissata
prima → si riporta «non decidibile per potenza» e non si apre l'osservato per il verdetto.

**L3 — protocollo congelato** (`docs/PROTOCOL_LOCAL_DYNAMIC_QUENCHING.md`, impronta SHA-256, semi registrati).

**L4 — osservato**: (a) calo % a parità di T (primario); (b) M0/M1/M2 locali con probabilità e τ_loc con intervallo,
etichette concordate; (c) simmetria crescita/decadimento: calo stimato separatamente per Ṫ > 0 e Ṫ < 0 e loro differenza;
(d) N, S, N−S; (e) scomposizione del calo in sin γ e d (e cos λ) — descrittiva.

## Punti critici (Claude)

C1. **Ṫ confuso con la fase di emersione.** Ṫ è grande soprattutto in emersione, quando d cresce e il tilt si assesta per
geometria, indipendentemente da qualsiasi quenching. Se si controlla la fase (tempo dal massimo di flusso) si assorbe in parte
l'effetto di Ṫ; se non la si controlla, il calo può essere geometria d'emersione. Proposta: (i) primario senza fase ma con la
prova di simmetria (c) come verifica necessaria: M2 prevede lo stesso calo per Ṫ<0 (decadimento); (ii) sensibilità con fase;
(iii) uno scenario L2 «solo geometria d'emersione, nessun quenching» che deve dare falsi positivi ≤ soglia.
C2. **Efficienza per epoca.** e = d cos λ sin γ H è per unità di flusso, quindi la crescita di Φ non entra direttamente; ma in
emersione la maschera e la soglia 100 G cambiano d e γ. Da dichiarare.
C3. **Cadenza giornaliera** (~7 punti per regione, emersione spesso tra due epoche o oltre il bordo): L0.5 decide se servono
mappe nuove; la decisione è di Gianluca (D-L1).
C4. **Segno del precedente statico** (+3,5° ad alto Bmax): il modello deve permettere un effetto di T di segno libero, altrimenti
il termine in Ṫ può assorbire un T mal specificato.
C5. **Soglie e cieco**: L0 usa solo quantità di campo/flusso/posizione; tilt, d, s_bl restano chiusi fino al congelamento di L3.
La parte già vista (pendenze tilt–flusso dentro la regione, 3f) va dichiarata: lo studio non è cieco rispetto a quei risultati.
