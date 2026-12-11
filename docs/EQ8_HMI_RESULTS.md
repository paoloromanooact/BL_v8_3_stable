# Equazione (8) — esito del confronto osservativo HMI

11 dicembre 2026. **Esito indeciso.** Sulle 312 celle rotazione–emisfero di 172 rotazioni, il contrasto ha il segno previsto dal quenching dinamico e l'intervallo comprende zero. Il guadagno predittivo nel confronto principale è dello 0,10% in errore quadratico medio. Il risultato riguarda l'efficienza delle regioni SHARP P1 rispetto al proxy magnetico di superficie costruito dalle sinottiche HMI, secondo il [protocollo congelato](PROTOCOL_EQ8_HMI.md) e la [ricevuta](PROTOCOL_EQ8_HMI_FREEZE.json).

## Misura e predizione fuori campione

Il contrasto è la variazione di efficienza dal 25º al 75º percentile di (dT/dt)² a parità di ampiezza, ciclo ed emisfero. Nel campione principale corrisponde a passare da circa 0,0055 a 0,0201 G/giorno in velocità assoluta. L'efficienza media a peso uguale per cella è 9,57 Mm. L'intervallo principale usa la calibrazione sui nulli sintetici. Gli intervalli delle sensibilità riusano il valore critico principale e sono descrittivi.

| Specifica | Celle | Contrasto (Mm) | Intervallo (Mm) | RMSE ampiezza (Mm) | RMSE dinamico (Mm) | Riduzione relativa MSE |
|---|---:|---:|---:|---:|---:|---:|
| Quadratica, 16 blocchi da 12 CR al massimo | 312 | −0,380 | [−1,294; +0,533] | 12,767 | 12,761 | 0,103% |
| Ampiezza cubica | 312 | −0,469 | [−1,547; +0,609] | 13,909 | 13,479 | 6,097% |
| Blocchi da 18 CR | 312 | −0,380 | [−1,294; +0,533] | 12,902 | 12,897 | 0,072% |
| Senza le ricomparse candidate P1e | 299 | −0,544 | [−1,567; +0,478] | 12,929 | 12,910 | 0,288% |

Un riconteggio indipendente ha riprodotto le 312 efficienze, il coefficiente col modello quadratico e gli errori predittivi dei modelli quadratico e cubico. Nel controllo descrittivo per blocco, la finestra che inizia alla CR 2280 contribuisce da sola più dell'intero guadagno netto del modello cubico. Le altre finestre insieme presentano un aumento dell'errore. Nel disegno principale una sola cella apporta circa il 25% della somma dei quadrati del regressore dinamico residuo dopo aver tolto ampiezza, ciclo ed emisfero; le prime cinque il 56%. Il contrasto resta quindi sensibile alle code della derivata. La verifica temporale è retrospettiva e usa i predittori magnetici osservati.

## Verifica sintetica

I sette scenari nulli hanno superato la verifica con 1000 repliche indipendenti per scenario. Il valore critico calibrato è 3,814. Sui nulli di verifica gli intervalli hanno escluso zero da 15 a 47 volte per 1000 e il criterio congiunto ha favorito erroneamente il dinamico da 5 a 15 volte per 1000. Nello scenario con salti di livello, i conteggi sono 33 e 12 per 1000. Le iniezioni più piccole (−0,25 nella scala unitaria dei generatori) sono state rilevate nel 90,0–99,3% delle repliche con effetto lineare nel tasso al quadrato in tutto l'intervallo. Questa potenza è condizionata alla forma iniettata, al rumore simulato e alla leva dei tassi più alti. Il protocollo non fissa un margine fisico di equivalenza, per cui l'esito lascia aperta anche la sufficienza della sola ampiezza.

Le [verifiche di robustezza successive](EQ8_HMI_ROBUSTNESS.md) documentano dipendenza del piccolo guadagno predittivo da un blocco e sensibilità alla fase e alle code.

## Riproduzione

Produrre prima la [serie magnetica HMI](EQ8_HMI_DESIGN.md#verifica-di-fattibilità-11-dicembre-2026). Il codice verifica le SHA-256 degli ingressi e della ricevuta prima di leggere le risposte osservate. Eseguire in una cartella di uscita nuova, così da preservare gli output precedenti.

```bash
mkdir -p results/EQ8_HMI/ANALYSIS
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_compare.py calibrate --out results/EQ8_HMI/ANALYSIS/CALIBRATION.json
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_compare.py observed --calibration results/EQ8_HMI/ANALYSIS/CALIBRATION.json --out results/EQ8_HMI/ANALYSIS/OBSERVED.json
```

| File locale | SHA-256 |
|---|---|
| `CALIBRATION.json` | `394888bb9001a07e0e820d0436404059107e02ff323aa520f3ca0a2da4b23b19` |
| `OBSERVED.json` | `8ad0d7f35eff2fd03dc5da0c65b4e0e63e7bb3bec2966a189be8c4ed74b49d12` |
| `EFFICIENCY_BY_CR.csv` | `d226b7052020769180704b6e981192969ad694f1d67e7c800d6e3d724c60e6d0` |
