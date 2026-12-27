# P11b-1 — Equivalenza della risposta MDI E1/H6 con HMI 03 e MWO B1

Data: 27/12/2026. Autore: Claude, sottoagente della sessione autonoma P11.

**Rev. 2.** Recepisce la revisione di Codex del giro 1
(`reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11B1_CODICE_R1.txt`, punti 5–6):
- ACCETTO del verdetto;
- MODIFICO della formulazione, applicato in tutti i punti (§ 9).

Non è un protocollo e non è congelato.

Il compito viene da `docs/PROTOCOL_EQ8_P11B_DRAFT.md` rev. 3, § 2, capoverso «R1, C2 e confrontabilità fisica»,
riga 64: «dimostrare algebricamente l'equivalenza della risposta MDI E1/H6 con HMI 03 e MWO B1, a meno di un fattore
costante assorbibile nella composizione [...]. In assenza della dimostrazione dichiarare MDI non ammissibile per P11c.
Vietate correzioni stimate dai contrasti osservati.»

Punti della nota (`docs/sharp_bl_diagnostics.pdf`):
- § 2, eq. (3): δDᵢ ∝ Φᵢ dᵢ cos λᵢ sin αᵢ;
- § 4.1, eq. (9)–(10), e § 5.1, eq. (13): efficienza normalizzata in flusso;
- § 9.2–9.3: tilt di Joy firmato e Hᵢ;
- eq. (8): attraverso la scelta del catalogo per P11c.

Verifica numerica: `scripts/eq8_p11b_bipoles.py`, solo su bipoli artificiali.

**Accessi dichiarati.** Ho letto:
- codice e documentazione;
- le righe 1–2 di intestazione dei due fogli ARISE (solo celle di testo);
- le intestazioni FITS (solo metadati) delle sinottiche locali MDI polfil CR 2000 e HMI CR 2100.

Non ho letto nessun valore di Dᵢ, efficienza, tilt, posizione delle polarità o segno individuale, in nessun catalogo e in
nessuna era. Va però dichiarato che il `README.md` della release MWO, letto per le definizioni delle colonne, contiene la
tabella descrittiva «Joy's law per cycle», con coefficienti di tilt aggregati per ciclo ed emisfero. È già nota al
progetto (B1 § 0) e non è stata usata.

**Il controesempio del § 0 basta per decidere senza aprire `Di` né le posizioni separate delle polarità.**

---

## 0. Verdetto

**Equivalenza non dimostrata: MDI non è ammissibile per P11c** (P11b § 2). Vale la scelta del § 2: MWO se ammissibile,
altrimenti l'arresto del § 3.

**Argomento decisivo: il controesempio.** Si prende un bipolo con:
- poli puntiformi di flusso uguale;
- ciclo comune (24);
- latitudine media HMI diversa da zero (15°);
- tilt di Joy non nullo (10°, regione Hale).

Dalle identità separate del § 2 segue e_HMI / e^A = G(δ) = (δ/2) / sin(δ/2):

| Separazione δ | e_HMI (Mm) | e^A (Mm) | e_HMI / e^A |
|---|---|---|---|
| 10° | 20,375141 | 20,349290 | **1,001270** |
| 20° | 40,750281 | 40,543709 | **1,005095** |

Due valori diversi a parità di ciclo escludono un unico k esatto (controllo D0). Un fattore che varia da regione a
regione non si assorbe esattamente nella composizione (§ 2.8).

**Cosa è dimostrato.** Valgono le ipotesi dei lemmi del § 2: λ̄ ≠ 0, piano tangente definito, ciclo comune. In più, per
il segno, serve un bipolo compatto con geometria e selezione dei pixel comuni. Sotto queste ipotesi coincidono con
HMI 03 e MWO B1:
- segno di ciclo, convenzione di Joy, trattamento anti-Hale ed emisfero;
- unità (Mm) e normalizzazione per flusso;
- fattori geometrici di ARISE: il fattore 1,36 e il raggio R_A si elidono esattamente.

