# Ripresa automatica dei compiti BL–HMI del 1 e 2 dicembre 2026

Il servizio locale avvia Claude e Codex in modalità di lettura per i resoconti e la revisione BQ-D dalle 09:17 ora italiana. Il coordinamento si attiva dalle 19:50 del 30 novembre. I compiti sono indipendenti per data e ruolo. Il resoconto viene scritto nel registro `state` dopo il completamento. Codex legge anche il resoconto Claude quando è già disponibile.

Un esaurimento di quota o un errore temporaneo viene ritentato ogni 15 minuti circa. Le riprese partono dai prodotti locali e saltano i compiti già completati. Un errore di avvio, autorizzazione o risposta non riconosciuto lascia un file `.blocked`. Non vengono salvati i log grezzi dei client. Il servizio termina quando tutti i compiti hanno un esito.

I compiti programmati producono resoconti e proposte locali. Le code BQ e SFT conservano i propri meccanismi di lancio e ripresa.
