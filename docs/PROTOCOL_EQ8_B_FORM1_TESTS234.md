# Equazione (8), passo B — forma 1 e test 2, 3, 4 della nota con intervalli e regole di lettura

Protocollo congelato il 15/12/2026 con il via di Gianluca («procedi»), dopo la fine di C1. Revisioni di Codex: bozza
(MODIFICO ×3; ACCETTO sul prefisso «post hoc» e sulle regole direzionali dei test 2–4 come letture esplorative con
intervalli nominali), codice (ACCETTO al sesto giro), prontezza sui prodotti C1 reali (ACCETTO, con il riconteggio di C1:
CONFERMO; `reviews/REVISIONE_MUTUA_EQ8_20261215/`). Testo e codice di Claude. Passo B del programma
`docs/PROGRAMMA_EQ8_NOTA_20261215.md` (Codex: ACCETTO). Nota: `docs/sharp_bl_diagnostics.pdf`.

## 0. Stato e cecità

**Post hoc, non cieco.** Le risposte osservate (variante A, T = √T_syn, w = 7) e i valori descrittivi dei test 2–4 sono già
stati letti (fit della tappa B, 14/12). B non cambia dati, campioni, predittori o definizioni delle statistiche: aggiunge
solo intervalli e una regola di lettura fissata prima del ricalcolo. Ogni esito porta il prefisso «post hoc». Nessuna
nuova misura.

## 1. Dati

- `results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv` (1938 regioni) e `ROWS_C2_sqrt_masked.csv` (255 celle: chiavi e
  predittori), con le impronte già nella ricevuta C1. L'efficienza di C2 si ricostruisce dalle righe R1 tramite `c2_cell`
  come media pesata per Φ (eq. 13), come nel codice osservativo.
- `results/EQ8_HMI/R1/OBSERVED/OBSERVED.json` (A_primary): SSE fuori blocco per modello e per blocco.
- Per la forma 1, le repliche di C1 (`results/EQ8_HMI/R1/PROTOCOL_C1/REPLICATES.jsonl`, ricevuta
  `FREEZE_PROTOCOL_C1.json`), che contengono `oob_total` per M0 e M1.

## 2. Forma 1 dell'eq. (8): quenching di sola ampiezza (eq. 1)

- **Statistica:** G₁ = 1 − OOB(M1)/OOB(M0), guadagno fuori blocco del modello M1 = 1/(1 + aT²) sul modello senza
  quenching M0, con la stessa procedura a blocchi del runner congelato (blocchi di 12 CR, guardia, entrambi gli emisferi
  fuori insieme). Osservato: dai totali per modello di `OBSERVED.json` (blocks.sse). R1 e C2 separati; R1 primario.
- **Soglia:** per livello, quantile 95% di G₁ nelle repliche di **calibrazione** di C1 sotto la nulla M0 (slot 0, 199
  repliche, `oob_total`), con il `q95` del runner.
- **Regola unica di rilevazione**, applicata allo stesso modo all'osservato, ai falsi positivi e alla potenza: G₁ > soglia
  e G₁ > 0.
- **Controllo dei falsi positivi:** frequenza della regola nelle repliche di **verifica** della nulla M0 (slot 0, 200), con
  Wilson 95%. Se il limite superiore supera il 10%, la soglia non è verificata e non si emette verdetto («soglia non
  verificata»).
- **Potenza:** frequenza della regola nelle repliche di verifica con verità M1 (slot 1, quenching d'ampiezza del 10% a T
  mediano), con Wilson 95%.
- **Calibrazione:** valgono entrambi i controlli di C1 a quel livello (riproduzione del rumore e adeguatezza, da
  `SUMMARY_C1.json`); se uno fallisce, l'esito è «non calibrato».
- **Lettura**, circoscritta al confronto fuori blocco: «M1 migliora su M0» se vale la regola, altrimenti «M1 non migliora
  su M0», con la potenza al 10%. Descrittivo, a fit fissati: intervallo di G₁ osservato da bootstrap sulle SSE appaiate
  dei blocchi occupati (17 in R1, 16 in C2), rapporto delle somme, 2000 repliche, percentili 2,5 e 97,5.

## 3. Test 2 della nota (§ 7.2; previsione 2 del § 11): efficienza contro |Ṫ| a pari T

- **Statistica** (stesse definizioni di `note_test2`): quartili di T₀ sul campione; entro ogni quartile, quartili di |R7|
  (`qcut` con `duplicates="drop"` come nel codice; una replica con meno di quattro classi in un quartile di T₀ è
  degenere). D₂, il contrasto HMI a pari T della previsione 2, è la media sui quattro quartili di T₀ di
  [ε̄(quartile più alto di |R7|) − ε̄(quartile più basso)], con ε̄ media pesata per Φ (R1) o semplice (C2). La tabella delle
  quattro fasi del § 7.2 resta, descrittiva.