**k = 1 vale solo per il termine lineare del bipolo compatto con geometria e selezione dei pixel comuni.**
- Con poli sbilanciati lo scarto **relativo** è già di **primo** ordine in δ (controllo A9), perché λ̄ − λ_m = O(δ).
- Con polarità estese di risultante diversa può cambiare anche il segno vicino a dipolo nullo.
- Gli estremi numerici riportati descrivono **solo le griglie provate**. Non sono limiti generali.

HMI 03 e MWO B1 usano la stessa funzione delle grandezze di catalogo. Il controllo B8 misura soltanto l'effetto delle
diverse procedure di misura sul bipolo sintetico.

---

## 1. Definizioni esatte delle tre risposte

Notazione:
- R = 696 Mm;
- P, N: centroidi delle polarità positiva e negativa;
- L, F: centroidi della leading (la più a ovest, cioè a longitudine di Carrington maggiore) e della following;
- p_L: segno della leading;
- c_n(ciclo): segno atteso della leading a nord, +1 per i cicli dispari e −1 per i pari (`python/sharpbl/cycle.py:59-62`);
- ⟨·⟩: media pesata con |B| sui pixel di una polarità.

### 1.1 HMI 03 (`response_e_mm`)

- **Formula:** `scripts/eq8_hmi_r1_observed.py:152-155` (in `read_response`, 147-159; colonna scritta a 678; letta da
  `eq8_a_bayes.py:559-561` e `eq8_p10c.py:400-402`):
  eᵢ = (d_cm/10⁸) · cos λ̄ · sin γ · H, con γ = sign(λ̄) · asin(sin tilt), in Mm.
  È l'eq. (9) divisa per Φ; la coerenza con P1 è verificata in `eq8_hmi_sources.py:70-79`.
- **Ingressi** da `results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv`, prodotto da P1 con `python/sharpbl/measure.py`
  `measure_v84` (140-200):
  - pixel con |Br| ≥ 100 G e bitmap ≥ 33 (24, 141, 148-150);
  - λ̄ = centroide sferico |B|-pesato dei pixel forti (163-165; `geometry.weighted_centroid` 83-91);
  - P, N come centroidi sferici delle due polarità (178-179);
  - d = R · distanza di cerchio massimo (181-182, R = 6,96·10¹⁰ cm);
  - leading = la polarità più a ovest (185-187);
  - tilt = angolo L→F nel piano tangente al punto medio (188; `geometry.tilt_deg` 100-119);
  - H = +1 se p_L coincide con il segno atteso (190-191).
  - Ciclo P1c.

### 1.2 MWO B1 (§ 1)

- **Formula:** `scripts/eq8_b1_mwo.py:134-140`; `docs/PROTOCOL_EQ8_B1_MWO.md:210-216`:
  eᵢ = (separation_deg · π · 696/180) · cos λ̄ · sin(joy_gamma_deg) · leading_polarity_sign · hale_expected_sign.
- **Ingressi** (`scripts/t3_mwo_catalogue.py:282-300, 426-428`; `COLUMNS.csv` della release):
  - Br = B_LOS/μ;
  - pixel 50 ≤ |Br| ≤ 4000 G in una finestra ±6° × ±8°;
  - λ̄ = media **aritmetica** pesata delle latitudini (294);
  - centroidi, tilt e separazione con le stesse funzioni di `sharpbl.geometry` (295-300);
  - γ = copysign(1, λ̄) · asin(sin tilt) (426);
  - segno atteso dal ciclo per data e da λ̄ (428).

  Come funzione delle grandezze di catalogo è **la stessa formula di HMI 03**.

### 1.3 MDI E1/H6 (ARISE v4.0)

- **Formula del lettore:** `scripts/eq8_h6_areas.py:547-567` (`observed_response`), che usa
  `scripts/eq8_arise_efficiency_e1.py:93-95`; `docs/PROTOCOL_EQ8_H6_AREAS.md:71-75`:
  e^A = σ_c · 8π R_A² R_ref · Dᵢ / (3 Φ_A) / 10⁸, in Mm, con:
  - Dᵢ = colonna N `Di (G)`;
  - Φ_A = Flux(pos) + |Flux(neg)| nella scala **nativa** (righe 562-564);
  - R_A = 6,955·10¹⁰ cm e R_ref = 6,96·10¹⁰ cm (E1:34-35);
  - σ₂₃ = −1, σ₂₄ = +1 (H6:61), con il ciclo dato dalla regola E-b sulle |Lat(whole)| (`eq8_e_power.py:113-142`).
