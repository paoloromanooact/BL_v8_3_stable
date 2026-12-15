# Equazione (8), passo E — forma 2 e τ su tre cicli (23–25) con ARISE su MDI + HMI (preparazione)

Congelato il 15/12/2026 (notte) per E-a con l'emendamento E-a2 (via di Gianluca: «via. fai tutto in coda, quando finisce uno avvi l altro»); le sezioni di E-b restano soggette al congelamento di E-b. Bozza di Claude, 15/12/2026; settima versione dopo le revisioni di Codex (protocollo: MODIFICO, punti recepiti; codice E-a: ACCETTO; E-b: MODIFICO del 15/12 sera recepito nei §§ 3–4). Approvazione di Gianluca (15/12): «sì, prepara E con
MDI tramite ARISE». Programma: `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 5 (Codex: preparazione in parallelo a B e C; fit
dopo D, con il via di Gianluca). Voce della nota: eq. (8) forma 2 e τ (eq. 2, 4, 17); § 8.1 (cataloghi BMR da
magnetogrammi HMI/MDI).

## 0. Perché, e che cosa è cieco

- **Perché.** Con il solo HMI τ non è identificabile (≤ 6% delle repliche anche a δ = 30%). Tre cicli danno più fasi di
  salita e declino, quindi più variazione di Ṫ a pari T. Il guadagno va misurato prima del fit (E-b).
- **Risposta.** eᵢ di ARISE (mappa), confermata su HMI da E1 (ρ 0,90 con la nostra eᵢ, nessuna dipendenza da |Ṫ| o T).
- **Cecità.** I valori ARISE dell'era MDI (CR 1909–2096) non sono mai stati analizzati: E1 li ha letti in memoria ma ha
  usato solo le coppie HMI. La relazione fra eᵢ ARISE e (T, Ṫ) non è stata guardata in nessuna era. Per l'era HMI la
  cecità è solo formale, perché la nostra eᵢ (ρ 0,90 con ARISE) è già stata fittata: il combinato a tre cicli è quindi
  **parzialmente informato**. Il fit di E si riporta due volte: tre cicli (primario) e sola era MDI (cieca). Il 15/12 è
  stata vista una sola riga di valori MDI (CR 1909, prima riga del file, durante la lettura delle intestazioni); la si
  documenta. Prima di E-c nessun valore dell'era MDI si apre.

## 1. Fasi

| Fase | Contenuto | Tocca la risposta? | Quando |
|---|---|---|---|
| **E-a** | Predittori: T e Ṫ dalle sinottiche MDI e HMI con la stessa definizione, raccordo sulla sovrapposizione | no | 16/12, pilota breve |
| **E-b** | Studio di potenza su τ con il disegno a tre cicli e confronto con il solo HMI, generatore senza risposte osservate | no | notte 16→17/12 |
| **E-c** | Controllo di omogeneità della risposta al cambio MDI → HMI (CR 2097), definito prima | sì, solo come controllo | con il congelamento di E |
| **E-d** | Fit: un solo fit, dopo D, con il via di Gianluca | sì | dopo D |

Questo documento congela E-a ed E-b; E-c ed E-d avranno il loro testo prima di toccare la risposta.

## 2. E-a: T e Ṫ su MDI e HMI senza SSN

- **Mappe.** MDI: `mdi.synoptic_mr_polfil_96m.{CR}.Br_polfil.fits`, CR 1909–2104 (193 file locali; lacuna 1938–1940 per
  la perdita di SOHO). HMI: `hmi.Synoptic_Mr.{CR}.fits` (le stesse del proxy HMI attuale). Griglia CEA 1440 × 3600 in
  entrambe. ARISE usa `mdi.synoptic_Mr_96m`: le copie «polfil» riempiono solo sopra LAT0 = 60° (parola chiave di ogni
  mappa, verificata nello script insieme all'impronta dell'audit MDI), quindi fra 0° e 40° coincidono con le Mr; nessuno
  scaricamento. Copertura (metadati dell'audit, fascia aggregata |λ| ≤ 45°): 179 mappe MDI su 193 hanno almeno il 95% di pixel
  finiti; le esclusioni effettive si determinano nella corsa, nella fascia 0–40° di ciascun emisfero; le altre (1909–1910, 1937, 1941, 1944–1946, 1986, 2004–2005, 2011, 2015, 2052, 2086) cadono per la regola
  del 95% e interrompono le finestre SG, come le lacune HMI.
- **Proxy integrale** per emisfero (lo stesso del ramo `unmasked` di `eq8_hmi_mask.py`): A = Σ|B|·1[|B| ≥ B_min] / N_pixel
  della fascia 0–40°, con le stesse regole di copertura. Niente maschera SHARP (non esiste per MDI): il primario di E è
  quindi l'integrale anche nell'era HMI.
- **Raccordo MDI → HMI (riferimento esterno ai dati):** fattore di ARISE, B_HMI = B_MDI / 1,36. ARISE lo documenta per
  flusso, Bmax e dipolo delle regioni rilevate (README, «HMI × 1,36»), non per un proxy integrale: va quindi verificato.
  B_min = 50 G su HMI e 68 G su MDI; A_MDI,HMI = A_MDI / 1,36. Al denominatore solo i pixel finiti della fascia, come ora.
- **Controllo del raccordo** sulle 8 CR comuni (2097–2104), per emisfero: rapporto A_MDI,HMI / A_HMI (superato se la
  mediana dei 16 rapporti sta fra 0,85 e 1,15 e nessun rapporto esce da 0,7–1,3) e **errore indotto su Ṫ**. Le 8 CR comuni
  danno al più 2 centri SG validi per emisfero (CR 2100 e 2101), cioè al più 4 confronti. Metrica: |Ṫ_MDI,HMI − Ṫ_HMI| /
  s_Ṫ, con s_Ṫ la deviazione standard di Ṫ (w = 7) dell'era HMI, Nord e Sud insieme. Superato se tutti i confronti
  disponibili sono ≤ 0,25 e ce ne sono almeno 2. Con meno di 2 confronti validi, o se un criterio fallisce, E si ferma
  per un emendamento; il fattore stimato sulla sovrapposizione resta solo una sensibilità.
- **Serie:** MDI per CR ≤ 2096, HMI per CR ≥ 2097. T = √A (variante A): la radice si prende prima del filtro, poi
  Savitzky–Golay a 7 CR per T e Ṫ, come nel proxy HMI. Ogni finestra SG sta **interamente nello stesso strumento e senza
  lacune**: niente valori nelle 3 CR a ridosso della lacuna 1938–1940 e del cambio MDI → HMI (sensibilità: finestre che
  attraversano il cambio, con il raccordo).
- **Ere scelte prima del filtro:** MDI per CR ≤ 2096, HMI per CR ≥ 2097, poi Savitzky–Golay entro ciascuno strumento. Il
  confronto di Ṫ usa solo finestre interamente dentro le CR 2097–2104; s_Ṫ è la deviazione standard di Ṫ nell'era HMI
  della serie primaria. Il controllo d'ampiezza richiede tutti i 16 rapporti finiti.
- **Requisiti per pubblicare i predittori:** la parte HMI riproduce esattamente il proxy «unmasked» congelato (chiavi
  univoche, stesse celle valide, stessi valori dopo la scrittura in CSV) e il raccordo è superato. Altrimenti si scrivono
  solo i controlli e E si ferma per un emendamento. Una mappa MDI dell'audit mancante blocca la corsa.
- **Prodotto:** `results/EQ8_E/PREDICTORS_MDI_HMI.csv` (CR, emisfero, strumento, A, T, Ṫ, stato).

## 3. E-b: disegno e potenza su τ (solo metadati e predittori)

### 3.1 Campione, date, ciclo

- **Lettura:** da `database_remove_repeat_ARs.xlsx` solo le colonne A, B, G, H, K, L (CR, Label, Lat(whole), Lon(whole),
  Flux(pos), Flux(neg)); niente Dᵢ, D_f né posizioni delle polarità. CR 1909–2303.
- **Data:** X = CR + 1 − Lon/360 (passaggio al meridiano centrale), JD = 2 398 140,2270 + 27,2752316·X (costanti del
  runner), convertito in data civile UTC senza arrotondare. X è anche la posizione frazionaria dei predittori. Il **CR del
  catalogo** resta quello di strumento, celle e blocchi. Si escludono le regioni con data < 1996-08-01 (minimo adottato nel
  progetto).
- **Ciclo:** regola P1/P1c rifatta sulle sole |Lat(whole)| ARISE (`gmm2`, `merge_small` con gruppi < 15 regioni, criteri
  P1c di `python/sharpbl/cycle_boundary.py`), con semestri di calendario nelle finestre 23/24 = [2006-07-01, 2010-07-01) e
  24/25 = [2017-01-01, 2022-01-01). Nei gruppi bimodali decide p_nuovo ≥ 0,5 e si escludono le regioni con
  0,2 < p_nuovo < 0,8 (`AMBIGUOUS`); nei gruppi unimodali e fuori finestra decide la data, con cambi al 2008-12-01 e al
  2019-12-01. σ₂₃ = −1, σ₂₄ = +1, σ₂₅ = −1 (la colonna con segno del runner vale +1 solo per il ciclo 24).
- **Pesi:** Φ_A = Flux(pos) + |Flux(neg)|, sulla scala HMI (Φ_MDI / 1,36 per CR ≤ 2096); peso di regione Φ_A / media.
- **Predittori:** dalle serie di E-a con l'emendamento E-a2 (proxy senza soglia, k = 1,367; `PREDICTORS_MDI_HMI.csv`): T₇ e Ṫ₇ sono le colonne T e Ṫ di E-a (SG entro uno
  strumento, senza lacune); ritardi T_ℓ (ℓ = 0–6) dalla serie dei T₇ di E-a, medie di memoria M_κ (κ = 1, 2, 3, 5, 8, causali
  come nel runner) dalla serie di T = √A grezza di E-a. **Attraverso il cambio di strumento (EB_R3, punto 2):** ritardi e
  memorie possono attingere all'era precedente, perché la serie è raccordata (E-a2, k fisso); ogni T₇ resta calcolato entro
  un solo strumento; le lacune interrompono ritardi e memorie come nel runner; posizione X con l'interpolazione del runner fra centri CR adiacenti
  validi. Lo script verifica che le colonne T₀ e R₇ ai centri CR coincidano con T e Ṫ di E-a.
- **Campione comune:** regioni con ciclo assegnato e tutti i predittori finiti (ritardi M3 e memorie M5 compresi). Il disegno
  «solo HMI» è il sottoinsieme con CR ≥ 2097 dello stesso campione, con gli stessi predittori.
- **Livelli:** R1 (regione) primario. C2: celle CR × emisfero con ≥ 3 regioni del campione comune; ciclo della cella =
  quello con il Φ_A totale maggiore fra le sue regioni (parità: il più vecchio); risposta media pesata per Φ_A; C2 si esegue
  in un disegno solo se ha almeno 100 celle, altrimenti si riporta «C2 non eseguito».
- **Modelli e procedura:** quelli del runner congelato (M0–M5, M2b, Mχ, eq. 18–19, griglia di τ, blocchi di 12 CR con
  origine 2100 e guardia), con composizione: intercette ciclo × emisfero (6; nel solo HMI quelle presenti), pendenze di Joy
  per ciclo ((|λ| − 15) per ciclo, 3), log Φ_A; niente età (non c'è in ARISE).
- **Riferimento unico delle verità:** `reference()` del runner (T_med, q₁, q₃ delle medie di cella) sul campione comune a tre
  cicli, usato per a₁ e per i τ veri in entrambi i disegni. Prima delle repliche lo script verifica che tutti i τ veri siano
  finiti e dentro la griglia (0–3000 d).

### 3.2 Generatore primario (senza risposte osservate)

- **Media sintetica** (Codex: ACCETTO): μ₀ᵢ = b₀ + b_J(|λᵢ| − 15) + b_Φ log(Φ̃ᵢ/Φ_med), con i coefficienti del numeratore di un
  M1 pooled sul nostro R1 HMI (intercetta, Joy comune, log-flusso, senza età), pesato come nel runner, e Φ_med = mediana del
  Φ del nostro R1. Φ̃ᵢ è il Φ_A ARISE tradotto nel nostro Φ per quantili entro la stessa era (stesso quantile della
  distribuzione di Φ_A nell'era della regione ↔ quantile della distribuzione del nostro Φ). Risposta simulata
  yᵢ = μ₀ᵢ / D_K,i + σ(Φ̃ᵢ) εᵢ + u_h(i),CR(i), in Mm, con εᵢ normali standard indipendenti.
  **Mappa per quantili (EB_R3, punto 1):** distribuzioni di riferimento = Φ_A delle regioni del campione comune nella
  stessa era (MDI o HMI) e Φ del nostro R1 (campione comune integrale); quantile empirico di Φ_A con ranghi medi per i pari
  merito, (rango − 0,5)/n; Φ̃ = quantile del nostro Φ per interpolazione lineare (`numpy.quantile`, metodo «linear»).
- **(i) Rumore regionale** σ(Φ) = s₀ (Φ/Φ_med)^q, dai residui con segno del fit M1 pesato sul nostro R1 (composizione
  del runner HMI). Contrasti entro cella con base di Helmert L_c (n_c − 1 righe ortonormali, L_c 1 = 0) per ogni cella
  CR × emisfero con n_c ≥ 2; L = somma diretta. Contrasti d'errore K = U L, con le righe di U base ortonormale del nucleo di
  (L X)ᵀ, X il Jacobiano di M1 sulla scala della risposta rispetto a composizione e ampiezza al fit pesato; z = K r,
  V_q = K Σ_q Kᵀ, Σ_q = diag (Φᵢ/Φ_med)^{2q}, Var(z) = s₀² V_q. Per q = −1, −0,99, …, 0,5 verosimiglianza profilata con
  ŝ₀²(q) = zᵀ V_q⁻¹ z / rango(K); si sceglie il massimo (parità: q minore). Controllo descrittivo: q ≈ metà della pendenza di
  log εᵢ² su log Φᵢ.
- **(ii) Componente di cella:** AR(1) stazionario per emisfero sulla griglia CR completa (comprese le CR senza regioni),
  varianza v (Mm²) e coefficiente φ. Taratura sulle regioni ARISE dell'era HMI del campione comune, con la **verità M1**
  (a₁ del riferimento) e, per ogni replica, rifit M1 e statistiche di adeguatezza del runner (sd delle medie di cella dei
  residui, pesate per flusso; AR(1) medio fra CR consecutive): bersagli 13,9 Mm (±2%, cioè ±0,278) e 0,16 (±0,02). Per ogni
  φ = 0, 0,02, …, 0,6, con gli stessi 200 vettori di innovazioni per tutti i candidati: si valutano v = 0 e v = 400 Mm²; se
  racchiudono il bersaglio della sd (media sulle 200 repliche), dieci passi di bisezione. Se nessun punto valutato soddisfa
  entrambe le tolleranze, si valutano tutti gli interi v dentro la fascia ±2% della sd delimitata dai punti valutati; se la
  bisezione non parte (v = 0 e v = 400 non racchiudono il bersaglio) e nessun estremo soddisfa entrambe le tolleranze, si
  valutano tutti gli interi v da 0 a 400 (EB_R3, punto 3). Se
  in qualunque fase la sd media non cresce con v sui punti valutati (inversione), per quel φ si usa solo la griglia di
  riserva v = 0, 10, …, 400. Fra tutti i candidati ammissibili (entrambe le tolleranze) si sceglie il minimo di
  ((sd − 13,9)/0,278)² + ((AR1 − 0,16)/0,02)², parità per φ minore e poi v minore. Se nessuno, E-b si ferma per un
  emendamento. Se v = 0 dà già una sd sopra la fascia, il rumore regionale da solo eccede il bersaglio: E-b si ferma.

### 3.3 Verità, repliche, soglie

- **Verità**, identiche nei due disegni: nulle M0, M1, M3 ℓ = 3, M5 κ = 3, 8; M2 a δ = 5, 10, 20, 30% con τ dalla formula
  del runner (a₁ = 10% al T mediano).
- **Repliche:** 200 di calibrazione + 200 di verifica per ciascuna delle nove verità, generate sul campione a tre cicli;
  il solo HMI seleziona le stesse righe HMI della stessa replica. Estrazioni regionali indicizzate per (CR, Label) e di
  cella per (CR, emisfero) prima di selezionare righe o aggregare; le nove verità usano le stesse estrazioni di una replica.
- **Soglie, per disegno e livello**, dalle repliche di calibrazione: rilevazione = massimo dei cinque quantili nulli al 95%
  (`higher`, pavimento 10⁻⁸, superamento stretto); forma 2, s₀, previsione 1 ed eq. 19 come nel runner; profilo di τ =
  quantile al 95% di `tau_true_profile` riunendo le quattro verità M2 (τ vero valutato anche fra nodi, rispetto allo stesso
  minimo della griglia); margini, una soglia per δ = m con la regola della tappa A e M1 come riferimento a δ = 0.
- **Uscite:** per ogni disegno, livello e configurazione: rilevazione, τ identificato (definizione della tappa A),
  rilevazione con τ identificato, copertura, margini dichiarabili, con intervalli di Wilson al 95%.

### 3.4 Sensibilità

- **Obbligatorie** (200 verifiche per verità, per disegno e per configurazione, soglie del primario corrispondente):
  rumore ×2 (entrambe le deviazioni standard), φ = 0,4 a v fisso (quello del primario), e quattro salti strumentali
  y′ = s·y + b per le regioni con CR ≥ 2097, (s, b) ∈ {0,9; 1,1} × {−1; +1} Mm.
- **Descrittive** (stesse repliche, solo riportate): rumore ×0,5; φ = 0 a v fisso; errore dei predittori, AR(1) aggiunto
  ad A (G) prima della radice, (sd, φ) = (1,6; 0,5) nell'era MDI e (0,5; 0,25) nell'era HMI (valori «high» e «low» della
  tappa A): y si genera sui predittori puliti e si perturbano solo quelli del fit, con T = √max(A + η, 0), lacune
  preservate e T, Ṫ, ritardi e memorie ricalcolati con le regole di E-a (EB_R3, punto 2); selezione per flusso: in entrambe le ere solo le
  regioni con Φ_A ≥ max(q₀₅ MDI, q₀₅ HMI) dei Φ_A del campione comune; generatore da letteratura della tappa A (Joy
  γ₀ = 30°, dispersione del tilt di Nogueira et al. 2026, anti-Hale 8,5%, componente di cella del runner), con dᵢ = mediana
  di d del nostro catalogo HMI per classe di quantile di Φ (20 classi); Φ̃ᵢ (stessa mappa per quantili del primario) fissa
  sia la dispersione del tilt sia la classe di d (EB_R3, punto 1); nessuna posizione delle polarità ARISE.

### 3.5 Controlli e regola per proseguire verso E-d

- **Falsi positivi:** per ogni nulla, limite superiore Wilson 95% della rilevazione ≤ 10%. **Copertura:** per ogni verità
  M2, fra le repliche con τ identificato, il τ vero dentro l'insieme riportato con limite inferiore Wilson ≥ 80%; con zero
  repliche identificate la copertura è «non verificata».
- I due controlli devono valere nel **R1 a tre cicli**, nel primario e in tutte le configurazioni obbligatorie.
- **Regola:** il limite inferiore Wilson 95% della probabilità di rilevazione con τ identificato a δ = 20%, nel primario
  R1 a tre cicli, deve superare strettamente il 50%, con i controlli verificati. Altrimenti E si chiude con «potenza
  insufficiente nelle condizioni simulate». Solo HMI e C2 servono al confronto.
- **Leva (solo predittori):** per i due disegni, dispersione di Ṫ entro classi di T e correlazione fra T² e Ṫ² entro
  ciclo × emisfero.

## 4. Semi, codice, prodotti

- Semi `37_520_000–37_599_999`, default_rng(37_520_000 + 100·k): k = r (r = 0–199) taratura di v e φ, con gli stessi 200
  vettori per tutti i candidati; k = 200 + r calibrazione delle soglie; k = 400 + r verifica del primario e delle
  sensibilità, appaiata per replica; k = 600–799 riserva. Da registrare al congelamento (verificati liberi il 15/12).
- Script: `scripts/eq8_e_predictors.py` (E-a) e `scripts/eq8_e_power.py` (E-b), con selftest sintetici; prodotti in
  `results/EQ8_E/`.

## 5. E-c: omogeneità della risposta al cambio di strumento (da congelare prima di aprire valori MDI)

ARISE non ha sovrapposizione fra strumenti. Si rieseguono entrambi i cataloghi sulle CR 2097–2104 con il codice ARISE e i
**parametri nativi** di ciascuno strumento (MDI sulle mappe MDI, HMI sulle mappe HMI), forzando lo stesso strumento anche
per le CR ±1 usate nella rimozione delle ricomparse. Si abbinano le regioni con l'abbinatore di P0 e si confronta per le
stesse regioni l'eᵢ MDI con quella HMI. Da fissare prima: abbinamento, tolleranze su eᵢ (scala e spostamento), quota
massima di regioni senza coppia. È il controllo della risposta che manca al raccordo dei predittori.

## 6. Decisioni dalla revisione di Codex (15/12)

1. Raccordo: 1,36 come riferimento esterno, verificato su proxy integrale e Ṫ nelle 8 CR comuni.
2. Generatore: parametrico primario ancorato a C1 HMI; tappa A, salti strumentali, errore dei predittori e selezione per
   flusso come sensibilità.
3. Proseguimento: limite inferiore Wilson della rilevazione con τ identificato > 50% a δ = 20%.
4. E-c con il confronto appaiato sulle CR comuni, definito prima.
