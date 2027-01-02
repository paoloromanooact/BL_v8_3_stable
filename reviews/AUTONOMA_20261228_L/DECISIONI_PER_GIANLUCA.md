# Decisioni per Gianluca (sessione autonoma L)

## D-L2-1 (28/12, 18:05) — tetto di costo della campagna L2: il tetto di 48 ore non è raggiungibile

**Fatto.** Il pilota di costo (`reviews/QUENCHING_LOCALE_20261228/PILOTA_COSTO_REPORT.md`) mostra che L2 con le regole concordate
(per ogni nullo geometrico 200 geometrie × 5 perturbazioni in calibrazione e 1 000 geometrie fresche in verifica, soglie 62/1000
e Wilson) costa, prima delle ottimizzazioni, circa **291 h** di parete nel minimo (solo nullo nominale, entrambe le scale di
rumore, nulli statistici, iniezioni, griglia τ) e circa **1 218 h** nel completo (7 nulli geometrici), contro il tetto di **48 h**
di L2 § 2b. Il costo è quasi tutto nella generazione e misura delle mappe sintetiche (15 318 mappe per replica). Una prova di
Claude mostra che la misura si può accelerare di circa 2,3× con risultati identici entro 10⁻¹⁰; l'intero percorso dovrebbe
guadagnare 2–3×: completo atteso ≈ **400–600 h (17–25 giorni di macchina)**, minimo ≈ 100–150 h. Il preventivo esatto arriverà
dal benchmark sul disegno intero (lo aggiorno qui).

**Perché non si può semplicemente ridurre.** Il protocollo dice «se il preventivo supera il tetto, ridurre gli scenari secondo una
priorità fissata e mantenere le repliche», ma anche il solo nullo nominale supera le 48 h; togliere i nulli geometrici più avversi
(evoluzione rapida, dispersione del tilt alta) renderebbe la soglia anticonservativa.

**Opzioni.**
- **(A) — raccomandata da Claude e da Codex** (`codex/RISPOSTA_CODEX_PILOTA_R1.txt`): mantenere i sette nulli geometrici, fissare
  un nuovo tetto pari al preventivo del benchmark (atteso 2,5–3,5 settimane di macchina, una corsa alla volta, giorno e notte con
  ripresa per scenario e replica, scenari più avversi per primi), e accettare il rinvio di P11 di altrettanto.
- (B) L2 ridotto: solo il nullo nominale (DS 10°) alle due scale, conclusioni dichiarate condizionate a quella sola geometria.
  Costa comunque ≈ 4–6 giorni (oltre le 48 h), quindi richiede anch'esso un tetto più alto; Codex lo ritiene ammissibile solo
  entro le 48 h, quindi oggi **non** è ammissibile senza una tua deroga esplicita.
- (C) Fermare L dopo L0 e riprendere P11 subito: L resta con l'esito di L0 (fattibilità) senza calibrazione né apertura.

**Aggiornamento 28/12 18:20.** Con un percorso di calcolo compilato (numba), verificato identico al percorso di riferimento
(stessi interi, scarti ≤ 10⁻⁶ relativi), il preventivo provvisorio scende a **≈ 250 h (≈ 10–11 giorni di macchina)** per il
programma completo con i sette nulli geometrici (≈ 24 h per nullo). L'opzione A significa quindi rinviare P11 di circa 11 giorni.
Il numero esatto arriverà dal benchmark della pipeline completa.

