# Come Wang, Jiang & Luo prevedono il campo polare, e che cosa ne segue per il nostro protocollo (Claude, 9/12)

Fonte: arXiv 2512.17359v1 (19 dicembre 2025), `literature/pdf/2512.17359v1.pdf`, letto pagina per pagina sulle immagini
delle pagine (testo, equazioni, figure 1–5, tabella 1). Pagine citate fra parentesi. La v2 (28 marzo 2026) ha numeri
identici alla v1.

## 1. Modello (§2, p. 2–3)

- Equazione SFT standard (eq. 1) con rotazione differenziale di Snodgrass 1983, flusso meridiano u(θ), diffusività η e
  sorgente S; codice spettrale degli stessi autori.
- **Flusso 1** (eq. 2): u = u₀ erf⁸(2,25 sin θ) erf(3 cos θ), u₀ = 13 m/s; il testo dice picco a 29° e gradiente equatoriale
  circa 0,9 m s⁻¹ grado⁻¹. **Incoerenza (lettore del 9/12, v1 e v2):** la formula stampata dà picco a 31° e gradiente 0,76;
  testo e fig. 1 corrispondono a erf(3,5 cos θ). **È stato ottenuto ottimizzando il campo polare simulato contro le medie
  HMI fra 60° e 75°**; il periodo di taratura non è dichiarato (2020–2025 è una nostra deduzione dalla fig. 2), e gli autori
  ammettono che include l'hindcast 2023–2024. **Flusso 2** (eq. 3): van Ballegooijen et al. 1998, u₀ = 15 m/s.
- Diffusività scelta per dare lo stesso dipolo assiale globale con i due flussi: **η = 450 km²/s con il flusso 1**, 300 km²/s
  con il flusso 2. Il nostro riferimento è η = 466,8 km²/s e D_u = 0,025 km/s: sono i valori di Whitbread et al. 2018 (cicli
  21–23), riportati in Yeates 2020 §3.1, che **non li adotta** (con il ciclo 24 danno un campo polare troppo forte) e usa
  η = 350, D_u = 0,041, p = 2,33. Nessuno dei due è regolato sul campo polare HMI.
- Sorgente S dal database ARISE, usata **solo nella validazione**; **nelle previsioni S = 0** (p. 3).

## 2. Validazione (§3.1, p. 3–4)

- Simulazione con sorgenti dal CR 2225 al CR 2303 (dicembre 2019 → ottobre 2025), confrontata con le sinottiche HMI
  **riempite ai poli** (diagramma a farfalla, dipolo assiale, campo polare 60–75°; fig. 2). Il flusso 2 sbaglia il campo
  polare dal 2023; il flusso 1 lo riproduce.
- **Un solo hindcast**: dalla sinottica del CR 2266 (inizio 2023), con S = 0, campo polare 2023–2024 a 60–75° e 60–90°
  (fig. 3). Le osservazioni sono mostrate come media mobile su 9 CR (linee spesse) e valori singoli (linee sottili).
- **Gli autori dichiarano due limiti** (p. 4): (a) i parametri di trasporto sono ottimizzati su un periodo che **include**
  l'intervallo dell'hindcast, quindi nel test «remain appropriate», mentre in una previsione vera possono non esserlo;
  (b) le regioni emerse sul lato nascosto mancano dalla mappa iniziale, e lo scarto a 60–75° cresce col tempo.
- Definizione del campo polare (eq. 4): media pesata per l'area nella fascia, equivalente alla media aritmetica in seno della
  latitudine, come facciamo in B2.

## 3. Incertezza (p. 3–4)

σ = √(σ_HMI² + σ_smt²). σ_HMI ≈ 0,059 G, dal campo netto medio delle sinottiche HMI nelle tre rotazioni più vicine al
bersaglio (come Cameron et al. 2016). σ_smt = fluttuazioni del campo polare osservato attorno alla sua media nel tempo,
N e S insieme: circa 0,175 G a 60–75° e 0,136 G a 60–90°; è il termine dominante. Totale circa **0,185 G** (60–75°) e
0,148 G (60–90°). Il modello riproduce solo la media nel tempo del campo polare.

## 4. Previsione (§3.2, p. 4–6)

Dal CR 2303 (ottobre 2025) al CR 2317 (ottobre 2026), flusso 1, S = 0 (fig. 4). Nord a 60–75°: calo fino a circa marzo 2026
(onda positiva N1 da regioni, alcune con polarità anomala, emerse fra giugno 2024 e marzo 2025), −0,72 ± 0,21 G; Sud:
rafforzamento graduale, +1,96 ± 0,21 G (tabella 1). Confronto fra cicli con WSO (fattore di proiezione 0,2482, calibrazione
× 1,37 alle medie HMI 60–75°; fig. 5).

## 5. Non detto o non chiaro

- **Mappa iniziale:** il testo dice «HMI synoptic magnetogram» del CR 2303 (e 2266, 2225) senza dire se riempita ai poli;
  le osservazioni di confronto sono le «pole-filled». Se l'hindcast dal CR 2266 usa una polfil archiviata dopo, i poli
  contengono dati futuri (le polfil sono rigenerate per circa un anno, §6 di RISULTATI). Effetto probabilmente piccolo a
  60–75°, ma non quantificato.
- Nessuna misura dell'errore su più origini: un hindcast e una previsione.

## 6. Conseguenze per il nostro protocollo a più origini (proposta)

1. **Principale: nessuna sorgente dopo l'origine (S = 0)**, come Wang et al.: previsione vera, confrontabile alla pari, con
   orizzonti di 13 rotazioni (circa un anno, il loro) e di 7.
2. **Secondario, diagnostico: sorgenti osservate fra origine e bersaglio**, per separare l'errore del trasporto da quello
   dell'emersione non prevista (e dal lato nascosto mancante).
3. **Mappa iniziale solo con dati passati:** Mr non riempita più riempimento polare con la regola di B1; è la differenza
   più netta rispetto a un hindcast che parte da una polfil archiviata.
4. **Parametri fissati e non regolati sul campo polare** (η 466,8 e griglia 2 × 2). **Trasporto di confronto: il flusso 1 di
   Wang** (eq. 2, η 450), implementabile dalle formule. È stato tarato sul campo polare 2020–2025, quindi sul ciclo 25 è in
   campione; **sul ciclo 24 è fuori dal suo periodo di taratura**: lì il confronto fra i nostri parametri fissi e il loro
   flusso tarato è equo. Va dichiarato prima, con la riserva che il periodo di taratura non è dichiarato dagli autori.
   Per la formula: si implementa l'eq. 2 stampata (coefficiente 3) e il coefficiente 3,5 come sensibilità, oppure si chiede
   agli autori.
5. **Bersaglio:** media della fascia 60–75° (e 60–90° come sensibilità, come loro) sulla Mr non riempita del CR di arrivo.
   Poiché il campo polare osservato fluttua di circa 0,175 G attorno alla sua media nel tempo, si fissano prima due
   bersagli: il valore del singolo CR (principale) e la media mobile centrata su 9 CR (sensibilità, come la loro fig. 3);
   la persistenza si calcola allo stesso modo.
6. **Scala dell'errore:** la loro σ ≈ 0,185 G è il riferimento esterno per leggere il nostro errore; non è una soglia.
7. **Che cosa aggiungiamo:** molte origini su due cicli invece di un hindcast, confronto appaiato con persistenza e sola
   rotazione, mappa iniziale senza dati futuri, un ciclo (il 24) fuori dalla taratura del loro flusso.
