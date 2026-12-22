# M-AQ (legge delle osservazioni estesa) — fit osservato di M1/M2 esplorativo, fuori protocollo (22/12/2026)

**Deviazione dichiarata dal protocollo congelato `docs/PROTOCOL_EQ8_D_MAQ.md` (rev. 3), scritta prima della corsa.** Il
protocollo (§ 6) prevede il fit di M2 sui dati e Λ_obs solo se D1 e le verifiche di livello di D1b sono superati. Questo
documento si usa **solo se D1 non procede** (`results/EQ8_D_MAQ/D1_NON_PROCEDE`: modello inadeguato, non calibrato, fit
osservato fallito o instabile). Gianluca, 22/12: «e poi puoi fare il fit anche con questo modello»; compito
`reviews/AUTONOMA_20261222/COMPITO.md`, passo 5: in quel caso il fit osservato si fa come deviazione esplorativa, con le
stesse regole di lettura del fit esplorativo di D-L (`docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md`, programma § 29.1). Non
modifica il protocollo né i suoi esiti. M-AQ è una chiusura secondaria, diversa dalla nota; post hoc e non cieco.

## Che cosa si fa

Script `scripts/eq8_maq_d2_exploratory.py` (usa il driver congelato `scripts/eq8_maq_dynamo.py` senza modificarlo; verifica
la ricevuta `results/EQ8_D_MAQ/FREEZE_MAQ.json`, la presenza di `D1_NON_PROCEDE` e di questo documento, di cui registra
l'impronta):

1. Coppia di fit M1/M2 sui dati osservati con le regole numeriche del § 5 del protocollo, seme di Sobol 44_790_000 (M2 anche
   dall'ottimo di M1 con r = 0). Il fit di M1 deve riprodurre quello di D1 (ℓ entro 10⁻⁶): il controllo si fa **dopo
   entrambe le coppie** (che girano in parallelo); se non riproduce, lo script si ferma e lo registra senza riepilogo. Se il
   fit osservato di M1 di D1 era fallito, la riproduzione non è verificabile: lo script lo registra e non fa fit.
2. Stabilità: seconda coppia con il seme di Sobol 44_790_001 (quello del § 6 per D2), eseguita in parallelo alla prima.
   Λ_obs si dichiara «stabile» solo se i fit di M1 e di M2 sono stabili con entrambi i semi e |Λ₁ − Λ₂| ≤ 0,5;
   altrimenti «instabile», registrato.
3. Si riportano: Λ_raw = 2(ℓ₂ − ℓ₁) e Λ_obs (Λ_raw < −1 è un fallimento dell'ottimizzazione e non dà Λ; −1 ≤ Λ_raw < 0
   si pone a 0), il guadagno Λ_raw/2, i parametri di M2, i bordi toccati, il regime al parametro di M2, AIC e BIC (un
   parametro in più: 21 contro 22; n = 2038 + 845 = 2883 osservazioni), le statistiche delle innovazioni di M2 accanto a
   quelle di M1 e, solo come descrizione, quelle per blocco di M2. τ̂ = √(r̂/q̂) solo se q̂ > 0, come numero interno.
4. Prodotti in `results/EQ8_D_MAQ_EXPLORATORY/` (separata da `results/EQ8_D_MAQ/`).

## Che cosa non si fa e come si legge

- **Restano validi gli esiti di D1**; l'adeguatezza di M2 e la potenza restano **non verificate** (D1b e D2b non eseguiti).
- **Nessuna soglia calibrata di Λ**: Λ_obs **non è un test**; non si confronta con χ² (bordi r = 0 e q = 0, filtro
  approssimato) né con soglie di altri passi.
- **τ non si pubblica**: nessuna copertura verificata (D3 non eseguito); τ̂ è un diagnostico interno. In D0 entrambi i
  record sintetici da M2 davano q̂ = 0 (τ non finito): anche un τ̂ finito qui non avrebbe copertura nota.
- **Lettura ammessa:** descrittiva e condizionata a un modello che in D1 non ha superato il criterio: «nella famiglia M-AQ
  con la legge delle osservazioni estesa, la forma 2 migliora/non migliora la log-quasi-verosimiglianza di Λ_raw/2 unità»;
  AIC e BIC solo descrittivi; nessuna affermazione sulle eq. (1)–(2), sull'eq. (8) o sulla sorgente BL (M-AQ non applica le
  eq. 1–2 alla sorgente). Le righe della tabella D non cambiano.
- **Semi:** solo i due semi di Sobol registrati per M-AQ (44_790_000, 44_790_001), usati per lo scopo per cui erano
  registrati; nessuna simulazione.
- **Costo:** due coppie di fit in parallelo, ≈ 30–45 minuti su due processi (corsa breve).
- Riconteggio indipendente di Codex e di Claude dopo la corsa.
