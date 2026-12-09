# B1: procedura di congelamento di giovedì 10 dicembre (dopo il via di Gianluca)

1. Albero tracciato pulito (commit del log del collaudo B4 e dei prodotti della notte).
2. Testo congelato: `git mv docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION.md`;
   nel titolo «(BOZZA, non congelata)» → «(congelato il 10 dicembre 2026)», e una riga di stato con il via di Gianluca.
3. `cp reviews/B1_FREEZE_PACKAGE_20261210/SEED_REGISTRY_ADDENDUM_20261210_B1.md docs/`.
4. Commit di congelamento (testo e addendum): è il `freeze_commit`.
5. `.venv/bin/python reviews/B1_FREEZE_PACKAGE_20261210/scrivi_ricevuta_b1.py <SHA del punto 4> "<via di Gianluca>"`
   (selftest 29/29 prima di scrivere; cancello di B1 senza problemi a git spento); commit della ricevuta; push.
6. Corsa: automatica (`bl-prog-b1`, controlla ogni 10 minuti fino alle 17:00), una sola, in `reviews/B1_OBSERVED_20261210/`.
   Esito 3 = prodotti conservati ma risultato principale non valido (linearità o convergenza).
