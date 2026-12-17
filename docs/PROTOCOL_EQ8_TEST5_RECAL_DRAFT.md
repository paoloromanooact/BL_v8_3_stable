# Equazione (8), test 5 ricalibrato — resa polare con soglie simulate (BOZZA, post hoc)

Bozza di Claude, 17/12/2026. Programma § 18, approvato da Gianluca il 17/12; impostazione di Codex nello stesso giorno.

## 0. Stato

**Post hoc e non cieco.** Le rese osservate di C (solo HMI, `docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md`) e di C esteso
(primario MDI, ciclo 23, `docs/PROTOCOL_EQ8_C_EXTENDED.md`) sono già state lette. Entrambi i test sono risultati «non
calibrati»: la regola direzionale con l'intervallo bootstrap nominale dava troppi verdetti sotto il nullo. In C i
falsi verdetti erano 20 su 400 con la regola di C; in C esteso 174 su 1000 nel primario MDI.

Qui cambia **solo la regola di decisione**, applicando la correzione (ii) del § 16 (soglie simulate). Dati, celle, rese,
modelli M0 e M5, generatore e statistiche γ₁₃ e γ₂₆ sono quelli congelati. Gli esiti originali «non calibrato» restano
gli esiti pre-registrati; questo è un riesame dichiarato.

## 1. Statistica e regola (fissate prima del ricalcolo)

- **Statistiche:** γ₁₃ (primaria, Δ = 13 CR) e γ₂₆ (controllo, Δ = 26 CR), stimate come nei protocolli congelati (minimi
  quadrati pesati di M5, pesi ΣΦ normalizzati).
- **Regola direzionale con soglie simulate:**
  - «resa minore associata a |Ṫ|» se γ₁₃ < c₁₃⁻ **e** γ₂₆ < c₂₆⁻;
  - «resa maggiore associata a |Ṫ|» se γ₁₃ > c₁₃⁺;
  - altrimenti «indeciso».
- **Soglie:** dalle repliche nulle di **calibrazione** (γ = 0, generatore congelato del rispettivo protocollo).
  - c₁₃⁺ è il quantile 97,5% di γ₁₃.
  - La coppia (c₁₃⁻, c₂₆⁻) si fissa come quantili inferiori **dello stesso livello q** per γ₁₃ e γ₂₆, con q scelto sulla
    calibrazione in modo che la frequenza congiunta di «resa minore» sia il 2,5%.
  - Quantili con `numpy.quantile(method="lower")` per le code inferiori e `method="higher"` per quella superiore.

## 2. Calibrazione, verifica, potenza

- **Repliche distinte:**
  - 1000 nulle di calibrazione, per fissare le soglie;
  - 1000 nulle di verifica, con semi distinti, per contare i verdetti direzionali;
  - le repliche con effetto per la potenza.

  Ogni replica rigenera le statistiche dai semi (i file esistenti conservano solo i conteggi).
- **Calibrato** se i verdetti direzionali nulli in verifica sono ≤ 62 su 1000: è la regola di C esteso, che passa nel
  96,2% dei casi a tasso vero 5%. Altrimenti «non calibrato».
- **Potenza** ricalcolata con la nuova regola:
  - per C esteso, come nel suo § 5: −20% con 1000 repliche (soglia di adeguatezza: limite inferiore di Wilson ≥ 80%);
    −10, −30 e −50% con 400 repliche, descrittive;
  - per C, le verità del suo protocollo (−10 … −50%).

  Il 54,1% di C esteso vale per la regola precedente e non si riusa.
- **Lettura:** solo se la verifica passa, il verdetto direzionale osservato si dichiara come «dopo ricalibrazione post
  hoc». «Indeciso» con potenza non adeguata si riporta come «non decidibile per potenza».

## 3. Semi, codice, ordine

- **Semi:** intervallo `37_860_000–37_869_999`, verificato libero il 17/12; si registra al congelamento.

  | Uso | Seme |
  |---|---|
  | C, calibrazione | 37_860_000 + r |
  | C, verifica | 37_861_000 + r |
  | C, potenza | 37_862_000 + 1000·slot + r |
  | C esteso, calibrazione | 37_865_000 + r |
  | C esteso, verifica | 37_866_000 + r |
  | C esteso, potenza | 37_867_000 + 1000·slot + r |

- **Codice:** `scripts/eq8_test5_recal.py`, che importa senza modificarli `eq8_c_test5.py` ed `eq8_c_extended.py` e ne
  riusa celle, generatore e statistiche. Ha selftest e prova a secco su risposta sintetica.
- **Ordine:** revisione di Codex fino ad ACCETTO, poi congelamento (via permanente), corsa unica, riconteggio di Codex e
  riga D.
- **Priorità:** il test non ritarda B1. Il calcolo è leggero, nell'ordine di qualche migliaio di fit di minimi quadrati
  su poche centinaia di celle.
