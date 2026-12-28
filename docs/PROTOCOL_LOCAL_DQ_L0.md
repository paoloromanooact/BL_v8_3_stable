# Protocollo L0 — fattibilità del confronto di quenching dinamico locale (rev. 3, CONGELATO il 28/12/2026)

Stato: **congelato** il 28/12/2026 dopo l'ACCETTO di Codex al giro 5 (`reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_R5.txt`); ricevuta `docs/PROTOCOL_LOCAL_DQ_L0_FREEZE.json`. Programma: `reviews/QUENCHING_LOCALE_20261228/PIANO_L_BOZZA_R1.md` e `…_R2.md`, con le modifiche
di Codex ai giri 1 e 2 (`reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_R1.txt`, `RISPOSTA_R2.txt`, risposta TUI), al giro 3 (`RISPOSTA_R3.txt`, MODIFICO per §§ 1, 3, 5, 7, 9, 11, trascritto qui) e al giro 4 (`RISPOSTA_R4.txt`: ACCETTO, salvo
il testo sostitutivo del § 9 per R, trascritto alla lettera).
Il programma L ha priorità su P11 (decisione di Gianluca, 28/12) ed è separato da P11 e dall'eq. (8) emisferica.

## 0. Domanda e scopo di L0

Domanda del programma L: nella stessa regione HMI, a parità di campo locale T, una variazione più rapida del campo si associa a
un contributo BL istantaneo **per unità di flusso** più debole? È una verifica locale delle forme (1)–(2) e della previsione 3 del
§ 11 della nota; τ_loc è una scala efficace regionale, distinta dal τ emisferico dell'eq. (8).

L0 **non stima nessun effetto**. Produce soltanto: il rumore di T, le derivate Ṫ, la tabella di fattibilità Nord/Sud (coppie e
HARP distinte) e la copertura dell'emersione alla cadenza giornaliera; decide se aprire l'esame di D-L1 (§ 9). Non è cieco
rispetto ai risultati già visti sul tilt dentro la regione (3a–3g, test Bmax statico del 7/12): lo dichiariamo.

## 1. Ingressi ammessi e lettura vietata

1. `reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv` (selezione giornaliera, ereditata dalla selezione BQ: QUALITY 0
   o 0x80, USFLUX > 0, |LON_FWT| ≤ 50°, una epoca alle 12:00 TAI) incrociata per `(HARPNUM, T_REC)` con il manifesto archiviato
   `reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/FILES_MANIFEST.csv` (17 976 righe, impronte SHA-256 di Br e bitmap,
   verificate alla lettura) per le mappe di `/storage/shared/gianluca/SHARP_BL/fits_daily/`; mappe mancanti o con impronta
   diversa registrate ed escluse.
