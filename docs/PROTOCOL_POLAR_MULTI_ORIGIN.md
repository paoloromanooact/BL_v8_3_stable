# Previsione del campo polare a più origini nei cicli HMI 24 e 25

Disegno congelato l'11 dicembre 2026 con autorizzazione di Gianluca. Versione preparata il 10 dicembre.
Pilastro dalla sorgente al campo polare. Il ciclo 24 serve allo sviluppo tecnico,
il ciclo 25 alla verifica. L'andamento HMI è pubblico e in parte noto da B1 e B2.
Al congelamento non sono state eseguite le previsioni di questo protocollo.
Fonti e inventario nella cartella `reviews/POLAR_MULTI_ORIGIN_INVENTORY_20261209/`.
La ricevuta del disegno identifica il testo, il calendario e le sinottiche. Prima
della verifica si registra una ricevuta di esecuzione con le impronte del codice
collaudato e degli eventuali ingressi della diagnostica con sorgenti.

## 1. Domanda principale

A 7 e 13 rotazioni Carrington, quanto migliora o peggiora la previsione del
campo radiale medio nella fascia 60–75° di ciascun emisfero, rispetto alla
persistenza, se si fa evolvere la sinottica di origine con trasporto superficiale
e zero sorgenti dopo l'origine? Una seconda corsa misura l'effetto sul risultato
dell'inclusione delle regioni osservate dopo l'origine. Il profilo di Wang è un
confronto secondario a parametri fissi.

## 2. Calendario, dati e tempi

- Origini distanziate di 3 CR. Per il ciclo 24, 2097–2217 a 7 CR (41 origini)
  e 2097–2211 a 13 CR (39). Per il ciclo 25, 2225–2309 a 7 CR (29) e
  2225–2303 a 13 CR (27). I bersagli sono o+h. Il confine 2224/2225 è una
  convenzione per questo esercizio. Il calendario è fissato dal file
  `POLAR_MULTI_ORIGIN_SCHEDULE.csv`.
- Si usano le sinottiche HMI Mr non riempite da JSOC in
  `POLAR_MULTI_ORIGIN_MAPS.csv`. Il manifest congela la selezione delle mappe
  disponibili fra CR 2096 e 2316, compresi tutti i 140 CR di origine o bersaglio
  principale. CR 2204 manca al congelamento e resta fuori da questa versione.
- Si parte a T_STOP(o), quando la mappa è completa. Il campo modellato a
  T_OBS(o+h) si confronta con la mappa di quel CR. La differenza fra i tempi
  effettivi sarà riportata per ogni origine. Le mappe polfil archiviate
  e l'inizializzazione a T_OBS(o) sono escluse.
- Il bersaglio osservato è la media dei pixel finiti pesata per area, con
  pesi dati dal sovrapporsi delle righe CEA con la fascia in seno della
  latitudine. Copertura minima 95% della fascia per emisfero e CR. Per la
  persistenza si usa la stessa misura sulla mappa di origine, con lo stesso
  requisito di copertura e prima di riempire. Se l'origine o il bersaglio
  manca o fallisce il controllo, il confronto appaiato di quel caso manca
  per tutti i modelli. La fascia 60–90° è una sensibilità a copertura
  dichiarata, con la stessa regola.
- Per inizializzare il modello si preservano i pixel validi. Per ciascuna
  riga con pixel mancanti si usa per il riempimento la media zonale della
  riga pienamente osservata più recente nello stesso emisfero, in una mappa
  ammessa il cui T_STOP sia ≤ T_STOP(o). Se nessun donatore è disponibile,
  si usa la media dei pixel finiti della riga corrente. Se anche questi
  mancano, si usa la media della riga finita più vicina verso l'equatore
  nella mappa corrente. Si registra donatore e copertura per riga. Si
  ripete come sensibilità sui soli casi che non richiedono i ripieghi.
  Il profilo zonale è trasferito alla griglia del solutore conservando
  l'integrale in seno della latitudine.

## 3. Modelli prefissati

- **M_SFT:** SFT1D assisimmetrico, η = 466,8 km²/s, D_u = 0,025 km/s,
  p = 2,33, τ infinito, zero sorgenti successive. Si conserva il riferimento
  del progetto per continuità con B1. η e D_u vengono dall'insieme dei cicli
  21–23 di Whitbread et al. 2018 riportato in Yeates 2020 §3.1. Yeates usa
  una coppia diversa per il ciclo 24. Le sensibilità sono la griglia
  η ∈ {350; 466,8}, D_u ∈ {0,025; 0,041}, e τ = 5 e 10 anni con gli altri
  parametri del riferimento. Le sensibilità non scelgono il modello
  principale e non si tarano sui risultati di B1 o di questa prova.
- **Persistenza:** previsione costante uguale al campo misurato all'origine,
  agli stessi orizzonti. La rotazione differenziale lascia invariata la
  media zonale. Non si aggiunge una baseline di tendenza.
- **M_W:** stesso schema numerico, inizializzazione e tempi, η = 450 km²/s,
  τ infinito e flusso 1 di Wang et al. Eq. 2 stampata, con θ colatitudine:
  u = 13 m/s · erf⁸(2,25 sin θ) erf(3 cos θ), verso nord positivo. Come
  sensibilità si sostituisce 3 con 3,5, riportando picco e gradiente
  equatoriale e l'incoerenza con la descrizione dell'articolo. Modulo
  separato e verifica numerica contro la formula. Non è una replica del
  loro solutore spettrale. Il periodo esatto di calibrazione del flusso
  non è dichiarato e include il loro hindcast. Il ciclo 25 va letto
  come sovrapposto alla calibrazione, il ciclo 24 come confronto storico
  antecedente al periodo mostrato per la taratura.
