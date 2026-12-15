# Equazione (8), passo E — forma 2 e τ su tre cicli (23–25) con ARISE su MDI + HMI (preparazione)

Bozza di Claude, 15/12/2026, non congelata; sesta versione dopo cinque revisioni di Codex (MODIFICO ×5, punti recepiti; E-a ACCETTO). Approvazione di Gianluca (15/12): «sì, prepara E con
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

- **Campione:** regioni di `database_remove_repeat_ARs.xlsx`, CR 1909–2303. Da ARISE si leggono solo CR, Label, Lat(whole),
  Lon(whole) e i flussi (per pesi e rumore); niente Dᵢ, D_f né posizioni delle polarità.
- **Ciclo:** regola P1/P1c (`python/sharpbl/cycle_boundary.py`) applicata a |Lat(whole)| per gruppi semestrali, estesa
  alla sovrapposizione 23/24. Da congelare prima: la conversione da CR e longitudine di ARISE a data (istante del passaggio
  al meridiano centrale, X = CR + 1 − Lon/360, con le costanti CR del runner), la finestra 23/24 (gruppi semestrali da
  2006-07 a 2010-07) e il ripiego alla data nei semestri unimodali (come P1c). `AMBIGUOUS` esclusi. σ₂₃ = −1, σ₂₄ = +1,
  σ₂₅ = −1; σ₂₃ si collauda con bipoli sintetici nei due emisferi, come in E1. La composizione del runner, codificata per i
  cicli 24–25, va estesa al 23 (intercette e pendenze di Joy).
- **Pesi:** Φ_A = Flux(pos) + |Flux(neg)|, sulla scala HMI (Φ_MDI / 1,36).
- **Modelli e procedura:** quelli del runner congelato (M0–M5, M2b, Mχ, griglia di τ, blocchi di 12 CR con guardia), con
  composizione: intercette ciclo × emisfero (6), pendenze di Joy per ciclo (3), log Φ; niente età (non c'è in ARISE).
  Livello regione (R1) primario; celle CR × emisfero con ≥ 3 regioni come replica (C2), se abbastanza numerose.
- **Riferimento unico delle verità:** T_med, q₁ e q₃ del predittore integrale sul campione ARISE a tre cicli, usati per
  generare gli stessi a e τ (formula del runner) in entrambi i disegni. Il disegno «solo HMI» è il sottoinsieme dell'era
  HMI dello stesso campione, con gli stessi predittori integrali.
- **Generatore primario (senza risposte osservate):** parametrico, ancorato all'HMI di C1. Rumore di regione con
  deviazione standard funzione di Φ e componente comune di cella AR(1), **calibrati insieme** così che la dispersione delle
  medie di cella dei residui (13,9 in R1, che include già il rumore regionale mediato) e l'AR(1) di cella (0,16) siano
  riprodotti sulle regioni ARISE dell'era HMI. Calibrazione in due passi:
  (i) **rumore regionale**, dai residui regionali con segno del fit M1 sul nostro R1: εᵢ = rᵢ − r̄_c(i) (scarto dalla media
  pesata per Φ della cella). σ(Φ) = s₀ (Φ/Φ_med)^q. q e s₀ si stimano per massima verosimiglianza gaussiana sui contrasti
  entro cella, tenendo conto dei pesi di flusso e dell'eteroschedasticità (la covarianza dei contrasti di una cella è
  (I − 1wᵀ/Σw) Σ (I − 1wᵀ/Σw)ᵀ, con Σ = diag σ(Φᵢ)²), non con la correzione n_c/(n_c − 1), valida solo nel caso
  equiponderato e omoschedastico. **Base a rango pieno:** per ogni cella con n_c ≥ 2 una matrice di Helmert L_c, con
  n_c − 1 righe ortonormali e L_c 1 = 0; L è la loro somma diretta (rango Σ(n_c − 1)). Poiché L 1 = 0 per cella, la
  componente comune di cella si elide prima del fit. **Stima di M1 sugli stessi dati** (Codex, 15/12): dopo il fit,
  L(I − H)Z ≠ 0 in generale (Z appartenenze alle celle), quindi si usano contrasti d'errore K = U L, con le righe di U
  base ortonormale del nucleo di (L X)ᵀ, X il Jacobiano di M1 sulla scala della risposta (Mm) rispetto a composizione e
  coefficiente d'ampiezza, valutato al fit pesato. Così K X = K Z = 0 e z = K r. Con V_q = K Σ_q Kᵀ (Σ_q = diag
  (Φᵢ/Φ_med)^{2q}) è Var(z) = s₀² V_q. Per q sulla griglia da −1 a 0,5 a passo 0,01 si massimizza la
  verosimiglianza profilata, con ŝ₀²(q) = zᵀ V_q⁻¹ z / rango(K). Controllo descrittivo: q ≈ metà della pendenza di log εᵢ² su log Φᵢ. Il Φ di ARISE si traduce nel
  nostro per quantili (stesso quantile della distribuzione di Φ nella stessa era).
  (ii) **componente comune di cella** AR(1) per emisfero, varianza v (Mm²) e φ. Ricerca (Codex, 15/12; la griglia piena
  costerebbe ~2,5 milioni di rifit): per ogni φ della griglia 0–0,6 a passo 0,02, con numeri casuali comuni fra i v,
  bisezione su v ∈ [0, 400] Mm² (estremi valutati, 10 passi) fino a portare la media su 200 repliche della sd delle medie
  di cella, **dopo il rifit M1 e con gli stimatori di C1** (medie di cella pesate per flusso), entro ±2% di 13,9 Mm. La
  monotonia si verifica sui punti valutati; in caso di inversione si usa la griglia di riserva v = 0, 10, …, 400 Mm² per
  quel φ. Se il punto trovato manca il bersaglio dell'AR(1) (±0,02 di 0,16), ricerca locale fissata: gli altri v della
  griglia a passo 1 Mm² dentro la fascia ±2% della sd. Fra i punti che soddisfano entrambi i criteri si sceglie il più
  vicino in distanza normalizzata; se nessuno, E-b si ferma per un emendamento. Costo atteso del giro base ~74 400 rifit.
