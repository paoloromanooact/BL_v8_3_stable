# Le diagnostiche della nota SHARP sullo stesso campione HMI

11 dicembre 2026. **Cambiare la misura di efficienza non produce un sostegno coerente alla seconda forma dell'equazione (8).** Il confronto usa le formule della [nota scientifica](sharp_bl_diagnostics.pdf), con il proxy magnetico HMI al posto del numero di macchie, secondo il [protocollo](PROTOCOL_EQ8_HMI_SOURCES.md) e la [ricevuta finale](PROTOCOL_EQ8_HMI_SOURCES_A2_FREEZE.json). I confronti delle misure aggiuntive sono descrittivi e usano le stesse osservazioni.

## Sorgente, efficienze e tilt

Sono state ricostruite le somme con 2.485 regioni SHARP su 210 CR e 192 mesi. Le tabelle contengono Nord, Sud e totale, sommando separatamente sorgente e denominatore come nella (10). Il riconteggio indipendente delle formule (9)–(14) ha riprodotto tutti i 604 aggregati per CR e i 547 mensili. Il confronto con T e dT/dt usa le rotazioni di Carrington e riproduce le 312 celle del test originale.

| Risposta sulle stesse 312 celle | Rango rispetto a ε in flusso | Contrasto per aumento della velocità (intervallo descrittivo) | Guadagno relativo MSE, derivata² | Guadagno relativo MSE, (19) contro (18) |
|---|---:|---|---:|---:|
| ε in flusso, (9)/(13) e (24) | 1 | −0,380 [−1,294; +0,533] Mm | +0,103% | −8,60% |
| ε in area con separazione, (11)/(14) | 0,991 | −0,410 [−1,395; +0,575] Mm | −0,003% | −8,08% |
| ε in area minima, (12)/(14) | 0,865 | −0,00023 [−0,00895; +0,00849], adimensionale | −1,08% | −4,20% |
| Residuo medio di Joy, (21) | 0,364 | −0,019 [−0,712; +0,674]° | −3,58% | −1,53% |
| Residuo di Joy pesato per flusso, (21) | 0,615 | +0,046 [−0,419; +0,511]° | −2,07% | −2,29% |

L'area magnetica è ricavata dagli stessi pixel di polarità che entrano in Φ e la stessa regione entra in tutte le risposte. La forte concordanza fra ε in flusso ed ε in area va quindi letta come robustezza alla normalizzazione. Il proxy minimo perde la separazione fra le polarità come previsto dalla (12). Il correlato di tilt firmato, Σ[Φ d sin α_Joy H]/ΣΦ, ha contrasto −0,402 [−1,378; +0,573] Mm e guadagno MSE 0,067%. I residui di Joy si basano su una legge stimata fuori dal blocco e dalle famiglie del caso previsto.

## Maschere, fasi e asimmetria

Sul campione comune di 292 celle, i contrasti per ε in flusso ed ε in area diventano positivi già con la sinottica integrale (+0,480 e +0,510 Mm), prima di cambiare il predittore. Con la maschera SHARP sono +0,586 e +0,613 Mm. In tutti e quattro i casi l'intervallo descrittivo include zero e il MSE aumenta aggiungendo la derivata. I cinque spostamenti di controllo danno per queste due efficienze aumenti di MSE fra 0,86% e 2,72%. Con il proxy minimo la maschera reale dà un guadagno dello 0,88%, ma il contrasto è positivo e l'intervallo include zero. Cambiando campione si perdono le finestre del Sud attorno alle CR 2284–2285 già identificate come influenti nel [pilota con maschere](EQ8_HMI_MASK_RESULTS.md).

Nella diagnostica di fase (20), il contrasto veloce–lento sui residui della sola ampiezza è −0,79 Mm in crescita e −0,06 Mm in declino per ε in flusso; −0,60 e −0,18 Mm per ε in area. I gruppi lenti a bassa e ad alta attività contengono rispettivamente 27 e 15 celle, e il confronto entro quei gruppi è poco sostenuto. Nell'asimmetria (22), su 140 rotazioni appaiate, l'emisfero con la derivata assoluta più alta è quello con minore efficienza 60 volte in flusso, 61 in area con separazione e 54 con il proxy minimo. I conteggi sono descrittivi.

## Quenching fisico e resa polare

Nel fit descrittivo delle forme (1) e (2), per ε in flusso e in area il coefficiente di T² nel modello dinamico si ferma a zero. Per il proxy minimo si ferma a zero il coefficiente della derivata. Nessuna risposta dà quindi una stima positiva e identificata di τ: nei primi due casi √(b/a) è indeterminata, nel terzo il valore plug-in zero è al bordo. L'errore fuori blocco delle due forme cambia di meno dello 0,06% in RMSE per tutte e tre le risposte. Le (4) e (17) definiscono χ = τ dT/dt, ma i dati di questo test non fissano una scala positiva per χ. Le (5), (15) e (16) sono implementate con il proxy HMI, secondo la scelta dell'utente.

Per la resa polare (23) si usa il ramo `ΔD_polar / ΣΦ`. Fra la resa a 7 o 13 CR e |dT/dt| le correlazioni di rango sono fra −0,006 e +0,078 (137–161 celle per combinazione). Il confronto è marginale; mostra il valore osservato della resa, senza isolare il trasporto o condizionare il risultato polare all'ampiezza. Il ramo che normalizza con il numero di macchie non è stato usato.

La [ricerca bibliografica e verifica proposta](EQ8_BL_LITERATURE_AND_NEXT_TEST.md) tratta anche il ritardo come ipotesi concorrente al quenching pari nella derivata.

## Output locali e riproduzione

L'[amendamento A1](PROTOCOL_EQ8_HMI_SOURCES_A1.md) allinea la lettura delle keyword CEA al catalogo P1; l'[A2](PROTOCOL_EQ8_HMI_SOURCES_A2.md) esplicita il confronto firmato delle (18)–(19) e il conteggio rigoroso dell'asimmetria. Le stime sopra provengono dall'esecuzione finale. I prodotti numerici sono conservati localmente.

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/eq8_hmi_sources.py run --out results/EQ8_HMI/SOURCES
```

| File locale | SHA-256 |
|---|---|
| `EFFICIENCIES_BY_CR.csv` | `3b2c91be862b6a4c170f4f1a76980c356a7ce7b196121180291764116b120d20` |
| `EFFICIENCIES_BY_MONTH.csv` | `e9c44731d1b2ac46a8ddb12ca0fffe6b148f6abd98c4b51726b60adb87436e85` |
| `SOURCE_AND_JOY_BY_HARP.csv` | `cb51a33088d3e73eae09b2ec4c92935d893c2f817db9873b5ff24ffb61bfe4bd` |
| `POLAR_YIELD_BY_CR.csv` | `70c4f37bb8b209efeee5b3abd37a233c7b5e828984f8d8da8a0018595893e425` |
| `SOURCE_COMPARISON.json` | `5a50098241ee9e3bcf4119f7835023e1257e79665e125b5abf9894cc6723efeb` |
