# Equazione (8) — potenza del test HMI sulla forma dinamica

Il confronto osservativo resta **senza supporto per adottare la forma (2)** per l’efficienza in flusso. Il fit della forma (2) porta a = b = 0 con entrambi i proxy, quindi il rapporto τ = √(b/a) è indeterminato. La forma (2) resta un’ipotesi fisica da testare.

Il [protocollo congelato](PROTOCOL_EQ8_HMI_POWER.md) usa 279 celle di 167 rotazioni e 16 blocchi di verifica. La forma (2) deve migliorare la somma degli errori quadrati fuori blocco contro la forma (1) e contro l’ampiezza ritardata, anche omettendo a turno ciascun blocco dalla valutazione. Calibriamo il guadagno minimo su tre riferimenti privi del termine dinamico. Le soglie sul guadagno frazionario sono 9,11 × 10⁻¹³ per il proxy mascherato, primario, e 2,60 × 10⁻¹² per l’integrale. Sono entrambe prossime alla precisione numerica dei pareggi.

| Proxy | RMSE forma (1), Mm | RMSE forma (2), Mm | RMSE ritardo, Mm | Guadagno minimo | ΔBIC nominale (2) − (1) |
|---|---:|---:|---:|---:|---:|
| Mascherato | 12,45793 | 12,45793 | 12,54249 | 0,000% | 5,63 |
| Integrale | 12,45793 | 12,46063 | 12,54431 | -0,053% | 5,63 |

Il BIC nominale attribuisce alla forma (2) un parametro in più a parità di residuo in stima. È un confronto descrittivo sotto l’ipotesi di errori gaussiani indipendenti. La struttura temporale e il bordo dei coefficienti motivano la decisione basata sui blocchi e sulle simulazioni.

## Falsi positivi e potenza

Nelle prime tre righe si riporta la frequenza dei falsi positivi. Nelle righe dinamiche si riporta la potenza. Ogni frequenza viene da 200 repliche di verifica distinte dalle repliche di calibrazione. Gli intervalli Wilson al 95% descrivono l’incertezza Monte Carlo. L’intensità dinamica è la riduzione relativa di efficienza dal primo al terzo quartile di |dT/dt| a T mediano, senza il rumore della risposta.

| Scenario | Mascherato | Integrale |
|---|---:|---:|
| Efficienza piatta | 4,0% [2,0%; 7,7%] | 5,0% [2,7%; 9,0%] |
| Sola ampiezza | 5,0% [2,7%; 9,0%] | 4,0% [2,0%; 7,7%] |
| Ampiezza ritardata di 3 CR | 3,0% [1,4%; 6,4%] | 7,0% [4,2%; 11,4%] |
| Soppressione dinamica del 2,5% | 5,0% [2,7%; 9,0%] | 7,5% [4,6%; 12,0%] |
| Soppressione dinamica del 5% | 8,0% [5,0%; 12,6%] | 10,0% [6,6%; 14,9%] |
| Soppressione dinamica del 10% | 17,0% [12,4%; 22,8%] | 18,5% [13,7%; 24,5%] |
| Soppressione dinamica del 20% | 35,0% [28,7%; 41,8%] | 39,5% [33,0%; 46,4%] |
| Soppressione dinamica del 30% | 52,0% [45,1%; 58,8%] | 55,0% [48,1%; 61,7%] |

Per il mascherato, nessun livello provato raggiunge l’80%. Per l’integrale, nessun livello provato raggiunge l’80%. Questi livelli descrivono la sensibilità in scenari specifici e non sono limiti di confidenza sull’effetto solare.

Come controllo numerico dopo l’esecuzione, imponendo un guadagno frazionario superiore a 10⁻¹⁰ i falsi positivi scendono a 0,5–2,0% nel mascherato e a 2,5–4,5% nell’integrale. Le frequenze di rilevamento a soppressione del 30% restano 52% e 55%. Anche con questa tolleranza il fit osservativo non supera il criterio in nessuno dei due proxy.

## Recupero simulato di τ

Questi risultati riguardano il proxy primario. I quantili 10%, 50% e 90% descrivono i soli fit con a e b sopra il bordo numerico. Valori grandi possono derivare da coefficienti d’ampiezza prossimi a zero. Il valore vero varia fra scenari perché è impostata la riduzione d’efficienza.

| Scenario | τ simulato, giorni | a sopra il bordo | τ calcolabile | Quantili di τ, giorni |
|---|---:|---:|---:|---:|
| Soppressione dinamica del 2,5% | 174 | 168/200 | 103/200 | 104/240/628 |
| Soppressione dinamica del 5% | 250 | 167/200 | 119/200 | 110/265/688 |
| Soppressione dinamica del 10% | 364 | 165/200 | 145/200 | 132/312/778 |
| Soppressione dinamica del 20% | 549 | 158/200 | 154/200 | 216/403/965 |
| Soppressione dinamica del 30% | 724 | 156/200 | 156/200 | 297/508/1290 |

La calibrazione conserva la struttura dei residui entro ciascun blocco e tiene fissi i predittori HMI misurati. Il confronto fra proxy rappresenta una sensibilità alle maschere, con misure correlate. La potenza è condizionata alla forma della risposta simulata, alla variabilità residua di questo campione e ai predittori disponibili. L’incertezza di misura di T e della derivata richiede una calibrazione distinta, sostenuta da un proxy magnetico indipendente o da misure ripetute.

## Riproduzione

Sono stati riprodotti gli RMSE fuori blocco del confronto fisico originale e riconteggiate le 4.394 repliche. Il [riepilogo](../results/EQ8_HMI/POWER/POWER_RESULTS.json), le [repliche](../results/EQ8_HMI/POWER/POWER_REPLICATES.csv) e la [ricevuta](../results/EQ8_HMI/POWER/POWER_FREEZE.json) riportano i risultati e le impronte delle fonti. Per ripetere il calcolo dalla cartella principale usando una destinazione nuova:

```bash
mkdir /tmp/eq8_power_recheck
cp results/EQ8_HMI/POWER/POWER_FREEZE.json /tmp/eq8_power_recheck/
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B \
  scripts/eq8_hmi_power.py run --out /tmp/eq8_power_recheck
```
