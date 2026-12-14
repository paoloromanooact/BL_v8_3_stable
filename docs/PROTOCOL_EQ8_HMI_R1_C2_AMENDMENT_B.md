# Equazione (8), R1/C2 — emendamento B (fit osservato)

Emendamento al [protocollo](PROTOCOL_EQ8_HMI_R1_C2.md) (rev. 3, tappa A congelata il 14/12/2026, ricevuta
`results/EQ8_HMI/R1/FREEZE_STAGE_A.json`). Scritto il 14/12/2026 da Claude dopo la revisione di Codex del modulo del fit
osservato (`reviews/REVISIONE_MUTUA_EQ8_20261214/`). Si congela insieme alla tappa B: la ricevuta B ne fissa l'impronta.

**Stato di cecità.** Nessuna risposta osservata di R1 o C2 è stata letta per scriverlo. Non è cieco rispetto ai risultati di
C1, del fit fisico e dell'analisi delle sorgenti, tutti in variante B (T_syn diretto). I predittori T_sharp sono stati
guardati solo nel pilota P0 (13/12).

Il protocollo resta invariato. L'emendamento fissa ciò che il protocollo lasciava aperto e corregge tre punti segnalati da
Codex. Codice: `scripts/eq8_hmi_r1_observed.py`, modulo separato che importa il runner congelato senza modificarlo.

## 1. Regole dei verdetti

- **Solo la variante A.** Verdetti solo con T = √T_syn, w = 7 CR, soglie e margini dal riepilogo di potenza della variante A.
  R1 è primario, C2 è la replica. La variante B, le altre finestre, il proxy integrale e T_sharp non emettono verdetti.
- **Non calibrato.** Il livello è «non calibrato» e non emette verdetti in due casi:
  - il controllo di adeguatezza fallisce;
  - una statistica della decisione manca o non è finita. Sono rilevazione, forma (2), s₀, test 1, previsione 1, δ, a, il
    profilo di τ e le quattro statistiche dei margini.
- **Intervallo di adeguatezza.** Per ogni livello, e per M1 e M2, si usano la deviazione standard dei residui medi di cella
  e la loro AR(1) fra CR consecutive. L'intervallo va dal minimo al massimo delle repliche di verifica del generatore
  centrale: verità nulle M0, M1, M3, M5 e dinamiche M2 a tutti i margini.
  - Se il generatore non ha una statistica finita, il controllo fallisce.
  - Se manca la statistica osservata, il controllo fallisce.
  - Il testo B compilato riporta, per livello, modello e statistica, gli estremi e il numero di repliche con valore finito
    (Codex, secondo giro).
- **τ.** Si chiama «identificato» solo se lo studio di potenza lo identifica in almeno l'80% delle repliche in almeno uno
  scenario dinamico centrale (protocollo, «Uso»). Altrimenti il fit riporta solo i limiti, cioè i tratti della griglia
  sotto soglia, e la forma (2) non si dichiara. In quel caso il fit primario non pubblica una stima puntuale di τ: τ e
  `tau_defined` valgono null e si riportano il profilo e i tratti sotto soglia.
- **R1 contro C2.** Il JSON confronta stato, lettura e margini dei due livelli. Se differiscono riporta «non robusto al
  livello di aggregazione», altrimenti «concordi».

## 2. Test 3 della nota: descrittivo

Lo studio di potenza della tappa A non simula il residuo di Joy, quindi non esiste una soglia calibrata per «χ più
informativo di T». Il test 3 si riporta come **descrittivo**, senza verdetto.

Procedura:
- Si usano i blocchi di 12 CR da CR 2100, con guardia max(3, (w − 1)/2).
- Per ogni blocco tenuto fuori, la legge di Joy si **ristima dentro la partizione di addestramento**:
  - le righe sono fuori dal blocco e dalla guardia;
  - le famiglie del blocco sono escluse;
  - solo regioni con H = +1;
  - pendenza per l'origine su sin|λ|, per ciclo × emisfero, con almeno 10 regioni.
  - I residui delle righe di addestramento e di prova usano quella pendenza. Non si usano i residui precalcolati del
    catalogo, che possono incorporare tilt del blocco valutato.
