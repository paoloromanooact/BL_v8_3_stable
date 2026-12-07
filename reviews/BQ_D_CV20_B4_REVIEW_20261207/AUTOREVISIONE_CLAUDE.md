# Autorevisione di Claude del lanciatore B4 a 20 blocchi (7 dicembre 2026)

Codex senza token: Gianluca ha chiesto a Claude di rivedere da solo. Controlli fatti sul codice di `scripts/bq_d_cv20_b4.py`
e di `bq_d_a3.evaluate_block` (non modificato):

1. Disegno: `L1.design(False)` come in A3 (2.485 record); 20 blocchi con `cv_blocks`/`cv_masks`, margine 11 CR, famiglie
   escluse; il codice si ferma se verifica minima/massima/totale non sono 7/218/2.485.
2. `evaluate_block` riceve il disegno di base e costruisce D1/D3 con `bayes_design`, come in A3. Controlli interni: budget
   di estrazioni ≤ 400 e ≤ catene × keep/thin (4 × 500 = 2.000), flussi di semi non sovrapposti.
3. Semi: 36_860_000 + 1000·(2·blocco + modello); ogni job usa seme..seme+3 e seme+10..seme+809, quindi spaziatura 1.000
   sufficiente; insieme dei 40 flussi verificato disgiunto (`--plan`). Fuori dalle altre zone del giorno.
4. Risposta sintetica L2: varianza della t4 = 2, scalata per √((ν−2)/ν) → varianza σ_i², la stessa scala del modello L2.
   Parametri veri dal fit L1 D3 osservato (dichiarato: verità L1 usata come L2). κ̂ ≈ 0,9997: Cholesky con 1e-12 di
   regolarizzazione. Riproducibile (`--plan`).
5. **Correzione fatta in autorevisione:** ogni job ricalcola la risposta; ora RESULT registra SHA della risposta e della
   maschera, e il riepilogo si ferma se i job hanno usato risposte diverse.
6. Riepilogo: coppia completa solo con D1 e D3 entrambi `established`; passaggio solo con 20/20.
7. Tempi attesi (da A3 e dal selftest della concordanza): Gibbs circa 0,1 s per iterazione → 4 × 3.300 ≈ 20–25 min;
   punteggio 10–17 s per estrazione con 184–218 record → 240 estrazioni ≈ 40–70 min. Tappa 1 (4 job in parallelo) ≈ 1–1,5 h.

Estensione di `scripts/bq_d_cv5_power.py` a `--blocks 20`: lo stato del modulo `_G["n_blocks"]` è fissato prima della
creazione del pool (i processi figli lo ereditano con fork); semi 36_841_000 + 1000k + r; la corsa a 5 blocchi in
esecuzione usa il codice del commit 895454e, caricato all'avvio.
