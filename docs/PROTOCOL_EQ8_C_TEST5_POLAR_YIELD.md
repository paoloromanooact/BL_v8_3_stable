# Protocollo C: test 5 della nota, resa polare (eq. 23, prima forma), solo HMI, senza SSN

Stato: **congelato** il 15/12/2026 (notte) con il via di Gianluca («via. fai tutto in coda, quando finisce uno avvi l altro»), dopo cinque giri di revisione con Codex (ACCETTO al quinto). Testo identico alla bozza v5 salvo questa riga.
Programma: [PROGRAMMA_EQ8_NOTA_20261215.md](PROGRAMMA_EQ8_NOTA_20261215.md), passo C.

**Non cieco.** Il pilota descrittivo di SOURCES ha già mostrato ρ di rango fra resa a 7 o 13 CR e |Ṫ| fra −0,006 e +0,078
(137–161 celle). Le regole sotto sono scritte dopo quel pilota e lo dichiarano.

## 1. Domanda (nota § 7.5, previsione 5 di § 11)

A pari ampiezza T, la resa polare YP = ΔD_polar(t_k + Δ) / Σ_{i∈Δt_k} Φ_i **diminuisce** quando |Ṫ| è grande?
Si usa solo la prima forma della (23) (normalizzazione in flusso). Il ramo con l'integrale di SSN non si usa (nessun SSN).
Finché τ resta indeterminato (C1, B) la variabile veloce è |Ṫ|, non |χ| = τ|Ṫ|.

## 2. Ingressi (tutti già sul PC, nessun download)

- Regioni: record primari del catalogo di R1 uniti per `HARPNUM` al campione comune
  (`results/EQ8_HMI/R1_PRECHECKS/COMMON_SAMPLE.csv`, colonna `common_integral`), colonne `phi_mx`, `cr`, `hemisphere`,
  `cycle`. Nessuna colonna di risposta di R1 (tilt, sorgente) entra nel test 5.
- T e Ṫ: variante A, SG su 7 CR applicato a √max(T_syn, 0) sulle sole finestre complete, con T_syn integrale (`unmasked` in
  `results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv`), come in C1 e B (funzioni `series`/`sg` di `eq8_hmi_r1_prechecks.py`).
- Campo polare: sinottiche radiali HMI non riempite `hmi.Synoptic_Mr.<CR>.fits` in
  `/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/`.

## 3. Definizioni (fissate qui)

- **Momento polare per emisfero**, come nel pilota SOURCES: D_h = 3 Σ_{fascia, finiti} B_r μ / (N_mappa · f_cop), con
  μ = sin λ con segno, fascia 60–75° (|μ| fra sin 60° e sin 75°), N_mappa = pixel dell'intera mappa, f_cop = frazione di pixel
  finiti della fascia ≥ 95%, altrimenti mancante. È il contributo della fascia al dipolo assiale; il segno è coerente fra N e S.
- **Media mobile**: D̄_h(CR) = media di D_h su 7 CR centrate, se almeno 5 valide; altrimenti mancante. Sensibilità: sette
  mappe valide a entrambi gli estremi.
- **Finestra sorgente** Δt_k: 7 CR centrate su k. ΣΦ_{k,h} = somma di `phi_mx` delle regioni del campione comune con `cr`
  in [k−3, k+3] ed emisfero h. Cella valida se ha almeno 3 HARP, **tutte assegnate allo stesso ciclo** (finestre con regioni di entrambi i
  cicli escluse); quel ciclo fissa s_c per entrambi gli estremi della differenza.
