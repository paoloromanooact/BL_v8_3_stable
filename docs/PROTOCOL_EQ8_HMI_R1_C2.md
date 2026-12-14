# Equazione (8) — regioni (R1) e celle rifatte (C2): più modelli, margini e τ

**Rev. 3 congelata (tappa A) il 14 dicembre 2026 con il via di Gianluca** («via», chat del 14/12) e il via tecnico di
Codex dopo la revisione reciproca (`reviews/REVISIONE_MUTUA_EQ8_20261214/`, `reviews/NOTE_CODEX/RISPOSTA_CODEX_EQ8_REV3_PER_CLAUDE_20261214.md`).
Congelati protocollo, generatore e codice (ricevuta `results/EQ8_HMI/R1/FREEZE_STAGE_A.json`). Finestra primaria w = 7 CR;
prima la variante A (T = √T_syn), poi la variante B (T_syn diretto, descrittiva). La tappa B (margini dichiarabili) segue
lo studio di potenza e precede l'unico fit osservato. La rev. 3 rende il protocollo fedele alla
[nota di aprile](sharp_bl_diagnostics.pdf), su richiesta dell'utente del 14/12: scala di T come nella nota, test 1 della
nota (eq. 18–19), previsione 1 (χ contro T), test 2 e 4 descrittivi, griglia di τ estesa. Confronto riga per riga in
[EQ8_NOTA_APRILE_CONFRONTO_20261214](../reviews/EQ8_NOTA_APRILE_CONFRONTO_20261214.md). **SSN non è usato in nessun
modo**, nemmeno come verifica (decisione dell'utente).

**Rev. 2 del 13 dicembre 2026.** La rev. 1 è stata rivista da Claude e da un revisore
indipendente in sola lettura, al posto di Codex che non è disponibile. I 25 rilievi e le risposte sono nella
[revisione](../reviews/EQ8_R1_C2_REVISIONE_20261213.md). Nessuna risposta (tilt, segno Hale, efficienza) è stata
letta: i conteggi e i controlli citati usano solo chiavi e predittori.

Il protocollo **non è cieco**. Sono noti:
- il primo test sulle celle ([C1](PROTOCOL_EQ8_HMI.md)), con esito indeciso;
- il [confronto fisico](EQ8_HMI_PHYSICAL_LAG_RESULTS.md), con a = b = 0;
- lo [studio di potenza](EQ8_HMI_POWER_RESULTS.md), sotto l'80% anche al 30% di soppressione;
- le statistiche descrittive per HARP del [confronto delle sorgenti](EQ8_HMI_SOURCES_RESULTS.md).

[Nota di aprile](sharp_bl_diagnostics.pdf).

Decisioni dell'utente del 13 dicembre:
- T e dT/dt solo da HMI, senza numero di macchie;
- livello delle singole regioni;
- margini a più percentuali e più modelli;
- τ va identificato, non basta un contrasto;
- il test a celle si rifà con un nuovo protocollo;
- MDI per ora escluso;
- la premessa SINDy della nota non entra nei testi di questo filone.

## Domanda e stimando

A parità di ampiezza HMI T, il contributo al dipolo per unità di flusso di una regione è minore quando T cambia
rapidamente? Sono la previsione 3 e il test 1 della nota, a livello di regione.

- **Stimando primario: effetto diretto.** È l'effetto a parità di latitudine, flusso ed età della regione.
- **Effetto totale.** Si riporta come variante senza i termini di latitudine. Se il quenching agisce anche sulla
  latitudine di emersione (Jiang 2020; Talafha et al. 2022), condizionare su |λ| ne toglie una parte.

Se l'effetto c'è, si stima τ. Se non c'è, si dice quale soppressione resta esclusa.

Il test 3 (residui di Joy) entra come analisi secondaria con una regola propria, più sotto. Dalla rev. 3 entrano anche il
test 1 della nota nella sua forma (eq. 18–19), la previsione 1 e i test 2 e 4 come analisi descrittive. Restano fuori da
questo protocollo il test 5 (resa polare) e, nella formulazione originaria, la previsione 1
(«più forte con χ che con T»).

## Parte comune

### Predittori HMI e scale

- **Scala di T (rev. 3, fedele alla nota).** La nota (eq. 5 e 15) usa T = ±√SSN, proporzionale al campo toroidale B_φ;
  SSN misura il flusso che emerge, cioè ∝ B_φ². Il corrispondente HMI di quella misura è il proxy sinottico T_syn
  (sotto). Quindi **T = √T_syn** (radice della parte non negativa, in √G) è la grandezza principale, e le forme (1) e (2)
  si applicano a questa T come nella nota. **T_syn diretto** (∝ B_φ²) è una **sensibilità dichiarata, solo descrittiva**:
  stesso codice (`--scale direct`), nessun verdetto. La trasformazione si applica quando si costruiscono livello, tassi e
  medie di memoria; nello studio di potenza l'errore η si aggiunge sulla scala fisica (G) e poi si propaga nella radice.

- **T_syn mascherato (primario).** Proxy sinottico |Br| ≥ 50 G, 0–40° per emisfero, con le impronte delle 2485 regioni
  del campione mascherate ([MASK](EQ8_HMI_MASK_RESULTS.md)). Il **proxy integrale**, quello usato da C1, è la
  sensitività. Il mascherato perde il tasso alle CR 2283–2288 Sud, cioè l'episodio che domina la leva in C1.
- **T_sharp (sensitività).** Somma giornaliera di USFLUX SHARP delle HARP dell'emisfero alle 12:00 TAI, con
  |LON_FWT| ≤ 60° e |LAT_FWT| ≤ 40°, mediata per CR.
  - A livello di regione si esclude la famiglia (`family_id`) della regione; a livello di cella tutte le regioni
    della cella.
  - Condivide il catalogo con la risposta.
  - Regola per i giorni dall'inventario dei T_REC: si usa il record più vicino alle 12:00 entro ±6 ore. Un giorno
    senza alcun record SHARP è mancante; un emisfero senza HARP in un giorno con record vale 0.
- **Scale fisse, senza centratura:** con T = √T_syn, T/√10 √G e tasso/(0,01 √G/giorno); con T_syn diretto (sensibilità)
  T/10 G e tasso/(0,05 G/giorno), come nel confronto fisico. Così D ha il
  minimo a T = 0 e a tasso zero, e τ è in giorni. Lo zero di T è quello misurato: il proxy integrale ha un
  pavimento di circa 0,09 volte la mediana. La sensitività usa T − T_min.
- **Tasso.** È la derivata Savitzky–Golay quadratica su w CR, con finestre complete. Il valore primario è
  **w = 7 CR**, fissato prima del fit (la scelta di C1, 191 giorni). Le sensitività sono w = 3, 5, 11 e 15.
  Le finestre sotto la rotazione sono escluse.
- **Istante.** A livello di regione si interpolano linearmente T e tasso al T_REC del record primario fra i
  centri di due CR adiacenti valide. A livello di cella si usano i valori della CR.
- **Età della regione.** Giorni dal primo record della HARP nei metadati SHARP al T_REC primario. È una
  covariata, perché d e α dipendono dallo stadio evolutivo.

### Campione comune

Tutti i confronti di SSE, i profili di τ e i margini usano **un solo campione**, cioè le regioni con:
- T e tasso validi per tutti i w ∈ {3, 5, 7, 11, 15};
- T(t − ℓ) per ℓ = 0…6;
- età disponibile.

I campioni dei singoli w restano sensitività. Per confronto, con i valori per CR (senza interpolazione) il
mascherato a w = 7 ha 2243 regioni, 353 celle (292 con almeno tre HARP) e 197 CR.

Il campione comune, contato con l'interpolazione ai T_REC, ha:
- con il mascherato, **1938 regioni, 303 celle (255 con almeno tre HARP), 179 CR (2106–2309)**;
- con l'integrale, 2304 regioni, 343 celle (295 con almeno tre HARP) e le stesse CR.

I [controlli preliminari](#controlli-preliminari-13-dicembre-solo-predittori) riportano gli altri numeri.

M5 entra nello stesso campione. La regola del nucleo (≥ 2/3 del peso su CR valide) non toglie regioni, perché il
campione comune parte da CR 2106, dieci rotazioni dopo l'inizio di HMI.

### Risposte

- **Primaria, per regione:** e_i = d_i cos λ_i sin γ_i H_i, in Mm.
  - γ_i = sign(λ_i)·asin(sin α_i) è il tilt nella convenzione di Joy di P2, con α_i il tilt geometrico P2.
  - Equivale a sign(λ_i)·s_bl,i/Φ_i di C1. Le regioni anti-Hale restano con il loro segno.
- **Riscontri:**
  - e_i senza pesi;
  - cos λ_i sin γ_i H_i, analogo per regione della (12);
  - per il test 3, il residuo di Joy Δα_i (21).
- **Celle (C2):** l'efficienza (13) di C1, ricostruita dalle regioni con lo stesso codice. La (14) e la
  (12)/(14) sono riscontri.

### Pesi

- **R1:** peso Φ_i, quindi lo stimando è per unità di flusso.
  - Sui soli predittori la numerosità efficace di Kish è circa 776 su 2428. Il 10% delle regioni più grandi
    porta il 43% del peso.
  - Le varianti senza pesi e con peso Φ_i^½ sono riscontri prespecificati.
  - Prima del congelamento si misura la quota di leva per blocco con i pesi.
- **C2:** uguale peso per cella, come in C1.

### Composizione

Per ciclo × emisfero entrano:
- un livello E_{c,h};
- una pendenza di Joy J_c in (|λ_i| − 15°);
- log Φ_i e l'età.

A livello di cella entrano la |λ| media pesata per flusso, il log del flusso medio e l'età media (come nel runner;
allineato nella rev. 3 su rilievo di Codex). È l'effetto diretto;
l'effetto totale toglie i termini in |λ|.

Prima del congelamento, solo sui predittori, si riportano per ogni w:
- corr(T², Ṫ²) entro ciclo × emisfero (0,37–0,47 a w = 3–11 con l'integrale), cioè la collinearità che porta a al bordo;
- il condizionamento di (a, b);
- le correlazioni parziali del tasso, del tasso² e del suo segno con |λ|, log Φ ed età.

### Modelli

La risposta attesa è g_i / D(t_i). g_i contiene la composizione, D ≥ 1 è il denominatore di quenching e i
parametri lineari di g sono profilati.

| Modello | D | Parametri di tempo |
|---|---|---|
| M0 piatto | 1 | — |
| M1 forma (1) | 1 + a T² | — |
| M2 forma (2) | 1 + a (T² + τ² Ṫ²) | τ in giorni, w = 7 |
| M2′ solo tasso | 1 + a T² + b Ṫ² | — (riscontro, non identifica τ) |
| M3 ritardo | 1 + a T(t − ℓ)² | ℓ = 0…6 CR |
| M4 crescita/declino | 1 + a T² + b₊ Ṫ₊² + b₋ Ṫ₋² | — |
| M5 memoria | 1 + a T̃_κ², con T̃_κ media causale esponenziale | κ = 1, 2, 3, 5, 8 CR |

Note ai modelli:
- Ṫ₊ e Ṫ₋ sono le parti positive (crescita) e negative (declino) del tasso.
- In M5 il nucleo usa il T grezzo per CR, è causale, è troncato a 3κ e viene rinormalizzato sulle CR valide.
  Se manca più di un terzo del peso, la regione esce dal campione.
- Vincoli: a, b, b₊, b₋ ≥ 0 e τ ≥ 0, con i bordi numerici del confronto fisico.
- M2 coincide con M2′ con b = aτ². Se a è al bordo zero, τ non è definito: è la situazione osservata il 12 dicembre.
- **Segno dell'effetto.** I vincoli impongono δ ≥ 0, quindi il segno si riporta con un contrasto non vincolato:
  il coefficiente lineare di Ṫ² aggiunto a g, come in C1.

### Stima di τ

τ è il coefficiente della nota: χ = τṪ, cioè τ = √(b/a) in giorni con le scale fisse.

- **Stima.** Si profila τ su una griglia (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000 giorni; estesa nella
  rev. 3 perché con T = √T_syn i tassi relativi si dimezzano e i τ veri dello studio di potenza diventano 491, 715, 1077 e
  1419 giorni per δ = 5, 10, 20 e 30%). A ogni τ si
  stima a ≥ 0 con g.
- **Intervallo.** È l'insieme dei τ la cui ΔSSE/SSE profilata dal minimo resta sotto la soglia calibrata al 95%.
  Le repliche simulate rieseguono l'intera procedura.
- **Identificazione.** τ è **identificato** se l'intervallo è chiuso da entrambi i lati dentro (0, 3000) giorni.
  Copertura e insieme riportato usano lo stesso profilo e lo stesso minimo (quello della griglia), anche quando il τ vero
  cade fra due nodi (Codex 14/12).
  - Se a non è distinguibile da zero, l'intervallo resta aperto in alto e si riporta come tale.
  - Se l'intervallo contiene 0, il termine dinamico non è richiesto.
- **Sensitività alla finestra** (nota § 9, punto 7). Si ripete il profilo con w = 3, 5, 11, 15. La finestra non è
  una stima di τ: i tassi a w = 3, 7 e 11 correlano con quello a w = 21 solo 0,28, 0,53 e 0,72.
- **Memoria.** κ di M5 è una scala di memoria distinta, riportata con il suo profilo. Non si identifica con τ.

### Effetto e margini

- **Definizione.** δ = 1 − D(T_med, Ṫ_Q1)/D(T_med, Ṫ_Q3) in M2 a w = 7. È la riduzione relativa
  dell'efficienza attesa passando dal 1° al 3° quartile di |Ṫ| a T mediano. Quartili e mediana vengono dalla
  serie CR × emisfero del campione comune, gli stessi per R1 e C2. Con la forma moltiplicativa la composizione
  non entra in δ.
- **Esclusione di un margine.** Per ogni margine m = 5%, 10%, 20%, 30% si inverte il test:
  - la statistica è la ΔSSE/SSE fra il fit vincolato a δ = m e il fit libero;
  - la soglia è il 95° quantile sotto verità con δ = m, cioè unilaterale al 5%;
  - «soppressione ≥ m esclusa» se la statistica osservata supera la soglia e la stima libera è sotto m.
- **Margine dichiarabile.** m lo è se, nel generatore centrale e nelle sue varianti:
  - P(esclusione falsa | δ = m) ≤ 5%, sul limite superiore Wilson;
  - P(esclusione | δ = 0) ≥ 80%.

  I margini non dichiarabili si riportano «insensibile a m».
- **Esclusione su tutte le finestre (descrittiva).** Solo w = 7 è calibrata dallo studio di potenza. Per le altre finestre
  la statistica di esclusione si riporta con la soglia di w = 7 come riscontro descrittivo, senza dichiarare margini;
  «per tutte le finestre» indica solo che il riscontro va nella stessa direzione per ciascun w (Codex 14/12).
- **Rilevazione.** C'è **dinamica rilevata** se M2 o M4 battono M1, M3 e M5 fuori blocco oltre la soglia
  calibrata, anche omettendo a turno ogni blocco (criterio del 12 dicembre).
- **Forma (2) sostenuta.** Richiede la dinamica rilevata (sopra) e inoltre (rev. 3: anche la rilevazione; e la forma (2)
  si dichiara solo se nello scenario M4 con la sola crescita al 20% il limite superiore Wilson di P(forma 2) è ≤ 10%;
  altrimenti un esito positivo si riporta come «dinamica rilevata, forma non distinta»):
  - M2 batte M4;
  - il limite inferiore di δ è positivo;
  - τ è identificato.
- **Portata.** Un esito «esclusa» vale per i modelli provati, questo disegno e questi proxy, non per un effetto
  nullo in generale.

### Verifica fuori blocco e inferenza

- **Blocchi.**
  - 12 CR con origine fissa a CR 2100, uguale per tutti i w e i modelli.
  - Entrambi gli emisferi tenuti fuori insieme, con fascia di esclusione di max(3, (w − 1)/2) CR.
  - ℓ, κ e τ si scelgono sul solo training.
  - Si riportano la SSE fuori blocco per modello, i guadagni su M1, il guadagno con ciascun blocco omesso e il
    blocco CR 2280–2291 a parte. Un vantaggio che vive solo lì è «confinato a un episodio».
- **Statistiche adimensionali.**
  - Guadagni come frazioni di SSE.
  - Errori HAC Bartlett sulle somme per CR dei contributi allo score, con lag max(12, w − 1).
  - Nord e Sud nello stesso contributo temporale.
- **Pareggi.** Una differenza relativa sotto 10⁻⁸ è un pareggio, e vince il modello più semplice o il parametro
  più piccolo. Questa regola vale per il profilo di τ; per ritardo ℓ e memoria κ si prende il minimo numerico, a parità
  il valore più piccolo (scelta dichiarata nella rev. 3 su rilievo di Codex). Nel test del 12 dicembre la soglia era scesa a 10⁻¹² e la tolleranza era stata imposta dopo.
- **BIC nominale, descrittivo.**
  - Formula: n_CR · ln(SSE_w/n_CR) + k · ln n_CR, con n_CR il numero di CR del campione comune e SSE_w la somma
    pesata dei quadrati.
  - k conta i parametri liberi più uno per ogni parametro di griglia scelto (ℓ, κ, τ).
- **Adeguatezza, verificata dopo il fit.** Se la deviazione standard dei residui per cella o la loro AR(1)
  fra CR cadono fuori dall'intervallo dei generatori, l'esito si marca come **non calibrato**. Le due statistiche (per M1
  e M2) si salvano in ogni replica dello studio di potenza, così l'intervallo dei generatori è definito prima del fit.
- **Modello misto.** Il modello con effetto casuale di cella è una sensitività di R1.

### Confronti fedeli alla nota (rev. 3, secondari)

- **Test 1 della nota (eq. 18–19).** Due modelli lineari annidati con la stessa composizione: eq. 18 = composizione + T_s +
  T_s²; eq. 19 = eq. 18 + χ + χ² + T_s χ. **T_s = s·T** (senza sottrarre un minimo; Codex 14/12) e χ ∝ s·Ṫ, con s = +1 per
  le righe del ciclo 24 e −1 per il ciclo 25 (ciclo di Hale della riga; la nota fissa il segno per convenzione, eq. 15).
  Il tasso è la derivata della serie emisferica non firmata, quindi a segno fisso entro il ciclo; nella sovrapposizione
  dei cicli le righe della stessa CR dei due cicli hanno segno opposto. τ moltiplica soltanto i coefficienti lineari, quindi si usano le colonne del tasso. Statistica:
  guadagno fuori blocco di 19 su 18, minimo sulle omissioni di un blocco; soglia al 95% sotto le cinque verità nulle.
- **Previsione 1 della nota** («ε_BL dipende più da χ che da T»). Modello Mχ = 1 + b Ṫ² (solo tasso) contro M1 = 1 + a T²
  (solo ampiezza), stesso guadagno fuori blocco e stessa calibrazione. Esito «χ più di T» solo sopra soglia.
- **Test 2 della nota (fasi), descrittivo.** Quattro fasi per emisfero con criteri HMI fissati ora: salita (Ṫ > 0 e T sotto
  il proprio 75º percentile del ciclo), massimo (T sopra il 75º percentile), discesa (Ṫ < 0 e T sotto il 75º percentile),
  minimo (T sotto il 25º percentile); efficienza media pesata per fase; inoltre media di e per quartile di |Ṫ| a parità
  di quartile di T (eq. 20). Nessun verdetto.
- **Test 4 della nota (asimmetria emisferica), descrittivo.** Coppie Nord–Sud nella stessa CR (celle C2 con entrambi gli
  emisferi): si conta in quante l'emisfero con |Ṫ| maggiore ha efficienza minore (concordanze su coppie); M1 e M2 anche
  separati per emisfero. Nessun verdetto.
- **Lisciatura (nota § 9, punto 5).** La nota chiede di lisciare T «lightly» prima di derivare; w = 7 CR resta il valore
  primario (comparabilità con C1 e i controlli preliminari: nessuna finestra sotto la rotazione) e w = 3 e 5 sono le
  sensibilità più leggere, riportate accanto al risultato principale come descrittive (concordato con Codex il 14/12; sui
  soli predittori della variante A la correlazione del tasso² a 7 CR è 0,855 con la finestra a 5 e 0,475 con quella a 3,
  quindi la finestra incide sul test e le soglie simulate valgono solo per 7 CR).
- **Fuori da questo protocollo:** test 5 della nota (resa del campo polare, eq. 23), da scrivere dopo.

### Test 3 (secondario)

Si confrontano, per Δα_i fuori blocco:
- composizione + T;
- composizione + χ_s, con χ_s il tasso con segno a w = 7;
- composizione + T + χ_s.

La regola: «χ più informativo di T» se il secondo modello batte il primo e il terzo batte il primo, entrambi oltre
la soglia calibrata. Il confronto si ripete nelle due fasi, crescita e declino. Nessun segno è imposto.

## R1 — livello di regione (primario)

- **Campione.** Campione P1/P2 S di C1 (record primario, `valid_bl = 1`, ≥ 20 pixel per polarità, Φ ≥ 10²¹ Mx,
  cicli 24–25, non AMBIGUOUS), senza il minimo di tre HARP per cella. Si riporta quante regioni hanno ciclo
  assegnato per data, latitudine o finestra.
- **Minimo del ciclo.** Al minimo T emisferico mescola i due cicli: la sensitività esclude ±6 CR attorno al
  minimo 24/25.
- **Guadagno atteso.** Le regioni di una stessa cella condividono gran parte di T e del tasso, quindi il guadagno
  su C2 va misurato, non presunto.

## C2 — celle rifatte (replica)

- **Celle.** Celle con almeno tre HARP nel campione comune (con il mascherato, al più 292). Le celle di C1 con
  l'integrale (312) sono la sensitività.
- **Disegno.** Risposta (13) con uguale peso per cella, gli stessi modelli, τ, margini e verifica.
- **Rispetto a C1** cambiano: proxy mascherato primario, composizione nel modello, M3–M5, τ e margini.
- **Lettura.** C2 è non cieco. Un disaccordo con R1 si riporta come «non robusto al livello di aggregazione».

## Studio di potenza

Si congela in due tappe:
- **tappa A:** questo protocollo, il generatore, la griglia, le regole e il codice, prima delle simulazioni;
- **tappa B:** l'elenco dei margini dichiarabili, prima del fit.

Le simulazioni non usano le risposte né i residui osservati, per R1 come per C2.

- **Covariate reali:** istanti, emisferi, latitudini, Φ_i, d_i, età e predittori HMI del campione comune.
- **Errore nelle variabili.**
  - La verità si genera da un T* latente, l'osservato smussato con SG a 11 CR. Il fit usa T_oss = T* + η, con η
    bianco o AR(1).
  - La varianza di η ha due livelli, ricavati dai controlli preliminari:
    - basso: σ_η = 0,5 G per CR con AR(1) 0,25, il residuo fra mascherato e integrale dopo una calibrazione lineare;
    - alto: σ_η = 1,6 G con AR(1) 0,5, metà della deviazione standard della differenza fra i settori SPLIT.

    I settori differiscono anche per la struttura reale delle longitudini attive, quindi il livello alto è un
    limite superiore. Le due stime condividono le regioni: entrambe sono ipotesi, non misure dell'errore.
  - Si riporta l'attenuazione di a, b, τ e δ.
- **Generatore centrale.** Il quenching agisce sul tilt medio.
  - γ_i = 30°·sin|λ_i| / D_vero,i + σ(Φ_i)·ε_i, con ε_i gaussiano. Fonti: 32,1° (Stenflo & Kosovichev 2012),
    30,8° (Jha et al. 2020, HMI) e 28,6° (Nogueira et al. 2026).
  - σ(Φ) = 25,57° − 3,75°·log₁₀(Φ/10²¹ Mx), con minimo 10° (Nogueira et al. 2026, Fig. 8).
  - Frazione anti-Hale costante 8,5% (McClintock 2014, citato nella rassegna di Jiang et al.; intervallo 4–10%).
  - e_i = d_i cos λ_i sin γ_i H_i, più un effetto di cella AR(1) fra CR per emisfero, con φ = 0,5 e deviazione
    standard 0,15 volte la media generata di e_i.

  I valori sono quelli verificati in `docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md` e `…_BL_SOURCE_20261202.md`.
  Nessuno è stimato dal campione.
- **Variazioni, una alla volta:**
  - code t₄;
  - φ = 0;
  - scala dell'effetto di cella 0,3;
  - Joy saturante, √|λ|, con lo stesso tilt a 15°;
  - pendenza di Joy che scende da 34° a 26° nel corso del ciclo. Gli inizi sono CR 2078 per il ciclo 24
    (dicembre 2008, fuori da HMI) e CR 2223 per il ciclo 25, il minimo della serie mascherata.
  - anti-Hale dipendente dal flusso, dal 12% a 10²¹ Mx al 4% a 10²² Mx. È un'ipotesi dichiarata: la
    dipendenza non è verificata su una fonte primaria.
  - errore η alto.
- **Verità nulle** (soppressione dinamica assente):
  - M0, M1;
  - M3 con ℓ = 3;
  - M5 con κ = 3 e 8.

  (Rev. 3, Codex: M4 con la sola crescita non è una verità nulla. È un'alternativa per il test generale dell'eq. (8) e una
  prova di specificità per la forma simmetrica (2); sta fra le verità dinamiche qui sotto.)
- **Verità dinamiche.** M2 con a dalla regola del 12 dicembre (10% di riduzione a T mediano, tasso zero) e
  δ ∈ {5%, 10%, 20%, 30%}. τ ne segue senza essere imposto: con T = √T_syn τ vero = 491, 715, 1077 e 1419 giorni (con
  T_syn diretto 242, 352, 530 e 698), dentro la griglia estesa. Ogni margine è rappresentabile dai fit vincolati
  (a ≤ 100) su un tratto della griglia, verificato il 14/12 su entrambe le scale.
  Si aggiungono due verità al 20%:
  - dinamica senza quenching di ampiezza (a = 0, b > 0);
  - M4 con la sola crescita (b₋ = 0).
- **Misure, scenario per scenario:**
  - falsi positivi e potenza di «dinamica rilevata» e di «forma (2) sostenuta»;
  - frequenza di τ identificato e copertura del suo intervallo;
  - P(esclusione falsa | δ = m) e P(esclusione | δ = 0).
- **Soglie, dalle repliche di calibrazione (quantile 95%, metodo higher):**
  - rilevazione, forma (2), s₀ = (SSE_M1 − SSE_M2)/SSE_M2, test 1 della nota e previsione 1: **il massimo dei quantili al
    95% calcolati separatamente in ciascuna delle cinque verità nulle** (controllo al 5% in ogni scenario nullo; rev. 3,
    Codex), con minimo 10⁻⁸; il quantile della miscela si riporta solo come riferimento; i falsi positivi si riportano
    scenario per scenario;
  - c_m sotto δ = m;
  - c_τ, cioè la ΔSSE/SSE profilata al τ vero, sotto le quattro verità dinamiche. Convenzione: il profilo al τ vero si
    calcola con la stessa formula anche quando τ vero cade fra due nodi; copertura e frequenza di identificazione si
    riportano per ogni scenario. Se l'insieme dei τ sotto soglia è disgiunto se ne riportano tutti i tratti, e τ è
    identificato solo se ogni tratto è chiuso dentro (0, 3000) giorni.
  - Le soglie valgono per w = 7, la sola finestra simulata; le altre finestre restano descrittive.

  δ_inf > 0 equivale a s₀ > c_s₀.
- **Repliche.**
  - 199 di calibrazione per verità nulla e per δ = m, e 200 di verifica per scenario, con intervalli Wilson.
  - Rev. 3 (Codex): generatore centrale con tutte le verità, **e ogni variante con M1 e con M2 a tutti e quattro i margini**,
    così la regola dei margini si verifica anche nelle varianti.
  - **Margine dichiarabile:** limite superiore Wilson bilaterale al 95% della falsa esclusione ≤ 5% (con 200 repliche al
    massimo 3 false esclusioni, limite 4,32%; con 4 è già 5,03%) **e** esclusione a δ = 0 in almeno l'80% delle repliche, nel
    generatore centrale e in ogni variante.
  - Le repliche di calibrazione per δ = m non usano la verifica fuori blocco, che lì non serve.
  - In tutto 10 991 repliche per livello. Tempi misurati il 14/12 con il runner rev. 3: 5,2 s per replica in R1 e 2,4 s in
    C2, quindi circa 80 e 37 minuti con 12 processi; prima la variante A (T = √T_syn), poi la B (T_syn diretto).
  - **Ripresa e completezza (rev. 3, Codex):** ogni uscita è legata a runner, protocollo, ricevuta della tappa A e scala
    (`META_<livello>_<scala>.json`); la ricevuta A (`results/EQ8_HMI/R1/FREEZE_STAGE_A.json`, scritta con
    `eq8_hmi_r1.py freeze-a --approval … --freeze-commit …` dopo il commit di congelamento) contiene le SHA-256 di runner,
    protocollo, nota, dati d'ingresso e di ogni modulo del repository caricato, e si **verifica** alla partenza, alla
    ripresa e nel riepilogo; il riepilogo rifiuta se l'insieme dei semi non coincide esattamente con quello previsto
    (mancanti, inattesi o duplicati).
  - Runner: `scripts/eq8_hmi_r1.py` (`selftest`, `timing`, `power`, `summary`). La modalità `observed` rifiuta di
    partire senza la ricevuta della tappa B.
- **Uso.** Si dichiara scenario per scenario se τ è identificabile (≥ 80% delle repliche). Se non lo è in nessuno
  scenario dinamico, lo si scrive nella tappa B e il fit riporta solo limiti.

## Controlli preliminari (13 dicembre, solo predittori)

Lo script `scripts/eq8_hmi_r1_prechecks.py` legge solo chiavi, latitudine, flusso, separazione e T_REC; i
risultati sono in `results/EQ8_HMI/R1_PRECHECKS/`. Riproduce esattamente livello e tasso SG a 7 CR delle serie
congelate (differenza massima ≈ 10⁻¹⁵). Per 10 regioni la CR frazionaria del T_REC cade al confine della CR del
catalogo.

Risultati sul campione comune mascherato:
- **Pesi.** Il numero di Kish con peso Φ è 747 su 1938. Il 10% delle regioni più grandi porta il 41% del peso.
- **Leva del tasso² a w = 7**, dopo composizione, T e T², per blocco di 12 CR dall'origine 2100:
  - il blocco dominante è **CR 2112–2123**, la salita del ciclo 24, con il 41% della leva pesata (46% a peso
    uguale) e 4,3 blocchi equivalenti;
  - il blocco 2280–2291, dominante in C1 con l'integrale, porta solo l'1,4%: la maschera ne toglie il tasso al Sud;
  - per w = 3–15 la quota massima va dal 19% al 41%.

  Il criterio con omissione di ciascun blocco tiene conto di questa concentrazione.
- **Collinearità.** La correlazione pesata fra T² e tasso² entro ciclo × emisfero vale 0,22, 0,16, 0,13, −0,01
  e −0,17 per w = 3, 5, 7, 11 e 15. Dopo la composizione il numero di condizionamento di (T², tasso²) resta
  ≤ 1,23. Con l'integrale e a peso uguale il revisore ha misurato 0,37–0,47.
- **Composizione.** La correlazione parziale con |λ| vale 0,13–0,21 per il tasso, il tasso² e il segno del tasso
  a w ≥ 7. Con log Φ e con l'età resta sotto 0,1. La latitudine va quindi tenuta nel modello.
- **Riferimenti per δ.** Sulla serie CR × emisfero del campione comune T mediano è 4,96 G e |Ṫ| a w = 7 vale
  0,0034 G/giorno al 1° quartile e 0,0153 G/giorno al 3°.
- **Minimo 24/25** dalla serie mascherata N + S: CR 2223.
- **Età della regione al T_REC:** quantili 10/50/90% pari a 3,8, 6,9 e 7,9 giorni.
- **Inventario SHARP:** 5996 giorni, 5649 con almeno un record, 5533 con un record alle 12:00 e 116 con record ma
  senza le 12:00.

## Pilota P0 — predittori giornalieri

Eseguito il 13 dicembre sui soli predittori, con `scripts/eq8_hmi_daily_sharp_T.py`. Somma giornaliera di USFLUX
SHARP alle 12:00 TAI, |LON_FWT| ≤ 60°, |LAT_FWT| ≤ 40°: 5995 giorni, 5368 con almeno un record.

| Emisfero | CR (livelli / tassi) | r livelli | r livelli smussati (SG 7) | r tassi (SG 7) | Spearman tassi | autocorr. 13 d | autocorr. 27 d |
|---|---:|---:|---:|---:|---:|---:|---:|
| N | 188 / 164 | 0,956 | 0,961 | 0,940 | 0,906 | −0,29 | +0,23 |
| S | 188 / 164 | 0,966 | 0,972 | 0,962 | 0,956 | −0,26 | +0,30 |

Le autocorrelazioni si riferiscono alle anomalie giornaliere attorno a una media mobile di 81 giorni e sono
compatibili con una modulazione rotazionale. Per questo il disegno non usa finestre sotto la rotazione.

L'accordo alla cadenza della rotazione riguarda due proxy che condividono le regioni: non è una stima
dell'errore di T.

Nello script i giorni senza record valgono NaN e i giorni con un emisfero vuoto valgono 0 (365 al Nord, 691 al
Sud). La regola va fissata con l'inventario dei T_REC prima di usare T_sharp.

## Semi

- **Riserva per R1 e C2:** R1 `37_300_000–37_349_999`, C2 `37_350_000–37_399_999`, verificata libera.
  - Schema: base + 1000·scenario + replica; la calibrazione usa le repliche 0–198, la verifica 200–399.
  - Il generatore usa `numpy.random.default_rng(seme)`.
- **Da registrare in `SEED_REGISTRY.md` prima dello studio di potenza:**
  - C1, 37_130_000–37_172_999;
  - il seme 20261212 dello studio di potenza;
  - la zona 37_250_000 + i di `polar_multi_origin.py`, con cui la rev. 1 collideva.

## Ordine

1. Revisione dell'utente della rev. 2; rev. 3 del 14/12 (fedeltà alla nota). Runner aggiornato: scala `--scale sqrt|direct`,
   test 1 della nota e previsione 1 nelle repliche (soglie calibrate sulle verità nulle), griglia di τ estesa; selftest
   superato con entrambe le scale; prova breve R1/C2 completa; tempi 5,2 s (R1) e 2,4 s (C2) per replica.
2. Controlli preliminari sui soli predittori: fatti il 13 dicembre, e semi registrati.
3. Runner, con selftest sintetico che recupera τ e δ noti: scritto e superato il 13 dicembre, con prove brevi
   R1 e C2 da capo a fondo. Analisi per il fit osservativo ancora da scrivere prima della tappa B: test 3,
   T_sharp, proxy integrale, modello misto, contrasto non vincolato, controllo di adeguatezza.
4. Tappa A del congelamento, poi studio di potenza di notte, fra le 18:00 e le 09:00.
5. Tappa B, poi un solo fit per R1 e uno per C2, con riconteggio indipendente.
