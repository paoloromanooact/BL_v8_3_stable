# Equazione (8), passo S4 — test 2, 3, 4 e previsioni 2, 3, 4 della nota con T = ±√SSN mensile sulle risposte HMI

**CONGELATO il 22/12/2026, rev. 4** (Claude e Codex; ACCETTO registrato in `reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_S4_PROT_R3.txt`, dopo MODIFICO ai giri 1 e 2). Testo identico alla bozza rev. 4 (`docs/PROTOCOL_EQ8_S4_SSN_TESTS_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo. Semi registrati in `docs/SEED_REGISTRY.md`.

**BOZZA rev. 4** (Claude, sessione autonoma del 22/12/2026 sera), da rivedere con Codex fino ad ACCETTO; poi copia congelata
`docs/PROTOCOL_EQ8_S4_SSN_TESTS.md`. Rev. 4: recepiti i cinque punti del MODIFICO di Codex sul codice
(`RISPOSTA_CODEX_S4_PROT_R2.txt`): residui effettivi del generatore e riempimenti con zero misurati nella verifica Nord–Sud;
repliche degeneri di G₃ e «n.d.» della previsione 3; impronte complete e verifiche di provenienza; completezza delle
repliche prima dei riepiloghi; semi effettivi registrati. Rev. 3: recepito il MODIFICO di Codex sulla rev. 2
(`reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_S4_PROT_R1.txt`): test 2 governato dal confronto con la fase di efficienza
minima (forma letterale dell'eq. 20) e copertura parziale dichiarata; test 3 con T firmato (eq. 15) come primario; nulli con
dipendenza da T e composizione per test 3 e previsione 3; calo iniettato rispetto alla media attesa positiva; verifica
quantitativa della dipendenza Nord–Sud del generatore; soglie di Wilson esplicite, repliche degeneri, «opposto» descrittivo.
Rev. 2: aggiunti test 3 e previsione 3 (MODIFICO di Codex sull'inventario,
`reviews/AUTONOMA_20261222_SERA/RISPOSTA_CODEX_INVENTARIO_R1.txt`), previsione 2 con salita e declino distinti, controllo
della dipendenza Nord–Sud del generatore. Compito: `reviews/AUTONOMA_20261222_SERA/COMPITO.md`, passo 2; inventario
`reviews/AUTONOMA_20261222_SERA/INVENTARIO_NOTA.md` (classe b). Nota: `docs/sharp_bl_diagnostics.pdf`.

**Riuso.** Script nuovo `scripts/eq8_s4_ssn_tests.py`, che importa **senza modificarli** `scripts/eq8_s2_ssn_forms.py`
(celle, predittori, generatore; e attraverso S2 `eq8_b1_mwo.py`, il runner `eq8_hmi_r1.py`, `eq8_s1_ssn_monthly.py`) e
`scripts/eq8_h8_per_bmr_contribution.py` (campione, modello e bootstrap di H8). Non scrive in `results/EQ8_SSN/S1_MONTHLY/`,
`S2_FORMS/` né in `results/EQ8_HMI/`.

## 0. Punti della nota, domanda, stato

- **Punti:** § 7.2, test 2 (fasi del ciclo, eq. 20: |χ| grande ⇒ ε_BL piccola); § 7.3, test 3 (residui di Joy, eq. 21:
  correlano più con T o con χ?); § 7.4, test 4 (eq. 22: l'emisfero con |χ| maggiore ha efficienza minore); § 11, previsione 2
  (a pari ampiezza, fasi a salita più rapida con efficienza minore), previsione 3 (contributo dipolare firmato per BMR ridotto
  in epoche di crescita o declino rapido), previsione 4 (parte efficienza; il tempo d'inversione è H1). Con **T = ±√SSN
  mensile emisferica** (§§ 6, 8.3, 10.1), **bin mensile** (§ 9.1), Nord e Sud separati dove la statistica lo consente (§ 10.5).
- **Perché un passo nuovo:** le righe D di questi punti usano il proxy magnetico HMI a cadenza CR (B, H8) o altri cataloghi
  (H5, K); D₂ di B è un contrasto entro quartili di T (forma della previsione 2), non la divisione nelle fasi del test 2;
  H8 è descrittivo, con intervalli non calibrati.
- **SSN: eccezione dichiarata**, nella sola definizione T = ±√SSN della nota (autorizzata da Gianluca il 21/12). SIGNED non usato.
- **Post hoc.** Le risposte HMI sono già state messe in relazione con il proxy magnetico (B, C1, H4, H8) e con la SSN mensile
  (S2, solo statistiche dei modelli M0–M5, che non sono quelle di questo passo). Nessun esito è confermativo.
- **τ:** per un τ > 0 fissato, |χ| = τ|Ṫ| ordina mesi, fasi ed emisferi come |Ṫ|, e nelle regressioni τ riscala il
  coefficiente di χ; le statistiche sotto non dipendono da τ e non lo stimano.

## 1. Dati

- **Celle (test 2, test 4, previsione 2):** livelli primari di S2 **MONTH_N (140 celle) e MONTH_S (92 celle)**, mese civile ×
  emisfero con almeno 3 regioni del campione R1, ε_c = Σ Φᵢ eᵢ / Σ Φᵢ (eq. 13/24), mesi 2011-02…2026-03 (`S2.setup()`,
  conteggi verificati).
- **Regioni (test 3):** livello R1 di S2 (1938 regioni, cicli 24–25), con tilt in convenzione di Joy firmata, sin|λ| e Hᵢ
  dalla stessa lettura del runner usata da B (`read_response` di `scripts/eq8_hmi_r1_observed.py`).
- **HARP (previsione 3):** campione di H8 (`H8.regions()`: R1 con il campione comune di C, 2304 HARP prima delle esclusioni),
  risposta y = Φ d cos λ sin α H / 10³⁰ Mx cm, modello e bootstrap di H8 (blocchi di 26 CR); cambia solo l'attività.
- **Predittori** (S2 § 2, serie «segno dopo la lisciatura» senza segno): A = SG₇(√SSN_h) (|T|) e Ȧ al giorno, mensili per
  emisfero (`S2.monthly_columns(S2.ssn_raw())`). Celle e regioni: valore del mese. HARP di H8 (indicizzate per CR): A e Ȧ
  interpolati linearmente al centro della CR (`S2.interp_months`, come le celle CR di S2); in H8 «T» = A e «rate_signed» = Ȧ
  (crescita se Ȧ > 0). Colonna firmata del test 3: χ_s = s(m)·Ȧ con il segno temporale di S1 (`S2.signed_columns`).
- **Fasi:** colonne `cycle` (ciclo di calendario di S1) e `phase` (minimo, salita, massimo, declino) di
  `results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv`, canale dell'emisfero della cella (impronta verificata contro
  `RUN_RECEIPT_S1.json`). Unità del test 2: u = (emisfero, ciclo di calendario S1).

## 2. Statistiche

- **P₂ — test 2, eq. (20)** (Nord e Sud). In ogni unità u una fase è *valida* se ha almeno 3 celle. p*(u) = la fase valida con
  la mediana di |Ȧ_c| più alta fra le sue celle (fissata sui predittori del campione osservato; parità alla fase che viene
  prima nel ciclo). Con ε̄_p media semplice delle celle della fase: **P₂ᵐⁱⁿ(u) = ε̄_{p*} − min delle ε̄_p delle altre fasi
  valide** (primaria: forma letterale «l'efficienza è minima dove |χ| è massimo») e P₂ᵐ(u) = ε̄_{p*} − media delle altre
  (secondaria); P₂,h = media semplice sulle unità con p* valida e almeno un'altra fase valida. **Previsione: P₂ᵐⁱⁿ < 0** (e
  P₂ᵐ < 0). Descrittivo: in quante unità ε̄_{p*} è la minima; tabella unità × fase (celle, ε̄, mediane di A e |Ȧ| delle celle
  e, per la fase intera, di S1_PHASES). **Copertura parziale, dichiarata:** il tratto HMI 2011–2026 non copre tutte le fasi
  dei due cicli; dai soli metadati, solo l'unità Sud–ciclo 25 ha tutte e quattro le fasi valide; il test confronta le fasi
  valide di ciascuna unità. Inoltre il campione R1 congelato (ereditato da S2) **non ha regioni al Sud nel 2024**: il
  proxy magnetico mascherato del disegno R1 ha «insufficient_support» al Sud dalla CR 2286 (esclusione del disegno, non della
  SSN); al Sud la fase «massimo» del ciclo 25 ha quindi 3 celle e la fase «declino» 5 (2025-11…2026-03). Nelle repliche
  bootstrap in cui p*(u) non è valida in nessuna unità la statistica non è definita (replica degenere, contata).
- **D₂ — previsione 2** (Nord e Sud), tre varianti: **D₂⁺** sulle sole celle in salita (Ȧ > 0; forma letterale «faster-rising»,
  **governa l'esito della previsione 2**), **D₂⁻** sulle celle in declino (Ȧ < 0) e **D₂^|·|** su tutte con |Ȧ| (come B).
  Sul sottoinsieme: quartili di A; entro ogni quartile, metà alta e bassa di |Ȧ| (alta: > mediana del quartile; pari nella
  bassa); D₂ = media sui quartili con entrambe le metà non vuote di [ε̄(alta) − ε̄(bassa)]. Metà invece dei quartili di B
  perché i sottoinsiemi hanno poche celle. **Previsione: D₂ < 0.**
- **F₄ — test 4, eq. (22), e previsione 4** (una sola statistica). Mesi con una cella al Nord e una al Sud; «concorde» se
  l'emisfero con |Ȧ| maggiore ha ε minore, «discorde» se maggiore; pari esclusi. F₄ = concordi / (concordi + discordi).
  **Previsione: F₄ > 0,5.** Descrittivo: correlazione fra i residui di M1 (generatore di S2) del Nord e del Sud nei mesi appaiati.
- **G₃, G₃′ — test 3, eq. (21)** (Nord e Sud insieme, come B). Procedura di `note_test3` di B (emendamento B) con i
  predittori mensili: per ogni blocco fuori campione (anni civili, guardia di 3 CR sugli intervalli e famiglie separate:
  `S2.train_masks` del livello R1) si rifà la legge di Joy (pendenza per l'origine su sin|λ|, per ciclo × emisfero, sole regioni
  Hale, almeno 10 regioni) sul resto; sui residui si adattano composizione + T, composizione + χ_s, composizione + T + χ_s e si
  valutano sul blocco con i pesi di R1. **Primario: T firmato T_s = s(m)·A** (eq. 15); sensibilità: T = A senza segno (come
  B). G₃ = 1 − SSE(χ)/SSE(T) (primaria: «correla più con χ che con T», previsione G₃ > 0); G₃′ = 1 − SSE(T + χ)/SSE(T)
  (secondaria).
- **γ_g, γ_d — previsione 3** (modello di H8 con l'attività mensile SSN): coefficienti di |Ṫ| in crescita e in declino a pari
  T (con T e T², intercette ciclo × emisfero), effetto per scarto interquartile di |Ṫ| in ciascuna fase. **Previsione:
  γ_g < 0 e/o γ_d < 0.**

## 3. Intervalli e lettura

- **Celle (P₂, D₂, F₄):** bootstrap a blocchi mobili di 12 mesi consecutivi sul calendario completo 2011-02…2026-03 (182 mesi,
  lacune comprese, 16 blocchi con l'ultimo troncato a 182 mesi, tutte le celle dei mesi estratti, Nord e Sud insieme; un mese estratto due volte conta due
  volte). Fasi valide, unità, sottoinsiemi e quartili si ricalcolano nella replica (p*(u) resta fissato; un'unità con p*(u) non
  valida si salta).
- **G₃, G₃′:** come B: bootstrap sulle SSE appaiate dei blocchi occupati, rapporto delle somme (a fit fissati).
- **γ_g, γ_d:** come H8: blocchi mobili di calendario di 26 CR, Nord e Sud insieme.
- **Repliche:** 2000 per l'osservato, 999 nelle simulazioni; percentili 2,5 e 97,5; una replica degenere (statistica non
  definita) si scarta e si conta (se > 1 % lo si riporta).
- **Verdetto** di ogni statistica: «coerente con la previsione» se l'intervallo sta tutto dalla parte prevista (P₂, D₂: limite
  superiore < 0; F₄: limite inferiore > 0,5; G₃, G₃′: limite inferiore > 0); «opposto» se sta tutto dalla parte opposta;
  altrimenti «indeciso»; «n.d.» se la statistica osservata o l'intervallo non sono definiti (per la previsione 3: se uno dei
  due coefficienti o dei due intervalli non è definito). Nel bootstrap di G₃ una replica con SSE(T) totale nulla è degenere,
  si scarta e si conta. La calibrazione riguarda solo il
  verso della previsione: un «opposto» osservato si riporta come **descrittivo**. **Previsione 3:** «coerente» se almeno un intervallo fra γ_g e γ_d è tutto negativo e nessuno tutto
  positivo; «opposto» se almeno uno tutto positivo e nessuno tutto negativo; altrimenti «indeciso» (fasi discordanti comprese).

## 4. Calibrazione e potenza

### 4.1 Celle (P₂, D₂⁺, D₂⁻, D₂^|·|, F₄): generatore di S2

- **Generatore:** `results/EQ8_SSN/S2_FORMS/GENERATOR_S2.npz` (residui osservati di M1 per regione; verifica preliminare di S2
  superata in MONTH_N e MONTH_S), con `mean_for` e `noise` di B1, risposta per regione aggregata con `Level.aggregate`.
  Impronta nella ricevuta.
- **Nulli** (nessun termine dinamico), 200 repliche ciascuno: al nodo centrale (s = 1, L = 6) i cinque di B1, M0, M1,
  M3 (ritardo 3), M5 (κ = 3), M5 (κ = 8); inoltre M0 e M1 con la **variante a blocchi** di B1 (`{"boot": "blocks"}`: le righe
  mese × (Nord, Sud) della componente di cella si ricampionano insieme a blocchi, conservando la dipendenza Nord–Sud
  osservata).
- **Alternative:** M2 con δ = 10, 20, 30 % (calo dinamico di B1) al nodo centrale, 200 repliche ciascuna.
- **Calibrazione** (per statistica ed emisfero): «calibrata» se in **ognuno dei sette nulli** il limite superiore di Wilson al
  95 % della frazione di «coerente con la previsione» è ≤ 10 % (criterio dei falsi positivi di S2; con 200 repliche: al più
  11 «coerente»). Le repliche «n.d.» contano al denominatore come non rilevazioni e si riportano; se in un nullo o sotto M2 a
  δ = 20 % superano il 10 % delle repliche, la statistica è «non calibrata». Si riportano anche le frazioni di «opposto».
- **Potenza:** frazione di «coerente» sotto M2 a δ = 20 % (anche 10 e 30 %), con Wilson; «potenza sufficiente» se il limite
  inferiore di Wilson è ≥ 80 % (con 200 repliche: almeno 172).
- **Dipendenza Nord–Sud (verifica quantitativa, governa F₄):** correlazione di Pearson fra le componenti di rumore aggregate
  nelle celle MONTH_N e MONTH_S nei mesi appaiati, in 200 estrazioni della variante a blocchi (semi 44_880_000 + r, solo
  rumore), confrontata con la stessa correlazione dei residui osservati di M1 del generatore (uᵢ + εᵢ di
  `GENERATOR_S2.npz`, aggregati nelle celle; nessuna statistica dinamica). Si riportano anche la frazione di celle appaiate a
  cui la variante a blocchi assegna una componente di cella nulla (riempimento con zero di `noise`), misurata nelle 200
  estrazioni (media e massimo), e il rapporto delle deviazioni standard. Se la correlazione osservata cade fuori dall'intervallo 2,5–97,5 % delle estrazioni, F₄ è «non
  calibrato».

### 4.2 Test 3 e previsione 3: nullo di modello e spostamento circolare

- **Nullo di modello (con dipendenza da T e composizione, senza termine dinamico).** Test 3: sui residui di Joy dell'intero
  campione (pendenza per ciclo × emisfero sulle regioni Hale) si adatta composizione + T_s (pesi di R1): media μᵢ e residui
  ηᵢ; la risposta sintetica è αᵢ* = pendenzaᵢ·sin|λᵢ| + μᵢ + vᵦ₍ᵢ₎ ηᵢ, con vᵦ = ±1 (Rademacher) per **anno civile** (i blocchi
  di S2), che conserva la dipendenza temporale entro l'anno e la dispersione regionale; poi la procedura del § 2 si ripete
  per intero (legge di Joy fuori blocco compresa). Previsione 3: modello di H8 senza i termini in |Ṫ| (intercette ciclo ×
  emisfero, T, T²) adattato su y osservato: μᵢ e ηᵢ; y* = μᵢ + vᵦ₍ᵢ₎ ηᵢ con vᵦ = ±1 per blocchi di 13 CR consecutive dalla
  prima CR del campione. **200 repliche** ciascuno.
- **Spostamento circolare (controllo complementare):** la risposta osservata resta fissa; la tabella mensile dei predittori
  (A, Ȧ e χ_s di entrambi gli emisferi, calcolati sul calendario vero) si sposta circolarmente di k mesi sul tratto in cui A e
  Ȧ sono definiti in entrambi gli emisferi (1992-04…2026-03), con k uniforme fra 36 mesi e (lunghezza − 36), stesso k per i
  due emisferi. **200 spostamenti** per il test 3 e 200 per la previsione 3.
- **Calibrazione:** «calibrata» se sia nel nullo di modello sia nello spostamento il limite superiore di Wilson della frazione
  di «coerente» è ≤ 10 % (stesse regole per le repliche «n.d.» del § 4.1).
- **Potenza (solo previsione 3), per iniezione sul nullo di modello:** y* = μᵢ + vᵦ₍ᵢ₎ ηᵢ − 0,20·zᵢ·μ̄_f, con
  z = clip((|Ṫ| − q₂₅)/(q₇₅ − q₂₅), 0, 1) calcolato nella fase f della HARP (crescita o declino) con i quartili di |Ṫ| della
  fase e μ̄_f la media di μ nella fase (deve essere positiva, altrimenti la potenza è «non definita»): calo del 20 % del
  contributo atteso medio dal primo al terzo quartile di |Ṫ|, dispersione regionale conservata. 200 repliche; potenza =
  frazione di «coerente»; le repliche «n.d.» contano come non rilevazioni e, se superano il 10 %, la potenza è «non
  valutabile».
- Il test 3 non ha una potenza: i suoi esiti restano descrittivi come nelle righe B, H5 e K, con la calibrazione in più.

### 4.3 Esito

Per ogni statistica (ed emisfero): «non calibrato» se la calibrazione fallisce (nessun verdetto; valore e intervallo
osservati solo descrittivi); altrimenti il verdetto osservato; un «indeciso» con potenza insufficiente si scrive «indeciso:
non decidibile per potenza»; un «opposto» si scrive «opposto alla previsione (descrittivo)». Esiti dei punti: test 2 ← P₂ᵐⁱⁿ
(Nord, Sud; P₂ᵐ secondaria); previsione 2 ← D₂⁺ (D₂⁻ e D₂^|·| secondarie); test 4 e previsione 4 (efficienza) ← F₄; test 3 ←
G₃ con T firmato (G₃′ e la variante senza segno secondarie); previsione 3 ← γ_g, γ_d.

## 5. Semi, prodotti, ordine

- **Semi** (blocco 44_800_000–44_899_999, da registrare in `docs/SEED_REGISTRY.md` al congelamento): celle, scenario j (0–4 nulli
  centrali nell'ordine sopra, 5–6 M0 e M1 a blocchi, 7–9 M2 a δ = 10, 20, 30 %), replica r (0–199):
  `default_rng(44_800_000 + 1000·j + r)`, usato prima per il rumore e poi per il bootstrap; test 3: spostamento
  `44_820_000 + r` (k e poi bootstrap), nullo di modello `44_821_000 + r` (segni e poi bootstrap); previsione 3: spostamento
  `44_830_000 + r` (k; bootstrap di H8 con 44_850_000 + r), nullo di modello `44_831_000 + r` (segni; bootstrap 44_851_000 + r),
  iniezione `44_840_000 + r` (segni; bootstrap 44_860_000 + r); verifica Nord–Sud `44_880_000 + r`; osservato: celle
  44_890_000, test 3 44_891_000, previsione 3 44_892_000. Prova a secco con semi 90_700_000 + …, fuori registro e fuori da `results/`.
- **Registrazione e completezza:** ogni replica registra il seme nominale e quello usato (nella prova a secco spostato di
  +45 900 000) e, per la previsione 3, il seme del bootstrap; prima di calibrazione e potenza lo script verifica che le
  repliche siano esattamente quelle previste (3000 semi distinti nella corsa), altrimenti si ferma.
- **Ricevuta:** impronte del protocollo congelato, dello script, di tutti gli script `scripts/eq8_*.py` caricati (diretti e
  indiretti), dei file d'ingresso di S2 e di H8 (le loro liste), dei prodotti S1, del generatore, della ricevuta e della
  verifica preliminare di S2; al congelamento e alla corsa si ripetono le verifiche di provenienza di S2 (ricevuta, C1, SILSO)
  e di H8 (ricevuta di C).
- **Prodotti** in `results/EQ8_SSN/S4_TESTS/`: `FREEZE_S4.json` (impronte del protocollo congelato, dello script, degli script
  importati, dei file S1/S2/H8 usati e del generatore), `REPLICATES_S4.jsonl` (ripresa per chiave sul seme),
  `S4_PHASE_TABLE.csv`, `S4_SUMMARY.json` (calibrazione, potenza, osservato, esiti).
- **Ordine:** selftest e prova a secco ridotta su risposte sintetiche → ACCETTO di Codex su protocollo e codice →
  congelamento → simulazioni e spostamenti → calibrazione e potenza → solo dopo, statistiche osservate → riconteggi
  indipendenti di Codex e di Claude → righe D (§ 7.2, § 7.3, § 7.4, previsioni 2, 3 e 4) e § 32 del programma.
- **Lettura:** neutra; un «indeciso» non è una prova di assenza dell'effetto; nessuna affermazione causale; τ non stimato.
