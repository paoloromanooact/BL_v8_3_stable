**CONGELATO il 27/12/2026 alle 10:59, rev. 4** (Claude e Codex). Proposta di Claude; protocollo: Codex MODIFICO ai giri 1–3, **ACCETTO al giro 4** (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10C_CODICE_R2.txt`, parte «Protocollo»); codice `scripts/eq8_p10c.py`: MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`RISPOSTA_CODEX_P10C_CODICE_R3.txt`), selftest OK. Via permanente di Gianluca dopo l'ACCETTO di Codex (15/12) e decisione del 24/12 sera (P10c sempre eseguito). Testo identico alla bozza rev. 4 (`docs/PROTOCOL_EQ8_P10C_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Equazione (8), P10c — regione congiunta calibrata di (a, b) per HMI 03 (costruzione di Neyman) e proiezione su τ (BOZZA rev. 4)

Bozza (proposta) di Claude, 27/12/2026, sessione autonoma `reviews/AUTONOMA_20261224_AT/`. **Non congelata.** Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo **P10c** e § 7 (**Claude propone, Codex rivede**; **sempre eseguito**, decisione di Gianluca
del 24/12 sera: costi e identificabilità fissano solo griglia e repliche; la regione si riporta anche se illimitata, disgiunta o con
l'origine); programma statistico R2 § 3. Predittori da P10a (C2, `T0` e `R7` SG7 di A). P10c si esegue indipendentemente dall'esito di
P10b (Λ₂₁ calibrato, potenza insufficiente, nessun test osservato) e dal suo p osservato. **Rev. 2:** recepito il MODIFICO di Codex al
giro 1 (`reviews/AUTONOMA_20261224_AT/RISPOSTA_CODEX_P10C_PROTOCOLLO_R1.txt`, nove punti). **Rev. 3:** recepito il MODIFICO al giro 2
(`RISPOSTA_CODEX_P10C_PROTOCOLLO_R2.txt`, quattro punti: bordo e limite fisico, copertura dell'inviluppo discreto, effetto dell'incertezza
delle soglie, dettagli del controllo del rumore e ordine). **Rev. 4:** ordine del § 4 allineato, ampiezza discreta distinta dal limite
superiore indeterminato (giro 3).

## 0. Punto della nota, domanda, stato

- **Punti della nota.** § 3, eq. (8) nelle due forme e **stima di τ**: eq. (2), (4), (17); denominatore 1 + a T² + b Ṫ², b = a τ² (forma 2),
  b = 0 (forma 1, eq. 1, τ = 0), a = b = 0 (nessun quenching); a = 0, b > 0 è il caso limite di sola derivata (nessun τ finito); efficienza
  dell'eq. (7) e (13).
- **Domanda.** Quale insieme di (a, b) del dominio fisico a ≥ 0, b ≥ 0 è compatibile al 95 % con l'efficienza HMI (versione 03, C2, campione
  e aggregazione per flusso del passo A, predittori e rumore fissi, `family = False`, φ di cella 0,18 nel generatore), per inversione di test
  puntuali calibrati per simulazione in ogni punto della griglia, e che cosa ne segue per τ = √(b/a)?
- **Stato: post hoc** (risposta HMI già analizzata). Nessun esito confermativo.

## 1. Griglia, statistica, regione

- Verosimiglianza del passo A (rumore fisso, β profilato, `A.Precomp(d, theta, gs).ll(y, profiled=True)`), livello **C2** (R1 non si calcola:
  dichiarato).
- **Griglia di Neyman (fissata ora, con le estensioni prescritte, nessun raffinamento adattivo):** a = i 41 valori di `A.ab_axes(d)` (c = 0;
  0,02; …; 0,80) **più** a_min/2, a_min/4, a_min/8 (verso a → 0⁺) **più** a(c = 0,85) e a(c = 0,90) (oltre il massimo): 46 valori; b = 0 e i
  40 valori positivi di `ab_axes` **più** b_max·4 e b_max·16 (oltre il massimo): 43 valori; **46 × 43 = 1978 punti**, ordine a-maggiore
  g = 43·i_a + i_b. La stessa griglia dà il massimo per l'osservato e per ogni replica.
- **Statistica puntuale:** Λ(θ₀) = 2[max_{θ ∈ griglia} ℓ(θ) − ℓ(θ₀)] ≥ 0. **Valore critico:** c(θ₀) = 951° valore ordinato di Λ(θ₀) su
  **1000 repliche** generate da θ₀ (E-b del passo A, D = 1 + a₀ (T0/√10)² + b₀ (R7/√10)² sulle righe R1, aggregazione C2); accettazione
  Λ_obs(θ₀) ≤ c(θ₀). Incertezza della soglia: i valori ordinati 937° e 964° (intervallo binomiale al 95 % del quantile vero) definiscono i nodi
  **incerti** (Λ_obs fra i due), contati e riportati.
- **Regione R** nodo per nodo; componenti connesse con vicinanza a quattro sugli indici (i_a, i_b), conservate tutte; per ciascuna: contiene
  l'origine? nodi con a > 0, b = 0 (τ = 0 ammesso)? nodi con a = 0, b > 0 (sola derivata, riportata a parte)? nodi della colonna a_min/8 con
  b > 0 (verso a → 0⁺: in tal caso «**limite superiore di τ non determinato**, verificato fino ad a_min/8»; la proiezione discreta ha
  comunque un massimo finito; «τ illimitato superiormente» solo se R contiene l'origine o se l'accettazione per a → 0⁺ con b > 0 fosse
  dimostrata, cosa che questa griglia non fa)? nodi delle
  righe e colonne d'estensione (limite non fisico: il massimo della griglia non vincola)?
- **Proiezione su τ:** valori √(b/a) dei nodi con a > 0, b > 0 di ogni componente; se R contiene l'origine, **tutti i τ finiti sono
  compatibili** e M0 resta possibile; i limiti sono **discreti, al passo della griglia**. **Ampiezza:** log₁₀(τ_max/τ_min) sui nodi con a > 0,
  b > 0 della componente, **sempre finita** (discreta); a parte si registrano il contatto con b = 0 (τ = 0 ammesso), con a = 0 o con la
  colonna a_min/8 (limite superiore indeterminato) e la componente «vuota» (nessun nodo con a, b > 0); la mediana del § 2 riguarda le
  ampiezze finite e porta accanto le frequenze di contatto.
- **Limite O2:** δ di ogni nodo con `A.delta_ab(a, b, ref)` (a T mediano e ai quartili fissati di |Ṫ| del passo A); si riporta **sempre** il
  massimo su R come «massimo sui nodi»; la dicitura «δ ≤ δ_max (95 %, Neyman, per verità sulla griglia)» solo se la validazione del § 2 è
  adeguata e R non tocca le righe o colonne d'estensione (le due prove fuori nodo verificano τ e lasciano aperta la copertura di δ nel
  continuo).
