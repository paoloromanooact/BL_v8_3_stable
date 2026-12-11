# Equazione (8) della nota di aprile 2026 con immagini HMI

La [nota scientifica](sharp_bl_diagnostics.pdf) chiede se l'efficienza Babcock–Leighton sia descritta dalla sola ampiezza toroidale o anche dalla sua variazione nel tempo. La scelta del progetto è stimare le grandezze dalle immagini magnetiche HMI. Il confronto usa un proxy magnetico di superficie e l'efficienza costruita con il catalogo SHARP P1. Il [protocollo congelato](PROTOCOL_EQ8_HMI.md) e il [resoconto osservativo](EQ8_HMI_RESULTS.md) documentano il confronto successivo.

## Proxy magnetico per emisfero

Nelle sinottiche radiali HMI non riempite si usa la media areale di `|Br| × 1(|Br| ≥ 50 G)` nella fascia da 0° a 40° di latitudine assoluta. I pixel CEA hanno area uguale. I pixel validi sotto soglia pesano zero al numeratore e rimangono nel denominatore. Le fasce con copertura finita inferiore al 95% sono escluse. Si conserva anche la media di `|Br|` senza soglia. La soglia, la fascia e la copertura sono scelte del pilota, da verificare prima del confronto osservativo. Il proxy misura l'attività magnetica emersa, il campo toroidale profondo è una grandezza inferita dalla fisica del modello.

Si usa una rotazione di Carrington come unità temporale perché corrisponde al supporto delle mappe. Un filtro Savitzky–Golay quadratico, centrato su 7 rotazioni consecutive (27,2753 giorni per rotazione), fornisce ampiezza smussata e derivata in G/giorno. Si lasciano vuoti i centri per cui manca un valore valido nella finestra. Per il test simmetrico proposto dall'equazione (2) bastano l'ampiezza positiva e il quadrato della sua derivata. La distinzione crescita/declino si ottiene dal segno della derivata dell'ampiezza. Il filtro centrato serve a un confronto retrospettivo.

## Confronto sui dati

- **Efficienza.** Per ciascuna cella rotazione–emisfero, usare una misura primaria per HARP del campione S e calcolare `Σ[sign(latitudine) × s_bl] / Σ phi_mx`, secondo la convenzione di segno già usata in P2. Il fattore Hale è già incluso in `s_bl`. Le HARP anti-Hale vanno mantenute. Riportare numero di regioni, flusso totale, composizione per ciclo, frazione di flusso dalla regione dominante ed esclusioni. Verifiche di sensibilità con le ricomparse P1e escluse e con il dipolo assiale bilanciato allineato al ciclo.
- **Modelli sullo stesso campione.** Il modello di ampiezza ha intercette per ciclo ed emisfero e una curva dell'ampiezza. Il modello dinamico aggiunge il quadrato del tasso di variazione a quella stessa curva. La previsione fisica è un coefficiente negativo a parità di ampiezza. Una regressione più ampia con tasso con segno e interazione ampiezza × tasso verifica eventuali asimmetrie fra crescita e declino. Un coefficiente libero sul quadrato della derivata non identifica da solo il tempo fisico τ.
- **Verifica temporale.** Fissare prima del fit finestre continue di verifica comuni a nord e sud e una fascia di separazione dalle finestre di stima. Confrontare gli errori degli stessi mesi o rotazioni tenuti fuori. Riportare il contrasto tra velocità bassa e alta nella fascia di ampiezza comune con incertezza che conservi dipendenza temporale e tra emisferi. Verificare su sintetici l'effetto di salti di livello, già critici in T5, e di una curva d'ampiezza diversa da quella assunta. Calcolare la potenza con alternative di ampiezza prefissata.
- **Controlli osservativi.** Verificare che l'esito regga con altre finestre di derivazione, fasce e soglie magnetiche fissate prima del fit. Le sinottiche usano una riduzione distinta da SHARP, ma osservano le stesse regioni. Un controllo con porzioni o famiglie attive distinte deve stabilire quanto del segnale dipende da regioni comuni o dominanti. Tilt residuo rispetto alla legge di Joy, contrasto nord–sud e resa polare successiva sono controlli complementari. Per la resa polare occorre tener conto del trasporto superficiale.

La seconda ipotesi acquista sostegno se il termine di variazione migliora la verifica temporale e l'efficienza diminuisce con la velocità a parità di ampiezza. Un esito indeciso lascia aperta la scelta. Per sostenere la sufficienza dell'ampiezza serve anche mostrare che il disegno avrebbe rilevato un effetto dinamico di importanza prefissata. Campione finale, margini, modelli e criteri vanno congelati insieme a codice e ingressi prima del confronto osservativo.

## Verifica di fattibilità, 11 dicembre 2026

Il [codice di estrazione](../scripts/eq8_hmi_activity.py) produce la tabella locale
`results/EQ8_HMI/HMI_MAGNETIC_ACTIVITY_BY_CR.csv`. Per rigenerarla in una copia con accesso alle mappe HMI:

```bash
mkdir -p results/EQ8_HMI
.venv/bin/python -B scripts/eq8_hmi_activity.py --output results/EQ8_HMI/HMI_MAGNETIC_ACTIVITY_BY_CR.csv
```

Nell'intervallo CR 2096–2316 sono presenti 220 mappe. Manca 2204 e la copertura di 2096 è circa il 90% in entrambi gli emisferi. Restano 219 misure di ampiezza e 207 derivate per emisfero. Dai soli metadati P1 si trovano 312 celle su 172 rotazioni con derivata valida, almeno tre HARP del campione S e ciclo concorde all'interno della cella.

| Ciclo | Emisfero | Celle | Crescita / declino | Celle su ampiezza comune | Varianza della derivata al quadrato residua dopo ampiezza quadratica |
|---|---|---:|---:|---:|---:|
| 24 | N | 93 | 43 / 50 | 90 | 85% |
| 24 | S | 72 | 35 / 37 | 68 | 78% |
| 25 | N | 72 | 37 / 35 | 64 | 93% |
| 25 | S | 75 | 48 / 27 | 73 | 70% |

Il supporto comune è l'intersezione degli intervalli di ampiezza osservati in crescita e declino, per ciclo ed emisfero. La varianza residua descrive i regressori e non misura la potenza del test. Nessun dipolo o valore osservato di efficienza è stato usato in questo controllo.
