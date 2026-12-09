# Prova di griglia: lettura (Claude, 9 dicembre 2026; descrittiva, un solo caso sintetico)

Numeri in `RISULTATI.csv`; esecuzione in `RUN.log` (circa 9 minuti in tutto).

| Caso (1,5 giorni) | 0,06° (produzione) | 0,03° | 0,02° |
|---|---|---|---|
| Rotazione esatta delle medie di cella, perdita di F₊ su C | 0,03 % | 0,03 % | 0,02 % |
| Sola rotazione del solutore, perdita di F₊ su C | **4,1 %** | 0,48 % | 0,16 % |
| Trasporto di riferimento, perdita F₊ / \|F₋\| su C | **79,7 % / 76,2 %** | 79,7 % / 76,2 % | 79,7 % / 76,2 % |
| Trasporto di riferimento, variazione del netto su C | −1,75 % | −1,75 % | −1,75 % |

- **Senza diffusione** il percorso numerico alla griglia di produzione toglie il 4,1 % del flusso di ciascuna polarità in 1,5
  giorni e converge verso la rotazione esatta raffinando la griglia (0,5 % e 0,2 %). È la stessa scala del 5 % tolto dalla
  sola rotazione nelle 48 coppie reali.
- **Con il trasporto di riferimento** la perdita è la stessa sulle tre griglie (differenze di centesimi di punto): è quella
  dell'equazione del modello, cioè la diffusione esplicita η = 466,8 km²/s, non la discretizzazione. Su questo bipolo
  (σ 0,18°) la lunghezza di diffusione in 1,5 giorni, √(η t) ≈ 7.800 km ≈ 0,64°, supera la scala della struttura e fa
  cancellare le due polarità.
- Il netto su C cambia dell'1,75 % (sul riquadro intero resta zero): un poco di flusso esce da C con il flusso meridiano e
  la diffusione.

**Lettura prudente:** in questo caso sintetico la discretizzazione conta solo per qualche punto percentuale e solo senza
diffusione; la grande perdita viene dalla diffusione esplicita del modello. È coerente con quanto visto sulle 48 coppie
(perdita già completa a 1,5 giorni, poco sensibile al gap): una diffusività tarata sul trasporto a grande scala cancella
rapidamente la struttura mista a piccola scala delle regioni attive. Un bipolo più grande perderebbe meno. Per attribuire
una quota del 44 %/42 % osservato servirebbe la convergenza su mappe reali.
