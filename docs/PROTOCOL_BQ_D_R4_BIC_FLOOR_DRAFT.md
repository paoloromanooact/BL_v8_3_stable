# BQ-D R4 — confronto BIC del flusso con la dispersione modellata (BOZZA, non congelata)

2 dicembre 2026, Claude, con le scelte di Codex dello stesso giorno. Si congela con una ricevuta locale prima di leggere i
tilt osservati.

**Non cieca, dichiarato:** scritta dopo BQ-D fase 1 (D3 favorito su D1 in L1), il §5 completo (G_floor 4/20: il confronto
L1 senza pavimento dà falsi positivi quando il flusso agisce solo sulla dispersione), A1–A4, R1 (+8,32 ± 3,28, p = 0,015)
e R2 (+7,90 ± 3,44, p = 0,025). Nel fit osservato di BQ-D il pavimento σ̂_a di D6 era al bordo inferiore.

## Domanda

Con un modello che include il **pavimento di dispersione** (la componente che generava i falsi positivi in G_floor), la
selezione di modelli con il BIC favorisce ancora il termine del flusso nella pendenza media di Joy?

## Modelli (L1 di BQ-D, stessa verosimiglianza gaussiana profilata GLS)

- **D6:** celle × s, a·s; varianza con la dispersione dipendente dal flusso di L1 e il pavimento σ_a (come in BQ-D).
- **D7 = D3 + pavimento:** come D6 più ℓ·s nella media.
- Differiscono per il solo termine del flusso nella media; stesse partenze (`bq_d_l1.starts_for(True)`), stessi limiti
  (`L1.BOUNDS` più il limite del pavimento), stesso criterio di ottimo confermato.

## Confronto e lettura

- ΔBIC = BIC(D7) − BIC(D6) = −2(ℓ̂_D7 − ℓ̂_D6) + ln n, con le tre penalità di BQ-D: N_CR = 221, N_regioni = 394 (celle
  CR × emisfero), N_record = 2485 (sensibilità euristica della penalizzazione dichiarata).
- **Rilevazione:** ΔBIC < 0 con tutte e tre le penalità e ottimi di D6 e D7 confermati e finiti.
- **Non conclusivo:** un ottimo non confermato o non finito, oppure massimo di D7 sotto quello di D6 oltre 10⁻³ (D7 contiene
  D6). D7 deve avere esattamente un parametro in più di D6.
- Ottimi al bordo (σ̂_a o altri parametri) dichiarati nel risultato.
- Si riportano log-verosimiglianze, k, ΔBIC per penalità, β̂_ℓ e β̂_a di D7 con errori GLS condizionati, σ̂_a.

## Calibrazione sintetica (prima della ricevuta)

- Generatori del §5 (`bq_d_l1.GENERATORS`), stessa funzione di `bq_d_l1.simulate`; semi nuovi
  `default_rng(36_497_000 + 100·indice del generatore + replica)`, repliche 0–19.
- **Soglia del §5:** sotto G_none, G_a e G_floor, rilevazioni false + confronti non conclusivi **≤ 3 su 20**,
  separatamente per ciascuno. Potenza riportata sotto G_l e G_l_small.
- Se un nullo supera la soglia: il confronto osservato non si legge come rilevazione.
- Il verdetto si riconta dai file delle repliche al momento della lettura. Ogni file registra la provenienza (impronte
  di codice e input); alla ripresa un file esistente si riusa solo se nome, generatore, replica, seme e provenienza
  coincidono. La ricevuta lega esattamente i 100 file che il riconteggio legge (revisione di Codex).
- Una prima calibrazione senza provenienza nei file è stata interrotta dopo 4 repliche e conservata come
  `reviews/BQ_D_R4_CALIBRATION_20261202_ABORTED_NO_PROVENANCE` (non usata).

## Ricevuta

Schema `bq-d-r4-local-v1`: campi non vuoti, ora con fuso, impronte di protocollo, codice con dipendenze, input e file
della calibrazione. Costo: calibrazione circa 25 minuti su 4 processi; dato osservato circa 1 minuto.

## Esito della calibrazione (2 dicembre, 17:20; nessun dato osservato letto)

`reviews/BQ_D_R4_CALIBRATION_20261202` (100 repliche con provenienza, circa 86 s l'una): **non calibrato.**

| Generatore | Rilevazioni del flusso | Non conclusivi | Eventi (soglia ≤ 3) |
|---|---:|---:|---:|
| G_none | 0 | 2 | 2 |
| G_a | 0 | 2 | 2 |
| **G_floor** | **0** | **9** | **9** |
| G_l (potenza) | 7 | 3 | — |
| G_l_small (potenza) | 3 | 3 | — |

- Con il pavimento modellato in entrambi i modelli **non ci sono false rilevazioni** sotto nessun nullo, G_floor compreso.
- Il superamento della soglia viene dai **confronti non conclusivi**: con il pavimento l'ottimo di D6 e/o D7 non è
  confermato dalle 20 partenze in 9 repliche su 20 sotto G_floor (problema numerico dell'ottimizzazione, non falsi positivi).
- Per la regola fissata, il confronto osservato non si leggerebbe come rilevazione: R4 non viene eseguito sui dati.
- Possibile emendamento tecnico (più partenze per confermare gli ottimi, nuova calibrazione con semi nuovi, circa 1,5 ore
  su 4 processi): rinviato, perché la domanda è già coperta da R1 e R2 con inferenza calibrata e la priorità passa alla
  catena sorgente BL → campo polare.
