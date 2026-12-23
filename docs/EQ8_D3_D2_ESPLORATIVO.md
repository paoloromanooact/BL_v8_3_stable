# D3-R (terza famiglia) — fit osservato di M1/M2 esplorativo, fuori protocollo (bozza, 22/12/2026)

**Deviazione dichiarata dal protocollo `docs/PROTOCOL_EQ8_D3.md`, scritta prima della corsa.** Il protocollo (§ 6) prevede
il fit di M2 sui dati e Λ_obs solo se D1 e le verifiche di livello di D1b sono superati. Questo documento si usa **solo se D1
non procede** (`results/EQ8_D3/D1_NON_PROCEDE`: modello inadeguato, non calibrato, fit osservato fallito o instabile).
Compito `reviews/AUTONOMA_20261222_SERA/COMPITO.md`, passo 3: in quel caso il fit osservato si fa come deviazione
esplorativa dichiarata prima della corsa, con le stesse regole di lettura dei fit esplorativi di D-L
(`docs/EQ8_D_L_D2_ESPLORATIVO_20261222.md`, programma § 29.1) e di M-AQ (`docs/EQ8_D_MAQ_D2_ESPLORATIVO.md`, § 30). Non
modifica il protocollo né i suoi esiti. D3-R applica la chiusura letterale delle eq. (1)–(2) alla sorgente BL (dinamica D-L);
estensione dichiarata, post hoc e non cieca.

## Che cosa si fa

Script `scripts/eq8_d3_d2_exploratory.py` (usa il driver congelato `scripts/eq8_d3_dynamo.py` senza modificarlo; verifica la
ricevuta `results/EQ8_D3/FREEZE_D3.json`, la presenza di `D1_NON_PROCEDE` e di questo documento, di cui registra l'impronta):

1. Coppia di fit M1/M2 sui dati osservati con le regole numeriche del § 5 del protocollo, seme di Sobol 44_990_000 (M2 anche
   dall'ottimo di M1 con r = 0). Il fit di M1 deve riprodurre quello di D1 (ℓ entro 10⁻⁶): il controllo si fa **dopo
   entrambe le coppie** (che girano in parallelo); se non riproduce, lo script si ferma e lo registra senza riepilogo. Se il fit
   osservato di M1 di D1 era fallito, la riproduzione non è verificabile: lo script lo registra e non fa fit.
2. Stabilità: seconda coppia con il seme di Sobol 44_990_001 (quello del § 6 per D2), in parallelo alla prima. Λ_obs si
   dichiara «stabile» solo se i fit di M1 e di M2 sono stabili con entrambi i semi e |Λ₁ − Λ₂| ≤ 0,5; altrimenti «instabile».
3. Si riportano: Λ_raw = 2(ℓ₂ − ℓ₁) e Λ_obs (Λ_raw < −1 è un fallimento dell'ottimizzazione e non dà Λ; −1 ≤ Λ_raw < 0 si pone
   a 0), il guadagno Λ_raw/2, i parametri di M2 (contaminazione compresa), i bordi toccati, il regime al parametro di M2, AIC e
   BIC (un parametro in più: 27 contro 28; n = 2038 + 845 = 2883 osservazioni), le statistiche delle innovazioni di M2 accanto
   a quelle di M1 e, solo come descrizione, quelle per blocco di M2. τ̂ = √(r̂/q̂) solo se q̂ > 0, come numero interno.
4. Prodotti in `results/EQ8_D3_EXPLORATORY/` (separata da `results/EQ8_D3/`).

## Che cosa non si fa e come si legge

- **Restano validi gli esiti di D1**; l'adeguatezza di M2 e la potenza restano **non verificate** (D1b e D2b non eseguiti).
- **Nessuna soglia calibrata di Λ**: Λ_obs **non è un test**; non si confronta con χ² (bordi r = 0 e q = 0, filtro
  approssimato) né con soglie di altri passi.
- **τ non si pubblica**: nessuna copertura verificata (D3 non eseguito); τ̂ è un diagnostico interno.
- **Lettura ammessa:** descrittiva e condizionata a un modello che in D1 non ha superato il criterio: «nella famiglia D3-R,
  la forma 2 migliora/non migliora la log-quasi-verosimiglianza di Λ_raw/2 unità»; AIC e BIC solo descrittivi; nessuna
  affermazione sulle eq. (1)–(2), sull'eq. (8) o sulla sorgente BL oltre questo. Le righe della tabella D non cambiano.
- **Semi:** solo i due semi di Sobol registrati per D3 (44_990_000, 44_990_001), usati per lo scopo per cui sono registrati;
  nessuna simulazione.
- **Costo:** due coppie di fit in parallelo (durata misurata in D0; corsa breve, di sera o di notte).
- Riconteggio indipendente di Codex e di Claude dopo la corsa.
