# Proxy magnetico HMI con le impronte delle regioni sorgente mascherate

11 dicembre 2026. **Il proxy mascherato supera il controllo di fattibilità sulle celle utilizzabili.** Conserva 292 delle 312 celle del primo confronto ma perde le finestre più influenti del Sud intorno alle CR 2284–2285. Il pilota riguarda il predittore magnetico e non stima l'effetto della derivata sull'efficienza. [Protocollo congelato](PROTOCOL_EQ8_HMI_MASK.md) · [Ricevuta finale](PROTOCOL_EQ8_HMI_MASK_A2_FREEZE.json)

## Definizione e riconteggio dell'efficienza

La [nota di aprile](sharp_bl_diagnostics.pdf) fissa la sorgente nell'equazione (9), Σ Φᵢ dᵢ cos λᵢ sin αᵢ Hᵢ, e l'efficienza nell'equazione (13), la stessa somma divisa per Σ Φᵢ. Nel test si usa la convenzione di Joy per il tilt e il fattore Hale, compreso H = −1 nelle regioni anti-Hale. Il [catalogo P1](../results/P1/P1_SBL_CATALOG_BY_HARP.csv) mantiene le misure di ogni regione. Un ricalcolo indipendente a partire da flusso, separazione, latitudine, tilt e fattore Hale ha riprodotto le 312 efficienze del primo test, con differenza massima 1,1 × 10⁻¹⁴ Mm. Sono state usate le rotazioni di Carrington e risultati per emisfero, dato il supporto temporale delle sinottiche. Per questo test T e la sua derivata vengono dalle immagini magnetiche HMI.

Le impronte dei 2485 primari del campione S, comprese quelle nelle rotazioni adiacenti necessarie alla derivata, sono mascherate **soltanto nella sinottica che fornisce T**. La risposta conserva tutte le regioni del campione di efficienza. Il proxy senza maschera riproduce ampiezza e derivata già usate nel [primo confronto](EQ8_HMI_RESULTS.md).

## Fattibilità e limiti

Restano disponibili 292/312 celle (93,6%) per tutti i controlli. La quota mediana di area conservata nella fascia magnetica è 92,9%. In questi casi va da 82,0% a poco meno del 100%. Le maschere di controllo hanno la stessa area geometrica della maschera reale in tutti i 440 campi rotazione–emisfero che hanno una mappa. La differenza fra i controlli è la longitudine delle aree rimosse.

| Ciclo ed emisfero | Celle | Spearman derivata mascherata vs integrale | Stesso segno | Rapporto tra velocità mediane in valore assoluto | Spearman per le maschere spostate |
|---|---:|---:|---:|---:|---:|
| 24 N | 93 | 0,965 | 91,4% | 0,893 | 0,935–0,969 |
| 24 S | 65 | 0,987 | 98,5% | 0,763 | 0,963–0,984 |
| 25 N | 72 | 0,894 | 86,1% | 1,062 | 0,795–0,938 |
| 25 S | 62 | 0,873 | 90,3% | 0,861 | 0,814–0,937 |

Le finestre a 7 CR del Sud intorno alle CR 2284–2285 attraversano mappe che restano sotto la soglia d'area. Per esempio, a CR 2286 rimane il 76,2% della fascia e a CR 2287 il 73,5%. Il tasso mascherato manca da CR 2283 a 2288, dove il test iniziale aveva alcune delle celle più influenti. Il confronto futuro del modello di ampiezza con quello dinamico dovrà usare esattamente lo stesso campione comune per la sinottica integrale, la maschera reale e le maschere spostate. Il nuovo controllo può verificare un risultato sulle celle rimanenti. Non chiarisce direttamente l'episodio escluso e non rende il predittore statisticamente indipendente dal campione usato per la risposta.

Il [confronto fra le efficienze della nota](EQ8_HMI_SOURCES_RESULTS.md) usa ora il campione comune per la sinottica integrale e tutte le maschere.

## Riproduzione

Le due correzioni tecniche [A1](PROTOCOL_EQ8_HMI_MASK_A1.md) e [A2](PROTOCOL_EQ8_HMI_MASK_A2.md) riguardano il controllo del nome della colonna e il salvataggio dei valori mancanti nel JSON. Il resoconto è stato ricalcolato dal CSV completo dell'estrazione. Un secondo conteggio ha riprodotto le aree, il numero di celle e l'accordo di segno. Per ripetere l'estrazione e ottenere insieme il JSON, con accesso alle mappe e alle bitmap:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_mask.py run --out results/EQ8_HMI/MASK
```

| File locale | SHA-256 |
|---|---|
| `MASKED_ACTIVITY.csv` | `b051da33a86e0f9104fab499e95006999d99259f869bbdc344ea01864ac78956` |
| `MASK_FEASIBILITY.json` | `e4cde07564699d97be7af74208dc327ed2b859a118ec48047a6a9dc09aa21560` |
