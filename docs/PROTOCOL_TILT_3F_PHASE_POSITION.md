# 3f — Il tilt cambia con la fase di evoluzione o con la posizione sul disco? (HMI, bozza)

Stato: **definitivo**, 9 dicembre 2026 (Claude; revisione di Codex dello stesso giorno con via tecnico al metodo: intervallo
calibrato sugli errori con segno, testo allineato al codice). Seguito del 3e (emendamento E1) e del 3a/3a-a. Nessun tilt
osservato usato prima del fit (precisazione al §7). Congelato con il via di Gianluca; fit unico con `--fit`, soglia e
intervallo letti dai prodotti congelati di calibrazione e verifica (la funzione `fit` è la stessa delle repliche). Pilastro: quenching / tilt
(il «quando» del tilt, `README.md` §3.6).

**Non cieca (dichiarato):** sono noti il 3e (−5,32° [−11,91; +1,27], copertura 93,8 %; pesi di flusso +3,09°; 12 h −4,85°;
epoca «dopo» in media 35° più a ovest), il giornaliero (+3,81° a ±40°, spostamento −2,17° a ±50°), il prima/dopo di
pendenza (+17,20° [−19,47; +53,87]), il 3a (artefatti di disco: nessuno riproduce R1/R2) e il 3a-a/3a-b del 9/12
(nessuna distorsione flusso × longitudine riproduce contrasto e calo insieme; pendenza entro regione decrescente con |LON|).

## 1. Problema

Nel 3e il contrasto «dopo meno prima del massimo di flusso» confonde il tempo con la posizione sul disco: dentro ogni regione
la fase e la longitudine crescono insieme. Il confronto a coppie non le può separare. Qui si usano **tutte le epoche** di ogni
regione e si separa un **salto di livello alla fase** (dopo il massimo) da un andamento **liscio con la longitudine**
(LON, LON²), con la potenza e i falsi positivi misurati su simulazioni che contengono gli artefatti di disco del 3a.

## 2. Campione e variabili

- Campione W del 3a (±50°, stesse HARP di C, famiglie non riservate; 15.664 epoche, 2.217 regioni), stimatore e moduli
  archiviati invariati; A = 1 dopo il massimo orario di USFLUX (definizione del 3e), A = 0 prima; epoche senza massimo
  escluse. Sensibilità: C (±40°); censimento a 12 h dove disponibile (40 HARP appaiabili del 3e).
- Diagnostica di identificabilità prima dei modelli (nessun tilt): correlazione entro regione fra A e LON, quota di regioni
  con il massimo a est del meridiano, distribuzione della longitudine al massimo; fattore di inflazione della varianza del
  termine di fase.

## 3. Modelli (effetti fissi per regione, minimi quadrati; la dipendenza AR(1) per giorno entro regione, le famiglie e gli
   artefatti stanno nel generatore sintetico, e la distribuzione delle statistiche è calibrata su di esso, non assunta)

- **M0:** tilt = effetto di regione + β_w · s(ℓ − ℓ̄_h) + LON + LON².
- **M1:** M0 + **δ · A** (salto di livello dopo il massimo; **δ è già in gradi di tilt**, non scalato con la latitudine;
  un salto proporzionale a sin λ si scriverebbe δ · A · s e si convertirebbe a 16°: non è il modello scelto).
- **M2:** M1 + **γ · A · s(ℓ − ℓ̄_h)** (la pendenza flusso–tilt cambia dopo il massimo).
- Grandezza principale: δ in gradi, con intervallo; secondaria γ (a 16°, come C_w). Confronto M1 contro M0 e M2 contro M1 con il rapporto di
  verosimiglianza e il BIC, riportati entrambi.

## 4. Calibrazione (prima di leggere il tilt; generatore del 3a, risposte sintetiche sul disegno reale)

- **Nulli (δ = γ = 0):** N0 e gli scenari ancorati del 3a con artefatti di disco (FB, FN, TN, TO, TS, C1–C5) e le distorsioni
  flusso × longitudine del 3a-a (FLw, FLa a ±½ a₁ e ±a₁): per ognuno, frequenza di «fase rilevata».
