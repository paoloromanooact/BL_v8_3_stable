**CONGELATO il 24/12/2026 alle 20:05, rev. 4.1** (Claude e Codex). Protocollo: MODIFICO ai giri 1–3, **ACCETTO al giro 4** sulla rev. 4 (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_AL_PROTOCOLLO_R4.txt`); modifiche della rev. 4.1 e codice `scripts/eq8_al_bayes.py`: MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`RISPOSTA_CODEX_AL_CODICE_R3.txt`), con selftest finale OK (1034 s). Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12) e via esplicito ad A-L del 24/12 («dobbiamo farle entrambe»). Testo identico alla bozza rev. 4.1 (`docs/PROTOCOL_EQ8_AL_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Equazione (8), A-L — confronto bayesiano e di verosimiglianza, calibrato, delle due forme sulla resa polare secolare (BOZZA rev. 4.1)

Bozza di Claude, 24/12/2026 sera (sessione autonoma per il programma P1–P10). **Non congelata.** Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo P1; compito `reviews/AUTONOMA_20261224_AT/COMPITO.md` (passo 4 e sezione «Programma
completo P1–P10», che ha già deciso: prior proprio comune su α; rumore primario G2 propagato alle rese più componente solare con
prior proprio; G1 come robustezza). Via di Gianluca ad A-L il 24/12 («dobbiamo farle entrambe»). **Rev. 2:** recepito il MODIFICO
di Codex al giro 1 (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_AL_PROTOCOLLO_R1.txt`, nove punti: prior di α centrato in zero;
residui di M1 e ristima in ogni replica di κ, P0 e Σ_obs; controllo numerico dell'integrazione su repliche; motivazione di O1;
O2 e Λ₂₁ su nulle composte con più valori di c; nodi esatti e verità per O3, τ = 0 e limiti della ricerca, componenti disgiunte;
calo effettivo anche su δ e verdetto robusto chiuso se G2 non realizza lo scenario; ere separate con soglie proprie, Δ = 2
esplicito, selftest sull'intera griglia di C lungo, accessi ai file durante gli import; semi e costo). **Rev. 3:** recepito il MODIFICO
del giro 2 (`RISPOSTA_CODEX_AL_PROTOCOLLO_R2.txt`, cinque punti: κ per Δ = 2 e per le ere; reticolo delle verità separato dalla griglia
dei massimi vincolati, con i nodi esatti di frontiera per ogni c della ricerca, e dicitura «95 % calibrato» bloccata a cascata; tolta
l'equivalenza fra τ = 10 e sola derivata: la pubblicazione frequentista richiede anche il controllo degli assi e dei bordi di (a, b);
insieme vuoto; profilo SSE di C lungo e massimi destinati alle stime solo dopo O2; soglie provvisorie, controllo numerico, poi
calibrazione definitiva prima dell'osservato). **Rev. 4:** recepito il MODIFICO del giro 3 (`RISPOSTA_CODEX_AL_PROTOCOLLO_R3.txt`,
quattro punti: stessa griglia estesa per il massimo libero e per i vincoli di O2, con arresto per Λ < −10⁻⁹; campione di controllo con
soglia zero; insiemi di scenari definiti una volta; ordine fra fit preliminare e statistiche osservate, posteriore di c come densità e
intervalli di c e δ dopo O2). **Rev. 4.1 (revisione del codice, `RISPOSTA_CODEX_AL_CODICE_R1..R3.txt`):** quattro modifiche
numeriche e di disegno emerse da timing e prova a secco e accettate da Codex: finestra di σ_s con guardia (§ 2); τ di frontiera solo come
nodi della griglia estesa (§ 3); tolleranza del selftest 10⁻⁸ + 10⁻¹¹|ℓ| (§§ 2, 9); calo effettivo di G2 misurato come contrasto
rispetto a M0, nulla fisica, per ruolo dinamico o d'ampiezza, con tutte le coppie di nodi equivalenti (§ 5); più il raffinamento fine
fino a stabilità e il bordo di σ_s su tutti i massimi (§ 8).

## 0. Punto della nota, domanda, stato, portata

- **Punti della nota.** § 3, **eq. (8) nelle due forme** (forma 1: ε = f(T), eq. 1, modello M1; forma 2: ε = f(T, τṪ), eq. 2, modello
  M2; nessun quenching: M0) e **stima di τ** (eq. 2, 4, 17); § 7.5, test 5, **prima forma dell'eq. (23)** (resa polare in area);
  § 11, previsione 5; eq. (5) e (15)–(16) per T e Ṫ (qui dalle aree, senza SSN).
- **Domanda.** Sulla resa polare secolare (1907–2016, cicli 14–24, il primo e l'ultimo parziali, N e S) i dati distinguono le due
  forme dell'eq. (8) con **significatività calibrata** — fattori di Bayes BF₂₁, BF₁₀ e rapporti di verosimiglianza Λ₂₁, Λ₁₀ — e
  consentono di **identificare τ** (O3 del § 16 del programma generale)? Quanto sono affidabili le probabilità P(M | dati)?
- **Perché qui.** Le differenze fra cicli (forma, ampiezza, velocità di salita e discesa) sono l'unica leva su τ (resoconto § 6.2);
  sull'efficienza HMI (passo A, A-T) i cicli sono uno o due. A-L è la versione bayesiana e di verosimiglianza calibrata della
  secondaria 3 di C lungo (`docs/PROTOCOL_EQ8_C_LONG.md` § 6.3: profilo piatto, ΔSSE 1,8·10⁻⁶ contro soglia 0,145, insieme di τ
  uguale a tutta la griglia 0–5 anni).
- **Stato: post hoc, non cieco (dichiarato).** La resa osservata è stata aperta in C lungo (primario, secondarie, secondaria 3) e i
  suoi riepiloghi sono pubblicati (programma § 22.1: Ȳ₁ = 0,0995; σ_sol = 0,2526); le serie polari sono state usate nel repository
  MWO (H1, SINDy); T dalle aree in H6 aree. Usano numeri pubblicati di C lungo: il centro dell'intervallo del prior della scala solare
  (§ 2) e il prior di α di sensibilità N(0,10; 0,10²) (§ 3). Nessun esito di A-L è confermativo.
- **Portata.** L'inferenza riguarda la resa polare dell'eq. (23), che integra emersione, trasporto e accumulo: è una verifica
  **indiretta** dell'efficienza dell'eq. (8). Le soglie e le coperture valgono **sul reticolo di verità verificato** (§ 5), non per
  ogni valore dei parametri di disturbo. **Esito possibile, dichiarato in anticipo:** «forme non decidibili, τ non identificato»
  (C lungo: potenza 23,9 % a un calo del 20 % per deviazione standard di |Ṫ|; secondaria 3: tutta la griglia di τ ammessa).
- **Nessuna SSN, nessun `SIGNED_CR_FINAL`.** T e Ṫ dalle aree emisferiche come in C lungo. Il codice installa **prima di ogni import**
  un audit hook di Python sugli eventi `open` che ferma l'esecuzione se un percorso contiene `SSN`, `SILSO` o `SIGNED` (vale anche
  durante gli import di `eq8_c_long` e delle sue dipendenze).

## 1. Dati, celle, risposta (identici al primario di C lungo)

- **Celle:** il campione primario di C lungo, ricostruito importando senza modifiche `scripts/eq8_c_long.py` (funzioni
  `eq8_c_long.setup`, `eq8_c_long.build_cells`, classe `eq8_c_long.Polar`; tagli del § 2 di C lungo): **127 celle (64 N, 63 S), 22
  gruppi ciclo × emisfero, 73 dell'era delle facole e 54 dei magnetografi**. Chiavi (emisfero, anno, ciclo) e predittori (`Abar`,
  `T`, `abs_rate`, `era`, `instrument`) confrontati con `results/EQ8_C_LONG/CELLS_C_LONG.csv` letto **senza** le colonne di resa
  (`usecols` esplicito, senza `yp1`, `yp2`); una differenza ferma la corsa. Le chiavi si congelano in `KEYS_AL.csv` con impronta.
- **Risposta:** YP_i(Δ) della prima forma dell'eq. (23), `eq8_c_long.attach_yields`; **Δ = 1 anno primario**, Δ = 2 anni controllo.
  La resa osservata si legge solo nel comando `run` (in nessun selftest, `design`, `timing` o prova a secco): all'inizio della corsa
  serve al fit di M1 che fissa i generatori (§ 5), come in C lungo; **i test, le evidenze, le posteriori e l'inversione
  sull'osservato si calcolano solo dopo** che la calibrazione definitiva è scritta e la sua impronta stampata (§§ 8–9).
- **Predittori per CR** (come la secondaria 3, `eq8_c_long.Forms`): per ogni cella il supporto comune di C lungo (CR con area e SG
  validi), aree A_k, T_k, Ṫ_k; **Ṫ in unità di T per anno** (Ṫ per giorno × 365,25), τ in anni.
- **Riferimenti (fissi, dai soli predittori del campione primario, pesi uguali sulle 127 celle, quantili `numpy` con interpolazione
  lineare):** T_ref = mediana delle T di cella (colonna `T`, media pesata con l'area sul supporto; T ≥ 0, quindi uguale alla mediana
  di |T|) = 2,53056; q₁, q₃ = quartili di |Ṫ| di cella in unità per anno (`abs_rate` × 365,25) = 1,30851 e 2,21341 (ricontrollati nel
  selftest).

## 2. Verosimiglianza: media e rumore

- **Media (secondaria 3 di C lungo con α alla resa quasi statica del riferimento):**
  YP_i = Σ_{c,h} α_{c,h} X_{i,ch}, X_{i,ch} = 1_{i∈ch} · g_i(a, τ), g_i = (1 + a T_ref²) · E_i(a, τ),
  E_i = Σ_k A_k ε_k / Σ_k A_k, ε_k = 1/(1 + a(T_k² + τ² Ṫ_k²)) sul supporto della cella (`eq8_c_long.Forms.E`).
  M0: a = 0 (g = 1); M1: τ = 0 (forma 1); M2: a > 0, τ > 0 (forma 2). α_{c,h} è la resa quasi statica (Ṫ = 0) a T = T_ref in tutti i
  modelli. **Ampiezza:** calo quasi statico a T_ref c = 1 − 1/(1 + a T_ref²), a = c/((1 − c) T_ref²) (come il passo A); b = a τ².
  **Calo dinamico:** δ(c, τ) = a τ² (q₃² − q₁²)/(1 + a T_ref² + a τ² q₃²) (calo a T_ref fra i quartili di |Ṫ|, `delta_ab` del passo A).
- **Rumore (primario):** Σ = Σ_f + U(κ) Ω U(κ)ᵀ + σ_s² K, gaussiano.
  - **Errori di osservazione di G2 propagati alle rese** (esatti per linearità sulla traiettoria G2 senza rumore P0(κ), § 5):
    (a) **Σ_f**, errore facolare per epoca N(0, s_h²), s_h² = incertezza H1 per polo al quadrato meno (σ_k |c_h|)² (C lungo § 4); non
    dipende da κ; (b) **U(κ) Ω U(κ)ᵀ**, rango 6: fattore facolare comune N(1, σ_k/k_F) su tutte le epoche facolari e un fattore di scala
    per ciascuno dei 5 gruppi di magnetografi di C lungo (N(1, incertezza relativa), comune ai due emisferi, applicato per CR prima
    della media d'epoca; HMI senza fattore). La colonna u_j di U è la variazione della resa di P0(κ) per un'unità del fattore j;
    Ω = diag(varianze). Le epoche condivise da celle vicine producono covarianze negative.
  - **K, componente solare:** un termine N(0, 1) per emisfero ed epoca, in entrambe le ere, propagato alle rese (K = D Dᵀ,
    D_{i,e} = ± s_c/(Ā_i/100) sulle due epoche della cella). **σ_s incognita**, prior proprio log-uniforme su [0,025; 2,5] (10²² Mx),
    due decadi centrate sul σ_sol = 0,2526 di C lungo (post hoc, dichiarato), 41 nodi equispaziati in log₁₀ σ_s (passo 0,05 dex,
    estremi compresi), trapezi. **Finestra di calcolo (approssimazione controllata, rev. 4.1):** per ogni analisi si valutano i nodi
    di σ_s entro ±0,25 dex dal massimo profilato di M0 (5 nodi per lato con 41 nodi, 10 con 81), allargando per lato di 2 nodi (0,10 dex)
    con 41 nodi e di 5 nodi (0,125 dex) con 81 finché, per ogni nodo (a, τ), i valori ai bordi interni della finestra stanno almeno 25
    unità di log-verosimiglianza sotto il massimo del nodo (marginale e profilo); i nodi esterni non entrano nei trapezi né nei massimi.
    Il controllo ai bordi non esclude in sé massimi esterni alla finestra: il selftest verifica l'uguaglianza con la griglia intera
    (≤ 10⁻⁹ su BF e Λ) su analisi sintetiche con finestre interne.
  - **Ristima in ogni analisi (correzione (ii) del § 16):** κ e quindi P0(κ) e U(κ) si ricavano **dalla risposta analizzata** (dati e
    ogni replica) con la stessa procedura: fit di M1 ai minimi quadrati pesati (§ 5) → κ per minimi quadrati pesati (mappa lineare
    fissa dal disegno, come `eq8_c_long.G2.fit_kappa`, che usa le rese a Δ = 1) → U(κ). **Per Δ = 2** la mappa si costruisce sulle
    differenze a due anni (rese senza rumore a Δ = 2 delle traiettorie a κ unitario) e si applica al fit M1 a Δ = 2. **Ere separate:**
    l'analisi di un'era usa la sottomatrice delle sue celle della covarianza dell'intero campione, con κ stimato sull'intero campione
    (quindi anche con le rese dell'altra era: dichiarato). Σ_f e K non dipendono dalla risposta.
  - Controlli bloccanti: K definita positiva; Σ_f semidefinita positiva; Σ definita positiva a ogni nodo di σ_s.
  - **Calcolo:** diagonalizzazione simultanea di (Σ_f, K), poi U(κ) Ω U(κ)ᵀ trattata come effetto casuale gaussiano di rango 6
    (disegno aumentato [Z, U] con prior N(0, Ω) sulle sei componenti: matrici 28 × 28 per nodo (a, τ) e nodo di σ_s, con i blocchi di Z
    precalcolati). Il selftest confronta marginale e profilo con il calcolo diretto della densità gaussiana (scarto ≤ 10⁻⁸ + 10⁻¹¹ |ℓ|: precisione doppia, perché |ℓ| arriva a ~10⁵ ai nodi più piccoli di σ_s).
- **Robustezza (G1):** la calibrazione sotto il generatore dei residui G1 (§ 5), con dipendenza ed eteroschedasticità diverse da quelle
  assunte, verifica la robustezza del modello di rumore. La covarianza di G1 non si usa come primaria (singolare quando più celle
  condividono l'anno).

## 3. Prior e integrazione

- **α_{c,h}:** prior proprio comune, indipendente, **N(0; 0,30²)** (10²² Mx per 100 μHem), uguale in M0, M1, M2 (stesso significato
  di α), integrato analiticamente; serve anche alla miscela (i). Sensibilità solo sull'osservato: N(0,10; 0,10²) (post hoc, dalla Ȳ₁
  pubblicata di C lungo) e N(0; 1²).
- **c ~ U(0; 0,5)** primario (sensibilità U(0; 0,3) e U(0; 0,8)), griglia c = 0; 0,02; …; 0,80 più i nodi esatti {0,05; 0,25; 0,45}
  delle verità (§ 5); trapezi su nodi non equispaziati.
- **τ log-uniforme** su [0,1; 5] anni primario. Altri prior: corto [0,1; 2], lungo [0,5; 10], largo [0,05; 10] (i quattro di A-T, nella
  regola d'identificabilità del § 7) e, come sensibilità del COMPITO, [1; 5] e [1; 10]. Griglia: 31 nodi regolari in log₁₀ τ su
  [0,05; 10] più i nodi esatti {0,05; 0,1; 0,25; 0,5; 1; 2; 3; 5; 10}, τ(δ = 0,20) e τ(δ = 0,30) a c = 0,10 a precisione piena; i τ
  delle verità di frontiera di O2 (§ 5) sono nodi esatti della griglia estesa dei massimi (§ 4), non della griglia prodotto; trapezi
  in log₁₀ τ. **Massa sotto un anno:** P(τ < 1 anno | y, M2) in blocco accanto a quella
  del prior (la risoluzione annuale non distingue τ < 1 anno).
- **P(M0) = P(M1) = P(M2) = 1/3.** p(y | M) = ∫ p(σ_s) ∫ p(c) [∫ p(τ)] p(y | c, τ, σ_s) dσ_s dc dτ, con α e le sei componenti di scala
  integrate (gaussiane).
- **Uscite osservate:** log₁₀ BF₁₀, BF₂₁, BF₂₀ per le 3 × 6 combinazioni di prior di c e τ; P(M | y); posteriore di c sotto M1;
  posteriore di τ sotto M2 (quantili 5–50–95 %, P(τ < 1 anno)) per i sei prior accanto ai quantili dei prior; posteriore di σ_s;
  sensibilità al prior di α; convergenza a risoluzione doppia (c a passo 0,01, 61 nodi regolari di τ, 81 nodi di σ_s) sull'osservato.

## 4. Verosimiglianza, test calibrati, BIC (estensione del 24/12; programma P1)

- **Profilo:** ℓ(c, τ) = max su α (minimi quadrati generalizzati, senza prior) e σ_s, con le sei componenti di scala integrate (sono
  parte del modello di rumore). Il massimo su σ_s di ogni nodo si ottiene dai 41 nodi con interpolazione parabolica in log σ_s
  attorno al massimo discreto (al bordo, il valore di bordo). ℓ̂(M) = massimo sui nodi del modello (M2 include gli assi). Stessa
  procedura nei dati e in ogni replica. **Griglia dei massimi, distinta dal reticolo delle verità (§ 5):** i nodi prodotto (c, τ) del § 3
  (gli unici usati per l'integrazione) più i nodi esatti di frontiera (c, τ(c, δ₀)) per ogni c > 0 della griglia di ricerca e ogni δ₀,
  quando τ(c, δ₀) cade in [0,05; 10] (per esempio c = 0,20, δ₀ = 0,20: τ = 1,70 anni). **La stessa griglia estesa** dà il massimo libero
  ℓ̂(M2) (in Λ₂₁, Λ_up, Λ_τ) e, filtrata, ogni massimo vincolato (δ ≥ δ₀ per O2; τ = τ_j per O3; τ = 0 per M1). L'appartenenza a un
  vincolo δ ≥ δ₀ usa δ ≥ δ₀ − 10⁻¹² (uguaglianza inclusa). **Zeri numerici:** un Λ con |Λ| ≤ 10⁻⁹ si pone a 0; un Λ < −10⁻⁹ ferma il
  calcolo (errore di griglia); un valore critico pari a 0 è ammesso e il rifiuto richiede Λ > c in senso stretto.
- **Λ₂₁ = 2[ℓ̂(M2) − ℓ̂(M1)]**, **Λ₁₀ = 2[ℓ̂(M1) − ℓ̂(M0)]**. **Soglie simulate sulle nulle composte** (correzione (ii) del § 16:
  repliche di calibrazione distinte da quelle di verifica, ciascuna con l'intera procedura):
  - c₂₁ = massimo dei quantili 95 % (`method="higher"`) di Λ₂₁ sulle repliche di calibrazione di **M0 e M1 con c ∈ {0,05; 0,10; 0,25;
    0,45}**, per generatore (G1, G2): il massimo su 10 insiemi;
  - c₁₀ = massimo dei quantili 95 % di Λ₁₀ sotto M0, G1 e G2.
  - **Verifica** sulle repliche di verifica delle stesse verità: rifiuti erronei ≤ 62/1000 **in ciascuna** (regola operativa di A e
    A-T: passa nel 96,2 % dei casi a tasso vero 5 %), con intervallo di Wilson 95 % riportato. Altrimenti «non calibrato».
  - **Potenza:** Λ₂₁ sotto M2 a δ = 20 % e 30 % (c = 0,10) e descrittiva per tutte le verità M2; Λ₁₀ sotto M1 (c = 0,10). Adeguata se il
    limite inferiore di Wilson 95 % è ≥ 80 % sotto G1 **e** sotto G2.
  - **Lettura:** Λ₂₁ > c₂₁ con test calibrato → «forma 2 preferita alla forma 1 (verosimiglianza calibrata)»; altrimenti «nessun
    rifiuto della forma 1» con «al livello rilevabile» (potenza adeguata) o «non decidibile per potenza»; test non calibrato → «non
    calibrato». Λ₁₀ allo stesso modo per M1 contro M0. **Λ₂₁ misura il miglioramento del fit sul campione e non sostituisce O1.**
- **O1 (forma predittiva): «O1 non valutato con calibrazione»** (ammesso dal programma P1). Motivo: le intercette per ciclo × emisfero
  di un ciclo escluso si possono integrare solo con il prior proprio, e la previsione fuori ciclo dipenderebbe allora dalla
  distribuzione assegnata alle nuove intercette; mancano inoltre forme concordate di M3 (ritardo) e M5 (memoria) sulla resa e una
  regola per escludere le epoche polari condivise fra blocchi vicini. Nessun punteggio fuori blocco.
- **O2, limite sul calo dinamico δ per inversione del test calibrato.** δ₀ ∈ {0,10; 0,20; 0,30; 0,50}. Λ_up(δ₀) = 2[ℓ̂(M2) −
  max_{nodi con δ ≥ δ₀} ℓ] (zero se il massimo libero ha δ ≥ δ₀). **Nulla composta δ ≥ δ₀:** c(δ₀) = massimo dei quantili 95 % di
  Λ_up(δ₀) sulle repliche di calibrazione di **tutte le verità del reticolo con δ ≥ δ₀** (frontiera δ = δ₀ con c ∈ {0,05; 0,10; 0,25;
  0,45} e interno), per G1 e G2. **Rifiuto di δ ≥ δ₀** se Λ_up(δ₀) > c(δ₀) **e** sono rifiutati anche tutti i δ₀′ > δ₀ della griglia.
  **Limite:** δ_up = il più piccolo δ₀ rifiutato («δ < δ_up, 95 % calibrato sul reticolo verificato»); se nessuno: **«nessun margine
  dichiarabile»**. **Verifica:** sulle repliche di verifica di ogni verità con δ ≥ δ₀, rifiuti erronei di δ ≥ δ₀ ≤ 62/1000 in G1 e G2
  (Wilson riportato). **δ₀ calibrato** se questa verifica passa e tutte le verità con δ ≥ δ₀ sono realizzate in G2 (§ 5); altrimenti δ₀ è
  «non calibrato» e la dicitura «95 % calibrato» è bloccata per δ₀ **e per ogni δ₀′ < δ₀** (il cui rifiuto richiede quello di δ₀):
  δ_up si dichiara solo se tutti i δ₀′ ≥ δ_up sono calibrati e rifiutati. **O2 superato** se tutti i δ₀ sono calibrati **e** sotto M1
  (c = 0,10) la frequenza di rifiuto di δ ≥ 0,20 ha limite inferiore di Wilson ≥ 80 % in G1 e in G2.
- **O3 per inversione, insieme di confidenza di τ.** Nodi τ_j ∈ {0 (M1); 0,05; 0,25; 0,5; 1; 2; τ₂₀; 3; τ₃₀; 5; 10} anni (τ₂₀, τ₃₀ =
  τ(δ = 0,20; 0,30) a c = 0,10, precisione piena; 0,05 e 10 sono i limiti della ricerca). Λ_τ(τ_j) = 2[ℓ̂(M2) − max(ℓ(M0),
  max_{c > 0} ℓ(c, τ_j))] (c = 0 ammesso come chiusura); per τ_j = 0 è Λ₂₁. Valore critico c(τ_j) = massimo dei quantili 95 % sulle
  repliche di calibrazione delle verità con τ = τ_j e c ∈ {0,05; 0,10; 0,25; 0,45}, G1 e G2 (per τ_j = 0: c₂₁). τ_j entra nell'insieme se
  Λ_τ(τ_j) ≤ c(τ_j). L'insieme si riporta **nodo per nodo** (componenti disgiunte conservate) con l'inviluppo [min, max]; un **insieme
  vuoto** (nessun nodo ammesso, nemmeno τ = 0) non ha inviluppo e si legge «insieme vuoto: nessun τ della griglia compatibile, τ non
  identificato» (possibile inadeguatezza del modello sul reticolo, registrata). Il reticolo verifica la copertura **dei singoli nodi**. **Verifica
  per nodo:** sulle repliche di verifica di ogni verità con τ = τ_j, esclusioni erronee di τ_j ≤ 62/1000 in G1 e G2 (livello nominale
  dell'inversione), distinta dalla copertura dopo selezione qui sotto.
  I Λ restano sul dominio finito della griglia (c ≤ 0,80, τ ∈ [0,05; 10]); il ramo di sola derivata (a = 0, b > 0) non è nel massimo
  libero, e per questo l'identificazione richiede anche il controllo degli assi e dei bordi di (a, b) qui sotto.
  **Identificazione (inversione):** Λ₂₁ > c₂₁ (τ = 0 escluso: b vincolato) **e** insieme non vuoto, **connesso** nell'ordine dei nodi, con
  inviluppo dentro [0,5; 5] anni (esclusi i nodi 0,05, 0,25 e 10) **e** profilo (a, b) del § 7, punto (3), con l'insieme {Δ log L ≤ 3} che
  non tocca gli assi (a = 0 con b ≥ 0, compreso il ramo di sola derivata; b = 0) né i bordi della griglia (compreso il bordo superiore di a,
  c = 0,80: c vincolato anche dall'alto). **Criterio O3 (inversione), per scenario M2 (c = 0,10 con τ₂₀, τ₃₀ e τ = 1 anno) e generatore:** (1) frequenza di
  rilevazione e identificazione congiunte su 1000 con limite inferiore di Wilson ≥ 80 %; (2) copertura (τ vero nell'insieme)
  fra le repliche rilevate e identificate (almeno 50), Wilson bilaterale con limite inferiore ≥ 0,80 e superiore ≥ 0,90, altrimenti
  «copertura non verificabile»; copertura anche prima della selezione, con denominatori. Superato solo se (1) e (2) valgono in tutti e
  tre gli scenari, sotto G1 e sotto G2.
- **BIC e supporto relativo di τ (descrittivi, come il resoconto §§ 6.3–6.4):** BIC = −2ℓ̂ + k ln n, n = 127, k = 22 + 1 (σ_s) per M0,
  + 1 per M1, + 2 per M2; ΔBIC(M1 − M0), ΔBIC(M2 − M1); R(τ_j) = exp[−(BIC_M2(τ_j) − min BIC_M2)/2] sui nodi di τ della griglia. La soglia
  del BIC non è calibrata: la lettura decisiva resta quella dei Λ e dei BF calibrati.

## 5. Generatori e verità

- **Fit di M1 che fissa i generatori (correzione (i) del § 16: residui di M1 dopo il congelamento):** sulla resa osservata Δ = 1
  (separatamente Δ = 2), M1 ai minimi quadrati pesati con w = Ā/media(Ā) (la stima della secondaria 3 con τ = 0: ĉ sulla griglia di c
  con raffinamento a sezione aurea come `Forms.profile_tau`, α per gruppo in forma chiusa); **α̂ = resa quasi statica a T_ref** per
  gruppo; residui r_i = YP_i − α̂_{g(i)} g_i(ĉ, 0). La stessa procedura (pesi w) fornisce in ogni analisi la stima di κ (§ 2). Si
  distinguono: **parametri del generatore** (α̂, r, κ_gen, σ_sol dalla risposta osservata, fissi) e **quantità ristimate** in ogni
  analisi (κ, P0, U per il rumore; α, c, τ, σ_s nel fit).
- **Controlli del generatore** (§ 16 (i), su statistiche diverse da quelle usate per tararlo; descrittivi): sui residui del fit M1 a
  pesi w della risposta analizzata, DS pesata per era (facole, magnetografi), autocorrelazione a un anno dentro ciascun emisfero,
  correlazione N–S degli anni comuni. Si riporta il valore osservato accanto ai quantili 5–50–95 % sotto G1 e G2 (repliche di verifica di
  M0 e M1 con c = 0,10).
- **Reticolo di verità (riferimenti del § 1).** C_N = {0,05; 0,10; 0,25; 0,45} (valori del disturbo c, dentro il prior primario);
  a(c) = c/((1 − c) T_ref²); τ(c, δ) dalla formula del § 2: τ² = δ T_ref² / (c [(q₃² − q₁²) − δ q₃²]).
  - **M0**; **M1** con c ∈ C_N;
  - **M2 nodi di O3:** c ∈ C_N × τ ∈ {0,05; 0,25; 0,5; 1; 2; τ₂₀; 3; τ₃₀; 5; 10};
  - **M2 frontiere di O2:** c ∈ C_N × δ₀ ∈ {0,10; 0,20; 0,30; 0,50}, τ = τ(c, δ₀) (quelle a c = 0,10 con δ₀ = 0,20 e 0,30 coincidono con i
    nodi τ₂₀ e τ₃₀); punti con τ fuori da [0,05; 10] esclusi e registrati.
  - **Insiemi di scenari (definiti qui una volta, a c = 0,10, cioè a₁ = (1/0,9 − 1)/T_ref², calo quasi statico del 10 %):**
    **scenari O3** = i tre M2 con τ₂₀ = 2,4089 anni (δ = 20 %), τ₃₀ = 3,3448 anni (δ = 30 %) e τ = 1 anno (δ = 4,623 %); **scenari aggiuntivi
    di O2** = M2 con δ = 10 % (τ = 1,5409) e δ = 50 % (τ = 6,5896); **alternativa di BF₁₀ e Λ₁₀** = M1 a c = 0,10; **insieme del controllo
    numerico** = M0, M1 a c = 0,10 e i tre scenari O3; **insieme di Δ = 2** = M0, M1 con c ∈ C_N e i tre scenari O3. Valori ricontrollati nel
    selftest. Matrice verità × prior di τ (dentro o fuori da ciascuno dei sei prior) registrata al congelamento.
  - Ordine delle verità (indice t) fissato nel codice e nella ricevuta: M0, M1 (c crescente), nodi di O3 (c, poi τ crescenti), frontiere
    di O2 non coincidenti (δ₀, poi c crescenti). Circa 59 verità.
- **G1 (residui, robustezza):** YP_syn = α̂_{g(i)} · g_i^vero + r_i · m_y, m_y = Σ_{a=0}^{2} z_{y−a}/√3 (`eq8_c_long.multipliers`,
  L = 3), stesso m_y per N, S e per i due ritardi. **Δ = 2:** media α̂^(2) g^vero e residui r^(2) del fit M1 a Δ = 2, stesso m_y.
- **G2 (traiettoria polare fisica, primario del rumore):** la traiettoria di C lungo (classe `eq8_c_long.G2`, metodi `G2.trajectories`, `G2.epoch_values`,
  `G2.epoch_noise`, `G2.yields`), con κ_gen per minimi quadrati pesati fra la resa senza rumore a Δ = 1 e α̂_{g(i)} (κ pre-campione e cicli
  senza celle come in C lungo). **Verità nella sorgente, prima dell'accumulo** (funzione nuova): la sorgente di ogni CR k è moltiplicata
  per q_k = (1 + a T_ref²)/(1 + a(T_k² + τ² Ṫ_k²)), con lo stesso κ_gen per tutte le verità (q = 1 sotto M0). **CR senza SG:** T_k e Ṫ_k
  interpolati linearmente fra le CR valide vicine; prima della prima CR valida e dopo l'ultima, il valore della CR valida più vicina;
  numero di queste CR e quota della sorgente |s κ A|/100 che vi cade registrati per emisfero. τ_d = ∞ (primario); errori d'osservazione e
  termine solare N(0, σ_sol²) per epoca come `eq8_c_long.g2_replicates`, con σ_sol = 1,4826 · MAD dei residui r_i sulle celle dei
  magnetografi × mediana(Ā/100)/√2. G2 fornisce entrambi i ritardi dalla stessa traiettoria.
- **Calo effettivo sulla resa (G2; rev. 4.1).** Per ogni verità si adatta il modello del § 2 (profilo, σ_s = σ_sol, κ della verità)
  alla resa G2 senza rumore: ĉ, τ̂ (nodo, con i nodi equivalenti entro 10⁻⁶ relativo sulla forma quadratica GLS), δ̂. **M0 sotto G2 è la
  nulla fisica** (sorgente senza dipendenza da T e Ṫ, accumulo, sfasamento di mezzo anno fra la finestra della sorgente
  [t − 0,5; t + 0,5) e l'intervallo polare [t, t + Δ]): il suo calo apparente ĉ₀, δ̂₀ si riporta e non richiede realizzazione. Per le
  altre verità la realizzazione si misura come **contrasto rispetto a M0**, per ruolo: **dinamica** |(δ̂ − δ̂₀) − δ| ≤ max(0,25 δ; 0,01);
  **ampiezza** |(x̂ − x̂₀) − x| ≤ max(0,25 x; 0,02) con x = c/(1 − c) (= a T_ref²). Le nulle della forma 2 (M0 e M1 con c ∈ C_N, in BF₂₁ e
  Λ₂₁, e M1 come nulla δ = 0 nella potenza di O2) e tutte le verità M2 (O2, O3, potenza della forma 2) richiedono la realizzazione
  dinamica; l'alternativa M1 a c = 0,10 di BF₁₀ e Λ₁₀ richiede quella d'ampiezza; M0 come nulla di BF₁₀ e Λ₁₀ è la nulla fisica.
  Con nodi equivalenti, la condizione deve valere per **tutte** le coppie di nodi equivalenti della verità e di M0 (regola prudenziale).
  **Se uno scenario necessario a un criterio non è realizzato in G2 nel ruolo richiesto, si riporta il risultato G1 e il verdetto robusto
  per quel criterio resta chiuso** (nessuna deroga). Se G2 mescola cicli nella stessa differenza polare, la copertura del τ iniettato si
  legge come recupero della memoria della sorgente. (Prova a secco: sotto M0 il G2 senza rumore dà ĉ₀ ≈ 0,06 con δ̂₀ = 0 e amplifica
  l'ampiezza iniettata; la regola assoluta della rev. 4 avrebbe chiuso ogni criterio G2.)
- **Repliche:** per ogni verità e generatore 1000 di calibrazione e 1000 di verifica (≈ 59 × 2 × 2000 ≈ 236 000 analisi). Ogni replica
  calcola tutte le statistiche (BF, Λ₂₁, Λ₁₀, Λ_up, Λ_τ, posteriori); le soglie usano solo le repliche di calibrazione, letture e
  frequenze solo quelle di verifica. **Δ = 2 (controllo descrittivo):** BF e Λ₂₁, Λ₁₀ a Δ = 2 nelle repliche dell'insieme di Δ = 2
  (calibrazione e verifica), con K, Σ_f e U ricalcolati sulle epoche t e t + 2 e soglie c₂₁, c₁₀ proprie dalle
  repliche di calibrazione delle stesse nulle; nessun O2 né O3 a Δ = 2.
- **Ere separate (secondaria del COMPITO, con soglie proprie):** facole (73 celle) e magnetografi (54) analizzate ciascuna con i gruppi
  presenti nell'era (colonne vuote tolte, rango pieno verificato), la sottomatrice di Σ, prior primari; BF₂₁, BF₁₀, Λ₂₁, Λ₁₀ con soglie
  calibrate sulle repliche di calibrazione di M0 e M1 (C_N) ristrette all'era, falsi favori e potenza (δ = 20 %) sulle repliche di
  verifica ristrette; stesse regole di lettura, nessun O2 né O3.
- **Secondaria τ_d = 10 anni in G2:** 1000 repliche sotto M0 e 1000 sotto M1 (c = 0,10) con decadimento (κ_gen ristimato come in C lungo):
  falsi favori di BF₂₁, BF₁₀, Λ₂₁, Λ₁₀ alle soglie primarie (descrittivo).

## 6. Calibrazione dei fattori di Bayes e regole di lettura (come A-T § 4, due generatori)

- **Falsi favori:** frazione di log₁₀ BF₂₁ > 1 sotto M0 e M1 (C_N), ciascuna in G1 e G2; di log₁₀ BF₁₀ > 1 sotto M0 in G1 e G2.
  **Discriminazione:** log₁₀ BF₂₁ > 1 sotto ciascun M2; log₁₀ BF₁₀ > 1 sotto M1. Anche le frazioni < −1; Wilson 95 %; mediane e quantili
  5–95 % dei log₁₀ BF per verità e generatore. Repliche di verifica.
- **Regole (62/1000, regola operativa di A e A-T):**
  - log₁₀ BF₂₁ > 1 → «favore a M2» solo se i falsi favori sono ≤ 62/1000 in **ciascuna** nulla (M0 e M1 con c ∈ C_N, G1 e G2: 10 insiemi);
    altrimenti «favore apparente a M2, non calibrato»;
  - log₁₀ BF₂₁ < −1 → «favore a M1 rispetto a M2» solo se, sotto M2 a δ = 20 % (c = 0,10), log₁₀ BF₂₁ < −1 accade ≤ 62/1000 in G1 e in G2;
    altrimenti «favore apparente a M1, non calibrato»;
  - |log₁₀ BF₂₁| ≤ 1 → banda descrittiva e «evidenza non decisiva», con «; non decidibile per potenza» se il limite inferiore di Wilson
    della discriminazione sotto M2 a δ = 20 % è < 80 % in G1 o in G2;
  - BF₁₀ con le stesse regole: nulle M0 in G1 e G2, alternativa M1 al 10 %;
  - **verdetto robusto solo se i criteri passano in entrambi i generatori** (scenario non realizzato in G2 → verdetto chiuso, § 5); ogni
    lettura porta «(condizionato ai prior e al modello di rumore)».
- **Verdetto sull'eq. (8) (Δ = 1; Δ = 2 ed ere come controlli):** «forma 2 favorita (calibrata)» = favore calibrato a M2 su M1; «forma 1
  favorita (calibrata)» = favore calibrato a M1 su M2 **e** favore calibrato a M1 su M0; «M1 favorita su M2, quenching non sostenuto
  contro M0» come A-T; altrimenti la lettura di BF₂₁. Le letture dei Λ (§ 4) stanno in colonne distinte, senza regola congiunta.

## 7. τ: identificabilità bayesiana, O3 bayesiano, pubblicazione, accesso al fit

- **Per ogni replica di verifica sotto M2** (scenari O3 e, descrittivi, tutti i nodi M2), con i prior primari: quantili 5–50–95 %
  della posteriore di τ; copertura (τ vero fra q₀₅ e q₉₅); ampiezza in log₁₀ τ; errore della mediana in log₁₀ τ; frazione degli intervalli
  più stretti dell'intervallo 5–95 % del prior; prima della selezione (1000) e dopo (log₁₀ BF₂₁ > 1), con denominatori e Wilson; le stesse
  coperture anche con gli altri cinque prior (zero quando il τ vero è fuori supporto e il denominatore è positivo).
- **Regola d'identificabilità (come A-T § 5):** τ è «identificato» se (1) per ciascuno dei quattro prior di A-T (primario, corto, lungo,
  largo) l'intervallo 5–95 % ha ampiezza in log₁₀ τ ≤ 0,5 × 0,9 × log₁₀(τ_max/τ_min) del proprio prior; (2) le mediane con i prior corto,
  lungo e largo distano ≤ 0,15 dex da quella con il prior primario; (3) nel profilo (a, b = aτ²) l'insieme {Δ log L ≤ 3} non tocca assi
  (a = 0 con b ≥ 0, b = 0 con a ≥ 0) né limiti della griglia (a dai nodi di c fino a 0,80; b = 0 più 40 valori log-equispaziati da a_min·0,05²
  ad a_max·10² anni², come `ab_axes` del passo A in anni), con α profilato e **σ_s profilato a ogni nodo (a, b)**. Profilo calcolato in
  tutte le repliche di verifica dei tre scenari O3 (serve anche all'identificazione per inversione, § 4); nel criterio
  bayesiano le repliche non selezionate contano come insuccessi.
- **Criterio O3 bayesiano, per scenario principale M2 (tre) e generatore:** (1) frequenza delle 1000 repliche con log₁₀ BF₂₁ > 1 e τ
  identificato, limite inferiore di Wilson ≥ 80 %; (2) copertura dell'intervallo 5–95 % con il prior primario fra le selezionate e
  identificate (almeno 50), Wilson bilaterale con limite inferiore ≥ 0,80 e superiore ≥ 0,90. Superato solo se (1) e (2) valgono nei tre
  scenari sotto G1 e sotto G2. Solo il prior primario decide la copertura (come A-T).
- **Pubblicazione di τ (fissata prima delle simulazioni).** τ si riporta come stima per una delle due vie, solo se tutte le sue
  condizioni valgono:
  - **bayesiana:** favore calibrato a M2 (§ 6), O3 bayesiano superato, τ identificato sull'osservato → mediana e intervallo 5–95 %;
  - **verosimiglianza:** Λ₂₁ > c₂₁ con test calibrato, O3 per inversione superato con verifica per nodo, identificazione per inversione
    sull'osservato (insieme connesso con inviluppo dentro [0,5; 5] anni e profilo (a, b) lontano da assi e bordi, § 4) → nodi ammessi e
    inviluppo.
  Altrimenti posteriore e prior affiancati e insieme di inversione nodo per nodo, con «τ identificato sul dato, stima non riportabile»
  (requisito mancante indicato) o «τ non identificato sul dato» (condizione mancante indicata).
- **Accesso al fit osservato (§ 16).** O1 non è valutato; l'accesso al fit è subordinato a **O2 superato** (§ 4).
  - **Sempre calcolati sull'osservato (servono ai test, ai BF e all'inversione):** i valori dei massimi profilati ℓ̂ dei modelli e dei
    vincoli (per Λ₂₁, Λ₁₀, Λ_up, Λ_τ, BIC e R(τ)), le evidenze e P(M | y), le posteriori di c (come densità sulla griglia accanto al prior, senza
    quantili presentati come stime) e di τ accanto ai prior (come A-T), l'insieme di
    inversione, il profilo (a, b) ridotto all'indicatore «l'insieme {Δ log L ≤ 3} tocca assi o bordi» (per l'identificabilità), il fit M1
    a pesi w che fissa i generatori (§ 5) e i controlli del generatore.
  - **Solo con O2 superato:** il calcolo e la scrittura dei massimi destinati alle stime (argomenti ĉ, τ̂, δ̂ del massimo profilato, α̂
    generalizzati, intervalli di c e δ: quantili 5–95 % delle posteriori di c sotto M1 e sotto M2 e di δ sotto M2, prior
    primari, livello 90 %, accanto al limite frequentista di O2) e il confronto del profilo SSE osservato con `C_LONG.json` (coerenza con la secondaria 3 di C
    lungo). Senza O2 si riportano le statistiche dei test, le posteriori accanto ai prior e il limite (o «nessun margine dichiarabile»).
  - τ segue la propria regola di pubblicazione (sopra).

## 8. Affidabilità delle probabilità P(M | dati) e controllo numerico

- **(i) Miscela nella forma del modello:** M con probabilità 1/3; c ~ U(0; 0,5) sotto M1 e M2; τ ~ log-uniforme 0,1–5 anni sotto M2;
  α_{c,h} ~ N(0; 0,30²); σ_s ~ log-uniforme [0,025; 2,5]; fattori di scala ~ N(0, Ω); y ~ N(Z α + U(κ_gen) η, Σ_f + σ_s² K). La verifica è
  **condizionata a U(κ_gen) fissata** nel generatore; l'analisi ristima κ da ogni risposta (§ 2), quindi la miscela verifica anche
  l'effetto di questa sostituzione. 3000 repliche.
- **(ii) Stessa miscela di (M, c, τ) con G1 e con G2** (segnale come le verità del § 5): affidabilità sotto modelli d'errore diversi da
  quello assunto. 3000 repliche per generatore.
- **(iii) Verità fisse** (repliche di verifica): distribuzione di P(M0), P(M1), P(M2 | y) per verità e generatore (media, quantili 5–50–95 %).
- **Uscite di (i) e (ii), per modello:** classi di P(M | y) di ampiezza 0,1; per classe numerosità, probabilità media prevista, frequenza
  vera, scarto firmato con Wilson 95 %; quota delle repliche in classi con meno di 30 casi; punteggio di Brier. Lettura descrittiva classe
  per classe, senza verdetto globale (come A-T § 6).
- **Controllo numerico dell'integrazione e del profilo (congelato):** campione deterministico = repliche di verifica r = 0–19 di ciascuno
  scenario dell'insieme del controllo numerico (§ 5) e generatore, più le repliche di verifica di questi scenari con massimo di σ_s al
  bordo della griglia o con statistica vicina a una soglia (|log₁₀ BF − (±1)| < 0,1; per i Λ, dopo la regola sugli zeri: |Λ − c|/c < 0,1
  se c > 0, Λ ≤ 0,02 se c = 0), fino a 200 per scenario e generatore (le prime in ordine di r). Su di esse si ricalcolano BF e Λ con 81 nodi di σ_s e con ottimizzazione continua
  limitata di log σ_s (Brent su [log 0,025; log 2,5]) sui primi tre nodi di ogni massimo (libero e vincolati) e poi su ogni nuovo
  vincitore di un massimo, finché ogni vincitore è raffinato; il bordo di σ_s nel campione considera tutti i massimi, compresi quelli
  vincolati di O2 e dell'inversione. Tolleranze: 0,01 sui log₁₀ BF, 0,02 sui Λ; si riportano gli scarti massimi e i
  cambi di classificazione. **Ordine:** le soglie calcolate con la procedura a griglia sono **provvisorie**; il controllo usa queste soglie;
  le classificazioni confrontate sono: log₁₀ BF₂₁ e BF₁₀ rispetto a ±1, Λ₂₁ e Λ₁₀ rispetto alle soglie, Λ_up(δ₀) rispetto a c(δ₀),
  Λ_τ(τ_j) rispetto a c(τ_j), identificazione bayesiana (intervalli posteriori dei quattro prior e profilo (a, b)) e identificazione per
  inversione. **Se una classificazione cambia** in qualunque replica del campione, si ricalcolano con la procedura fine (81 nodi, Brent sui
  massimi, profilo (a, b) con 81 nodi) **tutte** le statistiche di tutte le repliche (calibrazione e verifica di ogni criterio, miscele
  comprese) e le soglie; la procedura fine diventa quella di ogni criterio anche sull'osservato. **Se nessuna classificazione cambia** ma
  uno scarto supera la tolleranza, lo scarto si riporta e le soglie a griglia restano (gli scarti non spostano alcuna classe del campione).
  Solo dopo il controllo (ed eventuale ricalcolo) si scrive `CALIBRATION_AL.json` **definitivo** e se ne stampa l'impronta: **dopo il fit
  M1 a pesi w necessario ai generatori e prima dei test, delle evidenze, delle posteriori e dell'inversione sull'osservato**.

## 9. Semi, codice, prodotti, costo, ordine

- **Semi:** 45_600_000–45_899_999 (verificati liberi con grep il 24/12; da registrare al congelamento), base B = 45_600_000,
  `numpy.random.default_rng(seme)`, un seme per replica, scritto in ogni riga:
  - verità t (ordine del § 5), generatore gen = 0 (G1), 1 (G2), tipo k = 0 (calibrazione), 1 (verifica), r = 0–999:
    B + 4000·t + 2000·gen + 1000·k + r (t ≤ 59: fino a B + 239_999);
  - miscela (i): B + 240_000 + r, (ii) G1: B + 243_000 + r, (ii) G2: B + 246_000 + r (r = 0–2999);
  - secondaria τ_d = 10 anni, k = 0 (M0), 1 (M1): B + 249_000 + 1000·k + r.
  Prova a secco: stessi scostamenti con base 92_600_000 (fuori registro), con repliche ridotte; risposta sintetica (traiettoria G2 di C lungo
  con κ = 0,3 e rumore d'epoca, come `eq8_c_long.synthetic_values`) con seme 92_890_000. Al congelamento: verifica che tutti i semi
  espansi siano distinti.
- **Codice:** `scripts/eq8_al_bayes.py`, nuovo; importa senza modificarli `eq8_c_long` (con `eq8_c_test5`, `eq8_h6_areas`) e `eq8_a_bayes`
  (`logsumexp_trapz`, `a_of_c`). Comandi: `selftest`, `design` (celle, chiavi, riferimenti, reticolo, τ impliciti, matrice verità × prior,
  CR interpolate, autovalori di Σ_f e K, senza leggere la resa), `timing` (un processo), `freeze`, `run` (ricevuta → resa osservata per il solo fit
  M1 a pesi w dei generatori → calo effettivo G2 → repliche per chiave con ripresa → soglie provvisorie → controllo numerico (§ 8) ed
  eventuale ricalcolo fine → soglie, verifiche e `CALIBRATION_AL.json` definitivo scritto con impronta stampata **prima** dei test, delle
  evidenze, delle posteriori e dell'inversione osservati → osservato (§ 7, calcoli sempre necessari) → se O2 è superato: massimi destinati alle stime e coerenza con la secondaria 3 di
  C lungo (profilo SSE a pesi w con α profilati sulla griglia di C lungo, uguale a `C_LONG.json` entro 10⁻⁹ relativo) → `SUMMARY_AL.json`), `run --dry-synthetic
  --out /tmp/...` (risposta sintetica, semi di prova, repliche ridotte).
- **Selftest:** semi distinti e nell'intervallo; celle e predittori uguali a `CELLS_C_LONG.csv` (senza rese); T_ref, q₁, q₃, reticolo e τ
  impliciti; verosimiglianza costante → BF = 1 e posteriore = prior; riga c = 0 di M2 uguale a M0; marginale e profilo contro il calcolo
  diretto (≤ 10⁻⁸ + 10⁻¹¹ |ℓ|); SSE a pesi w con α profilati uguale a `Forms.grid_sse` di C lungo **su tutta la griglia** di C lungo (200 valori di a più
  0, sette τ) per risposte sintetiche (≤ 10⁻⁹ relativo); G2 con q = 1 uguale alle traiettorie di C lungo; G1 con g = 1 uguale a quello di C
  lungo a parità di seme; U(κ)ΩU(κ)ᵀ + Σ_f uguale alla covarianza empirica di 20 000 estrazioni del rumore d'osservazione di G2 (tolleranza
  statistica dichiarata nel codice); nessun file SSN/SILSO/SIGNED aperto dall'avvio.
- **Prodotti:** `results/EQ8_AL/` (repliche `*.jsonl` per chiave, `CALIBRATION_AL.json`, `RELIABILITY_AL.json`, `NUMERIC_CHECK_AL.json`,
  `OBSERVED_AL.json`, `SUMMARY_AL.json`, `KEYS_AL.csv`), ricevute `FREEZE_AL.json`, `RUN_RECEIPT_AL.json`.
- **Precisione Monte Carlo (1000 repliche):** Wilson ≈ ±1,4 punti al 5 %, ≈ ±2,5 punti all'80 %; copertura con 50 repliche ≈ ±10 punti.
- **Costo (misurato con `timing`, un processo, macchina satura da S5; `/tmp/al_work/timing2.log`):** impostazione 35 s, precalcolo dei
  livelli 130–200 s, picco di memoria 2,4 GiB (livelli fini compresi); per replica 2,3–2,7 s (Δ = 1), ~12 s con Δ = 2 ed ere o con il
  profilo (a, b), 3–4 s per le miscele; procedura fine ~7 s per analisi. In tutto ≈ 247 000 repliche, ≈ 950 000 s di CPU: ~20 h con 12
  processi a macchina satura, meno a macchina libera. Nessuna scadenza: il numero di repliche non si riduce per il costo.
- **Esecuzione:** corsa in catena dopo A-T (programma §§ 2 e 5): parte solo con protocollo e codice congelati dopo l'ACCETTO di Codex, A-T
  terminato con codice 0 (riga in `at_corsa.log`), `RUN_RECEIPT_AT.json` presente con impronte verificate, nessuna riga d'arresto nel log di
  A-T, lock di S5 acquisito e tenuto per tutta la corsa; unità systemd con `MemoryMax=12G`, `MemorySwapMax=0`; senza scadenza; ripresa per
  chiave dopo un'interruzione.
- **Ordine:** revisione di Codex del protocollo fino ad ACCETTO → codice, selftest, prova a secco, timing → revisione del codice fino ad
  ACCETTO → congelamento → corsa → riconteggi indipendenti di Claude e di Codex → programma § 35.2 e righe D (forma 1, forma 2, τ; test 5),
  solo con testo rivisto da Codex.