- **Ritardo primario Δ = 13 CR** (≈ 0,97 anni: la differenza attenua la modulazione annuale di B₀ sulle calotte).
  **Δ = 26 CR** (anch'esso quasi annuale) è il **controllo richiesto per il verdetto di riduzione** (§ 5). Δ = 7 CR solo descrittivo (mezzo anno, esposto a B₀): γ e intervallo, nessuna lettura.
- **Resa**: YP_{k,h} = s_c · [D̄_h(k + Δ) − D̄_h(k)] / ΣΦ_{k,h} · 10²² (G per 10²² Mx), con s_c = +1 nel ciclo 24 e −1 nel
  ciclo 25 (il ciclo 24 costruisce un dipolo positivo, il 25 negativo), applicati alla differenza in entrambi gli emisferi,
  come nel pilota.
- **Predittori**: T_k e |Ṫ_k| dalla serie della variante A al centro k della finestra, emisfero h.

## 4. Modelli e statistica primaria

Minimi quadrati pesati con peso di analisi w = ΣΦ / media(ΣΦ) (la resa è un rapporto: le celle con poco flusso sono più
rumorose); si riporta accanto il fit a pesi uguali.
- M0: YP = α_{c,h} + β₁ T + β₂ T² (α per ciclo × emisfero).
- M5: M0 + γ |Ṫ|.
- **Statistica primaria: il segno di γ** (coefficiente di |Ṫ| a pari T, ciclo ed emisfero). γ* = γ · SD(|Ṫ|) / ȲP_w
  (variazione relativa per una deviazione standard di |Ṫ|, ȲP_w = media pesata della resa) e la potenza a γ* = −20% si
  riportano **solo se** l'intervallo di ȲP_w è interamente positivo.
- **Intervalli**: si estraggono con rimpiazzo blocchi mobili di L = 26 CR consecutive dal calendario completo, lacune
  comprese, tenendo insieme N e S, e si tronca alla lunghezza del calendario originale. Il calendario di ciascun campione va
  dal primo all'ultimo k valido, con le lacune interne; l'ultimo blocco si tronca. Dagli stessi 2000 ricampionamenti si
  calcolano gli intervalli percentili al 95% di γ e della media pesata della resa. Semi 37_600_000 + Δ. Sensibilità: L = 13
  e 39. A Δ = 26 si riporta anche l'intervallo, solo descrittivo (nel verdetto conta la stima puntuale). **Dichiarato:** gli stessi 2000 insiemi e le stesse mappe lineari (γ è lineare in YP a insieme fissato) servono per
  l'osservato e per le repliche di § 6: la calibrazione è condizionata al disegno e ai ricampionamenti fissati.
- Descrittivo, accanto: errore fuori blocco M5 contro M0 (blocchi di 26 CR, SSE pesata con w); dal training si escludono
  le celle il cui supporto temporale (finestra sorgente più ritardo) si sovrappone a quello del blocco di verifica, fino a
  Δ + 6 CR; un blocco si salta se restano meno di 20 celle di training.

## 5. Regole di lettura (Δ = 13 primario, Δ = 26 controllo, L = 26)

1. Se la calibrazione (§ 6) dà, sotto la nulla, una frequenza di **qualsiasi verdetto direzionale** con limite superiore di
   Wilson al 95% > 5% → **«non calibrato»**, nessun verdetto.
2. Altrimenti:
   - **«resa minore associata a |Ṫ|»** (previsione 5 sostenuta) se il limite superiore dell'intervallo di γ < 0 a Δ = 13
     **e** la stima puntuale di γ a Δ = 26 è negativa (a Δ = 26 conta la sola stima puntuale);
   - **«resa maggiore associata a |Ṫ|»** (contraria alla previsione) se il limite inferiore > 0 a Δ = 13;
   - altrimenti **«indeciso»**.
3. Accanto a ogni lettura: la potenza a γ* = −20% (alle condizioni di § 4) e l'esito del fit a pesi uguali.
Le sensibilità (L = 13/39, D̄ con sette mappe, T mascherato) si riportano senza cambiare la lettura primaria.

## 6. Calibrazione e potenza (dopo il congelamento, prima della lettura)

- Dopo il congelamento si adatta M0 alla risposta osservata (Δ = 13 e 26) e se ne tengono i residui. **Calibrazione
  condizionata al disegno:** YP_syn = predizione di M0 + residuo osservato della stessa cella × m_i, con residui e lacune
  sulle rispettive celle; m_i = Σ_{a=0}^{25} z_{i−a} / √26, con z_j normali standard indipendenti indicizzate per CR di
  calendario, **lo stesso m_i per entrambi gli emisferi e i due ritardi**. Δ = 13 e 26 si simulano insieme e si applica
  l'intera regola di § 5, compresa la concordanza a Δ = 26.
- **Nulla sempre:** γ = 0, si contano i verdetti direzionali di § 5.2 (regola «non calibrato» di § 5.1).
- **Effetti relativi** γ*_vero ∈ {−10%, −20%, −30%, −50%} **solo se** il limite inferiore dell'intervallo della media pesata
  a Δ = 13 è positivo. Per ogni effetto la pendenza in unità di γ è γ*_vero · ȲP_w / SD(|Ṫ|), con la media pesata e la SD
  campionaria non pesata di |Ṫ| a Δ = 13; la stessa pendenza si inietta a entrambi i ritardi (così l'alternativa di
  riduzione ha lo stesso verso anche nel controllo a Δ = 26). 400 repliche per verità, semi 37_600_000 + 1000·(slot + 1);
  frequenza di **tutti e tre** i verdetti (anche se zero) con Wilson.
- **Dichiarato:** il generatore usa i residui osservati di M0 (risposta osservata), come la calibrazione di C1; γ non entra
  nel generatore. Calcolo di minuti, nessuna corsa notturna necessaria.

## 7. Verifiche esterne e riga § 10.6 (descrittive)

- **WSO** (verifica descrittiva): file locale fissato `data/external/WSO/Polar.html` del repository MWO (SHA-256
  3168d36b…, letto senza scriverci nulla), colonne grezze non filtrate `N` e `−S` in µT convertite in G (× 0,01). Ogni misura
  va alla CR del timestamp centrale con la convenzione del parser MWO (floor(1 + (JD − 2 398 167,329)/27,2753)); `XXX` è
  mancante; media dei valori validi per CR, poi la stessa regola 5 su 7 di HMI per D̄; s_c come per HMI; ΣΦ HMI, Δ = 13.
  Confronto appaiato sull'intersezione delle celle WSO e HMI (almeno 20 celle su un calendario di almeno 26 CR, altrimenti
  non si adatta e si riportano numerosità ed estensione): per entrambi numerosità,
  γ e intervallo dagli stessi ricampionamenti. WSO misura il campo lungo la linea di vista: il confronto descrittivo
  riguarda segno e intervallo di γ, nessuna lettura.
