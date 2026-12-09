# Previsione del campo polare a più origini (HMI, cicli 24 e 25) — BOZZA, non congelata

Bozza di Claude, 9 dicembre 2026, preparata in anticipo rispetto al programma (protocollo previsto da venerdì 11, dopo B1).
Da rivedere con Codex e da congelare con il via di Gianluca. Pilastro: dalla sorgente al campo polare (filone 3); risponde
alla domanda generale del progetto (quanta parte del campo polare si spiega con la sorgente misurata, e con quale errore)
per la parte predittiva. Basi: `reviews/POLAR_MULTI_ORIGIN_INVENTORY_20261209/INVENTARIO.md` (ingressi) e `WANG_METODO.md`
(metodo di Wang, Jiang & Luo 2026, ApJ; arXiv dicembre 2025, letto pagina per pagina).

**Non cieca:** l'andamento del campo polare HMI 2010–2026 è pubblico e noto a grandi linee; sono noti B2 (CR 2290–2312, Nord
−0,65 G al CR 2308) e la previsione di Wang et al. Nessuna previsione a più origini è stata calcolata.

## 1. Domande

1. **Principale.** Partendo da una mappa iniziale con soli dati passati e **senza sorgenti future**, quanto bene il trasporto
   superficiale con parametri fissati prevede la media del campo radiale nella fascia 60–75° di ciascun emisfero 7 e 13
   rotazioni dopo, rispetto alla persistenza? Con quale errore, confrontato con la σ ≈ 0,185 G di Wang et al.?
2. **Secondaria (diagnostica).** Effetto dell'inclusione delle sorgenti osservate fra origine e bersaglio sulla previsione
   (la differenza fra le due corse dipende anche da come il modello trasporta quelle sorgenti; precisazione di Codex).
3. **Confronto con Wang et al.** Il loro flusso meridiano (tarato sul campo polare HMI in un periodo non dichiarato; 2020–2025 è una nostra deduzione) contro i nostri parametri
   fissi, sul ciclo 24 (fuori dalla loro taratura) e sul ciclo 25 (dentro, dichiarato).

## 2. Dati

- **Mappe iniziali e bersagli:** sinottiche HMI Mr **non riempite** (JSOC), almeno le 140 rotazioni distinte di origine e
  bersaglio del §4 (7 locali, 133 da scaricare) più quelle per il riempimento polare; manifest con SHA-256 prima del
  congelamento. Le Mr_polfil non si usano (riempimento con dati fino a circa un anno dopo).
