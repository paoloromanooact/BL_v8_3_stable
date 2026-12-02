# SFT osservativo — comando per la verifica, 2 dicembre 2026

Il comando `scripts/sft_observed_verify_run.py` riusa il calcolo per coppia dello
sviluppo con le quattro configurazioni di trasporto, le due basi e la prova del
bordo. Il §5 riserva la prova di convergenza ai sintetici e allo sviluppo. Il
riepilogo e il riconteggio leggono quindi anche un CSV di convergenza vuoto
nella verifica. Gli esiti di convergenza dello sviluppo restano nel rapporto
tecnico.

Il comando ha una modalità `--check` che legge solo metadati. Richiede un META
di sviluppo completo, la ricevuta del campione e la ricevuta del registro delle
scelte. Verifica le impronte del campione e seleziona le 48 HARP riservate, 12
per cella. In ripresa controlla che i prodotti appartengano alla stessa
verifica e passa al runner la stessa identità per il controllo dei sei file
d'ingresso per coppia. La scadenza, quando fornita, deve indicare il fuso
orario.

La ricevuta del registro si prepara dopo lo sviluppo e il rapporto tecnico.
Contiene `authorized` (booleano vero dopo il via dell'utente), `approval`
(riferimento al via) e `frozen_at` (ora ISO con fuso). Registra anche
`register_sha256`, `sample_meta_sha256`,
`development_meta_sha256` e `code_sha256` (impronte restituite da
`sft_observed_verify_run.code_hashes()`, con percorsi relativi alla radice BL).
Prima della corsa si usa `--check --register … --receipt … --development-meta …
--out …`. Le impronte di MAIN.csv, CONVERGENCE.csv e TIMING.csv dello sviluppo
vengono ricontrollate. La modalità `--run` è ammessa dalle 18:00 alle 09:00
Europe/Rome, con scadenza predefinita alle 09:00 e possibilità di anticiparla.
La modalità `--check` rimane utilizzabile di giorno.

Provati il riconoscimento del campione, il rifiuto dello sviluppo parziale,
della ricevuta mancante o diversa e del registro alterato. Riepilogo 9/9 e
prova sintetica con CSV di convergenza vuoto riconteggiata senza differenze.
La scala osservativa del §7 resta aperta. Nessuna mappa di verifica è stata letta.
