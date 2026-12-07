# 3a-a — autorevisione di Claude del codice (7 dicembre 2026; Codex senza token)

Codice `scripts/tilt_flux_lon_synth.py`; bozza §6; selftest 12/12.

## Controllato rispetto alla bozza e ai punti bloccanti di Codex del 6/12
1. **Riuso del 3a senza modifiche:** campioni, ancore, valori osservati e controllo degli ingressi vengono dallo script
   congelato; il generatore è quello archiviato (`beta_pre = beta_post` = pendenza entro, `beta_b` = fra).
2. **N0 = 3a allo stesso seme** (bloccante di Codex): ordine delle estrazioni mantenuto (simulate, poi i due vettori normali
   del 3a non usati); uguaglianza entro 10⁻¹² su due repliche.
3. **a₁ come scala di sensibilità** (bloccante di Codex): distorsione con a = 1 residualizzata come σ_T nel 3a (effetti HARP,
   LON e LON² sulle epoche riservate a ±50°), riferimenti ℓ̄_h e ℓ_ref fissati sul campione riservato; DS a 40–50° = σ_T(45°)
   entro 10⁻⁹ per FLw e FLa.
4. **T38 pulito nelle due finestre con Δ_T38** (bloccante di Codex): +3,810 a ±50° e +3,846 a ±40°; gli scenari T38 si
   confrontano con T38 (spostamento appaiato) e l'attenuazione richiede il quantile 97,5 % sotto zero e P(Δ ≤ −2,17) ≥ 0,05.
5. **Uscite:** conteggi ed errore Monte Carlo accanto a ogni probabilità, compresa P(R1 e R2); N0 nella stessa tabella;
   scenario non valido con anche una sola replica non finita; lettura del §3.7 calcolata nel META.
6. **Cancello:** testo congelato, impronte dello script, del 3a, del modulo archiviato e degli ingressi, seme, approvazione,
   commit completo antenato di HEAD, albero pulito, cartella nuova.

## Aperto
- Le ampiezze sono grandi (a₁ ≈ 60 e 38 gradi per dex): come scritto nella bozza, sono una scala di sensibilità, non una stima.
- La parte (b) descrittiva per fasce non è in questo script (legge il tilt reale: va dopo la revisione del testo).
- Seme 36_810_000–36_810_999 da registrare nell'addendum al congelamento.

## Parte (b) — `scripts/tilt_contrast_lon_bands.py` (selftest 9/9, tilt sintetici)
- Le fasce partizionano W (50° incluso nell'ultima); conteggi, leva e regioni in più fasce verificati a mano.
- Le righe «tutte» dei contributi coincidono con lo stimatore su C e su W; le due partizioni coprono C e W.
- Pochi dati o rango insufficiente → NaN con stato, mai sostituito. Riferimento letto dall'archivio, non ricalcolato.
- Il cancello richiede lo stesso testo congelato della parte (a); la corsa legge il tilt osservato.
