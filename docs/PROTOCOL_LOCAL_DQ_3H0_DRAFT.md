# Protocollo 3H0 — fattibilità del quenching dinamico locale alla cadenza di 3 ore, solo predittori (bozza rev. 4, 2/1/2027)

Stato: **bozza, non congelata**. Rev. 1 di Claude; rev. 2 con le modifiche di Codex al giro 1
(`reviews/MAPPE_3H_20270102/codex/RISPOSTA_CODEX_B_R1.txt`: MODIFICO ai §§ 1–11, testi trascritti alla lettera tra « »);
rev. 3 con le modifiche di Codex al giro 2 (`RISPOSTA_CODEX_B_R2.txt`: MODIFICO ai §§ 4, 4.4, 7.2, 9–10, 11, trascritte); rev. 4
con la modifica al § 4.4 del giro 3 (`RISPOSTA_CODEX_B_R3.txt`).
Revisione mutua con Codex fino all'ACCETTO prima del congelamento. Richiesta di Gianluca del 2/1/2027: preparare il lavoro sulle
mappe a 3 ore mentre gira la campagna L2 (passo A = inventario, `reviews/MAPPE_3H_20270102/inventario_3h.py`, ACCETTO di Codex ai
giri A_R1–A_R3; passo B = questo protocollo). È il corrispettivo a 3 ore di L0 (`docs/PROTOCOL_LOCAL_DQ_L0.md`) e di L0-A1 e
**non stima nessun effetto**.
Stato dichiarato: post hoc e non cieco rispetto ai prodotti predittivi di L0 e L0-A1 (rumore, derivate, coppie, cadenza, scale
t_ev) e ai risultati già visti sul tilt dentro la regione (3a–3g, test Bmax statico del 7/12). Nessuna risposta (efficienza, tilt,
separazione, polarità) del campione L è stata letta, giornaliera o a 3 ore.
Punto della nota: eq. (1)–(2), le due forme dell'eq. (8) in ambito locale, previsione 3 del § 11; τ_loc è la scala regionale,
distinta dal τ emisferico. Separato da L1–L4 (che usano solo le giornaliere) e da P11.

## 0. Domanda e scopo di 3H0
Le giornaliere vedono τ_loc ≳ 2–3 giorni (ESITO_L0 § 6: t_ev mediano ≈ 12 giorni, |Ṫ|/T mediano 8 %/giorno) e non campionano le
prime ore di emersione; L0-A1 misura solo la perdita dovuta alla fase di campionamento, non l'attenuazione delle variazioni più
brevi di 48 ore. 3H0 misura, sui soli predittori: (i) se l'oscillazione orbitale di SDO si può togliere da T a livello
infra-giornaliero; (ii) il rumore di T a 3 ore su tutto il disco utile; (iii) le derivate Ṫ alle scale 6, 12, 24, 48 h, gli incrementi
tipici e i picchi che la cadenza giornaliera perde; (iv) la copertura della crescita; (v) la tabella di fattibilità a 3 ore; (vi) il
τ_loc a cui il termine (τ_loc Ṫ/T)² diventerebbe apprezzabile. Decide se proporre a Gianluca un programma a 3 ore sulla risposta
(§ 10), dopo l'esito accettato di L2.

## 1. Ingressi ammessi e lettura vietata
1. Record a 3 ore con `src == 3h` e `status == ok` dell'inventario definitivo
   `reviews/MAPPE_3H_20270102/INVENTARIO/INVENTARIO_3H_RECORDS.csv` (passo A; corsa completa del 2/1/2027, impronta SHA-256 del file
   registrata) per `data/sharp/fits_3h/`; mappe giornaliere delle 12 TAI con `src == daily` e `status == ok` (Br, bitmap e keys.json
   coincidenti con `RUN_20261204/FILES_MANIFEST.csv`) per `data/sharp/fits_daily/`.
2. Metadati orari `data/sharp/metadata/sharp_meta_*.csv`, solo HARPNUM, T_REC, QUALITY, LAT_FWT, LON_FWT, USFLUX, AREA_ACR, NPIX,
   CRLT_OBS; da `keys.json` solo HARPNUM, T_REC, T_OBS, QUALITY, LAT_FWT, LON_FWT, CRLN_OBS, CRLT_OBS, DSUN_OBS, RSUN_OBS.
