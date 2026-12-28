# Pilota di costo L2 § 2b: parte sintetica di `scripts/local_dq_l14.py` (28/12/2026)

Stato: bozza pre-congelamento. Nessun commit. Tutti i numeri di configurazione sono **PROVVISORI** e vanno rivisti da Codex.
Codice: `scripts/local_dq_l14.py` (1203 righe, SHA-256 `f775974b…3cec0`). Uscite del pilota: `/tmp/claude-1004/l2_pilot/`
(`design.pkl`, `ACCESS.json`, `PILOT_*.json`, `UNIT_COSTS.csv`, `PROJECTION.csv`, `PROJECTION_final.csv`, sottocartelle per replica).
Semi: **fascia di prova 962 099 000+** (`default_rng([962099000, codice_scenario, geometria, versione, HARPNUM])`). È libera nel
registro, ma serve solo al pilota. La fascia definitiva va registrata prima del congelamento.

## Esito in breve
- Il selftest passa 12 controlli su 12.
- Con l'implementazione attuale **il tetto di 48 h non è raggiungibile, nemmeno con il solo nullo geometrico nominale.** Il
  minimo comprende calibrazione e verifica del nullo nominale, la scala alternativa del rumore e le famiglie nello spazio del
  modello. Richiede circa 257 h di parete con B = 200 e circa 334 h con B = 2000, su griglia compatta e 12 processi. Il
  programma completo richiede circa 1170 h (compatta) e circa 1730 h (dimensione reale).
- Circa il 97 % del costo viene dai pixel (generazione e misura delle mappe). I fit costano poco.
- Il carico è limitato dalla banda di memoria. 4 processi danno lo stesso throughput di 12.

## Cecità
Ho usato un lettore a lista bianca di colonne, con registro e SHA-256 in `/tmp/claude-1004/l2_pilot/ACCESS.json`. Ho letto solo:
- da L0, le colonne dei predittori di `TDOT_BY_EPOCH.csv`, `T_BY_MAP.csv` (T, T′, LAT_FWT, σ_ln) e `PAIRS.csv` (proxy,
  scala, categoria, HARP, T_REC, ramo);
- dai metadati orari, HARPNUM, T_REC, CRLT_OBS, CRPIX1/2 e CDELT1/2 (CDELT = 0,03° verificato);
- da `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv`, la **sola** colonna `response_e_mm` (1938 valori, distribuzione
  aggregata, senza abbinamento alle HARP).

Il lettore rifiuta `EPOCHS.csv` e qualsiasi colonna di tilt/d_cm/s_bl/phi/npos/nneg/hale/valid_bl/FWTPOS/FWTNEG. Non ho letto
nessuna risposta osservata del campione L.

