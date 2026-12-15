# Prosecuzione della bibliografia sulla seconda formula dell'eq. (8): nota aggiuntiva del 14/12/2026

Il catalogo di Yeates 2020 ha la chiave HARP. Conviene usarlo per primo, anche per misurare quanto sbaglia un abbinamento fatto solo per posizione, prima di applicarlo ad ARISE. Ha però due limiti: il tempo è dato solo come data, senza T_REC, e usa il campo in linea di vista.

Per Gao 2023 ho potuto leggere, tramite un estrattore automatico, didascalie, tabelle e conclusioni dalla pagina Springer, ma nessuna figura. Il gradiente serve solo a definire le fasi. La Fig. 7 confronta le fasi entro fasce di latitudine di 5°, ma non a parità d'ampiezza. I numeri estratti contengono incoerenze, quindi non vanno citati finché non si legge il PDF.

Ho cercato anche altri lavori: nessuno isola Ṫ a T fissato.

Questa nota integra le schede di `literature/NOTE_LETTURA_20261214/` e `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md` senza ripeterle. Non ho modificato file del progetto, non ho usato Git e non ho lanciato calcoli. Il file `CONTINUAZIONE_CLAUDE_EQ8_20261214.md.parziale.qxKXgu` nella cartella delle schede è vuoto.

Livelli di lettura usati qui:
- **[doc-dati]**: documentazione o intestazione dei file letta;
- **[estrattore]**: pagina letta tramite il riassunto automatico di WebFetch, non vista direttamente; va verificata;
- **[estratto]**: solo l'anteprima di un motore di ricerca;
- **[nostro calcolo]**: deduzione mia, non affermata dagli autori.

---

## 1. Catalogo di Yeates 2020 e abbinamento con ARISE

### 1.1 Yeates 2020, catalogo HMI del ciclo 24 (DOI 10.7910/DVN/1Z7YMT) [doc-dati]

**Che cosa c'è su Dataverse (API Dataverse)**
- Titolo: «Bipolar magnetic regions determined from HMI SHARPs data».
- Pubblicato il 7/8/2020, versione 1.0, licenza CC0.
- Un solo file: `bmrsharps_evol.txt`, 147 469 byte, id 4008403. Periodo dichiarato: dal 1° maggio 2010 al 6 aprile 2020.

**Intestazione del file** (prime righe, lette dal file su S3):
- `SHARPs from 2010-05-01 00:00:00 to 2020-04-06 00:00:00`
- `1090` (numero di regioni)
- `Grid resolution: 180 x 360, smoothing_param = 4`
- `Selection criteria: (i) sep > 1 deg, (ii) |imbalance| < 0.5`
- `Last two columns use 10-year 1D SFT simulation with eta=350 km^2/s, v0=0.015 km/s, p=2.33, no decay term`
- Nomi delle colonne: `SHARP NOAA CM time Latitude Carr-Longitude Unsgnd flux Imbalance Dipole Bip-Separation Bip-Tilt Bip-Dipole Pred-Dip-Real Pred-Dip-Bip`

