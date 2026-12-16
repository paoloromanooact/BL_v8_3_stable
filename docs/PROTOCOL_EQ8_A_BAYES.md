# Equazione (8), passo A — confronto bayesiano delle due forme (M0, M1, M2) e informazione su τ

**Congelato per lo stadio `hmi` il 16/12/2026 sera (sessione autonoma) con la via permanente di Gianluca, dopo l'ACCETTO di
Codex al terzo giro (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_A_R1..R3.txt`: MODIFICO, MODIFICO, ACCETTO). Testo
identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_A_BAYES_DRAFT.md`), salvo questa intestazione. Lo stadio `arise` richiede un
proprio congelamento (ricevuta separata) dopo H6. Non si modifica: una regola nuova richiede un nuovo protocollo.**

**Bozza di Claude (sessione autonoma del 16/12/2026 sera), rev. 2 dopo il MODIFICO del primo giro di Codex
(`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_A_R1.txt`, cinque punti recepiti, e rev. 3 dopo il MODIFICO del secondo
giro, `RISPOSTA_CODEX_A_R2.txt`, quattro punti: media C2 del runner, risposta letta solo in `observed()`, δ da (a, b),
dipendenze nella ricevuta; rumore fissato prima della risposta e
calibrato con la stessa scelta, REML solo sensibilità; supporti esatti dei prior su τ e convergenza; profilo (a, b) con β
profilato e assi inclusi; letture di BF < 1/10 e potenza di BF₁₀; costante gaussiana; ricevute e semi per replica).** Piano approvato da
Gianluca il 16/12 sera («accetto il tuo consiglio»): `reviews/NOTE_CODEX/TAU_E_FORME_EQ8_PROPOSTA_20261216_PER_CODEX.txt`,
proposta A con le REV. 2–3 vincolanti (Codex ACCETTO); programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` § 14. Compito:
`reviews/AUTONOMA_20261216_SERA/COMPITO.md`, punto 3. Codice: `scripts/eq8_a_bayes.py`.

## 0. Punto della nota, domanda, stato

- **Punto della nota.** § 3, **eq. (8) nelle due forme** (ε = f(T) contro ε = f(T, τṪ)) e **stima di τ**; § 1 eq. (1)–(2);
  § 7.1 (test 1) come contesto; § 12 (confronto «amplitude-only versus dynamical» della sintesi).
- **Domanda.** Quale forma dell'eq. (8) è più verosimile sotto prior fissati prima, quanto lo è (fattori di Bayes), e quanto
  i dati spostano τ rispetto al prior. Risponde anche quando τ non è identificato: allora il fattore di Bayes vicino a 1 si
  legge «evidenza simile sotto i prior scelti», non «forme equivalenti».
- **Stato: post hoc.** Stadio `hmi` (primario di A): la nostra eᵢ HMI (R1, 1938 regioni; C2, 255 celle) è stata analizzata
  in B, C1, H3, H4, H8; il predittore magnetico (variante A) è lo stesso. Stadio `arise` (secondario, dopo H6): risposta
  ARISE MDI + HMI dei cicli 23–25 con i predittori E-a2; la risposta ARISE dell'era MDI sarà stata aperta in H6 aree: il
  riuso è post hoc (dichiarato). Nessun esito di A è confermativo.

## 1. Modelli e parametrizzazione (comuni ai due stadi)

- μᵢ = (Cᵢ β) · gᵢ, con gᵢ = D_ref / Dᵢ, D = 1 + a [t² + (τ r)²], t = T/√10, r = Ṫ/√10 (scale fisse del runner, τ in
  giorni), D_ref = 1 + a t_med² (T mediano delle medie di cella R1 del runner, `reference`, Ṫ = 0). Così **β è l'efficienza
  a T mediano in condizioni quasi statiche in tutti i modelli** (prior compatibili): M0 (a = 0), M1 (τ = 0, forma 1), M2
  (forma 2).
- **Parametro d'ampiezza:** il calo a T mediano c = 1 − 1/(1 + a t_med²) (lo stesso di H3), a = c / ((1 − c) t_med²); in
  M2 b = a τ².
- **Composizione C:** stadio `hmi` le colonne del runner (intercette ciclo × emisfero, Joy per ciclo, log Φ, età; R1 e C2
  dal `Level` del runner, C2 = celle con ≥ 3 regioni, risposta media pesata per Φ, chiavi uguali a `ROWS_C2`); stadio
  `arise` la composizione di E-b (`LevelE`, campione comune di E-b, 2176 regioni).

## 2. Verosimiglianza comune (congelata)

- y ~ N(Cβ·g, Σ). **R1: Σ = diag(s₀² (Φᵢ/Φ_med)^{2q}) + v K + w F**: K = correlazione AR(1) stazionaria fra righe dello
  stesso emisfero, φ^{|CRᵢ − CRⱼ|} (dipendenza per CR, condivisa dalle regioni della stessa CR × emisfero); F = 1 se due
  regioni appartengono alla stessa famiglia (`family_id`, regioni ricorrenti; solo `hmi`; ARISE non ha ricorrenze: w = 0).
  **C2: Σ_C2 = A Σ_R1 Aᵀ**, con A l'aggregazione pesata per Φ delle regioni della cella (la stessa della risposta C2): la
  **covarianza** di cella è l'aggregazione esatta di quella regionale; la **media** di cella resta invece il modello di cella
  del runner (composizione e predittori di cella: intercette, Joy con latitudine media pesata, log del Φ medio, età media,
  T e Ṫ al centro della CR), che non coincide con la media R1 aggregata (rev. 3, rilievo di Codex).
- **β integrato con prior piatto** (stessa dimensione e stesso significato in tutti i modelli: la costante si elide nei
  fattori di Bayes; disegni a rango pieno); log-verosimiglianza −½[yᵀPy + log|ZᵀΣ⁻¹Z| + log|Σ| + (n − p) log 2π], Z = C·g
  (costante gaussiana inclusa, per i punteggi assoluti).
- **Rumore fissato PRIMA di leggere la risposta (rev. 2, preferenza di Codex) e calibrato con la stessa scelta:**
  (s₀, q, v, φ) = valori del generatore E-b congelato (20,52 Mm, 0,13, 194,9 Mm², 0,18), **w = v/2 = 97,5 Mm²** per la
  famiglia in `hmi` (fissato a priori: nessuna stima disponibile senza la risposta), 0 in `arise`. Non è la covarianza esatta
  del generatore (che ricentra il rumore regionale entro cella e lo annulla in C2): è una scelta di verosimiglianza, e la
  calibrazione (§ 4) ne misura il comportamento sotto il generatore.
- **Sensibilità (solo osservato, descrittive):** rumore stimato per REML sotto M0 (sola composizione) per livello; in `hmi`
  anche w = 0.

## 3. Prior (fissati ora) e integrazione

- **Calo d'ampiezza c ~ U(0, 0,5)** (primario; sensibilità U(0, 0,3) e U(0, 0,8)), uguale in M1 e M2.
- **τ log-uniforme su [0,1; 5] anni** (primario, 36,5–1826 d); sensibilità ai limiti: [0,1; 2], [0,5; 10], [0,05; 10] anni.
- Griglia: c = 0; 0,02; …; 0,80 (41 nodi), log₁₀ τ su 31 nodi regolari fra 0,05 e 10 anni **più gli estremi esatti dei
  prior (0,1; 0,5; 2; 5 anni)**, così nessun supporto è troncato; regola dei trapezi; la riga c = 0 di M2 coincide con M0.
  p(y | M1) = ∫ L(c) p(c) dc, p(y | M2) = ∫∫ L(c, τ) p(c) p(log τ) dc dlog τ. **Convergenza:** sull'osservato si ripetono i
  fattori di Bayes con risoluzione raddoppiata in entrambe le direzioni (c ogni 0,01, 61 nodi regolari di τ) e si riporta la
  massima differenza |Δ log₁₀ BF| sulle 12 coppie di prior. Selftest: verosimiglianza costante → log₁₀ BF = 0 e posteriore di τ =
  prior su tutti e quattro i supporti.
- **Uscite:** log₁₀ BF₁₀ (M1:M0), log₁₀ BF₂₁ (M2:M1, la domanda delle due forme, **primaria**), log₁₀ BF₂₀, per tutte le
  12 combinazioni di prior; posteriore del calo (M1: quantili 5–50–95 %); **posteriore di τ marginale sotto M2 accanto al
  prior** (quantili 5–50–95 % di entrambi: «quanto si sposta»), per ciascun prior di τ.
- **Profilo congiunto di a e b = aτ²** (descrittivo, rev. 2): log-verosimiglianza con **β profilato** su una griglia
  congiunta (a, b) che **include gli assi** a = 0 e b = 0 (a dai 41 nodi di c; b = 0 e 40 valori logaritmici da a_min·(0,05
  anni)² ad a_max·(10 anni)²); massimo, differenze dal massimo di M0 (angolo) e dell'asse M1 (b = 0), insieme {Δ log L ≤ 3}
  (≈ 95 % per due parametri). **√(b/a) = τ riportato solo se quell'insieme non tocca né gli assi né i limiti della griglia**,
  altrimenti «non vincolato».
- **Calo a pari T** (forma 2): δ = 1 − D(T_med, |Ṫ| q₁)/D(T_med, |Ṫ| q₃) calcolato direttamente da (a, b) al massimo del
  profilo, **anche sugli assi** (per a = 0, b > 0 δ è definito mentre τ resta indeterminato), descrittivo.

## 4. Calibrazione (prima dei fattori di Bayes osservati)

- **Generatore E-b congelato** (`GENERATOR_E_B.json`, impronta della ricevuta E-b) sulle righe R1 dello stadio (per `hmi`
  Φ̃ = Φ), C2 per aggregazione: yᵢ = μ₀ᵢ / D_verità + σ(Φ̃) ε ricentrato entro cella + u_h,CR AR(1).
- **Verità:** M0; M1 (calo 10 % a T mediano, a₁ del runner); M2 a δ = 20 % e 30 % (τ dalla formula del runner); M2 con
  a₁ e τ = 1 anno; in `hmi` anche **M0 e M1 con effetto di famiglia** (variante del generatore: + f_famiglia, f ~ N(0, v/2),
  verifica per w > 0 su R1 HMI). **1000 repliche per verità**, analizzate con la stessa verosimiglianza (rumore fisso del § 2)
  e gli stessi prior primari; la calibrazione precede la lettura della risposta.
- **Falsi favori:** frazione di log₁₀ BF₂₁ > 1 sotto M0 e M1; di log₁₀ BF₁₀ > 1 sotto M0; **discriminazione:** frazione di
  log₁₀ BF₂₁ > 1 sotto ciascuno scenario M2, di log₁₀ BF₁₀ > 1 sotto M1; anche le frazioni < −1 (favore al modello più
  semplice); Wilson 95 %; mediane e quantili 5–95 % dei log₁₀ BF per verità.
- **Regola di lettura (scritta con la probabilità al tasso nominale; 62/1000 passa nel 96,2 % dei casi se il tasso vero è
  5 %, nel 6,4 % se è 7,5 %):**
  - log₁₀ BF₂₁ > 1 → «favore a M2» solo se i falsi favori (log₁₀ BF₂₁ > 1) sotto M0 e M1 (e, in `hmi`, sotto le loro
    varianti con famiglia) sono **≤ 62 su 1000** ciascuno; altrimenti «favore apparente a M2, non calibrato».
  - log₁₀ BF₂₁ < −1 → «favore a M1» solo se, sotto lo scenario M2 a δ = 20 %, log₁₀ BF₂₁ < −1 accade ≤ 62 su 1000;
    altrimenti «favore apparente a M1, non calibrato».
  - |log₁₀ BF₂₁| ≤ 1 → banda descrittiva + «evidenza non decisiva», con **«; non decidibile per potenza»** se la
    discriminazione sotto M2 a δ = 20 % (frazione di log₁₀ BF₂₁ > 1) ha limite inferiore di Wilson < 80 % (mai «escluso»).
  - **BF₁₀ con le stesse regole:** nulle M0 (e M0 con famiglia in `hmi`), alternativa di riferimento M1 al 10 %.
  - «Non calibrato» e «non decidibile per potenza» restano distinti; ogni lettura porta «(condizionato ai prior)».
- Bande descrittive del log₁₀ BF: |·| < 0,5 «evidenza simile sotto i prior scelti»; 0,5–1 «moderata»; > 1 «forte»; i fattori
  di Bayes si leggono **condizionati ai prior** (§ 3) e al rumore plug-in.

## 5. Punteggio predittivo fuori blocco (accanto, solo osservato)

- Blocchi di 12 CR con origine 2100 e guardia 3 (come il runner): per ogni blocco log p(y_test | y_train, M) =
  log p(y_train ∪ y_test | M) − log p(y_train | M) con gli stessi prior primari e lo stesso rumore fisso (la covarianza del
  livello ristretta alle righe; righe di guardia escluse da entrambi). Il blocco è «non valutabile» se i due termini non
  hanno lo stesso spazio di β a rango pieno. Totale per modello e differenze M1 − M0, M2 − M1 (nats, costante gaussiana
  inclusa). Descrittivo, non calibrato; si affianca ai G di B e C1.

## 6. Stadi

- **`hmi` (primario di A, stasera):** dati congelati di C1/B (`ROWS_R1_sqrt_masked.csv`, `ROWS_C2_sqrt_masked.csv`).
- **`arise` (secondario, dopo H6 aree e H6 SSN):** campione comune di E-b (cicli 23–25, 2176 regioni, predittori E-a2,
  `setup` di E-b senza generatore), C2 di E-b; efficienza ARISE firmata col lettore di E1 (σ₂₃ = −1, σ₂₄ = +1, σ₂₅ = −1,
  Φ nativo); w = 0. Congelamento e ricevuta propri (`results/EQ8_A_BAYES/ARISE/`).

## 7. Semi, codice, prodotti, ordine

- Semi `37_760_000–37_779_999` (liberi; registrati al congelamento): stadio `hmi` default_rng(37_760_000 + 1000·i + r),
  i = indice della verità (0–6), r = 0–999; stadio `arise` default_rng(37_770_000 + 1000·i + r), i = 0–4. Il seme di ogni
  replica è scritto nella sua riga. Prova a secco: 90_760_000 + 1000·i + r; risposta sintetica 90_769_000.
- `scripts/eq8_a_bayes.py`: `selftest` (verosimiglianza precalcolata = diretta; REML ritrova la scala; BF₁₀ su dati
  sintetici M0 e M1; riga c = 0 di M2 = M0; integrazione e quantili del prior), `timing`, `freeze --stage`, `run --stage`
  (ricevuta, con le dipendenze locali importate — runner, `eq8_hmi_r1_prechecks.py`, `sharpbl/cycle_boundary.py`,
  `sharpbl/cycle.py`, `sharpbl/provenance.py` — e la ricevuta E-b → 7000 repliche in `hmi`, 5000 in `arise` → controllo
  esatto delle chiavi → `CALIBRATION_A.json` scritto e impronta stampata **prima di leggere la risposta** → fattori di Bayes
  osservati → profilo (a, b) → convergenza → sensibilità di rumore → punteggio fuori blocco → `SUMMARY_A.json` e ricevuta di
  corsa; prodotti creati in modo esclusivo), `run --dry-synthetic --out /tmp/...`. Prodotti in `results/EQ8_A_BAYES/HMI/` e
  `/ARISE/`.
- **Costo:** precalcolo ≈ 6 s, 0,03 s per replica, REML (sensibilità) ≈ 1 min per livello, convergenza ≈ 1–2 min,
  punteggio fuori blocco qualche minuto: pochi minuti in tutto (si lancia comunque a macchina libera).
- **Ordine:** revisione di Codex (protocollo e codice) fino ad ACCETTO → prova a secco → congelamento dello stadio → una corsa
  → riconteggio di Codex → sezione nel programma e righe D di forma 1, forma 2 e τ aggiornate solo con testo rivisto da Codex.