- I tre modelli (composizione + T, + χ_s, + T + χ_s) si stimano sui residui di addestramento e si valutano sul blocco.
  - Si riportano gli SSE fuori blocco e i guadagni di χ_s e di T + χ_s su T.
  - Il calcolo si fa su tutte le righe e nelle fasi di salita (Ṫ > 0) e declino (Ṫ < 0). Nelle fasi, stima e valutazione
    usano le righe della fase; la legge di Joy usa tutte le righe di addestramento.
  - Se l'SSE di riferimento (composizione + T) è nullo, il guadagno si riporta mancante, con il numero di righe valutate.

## 3. T_sharp (sensibilità descrittiva)

- **Istante giornaliero.** Dall'inventario dei metadati SHARP si sceglie, per ogni giorno, **un solo istante globale**: il
  T_REC più vicino alle 12:00 TAI entro ±6 ore fra tutti i record del giorno. A parità di distanza vale il più antico. La
  scelta precede ogni filtro sulle HARP.
- **Filtri.** Al solo istante scelto: |LON_FWT| ≤ 60°, |LAT_FWT| ≤ 40° e USFLUX finito. L'emisfero è dato dal segno di
  LAT_FWT.
- **Giorni.** Un giorno senza istante valido è mancante. Un emisfero vuoto in un giorno valido vale 0.
- **CR.** Il valore per CR è la media delle somme giornaliere sui giorni validi. Con meno di 20 giorni validi la CR è
  mancante, come nel pilota P0.
- **Esclusioni.** In R1 si esclude la famiglia (`family_id`) della regione. In C2 si escludono le HARP della cella (le
  regioni della cella, come nel protocollo).
- **Unità e scale.**
  - L'unità è fissata prima della radice: 10²¹ Mx.
  - Le scale fisse sono proprie del proxy. Scala di T e scala del tasso hanno con la mediana di T e con la mediana di |Ṫ|
    (w = 7) lo stesso rapporto che hanno le scale di T_syn sulle stesse righe di R1.
  - I riferimenti di δ (mediana di T, 1° e 3° quartile di |Ṫ| sulle celle CR × emisfero) vengono dai predittori T_sharp
    di R1.
- **Righe.** Si escludono le righe senza predittori T_sharp completi e se ne riporta il numero.

## 4. Altre sensibilità prespecificate (descrittive)

- **Finestre.** Il livello resta SG 7. Con w = 3, 5, 11 e 15 cambiano la colonna del tasso, la guardia max(3, (w − 1)/2) e
  i riferimenti di δ, ricalcolati con i quartili di |Ṫ| della finestra. Si fa per R1 e C2. Nella variante A le statistiche
  dei margini si confrontano con le soglie di w = 7, come riscontro descrittivo (protocollo, «Esclusione su tutte le
  finestre»).
- **Proxy integrale, T − T_min.** Per emisfero si sottrae il minimo della serie per CR trasformata (√T_syn integrale),
  prima della lisciatura. Riferimenti di δ ricalcolati, scale invariate.
- **Profili di ℓ e κ.** Per M3 e M5 si riporta la ΔSSE/SSE relativa al minimo per ogni ritardo ℓ e ogni scala di
  memoria κ.
- **Test 4.** Le concordanze contano le due disuguaglianze strette (|Ṫ| maggiore ed efficienza minore, o viceversa). Le
  discordanze si contano allo stesso modo, i pareggi a parte.

## 5. Uscite obbligatorie

Per ogni livello (R1 e C2) e per ogni variante:
- tutte le statistiche della procedura e il profilo di τ sulla griglia;
- gli SSE fuori blocco per blocco e per modello (M0–M5, M2b, Mχ, eq. 18 e 19);
- i guadagni con ogni singolo blocco omesso, per le coppie M2/M1, M4/M1, Mχ/M1, M2/M3, M2/M4, M2/M5, M4/M3, M4/M5 ed
  eq. 19/18;
