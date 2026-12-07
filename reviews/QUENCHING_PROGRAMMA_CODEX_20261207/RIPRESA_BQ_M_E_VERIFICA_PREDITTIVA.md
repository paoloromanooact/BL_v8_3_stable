# Ripresa del quenching e della verifica predittiva, 7 dicembre

## 1. Tre domande sul quenching

**Attività emisferica entro il ciclo.** Usare BQ-HMI, HN20 e il rendiconto di potenza già disponibili. Prima di proporre un altro fit sullo stesso campo di dati, verificare quanta variabilità dell'attività resta a ciascuna scala temporale una volta rimosse le componenti lente della legge di Joy, usando solo il disegno osservato e i metadati. Un eventuale stimatore alternativo va confrontato a parità di quantità stimata e di falso positivo nelle simulazioni. Senza un guadagno misurabile, il risultato HMI resta quello già ottenuto.

**Campo locale.** Il censimento dei 2.485 record HMI, il pilota primario–controllo e il supporto per quartile di flusso sono depositati in reviews/BMAX_PREDICTION_CODEX_20261207/. Confrontare sulla stessa base pendenze ciclo × emisfero, attività e log-flusso, con e senza un termine di campo massimo radiale e poi con una flessione predefinita. Il confronto primario usa il supporto comune campo–flusso. Il criterio BIC va calibrato contro il nullo con dispersione che cambia col campo. Per il confronto diretto con Jha/AutoTAB, conteggiare le epoche corrispondenti con magnetogramma LOS e verificare quanto cambia la classificazione in campo forte. La soglia della letteratura per il massimo LOS non è una calibrazione della soglia sul massimo radiale.

**Fra cicli di diversa forza, BQ-M.** Il ponte HMI–MDI di novembre è più avanti di un semplice elenco di file. L'audit G5 contiene 112 coppie candidate distinte con almeno un arco univoco fra record. I due piloti hanno selezionato 32 coppie in componenti disgiunte, 20 valutabili sul confronto strumentale principale. Sulle 20 coppie lo scarto mediano MDI–HMI del tilt orientato è −0,21°, la mediana dello scarto assoluto assiale è 1,76°, e la media orientata è −0,79° ± 3,00° (errore standard). L'overlap è vicino al minimo del 2010 e due regioni deboli dominano gli scarti estremi. Questo è un punto di partenza per il catalogo MDI descrittivo del ciclo 23.

Prossimo lavoro BQ-M. Estrarre dal candidato HMI–MDI una riga fisicamente verificabile per regione appaiata, con orario effettivo, posizione, supporto valido per entrambe le polarità, flusso e famiglia. Preparare la stessa matrice MWO–MDI e MWO–HMI. Inventariare un eventuale ponte in luce bianca per la deriva MWO e mantenere una definizione del tilt specifica per strumento, con stima di scala, offset e dispersione sugli appaiamenti. Preparare una tabella strumento × ciclo × emisfero con numerosità e misura/definizione fisica. Solo dopo si possono simulare quenching, deriva e variazione temporale di Joy sul disegno reale.

Modello fra cicli. La pendenza per ciclo/emi­sfero deve essere una deviazione gerarchica attorno a una relazione con la forza del ciclo. Una pendenza libera per ogni ciclo e un termine separato per la forza dello stesso ciclo renderebbero il coefficiente del quenching non identificabile. Verificare inoltre che le differenze fra strumenti non coincidano con le differenze di forza fra i cicli.

Fonti locali: docs/QUENCHING_PROGRAM_20261130.md, docs/MDI_SMARP_OVERLAP_RESULTS.md, docs/MDI_HMI_SECOND_SAMPLE_RESULTS.md, docs/MWO_TILT_CATALOGUE_DEPOSIT_CODEX_REVIEW.md.

## 2. Vantaggio predittivo del flusso

Sulle famiglie dette “riservate” il giornaliero ha già stimato il rumore dei tilt. Usare quindi come disegno principale i cinque blocchi temporali contigui verificati sui metadati, conservando il margine di 11 CR e l'esclusione, dal training, delle intere famiglie presenti in verifica. La verifica conta 580, 588, 94, 465 e 758 record. Tutte le matrici di training hanno rango pieno per D1 e D3.

Il collaudo sintetico deve verificare due punti distinti: un fit valido per entrambi i modelli in ciascun blocco e un errore Monte Carlo del punteggio sufficientemente piccolo rispetto alla differenza D3−D1. Il verdetto sui dati si basa sul log-punteggio predittivo sugli stessi record, con guadagno per blocco e totale. Riportare la quota di coppie valide, la variabilità fra periodi e l'errore Monte Carlo separatamente. D1 contiene già latitudine, ciclo, emisfero e attività; D3 aggiunge il flusso. La nuova partizione dello stesso archivio va dichiarata non cieca rispetto ai risultati già visti.

## Divisione del lavoro proposta

Claude prosegue la revisione della bozza HMI già depositata. Codex porta avanti l'inventario BQ-M e rivede la verifica predittiva sulle finestre temporali. Il lavoro qui non ha letto nuovi tilt, aperto nuove simulazioni lunghe o modificato le code.
