# BQ-D R2 — dipendenza dal flusso a parità di classe rispetto al massimo di flusso osservato: esito (2 dicembre 2026)

Ricevuta `reviews/BQ_D_R2_FREEZE_20261202/RECEIPT.json` (SHA-256 09d955cc…, commit 0cc1f94, via dell'utente «via per R2»),
corsa 16:26:49–16:26:53. Inferenza: wild cluster bootstrap ristretto (999 repliche, gruppi emisfero × 10 rotazioni),
calibrato prima della ricevuta (rifiuti su 200 sotto G_none 6, G_a 13, G_floor 8; potenza 123/200 a β_ℓ = −5).
Fase dai metadati: 791 HARP in emersione, 124 vicino al massimo (riferimento), 1570 dopo il massimo. Non cieca.

## Esito principale

| Modello | β̂_ℓ (gradi per decade di flusso) | p bootstrap | p t CR1 | Lettura |
|---|---|---:|---:|---|
| D3 + classi di fase | **+7,90 ± 3,44** | **0,025** | 0,027 | **l'associazione positiva resta rilevabile dopo l'aggiustamento per le classi rispetto al massimo di flusso osservato** |

## Varianti (descrittive)

| Variante | β̂_ℓ | p bootstrap | Note |
|---|---|---:|---|
| fase continua f | +7,98 ± 3,59 | 0,040 | rilevata |
| classi + f | +7,48 ± 4,30 | 0,098 | non rilevata (stima simile, errore maggiore) |
| **modello di R1 con il bootstrap** | **+8,32 ± 3,28** | **0,012** | R1 regge all'inferenza più conservativa |

## Coefficienti di fase (descrittivi)

Differenza della pendenza di Joy rispetto a «vicino al massimo»: in emersione +4,08 ± 7,14; dopo il massimo −3,92 ± 6,15;
fase continua +2,76 ± 9,82. **Poco precisi:** errori di 6–10 gradi; i coefficienti di fase sono poco precisi. (Gli errori riguardano il coefficiente della pendenza di Joy; Will 2024 riporta
una differenza di tilt medio, e il confronto richiederebbe una latitudine o una distribuzione di latitudini comune.) Il
nostro indicatore di fase è approssimativo (massimo di USFLUX entro ±60°, possibili effetti di proiezione) e la classe di riferimento ha
solo 124 HARP. Il coefficiente dell'attività resta −6,01 ± 2,61 (descrittivo, non calibrato).

## Lettura

- L'associazione resta rilevabile dopo l'aggiustamento per le classi rispetto al massimo di flusso osservato: il
  coefficiente passa da +8,32 a +7,90 gradi per decade, quindi l'aggiustamento cambia poco la stima. Il ruolo della fase
  fisica di emersione resta aperto.
- R1 regge al wild cluster bootstrap (p = 0,012).
- L'effetto di fase in sé non è misurabile con questi dati e questo indicatore: R2 esclude che la fase **come misurata
  qui** spieghi la dipendenza dal flusso, non che la fase sia irrilevante.
- **A 16°, un flusso dieci volte maggiore è associato a un tilt medio maggiore di 2,18 ± 0,95°.**

## Correzioni dopo la revisione di Codex (arrivata dopo la corsa, 2 dicembre)

1. **Formulazione:** la quantità misurata è la classe del record primario rispetto al **massimo di flusso osservato**
   (entro ±60°); la fase fisica di emersione resta approssimata. Il bootstrap raggruppa per **emisfero × blocco di 10
   rotazioni**, quindi lascia separati gli emisferi.
2. **Seme del bootstrap osservato:** `default_rng(36_496_999)` coincide con il seme della risposta sintetica G_floor,
   replica 199. I due usi sono indipendenti (pesi di Rademacher sul dato osservato contro rumore di una replica
   sintetica), quindi non c'è dipendenza statistica, ma il seme andava dedicato e registrato. Errore Monte Carlo di
   p = 0,025 con 999 repliche: √(0,025·0,975/999) ≈ 0,005, quindi un altro seme darebbe p circa fra 0,015 e 0,035 e
   lo stesso verdetto. Il dato non è stato riletto.
3. **Riconteggio della calibrazione da p < 0,05:** verificato da Claude sul CSV (tutti i p finiti, flag coincidenti con
   p < 0,05; rifiuti invariati). Il codice congelato conta i flag; una versione futura conterà direttamente da p.
