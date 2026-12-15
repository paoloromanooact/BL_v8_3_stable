# Equazione (8), passo B — forma 1 e test 2, 3, 4 della nota con intervalli e regole di lettura

Bozza di Claude, 15/12/2026, non congelata, da rivedere con Codex. Passo B del programma
`docs/PROGRAMMA_EQ8_NOTA_20261215.md` (Codex: ACCETTO). Nota: `docs/sharp_bl_diagnostics.pdf`.

## 0. Stato e cecità

**Post hoc, non cieco.** Le risposte osservate (variante A, T = √T_syn, w = 7) e i valori descrittivi dei test 2–4 sono già
stati letti (fit della tappa B, 14/12). B non cambia dati, campioni, predittori o definizioni delle statistiche: aggiunge
solo intervalli e una regola di lettura fissata prima del ricalcolo. Ogni esito porta il prefisso «post hoc». Nessuna
nuova misura.

## 1. Dati

- `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv` (1938 regioni) e `ROWS_C2_sqrt_masked.csv` (255 celle), con le
  impronte della ricevuta della tappa B (`FREEZE_STAGE_B.json`).
- `results/EQ8_HMI/R1/OBSERVED/OBSERVED.json` (A_primary): SSE fuori blocco per modello e per blocco.
- Per la forma 1, le repliche di C1 (`results/EQ8_HMI/R1/PROTOCOL_C1/REPLICATES.jsonl`, ricevuta
  `FREEZE_PROTOCOL_C1.json`), che contengono `oob_total` per M0 e M1.

## 2. Forma 1 dell'eq. (8): quenching di sola ampiezza (eq. 1)

- **Statistica:** G₁ = 1 − OOB(M1)/OOB(M0), guadagno fuori blocco del modello M1 = 1/(1 + aT²) sul modello senza
  quenching M0, con la stessa procedura a blocchi del runner congelato (blocchi di 12 CR, guardia, entrambi gli emisferi
  fuori insieme). Osservato: dai totali per modello di `OBSERVED.json` (blocks.sse). R1 e C2 separati; R1 primario.
- **Soglia:** quantile 95% di G₁ nelle repliche di **calibrazione** di C1 sotto la nulla M0 (slot 0, 199 repliche),
  stesso quantile del runner (`q95`).
- **Controllo:** frequenza di G₁ > soglia nelle repliche di **verifica** della nulla M0 (slot 0, 200), con Wilson 95%.
- **Potenza:** frequenza di G₁ > soglia nelle repliche di verifica di C1 con verità M1 (slot 1, quenching d'ampiezza del
  10% a T mediano), con Wilson 95%.
- **Lettura:** «quenching d'ampiezza rilevato» se G₁ osservato > soglia; altrimenti «non rilevato», accompagnato dalla
  potenza al 10%. Se C1 è «non calibrato» a quel livello (controllo di riproduzione del § 4 di C), l'esito è «non
  calibrato». Descrittivo: intervallo di G₁ osservato da bootstrap sui 17 blocchi fuori campione (ricampionamento dei
  blocchi con le loro SSE, rapporto delle somme).

## 3. Test 2 della nota (§ 7.2; previsione 2 del § 11): efficienza contro |Ṫ| a pari T

- **Statistica** (stesse definizioni di `note_test2`): quartili di T₀ sul campione; entro ogni quartile, quartili di |R7|;
  D₂ = media sui quattro quartili di T₀ di [ε̄(quartile più alto di |R7|) − ε̄(quartile più basso)], con ε̄ media pesata
  per Φ (R1) o semplice (C2).
- **Previsione della nota:** D₂ < 0.
- **Intervallo:** bootstrap a blocchi mobili di 12 CR (stessa costruzione di E1: griglia CR completa, blocchi uniformi,
  ⌈n_CR/12⌉ blocchi, regioni delle CR estratte), 2000 repliche, percentili 2,5 e 97,5; quartili ricalcolati in ogni
  replica.
- **Lettura:** «coerente con la previsione» se il limite superiore < 0; «opposto» se il limite inferiore > 0; altrimenti
  «indeciso». R1 primario, C2 replica. La tabella per fase × emisfero × ciclo resta descrittiva.

## 4. Test 3 della nota (§ 7.3): residui di Joy contro T o χ

- **Statistica** (stessa procedura di `note_test3`, emendamento B): per ogni blocco fuori campione si rifà la legge di
  Joy sul resto e si confrontano i modelli dei residui con T, con χ e con T + χ. G₃ = 1 − SSE(χ)/SSE(T) e G₃′ = 1 −
  SSE(T + χ)/SSE(T), fuori blocco. Lo script ricalcola le SSE per blocco e verifica che i totali coincidano con
  `OBSERVED.json` (note_test3, «all»).
- **Intervallo:** bootstrap sui blocchi fuori campione (ricampionamento dei blocchi con le loro SSE), 2000 repliche.
- **Lettura** (G₃′, primaria): «χ aggiunge capacità predittiva» se il limite inferiore > 0; «χ peggiora» se il limite
  superiore < 0; altrimenti «indeciso». G₃ descrittiva.

## 5. Test 4 della nota (§ 7.4; previsione 4): asimmetria emisferica

- **Statistica** (stesse definizioni di `note_test4`): coppie Nord–Sud nella stessa CR; F₄ = concordi / (concordi +
  discordi), dove «concorde» significa che l'emisfero con |Ṫ| maggiore ha efficienza minore.
- **Previsione della nota:** F₄ > 0,5.
- **Intervallo:** bootstrap a blocchi mobili di 12 CR sulle coppie (una coppia per CR), 2000 repliche.
- **Lettura:** «coerente con la previsione» se il limite inferiore > 0,5; «opposto» se il limite superiore < 0,5;
  altrimenti «indeciso». R1 primario, C2 replica. Il ramo «tempo d'inversione polare» della previsione 4 resta aperto.

## 6. Repliche degeneri e semi

Una replica bootstrap è degenere se una statistica non è definita (gruppo vuoto, nessuna coppia); si scarta e si conta.
Se le degeneri superano l'1% lo si riporta. Semi `37_510_000–37_519_999` (verificati liberi il 15/12, da registrare al
congelamento): default_rng(37_510_000 + 100·k), k = 0 forma 1, 1–2 test 2 (R1, C2), 3 test 3, 4–5 test 4 (R1, C2),
6–7 forma 1 descrittiva (R1, C2).

## 7. Codice, prodotti, ordine

- Script `scripts/eq8_b_form1_tests.py`: selftest sintetico; legge solo i prodotti congelati elencati al § 1 e ne
  verifica le impronte; una sola corsa, prodotti in `results/EQ8_HMI/B_FORM1_TESTS/` (`B_SUMMARY.json`, ricevuta di corsa).
- Ordine: revisione di Codex; codice e selftest; via di Gianluca; congelamento dopo la fine di C1 (la forma 1 usa le sue
  repliche); corsa (minuti); riconteggio di Codex.
