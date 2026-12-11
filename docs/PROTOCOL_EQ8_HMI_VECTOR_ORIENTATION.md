# Diagnosi del segno del proxy vettoriale HMI nel ciclo 24

11 dicembre 2026. Si conosce già l'esito del [pilota Bφ](EQ8_HMI_VECTOR_RESULTS.md). Questa analisi non cieca cerca di capire perché la media emisferica non mantiene sempre il segno atteso nel ciclo 24, usando le stesse mappe e finestre. Non adatta né legge l'efficienza. Le varianti sono diagnostiche e non cambiano l'esito del pilota congelato.

## Segno in corrispondenza delle polarità SHARP

Il campo orizzontale di un bipolo semplice è atteso diretto dalla polarità positiva a quella negativa. Poiché Bp è orientato verso ovest, il segno atteso fra i centroidi è l'opposto del segno leading osservato nel catalogo magnetico. Questa verifica è indipendente dalla scelta di allineamento al ciclo usata per l'intera fascia. Per i primari del campione S, richiedere passaggio vicino al meridiano (|longitudine Stonyhurst del centroide|≤12°), |latitudine|≤35°, stesso numero di CR nel catalogo e nei metadati, e separazione in longitudine fra 2° e 30°. Sulla sinottica vettoriale interpolare in undici posizioni dal 20% all'80% del segmento fra le polarità, con almeno nove valori finiti, e confrontare il segno della mediana con quello atteso. Riportare tutti i casi e quelli con mediana di Bp in valore assoluto almeno 25 G. La sinottica combina diverse longitudini in tempi differenti, quindi questo è un controllo del segno e non una calibrazione della forza del campo.

## Campo debole, campo attivo e fondo in latitudine

Abbassare la risoluzione della sinottica radiale Mr dagli stessi istanti alla griglia Bp, verificando coincidenza dei centri CEA in longitudine e seno della latitudine. Aggregare la media di |Br| in ogni cella con almeno 80% di pixel finiti. Per ciascun emisfero, nella fascia 0–40° del pilota, confrontare:

- la media Bp del pilota;
- il contributo alla stessa media dei pixel con |Br| medio ≥50 G, con i pixel deboli posti a zero al numeratore e la stessa fascia valida al denominatore;
- il fondo Bp stimato come mediana per fascia di latitudine sui pixel quieti con |Br| medio ≤10 G, anche con ≤20 G come controllo; richiedere almeno 25% di pixel quieti per riga e fondo stimabile in almeno 95% delle righe;
- la media Bp dopo sottrazione di questi fondi, senza cambiare orientazione, soglia o finestra della derivata del pilota.

Applicare l'orientazione Hale e il filtro già congelati e riportare per metodo e ciclo i centri che mantengono il segno atteso in tutte le sette mappe. Riportare anche gli accordi di segno dei ponti bipolari e le stime del fondo. La sottrazione può togliere campo solare diffuso reale; un recupero del segno dopo sottrazione individua una sensibilità al fondo, senza identificarne l'origine. Se la rimozione è promettente, verificare la procedura su finestre che non hanno contribuito al pilota e contro un prodotto magnetico indipendente, prima di applicarla a ε.
