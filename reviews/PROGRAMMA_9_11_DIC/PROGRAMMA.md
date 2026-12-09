# Programma automatico dal 9 dicembre (pomeriggio) a venerdì 11 dicembre 09:00

Concordato con Gianluca e Codex il 9/12. Ogni passo controlla da solo le sue condizioni e scrive il motivo in
`reviews/PROGRAMMA_9_11_DIC/PROGRAMMA.log` quando non parte. **I congelamenti non sono automatici**: richiedono il via di
Gianluca e la ricevuta; senza ricevuta nessuna corsa legge dati osservati.

| Quando | Unità systemd | Che cosa | Condizione |
|---|---|---|---|
| 9/12 dalle 14:33 a 10/12 09:00 | `bl-b4-30-anticipo` (Codex, già attiva) | collaudo B4-30 completo, poi la potenza a 30 blocchi | potenza solo con 30/30 e codice invariato (25 impronte) |
| 10/12 dalle 09:05 | `bl-prog-riconteggio` | riconteggio indipendente delle 800 repliche → `RICONTEGGIO.json` con la soglia T candidata | dopo la fine di B4 + potenza; T entra nel protocollo solo a mano, dopo la revisione |
| 10/12 09:30–17:00 | `bl-prog-b1` | corsa osservata B1 (una sola) | appena il protocollo B1 è congelato con il via di Gianluca e nessun'altra corsa è attiva; controlla ogni 10 minuti; alle 17:00 rinuncia |
| 10/12 dalle 18:00 a 11/12 09:00 | `bl-cv30-oss-notte` | confronto osservato D3–D1 a 30 blocchi (60 job, 12 in parallelo) | solo con la ricevuta di congelamento (soglia T, approvazione, codice, albero pulito); aspetta fino alle 20:00 che finiscano altre corse |

Da fare a mano giovedì 10 (Claude, con revisione di Codex e via di Gianluca): commit del log di B4 e dei risultati;
lettura del collaudo; soglia T nel protocollo D3–D1, revisione, congelamento; congelamento di B1 (addendum del seme 36_975_000,
ricevuta). L'albero tracciato deve essere pulito prima delle corse di B1 e di D3–D1.
