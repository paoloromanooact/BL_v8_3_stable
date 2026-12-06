# P1–attività: proposta dopo il pilota a blocchi

Unità della risposta geometrica: D orientato / [3 Φ̄/(4πR²)] = separazione con segno delle medie di sin(latitudine). Presentare la stima anche per mille, evitando di interpretarla come un tilt in gradi senza fissare la separazione. Dipolo per regione in gauss come seconda misura, per il bilancio.

Per la risposta normalizzata, quattro intercette, quattro termini in sin|latitudine| e quattro effetti di attività. Contrasto medio a peso uguale delle differenze interquartili per cella. Modello del rumore con AR(1) fra CR, correlazione fra emisferi, effetto di famiglia e varianza residua in funzione del flusso. Il pilota usa REML, senza un prior sui coefficienti medi, e l'errore GLS condizionato alla covarianza ristimata. Niente BIC da REML fra modelli con regressori diversi: se il contrasto è calibrato e si mantiene un confronto fra modelli, calcolare la likelihood marginale con ML ordinario e fissare/validare la penalità separatamente.

Ordine da congelare dopo il pilota:
1. Nullo con AR(1) molto persistente, aggregazione per famiglia, code e dispersione dipendente dal flusso. Misurare copertura e frequenza dei falsi verdetti contando gli intervalli non validi.
2. Nullo con persistenza moderata e scenario con forma della dispersione diversa dalla legge stimata. È particolarmente importante per il dipolo totale, con regioni molto grandi che possono dominare la media.
3. Effetto noto su scala dichiarata e potenza, con i quattro contrasti salvati dai fit. Confrontare la versione con covarianza ristimata e un bootstrap solo se il pilota giustifica il costo.

Il controllo aritmetico del calcolo REML contro una matrice densa sintetica ha scarto zero sulla quantità ottimizzata (costanti escluse) e coefficienti GLS concordi a 1e-10. Nessuna risposta osservata letta.

## Pilota con parametri ristimati, completato

180 fit su un singolo processo, 126 s complessivi, nessun errore. Risposta sintetica espressa per mille della scala D. Intervallo plug-in nominale 95%.

| Scenario | Coperture / 60 | Rifiuti di zero / 60 | Mediana φ stimato |
|---|---:|---:|---:|
| Nullo, φ=0, rumore normale | 57 | 3 | 0,007 |
| Nullo, φ=0,9, t₄ e varianza dipendente dal flusso | 54 | 6 | 0,902 |
| Effetto +4 per mille, φ=0,9 e t₄ | 58 | 60 | 0,882 |

Il nullo critico dà una copertura puntuale del 90%, con forte incertezza Monte Carlo. Il contrasto ottenuto con covarianza ristimata è eseguibile, ma l'intervallo plug-in resta da verificare. Passo successivo proposto: piccolo confronto di sviluppo plug-in / bootstrap-t con ristima su ogni replica, generando code e dispersione come stress test esterni, e procedura finale congelata con semi nuovi. Confronti di percentuali col pilota preliminare vanno letti con cautela: il nuovo pilota usa semi diversi e una dispersione senza troncamento.
