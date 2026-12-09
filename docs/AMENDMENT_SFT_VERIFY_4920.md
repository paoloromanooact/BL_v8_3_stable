# Emendamento d'esecuzione della verifica SFT: la sola coppia 4920 con un modello in memoria alla volta

Stato: **definitivo**, 9 dicembre 2026, Claude (patch e collaudo di Codex dello stesso giorno, `reviews/SFT_4920_SERIAL_20261209/`;
revisione di Codex sul collaudo; un solo lanciatore attivo). Scritto prima di ogni misura della coppia 4920; le 47 coppie
salvate non sono state aperte (solo i log operativi: picchi di memoria e stati). Congelato con il via di Gianluca.

## 1. Perché

La coppia 4920 (1,36 milioni di celle, il 50 % in più della seconda) ha un fabbisogno stimato di 15.119 MB e reale atteso di
15,1–15,6 GB (rapporto picco/stima 0,94–1,03 sulle coppie grandi), oltre il tetto di 14 GiB per processo della voce 16 del
registro e oltre la memoria disponibile con il desktop aperto (circa 14–15 GiB). Il runner congelato tiene in memoria insieme
tutti i campi dei modelli e i fattori dei solutori. Senza la 4920 la verifica non arriva a 48/48 e BT non può partire.

## 2. Che cosa cambia (solo per la 4920)

- Codice: `reviews/SFT_4920_SERIAL_20261209/sft_observed_dev_run_serial.py` = `scripts/sft_observed_dev_run.py` della ricevuta
  con la patch `4920_serial.patch` (SHA-256 51c6ac78…): libera i fattori del riquadro largo e di quello stretto dopo l'uso;
  calcola, misura e rilascia un modello alla volta (persistenza, rotazione, trasporti) invece di accumularli. Griglia,
  trasporti, deposizione, passi, misure e configurazione sono gli stessi (stessa impronta di configurazione).
- Equivalenza numerica (Codex, 9/12): su due coppie sintetiche i 670 campi per coppia, sui tre tipi di campo, compresi bordo
  e stati, sono identici al runner congelato; prova al bordo con picco 1.226 → 926 MiB e diagnostica bit per bit uguale.
- Picco alla scala della 4920: misurato su campo sintetico con la stessa geometria (796 × 1.710 celle, intervallo 2,79
  giorni, stessi margini; `misura_picco_4920.py`, `PICCO_4920.json`), un tipo di campo: prova al bordo 3,60 GiB (20 minuti),
  rotazione 3,60 GiB, quattro trasporti uno alla volta 3,60 GiB (7–10 minuti ciascuno; 54 minuti in tutto); **picco complessivo 3,60 GiB**
  (RSS del processo, in un'unità con MemoryMax 12 GiB: memoria reale, non virtuale). La prova completa di Codex con mappe sintetiche
  di forma reale e tutti i tipi di campo ha registrato 3,37 GiB di RSS fino a tutti i trasporti raw prima di un errore
  dovuto al limite di memoria **virtuale** (RLIMIT_AS 7 GiB), che non misura la RAM; il limite del lancio è sulla RAM contro circa 14,5 GiB attesi per il
  runner congelato. La coppia reale ripete la procedura per i tre tipi di campo, uno dopo l'altro, più lettura delle mappe e
  misure: durata attesa circa 3 ore.

## 3. Provenienza

- Il codice congelato, la ricevuta del registro e le 47 coppie salvate non cambiano: il cancello esegue prima il preflight
  originale (codice, ricevuta, campione, provenienza delle 47 coppie).
- La coppia 4920 porta la propria provenienza: `ident` = identità della verifica **più** il blocco `amendment_4920` (SHA-256
  di questo testo congelato, della patch e del modulo seriale). Nessuna delle 47 ricevute viene modificata.
- Il META della verifica si ricompone con la funzione `assemble` originale e riporta lo stesso blocco `amendment_4920`; BT
  verifica il META completo (48 coppie, impronta della ricevuta del registro, MAIN.csv) come previsto.
- Conseguenza dichiarata: il preflight originale, rilanciato dopo, rifiuterebbe la 4920 (provenienza diversa); la verifica è
  però completa e non va più rilanciata.

## 4. Esecuzione

- Un processo, unità con **MemoryMax 8 GiB** (oltre il doppio del picco misurato, per coprire tre tipi di campo, lettura e
  misure), MemorySwapMax 0; partenza solo con memoria disponibile ≥ 8 GiB (con il desktop aperto sono circa 13–14 GiB). Con il desktop aperto. Un solo tentativo, un solo lanciatore attivo
  (`reviews/SFT_VERIFY_TOOLS_20261207/lancia_4920_emendamento.sh`; il timer del runner congelato è fermato).
- **Quando:** su richiesta di Gianluca anche di giorno (deviazione dichiarata dalle «notti esclusive» della voce 16: una sola
  coppia, nessun'altra corsa BL attiva). Se la memoria non basta, il lanciatore aspetta e riprova.
- Dopo il salvataggio: META ricomposto (48/48), riga di stato nel log della verifica, poi BT automatico
  (`lancia_bt.sh`); il risultato BT si committa prima del riepilogo SFT (ordine invariato).

## 5. Se il tentativo fallisce (fissato prima)

Un solo tentativo. Lo script legge solo i campi `kind` e `status` del record della 4920 e lo classifica così, prima di
ricomporre il META o di avviare BT (Codex, 9/12):
- **corsa eseguita:** ci sono i tre tipi di campo e ognuno ha uno stato che BT accetta (`ok`, `not_evaluable`,
  `balance_unavailable`, `deposition_out_of_range`). Uno stato non `ok` è un esito come per le altre 47 coppie (BT lo conta
  fra le coppie non valutabili): si ricompone il 48/48 e parte BT;
- **fallimento tecnico:** processo fermato dal limite di memoria o caduto, nessun record, un tipo mancante o uno stato fuori
  da quell'elenco (per esempio `grid_misaligned`): niente 48/48 e niente BT; il record va in
  `reviews/SFT_VERIFY_4920_DIAGNOSI/` con la diagnosi e le 47 coppie restano intatte. Non si ritenta con altri limiti: si
  passa a BT sulle 47 coppie con un'esclusione formale della 4920 e l'aggiornamento dei cancelli di BT e del riepilogo SFT,
  scritti e congelati **prima** di leggere qualunque esito (proposta di Codex del 9/12), motivati dalle sole risorse.