- **Incertezza delle soglie:** sullo stesso osservato si ricalcolano le regioni con il 937° e il 964° valore e si riporta se cambiano
  origine, assi, connessione, contatto con le estensioni, estremi di τ, massimo di δ o decisione geometrica di pubblicazione (il 951° resta
  la soglia operativa).
- **Controllo numerico:** su 20 nodi (origine, assi, interni, estremi, i 5 più vicini alla soglia) la ℓ precalcolata si confronta col calcolo
  GLS diretto per l'osservato e 5 repliche (tolleranza 10⁻⁸(1 + |ℓ|)); un fallimento ferma la corsa.

## 2. Validazione sui sintetici (prima della lettura osservata)

- **Verità su nodi** (scelte ora; b al nodo più vicino in log τ al bersaglio, parità al nodo inferiore; indici, τ e δ effettivi registrati):
  v0 M0 (origine); v1 M1 (c = 0,10, b = 0); v2 sola derivata (a = 0, b al nodo più vicino al b del calo del 20 %, verificato raggiungibile);
  v3 M2 debole (c = 0,04, τ più vicino a τ₂₀ = 2,9494 anni); v4–v6 M2 a c = 0,10 con τ più vicino a 1 anno, τ₂₀ e τ₃₀ = 3,8859 anni.
  **Verità fuori nodo** (per i limiti continui): v7 c = 0,10, τ = τ₂₀ esatto; v8 c = 0,10, τ = 1 anno esatto.
