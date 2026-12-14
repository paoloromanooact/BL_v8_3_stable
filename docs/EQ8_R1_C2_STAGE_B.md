# Equazione (8), R1/C2 — tappa B (compilata il 14/12/2026, prima di leggere le risposte osservate)

Protocollo: [`PROTOCOL_EQ8_HMI_R1_C2.md`](PROTOCOL_EQ8_HMI_R1_C2.md). Tappa A congelata il 14/12 (commit e1b09cd, ricevuta
`results/EQ8_HMI/R1/FREEZE_STAGE_A.json`). Emendamento: [`PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md`](PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md).
Schema di partenza: [`EQ8_R1_C2_STAGE_B_TEMPLATE.md`](EQ8_R1_C2_STAGE_B_TEMPLATE.md).

Questo testo fissa ciò che il fit osservato della variante A può dichiarare. È compilato dai soli riepiloghi dello studio
di potenza; nessuna risposta osservata (tilt, eᵢ, efficienze) di R1 o C2 è stata letta. Le tabelle in fondo sono prodotte
da `reviews/EQ8_R1_C2_POWER_TOOLS/compila_tappa_b.py`. La potenza della variante B non è un prerequisito (decisione di
Gianluca e Codex, 14/12): B è descrittiva e si completa a parte.

## 0. Impronte dei riepiloghi (richieste dal gate)

| File | SHA-256 |
|---|---|
| `results/EQ8_HMI/R1/POWER/POWER_R1_sqrt.json` | `77e75a8241f7e3296356d6879d1b087e62368cff300cc0206791617ac3654e34` |
| `results/EQ8_HMI/R1/POWER/POWER_C2_sqrt.json` | `b8d4d25461a163d0adecdf4d226393a11a0d6c397c98bb1e0765a1acd4367887` |

Entrambi scritti dal lanciatore alle 14:42 del 14/12 (`reviews/EQ8_R1_C2_POWER_sqrt.log`), 10 991 repliche ciascuno, semi
completi e senza duplicati (verifica del runner e conta indipendente di Codex per R1).

## 1. Che cosa può dichiarare il fit — R1 (primario)

- **Falsi positivi** di «dinamica rilevata» nei cinque nulli: 0–3%.
- **Potenza** nel generatore centrale: 4% a δ = 5%, 2,5% a 10%, 9,5% a 20%, 11,5% a 30%. Una rilevazione resta possibile;
  una mancata rilevazione lascia aperta la domanda anche per soppressioni del 30%.
- **τ:** identificato in al più il 2% delle repliche di ogni scenario: τ non è identificabile, il fit riporta solo limiti
  (τ = null). Copertura del τ vero 89–96,5% negli scenari centrali.
- **Margini:** nessuno dichiarabile. A δ = 0 l'esclusione riesce nello 0% (5% e 10%), nel 10% (20%) e nel 21% (30%, 42
  repliche su 200 contro le 160 richieste). Tutti i margini si riportano «insensibile a m».
- **Forma (2):** sostenuta in 0 repliche negli scenari dinamici centrali (1 su 200 nella variante Joy a radice, δ = 20%).
  Specificità contro M4 di sola crescita: 0 su 200, Wilson superiore 1,9%.
- **Esiti possibili del fit R1:** «dinamica non rilevata» oppure «dinamica rilevata, forma non distinta», con «insensibile
  a m» per tutti i margini e soli limiti per τ; oppure «non calibrato» se l'adeguatezza fallisce.
- **Adeguatezza (repliche di verifica centrali, 1800, tutte finite):** M1 sd 15,05–22,68, AR(1) −0,207/+0,220; M2 sd
  15,05–22,68, AR(1) −0,207/+0,220 (estremi in tabella).

## 2. Che cosa può dichiarare il fit — C2 (replica non cieca)

- **Falsi positivi** di «dinamica rilevata» nei cinque nulli: 2,5–5%.
- **Potenza** nel generatore centrale: 5,5% a δ = 5%, 3,5% a 10%, 4,5% a 20%, 8,5% a 30%: potenza bassa, con intervalli
  Wilson sovrapposti a quelli dei falsi positivi dei cinque scenari nulli.
