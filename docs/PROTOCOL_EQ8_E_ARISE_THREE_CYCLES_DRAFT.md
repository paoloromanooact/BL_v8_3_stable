# Equazione (8), passo E — forma 2 e τ su tre cicli (23–25) con ARISE su MDI + HMI (preparazione)

Bozza di Claude, 15/12/2026, non congelata, da rivedere con Codex. Approvazione di Gianluca (15/12): «sì, prepara E con
MDI tramite ARISE». Programma: `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 5 (Codex: preparazione in parallelo a B e C; fit
dopo D, con il via di Gianluca). Voce della nota: eq. (8) forma 2 e τ (eq. 2, 4, 17); § 8.1 (cataloghi BMR da
magnetogrammi HMI/MDI).

## 0. Perché, e che cosa è cieco

- **Perché.** Con il solo HMI τ non è identificabile (≤ 6% delle repliche anche a δ = 30%). Tre cicli danno più fasi di
  salita e declino, quindi più variazione di Ṫ a pari T. Il guadagno va misurato prima del fit (E-b).
- **Risposta.** eᵢ di ARISE (mappa), confermata su HMI da E1 (ρ 0,90 con la nostra eᵢ, nessuna dipendenza da |Ṫ| o T).
- **Cecità.** I valori ARISE dell'era MDI (CR 1909–2096) non sono mai stati analizzati: E1 li ha letti in memoria ma ha
  usato solo le coppie HMI. La relazione fra eᵢ ARISE e (T, Ṫ) non è stata guardata in nessuna era. Per l'era HMI la
  cecità è solo formale, perché la nostra eᵢ (ρ 0,90 con ARISE) è già stata fittata. Il fit di E si riporta quindi due
  volte: tre cicli (primario) e sola era MDI (cieca).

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
  entrambe. ARISE usa `mdi.synoptic_Mr_96m`: si verifica su almeno 3 CR che le copie «polfil» coincidano con le Mr fra
  0° e 40° (scaricando le Mr da JSOC); altrimenti si usano le Mr.
- **Proxy integrale** per emisfero (lo stesso del ramo `unmasked` di `eq8_hmi_mask.py`): A = Σ|B|·1[|B| ≥ B_min] / N_pixel
  della fascia 0–40°, con le stesse regole di copertura. Niente maschera SHARP (non esiste per MDI): il primario di E è
  quindi l'integrale anche nell'era HMI.
- **Raccordo MDI → HMI (primario, esterno ai dati):** fattore di ARISE, B_HMI = B_MDI / 1,36 (README ARISE, «HMI ×
  1,36»). Quindi B_min = 50 G su HMI e 68 G su MDI, e A_MDI,HMI = A_MDI / 1,36.
- **Controllo del raccordo** sulle 8 CR comuni (2097–2104), per emisfero: rapporto A_MDI,HMI / A_HMI. Superato se la
  mediana dei 16 rapporti sta fra 0,85 e 1,15 e nessun rapporto esce da 0,7–1,3. Altrimenti E si ferma per un emendamento
  (il fattore stimato sulla sovrapposizione diventa una sensibilità, non una scelta a posteriori).
- **Serie:** MDI per CR ≤ 2096, HMI per CR ≥ 2097. T = √A (variante A), Ṫ con Savitzky–Golay a 7 CR come ora; nessuna
  finestra attraversa la lacuna 1938–1940 né, per Ṫ, il cambio di strumento con più di 3 CR per lato (sensibilità: finestra
  che lo attraversa).
- **Prodotto:** `results/EQ8_E/PREDICTORS_MDI_HMI.csv` (CR, emisfero, strumento, A, T, Ṫ, stato).

## 3. E-b: disegno e potenza su τ (solo metadati e predittori)

- **Campione:** regioni di `database_remove_repeat_ARs.xlsx`, CR 1909–2303. Da ARISE si leggono solo CR, Label, Lat(whole),
  Lon(whole) e i flussi (per pesi e rumore); niente Dᵢ, D_f né posizioni delle polarità.
- **Ciclo:** regola P1/P1c (`python/sharpbl/cycle_boundary.py`) applicata a |Lat(whole)| per gruppi semestrali, estesa
  alla sovrapposizione 23/24 (gruppi da 2006-07 a 2010-07); `AMBIGUOUS` esclusi. σ₂₃ = −1, σ₂₄ = +1, σ₂₅ = −1.
- **Pesi:** Φ_A = Flux(pos) + |Flux(neg)|, sulla scala HMI (Φ_MDI / 1,36).
- **Modelli e procedura:** quelli del runner congelato (M0–M5, M2b, Mχ, griglia di τ, blocchi di 12 CR con guardia), con
  composizione: intercette ciclo × emisfero (6), pendenze di Joy per ciclo (3), log Φ; niente età (non c'è in ARISE).
  Livello regione (R1) primario; celle CR × emisfero con ≥ 3 regioni come replica (C2), se abbastanza numerose.
- **Generatore (senza risposte osservate):** rumore di regione con deviazione standard funzione di Φ e componente di cella
  AR(1), con ampiezze e persistenza prese dai controlli di riproduzione di C1 sull'HMI (R1: sd di cella 13,9, AR(1) 0,16) e
  sensibilità a ×0,5 e ×2 e a φ = 0 e 0,4. Verità come nella tappa A: nulle M0, M1, M3 ℓ = 3, M5 κ = 3, 8; M2 a δ = 5, 10,
  20, 30%, τ di riferimento dalla formula del runner.
- **Uscite:** potenza di rilevazione, identificazione di τ (stessa definizione della tappa A), margini dichiarabili, per il
  disegno a tre cicli e, con lo stesso generatore, per il solo HMI. **Il passo E-d si fa solo se la probabilità di
  identificare τ a δ = 20% supera il 50%** (soglia da discutere); altrimenti E si chiude con «τ non identificabile anche
  su tre cicli con questo disegno».
- **Leva (solo predittori):** si riporta, per i due disegni, la dispersione di Ṫ entro classi di T e la correlazione fra T²
  e Ṫ² entro ciclo × emisfero.

## 4. Semi, codice, prodotti

- Semi: `37_520_000–37_599_999` (da verificare liberi e registrare al congelamento).
- Script: `scripts/eq8_e_predictors.py` (E-a) e `scripts/eq8_e_power.py` (E-b), con selftest sintetici; prodotti in
  `results/EQ8_E/`.

## 5. Punti aperti per la revisione

1. Fattore 1,36 come raccordo primario, con controllo sulle 8 CR comuni: va bene, o meglio stimare il fattore sulla
   sovrapposizione e tenere 1,36 come controllo?
2. Generatore di E-b: parametrico dai controlli di C1 (proposto) o un generatore da letteratura come nella tappa A?
3. Soglia di proseguimento verso E-d (identificazione di τ > 50% a δ = 20%).
4. E-c (omogeneità della risposta al CR 2097): ARISE non ha sovrapposizione fra strumenti. Proposta: rieseguire il codice
   ARISE di rilevazione sulle mappe MDI delle CR 2097–2104 e confrontare per le stesse regioni l'eᵢ MDI con quella HMI.
