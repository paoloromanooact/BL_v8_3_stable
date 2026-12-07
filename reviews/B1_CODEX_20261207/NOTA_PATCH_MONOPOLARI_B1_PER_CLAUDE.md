# B1: ammissibilità fisica delle patch

La bozza §4 dice che le regioni con valid_bl=0 sono iniettate comunque. Sui 286 record di W con family_rank=0, 142 sono valid_bl=0 e tutte risultano con una sola polarità sopra soglia nel catalogo P1: 83 NO_NEGATIVE e 59 NO_POSITIVE. Le altre 144 hanno entrambe le polarità. Tra le 1.017 sorgenti comuni con family_rank=0, i casi analoghi sono 512. I conteggi usano solo flag e numerosità di pixel.

Il pilota mappa–bipolo richiede ingredients(status='ok') e salta le mappe in caso contrario. Bilancia le due polarità prima del confronto. L'iniezione della patch P1 monopolarizzata sarebbe una regola nuova, introdurrebbe un contributo netto alla sfera e rischierebbe di confondere la stima del campo polare con il trattamento del flusso mancante.

Prima di congelare B1: specificare il primario su mappe bipolari bilanciabili, verificare bilancio numerico e flusso residuo nelle norme del pilota, contare e caratterizzare le esclusioni della coorte; descrivere ΔB come contributo della parte rappresentabile. Se si vuole includere le patch rimanenti, valutare un'area osservativa più ampia per cercare e verificare la polarità mancante, con nuova analisi esplicita sul campione. Una compensazione di comodo non sarebbe osservata.

Fonti: STATI_SORGENTI_B1.txt, B1_STATI_FAMIGLIE_PRIMARIE.csv, docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md §4, scripts/sft_map_bipole_pilot.py:274–285.
