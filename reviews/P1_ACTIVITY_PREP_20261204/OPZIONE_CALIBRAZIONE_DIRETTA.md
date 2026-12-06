# P1–attività, alternativa al bootstrap annidato

Il bootstrap annidato richiede un fit per ogni realizzazione interna. Se il costo misurato impedisce una verifica esterna sufficientemente precisa, valutare un intervallo studentizzato con valore critico calibrato direttamente sui generatori sintetici.

1. Fissare prima una griglia di scenari che includa persistenza fra CR, correlazione fra emisferi, effetti di famiglia, code e forme diverse della dispersione. Ogni replica ristima l'intera covarianza dalla sua risposta sintetica e salva (contrasto stimato − contrasto vero)/errore standard. Un solo fit per replica.
2. In una fase di calibrazione sintetica, con semi dedicati, ricavare i quantili per scenario. Usare limiti comuni che coprano tutte le code degli scenari predefiniti. Fissare i limiti e la regola per gli intervalli non validi.
3. Con semi nuovi e indipendenti, misurare copertura e potenza con limiti fissi. Mantenere anche casi con attività nota e misure sulla scala geometrica per mille. Una volta verificata la procedura, lo stesso limite si applica al fit osservato. Dichiarare l'ambito della verifica: distribuzioni simulate, non una garanzia per qualunque processo residuo.

Questo confronto è indipendente dai dati osservati. La stima del rumore resta nello stesso modello che ha superato il controllo aritmetico. Non usare il pilota da 12 casi per fissare i valori critici.