**Aggiornamento 28/12 19:55 — preventivo esatto dal benchmark** (pipeline completa a 8 processi con bootstrap B = 1000, iniezioni,
I/O e ripresa; `reviews/QUENCHING_LOCALE_20261228/PREFREEZE/`): nulli statistici ≈ 6,4 h; ciascuno dei sei nulli geometrici
non nominali ≈ 18–20 h; nominale alle due scale con iniezioni e griglia τ ≈ 38 h. **Totale ≈ 150–164 h, cioè 6,2–6,8 giorni**
(prima delle ottimizzazioni ≈ 1 218 h). Disco ≈ 3 GB. La ripresa funziona (i compiti già fatti si saltano).
**Raccomandazione: opzione A (raccomandata anche da Codex) con tetto di 190 h (≈ 8 giorni; valore proposto da Claude, sottoposto a Codex al giro FREEZE_R1)**, che lascia un margine del 15–25 %; P11 riprende alla
fine (circa l'8 gennaio se la campagna parte il 29–30 dicembre). Se il tetto scade prima della fine, i nulli incompleti lasciano i
contrasti «non calibrati» (nessuna conclusione forzata). **Come rispondere:** scrivi qui «D-L2-1: A, tetto 190 h» (o un altro
numero di ore, oppure B o C). Senza risposta la campagna non parte.

**Stato 28/12 20:20 — pronto a partire.** Protocolli L1+L2, codice della campagna, configurazione e semi sono **congelati**
(ACCETTO di Codex al giro FREEZE_R7; ricevute `docs/PROTOCOL_LOCAL_DQ_L1L2_FREEZE.json` e `docs/LOCAL_DQ_L14_CODE_FREEZE.json`).
Il cancello della campagna verifica tutte le impronte e manca solo il tetto. **Per far partire la campagna basta aggiungere in
fondo a questo file una riga che inizia con `D-L2-1:`** (per esempio `D-L2-1: A, tetto 190 h`): la sessione autonoma si riattiva
da sola, registra il tetto in `docs/LOCAL_DQ_L2_CAP_DECISION.json` e avvia la corsa (≈ 6–7 giorni, giorno e notte, scenari più
avversi per primi). Con C la campagna non parte e la sessione riattiva P11; con B serve prima un protocollo ridotto, rivisto
con Codex, e la campagna ridotta parte dopo il suo congelamento.

**Cosa faccio intanto (non dipende dalla scelta).** Percorso veloce dei pixel con prove di equivalenza, tarature (rumore, Joy,
livello di iniezione), confronto descrittivo con L0-A1, benchmark sul disegno intero e preventivo esatto; poi revisione di Codex
e congelamento di tutto tranne il tetto. Senza una tua risposta, dopo questi passi mi fermo (`FERMO_PER_DECISIONE`) senza
avviare la campagna. **Come rispondere:** scrivi in questo file «D-L2-1: A» (oppure B, C, o un tetto in ore).

**Nota 28/12 23:40.** Ancora nessuna risposta: la sessione resta in attesa (ricontrollo ogni 3 h). La macchina è ora occupata da
un lavoro esterno a BL (`~/multibanking_ms`, 13 processi): se scegli A, la campagna parte appena quel lavoro libera i core
(oppure dimmi qui se va avviata comunque in parallelo).

**Nota 29/12 05:40.** Ancora nessuna risposta. Il lavoro esterno `~/multibanking_ms` è terminato (carico 0,2, 14 GB disponibili):
con «D-L2-1: A, tetto 190 h» la campagna può partire subito.

D-L2-1: A, tetto 190 h (Gianluca in chat, 29/12 ~14:00: «ok va bene 6-7 giorni di macchina»; trascritto da Claude interattivo; 190 h = preventivo 150–164 h più il margine raccomandato)

**Registrata 29/12 14:04.** Tetto in `docs/LOCAL_DQ_L2_CAP_DECISION.json`; avvio accettato da Codex (AVVIO_L2_R1); campagna L2
partita alle 14:04 (unità `bl-l2-corsa`, scadenza del tetto ≈ 6/1 ore 00:04, fine attesa 4–5 gennaio). Nessuna decisione aperta.
D-L2-2: tetto 230 h (Gianluca in chat, 31/12 ~15:10: «ma aumentalo ti ho detto il tetto e fai ripartire il download»; trascritto da Claude interattivo; 230 h = proiezione al ritmo osservato ≈ 214 h più margine; sostituisce le 190 h di D-L2-1)

**Nota 02/01 05:35 (informativa, nessuna decisione bloccante).** Il download a 3 ore si è fermato di nuovo («FERMO after 20
passes», 05:29) con **148 432 record su 148 464 (152 GB)**: mancano sempre gli stessi 32 record di agosto 2014 (HARP 4455, 4466,
4469), il cui unico batch fallisce a ogni passata dal 31/12 (risposta `NoDataDirectory` di JSOC, probabilmente unità d'archivio
fuori linea). Non lo rilancio più: 32 su 148 464 (0,02 %), e le mappe a 3 ore non entrano in L1–L4. Se vuoi ritentare più avanti
basta la riga di rilancio in `reviews/DOWNLOAD_3H_20261228/DECISIONE_GIANLUCA.md` (salta i file già presenti). La campagna L2
prosegue (4 805/10 000 compiti, fine prevista ≈ 6/1 sera, sotto il tetto di 230 h).