- **Media sintetica** (Codex: ACCETTO): μ₀ᵢ = b₀ + b_J(|λᵢ| − 15) + b_Φ log(Φᵢ/Φ_med), con i coefficienti del numeratore di un
  M1 pooled sul nostro R1 HMI (intercetta, Joy comune, log-flusso, senza età) e lo stesso Φ_med del fit sorgente; la
  risposta simulata è μ₀ᵢ/D_K,i più rumore regionale e di cella additivi in Mm. È un'ipotesi di generazione comune ai due
  disegni, basata sull'HMI già visto e applicata anche al ciclo 23 senza aprire le risposte ARISE.
  Calibrazione
  fatta prima di simulare le verità; sensibilità a ×0,5 e ×2 e a φ = 0 e 0,4. **Sensibilità:** il generatore
  da letteratura della tappa A; un salto strumentale nella risposta al CR 2097 (scala ±10%, spostamento ±1 Mm); errore dei
  predittori (AR(1) della tappa A, maggiore nell'era MDI); selezione per flusso (soglie di rilevazione diverse fra MDI e
  HMI). Per la sensibilità della tappa A la separazione dᵢ sintetica viene dal nostro catalogo HMI: la mediana di d per
  quantile di Φ (20 classi), assegnata a ogni regione ARISE secondo il quantile del suo Φ; nessuna posizione delle
  polarità ARISE si legge. Verità come nella tappa A, **identiche nei due disegni**: nulle M0, M1, M3 ℓ = 3, M5 κ = 3, 8; M2 a δ = 5, 10, 20,
  30%, τ di riferimento dalla formula del runner.
- **Uscite:** potenza di rilevazione, identificazione di τ (stessa definizione della tappa A), margini dichiarabili, per il
  disegno a tre cicli e, con lo stesso generatore e le stesse verità, per il solo HMI. Soglie, copertura e falsi positivi
  si verificano su repliche indipendenti da quelle di calibrazione: **falsi positivi**, per ogni nulla, limite superiore
  Wilson 95% della rilevazione ≤ 10%; **copertura**, fra le repliche con τ identificato, il τ vero dentro l'insieme di τ
  riportato con limite inferiore Wilson ≥ 80%. Devono superare entrambi i criteri il generatore primario e le sensibilità
  rumore × 2, φ = 0,4 e salto strumentale; le altre sensibilità si riportano.
- **Regola per proseguire verso E-d:** il limite inferiore Wilson 95% della probabilità di **rilevazione con τ
  identificato** a δ = 20% deve superare il 50%, con falsi positivi e copertura verificati. Altrimenti E si chiude con
  «potenza insufficiente nelle condizioni simulate».
- **Leva (solo predittori):** si riporta, per i due disegni, la dispersione di Ṫ entro classi di T e la correlazione fra T²
  e Ṫ² entro ciclo × emisfero.

## 4. Semi, codice, prodotti

- Semi: `37_520_000–37_599_999` (da verificare liberi e registrare al congelamento).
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
