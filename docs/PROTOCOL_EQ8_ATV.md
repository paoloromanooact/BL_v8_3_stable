**CONGELATO il 24/12/2026 alle 20:32, rev. 2** (Claude e Codex). Protocollo: MODIFICO al giro 1, **ACCETTO al giro 2** (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_ATV_PROTOCOLLO_R2.txt`); codice `scripts/eq8_atv_lik.py`: MODIFICO al giro 1, **ACCETTO al giro 2** (`RISPOSTA_CODEX_ATV_CODICE_R2.txt`), selftest OK (127 s). Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12) e programma P5b approvato (rev. 7). Testo identico alla bozza rev. 2 (`docs/PROTOCOL_EQ8_ATV_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Equazione (8), A-T-V — verosimiglianza calibrata delle due forme e di τ con T da SSN mensile (01b) e dalle aree (09) (BOZZA rev. 2)

Bozza di Claude, 24/12/2026 sera (sessione autonoma per il programma P1–P10). **Non congelata.** Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo **P5b** (protocollo e codice appena A-L è congelato; corsa in catena dopo A-L). A-T è
congelato e non si cambia (`docs/PROTOCOL_EQ8_AT.md`): A-T-V è un **passo nuovo**, sugli stessi dati, con la stessa verosimiglianza a
rumore fisso e lo stesso generatore, che aggiunge l'analisi di verosimiglianza calibrata dell'estensione del 24/12 (test Λ, O2 e O3 per
inversione) agli obiettivi O1–O3 del § 16 del programma generale. Struttura ripresa dal protocollo A-L congelato
(`docs/PROTOCOL_EQ8_AL.md`, §§ 4–5), adattata al rumore fisso. Revisione con Codex fino ad ACCETTO, poi codice
`scripts/eq8_atv_lik.py`, congelamento (via permanente di Gianluca dopo l'ACCETTO), corsa in catena dopo A-L. **Rev. 2:** recepito il
MODIFICO di Codex al giro 1 (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_ATV_PROTOCOLLO_R1.txt`: sigle e riferimenti al codice;
quantili per verità, verifica e cascata di O2 anche nella potenza, c(0) = c₂₁ con le nulle con famiglia, insieme e copertura di O3; δ e τ
come parametri del generatore a livello R1, controlli di D, aggregazione e maschere, solo l'indicatore del profilo (a, b) prima di O2; BIC
su n rotazioni e confronto descrittivo con i §§ 6.3–6.4; ordine delle verità e controlli dei semi).

## 0. Punto della nota, domanda, stato

- **Punti della nota.** § 3, **eq. (8) nelle due forme** (forma 1, eq. 1, M1; forma 2, eq. 2, M2; M0 senza quenching) e **stima di τ**
  (eq. 2, 4, 17); eq. (5) e (15)–(16) per T e Ṫ; § 7.1 (test 1, eq. 18 contro eq. 19) come contesto.
- **Domanda.** Con T dalla SSN mensile (01b) e dalle aree (09), sull'efficienza BL HMI del passo A: (a) Λ₂₁ (forma 2 contro forma 1) e
  Λ₁₀ (forma 1 contro M0), calibrati per simulazione, rifiutano la forma più semplice? (b) fino a quale calo dinamico δ i dati escludono
  la forma 2 (O2 per inversione)? (c) τ ha un insieme di confidenza calibrato, chiuso e lontano dai bordi (O3 per inversione)?
- **Stato: post hoc, non cieco (dichiarato).** La risposta HMI è stata analizzata in B, C1, H3, H4, H8, A, A-T; per 01b e 09 BIC e R(τ)
  sono nel resoconto (§§ 6.3–6.4) e i fattori di Bayes nel § 6.6 e in A-T. Nessun esito è confermativo.
- **SSN:** eccezione autorizzata da Gianluca il 21/12 per i passi dell'eq. (8); `SIGNED_CR_FINAL` non si usa (controllo con audit hook
  come in A-L, sul solo `SIGNED`).
- **Eccezione alla regola (i) del § 16** (generatore dai residui di M1): come A-T si riusa il generatore E-b congelato, per restare
  confrontabili con A-T (programma P5b). Dichiarata.

## 1. Dati, livelli, verosimiglianza (importati da A-T senza modifiche)

- Risposta, livelli (**C2 primario**, R1 sensibilità), maschere, chiavi e numerosità di A-T (01b: 254 celle C2 e 1931 regioni R1; 09: 125 e
  920), predittori T e Ṫ per proxy, riferimenti T_med, q₁, q₃ per proxy (`eq8_at_bayes.setup`); verosimiglianza gaussiana a rumore fisso
  del passo A (`eq8_a_bayes.Precomp`, covarianza aggregata esatta per C2), con **β profilato** (`Precomp.ll(y, profiled=True)`).
  La risposta osservata si legge solo dopo la calibrazione (come A-T).
- **Parametri:** c = calo quasi statico a T_med, a = c/((1 − c) t_med²), b = a τ² (passo A); δ(c, τ) = calo a T_med fra i quartili di |Ṫ|
  (`eq8_a_bayes.delta_ab`); τ(c, δ) per proxy dall'inversione esatta di δ (b = δ(1 + a t_med²)/((r₃² − r₁²) − δ r₃²), τ = √(b/a)), verificata
  nel selftest contro `eq8_hmi_r1.tau_for` a c = 0,10.

## 2. Statistiche di verosimiglianza (come A-L § 4, a rumore fisso)

- **Valori del disturbo c (definiti qui una volta):** C_N = {0,05; 0,10; 0,25; 0,45}. Tutte le soglie sono, per proxy e livello, il
  **massimo dei quantili 95 % (`method="higher"`) calcolati separatamente per ciascuna verità** dell'insieme indicato, sulle sue repliche
  di calibrazione; ogni verifica usa le repliche di verifica (distinte) di ciascuna verità.
- **Griglia dei massimi:** c sulla griglia del passo A (0; 0,02; …; 0,80) più i nodi di C_N; τ sulla griglia del passo A
  (31 nodi regolari in log₁₀ τ su [0,05; 10] anni più gli estremi dei prior) più i nodi esatti di O3 del proxy; più i nodi esatti di
  frontiera (c, τ(c, δ₀)) per ogni c > 0 della ricerca e ogni δ₀ ammissibile in [0,05; 10] anni. La stessa griglia estesa dà il massimo
  libero ℓ̂(M2) e, filtrata, ogni massimo vincolato; δ ≥ δ₀ − 10⁻¹²; |Λ| ≤ 10⁻⁹ → 0, Λ < −10⁻⁹ ferma il calcolo.
- **Λ₂₁ = 2[ℓ̂(M2) − ℓ̂(M1)], Λ₁₀ = 2[ℓ̂(M1) − ℓ̂(M0)]** (M2 include gli assi). Soglie: c₂₁ sulle verità **M0, M1 con c ∈ C_N, M0 con
  famiglia e M1 (c = 0,10) con famiglia**; c₁₀ sotto M0 e M0 con famiglia. **Verifica** su repliche distinte: rifiuti erronei
  ≤ 62/1000 in ciascuna nulla (Wilson riportato), altrimenti «non calibrato». **Potenza** adeguata se il limite inferiore di Wilson è
  ≥ 80 % sotto M2 a δ = 20 % (c = 0,10) per Λ₂₁ (criterio decisionale) e sotto M1 (c = 0,10) per Λ₁₀; per Λ₂₁ la potenza a δ = 30 % (e a
  τ = 1 anno) si riporta con Wilson accanto. Letture come A-L § 4.
  Λ₂₁ misura il miglioramento del fit sul campione e non sostituisce O1.
- **O1: «O1 non valutato con calibrazione».** Motivo: i modelli M3 (ritardo) e M5 (memoria) del § 16 esistono solo come predittori della
  versione 03 (B_r HMI) negli export congelati del runner; per 01b e 09 non hanno una forma concordata, e il disegno di A-T non ha blocchi
  fuori campione calibrati. (P10b tratterà Λ₂₁ su HMI 03.)
- **O2:** δ₀ ∈ {0,10; 0,20; 0,30; 0,50}; Λ_up(δ₀) = 2[ℓ̂(M2) − max_{δ ≥ δ₀} ℓ]; c(δ₀) = massimo dei quantili 95 % sulle repliche di
  calibrazione di tutte le verità del reticolo con δ ≥ δ₀; rifiuto di δ ≥ δ₀ solo se rifiutati anche tutti i δ₀′ > δ₀ (cascata, applicata
  allo stesso modo nell'osservato, nelle verifiche e nella potenza); **verifica:** sulle repliche di verifica di ciascuna verità con
  δ ≥ δ₀, falsi rifiuti ≤ 62/1000 (Wilson riportato); δ₀ calibrato solo se la verifica passa per tutte quelle verità, e la dicitura «95 %
  calibrato» è bloccata a cascata per i δ₀′ < δ₀; δ_up = il più piccolo δ₀ rifiutato e calibrato a cascata (come A-L), altrimenti «nessun
  margine dichiarabile». **O2 superato** se tutti i δ₀ sono calibrati e sotto M1 (c = 0,10) il rifiuto (con cascata) di δ ≥ 0,20 ha
  limite inferiore di Wilson ≥ 80 %.
- **O3 per inversione:** nodi τ_j ∈ {0 (M1); 0,05; 0,25; 0,5; 1; 2; τ₂₀; 3; τ₃₀; 5; 10} anni (τ₂₀, τ₃₀ del proxy a c = 0,10); Λ_τ(τ_j) =
  2[ℓ̂(M2) − max(ℓ(M0), max_{c > 0} ℓ(c, τ_j))]; c(τ_j) sulle verità con τ = τ_j e c ∈ C_N; **per τ_j = 0, Λ_τ(0) = Λ₂₁ e c(0) = c₂₁**, e la
  verifica del nodo zero è quella di Λ₂₁ su tutte le sue nulle (M0, M1 con c ∈ C_N, M0 e M1 con famiglia). τ_j entra nell'insieme se
  Λ_τ(τ_j) ≤ c(τ_j); l'insieme si riporta nodo per nodo (componenti disgiunte conservate) con l'inviluppo; un insieme vuoto non ha
  inviluppo e si legge «insieme vuoto, τ non identificato». Verifica per nodo: esclusioni erronee ≤ 62/1000 per ogni verità del nodo.
  **Identificazione:** Λ₂₁ > c₂₁, insieme non vuoto, connesso, con inviluppo in [0,5; 5] anni, e profilo (a, b) del passo A con
  {Δ log L ≤ 3} lontano da assi e bordi. **Criterio per scenario O3:** rilevazione e identificazione congiunte su 1000 con limite
  inferiore di Wilson ≥ 80 %; copertura (τ vero nell'insieme) fra le repliche rilevate e identificate (almeno 50) con Wilson bilaterale
  95 % di limite inferiore ≥ 0,80 e superiore ≥ 0,90, altrimenti «copertura non verificabile»; copertura anche prima della selezione, con
  denominatori (come A-L § 4).
  Superato per un proxy solo se vale nei tre scenari O3 al livello C2.
- **BIC e R(τ) (descrittivi):** BIC = −2ℓ̂ + k ln n_CR, con n_CR = numero di rotazioni distinte dopo la maschera (per proxy e livello) e
  k = p, p + 1, p + 2 per M0, M1, M2 (p colonne di composizione; il rumore è fisso); ΔBIC(M1 − M0), ΔBIC(M2 − M1). R(τ_j) =
  exp(ℓ_τ(τ_j) − ℓ̂(M2)) sui nodi di τ della griglia prodotto, con **denominatore** ℓ̂(M2) sulla griglia estesa; si indica se il massimo
  cade su un nodo di frontiera non mostrato nel profilo. Accanto si riportano i valori dei
  §§ 6.3–6.4 del resoconto (`results/EQ8_BIC/BIC_TAU_BY_T_VERSION.csv` e `BIC_TAU_CURVES.csv`: BIC = n ln(SSE/n) + k ln n con n = rotazioni
  distinte e il fit del runner), dichiarando che le due definizioni differiscono; il confronto descrittivo riporta per ciascuna il segno
  dei due ΔBIC, il modello preferito (BIC minimo fra M0, M1 e il migliore M2) e la forma del profilo di τ sui tempi comuni (R in entrambe
  le definizioni ai τ del runner compresi in [0,05; 10] anni, con il nostro profilo interpolato in log τ, e il τ del massimo in ciascuna),
  indicando concordanze e divergenze.
- **Confronto con A-T:** accanto a ogni lettura di Λ si riportano i fattori di Bayes osservati e la loro lettura calibrata di A-T
  (`results/EQ8_AT/SUMMARY_AT.json`), senza regola congiunta.
- **Pubblicazione di τ (fissata prima delle simulazioni):** τ si riporta come stima solo se Λ₂₁ > c₂₁ con test calibrato, O3 per inversione
  superato con verifica per nodo e identificazione per inversione sull'osservato; altrimenti «τ identificato sul dato, stima non
  riportabile» o «τ non identificato sul dato», con le condizioni mancanti; con O3 superato e identificazione osservata si riportano nodi
  e inviluppo. **Accesso al fit:** argomenti dei massimi (ĉ, τ̂, δ̂, β̂) solo con O2 superato; prima solo i valori dei massimi necessari ai
  test e, dal profilo (a, b), solo l'indicatore «l'insieme {Δ log L ≤ 3} tocca assi o bordi».

## 3. Verità e generatore

- **Generatore E-b congelato di A-T** (`eq8_at_bayes.gen_y`): y = μ₀/D_verità + σ(Φ)ε ricentrato + u_{h,CR} AR(1) (+ famiglia N(0, v/2)
  nelle varianti con famiglia), D_verità = 1 + a(t² + τ² r²) con T e Ṫ del proxy alle righe R1 originarie (D = 1 dove il proxy manca);
  ricentraggio → aggregazione C2 → maschere → analisi, come A-T. Il calo è iniettato esattamente nel denominatore delle righe R1 con
  predittori validi; in C2 si aggregano risposte regionali con denominatori diversi (comprese 2 regioni di 01b e 3 di 09 con D = 1).
  **δ e τ sono parametri del generatore a livello R1** e come tali si leggono anche nella copertura e nella potenza a livello C2; nessun
  controllo di realizzazione come in A-L (dichiarato). Il selftest verifica D per tutte le verità, l'aggregazione e le maschere.
- **Reticolo per proxy** (come A-L § 5): M0; M1 con c ∈ C_N; M2 nodi di O3 (c ∈ C_N × τ ∈ {0,05; 0,25; 0,5; 1; 2; τ₂₀; 3; τ₃₀; 5; 10});
  M2 frontiere di O2 (c ∈ C_N × δ₀, τ = τ(c, δ₀) se in [0,05; 10] anni e non coincidente con un nodo); **M0 con famiglia e M1 (c = 0,10) con
  famiglia** (come A-T). Insiemi: scenari O3 = M2 a c = 0,10 con τ₂₀, τ₃₀, τ = 1 anno; alternativa di Λ₁₀ = M1 a c = 0,10. τ impliciti di A-T:
  01b 2,7514 e 3,6366 anni, 09 1,4285 e 1,8829 anni (ricontrollati).
- **Repliche:** per proxy e verità 1000 di calibrazione e 1000 di verifica; R1 e C2 dalla stessa replica; profilo (a, b) nelle repliche di
  verifica degli scenari O3, per livello.

## 4. Semi, codice, costo, ordine

- **Semi:** 45_900_000–46_199_999 (verificati liberi con grep il 24/12; da registrare al congelamento): proxy p = 0 (01b), 1 (09), verità t
  nell'ordine fissato nel § 3 e nella ricevuta (M0; M1 con c crescente; nodi di O3 per c, poi τ crescenti; frontiere di O2 non coincidenti
  per δ₀, poi c crescenti; M0 con famiglia; M1 con famiglia), con t < 75 per proxy (verificato), tipo k = 0 (calibrazione), 1 (verifica):
  45_900_000 + 150_000·p + 2000·t + 1000·k + r, r = 0–999. Prova a secco: base 93_000_000 (fuori registro), risposta sintetica
  93_290_000. Al congelamento: semi espansi distinti, compreso il seme della risposta sintetica, e disgiunti da quelli di prova.
- **Codice:** `scripts/eq8_atv_lik.py`, nuovo; importa senza modificarli `eq8_at_bayes`, `eq8_a_bayes` (e le loro dipendenze). Comandi
  `selftest` (τ(c, δ) contro `tau_for`; profilo uguale a `ab_profile_pre` e al calcolo diretto; riga c = 0 uguale a M0; Λ ≥ 0; semi;
  nessun file SIGNED aperto), `timing`, `freeze`, `run` (ricevuta → repliche per chiave con ripresa → soglie e `CALIBRATION_ATV.json`
  scritto con impronta **prima** della risposta osservata → osservato → `SUMMARY_ATV.json`), `run --dry-synthetic --out /tmp/...`.
- **Costo:** dal timing (un processo), scritto qui prima del congelamento; atteso dell'ordine di A-T per replica (~0,05–0,1 s per livello)
  per ≈ 2 × 61 × 2000 = 244 000 repliche.
- **Esecuzione:** in catena dopo A-L (programma §§ 2, 5): parte solo con protocollo e codice congelati dopo l'ACCETTO di Codex, A-L
  terminato con codice 0 (riga in `al_corsa.log`), `RUN_RECEIPT_AL.json` presente con impronte verificate, nessuna riga d'arresto nel log di
  A-L, lock S5 atteso e tenuto per tutta la corsa; unità con `MemoryMax=12G`, `MemorySwapMax=0`; senza scadenza; ripresa per chiave.
- **Ordine:** Codex sul protocollo fino ad ACCETTO → codice, selftest, prova a secco, timing → Codex sul codice fino ad ACCETTO →
  congelamento → corsa → riconteggi di Claude e di Codex → programma § 35 e righe D, solo con testo rivisto da Codex.