- **1000 repliche per verità** (semi distinti dalla calibrazione). **Copertura della regione** (v0–v6): frazione con il nodo vero in R; adeguata
  se il limite inferiore di Clopper–Pearson unilaterale al livello 1 − 0,05/7 è ≥ 0,90 in ogni verità (con copertura vera 0,95 il controllo
  passa quasi sempre). Fuori nodo (v7, v8): frazione con il τ vero fra τ_min e τ_max della componente che contiene il nodo più vicino,
  descrittiva; il nodo più vicino si sceglie per distanza in log τ (parità al nodo inferiore) e la sua assenza da R conta come insuccesso.
  Altrimenti «regione non calibrata» (la regione si riporta comunque, con la dicitura).
- **Selezione provvisoria per replica** (non circolare): geometria (R connessa, senza origine, senza nodi con b = 0 o a = 0 o della colonna
  a_min/8 o d'estensione, proiezione dentro [0,5; 5] anni) **e** adeguatezza del rumore della replica (§ 3, stesse bande). Per v3–v8: numero
  di selezionate e **copertura dell'inviluppo discreto** fra le selezionate (τ_min ≤ τ vero ≤ τ_max dell'unica componente, anche se il
  nodo vero è escluso), con Wilson bilaterale al 95 %; per v3–v6 anche l'appartenenza esatta del nodo vero, a parte; per v0–v2: frequenza
  di selezione (**false pubblicazioni** all'origine e sugli assi). **Precisione:** ampiezza mediana in log₁₀ τ e frequenza di proiezioni
  vuote, illimitate o con zero.
- **Identificabilità (verifica preliminare della rev. 7):** prova a secco ridotta del 27/12 (`/tmp/p10c_dry3`, 3 % delle repliche, 30 per
  punto e per verità, semi di prova): sotto v3, v5 e v7 le regioni sono illimitate in 30/30 repliche e contengono l'origine in 19–23/30;
  nessuna replica selezionata in alcuna verità. τ è quindi atteso **non identificato**; P10c si esegue comunque (decisione di Gianluca) e
  riporta la regione.

## 3. Adeguatezza del rumore e regola di pubblicazione di τ (fissate ora)

- **Adeguatezza del rumore (nuova, solo di P10c; P10b resta chiuso dal suo protocollo):** fit GLS di M0 (sola composizione, rumore fisso) in
  ogni risposta C2 (osservata e replica); residui standardizzati z = e/√diag(Σ − C(CᵀΣ⁻¹C)⁻¹Cᵀ). Statistiche: **s1** √(media z²); **s2**
  correlazione di Pearson di z fra celle dello stesso emisfero a distanza esatta di una rotazione; **s3** correlazione di z fra Nord e Sud alla
  stessa rotazione; **s4** rapporto delle varianze di z (divisore n − 1) fra celle con più e con meno regioni R1 membri della mediana (celle
  alla mediana escluse). Le coppie di s2 dei due emisferi si raggruppano con peso unitario. Una statistica con meno di 10 coppie (s2, s3) o
  meno di 10 celle **per gruppo** (s4), o con varianza nulla, è «degenere» e non entra. Bande: per ciascuna statistica il **6° e il 995° valore ordinato** di
  1000 repliche E-b sotto M0 e, separatamente, sotto M1 (c = 0,10), estremi inclusi. **Adeguatezza superata** se **tutte** le statistiche non
  degeneri rientrano **insieme** nelle bande di M0 **oppure** tutte insieme in quelle di M1 (per scambiabilità le otto code hanno probabilità
  al più 48/1001 sotto lo scenario generatore). Si misurano e riportano anche le frequenze di superamento sotto le verità M2 della
  validazione (i residui M0 contengono il segnale dinamico). Restano **senza verifica**, dichiarati: persistenza oltre la prima rotazione
  (riportata descrittivamente a due e tre rotazioni) e famiglie (assenti in C2).
- **Pubblicazione di τ (come stima):** solo se (1) la validazione del § 2 è adeguata; (2) l'adeguatezza del rumore sull'osservato è superata;
  (3) R osservata soddisfa la geometria della selezione (§ 2); (4) per **ogni** verità v3–v8 le selezionate sono almeno 50 (altrimenti
  «copertura dopo selezione non verificabile» e la stima si blocca) e la copertura dopo selezione ha limite inferiore di Wilson ≥ 0,80
  (requisito minimo dopo selezione; il 95 % nominale riguarda la regione prima della selezione). Altrimenti «τ non identificato» con la
  condizione mancante, la regione nodo per nodo, la proiezione discreta e il massimo di δ sui nodi; se l'adeguatezza del rumore fallisce,
  anche O2 si qualifica come condizionato a un generatore che non ha superato il controllo.

## 4. Semi, codice, costo, ordine

- **Semi 48_000_000–50_199_999** (verificati liberi con grep il 27/12; da registrare al congelamento): calibrazione del punto g
  48_000_000 + 1000·g + r (g = 0–1977, r < 1000; fino a 49_977_999); validazione 50_100_000 + 1000·v + r (v = 0–8, r < 1000); bande del rumore
  50_110_000 + 1000·m + r (m = 0 M0, 1 M1, r < 1000); timing 50_120_000–50_120_999; prova a secco con basi +50_000_000 (98_000_000–
  100_120_999, verificate libere).
- **Codice:** `scripts/eq8_p10c.py`, nuovo; importa senza modificarli `eq8_a_bayes` ed `eq8_p10b` (generatore locale e dati del passo A).
  Comandi `selftest` (griglia = `ab_axes` più le estensioni; Λ ≥ 0 e Λ = 0 nel nodo del massimo; generatore con a = b = 0 uguale a M0;
  statistiche del rumore su un caso noto; inviluppo con nodo vero escluso; ℓ precalcolata = GLS diretto; semi distinti), `timing`,
  `freeze`, `run` (calibrazione dei 1978 punti → bande del rumore → validazione → controllo GLS su 5 repliche → `CALIBRATION_P10C.json` con
  impronta **prima** della lettura osservata → controllo GLS sull'osservato → adeguatezza e regione osservate → `SUMMARY_P10C.json`), `run --dry --out /tmp/... --scale s`; ripresa legata alle impronte di dati, codice, griglia e protocollo;
  riconteggio indipendente separato.
- **Costo:** ≈ 1,99 milioni di analisi C2, più 11 000 di validazione e bande; **misurato il 27/12 con `timing`**: 3,0 ms per analisi (un
  processo), picco 0,65 GiB, in tutto ≈ 1,6 ore di CPU (≈ 9 minuti con 12 processi).
  Nessuna riduzione per il costo.
- **Esecuzione:** appena congelato e con la macchina libera; unità systemd con `MemoryMax=12G`, `MemorySwapMax=0`, 12 processi.
- **Ordine:** revisione di Codex fino ad ACCETTO → codice, selftest, prova a secco (con la verifica d'identificabilità), timing → revisione
  del codice → congelamento → corsa → riconteggi di Claude e di Codex → addendum datato a P7 e P8 (con P10a e P10b), rivisto da Codex.