- **τ:** identificato al massimo nel 5,5% delle repliche negli scenari dinamici centrali (δ = 5%); fra tutte le varianti il
  massimo è 6,0% (δ = 30%, senza autocorrelazione dell'effetto di cella, `cell_phi = 0`). La soglia dell'80% resta
  lontana: il fit riporta solo limiti. Copertura 88,5–93% negli scenari centrali.
- **Margini:** nessuno dichiarabile. A δ = 0 l'esclusione riesce nello 0,5% (5% e 10%), nel 7% (20%) e nell'11,5% (30%).
- **Forma (2):** sostenuta in 0–1% delle repliche dinamiche centrali. Sotto M4 di sola crescita la falsa attribuzione è
  1/200 (Wilson superiore 2,8%): criterio di specificità superato. Il verdetto osservativo richiede anche τ identificato.
- **Esiti possibili del fit C2:** gli stessi di R1. Un disaccordo con R1 si riporta come «non robusto al livello di
  aggregazione».
- **Adeguatezza (1800 repliche, tutte finite):** M1 sd 15,25–21,98, AR(1) −0,239/+0,248; M2 sd 15,25–21,98, AR(1)
  −0,240/+0,248.

## 3. Regole comuni (emendamento § 1)

- Verdetti solo dalla variante A a w = 7, con le soglie di ciascun livello. R1 è primario; C2 è la replica. Se i due livelli
  differiscono in stato, lettura o margini, l'esito si riporta come «non robusto al livello di aggregazione».
- «Non calibrato», senza verdetti, se il controllo di adeguatezza fallisce o una statistica della decisione manca o non è
  finita. Gli intervalli di adeguatezza sono quelli delle tabelle (minimo–massimo delle repliche di verifica centrali).
- τ: identificato solo se valgono entrambe le condizioni: (i) lo studio di potenza lo identifica in almeno l'80% delle
  repliche in almeno uno scenario dinamico centrale; (ii) nel fit osservato l'insieme sotto soglia è chiuso all'interno
  della griglia (ogni tratto in (0, 3000) giorni) e a è sopra il bordo numerico. Se manca (i), τ = null e si riportano solo
  i tratti della griglia sotto soglia; se manca (ii), τ non è identificato e, con a al bordo zero, τ = null.
- Margini: «soppressione ≥ m esclusa» solo per i margini dichiarabili; gli altri si riportano «insensibile a m».
- Forma (2): «sostenuta» solo con rilevazione, M2 sopra M4 oltre soglia, s₀ sopra soglia, τ identificato e specificità
  contro M4 di sola crescita (Wilson superiore ≤ 10%). Altrimenti «dinamica rilevata, forma non distinta» o «dinamica non
  rilevata».

## 4. Variante B, test 3 e sensibilità

- Variante B (T_syn diretto): descrittiva, nessun verdetto; la sua potenza si riporta a parte quando completa.
- Test 3 della nota: descrittivo, con la legge di Joy ristimata in ogni partizione (emendamento § 2).
- Sensibilità dichiarate (descrittive): finestre 3, 5, 11, 15 CR, con riscontro dei margini sulle soglie di w = 7; proxy
  integrale, anche con T − T_min; T_sharp (emendamento § 3); pesi uniformi e √Φ; effetto totale; minimo del ciclo escluso
  (in C2 coincide con il fit primario: nessuna cella entro ±6 CR da CR 2223); modello misto; contrasto HAC; test 2 e 4
  della nota; riscontri (11)/(14) e (12)/(14) in C2; profili di ℓ e κ; BIC nominale.

## 5. Precisazioni dalla revisione di Codex (14/12)

- In R1 la forma (2) risulta sostenuta in 0 repliche negli scenari dinamici centrali e in 1 su 200 nella variante con
  legge di Joy a radice e δ = 20%; il controllo di specificità contro M4 di sola crescita è 0 su 200.
- Gli estremi di adeguatezza di M1 e M2 quasi coincidono (minimo della deviazione standard 15,05238 per M1 e 15,05072 per
  M2). Solo 612 repliche su 1800 hanno entrambe le statistiche identiche fra M1 e M2, e a è al bordo in 362: il bordo
  spiega solo in parte la coincidenza.
- Una stima esplorativa sulle repliche R1 (errori fuori blocco totali, senza omissioni) indica che togliere M5 dai
  competitori non aumenta la potenza (al 30%: 12% con M5, 10% senza). Nessun secondo protocollo.

## 6. Ordine

Revisione di Codex di questo testo → via di Gianluca → commit di congelamento → ricevuta B
(`eq8_hmi_r1_observed.py freeze-b`) → fit osservato (`observed`) → riconteggio indipendente di Codex
(`scripts/eq8_hmi_r1_recount_codex.py`).

## Appendice — tabelle dei riepiloghi della variante A


### R1 (variante A), 10991 repliche

SHA-256 `results/EQ8_HMI/R1/POWER/POWER_R1_sqrt.json`: `77e75a8241f7e3296356d6879d1b087e62368cff300cc0206791617ac3654e34`

| Soglia | Valore (max per scenario nullo) | Quantile congiunto (riferimento) |
|---|---:|---:|
| detect | 0.006959 | 0.002431 |
| form2 | 0.001071 | 1e-08 |
| s0 | 0.006872 | 0.006159 |
| pred1 | 0.002912 | 0.001699 |
| eq19 | 0.004504 | 0.0008729 |
| τ (profilo, ΔSSE/SSE) | 0.004341 | |
| margine 5% | 0.005521 | |
| margine 10% | 0.006513 | |
| margine 20% | 0.005888 | |
| margine 30% | 0.006929 | |

| Scenario (verifica) | n | rilevazione | forma (2) | τ identificato | τ coperto | eq. 19 | previsione 1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 200 | 1.0% [0.3; 3.6] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.0% [0.8; 5.0] | 3.0% [1.4; 6.4] |
| M1 | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.0% [0.8; 5.0] | 3.0% [1.4; 6.4] |
| M3 ℓ=3 | 200 | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 1.5% [0.5; 4.3] | 0.5% [0.1; 2.8] |
| M5 κ=3 | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.0% [0.8; 5.0] | 4.0% [2.0; 7.7] |
| M5 κ=8 | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.5% [1.1; 5.7] | 2.5% [1.1; 5.7] |
| M2 δ=0.05 | 200 | 4.0% [2.0; 7.7] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 89.0% [83.9; 92.6] | 2.0% [0.8; 5.0] | 8.0% [5.0; 12.6] |
| M2 δ=0.10 | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 90.5% [85.6; 93.8] | 1.5% [0.5; 4.3] | 6.0% [3.5; 10.2] |
| M2 δ=0.20 | 200 | 9.5% [6.2; 14.4] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 93.0% [88.6; 95.8] | 2.5% [1.1; 5.7] | 14.0% [9.9; 19.5] |
| M2 δ=0.30 | 200 | 11.5% [7.8; 16.7] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 96.5% [93.0; 98.3] | 1.5% [0.5; 4.3] | 15.0% [10.7; 20.6] |
| M2_rate_only δ=0.20 | 200 | 9.0% [5.8; 13.8] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 5.0% [2.7; 9.0] | 12.5% [8.6; 17.8] |
| M4_rise δ=0.20 | 200 | 6.0% [3.5; 10.2] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | — | 3.0% [1.4; 6.4] | 8.5% [5.4; 13.2] |
| M1 · {"tails": "t4"} | 200 | 0.5% [0.1; 2.8] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | — | 2.5% [1.1; 5.7] | 2.5% [1.1; 5.7] |
| M2 δ=0.05 · {"tails": "t4"} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 92.0% [87.4; 95.0] | 1.5% [0.5; 4.3] | 5.0% [2.7; 9.0] |
| M2 δ=0.10 · {"tails": "t4"} | 200 | 7.0% [4.2; 11.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 87.5% [82.2; 91.4] | 0.5% [0.1; 2.8] | 9.5% [6.2; 14.4] |
| M2 δ=0.20 · {"tails": "t4"} | 200 | 9.5% [6.2; 14.4] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | 92.5% [88.0; 95.4] | 2.5% [1.1; 5.7] | 11.0% [7.4; 16.1] |
| M2 δ=0.30 · {"tails": "t4"} | 200 | 10.5% [7.0; 15.5] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 96.0% [92.3; 98.0] | 2.5% [1.1; 5.7] | 18.0% [13.3; 23.9] |
| M1 · {"cell_phi": 0.0} | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.0% [0.8; 5.0] | 5.5% [3.1; 9.6] |
| M2 δ=0.05 · {"cell_phi": 0.0} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 91.0% [86.2; 94.2] | 2.5% [1.1; 5.7] | 6.5% [3.8; 10.8] |
| M2 δ=0.10 · {"cell_phi": 0.0} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 90.0% [85.1; 93.4] | 3.0% [1.4; 6.4] | 6.0% [3.5; 10.2] |
| M2 δ=0.20 · {"cell_phi": 0.0} | 200 | 6.5% [3.8; 10.8] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 94.5% [90.4; 96.9] | 3.5% [1.7; 7.0] | 8.0% [5.0; 12.6] |
| M2 δ=0.30 · {"cell_phi": 0.0} | 200 | 7.5% [4.6; 12.0] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 94.5% [90.4; 96.9] | 3.0% [1.4; 6.4] | 11.5% [7.8; 16.7] |
| M1 · {"cell_scale": 0.3} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 1.0% [0.3; 3.6] | 2.5% [1.1; 5.7] |
| M2 δ=0.05 · {"cell_scale": 0.3} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 89.5% [84.5; 93.0] | 1.5% [0.5; 4.3] | 4.0% [2.0; 7.7] |
| M2 δ=0.10 · {"cell_scale": 0.3} | 200 | 7.0% [4.2; 11.4] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 90.5% [85.6; 93.8] | 2.0% [0.8; 5.0] | 11.0% [7.4; 16.1] |
| M2 δ=0.20 · {"cell_scale": 0.3} | 200 | 8.0% [5.0; 12.6] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 95.5% [91.7; 97.6] | 1.0% [0.3; 3.6] | 13.0% [9.0; 18.4] |
| M2 δ=0.30 · {"cell_scale": 0.3} | 200 | 7.5% [4.6; 12.0] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | 97.0% [93.6; 98.6] | 4.0% [2.0; 7.7] | 11.0% [7.4; 16.1] |
| M1 · {"joy": "sqrt"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | — | 1.5% [0.5; 4.3] | 3.5% [1.7; 7.0] |
| M2 δ=0.05 · {"joy": "sqrt"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 95.0% [91.0; 97.3] | 1.5% [0.5; 4.3] | 3.0% [1.4; 6.4] |
| M2 δ=0.10 · {"joy": "sqrt"} | 200 | 4.0% [2.0; 7.7] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 90.0% [85.1; 93.4] | 5.0% [2.7; 9.0] | 9.5% [6.2; 14.4] |
| M2 δ=0.20 · {"joy": "sqrt"} | 200 | 5.5% [3.1; 9.6] | 0.5% [0.1; 2.8] | 0.5% [0.1; 2.8] | 93.5% [89.2; 96.2] | 2.5% [1.1; 5.7] | 9.5% [6.2; 14.4] |
| M2 δ=0.30 · {"joy": "sqrt"} | 200 | 10.0% [6.6; 14.9] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 96.0% [92.3; 98.0] | 3.0% [1.4; 6.4] | 12.0% [8.2; 17.2] |
| M1 · {"joy": "phase"} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | — | 1.0% [0.3; 3.6] | 4.5% [2.4; 8.3] |
| M2 δ=0.05 · {"joy": "phase"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 90.5% [85.6; 93.8] | 2.0% [0.8; 5.0] | 3.0% [1.4; 6.4] |
| M2 δ=0.10 · {"joy": "phase"} | 200 | 5.5% [3.1; 9.6] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 91.0% [86.2; 94.2] | 3.0% [1.4; 6.4] | 10.0% [6.6; 14.9] |
| M2 δ=0.20 · {"joy": "phase"} | 200 | 7.0% [4.2; 11.4] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 95.5% [91.7; 97.6] | 1.5% [0.5; 4.3] | 12.0% [8.2; 17.2] |
| M2 δ=0.30 · {"joy": "phase"} | 200 | 11.0% [7.4; 16.1] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | 93.5% [89.2; 96.2] | 3.5% [1.7; 7.0] | 17.5% [12.9; 23.4] |
| M1 · {"antihale": "flux"} | 200 | 1.0% [0.3; 3.6] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 0.5% [0.1; 2.8] | 1.5% [0.5; 4.3] |
| M2 δ=0.05 · {"antihale": "flux"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 92.5% [88.0; 95.4] | 1.5% [0.5; 4.3] | 4.0% [2.0; 7.7] |
| M2 δ=0.10 · {"antihale": "flux"} | 200 | 1.0% [0.3; 3.6] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 93.0% [88.6; 95.8] | 2.0% [0.8; 5.0] | 6.0% [3.5; 10.2] |
| M2 δ=0.20 · {"antihale": "flux"} | 200 | 6.0% [3.5; 10.2] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | 97.0% [93.6; 98.6] | 1.5% [0.5; 4.3] | 9.0% [5.8; 13.8] |
| M2 δ=0.30 · {"antihale": "flux"} | 200 | 12.5% [8.6; 17.8] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 94.5% [90.4; 96.9] | 5.0% [2.7; 9.0] | 20.0% [15.0; 26.1] |
| M1 · {"eta": "high"} | 200 | 0.5% [0.1; 2.8] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 2.0% [0.8; 5.0] | 3.0% [1.4; 6.4] |
| M2 δ=0.05 · {"eta": "high"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 94.5% [90.4; 96.9] | 1.5% [0.5; 4.3] | 5.0% [2.7; 9.0] |
| M2 δ=0.10 · {"eta": "high"} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | 95.5% [91.7; 97.6] | 1.0% [0.3; 3.6] | 3.5% [1.7; 7.0] |
| M2 δ=0.20 · {"eta": "high"} | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | 95.0% [91.0; 97.3] | 2.0% [0.8; 5.0] | 5.0% [2.7; 9.0] |
| M2 δ=0.30 · {"eta": "high"} | 200 | 4.0% [2.0; 7.7] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 97.5% [94.3; 98.9] | 4.0% [2.0; 7.7] | 11.5% [7.8; 16.7] |

| Scenario M2 (centrale) | τ vero (giorni) | τ stimato q10/50/90 |
|---|---:|---|
| δ=0.05 | 491 | 800, 800, 800 |
| δ=0.10 | 715 | 1000, 1000, 1000 |
| δ=0.20 | 1077 | 600, 600, 600 |
| δ=0.30 | 1419 | — |

| Margine | dichiarabile | controlli falliti (falsa esclusione Wilson sup. > 5% o esclusione a δ=0 < 80%) |
|---|---|---|
| 5% | no | central: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"tails": "t4"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"cell_phi": 0.0}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"cell_scale": 0.3}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"joy": "sqrt"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"joy": "phase"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"antihale": "flux"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"eta": "high"}: 0.5% [0.1; 2.8] / 1.5% [0.5; 4.3] |
| 10% | no | central: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"tails": "t4"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"cell_phi": 0.0}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"cell_scale": 0.3}: 0.0% [0.0; 1.9] / 1.0% [0.3; 3.6]; {"joy": "sqrt"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"joy": "phase"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"antihale": "flux"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"eta": "high"}: 3.5% [1.7; 7.0] / 6.5% [3.8; 10.8] |
| 20% | no | central: 2.5% [1.1; 5.7] / 10.0% [6.6; 14.9]; {"tails": "t4"}: 0.5% [0.1; 2.8] / 10.5% [7.0; 15.5]; {"cell_phi": 0.0}: 1.5% [0.5; 4.3] / 10.0% [6.6; 14.9]; {"cell_scale": 0.3}: 0.0% [0.0; 1.9] / 5.0% [2.7; 9.0]; {"joy": "sqrt"}: 1.0% [0.3; 3.6] / 3.0% [1.4; 6.4]; {"joy": "phase"}: 0.5% [0.1; 2.8] / 8.5% [5.4; 13.2]; {"antihale": "flux"}: 3.0% [1.4; 6.4] / 13.5% [9.4; 18.9]; {"eta": "high"}: 23.5% [18.2; 29.8] / 33.5% [27.3; 40.3] |
| 30% | no | central: 2.5% [1.1; 5.7] / 21.0% [15.9; 27.2]; {"tails": "t4"}: 1.5% [0.5; 4.3] / 23.0% [17.7; 29.3]; {"cell_phi": 0.0}: 0.5% [0.1; 2.8] / 16.0% [11.6; 21.7]; {"cell_scale": 0.3}: 2.0% [0.8; 5.0] / 15.0% [10.7; 20.6]; {"joy": "sqrt"}: 1.0% [0.3; 3.6] / 12.5% [8.6; 17.8]; {"joy": "phase"}: 1.5% [0.5; 4.3] / 20.5% [15.5; 26.6]; {"antihale": "flux"}: 1.0% [0.3; 3.6] / 27.5% [21.8; 34.1]; {"eta": "high"}: 16.5% [12.0; 22.3] / 49.0% [42.2; 55.9] |

Forma (2) sotto M4 di sola crescita (δ = 20%): 0.0% [0.0; 1.9]; criterio di specificità superato.

τ identificabile (≥ 80% in almeno uno scenario dinamico centrale): no, solo limiti.

| Adeguatezza (repliche di verifica centrali) | min | max | repliche finite |
|---|---:|---:|---:|
| M1 sd_cell | 15.05 | 22.68 | 1800 / 1800 |
| M1 ar1_cell | -0.2068 | 0.2195 | 1800 / 1800 |
| M2 sd_cell | 15.05 | 22.68 | 1800 / 1800 |
| M2 ar1_cell | -0.2068 | 0.2195 | 1800 / 1800 |

### C2 (variante A), 10991 repliche

SHA-256 `results/EQ8_HMI/R1/POWER/POWER_C2_sqrt.json`: `b8d4d25461a163d0adecdf4d226393a11a0d6c397c98bb1e0765a1acd4367887`

| Soglia | Valore (max per scenario nullo) | Quantile congiunto (riferimento) |
|---|---:|---:|
| detect | 0.01571 | 0.005659 |
| form2 | 1e-08 | 1e-08 |
| s0 | 0.01723 | 0.01594 |
| pred1 | 0.02523 | 0.01921 |
| eq19 | 0.006224 | 0.001522 |
| τ (profilo, ΔSSE/SSE) | 0.01251 | |
| margine 5% | 0.01485 | |
| margine 10% | 0.01984 | |
| margine 20% | 0.01872 | |
| margine 30% | 0.0235 | |

| Scenario (verifica) | n | rilevazione | forma (2) | τ identificato | τ coperto | eq. 19 | previsione 1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 200 | 3.0% [1.4; 6.4] | 0.5% [0.1; 2.8] | 1.5% [0.5; 4.3] | — | 5.5% [3.1; 9.6] | 2.0% [0.8; 5.0] |
| M1 | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | — | 2.5% [1.1; 5.7] | 3.0% [1.4; 6.4] |
| M3 ℓ=3 | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | — | 5.0% [2.7; 9.0] | 4.0% [2.0; 7.7] |
| M5 κ=3 | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | — | 4.0% [2.0; 7.7] | 3.5% [1.7; 7.0] |
| M5 κ=8 | 200 | 5.0% [2.7; 9.0] | 0.5% [0.1; 2.8] | 0.5% [0.1; 2.8] | — | 3.0% [1.4; 6.4] | 4.0% [2.0; 7.7] |
| M2 δ=0.05 | 200 | 5.5% [3.1; 9.6] | 1.0% [0.3; 3.6] | 5.5% [3.1; 9.6] | 93.0% [88.6; 95.8] | 4.5% [2.4; 8.3] | 6.0% [3.5; 10.2] |
| M2 δ=0.10 | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 1.5% [0.5; 4.3] | 88.5% [83.3; 92.2] | 5.0% [2.7; 9.0] | 6.0% [3.5; 10.2] |
| M2 δ=0.20 | 200 | 4.5% [2.4; 8.3] | 0.5% [0.1; 2.8] | 1.5% [0.5; 4.3] | 90.0% [85.1; 93.4] | 6.0% [3.5; 10.2] | 5.5% [3.1; 9.6] |
| M2 δ=0.30 | 200 | 8.5% [5.4; 13.2] | 0.0% [0.0; 1.9] | 2.5% [1.1; 5.7] | 91.0% [86.2; 94.2] | 8.5% [5.4; 13.2] | 6.0% [3.5; 10.2] |
| M2_rate_only δ=0.20 | 200 | 6.0% [3.5; 10.2] | 0.0% [0.0; 1.9] | 0.0% [0.0; 1.9] | — | 6.0% [3.5; 10.2] | 5.5% [3.1; 9.6] |
| M4_rise δ=0.20 | 200 | 5.5% [3.1; 9.6] | 0.5% [0.1; 2.8] | 1.0% [0.3; 3.6] | — | 5.5% [3.1; 9.6] | 5.0% [2.7; 9.0] |
| M1 · {"tails": "t4"} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | — | 4.0% [2.0; 7.7] | 3.5% [1.7; 7.0] |
| M2 δ=0.05 · {"tails": "t4"} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | 95.0% [91.0; 97.3] | 3.5% [1.7; 7.0] | 4.5% [2.4; 8.3] |
| M2 δ=0.10 · {"tails": "t4"} | 200 | 6.0% [3.5; 10.2] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | 94.0% [89.8; 96.5] | 2.0% [0.8; 5.0] | 6.5% [3.8; 10.8] |
| M2 δ=0.20 · {"tails": "t4"} | 200 | 7.5% [4.6; 12.0] | 0.5% [0.1; 2.8] | 4.0% [2.0; 7.7] | 93.5% [89.2; 96.2] | 10.5% [7.0; 15.5] | 10.5% [7.0; 15.5] |
| M2 δ=0.30 · {"tails": "t4"} | 200 | 10.0% [6.6; 14.9] | 1.0% [0.3; 3.6] | 4.0% [2.0; 7.7] | 93.5% [89.2; 96.2] | 11.5% [7.8; 16.7] | 10.0% [6.6; 14.9] |
| M1 · {"cell_phi": 0.0} | 200 | 4.5% [2.4; 8.3] | 0.0% [0.0; 1.9] | 1.5% [0.5; 4.3] | — | 7.0% [4.2; 11.4] | 3.0% [1.4; 6.4] |
| M2 δ=0.05 · {"cell_phi": 0.0} | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 2.5% [1.1; 5.7] | 94.5% [90.4; 96.9] | 2.5% [1.1; 5.7] | 3.0% [1.4; 6.4] |
| M2 δ=0.10 · {"cell_phi": 0.0} | 200 | 4.5% [2.4; 8.3] | 0.5% [0.1; 2.8] | 1.5% [0.5; 4.3] | 93.5% [89.2; 96.2] | 5.0% [2.7; 9.0] | 6.5% [3.8; 10.8] |
| M2 δ=0.20 · {"cell_phi": 0.0} | 200 | 6.5% [3.8; 10.8] | 0.5% [0.1; 2.8] | 3.0% [1.4; 6.4] | 93.5% [89.2; 96.2] | 6.5% [3.8; 10.8] | 5.0% [2.7; 9.0] |
| M2 δ=0.30 · {"cell_phi": 0.0} | 200 | 13.0% [9.0; 18.4] | 0.5% [0.1; 2.8] | 6.0% [3.5; 10.2] | 91.5% [86.8; 94.6] | 7.0% [4.2; 11.4] | 12.0% [8.2; 17.2] |
| M1 · {"cell_scale": 0.3} | 200 | 2.5% [1.1; 5.7] | 1.0% [0.3; 3.6] | 2.0% [0.8; 5.0] | — | 4.5% [2.4; 8.3] | 2.0% [0.8; 5.0] |
| M2 δ=0.05 · {"cell_scale": 0.3} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 2.5% [1.1; 5.7] | 94.5% [90.4; 96.9] | 3.5% [1.7; 7.0] | 3.5% [1.7; 7.0] |
| M2 δ=0.10 · {"cell_scale": 0.3} | 200 | 4.5% [2.4; 8.3] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | 96.0% [92.3; 98.0] | 4.5% [2.4; 8.3] | 9.0% [5.8; 13.8] |
| M2 δ=0.20 · {"cell_scale": 0.3} | 200 | 4.0% [2.0; 7.7] | 1.0% [0.3; 3.6] | 3.0% [1.4; 6.4] | 92.0% [87.4; 95.0] | 6.0% [3.5; 10.2] | 5.0% [2.7; 9.0] |
| M2 δ=0.30 · {"cell_scale": 0.3} | 200 | 9.5% [6.2; 14.4] | 1.5% [0.5; 4.3] | 3.5% [1.7; 7.0] | 91.0% [86.2; 94.2] | 9.5% [6.2; 14.4] | 9.0% [5.8; 13.8] |
| M1 · {"joy": "sqrt"} | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 4.0% [2.0; 7.7] | — | 3.5% [1.7; 7.0] | 2.5% [1.1; 5.7] |
| M2 δ=0.05 · {"joy": "sqrt"} | 200 | 4.5% [2.4; 8.3] | 0.0% [0.0; 1.9] | 1.5% [0.5; 4.3] | 90.5% [85.6; 93.8] | 5.0% [2.7; 9.0] | 3.5% [1.7; 7.0] |
| M2 δ=0.10 · {"joy": "sqrt"} | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 3.0% [1.4; 6.4] | 93.5% [89.2; 96.2] | 3.5% [1.7; 7.0] | 4.5% [2.4; 8.3] |
| M2 δ=0.20 · {"joy": "sqrt"} | 200 | 6.5% [3.8; 10.8] | 0.5% [0.1; 2.8] | 3.0% [1.4; 6.4] | 92.5% [88.0; 95.4] | 6.0% [3.5; 10.2] | 8.0% [5.0; 12.6] |
| M2 δ=0.30 · {"joy": "sqrt"} | 200 | 8.0% [5.0; 12.6] | 1.5% [0.5; 4.3] | 3.5% [1.7; 7.0] | 91.5% [86.8; 94.6] | 4.0% [2.0; 7.7] | 9.5% [6.2; 14.4] |
| M1 · {"joy": "phase"} | 200 | 3.0% [1.4; 6.4] | 1.0% [0.3; 3.6] | 1.0% [0.3; 3.6] | — | 4.5% [2.4; 8.3] | 4.0% [2.0; 7.7] |
| M2 δ=0.05 · {"joy": "phase"} | 200 | 1.5% [0.5; 4.3] | 0.0% [0.0; 1.9] | 1.5% [0.5; 4.3] | 95.5% [91.7; 97.6] | 2.5% [1.1; 5.7] | 5.0% [2.7; 9.0] |
| M2 δ=0.10 · {"joy": "phase"} | 200 | 3.5% [1.7; 7.0] | 0.0% [0.0; 1.9] | 0.5% [0.1; 2.8] | 92.5% [88.0; 95.4] | 5.0% [2.7; 9.0] | 4.5% [2.4; 8.3] |
| M2 δ=0.20 · {"joy": "phase"} | 200 | 4.0% [2.0; 7.7] | 0.0% [0.0; 1.9] | 3.0% [1.4; 6.4] | 94.0% [89.8; 96.5] | 4.0% [2.0; 7.7] | 4.5% [2.4; 8.3] |
| M2 δ=0.30 · {"joy": "phase"} | 200 | 8.0% [5.0; 12.6] | 0.5% [0.1; 2.8] | 3.5% [1.7; 7.0] | 93.0% [88.6; 95.8] | 7.5% [4.6; 12.0] | 7.5% [4.6; 12.0] |
| M1 · {"antihale": "flux"} | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 2.0% [0.8; 5.0] | — | 6.0% [3.5; 10.2] | 5.5% [3.1; 9.6] |
| M2 δ=0.05 · {"antihale": "flux"} | 200 | 3.5% [1.7; 7.0] | 0.5% [0.1; 2.8] | 2.5% [1.1; 5.7] | 94.5% [90.4; 96.9] | 3.5% [1.7; 7.0] | 4.5% [2.4; 8.3] |
| M2 δ=0.10 · {"antihale": "flux"} | 200 | 3.5% [1.7; 7.0] | 0.5% [0.1; 2.8] | 2.5% [1.1; 5.7] | 95.0% [91.0; 97.3] | 4.0% [2.0; 7.7] | 2.5% [1.1; 5.7] |
| M2 δ=0.20 · {"antihale": "flux"} | 200 | 6.0% [3.5; 10.2] | 0.5% [0.1; 2.8] | 2.5% [1.1; 5.7] | 94.5% [90.4; 96.9] | 4.0% [2.0; 7.7] | 5.5% [3.1; 9.6] |
| M2 δ=0.30 · {"antihale": "flux"} | 200 | 11.0% [7.4; 16.1] | 0.0% [0.0; 1.9] | 5.0% [2.7; 9.0] | 94.0% [89.8; 96.5] | 8.0% [5.0; 12.6] | 11.5% [7.8; 16.7] |
| M1 · {"eta": "high"} | 200 | 2.0% [0.8; 5.0] | 0.0% [0.0; 1.9] | 1.0% [0.3; 3.6] | — | 3.0% [1.4; 6.4] | 3.5% [1.7; 7.0] |
| M2 δ=0.05 · {"eta": "high"} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 3.0% [1.4; 6.4] | 90.5% [85.6; 93.8] | 4.5% [2.4; 8.3] | 3.5% [1.7; 7.0] |
| M2 δ=0.10 · {"eta": "high"} | 200 | 2.5% [1.1; 5.7] | 0.0% [0.0; 1.9] | 2.5% [1.1; 5.7] | 92.0% [87.4; 95.0] | 3.0% [1.4; 6.4] | 4.0% [2.0; 7.7] |
| M2 δ=0.20 · {"eta": "high"} | 200 | 3.0% [1.4; 6.4] | 0.0% [0.0; 1.9] | 4.0% [2.0; 7.7] | 89.5% [84.5; 93.0] | 1.0% [0.3; 3.6] | 5.5% [3.1; 9.6] |
| M2 δ=0.30 · {"eta": "high"} | 200 | 5.0% [2.7; 9.0] | 0.5% [0.1; 2.8] | 4.0% [2.0; 7.7] | 90.0% [85.1; 93.4] | 4.0% [2.0; 7.7] | 7.0% [4.2; 11.4] |

| Scenario M2 (centrale) | τ vero (giorni) | τ stimato q10/50/90 |
|---|---:|---|
| δ=0.05 | 491 | 400, 600, 800 |
| δ=0.10 | 715 | 440, 600, 600 |
| δ=0.20 | 1077 | 640, 800, 800 |
| δ=0.30 | 1419 | 480, 800, 1280 |

| Margine | dichiarabile | controlli falliti (falsa esclusione Wilson sup. > 5% o esclusione a δ=0 < 80%) |
|---|---|---|
| 5% | no | central: 1.0% [0.3; 3.6] / 0.5% [0.1; 2.8]; {"tails": "t4"}: 0.0% [0.0; 1.9] / 1.0% [0.3; 3.6]; {"cell_phi": 0.0}: 1.0% [0.3; 3.6] / 1.0% [0.3; 3.6]; {"cell_scale": 0.3}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"joy": "sqrt"}: 0.5% [0.1; 2.8] / 0.0% [0.0; 1.9]; {"joy": "phase"}: 1.0% [0.3; 3.6] / 1.0% [0.3; 3.6]; {"antihale": "flux"}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"eta": "high"}: 1.5% [0.5; 4.3] / 4.5% [2.4; 8.3] |
| 10% | no | central: 0.5% [0.1; 2.8] / 0.5% [0.1; 2.8]; {"tails": "t4"}: 0.0% [0.0; 1.9] / 1.5% [0.5; 4.3]; {"cell_phi": 0.0}: 0.0% [0.0; 1.9] / 1.0% [0.3; 3.6]; {"cell_scale": 0.3}: 0.0% [0.0; 1.9] / 0.0% [0.0; 1.9]; {"joy": "sqrt"}: 0.5% [0.1; 2.8] / 0.0% [0.0; 1.9]; {"joy": "phase"}: 0.0% [0.0; 1.9] / 0.5% [0.1; 2.8]; {"antihale": "flux"}: 0.5% [0.1; 2.8] / 0.5% [0.1; 2.8]; {"eta": "high"}: 9.5% [6.2; 14.4] / 9.5% [6.2; 14.4] |
| 20% | no | central: 3.5% [1.7; 7.0] / 7.0% [4.2; 11.4]; {"tails": "t4"}: 1.0% [0.3; 3.6] / 11.0% [7.4; 16.1]; {"cell_phi": 0.0}: 1.0% [0.3; 3.6] / 7.5% [4.6; 12.0]; {"cell_scale": 0.3}: 1.0% [0.3; 3.6] / 5.5% [3.1; 9.6]; {"joy": "sqrt"}: 1.5% [0.5; 4.3] / 3.0% [1.4; 6.4]; {"joy": "phase"}: 1.0% [0.3; 3.6] / 10.0% [6.6; 14.9]; {"antihale": "flux"}: 1.0% [0.3; 3.6] / 6.5% [3.8; 10.8]; {"eta": "high"}: 22.5% [17.3; 28.8] / 35.5% [29.2; 42.3] |
| 30% | no | central: 1.0% [0.3; 3.6] / 11.5% [7.8; 16.7]; {"tails": "t4"}: 0.0% [0.0; 1.9] / 18.5% [13.7; 24.5]; {"cell_phi": 0.0}: 2.5% [1.1; 5.7] / 12.0% [8.2; 17.2]; {"cell_scale": 0.3}: 1.5% [0.5; 4.3] / 16.5% [12.0; 22.3]; {"joy": "sqrt"}: 2.5% [1.1; 5.7] / 10.5% [7.0; 15.5]; {"joy": "phase"}: 2.5% [1.1; 5.7] / 20.0% [15.0; 26.1]; {"antihale": "flux"}: 0.5% [0.1; 2.8] / 13.5% [9.4; 18.9]; {"eta": "high"}: 22.5% [17.3; 28.8] / 47.0% [40.2; 53.9] |

Forma (2) sotto M4 di sola crescita (δ = 20%): 0.5% [0.1; 2.8]; criterio di specificità superato.

τ identificabile (≥ 80% in almeno uno scenario dinamico centrale): no, solo limiti.

| Adeguatezza (repliche di verifica centrali) | min | max | repliche finite |
|---|---:|---:|---:|
| M1 sd_cell | 15.25 | 21.98 | 1800 / 1800 |
| M1 ar1_cell | -0.2385 | 0.2484 | 1800 / 1800 |
| M2 sd_cell | 15.25 | 21.98 | 1800 / 1800 |
| M2 ar1_cell | -0.2404 | 0.2484 | 1800 / 1800 |

