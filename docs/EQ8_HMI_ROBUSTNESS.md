# Equazione (8) — robustezza sui dati HMI

11 dicembre 2026. **Il contrasto resta negativo, ma il vantaggio predittivo dinamico non si ripete fra blocchi, fasi e sensibilità alle code.** Le verifiche sono descrittive sulle osservazioni del [primo confronto](EQ8_HMI_RESULTS.md) e seguono il [protocollo di robustezza](PROTOCOL_EQ8_HMI_ROBUSTNESS.md) e la [ricevuta](PROTOCOL_EQ8_HMI_ROBUSTNESS_FREEZE.json).

## Blocchi e celle influenti

Eliminando ogni volta un intero blocco dal fit, il contrasto varia da −0,454 a −0,270 Mm in 16 stime. Sul punteggio fuori campione il dinamico è migliore in otto blocchi e peggiore negli altri otto. Il vantaggio complessivo era dello 0,10%. Se si omette dal solo punteggio il blocco CR 2280–2291, senza rifare le previsioni, l'errore quadratico medio del dinamico è invece più alto dello 0,81% sulle celle rimanenti. Limitando la velocità al 95º percentile (0,0465 G/giorno) e mantenendo tutte le celle, il contrasto è −0,439 Mm [−3,179; +2,300] e l'errore dinamico è più alto dell'1,61%.

Le cinque celle più influenti sono tutte nel Sud del ciclo 25 e sommano il 55,9% della leva parziale del regressore dinamico. La fascia 0–40° S ha copertura finita completa in tutte le mappe delle cinque finestre. L'ampiezza magnetica è stata ricontata direttamente nei pixel e concorda con quella usata nel test. Nelle finestre sovrapposte di CR 2284 e 2285, per esempio, il proxy cresce da 7,51 G alla CR 2281 a 24,07 G alla CR 2287. Il controllo esclude un buco nella fascia usata come spiegazione di quel picco della derivata. Le due celle descrivono in parte lo stesso episodio.

| CR Sud | Quota di leva | Derivata (G/giorno) | HARP con più flusso (quota) | HARP con maggior contributo assoluto alla sorgente (quota) |
|---|---:|---:|---|---|
| 2284 | 25,2% | +0,1022 | 11192 (40,7%) | 11237 (52,8%) |
| 2285 | 16,9% | +0,0988 | 11297 (27,1%) | 11329 (26,5%) |
| 2288 | 5,7% | −0,0017 | 11786 (65,1%) | 11786 (66,6%) |
| 2292 | 4,7% | −0,0766 | 12456 (36,1%) | 12456 (35,0%) |
| 2283 | 3,4% | +0,0663 | 11079 (59,9%) | 11079 (55,5%) |

Il maggior settore longitudinale di 30° pesa al massimo il 30,7% del proxy in una delle mappe ricontate. È una misura di concentrazione spaziale del campo sopra soglia. Il ricontrollo non identifica la causa fisica della concentrazione né garantisce indipendenza fra il proxy sinottico e la sorgente SHARP.

## Ampiezza confrontabile in crescita e declino

L'intersezione dei supporti delle tre finestre conserva 282 celle su 163 rotazioni. Tutti i contrasti hanno segno negativo e tutti gli intervalli descrittivi includono zero. Il guadagno fuori campione sul campione comune aggregato resta sotto l'1%. Dentro le singole fasi, cinque confronti su sei peggiorano con la derivata. Il guadagno nel declino con 9 CR è isolato rispetto alle altre due finestre. I contrasti rappresentano le distanze interquartili specifiche di ciascun campione e non equivalgono a una stessa variazione assoluta di velocità.

| Finestra | Fase | Celle | Contrasto (Mm) | Intervallo descrittivo (Mm) | Guadagno relativo MSE |
|---|---|---:|---:|---:|---:|
| 5 CR | Insieme | 282 | −0,940 | [−2,811; +0,932] | +0,51% |
| 5 CR | Crescita | 138 | −0,633 | [−1,947; +0,682] | −0,75% |
| 5 CR | Declino | 144 | −1,632 | [−5,839; +2,575] | −3,02% |
| 7 CR | Insieme | 282 | −0,526 | [−1,592; +0,540] | +0,35% |
| 7 CR | Crescita | 143 | −0,291 | [−1,423; +0,840] | −6,66% |
| 7 CR | Declino | 139 | −0,861 | [−3,395; +1,672] | −1,12% |
| 9 CR | Insieme | 282 | −0,388 | [−1,286; +0,509] | +0,62% |
| 9 CR | Crescita | 144 | −0,043 | [−2,061; +1,974] | −12,00% |
| 9 CR | Declino | 138 | −0,374 | [−1,704; +0,956] | +3,43% |

L'esito dell'equazione (8) rimane indeciso. I controlli chiariscono la differenza fra un segno negativo che ricorre nelle stime e la capacità del termine dinamico di migliorare la previsione su episodi distinti. Una verifica su input magnetici maggiormente indipendenti dalla sorgente SHARP richiede un protocollo proprio.

Il [pilota a settori complementari](EQ8_HMI_SPLIT_RESULTS.md) ha verificato la fattibilità di misurare il proxy su longitudini separate.

## Riproduzione

Dopo aver prodotto gli output del confronto principale, eseguire il codice seguente in una copia con accesso alle mappe. L'output contiene gli errori per ciascun blocco, gli intervalli di ampiezza comuni, le distanze interquartili delle velocità, le quote delle regioni e le impronte delle singole FITS. Due esecuzioni hanno prodotto JSON identici e la somma degli errori per blocco ha ricostruito gli RMSE del primo confronto.

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_robustness.py run --out results/EQ8_HMI/ANALYSIS/ROBUSTNESS.json
```

SHA-256 del JSON `4bf948dc9856ae6398e4c8b38099fc0e51ec0644242abff89d63bfc6056c4658`.