- **Alternative:** δ = −3°, −5°, −8° a 16° (salto vero), con e senza C1; γ come nel prima/dopo.
- 500 repliche per scenario, numeri casuali comuni, semi in una zona nuova da registrare.
- **Soglia:** il valore del rapporto di verosimiglianza M1 contro M0 sopra il quale «fase rilevata» capita in al più il 5 % in
  **ogni** scenario nullo (soglia calibrata sul caso peggiore, non quella nominale di 3,84). Se nessuna soglia ragionevole
  tiene i nulli sotto il 5 %, la fase **non è separabile** dalla posizione con questo disegno: si dichiara e il fit osservato
  non si fa.

## 5. Lettura (da fissare prima del fit)

- «Salto di fase rilevato» solo se LR(M1:M0) supera la soglia calibrata; si riportano δ, il suo intervallo, la potenza
  misurata a −3/−5/−8° e i falsi positivi del caso peggiore.
- Altrimenti «non separabile» o «non rilevato» con la potenza: un esito negativo non esclude salti più piccoli di quelli con
  potenza ≥ 80 %.
- Nessuna attribuzione fisica (evoluzione della regione contro geometria) oltre ciò che le simulazioni coprono.

## 6. Da fare prima del congelamento

Codice (riuso del 3a e del giornaliero, senza modifiche), selftest su sintetici, diagnostica di identificabilità, corsa di
calibrazione (stima: pochi minuti con 4 processi, come il 3a), soglia, revisione, via di Gianluca, un solo fit.

## 7. Codice, identificabilità e calibrazione (9 dicembre 2026, prima di ogni lettura del tilt)

- Codice `scripts/tilt_3f_phase_position.py` (selftest 8/8: generatore uguale alla replica del 3a sotto la verità del 3a entro
  10⁻¹⁰; salto di −5° ritrovato esattamente senza rumore); minimi quadrati con effetti fissi per regione; statistiche
  T10 = n log(RSS0/RSS1) e T21 con distribuzione nulla calibrata (non assunta). Verità di base: contrasto osservato (T38).
- Identificabilità (`reviews/TILT_3F_IDENT_20261209/`, nessun tilt): 635 regioni con epoche prima e dopo il massimo a ±50°;
  correlazione entro regione fase–LON mediana 0,65; longitudine della **prima epoca giornaliera dopo il massimo**: quantili
  10–90 % da −36° a +42°, e per il 66 % delle regioni quella prima epoca è a est del meridiano; fattore di inflazione della
  fase 1,16.
- Calibrazione (`results/TILT_3F_CALIBRATION/`, 22 scenari × 500 repliche, seme 37_090_000): **soglia T* = 8,24** (caso
  peggiore: scenario C4 del 3a, artefatti combinati con distorsione fuori modello); con T* tutti i nulli stanno entro il 5 %
  (N0 0,4 %, C4 5,0 %); gli artefatti spostano δ al più di +0,41° (C4) e −0,33° (C5); DS di δ 0,73–0,80°. **Potenza: 94 % a
  −3°, 100 % a −5° e −8°** (anche con C1). **Separabile** secondo la regola del §4.
- **Precisazione sul tilt (Codex, 9/12):** il codice carica il campione del 3a con la colonna dei tilt archiviati (come il
  3a) e la **elimina** prima di ogni calcolo: selftest, identificabilità e calibrazione usano solo risposte sintetiche; il
  tilt osservato non entra in nessun numero di questa bozza.
- **Intervallo calibrato (correzione di Codex, 9/12):** l'intervallo ±1,96 · DS copriva solo l'88,8 % nello scenario C4
  (90,8 % con la DS più larga), perché gli artefatti spostano δ con un segno. Nuovo intervallo dagli errori simulati con il
  loro segno, caso peggiore su tutti i 22 scenari (repliche 0–499): **[δ̂ − 2,02°; δ̂ + 1,79°]** (larghezza 3,82°; estremi da
  C4 e C5). **Verificato su repliche distinte (500–999): copertura minima 96,4 % (C5)**, tutti gli scenari tra 96,4 % e
  99,0 % (`results/TILT_3F_INTERVAL/`). Sulle stesse repliche distinte la soglia T* = 8,24 dà falsi positivi al più del
  3,4 % (C4) e potenza 94 % a −3°, 100 % a −5° e −8°.
- Lettura proposta da fissare (§5): «salto di fase rilevato» se T10 > 8,24, con δ̂ e l'intervallo calibrato sopra;
  altrimenti «non rilevato», e con questa potenza un salto di 3° o più sarebbe stato visto nel 94 % dei casi. M2 (cambio
  della pendenza col flusso) solo descrittivo.
