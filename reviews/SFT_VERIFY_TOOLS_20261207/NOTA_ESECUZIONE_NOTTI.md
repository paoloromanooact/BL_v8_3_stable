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