3. Velocità orbitale: keyword OBS_VR (e, come controllo, OBS_VW, OBS_VN) di `hmi.sharp_cea_720s` per gli stessi record, da
   scaricare come soli metadati prima del congelamento (file e impronta registrati). È una lettura di geometria dell'osservatorio,
   non di risposta.
4. **Vietato**: come L0 § 1.4 (`EPOCHS.csv`, colonne di tilt, sintilt, d_cm, s_bl, phi_mx, npos, nneg, hale_sign, lat_mean_deg,
   valid_bl; nessuna misura di polarità sulle mappe giornaliere o a 3 ore).
5. (Codex, B_R1) «Usare le righe `src=3h, status=ok` dell'inventario definitivo e verificare l'integrità dei segmenti alla lettura.
   Registrare in `ACCESS.json` file, colonne e impronte, incluso il riferimento predittivo di L0. Acquisire `OBS_VR` con chiave
   univoca `(HARPNUM,T_REC)` e unità verificate. Duplicati discordanti e valori mancanti rendono indisponibile la correzione per i
   record interessati. Dal campo liscio si conservano soltanto misure del modulo, senza estrarre il segno al massimo. Escludere
   esplicitamente le 06/18 TAI dal primario. Nella sensibilità ammettere a quelle ore anche `0x10000` e `0x10400`, con correzione,
   verifica orbitale e rumore propri.» Br e bitmap si leggono direttamente dai FITS (ultima HDU con dati), con checksum verificato.

## 2. Mappe ammesse e QUALITY
- **Primario**: QUALITY ∈ {0, 0x80}, USFLUX > 0, |LON_FWT| ≤ 50° (come L0), ore 00, 03, 09, 12, 15, 21 TAI (sei mappe al giorno,
  intervalli di 3 e 6 h); **sensibilità** a |LON_FWT| ≤ 60°.
- Le ore 06 e 18 TAI hanno quasi sempre QUALITY 0x10000 o 0x10400 (ESITO_L0 § 3; prova breve del passo A: 215/215 e 213/213 su
  25 HARP). Significato verificato alla fonte (JSOC, `http://jsoc.stanford.edu/doc/data/hmi/Quality_Bits/QUALITY.txt`, livello
  1.5, aggiornato al 24/5/2013), fra i prodotti «creati in condizioni sub-ottimali»: **0x00010000 QUAL_LOWINTERPNUM** «the number of
  averaging points is lower than TempIntNum, AND/OR 2 interpolation points were separated by more than the cadence»;
  **0x00000400 QUAL_NOCOSMICRAY** «some cosmic-ray hit lists could not be read for the level 1 filtergrams»; 0x00000080
  QUAL_TEMPERROR (ammesso, come in L0). Le 06 e 18 TAI sono quindi mappe con media temporale ridotta o interpolazione su un
  intervallo più lungo: rumore e risposta temporale diversi dalle altre ore. Restano **fuori dal primario**. Sensibilità sempre
  riportata: §§ 4–9 con le 06 e 18 TAI incluse (QUALITY ∈ {0, 0x80, 0x10000, 0x10400} a quelle due ore), con correzione orbitale,
  verifica e rumore stimati a parte per le coppie che hanno un estremo alle 06 o alle 18 TAI.

## 3. Misure per mappa
Come L0 § 2: maschera `measure.base_mask(br, bitmap, bmap_min=33, max_abs_br=MAX_ABS_BR_G)` sul Br finito; campo liscio
(gaussiana FWHM 3 px sul campo con segno, poi valore assoluto); **T** = 1,4 × massimo sulla maschera (primario); **T′** = 1,4 ×
99,9° percentile (robustezza); NPIX. Si conservano solo misure del modulo; il segno al massimo non si estrae. Filtri solo tecnici
(maschera non vuota, T e T′ finiti e > 0). Stessa funzione di L0, con impronta del codice registrata; le 12 TAI giornaliere devono
riprodurre i T e T′ di `results/LOCAL_DQ_L0/T_BY_MAP.csv` (scarto relativo massimo ≤ 1e−12, altrimenti stop).