- **Previsione della nota:** D₂ < 0.
- **Intervallo:** bootstrap a blocchi mobili di 12 CR consecutive sul calendario completo, lacune comprese, Nord e Sud
  insieme (stessa costruzione di E1: blocchi uniformi, ⌈n_CR/12⌉ blocchi, tutte le righe delle CR estratte), 2000
  repliche, percentili 2,5 e 97,5; quartili ricalcolati in ogni replica.
- **Lettura:** «coerente con la previsione» se il limite superiore < 0; «opposto» se il limite inferiore > 0; altrimenti
  «indeciso». R1 primario, C2 replica. La tabella per fase × emisfero × ciclo resta descrittiva.

## 4. Test 3 della nota (§ 7.3): residui di Joy contro T o χ

- **Statistica** (stessa procedura di `note_test3`, emendamento B; solo R1): per ogni blocco fuori campione si rifà la
  legge di Joy sul resto (guardia e famiglie del blocco escluse dal training) e si confrontano i modelli dei residui con
  T₀ (senza segno), con χ (tasso con segno di ciclo, `signed_columns`) e con T + χ. G₃ = 1 − SSE(χ)/SSE(T) risponde al
  confronto diretto del § 7.3 (primaria); G₃′ = 1 − SSE(T + χ)/SSE(T) al quesito incrementale (secondaria). Lo script ricalcola le SSE per blocco e verifica che i totali coincidano con
  `OBSERVED.json` (note_test3, «all»).
- **Intervallo:** bootstrap sulle SSE appaiate dei blocchi occupati, rapporto delle somme, 2000 repliche (descrittivo, a
  fit fissati).
- **Lettura** (G₃): «i residui di Joy sono descritti meglio da χ che da T» se il limite inferiore > 0; «meglio da T» se il
  limite superiore < 0; altrimenti «indeciso». Per G₃′: «χ aggiunge capacità predittiva a T», «peggiora» o «indeciso»
  con la stessa regola.

## 5. Test 4 della nota (§ 7.4; previsione 4): asimmetria emisferica

- **Statistica** (stesse definizioni di `note_test4`): coppie Nord–Sud nella stessa CR; per emisfero e CR, |R7| come media
  semplice e ε come media pesata per Φ (R1) o valore di cella (C2); F₄ = concordi / (concordi + discordi), pari esclusi,
  dove «concorde» significa che l'emisfero con |Ṫ| maggiore ha efficienza minore.
- **Previsione della nota:** F₄ > 0,5.
- **Intervallo:** l'esito di ogni coppia N–S si calcola prima sui dati; poi bootstrap a blocchi mobili di 12 CR
  consecutive sul calendario completo, lacune comprese, contando ogni estrazione (una coppia estratta due volte conta due
  volte); il calendario dei blocchi è quello completo del livello, anche dove mancano coppie; 2000 repliche, percentili 2,5 e 97,5.
- **Lettura:** «coerente con la previsione» se il limite inferiore > 0,5; «opposto» se il limite superiore < 0,5;
  altrimenti «indeciso». R1 primario, C2 replica. Il ramo «tempo d'inversione polare» della previsione 4 resta aperto.

**Previsione 3 del § 11** (contributo dipolare firmato per BMR ridotto in epoche di crescita o declino rapido): riga di
esito propria nella tabella D, dall'esito di C1 al livello R1 (forma 2 per regione); B non la ricalcola.

## 6. Repliche degeneri e semi

Una replica bootstrap è degenere se una statistica non è definita (gruppo vuoto, nessuna coppia, rapporto SSE non
finito); si scarta e si conta. Se le degeneri superano l'1% lo si riporta; senza repliche valide l'esito è «non
valutabile». Semi `37_510_000–37_519_999` (verificati liberi il 15/12, registrati al
congelamento): default_rng(37_510_000 + 100·k), k = 1–2 test 2 (R1, C2), 3 G₃, 13 G₃′, 4–5 test 4 (R1, C2), 6–7 forma 1
descrittiva (R1, C2); la soglia della forma 1 non usa semi.

## 7. Codice, prodotti, ordine

- Script `scripts/eq8_b_form1_tests.py`: selftest sintetico; legge solo i prodotti congelati elencati al § 1 e ne
  verifica le impronte (righe e fit osservato contro la ricevuta C1; catalogo, campione comune e attività mascherata,
  riletti dal test 3, contro le impronte già registrate nella ricevuta della tappa A; META di C1 legato alla sua ricevuta; calendario completo delle
  repliche C1 con semi unici); una sola corsa, prodotti in `results/EQ8_HMI/B_FORM1_TESTS/` (`B_SUMMARY.json`, ricevuta di corsa).
- Ordine: revisione di Codex; codice e selftest; via di Gianluca; congelamento dopo la fine di C1 (la forma 1 usa le sue
  repliche); corsa (minuti); riconteggio di Codex.
