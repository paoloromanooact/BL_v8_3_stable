# Equazione (8), fit di dinamo D3-R2 — D3-R con il metodo di fit vincolato alla regione ammissibile

**NON CONGELATO — tentativo chiuso il 24/12/2026** (programma § 33): la diagnosi S4/S4b (`docs/EQ8_D3R2_DIAGNOSI.md` §§ 4–4c) non
ha soddisfatto il criterio concordato con Codex prima della corsa; D1 di D3-R2 non si esegue. Testo conservato come documentazione.

**BOZZA rev. 2** (Claude, sessione autonoma del 24/12/2026; rev. 2 dopo il MODIFICO di Codex
`reviews/AUTONOMA_20261224/RISPOSTA_CODEX_D3R2_PROT_R1.txt`; `reviews/AUTONOMA_20261224/COMPITO.md`, passo 2), da rivedere con
Codex fino ad ACCETTO; poi copia congelata `docs/PROTOCOL_EQ8_D3R2.md`. Decisione di Gianluca del 23/12, 17:55 (programma
§ 34.1): «provare a calibrare D3-R con una nuova revisione, D3-R2, che cambia solo il metodo di fit». Diagnosi:
`docs/EQ8_D3R2_DIAGNOSI.md`.

**Revisione post hoc del solo metodo di fit**, decisa dopo D1 di D3-R (200 repliche, 28 fit falliti, «non calibrato») sulla base
di una diagnosi su **soli record sintetici**, **senza lettura di fit osservati di M2** e senza il fit esplorativo di D3-R (non
eseguito). Il fit osservato di M1 di D3-R era già noto (riuscito, stabile, interno alla regione ammissibile) prima della diagnosi.
Estensione dichiarata, non un punto della nota; non riapre D-L (§ 29), M-AQ (§ 30) né il verdetto di D1 di D3-R, che resta
«non calibrato» e si riporta accanto a quello di D3-R2.

## 0. Punti della nota, domanda

Come D3-R (`docs/PROTOCOL_EQ8_D3.md` § 0): § 1, eq. (1)–(2); § 2, eq. (4), χ = τ ∂ₜB_φ; § 3, eq. (5) (T = ±√SSN) ed eq. (8)
nelle due forme e τ; § 12. Domanda invariata: con il fit vincolato alla regione ammissibile, D1 di D3-R è calibrato e M1
adeguato? Se sì, si prosegue con D1b come in D3-R.

## 1. Che cosa resta identico a D3-R (rev. 2, congelato)

Per rinvio, **senza modifiche**: modello e chiusura (§ 1, compresi limiti, regola d'ammissibilità e suo seme fisso
**44_999_000**, che fa parte della definizione del dominio e non si cambia), dati e impronte (§ 2), legge delle osservazioni a code
pesanti (§ 3), filtro e quasi-verosimiglianza (§ 4), coordinate, tolleranze (ftol 1e-10, gtol 1e-6, 500 iterazioni e un
riavvio), penalità di ω (10⁶ · violazione², violazione residua > 10⁻⁶ → partenza non convergente), penalità 10¹⁰ per
verosimiglianze non finite, 4 partenze di Sobol ammissibili (al più 1024 estrazioni), partenza di M2 anche dall'ottimo di M1 con
r = 0, due ripartenze strutturate, regola di stabilità (0,5 di ℓ fra le due migliori partenze convergenti) e riserva (4 punti
successivi), limiti per famiglia (falliti > 5% → «non calibrato», instabili > 10% → «non calibrato (metodo instabile)»,
divergenze > 5%), regole di Λ (Λ < −1 fallimento di M2, −1 ≤ Λ < 0 posto a 0), simulatore (§ 5), tappe D1 → D1b → D2/D2b/D3 con
statistiche, criterio congiunto, soglie, numero di repliche (D1 200; nullo 200; verifica 200; nulli perturbati 200 + 200;
alternative 100 per τ = 1, 2, 3, 5 anni), pareggiamento d'ampiezza e δ* (§ 6), esiti (§ 7), sensibilità (§ 8), limiti (§ 10).
Codice di D3-R (`scripts/eq8_d3_dynamo.py`, `scripts/eq8_d3_filter.c`) importato **senza modifiche**.

## 2. Che cosa cambia: il metodo di fit (unica modifica)

