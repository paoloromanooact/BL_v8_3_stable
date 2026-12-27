**CONGELATO il 27/12/2026 alle 10:38, rev. 3** (Claude e Codex). Proposta di Claude; protocollo: Codex MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10B_PROTOCOLLO_R3.txt`); dopo l'ACCETTO è stato aggiunto solo il costo misurato nel § 5 (visto da Codex nella revisione del codice); codice `scripts/eq8_p10b.py`: MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`RISPOSTA_CODEX_P10B_CODICE_R3.txt`), selftest OK. Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12) e programma rev. 7 (P10b). Testo identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_P10B_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Equazione (8), P10b — test Λ₂₁ calibrato sul nullo composito per HMI 03 (forma 2 contro forma 1), con verifica indipendente (BOZZA rev. 3)

Bozza (proposta) di Claude, 27/12/2026, sessione autonoma `reviews/AUTONOMA_20261224_AT/`. **Non congelata.** Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo **P10b** e § 7 (**Claude propone, Codex rivede**); programma statistico R2
(`reviews/REVISIONE_MUTUA_EQ8_STAT_20261224/PROGRAMMA_EQ8_STAT_R2.md`, § 2). La sintesi P7 (`reviews/AUTONOMA_20261224_AT/SINTESI_AT_AL.md`,
§ 5) ha documentato che manca una calibrazione equivalente di Λ₂₁ sullo stesso campione HMI 03 e con lo stesso disegno: P10b non si salta.
Predittori da P10a (`docs/PROTOCOL_EQ8_P10A.md`, § 6): primario C2, `T0` e `R7` SG7 del passo A; P10a ha trovato E0 superato e, sotto il
rumore di riferimento E2 (sensibilità), Ṫ non recuperato entro le tolleranze (questo protocollo lo usa nel § 4). **Rev. 2:** recepito il
MODIFICO di Codex al giro 1 (`RISPOSTA_CODEX_P10B_PROTOCOLLO_R1.txt`, otto punti). **Rev. 3:** recepito il MODIFICO al giro 2
(`RISPOSTA_CODEX_P10B_PROTOCOLLO_R2.txt`: controllo numerico, adeguatezza del rumore, δ irraggiungibili nel § 4, costo).

## 0. Punto della nota, domanda, stato, ambito

- **Punti della nota.** § 3, **eq. (8) nelle due forme** (forma 1: eq. 1, M1; forma 2: eq. 2, M2; M0 senza quenching); § 7.1, test 1
  (eq. 18 contro 19); efficienza dell'eq. (7) e (13); T e Ṫ dell'eq. (5), (15)–(16). **P10b non fornisce una stima di τ** (eq. 2, 4, 17):
  quella è P10c.
- **Domanda.** Sull'efficienza BL HMI con T da B_r HMI mascherato (versione 03), il test Λ₂₁ = 2[sup ℓ₂ − sup ℓ₁], calibrato per simulazione
  sul nullo composito e verificato con semi distinti, rifiuta la forma 1 a favore della forma 2? Per dichiarare la forma 1 serve anche
  Λ₁₀ = 2[sup ℓ₁ − ℓ₀] contro M0.
- **Stato: post hoc** (la risposta HMI è stata analizzata in B, C1, H3, H4, H8, A, A-T, A-T-V). Nessun esito confermativo.
- **Ambito (da scrivere in ogni lettura):** il controllo dei falsi positivi vale per i **nove scenari nulli verificati**, condizionatamente
  al disegno 03, ai predittori fissati e alla covarianza prefissata del passo A. **C2 è l'unico livello decisionale**; R1 è sensibilità con
  soglie proprie, sulla stessa risposta sintetica per replica, e non riapre un arresto di C2. La sensibilità alla spline di P10a (colonne
  ricostruite dal proxy osservato con la spline, `scripts/eq8_p10a.py`) si calcola su C2 con soglie proprie, sulle stesse repliche, ed è
  descrittiva. La calibrazione si pubblica **sempre** come condizionata al predittore fissato.

## 1. Dati, verosimiglianza, griglia dei massimi

- Risposta, livelli, composizione, rumore fisso e verosimiglianza del passo A (`scripts/eq8_a_bayes.py`: `setup("hmi")`, `Precomp`,
  `g_of`, `ab_axes`, `a_of_c`), log-verosimiglianza con β profilato `A.Precomp(d, theta, gs).ll(y, profiled=True)`, importati senza
  modifiche. Il rumore è prefissato (s₀, q, v, φ, w del passo A = generatore E-b, w = v/2): l'inferenza è condizionata a esso (R2 § 2).
- **Adeguatezza del rumore (R2 § 2, prima del verdetto).** Il passo A (`docs/PROTOCOL_EQ8_A_BAYES.md` § 2) documenta per HMI solo una
  **sensibilità descrittiva** con rumore stimato per REML sotto M0 (`results/EQ8_A_BAYES/HMI/SUMMARY_A.json`, `sensitivity_reml_noise`:
  s₀ 19,2 contro 20,5 Mm; q 0,16 contro 0,13; v 10,6 contro 194,9 Mm²; φ 0,48 contro 0,18; w 49,3 contro 97,5 Mm²), **senza un criterio
  d'adeguatezza** applicabile al disegno 03. La verifica richiesta da R2 non è quindi documentata: **l'accesso alla risposta osservata di
  P10b resta chiuso in ogni caso** (anche se calibrazione e potenza passassero); si riportano i risultati sintetici e il manifest registra
  questo riferimento. Un controllo d'adeguatezza nuovo richiederebbe un nuovo protocollo.
- **Griglia:** esattamente `grids` e `node_table` di `scripts/eq8_atv_lik.py` con il riferimento della versione 03 (T_med e quartili di
  |Ṫ| del passo A; arrotondamenti, δ₀ = {10, 20, 30, 50} %, limiti [0,05; 10] anni, nodi di frontiera e deduplicazione come in A-T-V). Valori
  della versione 03 calcolati da Codex dai predittori a c = 0,10: **τ₂₀ ≈ 2,9494 anni, τ₃₀ ≈ 3,8859 anni**; il manifest registra i valori
  non arrotondati con a, b e unità.
- **Supremi:** ℓ₀ = ℓ(M0); sup ℓ₁ = massimo sui nodi M1 (c > 0, b = 0) e M0; **sup ℓ₂ = massimo sull'unione** di tutti i nodi della griglia
  (interni, assi, frontiere) e della **chiusura di sola derivata** a = 0, b ∈ i 40 valori positivi di `ab_axes` (`g_of(d, 0, b=b)`).
  Il ramo che realizza sup ℓ₂ si registra (interno, asse, frontiera, sola derivata; con parità entro 10⁻⁹ tutti i rami compatibili). Il
  tratto a > 0, τ > 10 anni resta fuori dalla griglia (dichiarato). |Λ| ≤ 10⁻⁹ → 0; Λ < −10⁻⁹ ferma il calcolo (annidamento); niente χ².
- **Controllo numerico (prima del verdetto, C2):** repliche di verifica con massimo su un bordo della griglia (c = 0,80; τ = 0,05 o 10
  anni; b massimo) o vicine alla soglia del rispettivo test (|Λ − c|/c < 0,1 se c > 0; Λ ≤ 0,02 se c = 0), fino a 200 per scenario (le prime
  in ordine di r); ricalcolo su una **griglia fine che contiene quella originaria** (tutti i nodi speciali, di frontiera e i 40 valori
  positivi di b) più c a passo 0,01, 61 nodi regolari di τ e 81 valori di b; tolleranza 0,02 su Λ. Se la classificazione cambia in più
  dell'1 % delle repliche controllate di uno scenario, **oppure** se uno scarto oltre tolleranza resta irrisolto dopo il ricalcolo (cioè lo
  scarto fra griglia fine e una seconda griglia fine a passo dimezzato supera ancora 0,02), «errore numerico irrisolto» → arresto del
  verdetto. Valori non finiti → arresto.

## 2. Generatore e verità (componenti A/E-b compatibili)

- **Generatore E-b del passo A** (eccezione dichiarata alla regola (i) del § 16): una funzione locale riproduce `eq8_at_bayes.gen_y`
  (stesse estrazioni e stesso ordine; uguaglianza verificata nel selftest a φ = 0,18) con φ dell'AR(1) di cella come parametro, **a varianza
  stazionaria v invariata**; ricentraggio pesato, termine di famiglia, aggregazione C2 e maschere come in A-T.
- **Nullo composito (t = 0–8):** M0; M1 con c = 0,05, 0,10, 0,25, 0,45; M0 e M1 (c = 0,10) con famiglia; M0 e M1 (c = 0,10) con persistenza
  φ = 0,4 (scenario obbligatorio di E-b). D = 1 + a (T0/√10)² sulle righe R1 originarie, a = `a_of_c(c, t2_med)` (riferimento T0 di A).
- **Alternative primarie (t = 9, 10):** M2 a c = 0,10 con δ = 20 % (τ₂₀) e 30 % (τ₃₀): D = 1 + a[(T0/√10)² + τ²(R7/√10)²].
- **Curva di potenza (t = 11–42, descrittiva):** c ∈ {0,05; 0,10; 0,25; 0,45} × τ ∈ {0,25; 0,5; 1; 2; τ₂₀; 3; τ₃₀; 5} anni, tolte le due
  primarie (30 verità), più δ = 10 % e 50 % a c = 0,10 (2 verità).
- **Sola derivata (t = 43, 44):** D = 1 + b (R7/√10)² con b = δ/[(1 − δ) q₃² − q₁²], q₁, q₃ = quartili di |R7|/√10 per giorno, δ = 20 % e
  30 %; generata esplicitamente (la `truth_D` di A-T-V restituirebbe 1 con c = 0); calo verificato; τ indefinito.
- **Specificità (t = 45, 46):** M3: D = 1 + a₀,₁₀ (T3/√10)² (ritardo di tre rotazioni); M5: D = 1 + a₀,₁₀ (M5/√10)² (memoria con κ = 5);
  a₀,₁₀ = `a_of_c(0.10, t2_med)` riferito a T0 (il 10 % è su quella scala); chiavi, valori finiti e campione comune verificati prima
  dell'aggregazione.

## 3. Calibrazione, verifica, potenza, specificità e sequenza decisionale (C2)

- **Repliche:** nullo 2000 di calibrazione e 2000 di verifica per verità (semi distinti); primarie 2000 di verifica; curva, sola derivata,
  M3, M5 1000 di verifica. In tutto **76 000 risposte appaiate C2/R1**.
- **Soglie:** c₂₁ = massimo sulle 9 nulle del quantile 97,5 % (`method="higher"`) di Λ₂₁ di calibrazione; c₁₀ = massimo del quantile
  97,5 % di Λ₁₀ su M0, M0 con famiglia, M0 con persistenza. Rifiuto stretto (Λ > c). Per R1 e per la spline soglie proprie con la stessa
  regola.
- **Limiti simultanei (Clopper–Pearson unilaterali, Bonferroni per famiglia dichiarata), conteggi esatti con 2000 repliche:**

  | Criterio | Famiglia | Condizione per scenario |
  |---|---|---:|
  | Falsi positivi Λ₂₁ | 9 nulle, livello 1 − 0,05/9 | ≤ 75 su 2000 |
  | Falsi positivi Λ₁₀ | 3 nulle, livello 1 − 0,05/3 | ≤ 79 su 2000 |
  | Potenza Λ₂₁ | 2 alternative, livello 1 − 0,05/2 | ≥ 1636 su 2000 |
  | Potenza Λ₁₀ | M1 c = 0,10, livello 1 − 0,05 | ≥ 1630 su 2000 |
  | Falsa attribuzione (M3, M5) | 2 scenari, livello 1 − 0,05/2 | ≤ 81 su 1000 |

  Gli esiti ai bordi (k = 0 o k = n) si trattano con i limiti esatti. Dimensionamento (Codex): con tasso vero 2,5 % una verifica passa a
  soglia fissata con probabilità 99,97 % (circa 99,1 % per una nulla isolata considerando la soglia casuale); con tasso vero 3,7 % passa con
  probabilità 57,7 % (75/2000 = 3,75 % è il massimo **osservato** ammesso); con potenza vera 83 % le due alternative passano insieme circa
  l'86 % delle volte. Probabilità d'arresto accettata.
- **Sequenza decisionale (C2), scritta con impronta prima di ogni accesso alla risposta osservata:**
  1. calibrazione di Λ₂₁ fallita → «non calibrato»: **nessun test osservato** (né Λ₂₁ né Λ₁₀);
  2. potenza di Λ₂₁ insufficiente → «non decidibile per il contrasto previsto»: **nessun test osservato**;
  3. controllo numerico irrisolto → arresto;
  4. adeguatezza del rumore non documentata (§ 1) → **nessun test osservato** (è il caso attuale: i punti seguenti restano scritti per
     completezza);
  5. altrimenti Λ₂₁ osservato: > c₂₁ → «componente dinamica preferita nella famiglia ampliata (verosimiglianza calibrata, condizionata al
     predittore fissato)», **da solo insufficiente per dichiarare M2 fisica** e distinto da O1; ≤ c₂₁ → «nessun rifiuto della forma 1, al
     livello rilevabile»; la **forma 1** si dichiara solo se anche Λ₁₀ è calibrato, ha potenza e rifiuta M0; negli altri casi la forma 1
     resta indeterminata;
  6. la specificità accompagna ogni lettura: «falsa attribuzione controllata» se M3 e M5 rispettano il limite, altrimenti «ambiguità con
     ritardo o memoria» accanto al verdetto.
  In ogni caso si riportano curva di potenza, falsi positivi, errori numerici, R1 e spline.

## 4. Disegno con errore del proxy (secondario, esplorativo)

- **Verità latenti:** le 9 primarie di P10a (j = 2, 8, …, 50; indice compatto l = 0–8). **Verità di risposta (m = 0–5):** M0; M1 con
  c = 0,05, 0,10, 0,25, 0,45; M2 a c = 0,10 con δ = 20 %. Per ogni latente: riferimento (T_med, quartili di |Ṫ|) calcolato con la regola di
  A sulle celle dai valori analitici alle posizioni delle righe; D dai valori analitici; se `tau_days(0,10; 20 %)` del latente è
  indefinito (δ irraggiungibile) o cade fuori da [0,05; 10] anni, **solo** la verità M2 di quel latente si salta e si registra; il contrasto
  effettivo si registra sempre. Ogni ricostruzione deve consentire i nodi obbligatori τ₂₀ e τ₃₀ della griglia (`grids` di A-T-V con il
  riferimento ricostruito); se manca un nodo obbligatorio la replica si registra come «ricostruzione fallita» e si riportano i denominatori
  effettivi.
- **Replica:** proxy grezzo con l'errore E2 di P10a (flusso casuale separato), ricostruzione completa SG7 di entrambe le colonne del fit e
  del riferimento della griglia con la stessa regola sulle righe ricostruite, nuovo `Precomp` su C2; rumore E-b indipendente; la stessa
  ricostruzione del proxy è appaiata fra le sei verità di risposta. **200 repliche** per (l, m), solo C2: al massimo 10 800 analisi
  (200 in meno per ogni latente escluso da M2).
- **Lettura (esplorativa):** frequenza di Λ₂₁ > c₂₁ (soglia del disegno a predittore fissato) con Wilson; con 200 repliche il limite
  inferiore di Wilson supera il 5 % da 17 rifiuti: su 45 scenari nulli è un segnale per scenario, non un test. E2 misura la sensibilità al
  modello d'errore assunto (sensibilità dichiarata in P10a).

## 5. Semi, codice, costo, ordine

- **Semi 47_850_000–47_999_999** (verificati liberi con grep il 27/12; da registrare al congelamento), blocchi contigui:
  calibrazione delle nulle 47_850_000 + 2000·t + r (t = 0–8, r < 2000; fino a 47_867_999); verifica delle nulle 47_868_000 + 2000·t + r (fino a
  47_885_999); verifica delle primarie 47_886_000 + 2000·(t − 9) + r (fino a 47_889_999); verifica descrittiva 47_890_000 + 1000·(t − 11) + r
  (t = 11–46, r < 1000; fino a 47_925_999); timing 47_926_000–47_926_999; disegno del § 4: E-b 47_930_000 + 1200·l + 200·m + r (fino a
  47_940_799), proxy E2 `SeedSequence([47_950_000 + 200·l + r, j_latente, 2])` (47_950_000–47_951_799). Prova a secco con tutte le basi
  +50_000_000 (fuori registro; verificata anch'essa libera).
- **Codice:** `scripts/eq8_p10b.py`, nuovo; importa senza modificarli `eq8_a_bayes`, `eq8_at_bayes`, `eq8_atv_lik` (griglie) ed `eq8_p10a`
  (operatori, verità latenti). Comandi `selftest` (generatore locale = `gen_y` a φ = 0,18; riga c = 0 = M0; ramo di sola derivata = `g_of(a =
  0, b)`; massimi di A-T-V 01b riprodotti sulla griglia originaria, poi il massimo ampliato ≥ quello originario; calo delle verità di sola
  derivata; colonne T3 e M5 finite sul campione; semi distinti; nessuna risposta osservata letta), `timing` (separatamente: analisi a
  predittore fissato, ricostruzione e `Precomp` per replica del § 4, memoria di picco), `freeze`, `run`, `run --dry --out /tmp/...`;
  riconteggio indipendente separato.
- **Costo:** stima aritmetica di Codex 50 min 40 s – 4 h 13 min 20 s per la parte a predittore fissato (0,04–0,2 s per risposta appaiata, il doppio
  se il tempo è per livello); **misurato il 27/12 con `timing`** (un processo, macchina libera): 0,016 s per risposta a predittore
  fissato (C2, R1 e spline insieme), 0,29 s per replica del § 4 (sei risposte), picco di memoria 0,72 GiB; in tutto ≈ 0,5 ore di CPU
  (≈ 3–5 minuti con 12 processi), più il controllo numerico su C2.
- **Esecuzione:** appena congelato e con la macchina libera; unità systemd con `MemoryMax=12G`, `MemorySwapMax=0`; una corsa pesante alla
  volta; ripresa per chiave; calibrazione, verifiche e decisione scritte con impronta prima di ogni accesso alla risposta.
- **Ordine:** revisione di Codex fino ad ACCETTO → codice, selftest, prova a secco, timing → revisione del codice → congelamento → corsa →
  riconteggi di Claude e di Codex → testo (addendum a P7 e P8), rivisto da Codex.
