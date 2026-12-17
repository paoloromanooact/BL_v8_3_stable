# Verifica HMI delle famiglie (§ 17 del programma; post hoc, descrittiva)

Script `scripts/eq8_hmi_family_check.py` (17/12/2026). Usa la variante A, il proxy mascherato e w = 7, con le stesse
regioni e risposte del fit della tappa B (`ROWS_R1_sqrt_masked.csv`). Le soglie non sono ricalibrate. Gli esiti dichiarati
non cambiano: tappa B «non calibrato», protocollo C «dinamica non rilevata».

## Famiglie separate fra addestramento e verifica

Su tutti i blocchi la regola toglie dall'addestramento **una sola riga**: una regione in R1 e una cella in C2, entrambe
quando si verifica il blocco 1 (CR 2112–2123): la HARP 1979 alla CR 2127 in R1 e la cella CR 2127 Nord in C2, entrambe della famiglia 1662. È la famiglia trovata da Codex.

Le statistiche fuori blocco cambiano al più di 5 × 10⁻⁵:

| Livello | Rilevazione | Guadagno M2/M1 | Guadagno eq. 19/18 |
|---|---:|---:|---:|
| R1 | −0,00074 | −0,00064 | −0,00348 → −0,00349 |
| C2 | −0,04794 | −0,00149 | −0,02886 → −0,02882 |

## Senza le ricomparse candidate (`family_rank` = 0 del catalogo P1, come nel primo test)

1651 regioni su 1938 e 244 celle su 255. Nessuna famiglia resta condivisa fra addestramento e verifica.

| Livello | Rilevazione | M2/M1 | M4/M1 | Mχ/M1 | M1/M0 |
|---|---:|---:|---:|---:|---:|
| R1 | −0,00288 | −0,00249 | −0,00419 | −0,00105 | −0,00158 |
| C2 | −0,00321 | −0,00236 | −0,01851 | +0,00672 | −0,00944 |

## Lettura

La sovrapposizione delle famiglie non spiega gli esiti HMI. Anche senza ricomparse:
- la statistica di rilevazione resta negativa a entrambi i livelli;
- la forma 2 non migliora la previsione fuori blocco rispetto alla forma 1;
- la forma 1 non migliora rispetto all'efficienza costante.