- **Che cosa calcola il codice ARISE** (`ARparameters.py`, `ARdetection.py`):
  - Mappa di ingresso: `mdi.synoptic_Mr_96m` per CR < 2097, `hmi.Synoptic_Mr_720s` dopo (`ARdetection.py:522-525`). È
    una sinottica radiale da LOS 1440 × 3600, righe uniformi in sin λ; i NaN diventano 0 (537-540).
  - Etichetta della regione per crescita. Per MDI: soglia 50 G, apertura 11×11, dilatazione 19×19, T_B = 130 G, area
    ≥ 351 pixel (569-594). Comprende tutti i pixel dell'etichetta, campo debole incluso.
  - `ARFlux` (169-190): F± = Σ B± ΔφΔ(sin λ) rs² 10¹⁶ Mx, con rs = 695,5 Mm (11-20).
  - `GetCentroid`/`ARLocat` (24-99): Lat = arcsin⟨sin λ⟩, Lon = media aritmetica delle colonne.
  - `IDF` = `Di` (257-292): bilanciamento moltiplicativo delle polarità a (p+n)/2 (276-283), poi
    Dᵢ = (3/4π) Σ B_bal sin λ Δ(sin λ) Δφ, in G (285-289). **Non dipende da λ_R**: il λ_R = 6,44° entra solo in `Df` e
    `Df_bmr` (212-254, 375-381).
  - `Di_bmr` (`FDFBMR` 359-372): (3/(4π rs²)) · mean(|F±|) · ΔLat_PN [rad] · cos Lat(whole) · 10⁻¹⁶.
  - Ordine delle colonne = `param` di `Get_ARP` (629-676): A CR, B Label, C–F Lat/Lon(pos/neg), G–H Lat/Lon(whole),
    I–J aree, K–L flussi, M Bmax, N Di, O Df, P Di_bmr, Q Df_bmr. L'ho verificato sulla riga 2 di entrambi i fogli.
  - Fattore 1,36 (README:53): va moltiplicato a mano per CR ≥ 2097. Il codice non lo applica.
- **Identità dedotta dal codice ARISE** (§ 2.5; verificata sulle funzioni originali a 4·10⁻¹³ Mm, controllo B1):
  e^A = σ_c · R · (⟨sin λ⟩_P − ⟨sin λ⟩_N) = σ_c · R_ref · [sin Lat(pos) − sin Lat(neg)] / 10⁸.

  Dipende solo dalle latitudini in sin λ dei centroidi delle polarità e dal segno del ciclo.
- **Corrispondenza con i valori del foglio: non verificata.** Che `Di` e `Flux` del foglio v4.0 vengano da questo codice
  senza elaborazioni successive è un'**ipotesi** (§ 8). Lo stesso vale per l'orientamento delle `mdi.synoptic_Mr_96m`,
  che non sono in locale (§ 8). Il verdetto non dipende da queste ipotesi: si regge sul solo controesempio.

---

## 2. Derivazione algebrica

**Ipotesi comuni:**
- (i) stesso ciclo e quindi stesso c_n, con σ_c = −c_n;
- (ii) λ̄ ≠ 0;
- (iii) piano tangente definito, cioè u_L + u_F ≠ 0 e punto medio non al polo.

### 2.1 Lemma 1: contabilità di Hale ed emisfero

H = p_L · c_n · hemi(λ̄) (`cycle.py:59-62`). Sotto (ii), sign(λ̄) · hemi(λ̄) = 1, quindi sin γ · H = p_L · c_n · sin(tilt).

**Fatto verificato.** HMI usa la stessa λ̄ per γ e per il segno atteso (`measure.py:190`,
`eq8_hmi_r1_observed.py:153`); MWO usa la stessa `lat_bar` (copysign e λ̄ ≥ 0).

**Bordo.** A λ̄ = 0 HMI restituisce e = 0 per `np.sign(0)`, mentre e^A può essere diversa da zero.

### 2.2 Lemma 2: invarianza rispetto alla leading

