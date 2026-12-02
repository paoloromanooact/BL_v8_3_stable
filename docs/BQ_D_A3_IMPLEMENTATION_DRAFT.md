# BQ-D A3 — driver e manifest preparatorio

2 dicembre 2026. Bozza tecnica, senza autorizzazione alla lettura dei tilt osservati. A3 confronta D1 e D3 in L2, sugli stessi
dieci blocchi BQ-HMI, buffer 11 e famiglie escluse come nel disegno di riferimento. Le colonne del training e della verifica
sono restrizioni della stessa matrice D1 o D3, con il centro del log-flusso fissato una volta sul disegno HMI.

Configurazione proposta secondo l'appendice: quattro catene, 300 di riscaldamento, 1500 iterazioni, thinning 6; 500 particelle,
una stima principale e un controllo ogni dieci estrazioni per catena. Solo i checkpoint 240/320/400 con ESS dei pesi ≥ 100
e MCSE ≤ 0,1 stabiliscono un punteggio. Il training deve superare la diagnostica BQ-HMI. Le repliche di controllo non entrano
nel punteggio. Un prefisso fuori griglia resta diagnostico.

Per rendere esplicita l'incertezza numerica, la proposta usa flussi casuali indipendenti fra modelli e fra blocchi.
L'MCSE del contrasto D3 − D1 per blocco è la radice della somma delle due varianze MC. Per la somma sulle sole coppie
valide si sommano le varianze dei contrasti. La soglia di due MCSE separa i punteggi alla precisione numerica disponibile.
Si riportano i contributi per blocco e la loro dispersione. Il risultato è completo con dieci coppie, parziale con otto o
nove e non stabilito con meno di otto, senza classifica in quest'ultimo caso.

Semi riservati nel registro prima di qualsiasi corsa HMI A3: base 36_475_000 + 1000·(2·blocco + indice del modello),
indice D1=0, D3=1. Le catene usano base+c. SMC usa base+10+2·i+r, con i in ordine alternato per catena, 0–399,
e r=0 per la stima principale o 1 per il controllo. L'intervallo riservato proposto è 36_475_000–36_494_999.
Il collaudo usa solo dati inventati e i semi di sviluppo 2026120205 e 2026120219, esterni ai semi scientifici.

Il codice conserva le matrici delle covariate e le precisioni a priori, riusa Gibbs, SMC e diagnostica esistenti,
e genera le 20 righe del manifest dai soli metadati. Le sorgenti e gli input, le maschere, il disegno, la risposta
e la configurazione sono identificati con SHA-256 nel manifest o nel fascicolo della corsa.

Il salvataggio di una corsa sintetica usa JOB.json, TRAINING.npz e RESULT.json. Un fit interrotto prima del
completamento del training non ha contributi SMC. Dopo il training si riparte dall'ultima stima SMC salvata,
con lo stesso seme per contenuto e ordine. Il riconteggio rifà diagnostica, log-punteggio, ESS dei pesi e
MCSE a ogni checkpoint dai contributi principali e controlla identità, ordine e semi. Le seconde valutazioni
restano diagnostiche. Una modifica al seme, a un contributo o all'MCSE salvato è rifiutata. Il riconteggio
verifica le statistiche ricavate dalle stime salvate e non riesegue SMC.

Il manifest e la proposta di ricevuta restano preparatori. Il comando osservativo
`scripts/bq_d_a3_observed.py` accetta una ricevuta A3 solo per SHA-256 esplicito, con approvazione registrata
e impronte del protocollo, della proposta, del manifest e degli input. Verifica righe, chiavi ordinate, maschere,
matrice, semi e configurazione del singolo lavoro prima della funzione che legge e allinea i tilt. Una richiesta
`--check-only` si ferma prima dei tilt. Ogni corsa osservativa è ammessa solo nella finestra 18:00–09:00.
Il criterio della finestra e il limite prescritto sono controllati prima di aprire la risposta.

La ricevuta definitiva locale, se approvata, registra l'ora di congelamento, la non cecità (inclusi gli esiti
HMI noti al momento), il perimetro D1/D3 e una tabella di impronte dei file. Il suo SHA-256 viene esposto
prima del primo fit. Lo schema è descritto nella proposta preparatoria e non sostituisce il via dell'utente.
Installare o avviare i lavori di notte senza sovrapporsi a SFT o ad altre corse BQ. Una prova di costo in
isolamento su un blocco piccolo e uno grande precede l'impegno delle notti per l'intero disegno.