- **§ 10.6** (sorgente cumulata contro calotte polari): nessun nuovo calcolo; la tabella finale (passo D) riporta B1 come
  **evidenza parziale**: ΔB_W = −0,105 G a CR 2308, intervallo bootstrap descrittivo [−1,69; +1,12] G, segno sensibile al
  trasporto. Il confronto cumulativo generale resta aperto.

## 8. Uscite

`results/EQ8_HMI/C_TEST5/`: `POLAR_MOMENT_BY_CR.csv`, `YIELD_CELLS.csv` (Δ = 13 e 26), `POWER_TEST5.json`, `FIT_TEST5.json`
(coefficienti di M0 e M5 a Δ = 13 e 26, γ, intervalli, γ* se ammesso, pesi uguali, sensibilità, Δ = 7 descrittivo, OOB,
WSO), ricevuta di congelamento e di corsa con le impronte SHA-256 di protocollo, codice e ingressi.
Una sola corsa del fit.

## 9. Limiti scritti prima

- La variazione polare include trasporto, contributi di altre rotazioni e la parte del ciclo precedente: il test non
  attribuisce causalmente ΔD alle regioni della finestra.
- Celle sovrapposte: le ~190 celle per emisfero valgono come poche unità indipendenti (≈ 1 per 20 CR); potenza attesa bassa.
- Un esito «indeciso» vale per questo disegno, questo proxy e questi ritardi; non esclude l'effetto.
