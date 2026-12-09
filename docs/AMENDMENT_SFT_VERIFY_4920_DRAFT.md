# Emendamento d'esecuzione della verifica SFT: la sola coppia 4920 con un modello in memoria alla volta (bozza)

Stato: **bozza**, 9 dicembre 2026, Claude (patch e collaudo di Codex dello stesso giorno, `reviews/SFT_4920_SERIAL_20261209/`).
Scritto prima di ogni misura della coppia 4920; le 47 coppie salvate non sono state aperte (solo i log operativi: picchi di
memoria e stati). Da congelare con il via di Gianluca.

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
- Picco alla scala della 4920: misurato su campo sintetico con la stessa geometria (`misura_picco_4920.py`,
  `PICCO_4920.json`): [VALORE DA INSERIRE prima del congelamento].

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

- Un processo, unità con MemoryMax = picco misurato + 2 GiB (arrotondato), MemorySwapMax 0; partenza solo con memoria
  disponibile ≥ MemoryMax. Con il desktop aperto.
- **Quando:** su richiesta di Gianluca anche di giorno (deviazione dichiarata dalle «notti esclusive» della voce 16: una sola
  coppia, nessun'altra corsa BL attiva). Se la memoria non basta, il lanciatore aspetta e riprova.
- Dopo il salvataggio: META ricomposto (48/48), riga di stato nel log della verifica, poi BT automatico
  (`lancia_bt.sh`); il risultato BT si committa prima del riepilogo SFT (ordine invariato).
