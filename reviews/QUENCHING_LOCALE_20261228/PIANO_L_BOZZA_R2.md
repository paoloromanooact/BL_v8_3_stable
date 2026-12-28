# Programma L — bozza rev. 2 (Claude, 28/12/2026): modifiche alla rev. 1 e regole di L0 da congelare

Fonti: `PIANO_L_BOZZA_R1.md`; Codex giro 1 via `codex exec` (`codex/RISPOSTA_R1.txt`, MODIFICO) e via TUI incollata da
Gianluca (`codex/RISPOSTA_CODEX_TUI_R1_via_Gianluca.txt`). Tutto ciò che non è cambiato qui resta come nella rev. 1.

## A. Modifiche accolte (testi di Codex, trascritti o sintetizzati)

A1. Domanda formulata come **associazione**: «a parità di T, una variazione più rapida del campo si associa a un contributo BL
istantaneo più debole?». Verifica locale delle forme (1)–(2) e della previsione 3 del § 11; τ_loc scala efficace regionale.
A2. **Soglie e regole di conteggio di L0 congelate prima di L0** (sezione B). L0 parte da `DAILY_SELECTION.csv` e dal manifesto
delle mappe `fits_daily`, **non** dal campione W (il suo filtro legge `sintilt`). Dichiarata la selezione BQ ereditata.
A3. Risposta primaria e = d cos λ sin γ H (Mm) per epoca, confronto con il dipolo assiale calcolato dai pixel (unità,
normalizzazione e segno fissati); calo % come attenuazione di q sulla risposta media prevista a condizioni di riferimento, con
accanto il contrasto firmato in Mm. Mai rapporti di efficienze di singole epoche.
A4. Errori nelle variabili: **segno della distorsione aperto** (la maschera può spostare insieme Bmax e i centri delle
polarità). L2 parte dal sintetico **nullo con geometria in evoluzione** (separazione, tilt e maschera che attraversano la
soglia di 100 G; T ed e misurati sulle stesse mappe), poi perturbazioni delle stesse sequenze di mappe con ricalcolo congiunto
di Bmax, Ḃ, tilt, d, e; poi cali noti.
A5. Simmetria: calo alto–basso stimato separatamente in crescita e decadimento sul **supporto comune** di T, |Ṫ| e longitudine;
richiesta: intervallo della differenza fra i due cali entro un **margine di equivalenza prefissato**; altrimenti «non
decidibile». Una simmetria verificata resta compatibile con geometria comune ai due rami (da scrivere nel testo).
A6. Modello: e_i·q, controlli comuni LON, LON², B0, incertezza raggruppata per HARP, contrasto N−S nello stesso modello.
Accanto a M1/M2 fisici: q⁻¹ = 1 + aT² + bṪ² a pendenza libera (a di segno libero, C4). τ_loc = √(b/a) riportato solo se a > 0
è distinguibile da zero e il rapporto è identificato.
A7. Cadenza: giornaliera per L0; la differenza centrata è una pendenza media su 48 h; tre epoche consecutive = una derivata.
Una salita fuori disco resta inosservabile a qualsiasi cadenza. La sufficienza finale spetta a L2.
A8. Rumore: 238 coppie a 1 h in 235 HARP fra `fits_daily` e `fits` (verificate da Codex sui nomi dei file); semivariogramma a
1, 2, 3 h per longitudine e dimensione della maschera; covarianza della derivata DΣ_T Dᵀ conservando le mappe condivise; se
l'intercetta è instabile, intervallo di rumore propagato in L2. Bmax vs p99,9 = sensibilità alla definizione, non rumore.

## B. Regole di L0 (bozza da congelare; numeri = proposte di Claude, da discutere)