Se si scambiano L e F, tilt aumenta di 180° e p_L cambia segno: il prodotto p_L · sin(tilt) resta invariato.
Controllo A5: 1,3·10⁻¹³ Mm.

### 2.3 Lemma 3: tilt nel piano tangente

Sotto (iii) poniamo v = u_F − u_L. Valgono v ⊥ m̂, |v| = 2 sin(δ/2) e v·ẑ = cos λ_m (v·n̂). Quindi:

d sin(tilt) = R · G(δ) · (sin λ_F − sin λ_L) / cos λ_m.

Inoltre p_L (sin λ_F − sin λ_L) = −(sin λ_P − sin λ_N).

### 2.4 Identità separate (esatte)

**HMI 03:**
e_HMI = −c_n · R · G(δ) · (cos λ̄ / cos λ_m) · (sin λ_P^c − sin λ_N^c),
con sin λ^c = ⟨sin λ⟩/ρ e ρ = |⟨u⟩| ≤ 1 (centroide sferico) (A3, 1,2·10⁻¹³ Mm).

**MWO B1:** la stessa identità, con λ̄ media aritmetica (A4).

**E1/H6:**
e^A = σ_c · R · (⟨sin λ⟩_P − ⟨sin λ⟩_N)
(A2 sui poli puntiformi; B1 sulle funzioni ARISE), perché:
- Φ_A = (p+n) rs² 10¹⁶ ΔΩ;
- Σ B_bal sin λ ΔΩ = ((p+n)/2)(⟨s⟩_P − ⟨s⟩_N);
- R_A² = rs² 10¹⁶ esattamente.

Inoltre σ_c = −c_n per i cicli 23 e 24 (A1), e per il ciclo 25 di E1 (`CYCLE_SIGN`, riga 41).

### 2.5 Rapporto

Il rapporto si forma **solo per e^A ≠ 0**, a parità di ciclo e sotto (ii)–(iii):

e_HMI / e^A = G(δ) · (cos λ̄ / cos λ_m) · Q_forma,

Q_forma = (⟨s⟩_P/ρ_P − ⟨s⟩_N/ρ_N)_HMI / (⟨s⟩_P − ⟨s⟩_N)_ARISE.

Il numeratore e il denominatore di Q_forma usano pixel e pesi delle rispettive procedure. Per polarità estese con
risultanti diverse (ρ_P ≠ ρ_N), oppure con selezioni diverse, il numeratore contiene un termine additivo che non si
annulla quando ⟨s⟩_P = ⟨s⟩_N. Vicino a dipolo nullo il rapporto può quindi cambiare segno o divergere: la
concordanza dei segni vale per bipoli compatti con geometria e selezione comuni (A6, B2), non in generale.

### 2.6 Termini che rompono la proporzionalità

| Termine | Da che cosa dipende | Ordine | Valori sulle griglie provate |
|---|---|---|---|
| G(δ) − 1 ≈ δ²/24 | separazione e quindi flusso | secondo in δ | 1,000013 (1°), 1,001270 (10°), 1,005095 (20°), 1,011515 (30°) |
| cos λ̄ / cos λ_m − 1 | sbilanciamento: HMI e MWO non bilanciano, ARISE sì; λ̄ − λ_m = O(δ) | **primo** in δ con poli sbilanciati | P = 2N, tilt 10°: −0,0064…+0,0079 (35°, 20°); rapporto degli scarti 20°/10° pari a 1,89–2,11 (A9) |
| media aritmetica di λ̄ (MWO) | latitudine e separazione | secondo | e_MWO/e^A fino a 1,0280 (due punti, 30°) e 1,0147 (gaussiani, 35°, 20°) |
| ρ_P ≠ ρ_N, selezione dei pixel (soglie 100/50 G contro crescita a 50 G) | estensione, forma, flusso | additivo; può dominare vicino a dipolo nullo | a pari geometria (4°): 0,9955 con B₀ = 300 G e 1,0011 con 3000 G |
| unità, R_A, 1,36, Hale, Joy, emisfero, segno di ciclo | — | — | identici |

Non è dato alcun limite generale dello scarto. I valori in tabella descrivono solo le configurazioni provate.

