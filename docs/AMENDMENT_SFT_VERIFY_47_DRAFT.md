# Piano di riserva: verifica SFT e BT su 47 coppie (bozza, da usare SOLO se la 4920 fallisce per motivi tecnici)

Stato: **bozza di riserva**, 9 dicembre 2026, Claude, scritta mentre la coppia 4920 gira sotto l'emendamento
`docs/AMENDMENT_SFT_VERIFY_4920.md` (congelato e81fbcd), **prima di qualunque esito** della verifica e di BT. Si congela
solo se lo script dell'emendamento classifica la 4920 come «fallimento tecnico» (§5 dell'emendamento) o se l'unità viene
fermata dal limite di memoria; altrimenti si archivia senza uso. Proposta di Codex del 9/12.

## 1. Esclusione

- **Esclusa: la sola coppia 4920**, per ragioni di sole risorse (memoria), documentate prima di ogni misura: stima 15.119 MB
  oltre il tetto della voce 16 del registro; tentativo unico con la variante seriale sotto l'emendamento; esito tecnico
  registrato in `reviews/SFT_VERIFY_4920_DIAGNOSI/ESITO_TECNICO.json` (solo tipo e stato, o la causa dell'interruzione).
- Nessuna sostituzione con un'altra coppia, nessun nuovo tentativo con altri limiti.
- Le 47 coppie salvate restano quelle del registro, con la loro provenienza; il loro contenuto non è stato aperto.

## 2. Che cosa cambia nei cancelli (codice da modificare solo dopo il congelamento di questo testo)

- **Riepilogo della verifica:** META ricomposto con `assemble` originale sulle 47 coppie, con `status = "complete_47"` e
  `excluded = [4920]` più il riferimento a questo testo congelato (SHA-256). Il preflight originale resta valido per le 47.
- **BT (`scripts/bt_hmi_verify.py`):** oggi richiede `pairs_done = 48` e righe raw = le 48 HARP autorizzate
  (righe 79–80 e 125–126). Versione per questo piano: accetta `complete_47` solo se `excluded = [4920]`, l'impronta di questo
  testo congelato corrisponde e le righe raw sono esattamente le 47 HARP autorizzate meno la 4920. Il codice BT è nella
  ricevuta BT: serve un emendamento di BT con la nuova impronta del codice, senza toccare modelli, punteggi, semi e regole.
- **Riepilogo SFT (`lancia_riepilogo_sft.sh`):** invariato nell'ordine: parte solo dopo il commit del risultato BT sulla
  stessa MAIN.csv a 47 coppie.

## 3. Conseguenze dichiarate

- Le verità e le soglie di BT restano quelle congelate; il campione passa da 48 a 47 coppie (una meno, la più grande per
  dominio). Si riporta nella lettura di BT, con il possibile effetto sulla rappresentatività delle regioni grandi.
- La lettura dei risultati SFT e BT dichiara l'esclusione in apertura.

## 4. Ordine

Esito tecnico della 4920 → congelamento di questo testo (via di Gianluca) → modifica minima dei cancelli BT e riepilogo
con emendamento BT (via di Gianluca) → BT su 47 → commit → riepilogo SFT.
