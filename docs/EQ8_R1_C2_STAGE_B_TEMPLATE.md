# Equazione (8), R1/C2 — schema della tappa B (da compilare dopo lo studio di potenza, prima del fit)

Protocollo: `docs/PROTOCOL_EQ8_HMI_R1_C2.md` (tappa A congelata il 14/12, ricevuta `results/EQ8_HMI/R1/FREEZE_STAGE_A.json`).
La tappa B fissa, **prima di leggere qualunque risposta osservata**, ciò che il fit potrà dichiarare. Si compila solo dai
riepiloghi dello studio di potenza (`results/EQ8_HMI/R1/POWER/POWER_<livello>_<scala>.json`), con revisione reciproca
Claude–Codex e via di Gianluca. Il testo compilato si salva come `docs/EQ8_R1_C2_STAGE_B.md`. La ricevuta B (`FREEZE_STAGE_B.json`) ne fissa
l'impronta insieme a quelle dell'[emendamento B](PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md), dei riepiloghi, delle repliche e
dei META di potenza delle due scale, di `scripts/eq8_hmi_r1_observed.py` e dell'inventario SHARP. Senza di essa il fit
osservato non parte (gate: emendamento § 6).

## 0. Riepiloghi di potenza della variante A (impronte, richieste dal gate)

La potenza della variante B non è un prerequisito della tappa B: B è descrittiva e si completa a parte.

| File | SHA-256 |
|---|---|
| `results/EQ8_HMI/R1/POWER/POWER_R1_sqrt.json` | |
| `results/EQ8_HMI/R1/POWER/POWER_C2_sqrt.json` | |

## 1. Variante A (T = √T_syn, primaria) — R1 e C2

| Voce | R1 | C2 |
|---|---|---|
| Soglie (massimo dei quantili 95% per scenario nullo): rilevazione, forma (2), s₀, test 1 (eq. 19), previsione 1 | | |
| Falsi positivi per scenario nullo (verifica, Wilson) | | |
| Potenza di «dinamica rilevata» a δ = 5 / 10 / 20 / 30% | | |
| Frequenza di τ identificato e copertura, per scenario | | |
| Margini dichiarabili (centrale e ogni variante: Wilson ≤ 5% e esclusione a δ = 0 ≥ 80%) | | |
| Specificità della forma (2) contro M4 di sola crescita (Wilson ≤ 10%) | | |
| Intervallo dei generatori per l'adeguatezza (deviazione standard e AR(1) dei residui di cella, M1 e M2; estremi e numero di repliche finite; emendamento § 1) | | |
| τ identificabile (≥ 80% in almeno uno scenario dinamico centrale) o solo limiti | | |

## 2. Variante B (T_syn diretto, descrittiva)

Nessun verdetto. Il suo studio di potenza si completa dopo il congelamento e si riporta a parte, come descrittivo.

## 3. Test 3 della nota (residui di Joy)

Descrittivo, senza verdetto: [emendamento B](PROTOCOL_EQ8_HMI_R1_C2_AMENDMENT_B.md) § 2. La legge di Joy si ristima dentro
ogni partizione di addestramento.

## 4. Sensibilità dichiarate prima del fit (descrittive)

Finestre 3, 5, 11, 15 CR (R1 e C2, riferimenti di δ propri); proxy integrale; T_sharp senza la famiglia (R1) o le HARP della
cella (C2), regole dell'emendamento § 3; pesi uniformi e √Φ; effetto totale (R1 e C2); minimo del ciclo escluso (±6 CR
attorno a CR 2223, R1 e C2); modello misto; contrasto non vincolato con errori HAC; test 2, 3 e 4 della nota; riscontri
(11)/(14) e (12)/(14) in C2; BIC nominale. Uscite obbligatorie: emendamento § 5.

## 5. Regola di lettura

Verdetto solo dalla variante A, livello R1, w = 7, con le soglie e i margini dichiarabili sopra. C2 è una replica non
cieca: un disaccordo si riporta come «non robusto al livello di aggregazione». Esito non calibrato se l'adeguatezza
fallisce o una statistica manca o non è finita (emendamento § 1).