### 2.7 Celle C2 ed eq. (13)

Per una cella, eventualmente a cicli misti:

ε_cella = Σᵢ Φ_{A,i} e^A_i / Σᵢ Φ_{A,i} = (8π R_A² R / 3) · Σᵢ σ_{c_i} Dᵢ / Σᵢ Φ_{A,i},

con R in Mm, R_A in cm, Dᵢ in G e Φ_A in Mx. È la forma dell'eq. (13) in unità fisiche. σ_c esce dalla somma solo se
tutte le regioni della cella hanno lo stesso segno di ciclo.

Un riscalamento uniforme di Φ di 1/1,36 nei pesi (E-b; P11b § 2, riga 42) si cancella nei pesi normalizzati. Se però
Φ/1,36 entrasse nel denominatore di e^A, e^A risulterebbe moltiplicata per 1,36: diversa dal lettore E1/H6, che usa
la scala nativa (H6:72-73).

### 2.8 Assorbimento nella composizione

Per le forme ε = Cβ/D(T, τṪ):
- un k costante si assorbe esattamente: kε = C(kβ)/D;
- un kᵢ dipendente dalla regione dà kᵢCᵢβ, un'interazione che C non contiene, quindi **non si assorbe esattamente**.

Poiché separazioni, latitudini e sbilanciamenti cambiano con la fase del ciclo, il residuo può correlare con T e Ṫ. La
sua entità sulle regioni reali non è nota. Non si fissa un limite generale.

---

## 3. Joy, anti-Hale, unità e normalizzazione

Vale sotto le ipotesi dei lemmi; per il segno, bipolo compatto con geometria e selezione comuni.

| Aspetto | HMI 03 | MWO B1 | MDI E1/H6 | Esito |
|---|---|---|---|---|
| Joy firmato (§ 9.2) | γ = sign(λ̄) asin(sin tilt), > 0 se la leading è più vicina all'equatore | idem | implicito nel segno di σ_c(sin λ_P − sin λ_N) | stessa convenzione: + per (Hale, Joy) e (anti-Hale, anti-Joy) (A6, B2) |
| Anti-Hale (§ 9.3) | H = −1 esplicito | H = leading × atteso | implicito; Hᵢ non serve (Lemma 1) | stesso trattamento (A6, B2); ARISE non marca le anti-Hale |
| Segno di ciclo | c_n, ciclo P1c | c_n, ciclo per data | σ_c = −c_n, ciclo E-b | stessa formula; **regole** di assegnazione diverse (§ 4) |
| Unità | Mm, R = 6,96·10¹⁰ cm | Mm, R = 696 Mm | Mm, R_ref = 6,96·10¹⁰ cm | identiche |
| Raggio interno | — | — | R_A = rs si elide; con R_ref al posto di R_A il fattore sarebbe 1,001438, costante (B6) | esatto |
| Calibrazione | — | — | 1,36 moltiplica D e Φ e si elide (B5: 4/4 coppie, 2·10⁻¹⁴) | esatto |
| Normalizzazione | geometria pura (Φ si semplifica) | idem | D/Φ con bilanciamento: geometria pura | equivalente; flussi dei pesi definiti diversamente (§ 4) |

---

## 4. Differenze di misura non coperte dall'algebra

1. **Dati.**
   - MDI: sinottica `Mr_96m`, radiale da LOS, composta da strisce al meridiano centrale e ricampionata.
   - HMI 03: Br vettoriale SHARP a un istante.
   - MWO: LOS/μ a un istante, risoluzione 10–20″.
2. **Pixel.**
   - ARISE: tutta l'etichetta, campo debole incluso.
   - HMI: |Br| ≥ 100 G e bitmap ≥ 33.
   - MWO: 50–4000 G nella finestra.
3. **Regola del ciclo.** E-b per MDI, P1c per HMI, per data per MWO. Un ciclo assegnato male inverte il segno allo
   stesso modo in tutte e tre le formule.
4. **Omogeneità MDI → HMI.** E-c non è mai stato fatto (H6:76-79).

Sono differenze dello stesso tipo di quelle fra HMI 03 e MWO B1. Non si dimostrano algebricamente e non si possono
correggere con contrasti osservati.

