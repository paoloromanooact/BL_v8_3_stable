# Eq. (8): confronto bayesiano delle due forme per ogni versione di T (estensione post hoc del passo A)

23/12/2026, Claude, su richiesta di Gianluca («la probabilità che serva la forma dinamica»). Analisi **post hoc e
descrittiva**: nessuna nuova regola di decisione, nessun verdetto congelato cambia. Revisione di Codex richiesta su codice,
scelte e risultati.

## Punti della nota

Eq. (1)–(2) e (8): forma 1 (M1) contro forma 2 (M2) contro nessun quenching (M0); eq. (2), (4), (17): τ. Eq. (15)–(16): T e Ṫ.

## Che cosa è fisso (dal passo A congelato, `docs/PROTOCOL_EQ8_A_BAYES.md`, `scripts/eq8_a_bayes.py` importato senza modifiche)

- Risposta HMI: efficienza per regione e_i (R1, 1938 regioni del campione congelato) e celle CR × emisfero con almeno 3 regioni
  (C2, 255 celle), composizione del runner (intercette ciclo × emisfero, Joy per ciclo, log Φ, età).
- Verosimiglianza gaussiana con β integrato (prior piatto) e **rumore fissato** del passo A (s₀, q, v, φ, w = v/2); C2 con la
  covarianza aggregata esatta di R1.
- Modelli M0, M1, M2 nella parametrizzazione del passo A (calo d'ampiezza c a T mediano, b = aτ²); prior: c ~ U(0, c_max) con
  c_max = 0,5 (primario), 0,3, 0,8; τ log-uniforme su [0,1; 5] anni (primario), [0,1; 2], [0,5; 10], [0,05; 10]; griglie e
  integrazione (trapezi) del passo A. Probabilità a priori dei modelli uguali (1/3).

## Che cosa cambia

- Solo il proxy toroidale: T e Ṫ di ciascuna delle 15 versioni di `scripts/eq8_figures_nota.t_versions()` (SSN in 4 varianti,
  B_r in 7 varianti, SHARP, aree, B_φ pilota, SIGNED), con Ṫ la derivata dello stesso T, valutati alle posizioni delle righe con la
  funzione `predictors_for` dell'analisi BIC (`scripts/eq8_bic_tau_versions.py`, Codex ACCETTO): valore esatto alla posizione di
  campionamento, interpolazione lineare altrimenti, NaN se manca un vicino.
- Righe senza T o Ṫ: escluse; la covarianza fissa si restringe alle righe restanti (`A.subset`). Il riferimento (T mediano e
  quartili di |Ṫ|) si ricalcola per ogni versione sulle righe R1 disponibili. T e Ṫ sono nelle unità della versione: c è
  adimensionale (calo a T mediano) e τ entra come τṪ/T, quindi le unità si elidono.

## Uscite

Per versione e livello: log₁₀ BF₁₀, BF₂₁, BF₂₀ per le 12 combinazioni di prior; P(M0 | y), P(M1 | y), P(M2 | y); posteriore di τ
sotto M2 (mediana, intervallo credibile al 90%, P(τ > 1 anno) accanto al valore del prior) per i 4 prior di τ.
`results/EQ8_A_ALL_T/`, figura `figures/EQ8_NOTA/tau_probabilita/T3_A_tutte_le_versioni.png`.

**Verifica:** la versione 03 (B_r HMI mascherato, variante A) riproduce i fattori di Bayes del passo A (massima differenza
8·10⁻¹³ in R1, 1·10⁻¹² in C2, `VALIDATION.json`).

## Limiti dichiarati

Nessuna calibrazione per le nuove versioni (il passo A aveva calibrato solo il proxy magnetico): i fattori di Bayes e le
probabilità si leggono condizionati ai prior e al rumore fissato, senza soglie. I campioni differiscono fra versioni quando T
manca (SHARP, aree fino al 2016, B_φ pilota). Il rumore fissato è quello stimato per il proxy magnetico; il modello è lo stesso
per tutti i T. La SSN entra come eccezione già autorizzata (21/12); SIGNED è qui un proxy di confronto e non serve a calibrare.
