# Verifica SFT — esecuzione automatica sulle notti (nota di esecuzione, 7 dicembre 2026, Claude da solo)

Scritta prima di qualunque misura delle 48 coppie, solo da vincoli di risorse; il testo del registro congelato non cambia.

1. **Memoria disponibile all'avvio.** La voce 16 del registro chiede ≥ 30 GiB disponibili: su questa macchina (31 GiB in tutto,
   con desktop e GitLab attivi; 10,9 GiB disponibili alle 16:10 del 7/12 con B4 in corso) la condizione non si può mai
   soddisfare e la corsa non partirebbe. Soglia effettiva: **≥ 16 GiB** = budget complessivo di 14 GiB sui picchi stimati
   (`NOTA_ESECUZIONE_MEMORIA.md`) + 2 GiB di margine. Restano MemoryMax 30 GiB e MemorySwapMax 0 sull'unità: una coppia uccisa
   non salva nulla ed è rifatta la notte dopo (runner riprendibile).
2. **Ogni sera alle 18:00** il timer `bl-sft-verify-nightly` avvia il lanciatore finché il log non riporta `"status": "complete"`
   (solo lo stato del runner, nessun risultato). Il lanciatore attende fino alle 21:00, controllando ogni 5 minuti, albero
   tracciato pulito, nessun'altra unità `bl-*` attiva (notte esclusiva) e memoria sufficiente; altrimenti rinuncia e riprova la
   sera dopo. Scadenza delle coppie alle 09:00 (runner).
3. Le notti restano esclusive: le altre corse lunghe (B4, potenza, fit) partono di giorno e si fermano entro le 17:40.
4. **Aggiornamento del 7/12 alle 18:30 (prima di ogni misura delle 48 coppie: nessuna coppia era partita).** Con B4 finito
   e il desktop aperto la memoria disponibile era 14,8 GiB, sotto i 16 del punto 1: la notte sarebbe andata persa. Nuova
   regola, solo di risorse: si parte con **≥ 14 GiB disponibili** e il budget complessivo sui picchi stimati è
   **min(14, disponibile − 2) GiB**, arrotondato per difetto al mezzo GiB, così restano sempre 2 GiB di margine. Una coppia
   stimata oltre il budget non parte (`skip_memory` nel log) e si rifà una notte con più memoria; il massimo dello sviluppo è
   12,4 GiB. MemoryMax 30 GiB e MemorySwapMax 0 invariati. Il lanciatore in attesa è stato fermato (non aveva avviato nulla)
   e riavviato con la nuova regola.
5. **Coppia 4920, esecuzione isolata (9/12, prima di ogni misura di quella coppia; le altre 47 non sono state aperte).** La
   stima del runner è 15.119 MB, oltre il tetto di 14 GiB per processo della voce 16 del registro: con le regole precedenti
   non parte mai e la verifica non può completarsi (BT aspetta 48 coppie). Fabbisogno controllato sui soli log operativi
   (picchi `rss` di `progress.log`) e sulle impronte del campione: per le coppie grandi il picco reale è 0,94–1,03 volte la
   stima (10.569 MB contro 10.270 per la più grande fatta), quindi atteso 15,1–15,6 GB; durata attesa 3–3,5 ore (8.011 s per
   0,91 milioni di celle contro 1,36). **Deviazione dichiarata, solo di risorse:** un processo, budget 16 GiB, partenza solo
   con almeno 18 GiB disponibili (circa 2,5 GiB di margine), stessa scadenza alle 9:00, stessa configurazione, ricevuta,
   campione e input (il runner rifiuta la ripresa altrimenti). Lanciatore `lancia_coppia_isolata_sft.sh`, timer
   `bl-sft-verify-isolata` alle 18:00 al posto di quello notturno, finché la verifica non è completa; poi BT da solo.
6. **Limite sull'unità (Codex, 9/12):** il budget del runner decide solo se la coppia parte; per isolarla davvero l'unità
   `bl-sft-verify-isolata` ha **MemoryMax 17 GiB** (picco atteso circa 14,5 GiB) e MemorySwapMax 0: se la coppia supera il
   limite viene fermata solo lei (nessun salvataggio, ripresa la sera dopo), senza toccare il resto della macchina. La memoria
   disponibile si rimisura all'avvio (riportata nel log) dopo la chiusura delle applicazioni. Ordine invariato: verifica
   completa → BT automatico → commit del risultato BT → riepilogo SFT.