---

## 5. Verifica su bipoli artificiali

**Script.** `scripts/eq8_p11b_bipoles.py`, rev. 2. **Richiede** i cinque originali, importati senza modifiche: `cyc`,
`geo`, `measure`, `AP`, `E1`. All'avvio stampa percorso e SHA-256 di ciascuno e dello script stesso:

| Chiave | File | SHA-256 |
|---|---|---|
| cyc | `python/sharpbl/cycle.py` | `eaadd931…aaadcc` |
| geo | `python/sharpbl/geometry.py` | `22e329d8…6637c2` |
| measure | `python/sharpbl/measure.py` | `7a60f5e6…e69e` |
| AP | ARISE `ARparameters.py` | `d29825d2…892206` |
| E1 | `scripts/eq8_arise_efficiency_e1.py` | `ad630986…a7df` |

Se manca un originale, ogni verifica che lo usa diventa «INCOMPLETA» e l'uscita vale 2. L'ho provato simulando la
mancanza di `ARparameters`: i controlli B1–B8 sono risultati incompleti, uscita 2.

Le riproduzioni riguardano solo le formule interne non importabili:
- HMI, righe 152-155;
- B1, righe 137-140;
- misura MWO, righe 282-300 e 426.

Ognuna è confrontata con l'originale.

**Esito:** 19 controlli, tutti OK, uscita 0, circa 60 s su un processo.

| Controllo | Contenuto |
|---|---|
| D0 | controesempio: rapporto 1,001270 a 10° e 1,005095 a 20° (ciclo 24, latitudine 15°, tilt 10°) |
| A1–A5 | σ_c = −c_n; identità separate ARISE, HMI e MWO a ≤ 1,3·10⁻¹³ Mm; invarianza rispetto alla leading |
| A6 | segni sui 2744 bipoli a due punti (λ̄ ≠ 0) |
| A7–A8 | rapporti, formati solo con e^A ≠ 0, non costanti |
| A9 | poli sbilanciati P = 2N: identità esatte, e^A invariata, scarto relativo lineare in δ |
| B1 | identità dedotta dal codice ARISE sulle mappe sintetiche; non riguarda i valori del foglio |
| B2 | segni concordi su 208 gaussiani (192 + 16 varianti) |
| B3 | descrittivo: scarti massimi sulla griglia, HMI 0,0069, MWO 0,0147, Di_bmr 0,0027 |
| B4 | rapporto e_HMI/e^A non costante |
| B5 | scala 1/1,36: tutte e 4 le coppie abbinate verificate prima della stampa |
| B6 | fattore costante R_ref/R_A |
| B7 | sbilanciamento: ARISE bilancia, HMI cambia |
| B8 | e_MWO/e_HMI da 0,99909 a 1,00785: effetto delle procedure di misura |
| C1 | controllo negativo sul segno del ciclo |

| Gaussiani, separazione | e_HMI/e^A | e_MWO/e^A (5° → 35°) | e_bmr/e^A |
|---|---|---|---|
| 4° | 1,0006–1,0008 | 0,9998–1,0003 | 1,0000 |
| 10° | 1,0019 | 1,0019–1,0038 | 1,0000–1,0001 |
| 20° | 1,0068 | 1,0072–1,0147 | 1,0001–1,0002 |

I valori in tabella valgono per la sola griglia provata.

---

## 6. Conseguenze e opzioni (decisioni di Gianluca, con Codex)

1. **Verdetto accettato da Codex:** MDI non è ammissibile per P11c. Il § 3 di P11b prosegue con MWO, se ammissibile.
2. **Equivalenza approssimata: opzione ritirata.** L'opzione «equivalenza entro l'1,5 %» è stata tolta su indicazione
   di Codex: lo scarto relativo può essere di primo ordine e non esiste un limite generale.
3. **Riconciliazione esatta della formula, senza stime dai contrasti** (regola nuova, quindi nuovo protocollo):
   - (a) per MDI, la formula HMI/MWO applicata alle colonne C–H di ARISE;
   - (b) per tutti e tre i cataloghi, la forma «dipolo» −c_n R (sin λ_P − sin λ_N).

   Entrambe richiedono le posizioni separate delle polarità, quindi un accesso autorizzato dopo il congelamento. La (b)
   cambierebbe le risposte congelate di HMI 03 e di MWO B1. Anche così restano le differenze di misura del § 4.

