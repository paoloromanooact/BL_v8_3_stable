# Sintesi della significatività calibrata: forma 1 o forma 2 dell'eq. (8), e τ (P7)

Claude, 27/12/2026, rev. 2 (recepito il MODIFICO di Codex al giro 1, `RISPOSTA_CODEX_SINTESI_R1.txt`). Programma
`docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passo **P7** (e § 7, punto «P7, sintesi già prevista», del programma statistico R2). Punti della
nota (`docs/sharp_bl_diagnostics.pdf`): § 1, eq. (1) e (2); § 2, eq. (4); § 3, eq. (5)–(7) e **eq. (8) nelle due forme, con la stima di
τ**; § 6, eq. (15)–(17); § 7.1 (test 1, eq. 18 contro 19); § 7.5 (test 5, eq. 23); § 11, previsioni 1 e 5; § 12, eq. (24).

Domanda di Gianluca (24/12): «noi dobbiamo fare analisi statistica per poter dire forma 1 o forma 2 dell'eq. 8 e τ con una certa
significatività, quindi BIC e prior e tutto il resto di analisi statistica». Questa sintesi riporta, per ogni dato, **che cosa si può dire
con significatività calibrata** (falsi favori o falsi rifiuti, potenza, copertura) e che cosa resta descrittivo. Nessuna lettura oltre
ciò che la calibrazione consente. Tutte le analisi sono **post hoc** (le risposte erano già state aperte); nessun esito è confermativo.
Probabilità, fattori di Bayes e posteriori sono **condizionati ai prior e al modello di rumore** di ciascun passo.

## 1. Risposta breve

- **Forma 1 contro forma 2 dell'eq. (8): nessun confronto calibrato decide fra le due forme**, con nessuno dei dati disponibili
  (efficienza BL di HMI con T da B_r, da SSN mensile, dalle aree, lisciato lungo o no; ARISE MDI+HMI; Mount Wilson; resa polare secolare
  1907–2016). La potenza a un calo dinamico del 20 % resta sotto la soglia dell'80 % in ogni disegno calibrato: per Λ₂₁ (forma 2
  contro forma 1) 23,7 % (01b C2), 39,9 % (01b R1), 15,3 % (09 R1), 17,3 % (A-L sotto G1; sotto G2 lo scenario non è realizzato), con
  il test non calibrato per 09 C2; per i fattori di Bayes limiti inferiori di Wilson della discriminazione fra il 4 % e il 37 %; per O1
  (previsione fuori blocco) 6,5–45,5 %; per la rilevazione del termine dinamico in C1 43 % (C2) e 56,5 % (R1). Anche la forma 1 contro
  l'assenza di quenching (M0) è non decidibile per potenza in tutti i disegni calibrati.
- **τ: non identificato sul dato** in tutti i casi; O3 (rilevazione e identificazione congiunte con limite inferiore di Wilson ≥ 80 %) non
  è mai superato: 0/1000 repliche in A-T, A-T-V e A-L; in C1 τ è identificato al più nel 7–8 % delle repliche e la forma 2 è dichiarabile
  al più nel 3 %; in S5 τ è pubblicabile al più in 12 repliche su 200. Le posteriori di τ sono vicine al prior o dipendono dal prior;
  il BIC e il supporto relativo R(τ) sono quasi piatti (descrittivi).
- **Unica informazione calibrata nuova: un limite sul calo dinamico (O2 di A-T-V).** Per 01b e 09, separatamente, A-T-V dà **δ < 0,20 in
  C2 e δ < 0,30 in R1 (95 % calibrato sul reticolo verificato)**. Il limite riguarda il calo fra il primo e il terzo quartile di |Ṫ| di
  ciascun proxy a T mediano, con rumore fisso e generatore E-b congelato. Nelle simulazioni δ e τ sono iniettati nelle singole regioni R1
  prima dell'aggregazione in C2. **O2 non superato**: sotto M1 al 10 % il test rifiuta δ ≥ 0,20 in 393/1000 repliche per 01b e 259/1000
  per 09 in C2. Il fit resta chiuso e τ resta indeterminato. (In 09 R1 il δ₀ = 0,10 non è calibrato, 65/1000; il limite a 0,30 resta
  valido perché la cascata procede dai margini maggiori.)
- **Fattori di Bayes e P(M | dati):** sull'efficienza HMI i log₁₀ BF dei confronti calibrati (A, A-T) sono non decisivi (|log₁₀ BF₂₁| e |log₁₀ BF₁₀| ≤ 0,29 con i prior primari;
  solo il B_φ pilota, esplorativo e senza calibrazione, arriva a +0,45); sulla resa polare log₁₀ BF₂₁ = +1,27 è un **«favore apparente a
  M2, non calibrato»** (valori pari o maggiori sotto M0 nel 53 % delle repliche G1 e nel 91 % delle G2) e la P(M2 | y) = 0,91 non si legge
  come probabilità calibrata. I BIC nominali preferiscono M0 in tutte le versioni di T e nella resa polare.

## 2. Tabella unica (verdetti calibrati in grassetto; il resto descrittivo)

Legenda: «n.d.» = non disponibile (non calcolato in quel disegno); «n.a.» = non applicabile al metodo. log₁₀ BF con i prior primari. Potenze
e falsi favori su 1000 repliche di verifica nei disegni A-T, A-T-V e A-L; negli altri disegni il numero di repliche è quello delle
fonti (tabella D, programma della nota). «Wilson inf.» =
limite inferiore dell'intervallo di Wilson 95 %. δ = calo dinamico a T mediano fra i quartili di |Ṫ|. Livello primario per primo.

| Dato (risposta; T) | Passo | Bayes sulle due forme (log₁₀ BF₂₁, log₁₀ BF₁₀) | Λ₂₁ (forma 2 contro 1) | Λ₁₀ (forma 1 contro M0) | ΔBIC (M1−M0; M2−M1), descrittivo | O1 (previsione fuori blocco) | O2 (limite su δ) | O3 e τ | R(τ) e posteriore di τ (descrittivi) | Affidabilità di P(M \| dati) |
|---|---|---|---|---|---|---|---|---|---|---|
| Efficienza HMI; T da B_r HMI mascherato (03), C2 e R1 | A (§ 20); B, C1, H3 | −0,037 e +0,042 (C2), −0,026 e −0,051 (R1): **«evidenza non decisiva; non decidibile per potenza»** (Wilson inf. della discriminazione di BF₂₁ 22,6 % C2, 25,6 % R1) | n.d. (nessuna calibrazione equivalente: P10b) | n.d.; B, osservato: «M1 non migliora su M0» (descrittivo); B, potenza sintetica a calo del 10 %: 8,5 % C2, 19 % R1 | +4,8; +5,1 (C2); +5,2; +5,2 (R1): M0 | **non decidibile per potenza** (C1, test 1: guadagno −2,89 % C2, −0,35 % R1; potenza 17 % e 16,5 % a δ = 20 %) | **nessun margine dichiarabile** (C1; rilevazione di δ in C1: potenza 43 % C2, 56,5 % R1 a δ = 20 %) | **O3 non superato** (C1: τ identificato al più nel 7–8 %, forma 2 dichiarabile al più nel 3 %); insieme Δ log L ≤ 3 con b = 0 | R(τ) 0,86–1 su 0–3000 giorni; posteriore C2: mediana 0,57 anni, 90 % 0,12–2,84, P(τ > 1 anno) 32 % contro 41 % del prior (23–61 % con i 4 prior di τ); copertura n.d. | P(M0, M1, M2) = 0,32/0,35/0,32 (C2), 0,37/0,33/0,31 (R1); affidabilità per classi n.d. |
| Efficienza ARISE MDI+HMI (cicli 23–25; 2176 regioni R1, 351 celle C2); T da B_r MDI+HMI | A (secondario), E-b | +0,139 e +0,241 (C2), +0,008 e −0,288 (R1): **«non decisiva; non decidibile per potenza»** (Wilson inf. 23,3 % C2, 36,7 % R1) | n.d. | n.d. | n.d. | n.d. | n.d. | **O3 non superato** (E-b, R1: 1/200 repliche con τ identificato a δ = 20 %, Wilson 0,09–2,8 %) | posteriore C2: mediana 1,06 anni, 90 % 0,13–3,93, P(τ > 1) 52 % contro 41 % | P = 0,19/0,34/0,47 (C2), 0,49/0,25/0,26 (R1); n.d. |
| Efficienza HMI; T = ±√SSN mensile (01b), C2 254 celle e R1 1931 regioni | A-T, A-T-V (§§ 35.1, 35.4) | −0,051 e −0,062 (C2): **«evidenza non decisiva; non decidibile per potenza»** (discriminazione di BF₂₁ 269/1000 a δ = 20 %, Wilson inf. 24,2 %; falsi favori ≤ 32/1000); R1 stessa lettura | 0: **«nessun rifiuto della forma 1; non decidibile per potenza»** (calibrato; potenza 237/1000 C2, 399/1000 R1 a δ = 20 %) | 0,06 (C2): **«nessun rifiuto di M0; non decidibile per potenza»** (potenza 65/1000) | +5,0; +5,1 (A-T-V, C2); +5,1; +5,1 (§ 6.3): M0 | «O1 non valutato con calibrazione» | **δ < 0,20 in C2, δ < 0,30 in R1 (95 % calibrato sul reticolo verificato); O2 non superato** (393/1000 sotto M1) | **O3 non superato** (0/1000; copertura prima della selezione: bayesiana 987–997/1000 in C2 e 960–987 in R1, per inversione 970–993; fra le repliche che superano il criterio congiunto O3, zero, la copertura è non verificabile); **«τ non identificato sul dato»** | R(τ) ≥ 0,97 (A-T-V, C2); posteriore § 6.6 C2: mediana 0,55 anni, P(τ > 1) 31 % contro 41 % | P(M) osservate C2 0,38/0,33/0,29; P(M2) troppo sicura nelle classi 0,8–1 (classe 0,9–1: 96 % previsto, 73 % vero); Brier 0,66 e 0,62 |
| Efficienza HMI mensile (eq. 24), mese × emisfero; T = ±√SSN mensile, χ = τṪ firmato | S2 (§ 28) | n.d. | n.d. | n.d. | n.d. | **non decidibile per potenza** (20,5 % N, 16,5 % S a δ = 20 %; al Nord il limite superiore di Wilson dei falsi positivi supera il 10 % in due angoli) | **nessun margine dichiarabile** | **O3 non superato** (0/16 scenari); fit non ammesso | n.d. | n.d. |
| Efficienza HMI mensile; T lisciato lungo: SSN mensile con SG su 49 mesi; B_r con SG su 55 rotazioni | S5 (§ 34.4) | n.d. | n.d. | n.d. | n.d. | **non decidibile per potenza** (SSN: 8,5 % N, 6,5 % S; B_r Nord 12,5 %; B_r Sud senza supporto) | **nessun margine dichiarabile** | **O3 non superato** (0/16); fit non ammesso | n.d. | n.d. |
| Efficienza HMI; T dalle aree delle macchie (09), C2 125 celle e R1 920 regioni | A-T, A-T-V | −0,124 e −0,053 (C2): **«non decisiva; non decidibile per potenza»** (discriminazione 54/1000, Wilson inf. 4,2 %) | 0: **«non calibrato»** in C2 (66/1000 sotto M1 con c = 0,45); R1: **«nessun rifiuto della forma 1; non decidibile per potenza»** (153/1000) | 0,122 (C2): **«nessun rifiuto di M0; non decidibile per potenza»** (88/1000) | +4,2; +4,3 (A-T-V); +3,9; +4,3 (§ 6.3): M0 | «O1 non valutato con calibrazione» | **δ < 0,20 in C2, δ < 0,30 in R1 (95 % calibrato sul reticolo verificato); O2 non superato** (259/1000 sotto M1) | **O3 non superato** (0/1000; copertura prima della selezione 994–999 bayesiana, 964–990 per inversione); **«τ non identificato sul dato»**; nodi d'inversione non calibrati: τ = 0 (C2), 0,25 e 10 anni (R1) | R(τ) ≥ 0,94; posteriore § 6.6 C2: mediana 0,43 anni, P(τ > 1) 22 % | P(M) osservate C2 0,39/0,35/0,26; classe 0,9–1: 96 % previsto, 71 % vero; Brier 0,64 e 0,61 |
| Efficienza Mount Wilson 1976–2012; T dalle aree, C2 | B1 (§ 19) | n.d. | n.d. | n.d. | n.d. | **non decidibile per potenza** (O1: 45,5 % a δ = 20 %) | **nessun margine dichiarabile** | **O3 non superato** (nessuno dei 16 scenari consente di pubblicare τ); fit chiuso | n.d. | n.d. |
| Resa polare HMI e MDI (eq. 23; test 5, previsione 5) | C, C esteso, test 5 ricalibrato (§§ 15, 20) | n.a. | n.a. | n.a. | n.d. | n.a. (test γ, ricalibrato post hoc: **indeciso**; potenza 69 % a −20 % con HMI, 25,9 % con MDI) | n.d. | n.d. | n.d. | n.d. |
| Resa polare secolare (eq. 23, prima forma), 127 celle 1907–2016; T dalle aree | C lungo (§ 22.1) | n.a. | n.a. | n.a. | n.d. | n.a. (test γ, previsione 5: **calibrato, non decidibile per potenza**, 23,9 % a −20 % per DS di \|Ṫ\|) | n.d. | τ: tutta la griglia 0–5 anni ammessa (secondaria 3) | n.d. | n.d. |
| Stessa resa polare secolare | A-L (§ 35.2) | +1,27: **«favore apparente a M2, non calibrato»** (BF₂₁ > 10 sotto le nulle in 613–980/1000); +0,02: **«non decisiva; non decidibile per potenza»** (falsi favori di BF₁₀ sotto M0 249 e 158/1000) | 0: **«nessun rifiuto della forma 1; non decidibile per potenza»** (calibrato; 173/1000 sotto G1; sotto G2 M2 a δ = 20 % non realizzato) | 0: **«nessun rifiuto di M0; non decidibile per potenza»** (74 e 3/1000) | +4,84; +4,84 (massimi coincidenti a c = 0): M0 | «O1 non valutato con calibrazione» | **«nessun margine dichiarabile»** (frontiere non realizzate in G2) | **O3 non superato** (0/1000, entrambe le vie); **«τ non identificato sul dato»**; copertura bayesiana dell'intervallo 5–95 % nei tre scenari O3 (c = 0,10), G1 e G2, prima della selezione 19–561/1000 (intervalli stretti e spostati verso τ lunghi), 18–559 fra le 854–1000 repliche selezionate da log₁₀ BF₂₁ > 1, non verificabile fra quelle che superano il criterio congiunto (zero); per inversione 969–1000 prima della selezione | R(τ) = 1 su tutta la griglia (Λ_τ = 0); posteriore 5–50–95 % 0,90/3,13/4,78 anni contro prior primario 0,12/0,71/4,11 (col prior corto 0,20/1,41/1,94) | P = 0,05/0,05/0,91 **non affidabili**: con G1 e G2 la classe 0,9–1 di P(M2) ha frequenza vera 0,39 e 0,35; Brier 0,37 (forma del modello), 1,11, 1,27 |

Note alla tabella:
- R1 e C2 derivano dalle stesse regioni, e le righe HMI condividono la stessa risposta: **le evidenze non si sommano** né si moltiplicano.
  La resa polare (eq. 23) è una verifica **indiretta** dell'efficienza dell'eq. (8) (integra emersione, trasporto e accumulo).
- I ΔBIC usano definizioni diverse (§ 6.3: SSE del runner; A-T-V: verosimiglianza a rumore fisso; A-L: rumore G2 con scala solare): si
  confronta solo il segno (sempre positivo, M0 preferito), non il valore fra campioni. Il § 6.3 dà anche, per la risposta HMI con il
  predittore B_r MDI+HMI (05), +4,6 e +5,1 in C2.
- C lungo, secondaria 3: profilo piatto, ΔSSE 1,8·10⁻⁶ contro soglia 0,145.
- Le P(M | dati) del § 6.6 per le altre versioni di T sono descrittive, senza calibrazione (P(M2) 0,19–0,36, eccetto il B_φ pilota 0,50–0,60,
  con criterio d'orientazione fallito nel ciclo 24).

## 2b. Massimi, probabilità condizionate alle due forme, sensibilità ai prior, punteggi fuori blocco (descrittivi)

- **Massimi di log-verosimiglianza** (differenze Δℓ = Λ/2, stesso livello e stesso campione): A-T-V Δℓ(M2 − M1) = 0 in tutti i casi;
  Δℓ(M1 − M0) = 0,030 (01b C2), 0 (01b R1), 0,061 (09 C2), 0,025 (09 R1); A-L 0 e 0.
- **P(M2 | dati, M1 o M2) = BF₂₁/(1 + BF₂₁)** (prior uguali sulle due forme), prior primari e intervallo sui 12 prior di c e τ (18 in A-L):
  HMI 03 0,48 (C2: 0,40–0,52; R1: 0,42–0,51); ARISE 0,58 (C2: 0,54–0,59) e 0,50 (R1: 0,45–0,52); 01b 0,47 (C2: 0,38–0,51) e 0,49 (R1:
  0,43–0,52); 09 0,43 (C2: 0,30–0,48) e 0,41 (R1: 0,27–0,47); resa polare (A-L) 0,95, **non calibrata** (0,77–0,98 sui 18 prior di c e τ;
  0,69 e 1,00 con i due prior alternativi delle rese α; sotto M0 la P(M2 | y) media a tre modelli è 0,79 con G1 e 0,97 con G2).
- **P(M2 | dati) a tre modelli, sensibilità:** HMI 03 C2 0,23–0,36 con i 12 prior; ARISE C2 0,42–0,47; 01b C2 0,19–0,34; 09 C2 0,15–0,32
  (§ 6.6); resa polare: log₁₀ BF₂₁ da 0,53 a 1,70 con i 18 prior di c e τ, 0,35 e 3,78 con i due prior di α.
- **Punteggi predittivi fuori blocco** (passo A, somma dei log-score): M2 sotto M1 in tutti e quattro i casi HMI/ARISE (da −0,16 a
  −0,73 nat); non calcolati in A-T, A-T-V e A-L (O1 non valutato con calibrazione).

## 3. Che cosa dice ciascun metodo

- **Fattori di Bayes (passo A, A-T, A-L).** Dove sono calibrati (HMI: falsi favori ≤ 62/1000 in tutte le nulle) i log₁₀ BF osservati stanno
  tutti nella banda [−1; 1]: evidenza non decisiva, e la discriminazione a δ = 20 % è troppo bassa (limiti inferiori di Wilson fra il 4 %
  e il 37 %, soglia 80 %) per un verdetto. Sulla resa polare log₁₀ BF₂₁ supera 1, ma lo fa anche sotto M0 nella maggioranza delle
  repliche: non è un'evidenza per la forma 2.
- **Rapporti di verosimiglianza calibrati (A-T-V, A-L).** Λ₂₁ = 0 in tutti i casi osservati (il massimo della forma 2 non migliora quello
  della forma 1); dove il test è calibrato, la potenza a δ = 20 % è 23,7 % e 39,9 % (01b C2, R1), 15,3 % (09 R1), 17,3 % (A-L, G1). Λ₂₁
  misura il fit sul campione e non sostituisce O1.
- **BIC e R(τ) (§§ 6.3–6.4, A-T-V, A-L):** nominali, non calibrati; preferiscono M0 in tutte le 15 versioni di T e nella resa polare; R(τ)
  quasi piatto: il BIC non identifica τ.
- **Obiettivi del 17/12 (O1–O3):** O1 mai superato dove valutato (C1, S2, S5, B1), «non valutato con calibrazione» in A-T-V e A-L; O2 senza
  margine ovunque tranne A-T-V (limite calibrato, O2 non superato); O3 mai superato.
- **Affidabilità di P(M | dati) e della posteriore di τ:** sull'efficienza HMI (A-T) P(M2) alta è troppo sicura (descrittivo, classe per
  classe); sulla resa polare (A-L) P(M2) è affidabile solo se il modello di rumore assunto è vero, e non lo è sotto G1 e G2; anche la
  posteriore di τ sotto M2 è troppo stretta (coperture fra il 2 % e il 56 % nei tre scenari O3).

## 4. Perché non si decide (circoscritto ai disegni verificati)

- Su un ciclo quasi sinusoidale Ṫ² ≈ ω²(A² − T²): la forma 2 si riduce a una forma 1 per τω ≤ 1 (τ ≲ 3,5 anni con periodo magnetico di 22
  anni; resoconto § 6.2). L'informazione su τ viene solo dalle deviazioni dall'ellisse T–Ṫ dentro e fra cicli: HMI copre uno o due cicli,
  la resa polare undici, ma con rumore grande rispetto all'effetto e con un generatore fisico (G2) che non realizza gli scenari dinamici
  richiesti (δ = 20–30 %).
- Con le celle HMI disponibili la potenza attesa di O1 a δ = 20 % è dell'ordine del 20 % (proiezione della tabella D, non eseguita).

## 5. Confronti già calibrati su HMI 03 e conseguenze per P10 (programma § 7)

- **Già calibrati su B_r HMI mascherato (03):** fattori di Bayes (passo A: falsi favori, discriminazione); O1 (C1, test 1), O2 e O3 (C1,
  ricalibrazione post hoc); forma 1 (B, potenza); S5-B_r Nord (filtro diverso, SG su 55 rotazioni, e campione mensile diverso).
- **Non calibrato su HMI 03: il test Λ₂₁ = 2(sup ℓ₂ − sup ℓ₁) con lo stesso disegno, nullo composito e verifica indipendente** (A-T-V lo
  calibra solo per 01b e 09; A-L sulla resa polare). **Quindi P10b non si salta** e segue P10a (condizione del programma: si salta solo con
  una calibrazione equivalente di Λ₂₁ sullo stesso campione HMI 03 e con lo stesso disegno). P10c resta previsto anche se il test osservato
  di P10b si ferma.

## 6. Decisioni per Gianluca (§ 3 del programma)

- **D1** (dopo P7): quarta famiglia di dinamo o D3-R3, oppure fermarsi. **D2** (dopo P7–P8): via e data di una scaletta d'articolo.
  Scritte in `DECISIONI_PER_GIANLUCA.md`; nessun passo restante ne dipende.
- **D3** non è attivata: nessun favore calibrato e nessun τ identificato. Il limite O2 di A-T-V è un esito calibrato, ma non è un favore
  né un τ: lo si segnala qui.
