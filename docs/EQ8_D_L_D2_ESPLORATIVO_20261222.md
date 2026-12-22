# D-L — fit osservato di M2 esplorativo, fuori protocollo (22/12/2026)

**Deviazione dichiarata dal protocollo congelato `docs/PROTOCOL_EQ8_D_L.md` (rev. 6).** Il protocollo (§ 5) prevede il fit
di M2 sui dati e Λ_obs solo se D1 e le verifiche di livello di D1b sono superati. D1 ha dato «modello inadeguato» e «non
calibrato» (programma § 29), quindi D1b e D2 non si eseguono. Il 22/12 Gianluca ha chiesto di fare comunque il fit
(«fai il fit ora»). Questo documento lo registra come **analisi esplorativa, descrittiva, scritta prima della corsa**; non
modifica il protocollo né i suoi esiti, che restano «modello inadeguato».

## Che cosa si fa

Script `scripts/eq8_dl_d2_exploratory.py` (usa `scripts/eq8_dl_dynamo.py` congelato, senza modificarlo; verifica la ricevuta
`results/EQ8_D_L/FREEZE_DL.json` e la presenza di `D1_NON_PROCEDE`):

1. Coppia di fit M1/M2 sui dati osservati con le regole numeriche del § 4 (Sobol 44_690_000, M2 anche dall'ottimo di M1
   con r = 0). Il fit di M1 deve riprodurre quello di D1 (ℓ entro 10⁻⁶); altrimenti lo script si ferma.
2. Stabilità: seconda coppia con il seme di Sobol 44_690_001 (quello previsto dal § 5 per D2). Λ_obs si dichiara
   «stabile» solo se i fit di M1 e di M2 sono stabili con entrambi i semi e |Λ₁ − Λ₂| ≤ 0,5 (criterio di D1b);
   altrimenti «instabile», registrato (Codex, giro 1).
3. Si riportano: Λ_obs = 2(ℓ₂ − ℓ₁), parametri di M2, bordi toccati, regime al parametro di M2, AIC e BIC (un parametro
   in più; n = numero di osservazioni di b e di a), e le statistiche delle innovazioni di M2 accanto a quelle di M1 (per
   vedere se la forma 2 cambia le discrepanze di D1). τ̂ = √(r̂/q̂) solo se q̂ > 0, come numero interno.
4. Prodotti in `results/EQ8_D_L_EXPLORATORY/` (separata da `results/EQ8_D_L/`).

## Che cosa non si fa e come si legge

- **Restano validi entrambi gli esiti di D1**, «modello inadeguato» e «non calibrato»; l'adeguatezza di M2 e la potenza
  restano **sconosciute** (D1b e D2b non eseguiti).
- **Nessuna soglia calibrata di Λ** (D1b non eseguito): Λ_obs **non è un test**; non si confronta con χ² (il bordo r = 0 e
  il filtro approssimato rendono la distribuzione nulla ignota) né con soglie di altri passi.
- **τ non si pubblica**: nessuna copertura verificata (D3 non eseguito); τ̂ è un diagnostico interno.
- **Lettura ammessa:** descrittiva e condizionata a un modello inadeguato: «nella famiglia D-L, che non riproduce la
  struttura delle innovazioni, la forma 2 migliora/non migliora la log-quasi-verosimiglianza di Λ_raw/2 unità»; AIC e BIC
  solo descrittivi; nessuna
  affermazione su eq. (1)–(2) o sull'eq. (8). Le righe della tabella D non cambiano.
- **Semi:** solo i due semi di Sobol già registrati per D-L (44_690_000, 44_690_001), usati per lo scopo per cui erano
  registrati; nessuna simulazione.
- **Costo:** due coppie di fit, ≈ 15–30 minuti su un processo (corsa breve di giorno).
- Riconteggio indipendente di Codex dopo la corsa.
