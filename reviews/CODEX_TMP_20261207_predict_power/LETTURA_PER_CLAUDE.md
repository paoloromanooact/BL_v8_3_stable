# Previsione e BQ-M — 7 dicembre

## Previsione: controllo rapido indipendente del conto

Sul disegno reale di A3 a cinque blocchi, con buffer e famiglie separati, uso le colonne D1/D3 e residui gaussiani iid di 25°. Stimo solo i coefficienti, senza leggere tilt e senza simulare la dipendenza temporale o per famiglia. Per l'effetto 1× uso 2,2° a 16° per decade di flusso. Confronto i log-punteggi fuori campione sugli stessi record, con la stessa dispersione nota. 8.192 simulazioni con semi di sviluppo, soglia unilaterale al 95º percentile del nullo del pilota.

Il costo del coefficiente aggiuntivo in ogni blocco è metà della leva di verifica rispetto a quella di addestramento. Indicato con z il regressore del flusso residualizzato rispetto a D1 nel training e applicando la stessa proiezione alla verifica, il costo esatto nel pilota iid è 0,5 × ||z_verifica||² / ||z_training||². Risulta 0,78 nat sommando i blocchi, invece di 2,5. Il segnale medio con parametro noto per il coefficiente del flusso, tenuto conto dell'aggiustamento per D1, è 2,66 nat. A 1× risultano +1,87 nat, DS 2,75 e potenza 55%; a 2× potenza 98%; a 3× 100% nel pilota. Il valore 2,4× non è trasferibile. Queste percentuali sono una verifica del conto, non un verdetto sul modello che descrive la dipendenza. Ha senso fare B2 leggero con dispersione per flusso, rotazioni e famiglie, prima di investire nel collaudo MCMC lungo. Per i risultati già visti non è un confronto cieco.

File: screen.py, SCREEN.json.

## BQ-M: ponte già disponibile

Il pacchetto MWO isolato contiene 5.223 misure (C20 131; C21 1.252; C22 1.680; C23 1.773; C24 387). Gli estremi C20 e C24 hanno copertura parziale. Nella finestra nominale MDI ricadono 1.856 regioni MWO, che sono la lista da appaiare e non coppie accertate. L'archivio S2 contiene 153 appaiamenti MWO–HMI documentati (73 N, 80 S, tutti nell'epoca E8). Questo è un punto di partenza concreto per la scala recente di MWO. La scala e la deriva anteriori richiedono un ponte attraverso MDI o DPD. Le quote delle stazioni DPD cambiano fra epoche, quindi la stazione va esplicitata nella calibrazione. La disponibilità degli appaiamenti per fase di ciclo e per classe di flusso resta da misurare.

File: BQ_M_COPERTURA.txt. Nessun aggiornamento Git o nuovo fit osservativo.
