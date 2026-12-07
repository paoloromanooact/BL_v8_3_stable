# B1 — autorevisione di Claude del codice (7 dicembre 2026; Codex senza token)

Codice: `scripts/b1_polar_attribution.py`; bozza aggiornata §10; selftest 22/22 (`reviews/B1_SELFTEST_20261207.log`).

## Controllato
1. **Linearità e calcolo aggiunto.** Il funzionale della fascia è riportato all'indietro con la trasposta esatta dei passi di
   Crank–Nicolson (`sft_map_bipole_pilot._adjoint_step`, invariato) sullo stesso calendario delle corse in avanti, compresi i
   sottopassi di resto. Selftest: aggiunto = avanti a 4·10⁻¹⁵ con istanti ripetuti; un solo tratto = `SFT1D.evolve`; nel mondo
   sintetico avanti(tutto) − avanti(senza W) = avanti(solo W) a 2·10⁻¹⁴ sul profilo intero.
2. **Coorte sui soli metadati reali** (nessun campo, nessun tilt): W 303/286, comuni 1.077/1.017, come il censimento di Codex;
   t₀ dalla regola del §3 = fine del CR 2283; nessuna HARP di W con T_REC ≤ t₀; E_h trovata per 303/303.
3. **Mappa iniziale.** La sinottica non riempita del CR 2283 ha 12 righe Nord parziali sopra 79,7°; il CR 2275 è osservato per
   intero al Nord (riempimento possibile); il Sud del CR 2283 non ha pixel mancanti. Righe in sin λ ordinate dal Sud.
4. **Sorgenti.** Selezione e flussi bilanciati dal pilota (`ingredients`, invariato); patch a una sola polarità non iniettate
   con stato registrato; ripiego sul bipolo solo con M mancante e geometria valida; ricomparse fuori dal principale.
5. **Classi, bootstrap, mappa contro bipolo:** somme esatte delle classi = ΔB_W; bootstrap riproducibile col seme; i gruppi
   della tabella mappa/bipolo sommano al totale per ogni trasporto.
6. **Cancelli:** ricevuta (testo, tutti i moduli caricati, ingressi con SHA-256 incluse sinottiche e metadati, seme,
   approvazione, commit completo), albero pulito, cartella nuova; manifest dei file SHARP letti.

## Aperto (da decidere con l'utente o con Codex al rientro)
- Le scelte d'implementazione (a)–(h) del §10 della bozza.
- La tolleranza mappa/bipolo (0,03 G) resta una candidata: la tabella la riporta, non decide nulla nel bilancio principale.
- Tempi: B1 si esegue dopo la verifica SFT e il risultato BT (ordine del programma); la lettura di ~1.700 patch SHARP richiede
  circa 20–30 minuti, il trasporto pochi minuti.