- il blocco CR 2280–2291 riportato a parte;
- il BIC nominale, con k che conta i coefficienti di composizione, i parametri del denominatore e uno per ogni scelta di
  griglia;
- il taglio al minimo del ciclo (±6 CR attorno a CR 2223), con verifica fuori blocco. Con il proxy mascherato il taglio
  toglie 10 righe di R1 su 1938 e nessuna cella di C2 su 255 (conteggio sui soli predittori): in C2 coincide con il fit
  primario e si riporta come tale;
- l'effetto totale (composizione senza i termini in |λ|);
- il contrasto non vincolato con errori HAC;
- i test 2 e 4 della nota. Il test 4 include M1 e M2 stimati separatamente per emisfero.

Uscite specifiche:
- **R1:** il riscontro di forma cos λ sin γ H, l'analogo della (12) per regione; i pesi uniformi e √Φ; il modello misto
  (condizionato ai denominatori del fit a effetti fissi); il test 3 descrittivo.
- **C2:** i riscontri (11)/(14) e (12)/(14), con pesi d'area per regione dentro la cella.

**Per il riconteggio indipendente di Codex** si scrivono tre file:
- `ROWS_R1_sqrt_masked.csv`, una riga per regione:
  - chiavi (HARPNUM, T_REC, family_id) e posizione x;
  - gli ingredienti di eᵢ (Φ, d, λ, tilt, H), area, α di Joy, sin|λ| ed età;
  - la cella C2 di appartenenza (−1 se assente) e la risposta eᵢ;
  - composizione, peso, blocco e tutti i predittori del runner (T0–T6, tassi a 3, 5, 7, 11 e 15 CR, memorie M1–M8).
- `ROWS_C2_sqrt_masked.csv`, solo chiavi di cella (CR, emisfero) e predittori. Il verificatore ricostruisce risposta e
  composizione dalle regioni.
- `CELLS_DETAIL_C2_sqrt_masked.csv`, con numero di HARP, flusso, ingredienti della composizione e la (13).

Il verificatore è `scripts/eq8_hmi_r1_recount_codex.py`, scritto da Codex e copiato senza modifiche. È nella ricevuta B e
controlla la propria impronta prima di leggere le esportazioni. Nel selftest sintetico ricalcola dalle esportazioni gli
SSE e τ del modulo.

## 6. Gate prima della lettura delle risposte

Il fit legge le risposte solo dopo questi controlli:
- le impronte della ricevuta A sono invariate;
- la ricevuta B esiste, porta un'approvazione scritta (stringa non vuota) e l'impronta della ricevuta A;
- la ricevuta B elenca e verifica:
  - il testo della tappa B (`docs/EQ8_R1_C2_STAGE_B.md`);
  - questo emendamento;
  - il modulo e il verificatore indipendente di Codex;
  - i 197 file dell'inventario SHARP, che devono essere tutti e soli quelli presenti;
  - riepiloghi, repliche e META di potenza della variante A (T = √T_syn) per R1 e C2. La potenza della variante B non è
    un prerequisito: B non emette verdetti e il fit non usa la sua potenza (decisione di Gianluca e Codex, 14/12). Si
    completa a parte e si riporta come descrittiva;
- ogni META coincide con quello atteso: impronte del runner, del protocollo e della ricevuta A, e scala;
- l'insieme dei semi delle repliche coincide esattamente con quello atteso, senza duplicati;
- ogni riepilogo coincide con quello ricalcolato dalle repliche con il runner congelato;
- il testo B cita lo SHA-256 dei due riepiloghi della variante A (R1 e C2).

Ordine del congelamento:
1. i due riepiloghi completi della variante A (R1 e C2);
2. il testo B compilato;
3. la revisione reciproca;
4. il via di Gianluca;
5. la ricevuta B;
6. solo dopo, la lettura delle risposte.