**Le 13 colonne** (descrizione su Dataverse, letta con l'estrattore):

| Col. | Nome | Unità | Definizione | Uso per noi |
|---|---|---|---|---|
| 1 | SHARP | — | «identification number for the SHARP region» | chiave HARP (vedi sotto) |
| 2 | NOAA | — | numero NOAA corrispondente | controllo incrociato |
| 3 | CM time | data | giorno del record più vicino al meridiano centrale | **solo la data, non il T_REC** |
| 4–5 | Latitude, Carr-Longitude | gradi | baricentro della regione | abbinamento per posizione |
| 6 | Unsgnd flux | Mx | «total unsigned flux … (including both polarities)» | **Φ totale**, come il nostro `phi_mx` |
| 7 | Imbalance | — | ΣB/Σ\|B\| della SHARP originale | filtro |
| 8 | Dipole | G | dipolo assiale della SHARP: **Dᵢ della mappa** | sorgente |
| 9–10 | Bip-Separation, Bip-Tilt | gradi | ρ e γ del bipolo adattato | sorgente |
| 11 | Bip-Dipole | G | dipolo assiale del bipolo all'emersione | sorgente |
| 12–13 | Pred-Dip-Real, Pred-Dip-Bip | G | dipolo asintotico dopo 10 anni di trasporto superficiale (SFT) | **trasporto (D_f)**: non entra in ε |

**Codice** (`sharptools.py` del repository `antyeates1983/sharps-bmrs`, letto con l'estrattore):
- Il tempo viene da `drms.to_datetime(k.T_REC[rec_cm])`, con `rec_cm = k.LON_FWT.abs().idxmin()` (metodo `cm`), ed è scritto come `strftime('%Y-%m-%d')`.
- Il T_REC esiste internamente, ma nel file resta solo la data. È lo stesso criterio del nostro record primario (minimo |LON_FWT|).
- Dipolo: `ax_sharp = 0.75/np.pi*np.sum(br1*sc2)*ds*dph`, cioè (3/4π) ∬ B sin λ d(sin λ) dφ. È la formula del nostro `d_axial_bal_g` (`docs/CATALOGUE_DICTIONARY.md:39`) e della `Di` di ARISE.
- Bilanciamento: moltiplicativo e separato per le due polarità, con il flusso unsigned conservato.
- Tilt: `arctan2(arcsin(spos)−arcsin(sneg), sqrt(1−scen²)·(phneg−phpos))`. Il segno va fissato sul codice, non sul riassunto dell'estrattore.

**Controlli e riserve**
- **HARP.** Nei metadati Dataverse la colonna è chiamata «SHARP», senza dire esplicitamente che è l'HARPNUM. Lo è con ogni probabilità, perché le serie SHARP sono indicizzate per HARPNUM. Va verificato: per lo stesso numero devono coincidere il NOAA e la data con il nostro `T_REC` primario.
- **Componente del campo.** Il file su GitHub ha `magtype = los, method = cm`. L'intestazione di Dataverse non riporta `magtype`, ma l'articolo usa il campo in linea di vista. Il README avverte: «the two do not agree in the amount of magnetic flux». Noi usiamo B_r.
- **Mappatura delle coordinate.** Il README dice che il passaggio dalle coordinate CEA a latitudine e longitudine era solo approssimato «in the original version (with minor consequences)». La versione su Dataverse del 2020 è anteriore alla correzione, quindi posizioni e tilt contengono quell'approssimazione.
- **Il file su GitHub non è il catalogo.** Il `bmrsharps_evol.txt` del repository è un campione dal 1/7 al 1/9/2010 con 11 regioni. L'unico catalogo citabile è quello di Dataverse.
- **Trasporto (colonne 12–13).** Nell'intestazione `v0=0.015 km/s` è la velocità di picco, 15 m/s, che nell'articolo (§3.1) corrisponde a D_u = 0,041 km/s. Sono gli stessi parametri espressi in modo diverso. Il trasporto adottato è quello del ciclo 24 (350; 0,041), non quello di riferimento del progetto.
- **Letture non affidabili.** Due interrogazioni del file hanno dato risultati incoerenti fra loro: SHARP massimo 12230 contro ultimi valori 4906…4882, ultima data 2014-12-07, 184 righe con NOAA = 0. Il contenuto è stato probabilmente troncato dall'estrattore. Vanno ricontati su una copia locale.

### 1.2 Conversione di Dᵢ in efficienza per unità di flusso [nostro calcolo]

**Definizioni**
- Φ = flusso unsigned totale delle due polarità: il nostro `phi_mx`, la colonna 6 di Yeates, F₊ + |F₋| in ARISE.
- Φ̄ = flusso di una sola polarità = Φ/2 dopo il bilanciamento. Sia ARISE sia Yeates conservano il flusso unsigned nel bilanciamento.
- La nostra e_i = s_bl/Φ = H · d · cos λ · sin α, in cm.

**Bipolo.** Dᵢᴮ = (3/4πR²) Φ̄ Δλ cos λ, con Δλ = λ₊ − λ₋ in radianti e R·|Δλ| = d·|sin α|. Ne segue:

> **|e_i| = 8πR³ |Dᵢᴮ| / (3Φ) = 4πR³ |Dᵢᴮ| / (3Φ̄)**

La scheda ARISE scrive la formula con Φ̄. Il fattore 2 fra Φ̄ e Φ va reso esplicito, altrimenti si sbaglia la normalizzazione di un fattore 2.

**Mappa.** Con Dᵢ = (3/4πR²) ∫ B_r sin λ dA, per un bipolo ∫ B sin λ dA ≈ Φ̄ cos λ Δλ. Quindi e_i^mappa = σ · 8πR³ Dᵢ/(3Φ) (σ definito sotto). Le unità tornano: G·cm³/Mx = cm. Si usa lo stesso R del nostro `d_cm` (RSUN_REF).

**Segno [nostro calcolo, da verificare]**
- Dᵢ porta il segno assiale assoluto. Una regione normale (Hale e Joy) del ciclo c dà lo stesso segno di Dᵢ nei due emisferi.
- Chiamo questo segno σ_c, opposto alla polarità leading attesa al Nord nel ciclo c.
- La grandezza allineata è σ_c · Dᵢ. Non serve un segno di Hale separato: per una regione anti-Hale il segno dentro Dᵢ è già invertito.
- Serve invece l'attribuzione del ciclo, ambigua vicino al minimo: si usa la regola P1c oppure si escludono i casi `AMBIGUOUS`.
- **Test unitario richiesto:** il `sintilt` del dizionario è positivo «se la following è a nord della leading» (`CATALOGUE_DICTIONARY.md:33`), quindi non è allineato per emisfero. Sulle regioni normali di ciascun emisfero va controllato che il segno di σ_c·Dᵢ coincida con il segno di `s_bl`.

**Fattori di scala e altre differenze**
- Il fattore MDI/HMI di 1,36 si cancella nel rapporto Dᵢ/Φ. Per somme di Dᵢ fra cataloghi va applicato secondo il README v4.
- La componente (linea di vista contro B_r) e le soglie non si cancellano. ARISE fa crescere le regioni da 30 G; il nostro flusso è sopra 100 G. Il Φ di ARISE include più flusso diffuso, quindi e_i^ARISE risulta sistematicamente diversa dalla nostra anche con la stessa geometria. Conviene confrontare **ranghi e segni**, non uguaglianze.
- **D_f** (ARISE con λ_R = 6,44°; colonne 12–13 di Yeates) appartiene al trasporto e serve solo alla verifica della resa polare.
- **Dati in comune.** Tutte e tre le procedure usano gli stessi dati HMI: le sinottiche per ARISE, le SHARP CEA per Yeates e per noi. La concordanza verifica identificazione, maschere e bipolo, non l'indipendenza strumentale.

### 1.3 Pilota di abbinamento ARISE ↔ HARP, solo sui metadati (da pre-registrare, non eseguito)

**Separazione cieca dei dati**
- Lo script di abbinamento legge solo:
  - da ARISE: `CR`, `Label`, `Lat(whole)`, `Lon(whole)`;
  - dal nostro catalogo: `HARPNUM`, `T_REC`, `CR`, `lat_mean_deg`, `lon_mean_stony`, `key_CRLN_OBS`, `NOAA_AR`, `family_rank`, `first_seen_on_disk`.
- Non legge `Di`, `Df`, `Di_bmr`, `Df_bmr`, i flussi, le aree, le posizioni delle polarità, `s_bl`, `tilt` o `hale_sign`. Le posizioni delle polarità implicano il tilt e quindi l'efficienza.
- La tabella degli abbinamenti si congela con un hash SHA-256 prima di aprire qualsiasi altra colonna.

**Fase 0: calibrazione su Yeates.** Si applica lo stesso abbinatore per posizione fra Yeates (col. 3–5) e il nostro catalogo, poi si confronta il risultato con la chiave HARP vera. Si ottengono così i tassi di errore, ambiguità e mancato abbinamento della sola posizione. È un limite inferiore per ARISE, perché Yeates e noi segmentiamo entrambi su SHARP.

**Procedura**
1. **Longitudine di Carrington della HARP:** L = (`key_CRLN_OBS` + `lon_mean_stony`) mod 360. La latitudine è `lat_mean_deg`.
2. **Rotazione.** Candidati in ARISE con CR uguale al nostro `CR`. Si estende a CR ± 1 solo se L dista meno di 30° dal bordo della mappa (0/360), perché il record primario può distare fino a ±30° dal meridiano centrale, cioè circa ±2,3 giorni.
3. **Distanza.** Angolo di cerchio massimo fra i baricentri dell'intera regione: cos θ = sin φ₁ sin φ₂ + cos φ₁ cos φ₂ cos ΔL, con ΔL circolare, min(|ΔL|, 360 − |ΔL|). Quando la rotazione cambia, ΔL va riportato sulla stessa CR.
4. **Scelta uno-a-uno.** Assegnazione a costo minimo entro ogni gruppo di CR (algoritmo ungherese), con soglia di accettazione θ₁ ≤ θ_max. Valori proposti da fissare prima: θ_max = 4°, sensibilità 3° e 6°.
5. **Separazione dai secondi candidati.** Si richiede θ₂ − θ₁ ≥ 2° su entrambi i lati: il secondo ARISE più vicino alla HARP e la seconda HARP più vicina all'ARISE. Altrimenti la coppia è **ambigua**.
6. **Classi:** 1:1 netta; 1:1 ambigua; n:1, cioè più HARP entro θ_max da un solo ARISE (le fusioni di ARISE con dilatazione di 23 pixel); senza corrispondente da una parte o dall'altra. L'analisi principale usa solo le 1:1 nette. Le altre classi si riportano come conteggi.
7. **Stadio evolutivo, solo metadati.**
   - Per ogni coppia si annotano `family_rank`, `first_seen_on_disk` e la distanza in giorni dal primo record della HARP.
   - Per ogni ARISE si annota se la regione nella CR precedente o successiva compare in `database_allARs.xlsx` ma non in `database_remove_repeat_ARs.xlsx`, cioè un passaggio rimosso come ripetizione o come «non completamente emersa».
   - Si confrontano le distribuzioni di `family_rank` fra coppie nette e HARP senza corrispondente. ARISE tiene il passaggio a flusso pieno, mentre la nostra HARP primaria può essere il primo passaggio: ci si aspetta un eccesso di HARP con rango 0 non abbinate.
8. **Perimetro.** CR 2106–2303, perché ARISE manca dal 2304 al 2309. Per sottogruppi: emisfero e fase (salita del 24, declino del 24, salita del 25).
9. **Dopo il congelamento.** Si aprono flussi, Dᵢ e Dᵢᴮ. Si calcolano concordanza di rango (Spearman) e di segno fra e_i^ARISE (bipolo e mappa, §1.2) e la nostra e_i, con un bootstrap a blocchi per CR. Si fa lo stesso con Yeates usando la chiave HARP.
10. **Esito.** Il pilota misura solo la robustezza dell'identificazione. Una risposta ε «ARISE» per cella, da usare in R1/C2, richiede un protocollo a parte.

---

## 2. Gao 2023 (Sol. Phys. 298, 21; DOI 10.1007/s11207-023-02117-6)

### 2.1 Che cosa ho letto, e come
- **OpenAlex:** `is_oa: false`, `oa_status: closed`, nessuna copia in archivi aperti. Nessuna versione su arXiv.
- **Pagina Springer:** letta con l'estrattore da questa rete. L'estrattore dice che il corpo del testo era visibile, verosimilmente grazie all'accesso istituzionale.
- **Non ho visto né il PDF né le figure come immagini.** Tutti i dati qui sotto sono quindi [estrattore].
- Ho escluso una copia ospitata su un server di gruppo terzo (sun10.bao.ac.cn, che ospita un altro lavoro di Gao) perché la sua liceità non è chiara.

### 2.2 Che cosa risulta

**Dati.** «The online DPD catalog provides a nearly continuous time series from 1974 to 2013». Gruppi entro 60° dal meridiano centrale; vincolo di separazione S > 2,5°.

**Fasi**
- Grad(t) = (Num(t+1) − Num(t−1))/2, con t in anni.
- «The maximum phase is between the years when the maximum and minimum gradients occur exclusively».
- Anni secondo l'estrattore:

| Ciclo | Salita | Massimo | Declino |
|---|---|---|---|
| 21 | 1974–77 | 1979–82 | 1984–88 |
| 22 | 1985–88 | 1989–92 | 1993–97 |
| 23 | 1996–2000 | 1999–2002 | 2004–11 |

**Il gradiente entra solo nella definizione delle fasi.** Non è una covariata, non c'è regressione del tilt su Grad e non c'è confronto a parità d'ampiezza. Le uniche regressioni sono del tilt medio annuo e di ⟨|α|⟩ sul tempo (conclusioni 2–4).

**Figure** (didascalie [estrattore]; 8 figure, 2 tabelle)
- Fig. 1: diagramma tempo–latitudine, con i cicli assegnati per colore.
- Fig. 2: numero annuo di gruppi con le fasi marcate.
- Fig. 3: diagramma tempo–tilt di tutti i gruppi e dei gruppi con S > 2,5°.
- Fig. 4–6: medie annue del tilt e di |α|, con la latitudine sull'asse destro.
- **Fig. 7:** «absolute values of tilt angles averaged over 5° latitude bins versus latitude during the rising, maximum, and declining phases».
- Fig. 8: confronto fra cicli nella fase di massimo.

**Fig. 7 e conclusione 5**
- Esiste un **confronto fra fasi a latitudine fissata**, con fasce di 5°.
- Cicli 21–22: a parità di fascia, |α| nel declino è «in most cases» più basso che al massimo. Con S > 2,5° è «all significantly» più basso, benché non sia riportato alcun test formale.
- Ciclo 23: più alto (tutti i gruppi) o confrontabile (S > 2,5°).
- **Il verso dell'effetto si inverte fra i cicli.**

### 2.3 Incoerenze nei dati estratti: non citare senza il PDF
1. **Anni delle fasi.**
   - La salita del ciclo 23 (1996–2000) si sovrappone al massimo (1999–2002).
   - Nel ciclo 21 restano esclusi gli anni di confine 1978 e 1983, coerenti con «exclusively». Nel ciclo 22 nessun anno resta escluso.
   - Almeno una delle due letture è sbagliata.
2. **Tabella 1 contro tabella 2 [nostro calcolo].** Per una grandezza non negativa vale P(|α| ≥ 30°) ≤ ⟨|α|⟩/30° (disuguaglianza di Markov). Con la frazione estratta di 76% e un ⟨|α|⟩ di 22,86° (ciclo 21, massimo), il limite è 76,2%: servirebbe una distribuzione quasi tutta a 0° oppure oltre 30°, cosa irrealistica.
   - I rapporti declino/massimo di tab. 1 riproducono invece la conclusione 1: 61/76 ≈ 0,80 e 56/70 = 0,80; con S > 2,5° 29/48 ≈ 0,60 e 30/50 = 0,60; nel ciclo 23 68/61 ≈ 1,11.
   - Quindi o la soglia di 30° o l'etichetta della tabella è riportata male.
3. Le differenze declino − massimo di tab. 2 (−2,0°, −2,0°, +0,7° per tutti i gruppi) non controllano la latitudine. Nel declino la latitudine è più bassa e il tilt di Joy più piccolo, come osservano Li & Ulrich 2012.

### 2.4 Per la seconda formula [nostro calcolo]
- La fase «massimo» ha T alto e |Ṫ| medio basso. Le fasce di confine hanno |Ṫ| massimo, salita e declino hanno T più basso.
- Il confronto della Fig. 7 controlla quindi la latitudine, ma non T né |Ṫ| separatamente.
- La grandezza |α| mescola tilt medio e dispersione, e il catalogo DPD non dà le polarità magnetiche, quindi niente segno di Hale.
- **Isola Ṫ a T fissato? No.** Il risultato utile è un altro: entro le fasce di latitudine la differenza fra fasi cambia segno fra i cicli. È coerente con nessun effetto di fase sistematico, come in Li & Ulrich 2012, ma senza un limite numerico.

---

## 3. Petrie 2012 e altre lacune

### 3.1 Aggiunta alla scheda 1204.1048
- **La derivata del campo polare non è la nostra Ṫ.** In Petrie la catena proxy sorgente → flussi ad alta latitudine → dB_polo/dt mette in relazione una sorgente con il **tasso di variazione della risposta**, cioè con il trasporto. In un modello a un solo compartimento, dB_polo/dt ≈ Σ sorgenti trasportate − B_polo/τ_dec.
- La nostra Ṫ è invece la derivata del **predittore toroidale**.
- Una buona correlazione fra il proxy e dB_polo/dt (r ≈ 0,80–0,87) è perciò compatibile con ε = f(T) senza alcun termine in Ṫ. Non sostiene né smentisce la forma (2).
- Rientra nella verifica della resa polare. Si aggiunge che Petrie non esplora ritardi, mentre il trasporto richiede 1–2 anni.

### 3.2 Lacune fra le schede del 9 e del 14 dicembre

| Voce | Stato | Esito per la seconda formula |
|---|---|---|
| Howard, Sivaraman & Gupta 2000, Sol. Phys. 196, 333–348 (DOI 10.1023/A:1005288227384; metadati Crossref) [estratto] | Prima solo «non letto». L'estratto dice che la rotazione dell'asse varia «systematically with the growth or decay rates of the groups», più rapida nei gruppi in crescita | È un **tasso del singolo gruppo**, come Kosovichev & Stenflo 2008, non la Ṫ emisferica. Giustifica il controllo dell'età, non la forma (2). Abstract da confermare |
| Gao 2023 nella tab. 1.1 del documento | Assente | Va aggiunta una riga. Testo proposto: «Gao 2023 (DPD, cicli 21–23): fasi dal gradiente annuo del numero di gruppi; Fig. 7 \|α\| per fasce di 5° e per fase; declino < massimo nei cicli 21–22, > o ≈ nel 23. No: nessun controllo d'ampiezza; \|α\| senza segno di Hale [estrattore]» |
| Scheda ARISE, «un magnetogramma per SHARP, 3 maggio 2010 – 5 aprile 2020» | Vale per la tab. 1 dell'articolo | Aggiungere: file Dataverse senza T_REC (solo la data), linea di vista, mappatura CEA approssimata, colonne 12–13 = trasporto (350 km²/s; 15 m/s) |
| Scheda ARISE, «Δλ cos λ = Dᵢ_bmr·4πR²/(3Φ̄)» | Corretta con Φ̄ | Esplicitare Φ = 2Φ̄ (§1.2) |
| Howard 1991; Zharkova & Zharkov 2008 (solo estratto); Sivaraman 1999 (solo abstract); Chang 2025 | Invariato | Priorità bassa: confronti per fase o regione, nessun controllo d'ampiezza atteso |

---

## 4. Priorità di verifica

1. **Gao 2023 sul PDF.** Accesso istituzionale INAF o richiesta all'autore. Controllare gli anni delle fasi, l'etichetta e la soglia della tab. 1 (incoerenza di Markov), le figure 7–8 viste come immagini e il numero di gruppi per fase.
2. **Copia locale di `bmrsharps_evol.txt`** (Dataverse, id 4008403), poi un controllo che legge solo metadati:
   - numero di righe (1090);
   - intervallo e unicità dei numeri SHARP;
   - righe con NOAA = 0;
   - concordanza di SHARP con HARPNUM, del NOAA e della data con il nostro `T_REC` primario.
3. **Test di segno** di σ_c·Dᵢ contro `s_bl` sulle regioni normali, per ogni emisfero (§1.2), prima di qualsiasi confronto fra le efficienze.
4. **Pre-registrare il pilota** del §1.3 (θ_max, margine, CR ± 1, classi, hash della tabella), con la calibrazione su Yeates come fase 0.
5. **Sul codice ARISE v4** (`ARparameters.py`): convenzione delle longitudini (Carrington 0–360 della sinottica) e segno di `Flux(neg)`.

## Fonti consultate

- Locali: `reviews/NOTE_CODEX/CONSEGNA_CODEX_A_CLAUDE_20261214.md`; `docs/EQ8_LITERATURE_RATE_DEPENDENCE_20261214.md`; `docs/CATALOGUE_DICTIONARY.md`; schede `literature/NOTE_LETTURA_20261214/{WangJiangLuo_ARISE_v4, Gao2023, 1204.1048}.md` e l'elenco delle altre; `literature/NOTE_LETTURA_20261209/{2008.03203, INDICE}.md`.
- [Dataverse, Yeates 2020, DOI 10.7910/DVN/1Z7YMT (API)](https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/1Z7YMT) e il file `bmrsharps_evol.txt` (id 4008403, tramite il rinvio S3 di Dataverse)
- [sharps-bmrs: README](https://raw.githubusercontent.com/antyeates1983/sharps-bmrs/master/README.md), [sharptools.py](https://raw.githubusercontent.com/antyeates1983/sharps-bmrs/master/sharptools.py), [bmrsharps_evol.txt su GitHub (campione 2010)](https://raw.githubusercontent.com/antyeates1983/sharps-bmrs/master/bmrsharps_evol.txt), [elenco dei file](https://api.github.com/repos/antyeates1983/sharps-bmrs/contents/)
- [Gao 2023, pagina Springer](https://link.springer.com/article/10.1007/s11207-023-02117-6) [estrattore]; [OpenAlex](https://api.openalex.org/works/doi:10.1007/s11207-023-02117-6)
- [Crossref, Howard, Sivaraman & Gupta 2000](https://api.crossref.org/works/10.1023/A:1005288227384); abstract dall'estratto di ricerca

ARISE v4.0 (DOI 10.5281/zenodo.18830004) non è stato riletto oggi: i dati vengono dalla scheda del 14/12.
