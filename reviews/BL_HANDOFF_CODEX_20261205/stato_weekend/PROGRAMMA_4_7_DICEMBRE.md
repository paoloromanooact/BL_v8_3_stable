# BL–HMI · programma di calcolo 4–7 dicembre 2026

Finestra operativa dal completamento dello scaricamento di venerdì 4 (previsto intorno alle 18:30), a lunedì 7 alle 09:00 CET, circa 62 ore e mezza. Le fasce sono indicative e seguono la fine della corsa precedente. Le tre corse già predisposte mantengono le scadenze in uso. Di notte esecutori, registri e checkpoint bastano fino al rendiconto successivo.

## Venerdì sera e notte 4–5

- Tilt giornaliero: il lanciatore locale è attivo. Al completamento dello scaricamento crea il manifest, scrive la ricevuta e misura una volta sola le epoche. Produce pendenza entro HARP e differenza di pendenza col momento della misura, con intervalli, supporto appaiato e calibrazione. Un processo a priorità bassa mentre girano Joy e SFT.
- Joy 24–25: proseguire le 1.000 repliche del nullo critico su 6 processi. Alle 15:22 di venerdì: 192/1000, 192 valide, 4 falsi verdetti provvisori. Durata recente circa 388 s a replica con 6 in corso; rimanente indicativo 15–19 ore a partire dalle 15:22. Il verdetto usa l'intera serie.
- SFT: completare in sequenza le cinque coppie restanti (4549 in corso al controllo), fino alla scadenza già fissata del 5 alle 09:00. Le coppie complete si riusano.

## Sabato 5

- Al primo posto, leggere e riportare i due risultati tilt–flusso. Riconteggiare SFT e Joy dai prodotti salvati.
- Joy: al completamento decidono le soglie già congelate (≤30 falsi totali e ≤17 per verso; ≥965 intervalli validi coprenti). Se passa, tenere in coda, dopo il pilota A2, t₄ e dispersione dipendente dal flusso, poi effetti noti −2,4 e −4,8 e il confronto descrittivo di deriva secondo protocollo, se implementato. I primi scenari sono da 500 repliche. Prevedere circa 8–12 ore ciascuno a 6 processi prima di aggiornare con la velocità reale. Se il nullo critico fallisce, chiudere quella coda e riportare l'esito.
- Eventuali coppie SFT ancora aperte hanno la precedenza nella prossima finestra disponibile per il trasporto. Il runner già attivo ha scadenza il 5 alle 09:00. Il timer bl-sft-resume-20261205 parte sabato 5 alle 10:00 e riprende soltanto le coppie mancanti, fino a domenica 6 alle 09:00. Un processo, tetto 12 GiB e senza swap per il servizio. Il controllo locale usa le impronte del campione, della ricevuta e della configurazione già in uso.

## Domenica 6 e notte 6–7

- Pilota mappa–bipolo A2 dopo tutti e tre: scaricamento HMI concluso, nullo critico Joy con 1.000 repliche registrate e SFT con 24 coppie complete. Poi esecuzione e riconteggio. Il pilota riguarda 72 HARP e ha ricevuta pronta. Per il runner congelato e il suo riconteggio serve l'utente o Claude. Claude torna disponibile domenica 6 alle 09:15: quello è il primo avvio in programma, purché i tre lavori siano conclusi. La validazione Joy può risultare passata o fallita: la condizione è che sia terminata.
- Dare precedenza al pilota mappa–bipolo una volta soddisfatte le tre condizioni. Gli scenari Joy successivi, se il nullo passa, riprendono dopo il pilota.
- Riserva condizionata P1–attività: solo con configurazione di produzione e revisione chiuse, e dopo che Joy libera i processi. Calibrazione e verifica sintetica sui generatori fuori modello, con stima della potenza. Circa 19 ore-core stimate, da confermare in concorrenza. Se il budget finisce, salvare lo stato a fine scenario. Il fit osservato P1 è subordinato alla verifica e alla ricevuta.

## Lunedì 7, ore 09:00

Riepilogo con stima e intervallo per le due domande tilt–flusso, esito di Joy e scenari completati, coppie SFT salvate, differenza mappa–bipolo se il pilota è terminato, stato P1 se partito. La verifica SFT sulle 48 coppie rimane un passo successivo alla chiusura dello sviluppo e alle regole BT.

Le corse già attive restano in esecuzione secondo la rispettiva coda. Questo file programma i rami successivi e non rappresenta un lancio.


## Aggiornamento operativo di sabato 5 dicembre

Lo scaricamento HMI è concluso, il nullo critico Joy è passato con 23 falsi verdetti su 1.000 e lo sviluppo SFT è completo con 24 coppie. Durante l'attesa del pilota A2 si anticipa la validazione sintetica Joy. Si eseguono in sequenza le 500 repliche con code t₄ e poi quelle con dispersione dipendente dal flusso. Il calcolo usa sei processi e salva ogni replica. La finestra anticipata si chiude domenica alle 08:45 CET per liberare risorse prima del lancio A2 previsto alle 09:15 CET. Una serie incompleta si riprende dalla replica mancante dopo il pilota. Gli scenari con effetti noti restano in coda. La corsa è partita alle 14:50 CET nell’unità `bl-joy-robustezza-20261205.service`, con log in `JOY_ROBUSTEZZA.log` e repliche in `joy_robustezza/`.

Per il tilt–flusso si usa la finestra principale di ±40° per il controllo di fattibilità sui metadati. Una cadenza di 12 ore offre 257 regioni candidate, contro 114 a cadenza giornaliera, prima dei controlli sulle mappe. Le epoche aggiuntive rispetto al campione già scaricato sono 1.454. La stima di potenza viene prima di un nuovo scaricamento.

Il pilota A2 è pronto. Il suo lancio e il riconteggio richiedono l'utente o Claude perché il runner congelato esegue verifiche Git. Il pilota A2 ha precedenza quando parte.

## Quenching HMI · risultati disponibili e prossimo confronto

Il confronto M0–MQ sull'attività emisferica è già concluso. A 16° il contrasto HN20 tra il 25º e il 75º percentile è −0,65° [−1,63°; +0,34°]. La dipendenza dall'attività non è rilevata e i controlli predittivi di entrambi i modelli segnalano persistenza residua e code. Lo studio di potenza L1 ha rilevato un effetto di ampiezza β = −2,5 in 3 repliche su 20.

Per il flusso della regione, la verifica sintetica finale BQ-D ha registrato 1 rilevazione falsa e 3 confronti inconclusivi su 20 nello scenario con pavimento di dispersione. Il confronto predittivo A3 ha 4 coppie complete su 10 a fronte di un minimo di 8. La fase delle forme saturanti resta chiusa secondo il protocollo. D6, modello della dispersione, è già stato provato in L1 e il fit osservato ha portato il parametro al bordo zero, senza guadagno.

Il prossimo lavoro sui modelli HMI è la diagnosi predittiva mirata a persistenza e code usando i prodotti dei fit già salvati. Un eventuale nuovo confronto va prespecificato e provato sui sintetici prima dei nuovi fit HMI. Il lavoro sui prodotti esistenti può procedere in parallelo con Joy e A2. Il confronto della ricostruzione del campo polare con e senza quenching appartiene alla fase successiva di sorgente e trasporto.