## Cosa è implementato (solo sintetico)
1. **Disegno da L0.** 2087 HARP (N/S con almeno un'epoca primaria), 15 318 mappe giornaliere, 9903 epoche primarie con le
   finestre L0. Riferimenti da L0: T_ref = 2505 G; supporto |Ṫ| = 38,6–423,8 G/giorno; v25 = 111,9 e v75 = 273,6 G/giorno
   (904 epoche); T25 = 1507 G e T75 = 3341 G. Ne seguono a (calo statico 20 %) = 0,120 e b(Δ = 20 %, a = 0) = 16,9.
2. **Generatore CEA** (pixel 0,03° = 0,364 Mm; WCS CRLN-CEA/CRLT-CEA obliqua come SHARP):
   - due nuclei gaussiani di segno opposto e due componenti diffuse più deboli (50–200 G);
   - bitmap ellittica con area pari all'NPIX della maschera L0 di quella mappa (predittore), centro spostato E/O per sequenza e
     jitter giornaliero, così il bordo si muove rispetto alle diffuse;
   - picco liscio normalizzato **esattamente** al T L0 di ogni epoca (fattore lineare). Solo 4 mappe su 15 318 deviano oltre
     10⁻³, per il tetto a 9 kG;
   - evoluzione con l'età di ramo (leggi costante/nominale/dimezzata/raddoppiata), flusso bilanciato e sbilanciato, geometria
     speculare, 10 % di sequenze a bordo tagliato, Hale/anti-Hale, entrambi gli emisferi e i cicli 24/25 con la regola P1c;
   - tilt entro HARP con AR(1) e DS 5/10/15°.
3. **Misura con le stesse routine dell'osservato.** T e T′ con `local_dq_l0.field_proxies`; d, sin γ, λ, Hale, ciclo e validità
   con `measure.measure_v84` originale. Ho solo sostituito `geometry.lonlat_maps` con lon/lat precalcolati dalla stessa WCS
   astropy. Il selftest mostra che i risultati coincidono con astropy su tutta la griglia (differenza 0).
   - e = sign(λ)·s_bl/Φ in Mm;
   - e_pix = −s·L_Hale·2R⊙·ΣB_r sinλ / Σ|B_r| sui pixel strong;
   - variante bilanciata.
   - Opzione griglia compatta o reale, con lo stesso reticolo; il campo correlato è ancorato al box compatto.
4. **Perturbazioni congiunte.** Guadagno per mappa (50 % della varianza), campo moltiplicativo correlato sulle concentrazioni
   (ℓ = 2 Mm) e bordo della bitmap con armoniche k = 2–4 e spostamento del centro. Bersaglio: σ_ln **per mappa** di L0
   (primaria o alternativa); opzione di raddoppio a |LON| ≥ 20°. Ricalcolo congiunto di T, Ṫ (finestre L0, rami fissi), e,
   e_pix e validità; filtri risposta L1 § 1; almeno 2 epoche per HARP–ramo.
5. **Fit L1.** Modello y = e_ir·q·G con e_ir profilato in forma chiusa (variable projection, LM con jacobiano di Kaufman) e
   positività di q⁻¹ e G sui dati e ai riferimenti (margine 0,01).
   - M1 e M2 con due partenze; statistica (SSE1 − SSE2)/SSE1, posta a 0 se b̂ ≤ 0; Δ ai riferimenti;
   - modelli a due b (N–S, rami);
   - bootstrap per HARP con pesi interi, equivalente a copie distinte, perché il livello profilato di copie identiche coincide;
   - iniezione μ_ir·G·[q_inj(T_pulito, Ṫ_pulito) − q_null(T_pulito)] con G = 1.
6. **Proiezione.** `--project` stima i costi per famiglia di scenari.

## Selftest (`--selftest`, 2 s): 12/12 OK
- `fast_boundary` (P1c con riga memorizzata) coincide con `load_boundary`.
- e ed e_pix hanno lo stesso segno dell'input H·d·cosλ·sinγ, con Hale e ciclo recuperati in N/S × cicli 24/25 ×
  Hale/anti-Hale × tilt ±.
- Fattore due: |e_pix/e − 1| < 10⁻⁴ (bipolo puntiforme bilanciato, d = 12 Mm); e contro la geometria di input entro 0,1 %.
- **Flusso sbilanciato (κ = 1,4):** e = 1,88 Mm, e_pix = 97 Mm, e_pix_bal = 1,88 Mm.
- Griglia compatta e reale coincidono (differenza relativa 0) per T, T′, e, e_pix, d, sinγ e validità, pulite e perturbate.
- `measure_v84` con lon/lat in cache coincide con `measure_v84` con WCS astropy su tutta la griglia.
- La perturbazione di una mappa si propaga esattamente alle finestre che la condividono e a nessun'altra.
- Recupero dei parametri (a = 0,15, τ = 2 g): â = 0,153, b̂ = 0,642, τ̂ = 2,04 g; i c recuperati; fit in 6 ms.
- e_ir profilati: correlazione 0,997 con i livelli veri.
- Due rami con livelli diversi e b = 0: 1/20 falsi b con livelli per HARP–ramo, contro 20/20 con un solo livello per HARP.
- L'iniezione di Δ = 20 % senza rumore restituisce Δ̂ = 20,00.

## Costi misurati
Pilota A: griglia compatta, scenario nominale con tilt DS 10°, 12 repliche complete (pulita + 1 perturbazione, fit,
bootstrap 20, iniezione, I/O, marcatore di ripresa) su 12 processi, OMP = 1. Macchina: i7-10700, **8 core fisici / 16
thread**, circa 13 GB liberi; nei primi minuti c'erano 4 processi di un altro utente.

| voce (secondi-core a concorrenza 12, per replica) | valore |
|---|---|
| passaggio pulito, 15 318 mappe (geometria + WCS + generazione + misura) | 1986 s (≈ 130 ms/mappa) |
| passaggio perturbato, 15 318 mappe | 2088 s (≈ 136 ms/mappa) |
| pixel per passaggio (compatta / reale) | 4,03 / 6,30 Gpx |
| derivate + selezione | 0,003 s |
| fit M1+M2 primario + N–S + rami | 0,14 s |
| bootstrap per ricampionamento: primario / N–S | 0,015 / 0,020 s |
| fit di un'iniezione | 0,06 s |
| I/O + ripresa | 0,11 s |
| parete di una replica di verifica (12 in parallelo) | 4080 s → **≈ 340 s di parete per replica** |

**Scalabilità** (40 HARP, compatta, throughput in passaggi-mappa/s):

| processi | throughput |
|---|---|
| 1 | 83 |
| 4 | 204 |
| 8 | 183 |
| 12 | 173 |

Il costo per pixel per processo sale da 66 a 369 ns tra 1 e 12 processi, perché il carico è limitato dalla banda di memoria. A
pari throughput conviene usare **4–6 processi**, lasciando libera la macchina. Sullo stesso sottoinsieme la griglia reale costa
**1,48×** la compatta. Con 12 processi il sottoinsieme ha dato 173 passaggi/s; il campione intero solo 89, perché contiene più
mappe grandi. Le mappe sono piccole per la cache: un processo richiede circa 200 MB.

Ho estrapolato il bootstrap a 2000 ricampionamenti solo dove L2 richiede intervalli: Δ, N–S e rami nelle repliche di
calibrazione e di verifica, le iniezioni con intervallo e la regione congiunta (a, b) per τ_loc.

## Proiezione (ore di parete, 12 processi)

| famiglia | compatta B=200 | compatta B=2000 | reale B=200 | reale B=2000 |
|---|---|---|---|---|
| nullo geometrico, calibrazione 200 geom × 5 pert., **per scenario** | 57,8 | 60,1 | 85,4 | 87,7 |
| nullo geometrico, verifica 1000 geom nuove, **per scenario** | 94,6 | 96,9 | 139,9 | 142,1 |
| tutti i 7 nulli geometrici (nominale, costante, metà, doppio, DS 5, DS 15, LON×2) | 1066,6 | 1098,7 | 1576,9 | 1608,9 |
| scala alternativa del rumore, geometria nominale (pulite riusate) | 97,2 | 101,8 | 143,6 | 148,2 |
| nulli statistici (8 scenari, cal. + ver., spazio del modello) | 4,1 | 40,8 | 4,1 | 40,8 |
| iniezioni (6 con intervallo + 2 solo favore, riuso della verifica) | 1,5 | 15,3 | 1,5 | 15,3 |
| griglia τ_loc (7 τ × 2 scale × a>0/a=0 = 28 punti × 1000) | 2,0 | 19,5 | 2,0 | 19,5 |
| **TOTALE** | **1171** | **1276** | **1728** | **1833** |
| minimo (nominale cal. + ver., scala alt., nulli stat., iniezioni, τ) | 257 | 334 | ≈ 375 | ≈ 450 |

Rispetto al tetto di 48 h (pilota incluso), anche il minimo lo supera di circa 5–7 volte. L2 chiede di mantenere le repliche e
ridurre gli scenari, ma questo non basta: già un solo nullo geometrico, con calibrazione e verifica, richiede circa 153 h.

**Ordine proposto per eliminare gli scenari** (dal primo da togliere), da fissare prima della campagna:

1. LON×2 (sensibilità);
2. DS 5° (meno avverso);
3. tempi raddoppiati;
4. geometria costante;
5. DS 15°;
6. tempi dimezzati.

Restano sempre il nominale DS 10° e la scala alternativa solo per il nominale. I nulli statistici, le iniezioni e la griglia τ
costano poco e restano tutti.

Attenzione: la soglia primaria è il massimo dei P95 dei nulli mantenuti. Togliere i nulli più avversi, cioè quelli a
evoluzione rapida o con DS alta, la rende anticonservativa. Per questo li ho messi in fondo alla lista.

**Leve per rientrare** (decisioni di Codex e Gianluca):
- **Box stretto attorno al bipolo.** Calcolare campo e misura solo dove |B_r| non è trascurabile e contare analiticamente i
  pixel della maschera, poi verificarne l'uguaglianza esatta con il confronto compatta/reale già nel selftest. Stima 2–4×.
- **Array float32.** Dimezzano il traffico di memoria. Stima 1,3–2×.
- **Meno calcoli duplicati.** Evitare `base_mask` ripetute e il doppio |B_r| dentro `measure_v84`.
- **Altre opzioni.** Alzare il tetto, oppure ridurre le geometrie di verifica, che però contrasta con la regola 62/1000 e con
  Wilson.

## Esiti diagnostici del pilota (12 repliche del nullo nominale)
Sono dati descrittivi, non decisionali.
- **Validità.** Mappe valide pulite 99,9 %; epoche selezionate circa 9764 su 9903.
- **Rumore.** SD(δ ln T) = 0,028–0,034 contro un σ_ln medio per mappa di 0,024: sd(z) = 1,14–1,41, con sd(z) robusta (MAD)
  di 0,89. Le code vengono da salti del massimo e del bordo (0,55 % con |z| > 4).
  - Sulla scala alternativa la parte di bordo, a ampiezza fissa, pesa di più: sd(z) circa 1,26 a k_ε = 1.
  - **Le ampiezze vanno ritarate, o va scelta una regola sulle code.**
- **Nullo geometrico, contrasto primario.** Statistica > 0 in 1 replica su 12 (0,0002); b̂ tra −0,49 e 0,27; Δ̂ tra −0,8 e
  +0,4 punti; N–S entro ±1,7 punti.
- **Contrasto fra rami nel nullo:** Δ_crescita arriva a **+11,2, +7,8, +6,5 punti** senza alcun quenching. La sola evoluzione
  geometrica in crescita produce asimmetrie apparenti vicine al margine ±10. È rilevante per la simmetria (L1 § 5.1).
- **Iniezione Δ = 20 %:** Δ̂ = 8,4–11,7. **L'attenuazione è circa della metà.** Il livello assegnato μ (estratto da R1) non
  coincide con il livello geometrico realizzato: corr 0,79, pendenza 0,70, sinγ tagliato a 0,95 nell'11 % delle sequenze. Si
  aggiunge l'errore nei predittori Ṫ.
- **e_pix semplice:** corr 0,31 con e, DS(e_pix − e) = 60 Mm. È dominato dallo sbilanciamento di flusso (termine di monopolo ×
  2R⊙ sinλ): anche la sola soglia di 100 G sbilancia polarità di larghezza diversa. La variante bilanciata coincide con e
  (DS 0,03 Mm).
- **Livelli.** Distribuzione di e pulito: P5/P50/P95 = −28,8/2,6/40,7 Mm, contro −28,1/6,5/43,2 per R1. La pendenza di γ_∞
  rispetto a |λ| è circa 0 (media 7,8°, contro una Joy media di 9,2°).

## Scelte numeriche PROVVISORIE (per Codex)

**Evoluzione.** L'età di ramo è τ = t − t_max(USFLUX, L0); l'emersione parte a t_max − t_em.
- Nominale: t_em = 2 g; d da 20 a 45 Mm lineare durante l'emersione, poi +1,5 Mm/g, tetto 80 Mm.
- Tilt da 0 a γ_∞ lineare su t_em, costante dopo.
- σ dei nuclei: 2→3,5 Mm, poi +0,25 Mm/g (tetto 6); σ delle diffuse: 6→10 Mm, poi +1 Mm/g (tetto 20).
- Tempi dimezzati: t_em = 1 g e velocità ×2; raddoppiati: t_em = 4 g e velocità ×0,5.
- Costante: valori a τ = 0.
- Dimensione: tutto scalato con f = clip(√(NPIX mediano/80 000), 0,5, 1,6).

**Livelli.**
- μ ricampionato dalle 1938 R1; sinγ_∞ = μ/(H·d(t_max)·cosλ), con |sinγ_∞| ≤ 0,95.
- Anti-Hale 8 % (valore di letteratura, non dal campione).
- Joy = 32,1°·sin|λ| usata solo come controllo.

**Nuclei.** σ_F = 1,3 σ_L; 50 % delle sequenze sbilanciate con κ ~ U(0,6; 1,4).

**Diffuse.** B ~ U(50, 200) G; σ_DF = 1,2 σ_DL; offset 0,35 d lungo l'asse e 0,15 d perpendicolare; specchio con p = 0,5.

**Bitmap.** Ellisse E–O con rapporto 1,6; offset E/O ~ U(−0,25; 0,25)·a; 10 % a bordo tagliato con offset ±0,6 a; jitter
giornaliero 0,05.

**Tilt entro HARP.** AR(1) con τ_c = 2 g, DS 5/10/15°; jitter della separazione 5 % (AR(1)).

**Perturbazioni.**
- Guadagno: 50 % della varianza.
- Campo correlato: ℓ = 2 Mm (rumore bianco su griglia ×4, liscio, bilineare), k_ε = 0,75 (tarato su 150 HARP; esito instabile
  per le code).
- Bordo: armoniche 2–4 con DS 0,03 (clip 2σ); spostamento del centro 0,02.
- LON×2 sopra 20°.

**Griglia.** Pad 8 px, oltre il raggio del filtro di 5 px. Dimensione reale = 2·round(CRPIX) − 1, allargata se serve: 0 casi
sul campione di prova.

**Fit.** Margine di positività 0,01; LM fino a 200 iterazioni con tolleranza 10⁻¹²; partenze di M2: b = 0 e b = max(â_M1;
0,05).

**Bootstrap.** Il numero di ricampionamenti nelle repliche L2 non è fissato da L2 (2000 vale solo per L4): ho proiettato 200 e
2000.

## Ambiguità risolte da me (da confermare)
1. **Origine dell'età.** Ho usato t_max − t_em e non la prima T_REC della HARP. L'age_d di L0 include le regioni entrate dal
   bordo.
2. **Joy contro R1.** Il tilt finale deriva dal μ di R1, quindi la legge di Joy in latitudine non è imposta (pendenza circa 0).
   La consegna chiede di tendere a una Joy dipendente dalla latitudine: serve una scelta, per esempio un abbinamento per rango
   fra μ di R1 e Joy(λ) più una dispersione.
3. **«Geometria speculare».** L'ho interpretata come riflessione delle componenti ausiliarie (diffuse) rispetto all'asse del
   bipolo, con i nuclei invariati.
4. **μ_ir nell'iniezione.** Ho usato il livello assegnato, come dice alla lettera L2. Ne viene un'attenuazione di Δ circa della
   metà. Va valutata l'alternativa del livello realizzato, cioè la media di e pulita per HARP–ramo.
5. **G nell'iniezione.** Ho posto G = 1, perché la verità sintetica non ha dipendenza da LON o B0.
6. **T_ref.** Ho incluso le coppie di HARP equatoriali (143 su 3744), perché L1 dice «coppie primarie di intensità di L0» senza
   escluderle.
   - P25/P75 di T per a(20 %): epoche primarie N/S.
   - Supporto di |Ṫ|: un solo pool di emisferi per il primario. Il controllo di appoggio di L2 § 1 (≥ 10 HARP per fascia di LON)
     **non è ancora implementato**.
7. **Bersaglio del rumore.** σ_ln per mappa (cella o globale di L0), non solo i valori globali 2,545 % e 1,80 %.
8. **Dimensione reale dal CRPIX.** Il CRPIX non era nella lista di L0, ma è una chiave WCS senza informazione di risposta.
9. **e_pix senza bilanciamento.** Come confronto è quasi inutilizzabile, sia sui sintetici sia, verosimilmente, sull'osservato.
   Propongo che sia la variante bilanciata il confronto dai pixel.
10. **Pilota di calibrazione.** Non ho eseguito il pilota con 5 perturbazioni per geometria: costi additivi, pulito ≈
    perturbato. Ho misurato la griglia reale sul sottoinsieme di 40 HARP (rapporto 1,48), non con 12 repliche complete, per
    restare nel budget. Calcolo usato: circa 80 min di parete, quasi tutti per il pilota A (69 min).