- **Bersaglio:** media della fascia 60–75° (pesi uguali in seno della latitudine, come B2 e l'eq. 4 di Wang) sulla Mr non
  riempita del CR di arrivo; 60–90° come sensibilità. Regola di copertura fissata prima: bersaglio valido se la fascia è
  osservata almeno al 95 % dei pixel (nelle 12 mappe locali è il 100 %), altrimenti mancante e contato.
- **Sorgenti** (solo domanda 2): catalogo P1, record primari di rango 0, mappa SHARP primaria e bipolo dove la mappa manca,
  come B1.

## 3. Modelli

- **M_SFT (principale):** solutore globale assisimmetrico `SFT1D` con i parametri di riferimento del progetto (η 466,8 km²/s,
  D_u 0,025 km/s, p 2,33), τ = ∞, **nessuna sorgente dopo l'origine**. Nessun parametro regolato sul campo polare.
  **Da decidere prima del congelamento (lettura del 9/12):** η 466,8 km²/s e v₀ 9,2 m/s di picco (D_u 0,025 km/s nella forma di Yeates 2020)
  sono di Whitbread et al. 2018 (cicli 21–23, ottimizzati insieme a τ = 10,1 anni);
  Yeates 2020 li riporta ma con il ciclo 24 dà un campo polare troppo forte e adotta η 350, D_u 0,041 (nella nostra griglia
  2 × 2). Scegliere quale coppia è principale, sapendo che la scelta non può dipendere dai risultati della verifica.
  Sensibilità: la griglia 2 × 2 già fissata (η 350/466,8 × D_u 0,025/0,041); τ = 10 e 5 anni.
- **M_W (confronto):** flusso 1 di Wang et al. (eq. 2: u = 13 m/s · erf⁸(2,25 sin θ) erf(3 cos θ); il testo e la fig. 1 corrispondono invece a erf(3,5 cos θ): stampata
  come principale, 3,5 come sensibilità, oppure chiarimento dagli autori) con η = 450 km²/s, stesso
  solutore e stessa mappa iniziale. Richiede un profilo di flusso generico: si implementa in un modulo nuovo, senza toccare
  `sft_core.py` (che entra nell'impronta di B1).
- **M_SRC (domanda 2):** M_SFT con le sorgenti osservate inserite al loro T_REC fra origine e bersaglio.
- **Riferimento R_P, persistenza:** il bersaglio previsto è il valore della fascia all'origine. **La sola rotazione non è un
  riferimento distinto:** la media zonale della fascia non cambia con la rotazione differenziale, quindi coincide con la
  persistenza (il piano iniziale la prevedeva; qui si toglie e si dichiara).

## 4. Origini, orizzonti e tempi

- Origini ogni 3 CR; orizzonti h = 7 e 13 CR; il bersaglio resta nello stesso ciclo dell'origine.
- **Confine dei cicli fissato per convenzione** al CR 2224/2225 (minimo di dicembre 2019): il progetto non ha un confine
  globale fra CR (`CYCLE_BOUNDARY_FITS.csv` assegna il ciclo per regione).
- Ciclo 24 (sviluppo): origini 2097–2217 (h = 7, 41 origini) e 2097–2211 (h = 13, 39). Ciclo 25 (verifica): 2225–2309
  (h = 7, 29) e 2225–2303 (h = 13, 27).
- Tempi: la mappa del CR o è completa solo al suo T_STOP, che negli header verificati cade 13,60–13,67 giorni dopo il T_OBS;
  partire dal T_OBS farebbe entrare osservazioni successive all'origine dichiarata. **Origine = T_STOP(o)** (precisazione di
  Codex); il bersaglio è la mappa del CR o + h, confrontata con il modello al suo T_OBS. Riempimento polare della mappa iniziale: profilo zonale della Mr non riempita più
  recente, ≤ o, con le righe di quell'emisfero interamente osservate (regola di B1, resa automatica), solo sui pixel mancanti.

## 5. Misure e incertezza

- Per emisfero, orizzonte e modello: errore e = previsto − osservato; MAE, errore medio (bias), RMSE; per M_SFT e M_W la
  differenza appaiata |e_P| − |e_M| per origine e la skill 1 − MAE_M / MAE_P.
- Bersaglio principale: valore del singolo CR. Sensibilità: media mobile centrata su 9 CR del bersaglio (come la fig. 3 di
  Wang), con la persistenza calcolata allo stesso modo.
- Incertezza: bootstrap a blocchi mobili sulle origini, blocco di 13 CR (5 origini consecutive), 2.000 repliche, seme da
  registrare. Sulla verifica restano circa 7 blocchi non sovrapposti: **intervalli larghi, dichiarati prima**.

## 6. Sviluppo e verifica

- **Ciclo 24 (sviluppo):** controllo del codice, della convergenza (N, passo), del riempimento polare e della copertura dei
  bersagli; i risultati del ciclo 24 si riportano, ma non servono a scegliere parametri (nessuno è regolabile).
- **Ciclo 25 (verifica):** una sola corsa dopo il congelamento; si legge con le regole del §7.
- Se lo sviluppo rivela un difetto, si corregge il codice con un emendamento scritto prima della verifica.

## 7. Lettura (fissata prima)

- Per ciascun emisfero e orizzonte (4 casi, ciclo 25): «M_SFT migliore della persistenza» se l'intervallo al 95 % della
  differenza appaiata media esclude lo zero dal lato positivo; «peggiore» se lo esclude dal lato negativo; altrimenti «non
  distinguibile». Quattro intervalli, nessuna correzione per molteplicità: si riportano tutti, letti insieme.
- M_W: stessa lettura, separata per ciclo; sul ciclo 25 è dichiarata in campione per il flusso di Wang.
- M_SRC: solo descrittivo (quota dell'errore principale che scompare con le sorgenti osservate).
- Il MAE si confronta con 0,185 G solo come scala, senza verdetto. Si tengono distinti i due numeri di Wang et al.: 0,185 G è la
  scala d'incertezza (somma in quadratura del termine HMI e delle fluttuazioni attorno al campo smussato); ±0,21 G è
  l'incertezza della previsione pubblicata per marzo 2026 (tabella 1).

## 8. Da decidere con Codex e Gianluca prima del congelamento

1. Il blocco del bootstrap (13 CR) e la regola di copertura del bersaglio (95 %).
2. Se tenere un secondo riferimento semplice (per esempio la persistenza con tendenza lineare sulle ultime 4 rotazioni).
3. Chiuso: origine al T_STOP (sopra). Resta da decidere se riportare una sensibilità con origine al T_OBS, dichiarata come
   non ammissibile per la previsione principale.
4. Se scaricare solo le 140 rotazioni minime o la serie continua (circa 212), utile anche per il riempimento e per la
   sensibilità a 9 CR.
5. L'implementazione del flusso di Wang (modulo nuovo, selftest contro l'eq. 2) e la verifica del loro gradiente equatoriale
   (circa 0,9 m s⁻¹ grado⁻¹).