2. Per il rumore: mappe Br + bitmap di `/storage/shared/gianluca/SHARP_BL/fits/` della stessa HARP a 1–5 h da un'epoca giornaliera
   (conteggio sui nomi dei file, prima dei filtri, concorde fra Claude e Codex: 238/281/269/300/399 coppie a 1/2/3/4/5 h, in
   235/272/263/288/384 HARP; a 1 h solo 19/238 con l'epoca giornaliera a 30–50°, 12 a 40–50°). A **entrambi** gli estremi di
   ogni coppia si applicano QUALITY ∈ {0, 0x80}, USFLUX > 0 e |LON_FWT| ≤ 50° (dai metadati orari).
3. Metadati orari SHARP `data/sharp/metadata/sharp_meta_*.csv`, solo le colonne HARPNUM, T_REC, QUALITY, LAT_FWT, LON_FWT, USFLUX,
   AREA_ACR, NPIX.
4. **Vietato** leggere: `EPOCHS.csv` e qualsiasi colonna di tilt, sintilt, d_cm, s_bl, phi_mx, npos, nneg, hale_sign, lat_mean_deg,
   valid_bl; nessuna misura di polarità sulle mappe. Il lettore usa una lista di colonne ammesse e registra in `ACCESS.json` ogni
   file e colonna letti, con l'impronta SHA-256 dei file tabellari. I segmenti Br e bitmap si leggono **direttamente** dai FITS
   (ultima HDU), senza `geometry.read_sharp`, che caricherebbe anche `keys.json`.

## 2. Misure per mappa

- Maschera: costruita sul Br originale finito, `measure.base_mask(br, bitmap, bmap_min=33, max_abs_br=MAX_ABS_BR_G)` (come
  `reviews/BMAX_JHA_SCALE_20261207/campo_jha.py`).
- Campo liscio: non finiti posti a zero solo per la convoluzione; gaussiana con FWHM 3 px sul campo con segno; valore assoluto.
- **T** (primario) = 1,4 × massimo del campo liscio sulla maschera (definizione adottata, scala MDI di Jha).
- **T′** (robustezza) = 1,4 × 99,9° percentile del campo liscio sulla maschera.
- NPIX della maschera registrato. Filtri solo tecnici: maschera non vuota, T e T′ finiti e **strettamente positivi**.

## 3. Rumore (semivariogramma)

Per ciascun proxy (T, T′), sulle coppie di § 1.2: γ(h) = ½ · media[(Δ ln T)²] alle distanze h = 1…5 h. Deviazione standard di
misura in log σ_ln = √γ(0⁺), con γ(0⁺) intercetta della retta dei minimi quadrati di γ(h) su h = 1…5 h (pesi = numero di coppie).
Incertezza dell'intercetta: bootstrap a blocchi per HARP (1000 repliche, seme registrato): si ricampionano le HARP con tutte le
loro coppie e si rifà la retta a ogni replica.
**Regola per intercetta instabile** (congelata): se l'intercetta è ≤ 0, o il suo errore standard bootstrap supera il 50 % del suo
valore, si usa σ_ln = √γ(1 h) (limite superiore solo sotto errori temporalmente indipendenti ed evoluzione additiva
indipendente, da dichiarare) e si riportano i conteggi anche con √(γ(1 h)/2). Se manca anche γ(1 h) globale, i conteggi che
dipendono dal rumore sono dichiarati indisponibili.
**Strati**: terzili di NPIX della maschera calcolati sulle mappe giornaliere valide, incrociati con |LON| in [0, 20), [20, 40),
[40, 50]°. Una stima di cella richiede entrambi gli estremi delle coppie nella cella e ≥ 30 coppie a **ciascuno** dei cinque
ritardi; altrimenti alla mappa si assegna la scala globale e lo si segnala. Le mappe P1 sono vicine al meridiano centrale: il
rumore a 30–50° è poco campionato (19/238 coppie a 1 h); L2 dovrà trattarlo con un intervallo.
Propagazione: nel primario errori indipendenti fra mappe distinte, Σ_T = diag[(T_i σ_ln,i)²] (errore in campo); per le derivate
Σ_Ṫ = D Σ_T Dᵀ con D operatore di differenza, che conserva la covarianza fra derivate che condividono mappe. Bmax contro p99,9 misura la sensibilità alla definizione, non il rumore.

## 4. Derivata

Per un'epoca t con epoche t−1 e t+1 della stessa HARP, entrambi gli intervalli adiacenti di 24 ± 1 h:
Ṫ_t = (T_{t+1} − T_{t−1}) / Δt, con Δt = tempo effettivo fra le due mappe estreme (pendenza media su ~48 h).
Tre epoche consecutive danno una sola derivata. Le differenze unilaterali sono solo una sensibilità.

## 5. Ramo (fase di USFLUX)

t_max = **primo** massimo orario valido di USFLUX a |LON_FWT| ≤ 60°, QUALITY 0 o 0x80, USFLUX > 0 (`flux_max_time` di
`scripts/tilt_within_harp.py:90`). Il ramo descrive la fase di USFLUX, non il segno di Ṫ.
- crescita se t₊ < t_max, decadimento se t₋ > t_max (t₋, t₊ = estremi della finestra della derivata);
- ogni finestra che tocca o attraversa t_max si conta a parte; anche le HARP con t_max alla prima o all'ultima ora valida si
  riportano a parte, fuori dai conteggi primari. In caso di parità vale il primo massimo.
Registrati per ogni epoca: età (t − prima T_REC della HARP nei metadati), LON, NPIX.

## 6. Emisfero

Un solo emisfero per HARP: segno della mediana di LAT_FWT delle epoche selezionate, classificazione fatta prima dei filtri sulle
mappe. Equatoriali a parte se |mediana| < 5° o se sono presenti latitudini sia positive sia negative.

## 7. Coppie (stessa HARP, epoche con Ṫ definita; ogni coppia non ordinata contata una volta, epoche ordinate per tempo)

Contrasto: c = |Ṫ_a| − |Ṫ_b|. In ogni replica congiunta (Σ_Ṫ di § 3, 2000 repliche gaussiane, seme registrato) si calcola
c* = |Ṫ_a*| − |Ṫ_b*| e σ_c = SD(c*); le soglie si applicano a |c_osservato| (il modulo esterno non entra nella SD).
- **Intensità**: stesso ramo; |ln T_a − ln T_b| ≤ 0,10; |c| > 2 σ_c.
- **Simmetria (+v/−v)**: rami opposti; segni di Ṫ effettivamente opposti (entrambi |Ṫ| > 2 σ_Ṫ); |ln T_a − ln T_b| ≤ 0,10;
  |c| ≤ 1 σ_c (criterio di compatibilità per il conteggio; l'equivalenza si valuta in L2/L4 con il margine ±10 punti).
- **Miste**: rami opposti, |ln T_a − ln T_b| ≤ 0,10, |c| > 2 σ_c: contate a parte, non informano né l'intensità né la simmetria
  senza modello.
Per le coppie fra rami si registra una sola riga orientata crescita → decadimento.
Per ogni coppia: LON delle due epoche, |ΔLON|, intervallo temporale, quale epoca ha |Ṫ| maggiore, età delle due epoche.

## 8. Tabella di fattibilità (prodotto primario di L0)

Per emisfero (N, S, equatoriali a parte) e per proxy (T, T′):
HARP con mappe ripetute; HARP con ≥ 3 epoche consecutive; HARP con almeno una |Ṫ| > 2 σ_Ṫ; coppie di intensità e HARP distinte
per ramo (crescita, decadimento); coppie +v/−v e HARP distinte; coppie miste e HARP distinte; finestre a cavallo; massimo e
distribuzione del numero di coppie per HARP; distribuzioni di |ΔLON| ed età nelle coppie. Conteggi cumulativi di coppie e HARP
distinte a |ΔLON| ≤ 15°, ≤ 30° e sull'intero campione, per emisfero e ramo (diagnostica). Sensibilità: tutti i conteggi con la
regola alternativa del rumore di § 3 quando scatta.

## 9. Copertura e criterio per D-L1

Per ciascuna HARP, ramo e variabile (USFLUX, AREA_ACR), selezionare le finestre orarie complete di 48 h interamente nello stesso
ramo e a |LON| ≤ 50°. Al denominatore di R usare la massima pendenza direzionale su queste finestre, al numeratore la massima sul
loro sottoinsieme con entrambi gli estremi alle 12 TAI; in decadimento si inverte il segno; denominatore non positivo o finestre mancanti → R indisponibile. Mediana sui
valori disponibili, un voto per HARP, con il numero di HARP escluse.
Frazione di copertura, per USFLUX e AREA_ACR separatamente: somma degli incrementi orari positivi nella direzione del ramo; il
denominatore include gli intervalli orari consecutivi validi entro 60°, il numeratore quelli con entrambi gli estremi entro 50°;
denominatore zero → indisponibile. La conclusione è limitata al tratto osservato (una salita fuori disco resta inosservabile a
qualsiasi cadenza).
**Esame di D-L1** se: mediana di R di USFLUX < 0,5 in almeno un ramo, **oppure** < 100 HARP distinte con coppie di intensità sul
T primario in almeno una cella emisfero × ramo (soglia operativa; la potenza si misura in L2). Si propone a Gianluca
l'acquisizione di mappe più fitte solo se si individuano finestre **su disco** in cui la cadenza più fitta può recuperare il
contrasto mancante, in entrambi i rami. La decisione è di Gianluca.

## 10. Prodotti, semi, esecuzione

`results/LOCAL_DQ_L0/`: `T_BY_MAP.csv`, `NOISE_SEMIVARIOGRAM.csv`, `TDOT_BY_EPOCH.csv`, `PAIRS.csv`, `FEASIBILITY_TABLE.csv`,
`COVERAGE.csv`, `ACCESS.json`, `RESULT.json` (impronte del protocollo congelato e del codice). Semi: zona da registrare in un
addendum al registro dei semi prima del congelamento. Codice: `scripts/local_dq_l0.py` con `--selftest` (casi sintetici:
derivata, rami, coppie +v/−v/2v, due derivate di uguale modulo, una coppia che condivide una mappa, semivariogramma con rumore
noto) rivisto da Codex prima dell'esecuzione. Congelamento: copia
`docs/PROTOCOL_LOCAL_DQ_L0.md` con impronta SHA-256 dopo l'ACCETTO di Codex.

## 11. Passi successivi (fuori da L0)

L1 definizioni e modello (e·q, controlli LON, LON², B0, incertezza raggruppata per HARP, N−S in un solo modello, stessa legge a
pendenza libera con b = 0 e b stimato, denominatore positivo sul supporto; τ_loc = √(b/a) solo se a > 0 distinguibile da zero e
rapporto identificato). L2 sensibilità (nullo con geometria in evoluzione attraverso la soglia di 100 G, perturbazioni delle
stesse sequenze di mappe, cali noti; ≤ 62 falsi favori osservati su 1000 repliche di verifica indipendenti in ogni nullo,
inclusa la sola geometria; **limite inferiore** dell'intervallo bilaterale di Wilson al 95 % ≥ 80 % al calo del 20 %; N−S
20 punti in entrambe le direzioni e falso contrasto a parità di calo; simmetria sul supporto comune: intervallo interamente
interno a ±10 punti → equivalenza, interamente oltre uno dei limiti → asimmetria, altrimenti o senza supporto → non decidibile;
false equivalenze verificate alle frontiere ±10). L3 protocollo congelato. L4
osservato (calo 100(1 − q_alto/q_basso) a riferimento comune con contrasto firmato in Mm; simmetria: equivalenza / asimmetria /
non decidibile; scomposizione sin γ, d, cos λ descrittiva; confronto con il dipolo assiale dai pixel).
