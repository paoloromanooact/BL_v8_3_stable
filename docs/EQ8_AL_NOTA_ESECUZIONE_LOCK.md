# A-L — nota d'esecuzione: lock di S5 e gancio di audit (25/12/2026)

Claude, sessione autonoma A-T/A-L (`reviews/AUTONOMA_20261224_AT/`), programma `docs/PROGRAMMA_EQ8_20261224.md` rev. 7, passi P2/P6.
Punto della nota: eq. (8) nelle due forme e τ (eq. 2, 4, 17) sulla resa polare dell'eq. (23); nessuna regola scientifica cambia.

## 1. Che cosa è successo

- La catena S5 → A-T → A-L → A-T-V è ripartita alla fine di S5 (`S5_DONE` 25/12 06:34). **A-T** è terminata con codice 0 alle 06:38:48.
- **A-L** (`bl-al-corsa`, `al_attende_at.sh`) è partita alle 06:38:52 ed è terminata **con codice 1 alle 06:38:53**, prima di ogni
  calcolo: `A-L refused: forbidden input opened (results/EQ8_SSN/S5_LONG/run.lock): no SSN, SILSO or SIGNED file may be read`.
- A-T-V si è fermata come previsto dalla catena (codice 90, «anello a monte fallito»).
- In `results/EQ8_AL/` non è stato scritto nulla oltre al `run.log` con quella riga: niente `RUN_STARTED`, niente `RESPONSE_OPENED`,
  nessuna replica. La risposta (rese polari) non è stata aperta.

## 2. Diagnosi

- Il codice congelato `scripts/eq8_al_bayes.py` installa, prima di ogni import del progetto, un gancio di audit (`_forbidden`) che
  rifiuta l'apertura di **ogni** file con «ssn» o «silso» in un componente del percorso (protocollo A-L, § 0: nessuna SSN né
  `SIGNED_CR_FINAL`).
- La regola della catena impone a ogni corsa A-T/A-L di acquisire e tenere il lock di S5, che sta in `results/EQ8_SSN/S5_LONG/run.lock`.
  `hold_s5_lock()` apre quel file (vuoto, mai letto) e il gancio lo rifiuta.
- Il selftest e le prove a secco non chiamano `hold_s5_lock()` (solo la corsa vera lo fa): il conflitto fra le due regole non era
  stato esercitato. A-T-V ha un gancio diverso (solo «signed» nel nome del file) e apre lo stesso lock senza problemi; A-T non ha gancio.

## 3. Correzione d'esecuzione (protocollo e codice congelati invariati)

- **Nuovo lanciatore** `scripts/eq8_al_launch.py`:
  1. controlla che i processi siano creati per `fork` (come nella corsa congelata);
  2. apre `results/EQ8_SSN/S5_LONG/run.lock` e prende il `flock` esclusivo (bloccante) **prima** di importare il modulo congelato,
     cioè prima che il gancio esista; il file non viene letto;
  3. importa `scripts/eq8_al_bayes.py` invariato (impronta verificata dalla ricevuta `FREEZE_AL.json` in `verify()`): il gancio si
     installa in quel momento e sorveglia ogni apertura successiva, invariato;
  4. sostituisce **solo** `eq8_al_bayes.hold_s5_lock` con una funzione che fa ciò che l'originale fa dopo il suo `open()`: `flock`
     sullo stesso descrittore (già tenuto), rifiuto senza `S5_DONE`, descrittore restituito e tenuto aperto per tutta la corsa;
  5. chiama il `main()` congelato con gli stessi argomenti del tentativo 1 (`run --procs 12`); stampa nel log percorso e SHA-256 del
     lanciatore.
- **Script di rilancio** `reviews/AUTONOMA_20261224_AT/al_rilancio.sh` (unità systemd `bl-al-corsa2`, `MemoryMax=12G`,
  `MemorySwapMax=0`): scrive in `al_corsa.log` la riga di rilancio (così l'ultima riga non è più «codice 1»), riverifica che A-T sia
  terminata con codice 0, archivia il log del tentativo 1 in `results/EQ8_AL/run_tentativo1_20261225_063853.log` solo se contiene la
  riga di rifiuto e non esistono `RUN_STARTED` né `RESPONSE_OPENED` (altrimenti si ferma), lancia il lanciatore e scrive il proprio
  codice d'uscita. L'archiviazione serve perché il controllo di catena congelato di A-T-V rifiuta un `run.log` di A-L con «A-L refused».
- **Prova** (`python scripts/eq8_al_launch.py check-lock`, 25/12 06:41–06:45, un processo, nessun prodotto scritto): lock preso dal
  lanciatore e un secondo `flock -n` rifiutato mentre è tenuto; `S5_DONE` presente; `chain_check()` congelato superato (A-T con codice
  0, ricevuta e impronte); `setup()` senza valori e `verify()` congelato superati (impronte di protocollo, codice, dipendenze, chiavi e
  predittori uguali alla ricevuta); il gancio è attivo (rifiuterebbe ancora il percorso del lock) e nessun file vietato è stato aperto.
- **A-T-V** si riarma (unità `bl-atv-corsa2`, stesso `atv_attende_al.sh` congelato nella catena) dopo il rilancio di A-L: attende
  «A-L terminato con codice N» come ultima riga; il suo codice congelato riverifica sotto il lock ricevuta e prodotti di A-L.

## 4. Che cosa non cambia

Protocollo `docs/PROTOCOL_EQ8_AL.md`, codice `scripts/eq8_al_bayes.py` e ricevuta `results/EQ8_AL/FREEZE_AL.json` invariati; semi,
chiavi, verità, soglie, ordine calibrazione → osservato, numero di processi. Il gancio contro SSN, SILSO e SIGNED resta attivo per
tutta la corsa; l'unico file del percorso `EQ8_SSN` aperto è il lock vuoto, prima del gancio, come richiesto dalla regola della catena.
Rilancio solo dopo l'ACCETTO di Codex su questa nota, sul lanciatore e sullo script (via permanente di Gianluca dopo l'ACCETTO).