- **M_SRC:** stesso riferimento di M_SFT, con record primari P1 di rango 0
  di entrambi gli emisferi a T_STOP(o) < T_REC ≤ T_OBS(o+h).
  Deposizione zonale della mappa SHARP primaria, con bipolo di ripiego
  per geometria valida se la mappa manca, come in B1. Si registra per
  ogni finestra l'elenco di sorgenti, dei ripieghi e delle esclusioni.
  La differenza rispetto a M_SFT resta diagnostica e combina le sorgenti
  inserite con la risposta del modello. Dati P1 e sorgenti effettivamente
  lette devono avere impronte registrate prima di aprire questa corsa.

## 4. Misure, bootstrap e lettura

- Per ciclo, emisfero e orizzonte si riportano errore previsto meno
  osservato, MAE, bias, RMSE, numerosità e casi mancanti. Per ogni
  confronto si usano le stesse origini per modello e persistenza.
  Guadagno per origine = |errore della persistenza| − |errore del modello|.
  Skill = 1 − MAE_modello / MAE_persistenza, indefinita se quest'ultimo
  è zero. Risultato principale sul singolo CR.
- Incertezza sul guadagno medio: bootstrap a blocchi mobili di cinque
  posizioni consecutive del calendario a passo 3 CR (include fino a quattro ritardi
  fra origini).
  Si estraggono con reinserimento, uniformemente, inizi fra 0 e n−5,
  si concatenano i blocchi e si tronca alle n posizioni originali.
  Si lascia la maschera delle mancanze dentro il campione e si calcola
  la media sui valori presenti. Si usano 2.000 repliche, quantili
  percentili 0,025 e 0,975 con interpolazione lineare. Repliche vuote
  registrate e ripetute, fino a 4.000 tentativi. Con meno di cinque
  confronti appaiati o meno di 2.000 repliche valide, intervallo e
  verdetto sospesi. Indici condivisi fra modelli, emisferi e sensibilità
  a parità di calendario. NumPy PCG64, seme 37_250_000 + i, con i = 0–3
  nell'ordine ciclo 24/h7, ciclo 24/h13, ciclo 25/h7, ciclo 25/h13.
  Origini sovrapposte e pochi blocchi effettivi limitano la precisione.
- Sensibilità al bersaglio smussato: media aritmetica sui nove CR
  centrati sul bersaglio, richiedendo tutti e nove disponibili, validi
  e interni allo stesso ciclo. Si aggregano negli stessi tempi nove
  previsioni da una sola mappa di origine, senza reinizializzazione.
  La persistenza resta la previsione costante dall'origine e quindi
  coincide con la propria media. La sensibilità non sostituisce il
  risultato principale e può avere un campione più piccolo.
- Ciclo 25, quattro confronti principali M_SFT–persistenza. Meglio se
  tutto l'intervallo è positivo, peggio se è negativo, altrimenti non
  distinguibile. Intervalli nominali al 95% riportati tutti, senza
  correzione per molteplicità, senza verdetto globale. Si riportano
  separatamente ciclo 24, M_W e sensibilità. Per M_SRC si riportano le
  differenze di errore sulle stesse origini come diagnostica.
- Il valore 0,185 G di Wang et al. è una scala d'incertezza utile per
  contestualizzare il MAE. Il ±0,21 G riguarda la loro previsione
  pubblicata per marzo 2026. Nessuno dei due è una soglia di successo.

## 5. Ordine operativo e collaudo

Prima di qualsiasi lettura della verifica del ciclo 25, implementare e
collaudare su sintetici e sul ciclo 24. Griglia 800 celle, passo richiesto
di un giorno soggetto al limite del solutore. Sul ciclo 24 controllare
tutte le previsioni principali con 1600 celle e, separatamente, passo
richiesto dimezzato. Per ciascun confronto numerico nella fascia, scarto
≤ max(10⁻⁴ G, 10⁻³ × |valore alla risoluzione fine|), applicando lo
stesso criterio alle varianti prima di pubblicarle. Verificare su
sintetici conservazione del flusso netto quando τ è infinito e S = 0,
orientamento del flusso meridiano nei due emisferi, allineamento di
calendario, un caso senza dati futuri in presenza di calotte mancanti,
pesi di fascia, persistenza e bootstrap riproducibile.

Il ciclo 24 consente correzioni tecniche, senza scegliere parametri,
origini o soglie dal confronto dei punteggi. Se serve un cambiamento
scientifico si scrive un emendamento prima della verifica. Registrare
esiti del collaudo e impronte del runner con le sue dipendenze in una
ricevuta di esecuzione prima di calcolare il ciclo 25, e ripetere il
controllo delle impronte all'avvio. Una sola verifica principale.
I moduli secondari si possono collaudare e congelare in seguito, senza
cambiare il test principale. Pubblicare previsioni appaiate per origine,
copertura e donatori, errori, intervalli, esiti numerici e provenienza.

Il confronto a più origini valuta il trasporto prima di un'eventuale
nuova attribuzione del Nord debole con propagazione delle incertezze
di trasporto e di rappresentazione delle sorgenti.