B1. **Ingressi ammessi**: `DAILY_SELECTION.csv`, mappe Br + bitmap di `fits_daily` e, per il rumore, le coppie a 1–3 h con
`fits/`; metadati orari (HARPNUM, T_REC, QUALITY, LON_FWT, LAT_FWT, USFLUX, AREA_ACR, NPIX). **Vietato leggere** tilt,
sintilt, d_cm, s_bl, phi_mx, npos/nneg, hale e qualsiasi colonna di EPOCHS.csv (lettore a lista di colonne ammesse, accessi
registrati in ACCESS.json).
B2. **Misure per mappa**: T = Bmax (definizione adottata: non finiti = 0, gaussiana FWHM 3 px sul campo con segno, |·|,
massimo sulla maschera bitmap ≥ 33 e |Br| ≤ 10 kG, × 1,4); T' = 99,9° percentile di |Br| liscio sulla stessa maschera;
NPIX della maschera. Filtri solo tecnici: QUALITY ∈ {0, 0x80}, |LON_FWT| ≤ 50°, maschera non vuota, T finito.
B3. **Derivata**: Ṫ_t = (T_{t+1} − T_{t−1}) / Δt con epoche a 24 h ± 1 h (pendenza su 48 h). Unilaterali solo come
sensibilità. σ_Ṫ e covarianze da DΣ_T Dᵀ con Σ_T dal semivariogramma (B6).
B4. **Ramo**: crescita se t < t_max, decadimento se t > t_max, con t_max = massimo orario di USFLUX già definito
(`flux_max_time`, |LON| ≤ 60°, QUALITY ok). Registrati anche età (t − prima T_REC della HARP), LON, NPIX.
B5. **Coppie** (stessa HARP, epoche con Ṫ definita):
- *intensità*: stesso ramo, |ln T_a − ln T_b| ≤ 0,10, ||Ṫ_a| − |Ṫ_b|| > 2 σ_c (σ_c del contrasto con le covarianze);
- *simmetria*: rami opposti, |ln T_a − ln T_b| ≤ 0,10, ||Ṫ_a| − |Ṫ_b|| ≤ 1 σ_c, entrambi |Ṫ| > 2 σ_Ṫ (+v contro −v);
- *miste* (rami opposti e |Ṫ| diversi): contate a parte; non informano né l'intensità né la simmetria senza modello.
B6. **Rumore**: semivariogramma di ln T sulle coppie a 1, 2, 3 h; σ_T = intercetta estrapolata a lag 0 (o, se instabile,
limite superiore = valore a 1 h / √2), per terzili di |LON| e di NPIX.
B7. **Tabella di fattibilità** per emisfero (N, S) e per definizione (T, T'): HARP con mappe ripetute; HARP con ≥ 3 epoche
consecutive; HARP con almeno una |Ṫ| > 2 σ_Ṫ; coppie di intensità e HARP distinte (crescita, decadimento); coppie di simmetria e
HARP distinte; coppie miste; distribuzione di ΔLON e di età nelle coppie; massimo numero di coppie per HARP.
B8. **Copertura (L0.5)**: per HARP, frazione della salita oraria di USFLUX e AREA_ACR fino a t_max che cade a |LON| ≤ 50°;
rapporto fra la pendenza su 48 h ricavata dal sottocampionamento alle 12 TAI e la massima pendenza oraria su 48 h nella stessa
finestra su disco; stesso per il declino.
B9. **Criterio per proporre D-L1 a Gianluca** (non decide L0): almeno una delle due: (i) mediana del rapporto B8 < 0,5 in un
ramo (la giornaliera perde la variazione su disco); (ii) meno di 100 HARP distinte con coppie di intensità per emisfero e
ramo. La proposta riguarderebbe finestre di entrambi i rami.

## C. Risposte di Claude ai punti di Codex

C-a (esempio +v, −v, 2v richiesto da Codex). Sotto M2 q dipende da Ṫ²: (+v, −v) hanno la stessa intensità → nessuna
informazione su b, informano solo la simmetria (un'alternativa dipendente dalla fase li distingue). (+v, +2v) e (−v, −2v):
informano l'intensità dentro un ramo. (+v, −2v): mista, il contrasto confonde ramo e intensità; serve il modello con entrambi.
Quindi le regole B5 sono quelle giuste; ne segue che il test di simmetria di A5 (cali separati per ramo) usa coppie di
intensità dei due rami, e le coppie +v/−v sono un controllo aggiuntivo.
C-b Soglie di L2: propongo di allinearle alle regole del programma eq. (8) invece di introdurne di nuove: falsi favori con
limite superiore ≤ 62/1000 nello scenario di sola geometria (e in ogni nullo), potenza con limite inferiore di Wilson ≥ 80 % a un
calo del 20 %. N−S: differenza minima da recuperare = 20 punti percentuali di calo (p. es. 0 % contro 20 %); se L2 non la
recupera, «N−S non decidibile per potenza» senza aprire il verdetto.
C-c Margine di equivalenza per la simmetria (A5): propongo 10 punti percentuali di calo, da verificare in L2.
C-d Un rischio in più: ~7 epoche per HARP su ~8 giorni di passaggio → la differenza centrata su 48 h e il ramo dipendono
dalla stessa sequenza; le coppie di intensità stanno spesso a 1–3 giorni l'una dall'altra, quindi con ΔLON 13–40°: il
controllo LON, LON² entra proprio dove sta il contrasto. Lo segnalo come limite atteso, non come obiezione.