## 4. Oscillazione orbitale (cancello)
La velocità radiale di SDO varia di circa ±3 km/s su 24 h; le misure del campo di HMI mostrano oscillazioni artificiali a 24 e 12 h.
Fonte letta per intero da Claude: Kutsenko & Abramenko 2016, Sol. Phys. 291, 1613, doi:10.1007/s11207-016-0940-z (arXiv:1606.03710,
magnetogrammi LOS a 720 s): (i) il periodo di 24 h, rivelato da Liu et al. (2012, Sol. Phys. 279, 295), è attribuito alla velocità
orbitale combinata con l'estrapolazione della curva di calibrazione per campi forti e «led to 3% variations of the sunspots magnetic
field amplitude (Liu et al., 2012)»; (ii) secondo Smirnova et al. (2013) l'ampiezza cresce rapidamente sopra 2000 G; (iii) sulle
macchie di sei regioni: «a) artificial periodicity, if exists, can exhibit both 12 and 24-hour time period regardless of the
strength of the spot; b) negative and positive sunspot fields oscillate in opposite phase; c) in general, stronger sunspots exhibit
greater artificial harmonic amplitudes; d) amplitudes of 12/24-hour harmonics can vary spontaneously» (§ 3.3). Conseguenze per
3H0: un 3 % è dello stesso ordine di σ_ln di L0 (2,5 %), quindi la correzione serve; (b) nel campo con segno è compatibile con una
fase comune del modulo; (c) e (d) richiedono la verifica per terzile di T e per HARP, non solo sulla componente comune. Le misure
riguardano magnetogrammi LOS, non Br vettoriale SHARP: la trasferibilità si verifica sui dati. (Codex, B_R1) «La fase opposta nel
campo firmato è compatibile con una fase comune nel modulo. Il risultato sulle macchie non basta a garantirla per il massimo di
Br.» Il primario **non usa il segno**: il controllo per HARP del punto 3 impedisce che residui di fase opposta si cancellino nella
media; se il cancello fallisce vale la via a pari ora.
Regressore: v = OBS_VR/(3 km/s); griglia e verifica delle armoniche in ora TAI da `T_REC`.
1. **Stima** (HARP di decadimento, età > 2 giorni dopo t_max): tendenza lenta per HARP = polinomio di grado 2 su finestre mobili di
   72 h centrate con ≥ 12 mappe ammesse, tolta **sia** da ln T **sia** dai regressori orbitali; regressione comune dei residui
   r = β₁ v + β₂ v² + β₃ (v·|LON|/50°) + β₄ (v·ln(T/2000 G)) + ε (il termine β₄ per la dipendenza dall'intensità, punto (c)); (Codex, B_R2) «Il termine \(v\ln(T/2000\,\mathrm G)\)
   rappresenta una dipendenza empirica dall'intensità. I 2000 G sono il riferimento del logaritmo. La trasferibilità dai
   magnetogrammi LOS al massimo di \(B_r\) SHARP si verifica fuori campione, per terzile e per HARP.»; errori raggruppati per HARP (bootstrap a blocchi, 1000 repliche, seme registrato).
   Stima separata per terzili di T e per anno come controllo di stabilità.
2. **Correzione**: ln T_c = ln T − (β̂₁ v + β̂₂ v² + β̂₃ v|LON|/50° + β̂₄ v ln(T/2000 G)), con incrocio pari/dispari per HARP (coefficienti stimati sulle
   HARP pari e applicati alle dispari, e viceversa).
3. **Verifica** (Codex, B_R1) «Conservare l'incrocio pari/dispari per HARP. Applicare la stessa rimozione della tendenza lenta a
   `ln T` e ai regressori orbitali. Addestrare in decadimento e verificare fuori campione in entrambi i rami, per fascia di
   longitudine e terzile di T. Per ciascuna armonica richiedere che il limite superiore al 95% dell'ampiezza residua sia < σ_ln/2 sia
   per la componente comune sia per il P90 delle ampiezze stimate per HARP, con bootstrap per HARP. Celle con meno di 30 HARP
   stimabili o con fasi insufficienti sono non valutabili.» Tolleranza (Codex, B_R2) «Per i cancelli dei §§ 4.3–4.4 usare come
   tolleranza metà della \(\sigma_{\ln}\) globale di L0 per lo stesso proxy.»: 1,25 % per T e 0,95 % per T′ (ESITO_L0 § 1), fissa
   e non ricalcolata sui dati a 3 ore. Il cancello è superato per le celle in cui passa; le
   derivate a 6 e 12 h si usano solo in quelle celle, altrove sono «non utilizzabili».
4. **Via a pari ora** (Codex, B_R1) «Nel ripiego usare T grezzo con estremi alla stessa ora TAI, separati esattamente da 24 o 48 h.
   La sottrazione cancella entrambe le armoniche se stabili. Verificare anche la dipendenza dalla fase degli incrementi a pari ora,
   per ramo e fascia di longitudine, prima di usare quei conteggi nel § 10.» Verifica di fase (Codex, B_R2) «Per ciascuna scala,
   ramo e fascia di longitudine, confrontare per ora TAI degli estremi sia la mediana di \(\Delta\ln T\) sia il P90 di
   \(|\Delta\ln T|\), su supporto comune di HARP ed età. Per ciascuna statistica, il limite superiore bootstrap al 95% del massimo
   scarto assoluto dalla mediana delle altre ore deve essere inferiore alla tolleranza. Ricampionare per HARP. Con supporto
   insufficiente, la cella è non valutabile.» Supporto e pesi (Codex, B_R3) «Per ciascuna cella usare le classi di età del § 9,
   con età al centro dell'incremento. Tenere i gruppi HARP × classe di età presenti a tutte le ore TAI previste. A ogni ora dare
   peso totale 1 per gruppo, ripartito fra i suoi incrementi. Richiedere almeno 30 HARP distinte sul supporto comune e ricampionare
   le stesse HARP congiuntamente per tutte le ore.»
5. Sensibilità sempre riportata: §§ 6–9 anche con la sola via a pari ora, e con la correzione perturbata entro l'incertezza
   bootstrap di β̂.

## 5. Rumore
Semivariogramma di ln T_c come L0 § 3, ai ritardi h = 3, 6, 9, 12 h (coppie di mappe ammesse della stessa HARP), intercetta dei
minimi quadrati pesati, bootstrap a blocchi per HARP (1000 repliche), stessa regola per intercetta instabile (σ_ln = √γ(3 h) e
sensibilità √(γ(3 h)/2)). Strati: terzili di NPIX × |LON| in [0, 20), [20, 40), [40, 50], più [50, 60] nella sensibilità; ≥ 30
coppie per ritardo per stimare una cella. È la stima operativa del rumore. Confronto descrittivo con la scala di L0 (2,5 % per T).

## 6. Derivate a più scale
(Codex, B_R1) «Usare estremi esatti a ±3/6/12/24 h e una mappa centrale valida per T, senza sostituire gli estremi mancanti.
Propagare congiuntamente le perturbazioni delle mappe condivise e mostrare la sensibilità dei conteggi alla scala di rumore e
all'incertezza della correzione.» Quindi, per Δ ∈ {6, 12, 24, 48} h: Ṫ_t = (T_c(t + Δ/2) − T_c(t − Δ/2))/Δ, con la mappa centrale
in t e le due estreme a esattamente ±Δ/2, tutte ammesse. Ramo come L0 § 5 (finestra interamente da un lato di t_max; a cavallo e
t_max al bordo a parte), emisfero come L0 § 6. Per ogni Δ e cella emisfero × ramo: numero di derivate, HARP con |Ṫ| > 2σ_Ṫ,
distribuzione di |Ṫ|/T (P50, P90) e di t_ev = T/|Ṫ|, con denominatori ed esclusioni.

## 7. Incrementi tipici, picchi persi e fase
(Codex, B_R1) «Usare il semivariogramma come stima operativa. Riportare la funzione di struttura grezza e, sotto l'ipotesi di
errori indipendenti, quella al netto di σᵢ²+σⱼ² per coppia. Per l'attenuazione usare massimi sugli stessi centri e sullo stesso
tratto HARP–ramo. Per la perdita di fase confrontare invece, a Δ=48 h fisso, il massimo alle 12 TAI con il massimo su tutte le fasi
ammissibili. Contare come attesi solo gli slot previsti dal filtro QUALITY. Riportare denominatori ed esclusioni.»
1. **Funzione di struttura** D(h) = media[(ln T_c(t+h) − ln T_c(t))²], h = 3…48 h a passo 3 h, per ramo, grezza e al netto di
   σᵢ² + σⱼ²; la pendenza log-log su 3–24 h è descrittiva (≈ 2 per evoluzione liscia, < 2 con variabilità a scale brevi).
2. **Attenuazione**: per ogni tratto HARP–ramo, A_Δ = max|Ṫ_Δ| / max|Ṫ_6h| per Δ = 12, 24, 48 h, con i massimi presi sugli stessi
   centri ammissibili alle due scale confrontate. Mediana con un voto per HARP e intervallo bootstrap; a parte nelle prime 48 h
   di età. (Codex, B_R2) «Costruire il supporto comune separatamente per ciascun confronto 6–Δ h. Nel primario il rapporto 12/6 h è
   indisponibile. I centri a 6 h sono 00 e 12 TAI, entrambi privi degli estremi richiesti a 12 h. Riportare quel rapporto nella
   sensibilità che include 06/18, dove il supporto lo consente.» (Sulla griglia primaria i centri a 12 h sono 03, 09, 15, 21 TAI;
   a 24 e 48 h tutte e sei le ore.)
3. **Perdita di fase** a Δ = 48 h fisso: P_48 = max|Ṫ_48| con centri alle 12 TAI / max|Ṫ_48| su tutte le fasi ammissibili dello
   stesso tratto. Diagnostica.

## 8. Copertura della crescita
Per le HARP con t_max non al bordo: età della prima mappa ammessa, numero di mappe ammesse nelle prime 24 e 48 h di età e fra la
prima mappa e t_max, per emisfero, con gli attesi limitati agli slot che superano il filtro QUALITY; confronto con le sole 12 TAI.

## 9. Tabella di fattibilità a 3 ore e scala τ_loc
Come L0 §§ 7–8 per ciascun Δ ∈ {6, 12, 24, 48} h (Σ_Ṫ congiunto con le perturbazioni delle mappe condivise, σ_c per replica, 2000
repliche gaussiane, seme registrato): coppie di intensità (stesso ramo, |Δln T| ≤ 0,10, |c| > 2σ_c) e HARP distinte; +v/−v e miste;
cumulativi a |ΔLON| ≤ 15°, ≤ 30°, tutto; le coppie a Δ diversi sono famiglie separate. (Codex, B_R2) «Sulla sola griglia delle
12 TAI calcolare la derivata centrata esclusivamente a 48 h. La via a pari ora a 24 h resta diagnostica. Per la proposta usare 48 h
e contare le HARP aggiuntive rispetto al sottoinsieme delle 12 TAI, con gli stessi filtri e la stessa scala di rumore. Per il
rapporto dei P90 della via breve, fissare prima del congelamento classi di età e longitudine e pesi identici sui gruppi HARP × età ×
longitudine presenti su entrambe le griglie di crescita.» Classi fissate: età dalla prima T_REC della HARP nei metadati
[0, 1), [1, 2), [2, 4), ≥ 4 giorni; |LON| [0, 20), [20, 40), [40, 50]°. Pesi: ogni gruppo HARP × età × longitudine presente in
entrambe le griglie (derivate a 6 o 12 h sulla griglia a 3 ore; a 48 h sulla griglia delle 12 TAI), nel ramo di crescita, riceve
peso totale 1 in ciascuna griglia, diviso in parti uguali fra le sue derivate; il P90 è il quantile pesato; i gruppi presenti in una
sola griglia si escludono e si contano. Scala τ_loc (Codex, B_R1) «La scala τ_loc = 0,5/Pₖ(|Ṫ|/T) indica quando il termine quadratico raggiunge 0,25 sul
supporto osservato.», con Pₖ = P50 e P90 per Δ e ramo, confrontata con le 12 TAI. Puramente descrittivo: la potenza si misura solo
con una campagna di iniezione e recupero.

## 10. Criterio per la proposta a Gianluca (D-3H1)
(Codex, B_R1, testo sostitutivo) «Via breve: a una stessa scala, 6 oppure 12 h, cancello superato nelle celle utilizzate, ≥100 HARP
con coppie d'intensità entro |ΔLON|≤15° in ciascuna cella emisfero × ramo e P90 di crescita ≥1,5 volte il riferimento giornaliero
a 48 h, su supporto comune di HARP, età e longitudine. Via a pari ora: a una stessa scala, 24 oppure 48 h, verifica di fase superata,
≥100 HARP per cella con le stesse regole e almeno 100 HARP aggiuntive in una cella rispetto alle sole 12 TAI a quella stessa scala.
Le due vie sono alternative. Un rapporto di perdita di fase <0,5 resta diagnostico. Le soglie sono operative. La proposta va a
Gianluca dopo l'esito accettato di L2.»
Il riferimento giornaliero a 48 h è il P90 pesato di |Ṫ|/T delle derivate a 48 h sulla sola griglia delle 12 TAI, nello stesso ramo
di crescita, con le classi e i pesi del § 9. Nella via a pari ora la scala è **solo 48 h** (il «24 oppure 48 h» del testo del giro 1
è sostituito dal giro 2: a 24 h resta diagnostica) e le HARP aggiuntive si contano rispetto al sottoinsieme delle 12 TAI (§ 9). La proposta tiene conto del τ_loc minimo di L2; la decisione è di Gianluca. Con esito «no» si scrive quale condizione
manca, con le diciture neutre («non utilizzabile a questa cadenza», «non decidibile», mai «escluso»).

## 11. Prodotti, semi, costo, esecuzione
`results/LOCAL_DQ_3H0/`: `T_BY_MAP.csv`, `OBS_VR.csv`, `ORBITAL_FIT.csv`, `ORBITAL_GATE.json`, `PHASE_CHECK.csv`,
`NOISE_SEMIVARIOGRAM.csv`, `TDOT_BY_SCALE.csv`, `STRUCTURE_FUNCTION.csv`, `ATTENUATION.csv`, `PHASE_LOSS.csv`,
`GROWTH_COVERAGE.csv`, `PAIRS_BY_SCALE.csv`, `FEASIBILITY_TABLE_3H.csv`, `ACCESS.json`, `RESULT.json` (impronte di protocollo
congelato, codice, inventario, OBS_VR, riferimento L0).
(Codex, B_R1) «Congelare semi numerici distinti per bootstrap e repliche gaussiane. Nei self-test includere residui di fase opposta
fra HARP, armoniche con ampiezza variabile, buchi 06/18 e ripiego esatto. Fissare prima del lancio tetti di tempo, RAM e disco,
includendo letture FITS, coppie e repliche. Processare per HARP e salvare unità riprendibili. Durante L2 prosegue la preparazione.
Il collaudo di costo con lettura delle mappe e la corsa 3H0 si accodano dopo L2.»
- Semi: fascia dedicata, verificata con grep su `scripts/`, `python/`, `docs/` e sulle fasce di L0, L2, P11, registrata in un
  addendum prima del congelamento; semi distinti per bootstrap del cancello, bootstrap del rumore e repliche gaussiane delle coppie.
- Codice `scripts/local_dq_3h0.py` con `--selftest` (oscillazione iniettata di ampiezza nota recuperata e tolta con l'incrocio;
  residui di fase opposta fra HARP; armoniche di ampiezza variabile; buchi alle 06/18; via a pari ora esatta; derivate alle quattro
  scale con estremi esatti; rami; coppie; semivariogramma con rumore noto; riproduzione dei T di L0), rivisto da Codex fino ad
  ACCETTO; unità di lavoro per HARP con checkpoint atomici e ripresa.
- Tetti (Codex, B_R2) «Dopo L2 eseguire il collaudo con i tetti provvisori di 12 h di parete, 8 GB di RAM, 5 GB di disco inclusi
  temporanei e checkpoint, e al massimo 4 processi. Registrare costi misurati e tetti definitivi nella ricevuta di lancio prima
  della corsa 3H0.»; nice 10. Preventivo di partenza: ~166 000 mappe a 20–50 ms ≈ 1–2 ore-core di lettura, più bootstrap e
  repliche.
- Ordine: preparazione (OBS_VR, codice, selftest, congelamento) durante L2; collaudo di costo con lettura delle mappe e corsa 3H0
  dopo la fine di L2. Congelamento: copia `docs/PROTOCOL_LOCAL_DQ_3H0.md` con ricevuta SHA-256 dopo l'ACCETTO di Codex (via
  permanente di Gianluca del 15/12).

## 12. Passi successivi (fuori da 3H0)
3H1 definizioni e modello della risposta a 3 ore (stessi e_it di L1 su mappe a 3 ore, livello e_ir, controlli LON e B0 più la
correzione orbitale), chiuso finché L2 non ha un esito accettato; 3H2 iniezione e recupero a 3 ore, con tetto di costo deciso da
Gianluca e riduzione preregistrata (sottoinsieme di HARP o scenari); apertura della risposta a 3 ore solo per i contrasti che
superano 3H2.
