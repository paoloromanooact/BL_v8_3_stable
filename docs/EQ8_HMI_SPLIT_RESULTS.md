# Pilota HMI a settori complementari — esito

11 dicembre 2026. **Il pilota non supera i criteri di fattibilità.** Dividere le sinottiche in settori A e B evita di riusare direttamente le stesse impronte nella stessa rotazione, ma lascia poche HARP per misurare entrambe le efficienze e produce derivate poco concordi. Le simulazioni con τ noto e il fit osservativo di τ non sono stati avviati con questo disegno. [Protocollo congelato](PROTOCOL_EQ8_HMI_SPLIT.md) · [Ricevuta](PROTOCOL_EQ8_HMI_SPLIT_FREEZE.json)

## Quante celle reggono lo scambio

Delle 2485 regioni S, 1411 sono attribuibili a un singolo braccio. Delle altre, 814 hanno un'impronta che attraversa un bordo del core, 249 un centroide nel margine, 8 un passaggio centrale attribuibile a un'altra rotazione e 3 appartengono a famiglie candidate presenti in entrambi i bracci. Sulle 312 celle iniziali con ciclo concorde e derivata nei due bracci, restano **44 celle su 37 rotazioni** con almeno tre HARP in ciascun braccio. Il criterio operativo richiedeva 80 celle. Il Sud del ciclo 25 resta a 7 celle rispetto alle 10 richieste per ogni gruppo.

| Ciclo ed emisfero | Celle prima del requisito per braccio | Spearman fra derivate A e B | Celle dopo il requisito | Spearman fra derivate A e B dopo il requisito |
|---|---:|---:|---:|---:|
| 24 N | 93 | +0,18 | 11 | +0,05 |
| 24 S | 72 | +0,42 | 13 | +0,63 |
| 25 N | 72 | −0,27 | 13 | −0,42 |
| 25 S | 75 | +0,39 | 7 | +0,36 |

Sulle 44 celle utilizzabili, la correlazione aggregata delle derivate, centrate per ciclo ed emisfero, è **+0,11** rispetto alla soglia operativa +0,60. I due bracci concordano nel segno in 19 celle su 44. Fra i 12 casi con velocità assoluta almeno mediana in entrambi i bracci concordano in 6 su 12, rispetto al requisito del 70%. L'accordo è debole anche prima della selezione SHARP in alcuni gruppi, quindi il problema riguarda sia il numero di regioni sia la rappresentatività del tasso misurato su metà delle longitudini.

## Episodio del Sud ad alta leva

Fra le CR 2281 e 2287 il proxy magnetico grezzo cresce da 8,05 a 25,49 G in A e da 7,21 a 24,47 G in B. Alla CR 2284 la derivata smussata è +0,097 G/giorno in A e +0,114 in B. Alla CR 2285 è rispettivamente +0,086 e +0,119. La crescita intensa si osserva quindi anche in dati a longitudini separate. Tuttavia, in 2284 rimangono rispettivamente 1 e 2 HARP e in 2285 rimangono 2 e 2 HARP. Nessuna delle due celle raggiunge tre regioni per braccio. Fra CR 2283 e 2288 solo la CR 2283 soddisfa il requisito in entrambi i bracci.

Questi risultati riguardano il disegno geografico a settori complementari. L'esito del [confronto originale dell'equazione (8)](EQ8_HMI_RESULTS.md) resta indeciso. Un possibile disegno da verificare separatamente misura il proxy magnetico sulla maggiore parte della sinottica e maschera solo le impronte delle regioni SHARP che entrano nella risposta. Prima di stimare τ quel disegno deve mostrare, con maschere di controllo comparabili, che sottrarre le regioni dalla mappa non crea da solo una relazione fra derivata ed efficienza.

Il [pilota con maschere delle regioni sorgente](EQ8_HMI_MASK_RESULTS.md) documenta la verifica dell'alternativa.

## Riproduzione

Il riconteggio indipendente ha riprodotto i conteggi delle 2485 attribuzioni, la disponibilità per ciclo ed emisfero e otto medie di mappa a CR 2284–2285. Il passaggio centrale stimato dai tempi è coerente con le finestre sinottiche per i 37 record attribuiti a un braccio fra CR 2283 e 2286.

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_split.py run --out results/EQ8_HMI/SPLIT
```

| File locale | SHA-256 |
|---|---|
| `SPLIT_ACTIVITY.csv` | `cadddb376c77cd54b19a2177ca4fd16b13afc806462169523813f9d85ed2e65b` |
| `SPLIT_ASSIGNMENTS.csv` | `47a2c47d53b41bac629f4e61017ffa5466eb11ce92fb0020d9e5aecf7e88eff9` |
| `SPLIT_FEASIBILITY.json` | `06d80e98926ccf706cc64642ecd3d64feec47f704fbc2b842dad80eb5d51e065` |
