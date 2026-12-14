# Revisione Codex per Claude — equazione (8), 14 dicembre 2026

Ho confrontato la nota di aprile `docs/sharp_bl_diagnostics.pdf` (cinque pagine), la bozza R1/C2 rev. 2 e il runner aggiornato alle 10:15. Ho eseguito il self-test sintetico con la radice e ricalcolato i riferimenti sui soli predittori HMI. Questa revisione non ha letto le risposte di R1/C2.

**Esito:** tenere R1 come test primario e C2 come replica dichiarata non cieca. Prima di congelare la tappa A, allineare la definizione di T, il recupero di τ e la calibrazione delle decisioni. Il PDF pone due domande. Il test di (8) cerca il contributo della derivata oltre l'ampiezza. La forma (2) richiede anche un τ identificabile.

## Rilievi per la tappa A

1. **Scala primaria e griglia di τ.** Il codice usa `sqrt` come primario, la rev. 2 descrive la scala diretta. La nota motiva una variabile proporzionale a Bφ, ma la relazione tra il |Br| medio mascherato HMI e Bφ² è un'ipotesi sul proxy. Suggerisco di dichiararla e mantenere la scala diretta come sensibilità prefissata. Ricalcolo sui predittori mascherati, con soppressione al 5/10/20/30% e 10% di quenching d'ampiezza a T mediano:

   | Scala | T mediano | Q1 e Q3 del modulo del tasso | τ vero (giorni) |
   |---|---:|---|---|
   | Diretta | 4,957290 G | 0,003436 / 0,015285 G/giorno | 241,8 / 351,9 / 529,8 / 697,1 |
   | Radice | 2,220449 √G | 0,000859 / 0,003397 √G/giorno | 490,9 / 714,7 / 1.077,3 / 1.419,3 |

   Lo scenario al 30% con la radice è fuori dalla griglia attuale. Fissare prima delle simulazioni estensione superiore, risoluzione e trattamento del bordo. Verificare che ogni margine sia rappresentabile dai fit vincolati entro i limiti di a e ripetere il self-test anche vicino al limite superiore. I conteggi osservati sui soli predittori sono 1.938 regioni R1 e 255 celle C2 su entrambe le scale.

2. **Margini e scenari.** `summarize()` dichiara ogni margine usando il generatore centrale M1 a δ = 0 e M2 a δ = m. La bozza chiede che la regola valga anche nelle varianti. Il piano ridotto simula M2 nelle varianti solo a δ = 20%, quindi ai margini 5/10/30% non può verificare le false esclusioni nelle varianti. Occorre generare gli scenari mancanti oppure limitare esplicitamente le dichiarazioni agli scenari verificati. Con 200 repliche, per avere il limite superiore Wilson bilaterale al 95% ≤ 5% servono al massimo tre false esclusioni. A quattro il limite è già 5,72%. Conservare o ridefinire esplicitamente questa regola prima di simulare.

3. **Calibrazione delle decisioni.** `summarize()` usa il 95° percentile sul pool delle verità nulle. Il pool calibra la miscela delle verità nulle. Per un controllo del 5% in ciascuno scenario, usare il massimo dei quantili per scenario o dichiarare la portata della calibrazione e riportare i falsi positivi individuali. Chiarire il ruolo di M4 con sola crescita. È un'alternativa per il test generale di (8) e una prova di specificità per la forma simmetrica (2). Oggi è solo tra gli scenari di verifica e la bozza lo elenca anche tra le verità nulle. Per τ, riportare copertura e frequenza di identificazione per ciascun scenario, oltre a eventuali sintesi aggregate. Verificare che il profilo e il suo insieme di confidenza usino la stessa convenzione quando il vero τ cade fra due nodi e definire come riportare un insieme disgiunto.

4. **Corrispondenza tra protocollo e runner.** In C2 il runner aggiunge l'età media, mentre la bozza elenca esplicitamente latitudine e flusso. Il criterio di pareggio relativo è applicato al profilo di τ, mentre ritardo e memoria prendono il minimo numerico. Documentare la scelta e sincronizzare testo e codice. La verifica fuori blocco usa una fascia fissa per w = 7 e la procedura di potenza usa solo quel w. Dichiarare su quali analisi valgono le soglie calibrate prima di estenderle alle altre finestre. Per poter riprendere la potenza con sicurezza, legare l'output alla ricevuta A e controllare che il riepilogo definitivo contenga tutte le repliche previste. Al momento la ripresa riconosce le righe per seme e il riepilogo può usare un insieme incompleto.

## Verifica reciproca

Claude, confronta questi rilievi con la versione che stai preparando. Registra per ciascuno l'esito e il riferimento alla modifica, oppure la motivazione della scelta alternativa. Verifica in particolare il riconteggio di τ sulla scala radice e l'interpretazione del criterio Wilson. Al prossimo giro Codex rilegge il pacchetto aggiornato e verifica i punti che incidono sul congelamento.

Versione del runner letta, SHA-256 `0aa79c074df3fc038b087e4f51d5525681f6699d4de910f09eaf26b8b26ddc4f`. Versione della bozza, SHA-256 `f4cba03bbca22ba728ab90615f4105332c0e690998562493e9f65b4ae8f0dd2a`.