La stima di D3-R è già definita sul **dominio ammissibile**: il miglior punto d'arrivo ammissibile trovato dalla ricerca
multi-partenza (il punto d'arrivo deve essere ammissibile); ma la ricerca ignorava il vincolo fra la partenza e l'arrivo. Nelle
otto repliche fallite diagnosticate tutte le partenze provate (anche dal parametro generatore e 32 di Sobol) sono arrivate in
punti non ammissibili; in D1 i fit falliti sono 28 su 200, con 214 arrivi su 224 dichiarati convergenti e non ammissibili. La
posizione del massimo globale resta ignota. D3-R2 cambia **solo la ricerca** e il criterio d'arresto accettato:

1. **Ricerca penalizzata.** L-BFGS-B minimizza l'obiettivo di ricerca
   `F(u) = −ℓ(p) + 10⁶ · viol_ω² + 10⁶ · g(p)²` (10¹⁰ se ℓ non è finita, come in D3-R), con
   `g(p) = min(10, max(0, log(3,003/sd_b)) + max(0, log(sd_b/(30/1,001)))) + 0,1 · [periodo dominante fuori da 16–30 anni]`
   (il limite 10 vale per il contributo d'ampiezza: con il gradino del periodo g arriva al più a 10,1),
   `g = 10` se la corsa d'ammissibilità diverge o sd_b (o il periodo) non è finita e positiva. sd_b e periodo sono **quelli della regola
   d'ammissibilità congelata** (stessa corsa di 1300 anni, stesso seme 44_999_000, stessa cache). g = 0 sulla regione ammissibile
   ristretta dello 0,1% in sd di b: lì F coincide con l'obiettivo di D3-R. Al bordo originale (sd_b = 3 o 30) la penalità vale
   10⁶ · log(1,001)² ≈ 0,9985 unità di ℓ.
2. **Stima e convergenza.** Una partenza è convergente se L-BFGS-B, al riavvio, dichiara successo **oppure** si ferma con
   l'arresto «ABNORMAL» della ricerca lineare, e in entrambi i casi il punto d'arrivo è ammissibile (regola congelata,
   invariata), la violazione di ω è ≤ 10⁻⁶ e la ℓ **grezza** (senza penalità) è finita. Gli arresti per limite d'iterazioni o di
   valutazioni restano non convergenti; resta anche il controllo ereditato F < 10¹⁰/2. La stima è il punto d'arrivo convergente
   con la ℓ grezza più alta; stabilità, riserva, ripartenze strutturate e Λ si calcolano sulla ℓ grezza, come in D3-R.
   Conteggi: `n_end_inadmissible` conta gli arrivi con arresto accettabile (successo o «ABNORMAL») e punto non ammissibile;
   `n_abnormal_accepted` gli arrivi convergenti con arresto «ABNORMAL»; `stops` i messaggi d'arresto di tutte le partenze.
3. **Stesso metodo ovunque:** fit osservato e simulati, M1 e M2, D1, D1b e tappe successive.

Motivo delle scelte (diagnosi § 3): la penalità discontinua sull'ammissibilità era stata scartata in D-L rev. 4 perché bloccava la
ricerca lineare; qui la penalità è continua in sd_b (la causa di 6 degli 8 fallimenti diagnosticati) e a gradino solo per il
periodo discreto e per la divergenza, dove il gradino respinge la ricerca verso la regione; l'arresto «ABNORMAL» in punti
ammissibili è accettato perché nella replica instabile diagnosticata (16) 7 partenze su 8 si fermavano così in punti ammissibili
vicini al migliore. Esito della prova diagnostica S4 sulle 11 repliche: `docs/EQ8_D3R2_DIAGNOSI.md` § 4.

## 3. Tappe

- **Fit osservato di M1** rifatto con il metodo di D3-R2 e i nuovi semi di Sobol (solo M1; **nessun fit osservato di M2** prima
  della seconda ricevuta, come in D3-R). Può differire da quello di D3-R (partenze diverse; ricerca diversa dove attraversa punti
  non ammissibili); le differenze si riportano. Il fit osservato di D3-R resta in archivio e non si usa per D3-R2.
- **D1** come D3-R § 6 (200 record dal fit osservato di M1 di D3-R2, rifittati con il metodo di D3-R2; stesse statistiche,
  nessuna tolta; criterio congiunto e soglia leave-one-out; regola del regime). **D1 procede a D1b solo se** M1 è adeguato, la
  tappa è calibrata (falliti ≤ 5%, instabili ≤ 10%, divergenze ≤ 5%) e il fit osservato di M1 è stabile.
- **D1b non parte da solo:** dopo D1 la corsa si ferma; D1b parte solo dopo i due riconteggi indipendenti concordi di D1 (Claude
  e Codex) e con D1 che procede. **D1b** come D3-R § 6, nelle notti successive (fino a 8 notti, ricalcolo del costo dopo la prima, come la deroga di D3-R), con
  precedenza su S5. D2, D2b, D3 come D3-R (seconda e terza ricevuta, codice rivisto con Codex solo se D1b è superato).
- **Se D1 non passa:** D3-R2 si chiude con il suo verdetto («non calibrato» o «modello inadeguato»); **nessun fit esplorativo** è
  previsto da questo protocollo (D3-R2 resta alla cieca sul confronto M1/M2 osservato); un'eventuale deviazione richiede una
  decisione di Gianluca.

## 4. Semi

**Nuovo intervallo 45_300_000–45_399_999** (verificato libero con grep su `scripts/` e `docs/` il 24/12; da registrare al
congelamento), stessa struttura di D3-R spostata di +400 000: D1 45_300_000 + r; nullo 45_310_000 + r; verifica 45_320_000 + r;
nulli perturbati 45_325_000 + r e 45_327_000 + r; alternative 45_330_000 + 1000·j + r; D2b 45_350_000 + r; D3 45_360_000 + 1000·g +
r; copertura 45_370_000 + r; Sobol 45_390_000 (stabilità 45_390_001); rumore lungo del pareggiamento 45_398_000 + j; riserva per
divergenza offset + 500 + r. **Seme d'ammissibilità invariato 44_999_000** (definisce il dominio del modello, § 1). Prove a secco,
selftest e timing fuori registro: tappe ridotte 91_300_000–91_390_001 (stessa struttura, spostata), pareggiamento 91_398_000 + j;
i record della diagnosi usano i semi di D1 di D3-R (44_900_000 + r), già consumati.

## 5. Codice, ricevuta, costi, corse

- `scripts/eq8_d3r2_dynamo.py` (nuovo): importa `scripts/eq8_d3_dynamo.py` **senza modificarlo** e ne sostituisce a tempo di
  esecuzione `fit` (e i riferimenti interni a `fit` di `fit_pair`, D1 e D1b), i semi e i percorsi (`results/EQ8_D3R2/`, ricevuta
  `results/EQ8_D3R2/FREEZE_D3R2.json` con le impronte di questo protocollo, dei codici importati e dei dati; al congelamento le
  impronte dei file ereditati devono coincidere con quelle della ricevuta di D3-R `results/EQ8_D3/FREEZE_D3.json`, altrimenti
  il congelamento si rifiuta). Selftest: g = 0 al
  fit osservato di D3-R; g > 0 e finita agli arrivi non ammissibili della diagnosi; sd_b ≤ 0 e divergenza → g = 10; riproduzione
  esatta dell'obiettivo di D3-R dove g = 0; criterio d'arresto; schema delle uscite. Prova a secco ridotta su record sintetici fuori
  da `results/` con i semi di prova (D1 10 repliche; D1b nullo 2, verifica 1, perturbati 1 + 1, alternative 1 × 4: con due nulli
  la soglia è infinita e il rifit di stabilità col secondo seme di Sobol non parte, quindi quel ramo si prova a parte con un
  controllo leggero su un caso sintetico predisposto); misura dei tempi per stimare D1. Prova a secco completata prima di D1.
- **Corse** solo fra le 18:00 e le 08:55, unità systemd (`MemoryMax=12G`, `MemorySwapMax=0`), lock comune con D3
  (`results/EQ8_D3/run.lock`), ripresa per chiave la sera successiva; mai insieme a S5. Riconteggi indipendenti di Claude e di
  Codex dopo D1 (e dopo ogni tappa).

## 6. Esiti e limiti

Esiti di D3-R § 7, condizionati alla famiglia D3-R e al metodo di D3-R2. Limiti di D3-R § 10, più: (i) metodo scelto dopo aver
visto i fallimenti di D1 di D3-R (post hoc, su record sintetici); (ii) la diagnosi ha usato 11 record di D1 di D3-R, non
riutilizzati (nuovi semi); (iii) le stime vincolate si concentrano sul bordo della regione ammissibile nei record il cui massimo
libero cade fuori: la distribuzione di riferimento del criterio di D1 lo incorpora perché lo stesso metodo si applica a osservato e
simulati; (iv) al bordo originale la penalità di ricerca vale ≈ 0,9985 unità di ℓ: se la ricerca trovasse il minimo globale di
F sul dominio, la stima perderebbe al più ≈ 1 unità di ℓ rispetto al massimo vincolato; la ricerca è locale (partenze multiple,
scelta per ℓ grezza) e questa garanzia non vale in generale: la diagnosi confronta la ℓ grezza con quella del generatore, cioè
misura il divario da quel riferimento ammissibile noto, mentre lo scarto dall'ottimo globale resta ignoto.
