**CONGELATO il 24/12/2026 alle 14:53, rev. 3** (Claude e Codex). Protocollo: MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_AT_PROTOCOLLO_R3.txt`); codice `scripts/eq8_at_bayes.py`: MODIFICO al giro 1, **ACCETTO al giro 2** (`RISPOSTA_CODEX_AT_CODICE_R2.txt`). Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12) e via esplicito ad A-T del 24/12. Testo identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_AT_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Equazione (8), A-T — calibrazione bayesiana delle due forme con T da SSN mensile e dalle aree (BOZZA rev. 3)

Bozza di Claude, 24/12/2026 pomeriggio (sessione interattiva). **Non congelata.** Rev. 2: recepito il MODIFICO di Codex al giro 1
(`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_AT_PROTOCOLLO_R1.txt`, otto punti: media della miscela (i) nella forma del modello,
soglie esatte d'identificabilità, O3 scenario per scenario con copertura a due limiti, regioni senza predittori nelle celle C2,
affidabilità senza verdetto globale, semi, matrice scenario × prior, completezza e costo). Rev. 3: recepito il MODIFICO del giro 2
(`RISPOSTA_CODEX_AT_PROTOCOLLO_R2.txt`: il prior primario decide la copertura di O3; «τ identificato sul dato, stima non riportabile»). Via di Gianluca ad A-T il 24/12 («dobbiamo fare
analisi statistica per poter dire forma 1 o forma 2 dell'eq. 8 e τ con una certa significatività […] dobbiamo farle entrambe»);
piano concordato con Codex (`reviews/AUTONOMA_20261224_AT/COMPITO.md`, passo 1; `RISPOSTA_CODEX_AT_AL_PIANO_R1.txt` MODIFICO,
`…_R2.txt` ACCETTO). Specifica di partenza: programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 34, attività 1; criteri O1–O3 del § 16.

## 0. Punto della nota, domanda, stato

- **Punti della nota.** Eq. (1)–(2) e (8): forma 1 (ε = f(T), M1) contro forma 2 (ε = f(T, τṪ), M2) contro nessun quenching (M0);
  eq. (2), (4), (17): τ; eq. (5) e (15)–(16): T e Ṫ.
- **Domanda.** Con T dalla SSN mensile (versione 01b) e dalle aree delle macchie (versione 09), sulla stessa efficienza BL di HMI:
  (a) i dati favoriscono una delle due forme con una **significatività calibrata** (falsi favori e potenza misurati con simulazioni
  fissate prima)? (b) τ è **identificato**, con copertura verificata? (c) quanto sono affidabili le probabilità P(M | dati)?
- **Perché.** Il passo A (`docs/PROTOCOL_EQ8_A_BAYES.md`) ha calibrato le soglie dei fattori di Bayes solo per T dal campo
  radiale B_r. Il § 6.6 del resoconto ha esteso il confronto a 15 versioni di T **senza calibrazione**: per 01b e 09 le probabilità
  sono descrittive. A-T dà a questi due proxy la stessa calibrazione del passo A, più l'affidabilità delle probabilità e la
  verifica di τ richiesta da O3.
- **Stato: post hoc, non cieco (dichiarato).** I fattori di Bayes osservati di 01b e 09 sono già noti dal § 6.6 (prior primari):
  01b C2 (254 celle) log₁₀ BF₁₀ −0,062, BF₂₁ −0,051, P(M0, M1, M2) = 0,38/0,33/0,29; R1 (1931 regioni) −0,167, −0,017,
  0,43/0,29/0,28; 09 C2 (125 celle) −0,053, −0,124, 0,39/0,35/0,26; R1 (920 regioni) −0,007, −0,156, 0,37/0,37/0,26. La risposta HMI
  è stata analizzata in B, C1, H3, H4, H8, A. Nessun esito di A-T è confermativo; A-T calibra la lettura di numeri già visti.
- **SSN:** eccezione già autorizzata da Gianluca il 21/12 per i passi dell'eq. (8); `SIGNED_CR_FINAL` non si usa.
- **Eccezione alla regola (i) del § 16** (generatore dai residui di M1 dopo il congelamento): come nel passo A si riusa il
  generatore E-b congelato, con i riferimenti ricalcolati per proxy (§ 4). Dichiarata.

## 1. Dati, livelli e predittori (fissi)

- **Risposta:** efficienza BL HMI del passo A (R1: `ROWS_R1_sqrt_masked.csv`, 1938 regioni; composizione del runner: intercette
  ciclo × emisfero, Joy per ciclo, log Φ, età), **usata solo in `observed()`** come nel passo A (`hmi_levels` legge il CSV C2
  completo per le chiavi, ma la risposta entra nell'analisi solo in `observed()`).
- **Livelli:** **C2 (primario)** = cella rotazione × emisfero con almeno tre regioni, risposta media pesata per Φ (chiavi del
  runner, `ROWS_C2`); **R1 (sensibilità)** = regioni.
- **Predittori:** T e Ṫ della versione (`scripts/eq8_figures_nota.t_versions()`, nomi `01b_SSN_mensile_segno_dopo_SG` e
  `09_aree`), Ṫ derivata dello stesso T, valutati alle posizioni delle righe con `predictors_for` di
  `scripts/eq8_bic_tau_versions.py` (valore esatto alla posizione, interpolazione lineare altrimenti, NaN se manca un vicino).
- **Maschere:** righe con T e Ṫ finiti (R1 e C2 separatamente, come `eq8_a_all_T.version_data`). **Numerosità attese** (§ 6.6):
  01b 254 celle C2 e 1931 regioni R1; 09 125 celle C2 e 920 regioni R1. Le chiavi (cr, emisfero, e per R1 l'identificativo di
  regione) si congelano in `KEYS_AT_<proxy>_<livello>.csv` con impronta; una differenza dalle attese ferma la corsa.
- **Regioni senza predittori nelle celle C2 valide** (verifica di Codex): le celle C2 si costruiscono sul genitore R1 completo,
  con T e Ṫ al centro della rotazione, e poi si applica la maschera di cella; nelle 254 celle di 01b entrano 2 regioni prive di T o
  Ṫ R1, nelle 125 celle di 09 ne entrano 3. Il selftest ne registra chiavi, numero e peso in flusso.
- **Riferimento (per entrambi i livelli, dalle righe R1 valide):** T_med = mediana delle medie di cella di |T|, q₁ e q₃ = quartili
  delle medie di cella di |Ṫ| (`E.reference` su |T|, come il § 6.6). Il modello usa solo T², quindi il segno di 01b non entra.

## 2. Verosimiglianza, prior, integrazione (importati senza modifiche dal passo A)

- `scripts/eq8_a_bayes.py` importato senza modifiche: media μ = (Cβ)·g, g = D_ref/D, D = 1 + a[t² + (τr)²]; calo c a T_med,
  a = c/((1 − c) t_med²); β integrato con prior piatto; rumore fisso (s₀, q, v, φ) = (20,52 Mm; 0,13; 194,9 Mm²; 0,18), w = v/2
  per la famiglia; C2 con la covarianza aggregata esatta di R1 (`A.subset` per le maschere).
- Prior: c ~ U(0; 0,5) primario (sensibilità 0,3 e 0,8); τ log-uniforme 0,1–5 anni primario (sensibilità 0,1–2, 0,5–10,
  0,05–10); P(M0) = P(M1) = P(M2) = 1/3. Griglie, nodi esatti dei supporti e regola dei trapezi del passo A.
- **Uscite osservate:** log₁₀ BF₁₀, BF₂₁, BF₂₀ per le 12 combinazioni di prior; P(M | y); posteriore di τ sotto M2 (quantili
  5–50–95 %, P(τ > 1 anno) accanto al prior) per i 4 prior di τ; profilo (a, b) del passo A (§ 3) e convergenza a risoluzione
  doppia; selftest di riproduzione dei valori del § 6.6 **a precisione piena** (`results/EQ8_A_ALL_T/A_ALL_T_BF.csv`,
  `A_ALL_T_MODEL_PROB.csv`, `A_ALL_T_TAU.csv`; i numeri arrotondati del § 0 sono solo indicativi) entro 10⁻⁹.

## 3. Verità simulate (per proxy)

- **Riferimenti per proxy:** a₁ dal calo del 10 % a T_med del proxy, a₁ = (1/0,9 − 1)/t_med² con t_med = T_med/T_SCALE;
  τ(δ) = `tau_for(δ, a₁, ref)` di `scripts/eq8_hmi_r1.py` (importato come `E` nel passo A) con i quartili q₁, q₃ del proxy.
- **Verità** (come il passo A, stadio `hmi`): M0; M1 (calo 10 %); M2 a δ = 20 % e 30 % (τ dalla formula); M2 con a₁ e τ = 1 anno;
  M0 e M1 con effetto di famiglia.
- **τ impliciti (calcolati da Codex, da ricontrollare nel selftest):** 01b 2,7514 anni (δ = 20 %) e 3,6366 anni (δ = 30 %); 09
  1,4285 e 1,8829 anni. Tutti nel prior primario (0,1–5 anni); quelli di 01b sono **fuori dal prior corto** (0,1–2 anni).
  **Matrice scenario × prior** (τ vero dentro o fuori da ciascuno dei quattro prior di τ) registrata al congelamento. **Solo la
  copertura sotto il prior primario decide O3** (§ 5); per gli altri tre prior la copertura si registra prima e dopo selezione, con
  zero quando il τ vero è fuori supporto e il denominatore è positivo; il prior corto concorre comunque all'identificabilità tramite
  ampiezza e stabilità della mediana (§ 5, punti 1–2). Se il τ vero esce dal prior primario, O3 fallisce per quello scenario.
- **Generatore E-b congelato** (`GENERATOR_E_B.json`, impronta della ricevuta E-b) sulle **1938 righe R1 originarie**:
  y = μ₀/D_verità + σ(Φ)ε ricentrato entro cella + u_{h,CR} AR(1) (+ f_famiglia ~ N(0, v/2) nelle varianti con famiglia), con
  D_verità calcolato da T e Ṫ **del proxy**. Righe senza T o Ṫ del proxy: D_verità = 1 (non entrano nell'analisi R1, ma entrano
  nel ricentraggio e nelle medie di cella C2 come nei dati). **Ordine:** ricentraggio sulle righe originarie → aggregazione C2 con
  `lv2.aggregate` → maschere del § 1 → analisi, esattamente come l'osservato.
- **1000 repliche per verità e proxy**, analizzate con la stessa verosimiglianza, il rumore fisso e i prior primari; R1 e C2 dalla
  stessa replica.

## 4. Calibrazione dei fattori di Bayes e regole di lettura (per proxy e livello)

- **Falsi favori:** frazione di log₁₀ BF₂₁ > 1 sotto M0, M1, M0 con famiglia, M1 con famiglia; di log₁₀ BF₁₀ > 1 sotto M0 e M0 con
  famiglia. **Discriminazione:** log₁₀ BF₂₁ > 1 sotto ciascun M2; log₁₀ BF₁₀ > 1 sotto M1. Anche le frazioni < −1. Wilson 95 %;
  mediane e quantili 5–95 % dei log₁₀ BF per verità.
- **Regole (passo A, § 4; 62/1000 passa nel 96,2 % dei casi a tasso vero 5 %, nel 6,4 % a 7,5 %):**
  - log₁₀ BF₂₁ > 1 → «favore a M2» solo se i falsi favori sono ≤ 62/1000 **in ciascuna** delle quattro nulle; altrimenti «favore
    apparente a M2, non calibrato»;
  - log₁₀ BF₂₁ < −1 → «favore a M1 rispetto a M2» solo se, sotto M2 a δ = 20 %, log₁₀ BF₂₁ < −1 accade ≤ 62/1000; altrimenti
    «favore apparente a M1, non calibrato»;
  - |log₁₀ BF₂₁| ≤ 1 (banda inclusiva) → banda descrittiva + «evidenza non decisiva», con «; non decidibile per potenza» se il limite
    inferiore di Wilson della discriminazione sotto M2 a δ = 20 % è < 80 %;
  - BF₁₀ con le stesse regole: nulle M0 e M0 con famiglia, alternativa M1 al 10 %;
  - ogni lettura porta «(condizionato ai prior e al rumore fisso)»; «non calibrato» e «non decidibile per potenza» restano distinti.
- **Verdetto per proxy sull'eq. (8) (livello C2; R1 come sensibilità):**
  - **«forma 2 favorita (calibrata)»**: favore a M2 su M1 calibrato;
  - **«forma 1 favorita (calibrata)»**: favore a M1 su M2 calibrato **e** favore a M1 su M0 calibrato (log₁₀ BF₁₀ > 1);
  - «M1 favorita su M2, quenching non sostenuto contro M0»: favore a M1 su M2 calibrato, e BF₁₀ non decisivo, contrario, **oppure
    log₁₀ BF₁₀ > 1 ma non calibrato** (in quel caso: «favore apparente a M1 su M0, non calibrato»);
  - altrimenti la lettura del BF₂₁ (non decisiva / non calibrata / non decidibile per potenza).
  **Due verdetti separati** (01b e 09), nessuna regola congiunta: le due analisi condividono la risposta HMI.

## 5. τ: copertura e identificabilità (O3 del § 16)

- **Per ogni replica sotto M2** (δ = 20 %, 30 %, τ = 1 anno), per proxy e livello, con i prior primari: quantili 5–50–95 % della
  posteriore di τ; copertura (τ_vero fra q₀₅ e q₉₅); ampiezza dell'intervallo in log₁₀ τ; **errore della mediana** in log₁₀ τ;
  frazione degli intervalli più stretti dell'intervallo 5–95 % del prior. Tutte queste grandezze **prima della selezione** (su tutte
  le 1000 repliche) **e dopo** (solo repliche con log₁₀ BF₂₁ > 1, cioè BF₂₁ > 10), con il denominatore.
- **Regola d'identificabilità (congelata), applicata a ogni replica selezionata e all'osservato.** τ è «identificato» se
  1. per **ciascuno** dei quattro prior di τ, l'intervallo 5–95 % della posteriore ha ampiezza in log₁₀ τ ≤ 0,5 volte l'ampiezza
     5–95 % **del proprio prior**, cioè ≤ 0,5 × 0,9 × log₁₀(τ_max/τ_min) (prior primario: 0,5 × 0,9 × log₁₀ 50 = 0,76454 dex;
     formula esatta nel codice);
  2. le **mediane a posteriori** ottenute con i prior corto, lungo e largo distano al più 0,15 dex dalla mediana a posteriori ottenuta
     con il prior primario;
  3. nel profilo (a, b) del passo A (§ 3), `set_touches_axes_or_limits == False` per l'insieme {Δ log L ≤ 3}.
  Altrimenti «τ non identificato», anche con buona copertura: un intervallo uguale al prior copre ma non informa. Il profilo si
  calcola nelle repliche solo dopo la selezione (log₁₀ BF₂₁ > 1); le repliche non selezionate contano come **insuccessi** nel
  denominatore di 1000 del criterio O3.
- **Criterio O3, per proxy, livello e scenario M2 (tre scenari):**
  1. **rilevazione e identificazione congiunte**: frazione delle 1000 repliche con log₁₀ BF₂₁ > 1 **e** τ identificato, con limite
     inferiore di Wilson 95 % ≥ 80 %;
  2. **copertura verificata**: fra le repliche selezionate e identificate (almeno 50), copertura dell'intervallo 5–95 % del prior
     primario con intervallo di Wilson 95 % bilaterale di **limite inferiore ≥ 0,80 e limite superiore ≥ 0,90**; con meno di 50
     repliche «copertura non verificabile». **Decide solo il prior primario**; le coperture sotto gli altri prior si riportano
     (prima e dopo selezione) senza entrare nel criterio.
  O3 è superato per un proxy **solo se i punti 1 e 2 valgono in tutti e tre gli scenari M2 al livello C2**; R1 è sensibilità.
- **Lettura osservata di τ.** Si distinguono due esiti:
  - **calibrazione O3** (dalle simulazioni): superata o fallita, con lo scenario e il punto che falliscono;
  - **identificabilità sull'osservato** (regola sopra, sui dati): τ identificato o no, con la condizione che manca.
  τ (mediana e intervallo 5–95 %) si riporta come stima **solo se** (i) favore calibrato a M2 (§ 4), (ii) O3 superato, (iii) τ
  identificato sull'osservato. Altrimenti si riportano posteriore e prior affiancati, con una di queste diciture:
  - **«τ identificato sul dato, stima non riportabile»** se vale (iii) ma manca (i) o (ii), indicando quale requisito è fallito;
  - **«τ non identificato sul dato»** se fallisce la regola d'identificabilità, indicando quale delle tre condizioni manca.

## 6. Affidabilità delle probabilità P(M | dati)

Tre uscite distinte, per proxy e livello.
- **(i) Miscela nella forma del modello (verifica condizionata ai β fissati).** M estratto con probabilità 1/3; c ~ U(0; 0,5) sotto
  M1 e M2; τ ~ log-uniforme 0,1–5 anni sotto M2. A **ciascun livello ℓ** si genera y = (C_ℓ β_ℓ)·g + ε, con g = D_ref/D (la
  normalizzazione del modello, `g_of` del passo A), ε ~ N(0, Σ_ℓ) con la covarianza fissa del livello (C2: quella aggregata) e β_ℓ
  **fissato** come proiezione ai minimi quadrati del segnale medio E-b congelato (`mean_signal`, nessuna lettura della risposta)
  sulla composizione C_ℓ (R1: sulle regioni; C2: della media di cella pesata per Φ). Il prior piatto su β impedisce una verifica
  predittiva completa: l'esercizio è **condizionato ai β fissati** (dichiarato). 3000 repliche per proxy e livello.
- **(ii) Stessa miscela di (M, c, τ) con il generatore E-b** (μ₀/D sulle righe R1 originarie, ricentraggio, AR(1), senza famiglia;
  poi aggregazione e maschere come nell'osservato): affidabilità sotto un modello d'errore diverso da quello assunto. 3000 repliche
  per proxy (R1 e C2 dalla stessa replica).
- **(iii) Verità fisse E-b** (le sette del § 3, stesse repliche del § 4): distribuzione di P(M0), P(M1), P(M2 | y) per verità
  (media, quantili 5–50–95 %), separata dalla miscela.
- **Uscite di (i) e (ii), per modello (M0, M1, M2):** classi di P(M | y) di ampiezza 0,1; per classe numerosità, probabilità media
  prevista, frequenza vera del modello, **scarto firmato** (frequenza vera − probabilità media) con intervallo di Wilson 95 %; quota
  delle repliche che cadono in classi con meno di 30 casi; punteggio di Brier. **Lettura descrittiva, classe per classe**, senza un
  verdetto globale: un intervallo che contiene la previsione indica compatibilità alla precisione disponibile; si indicano le classi
  in cui le probabilità risultano troppo sicure (scarto negativo per probabilità alte) o troppo prudenti.

## 7. Semi, codice, prodotti, costo, ordine

- **Semi:** 45_500_000–45_599_999 (verificati liberi con grep il 24/12; da registrare al congelamento). Proxy p = 0 (01b), 1 (09):
  base B_p = 45_500_000 + 50_000·p. Verità i = 0–6 (ordine del § 3): B_p + 1000·i + r, r = 0–999. Miscela (i), livello R1:
  B_p + 10_000 + r; livello C2: B_p + 30_000 + r; miscela (ii): B_p + 20_000 + r; r = 0–2999. Prova a secco: gli stessi scostamenti
  con base 92_500_000 (fuori registro), risposta sintetica della prova a secco 92_590_000. `numpy.random.default_rng(seme)`, seme
  scritto in ogni riga. Al congelamento: intervallo registrato in `docs/SEED_REGISTRY.md` e verifica che i semi **effettivamente
  espansi** siano tutti distinti.
- **Codice:** `scripts/eq8_at_bayes.py`, nuovo; importa senza modificarli `eq8_a_bayes`, `eq8_a_all_T`, `eq8_bic_tau_versions`,
  `eq8_figures_nota`, `eq8_e_power` (e le dipendenze del passo A). Comandi: `selftest` (passo A riprodotto con la versione 03;
  valori del § 6.6 riprodotti per 01b e 09; numerosità e chiavi; riga c = 0 di M2 = M0; posteriore = prior con verosimiglianza
  costante; generatore con D_verità = 1 identico a quello del passo A sulle stesse righe), `timing`, `freeze`, `run`
  (ricevuta con impronte di protocollo, codice, dipendenze e ricevuta E-b → repliche per chiave → controllo esatto delle chiavi →
  `CALIBRATION_AT_<proxy>.json` scritto e impronta stampata **prima** di calcolare i fattori di Bayes osservati → osservato →
  `SUMMARY_AT.json`), `run --dry-synthetic --out /tmp/...` (risposta sintetica, semi di prova).
- **Prodotti:** `results/EQ8_AT/<proxy>/` (repliche `*.jsonl` per chiave, calibrazione, affidabilità, osservato), ricevute di
  congelamento e di corsa, figure in `figures/EQ8_NOTA/tau_probabilita/AT_*.png`.
- **Precisione Monte Carlo attesa (1000 repliche):** semiampiezza di Wilson ≈ ±1,4 punti a un tasso del 5 %, ≈ ±2,5 punti all'80 %;
  per la copertura con 50 repliche identificate ≈ ±10 punti (per questo il criterio a due limiti del § 5); per le classi di
  affidabilità dipende dalla numerosità (riportata).
- **Costo:** misurato con `timing` (un processo) prima del congelamento e scritto qui: tempo di precalcolo per livello, tempo per
  replica **senza e con** profilo (a, b), picco di memoria. Stima dal passo A: 0,03 s per replica e livello senza profilo
  (≈ 2 × 13 000 repliche × 2 livelli ≈ 30 min di CPU), più i profili delle repliche selezionate.
- **Esecuzione:** appena congelato e con la macchina libera (dopo S5; lock S5 tenuto per tutta la corsa, marcatori verificati dopo
  l'acquisizione), senza scadenza né finestra oraria (Gianluca, 24/12), ripresa per chiave dopo un'interruzione.
- **Ordine:** revisione di Codex del protocollo fino ad ACCETTO → codice, selftest, prova a secco, timing → revisione di Codex del
  codice fino ad ACCETTO → congelamento (via permanente di Gianluca dopo l'ACCETTO) → corsa unica → riconteggi indipendenti di Claude e
  di Codex → programma § 35.1 e righe D di forma 1, forma 2 e τ, solo con testo rivisto da Codex.
