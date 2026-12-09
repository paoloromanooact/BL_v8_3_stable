# Programma automatico dal 9 dicembre a venerdì 11 dicembre alle 09:00

Gianluca ha già autorizzato in chat il 9 dicembre l'esecuzione automatica,
compresi i congelamenti. Ogni corsa osservata parte dopo il congelamento
del proprio protocollo e la verifica della ricevuta. I passaggi registrano
gli esiti o il motivo del rinvio in `reviews/PROGRAMMA_9_11_DIC/PROGRAMMA.log`.

| Quando (ora italiana) | Unità systemd | Passaggio e condizioni |
|---|---|---|
| 9/12 dalle 14:33 al 10/12 alle 09:00 | `bl-b4-30-anticipo` | Collaudo B4-30. La potenza parte solo con 30/30 e codice invariato (25 impronte). |
| 9/12 alle 19:05 | `bl-letteratura-claude-1905` | Claude riceve la nota di lettura delle pubblicazioni e di confronto con i risultati BL. |
| 10/12 alle 09:05 | `bl-prog-riconteggio` | Riconteggio indipendente delle 800 repliche dopo il riepilogo finale della potenza. Produce la soglia T candidata. |
| 10/12 dalle 09:10 | `bl-prog-congelamento-auto` | Verifica automatica di B4, potenza, riconteggio e T. Dopo le scritture, consegna a Claude la registrazione dei prodotti e i congelamenti già autorizzati. |
| 10/12 dalle 09:30 alle 17:00 | `bl-prog-b1` | B1 parte appena la macchina è libera e la ricevuta è valida. Controlla ogni dieci minuti. Può procedere anche se B4 o la potenza non hanno dato un esito utile al tilt. |
| 10/12 alle 18:00 fino all'11/12 alle 09:00 | `bl-cv30-oss-notte` | D3–D1 parte con B4 30/30, potenza completa, riconteggio, T verificata, testo rivisto e ricevuta valida. Aspetta fino alle 20:00 che finiscano altre corse. |

## Nota per Claude prima dei congelamenti del 10 dicembre

A scritture concluse, registra nel repo BL il log e i risultati del collaudo
B4-30 (`reviews/BQ_D_CV30_B4_RUN.log`), il manifest delle sinottiche
(`reviews/POLAR_MULTI_ORIGIN_INVENTORY_20261209/MANIFEST_MR_UNFILLED.csv`),
il programma e la correzione locale di Codex al riconteggio
(`reviews/PROGRAMMA_9_11_DIC/riconta_potenza.sh`), che richiede il riepilogo
finale della potenza. Verifica che il log B4 e il manifest abbiano finito di
aggiornarsi. I commit richiesti dai controlli delle corse sono locali e li fa Claude.

L'automazione prepara i testi e consegna a Claude l'autorizzazione anticipata
di Gianluca, per registrarla nelle ricevute. B1 ha il proprio congelamento
con addendum del seme 36_975_000 e ricevuta. Per D3–D1 occorrono anche
30 coppie B4 valide, le 800 repliche, il riconteggio e la soglia T. I
lanciatori controllano le ricevute e lo stato tracciato prima di leggere dati.
Se manca un requisito, il relativo lanciatore registra il motivo del rinvio.
La revisione della letteratura procede indipendentemente dagli esiti del calcolo.