---

## 7. Dubbi residui per Codex

1. **Coerenza fra foglio e codice.** È un'ipotesi che il foglio derivi da `Get_ARP` senza elaborazioni successive.
   Esiste un controllo deterministico possibile: l'identità B1 sulle righe del foglio. Richiederebbe però `Di` e le
   posizioni, oggi vietati, e non serve al verdetto.
2. **Intestazioni MDI.** Le `mdi.synoptic_Mr_96m` non sono in locale. L'orientamento è verificato sulle copie polfil
   MDI e sulle HMI.
3. **Prova MWO semplificata.** La misura MWO è riprodotta con μ = 1 e senza finestra DPD.
4. **Regioni complesse.** Regioni multipolari e campo debole esteso non sono quantificati: Q_forma può essere grande,
   e anche di segno diverso, vicino a dipolo nullo.
5. **Effetto sull'eq. (8).** La correlazione del residuo con T e Ṫ sulle regioni reali non è nota e non è stata
   simulata.

---

## 8. Fatti verificati e ipotesi

- **Verificati nel codice e con lo script:**
  - formule e righe del § 1;
  - σ_c = −c_n;
  - invarianza rispetto alla leading;
  - identità separate del § 2 (a 10⁻¹³ Mm);
  - controesempio D0;
  - scarto di primo ordine con poli sbilanciati (A9);
  - R_A e 1,36 che si elidono;
  - bilanciamento di ARISE e indipendenza di Di da λ_R;
  - mappatura riga ↔ sin λ sulle intestazioni FITS locali (CRPIX2 = 720,5; CDELT2 = 2/1440);
  - segni nelle configurazioni provate.
- **Dedotto dal codice ARISE, non dai dati:** e^A = σ_c R (sin Lat(pos) − sin Lat(neg)).
- **Ipotesi (conservate):**
  - il foglio v4.0 coincide con l'uscita di `Get_ARP` senza elaborazioni successive, per esempio un 1,36 applicato al
    solo D;
  - le `mdi.synoptic_Mr_96m` hanno lo stesso orientamento e la stessa intestazione delle copie polfil e delle HMI;
  - i bipoli artificiali indicano l'ordine di grandezza dei termini sulle regioni reali, e solo sulle griglie provate.

  Il verdetto non dipende da nessuna di queste ipotesi.

---

## 9. Modifiche della rev. 2, sui punti 5–6 di Codex (giro 1)

| Punto | Modifica |
|---|---|
| 5.1 | Il controesempio dei poli puntiformi bilanciati è in testa come argomento decisivo (§ 0; controllo D0) |
| 5.2 | §§ 2.4–2.5: prima le identità separate, poi il rapporto solo con e^A ≠ 0, a ciclo comune e piano tangente definito; bordo λ̄ = 0; possibile cambio di segno vicino a dipolo nullo; convenzione Hale/Joy sotto le ipotesi dei lemmi |
| 5.3 | k = 1 limitato al termine lineare del bipolo compatto con geometria e selezione comuni; scarto di primo ordine con poli sbilanciati (A9); tolti il limite generale dell'1 % e l'opzione entro l'1,5 %; estremi riferiti alle griglie |
| 5.4 | § 2.7: cella a cicli misti (8π R_A² R/3) Σσ_{c_i}Dᵢ / ΣΦ_{A,i}; σ_c fuori dalla somma solo con segno comune; 1,36 uniforme cancellato nei pesi |
| 5.5 | §§ 1 e 8: distinte l'identità dedotta dal codice e la corrispondenza con il foglio; ipotesi conservate; il controesempio basta |
| 6 | Script: originali obbligatori con percorsi e SHA-256; verifiche «INCOMPLETE» e uscita 2 se manca un originale; B5 su tutte le coppie abbinate (abbinamento uno a uno, 4/4) prima della stampa; tolta la variante duplicata |

Comando: `cd /home/gianluca/BL_v8_3_stable && PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 python3 scripts/eq8_p11b_bipoles.py`
