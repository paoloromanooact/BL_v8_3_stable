# Due conteggi di fattibilità sui metadati (Claude, 9 dicembre 2026)

Solo metadati SHARP orari (`data/sharp/metadata`, 1.063.460 righe con LON_FWT e USFLUX finiti, 8.271 HARP) e nomi dei file
Br locali. Nessuna mappa letta, nessuna misura, nessun risultato. Escluse le 72 HARP del campione SFT (24 di sviluppo e 48
di verifica). Servono a decidere se valga la pena scrivere due protocolli.

## (a) Campione «dopo il picco» per la previsione locale SFT

Per ogni HARP: massimo di USFLUX entro |LON_FWT| ≤ 60°, poi le righe orarie successive entro ±60°.

| Dopo il massimo, entro ±60° | HARP | Terzili del flusso al picco (basso / medio / alto) |
|---|---|---|
| almeno 1 giorno | 4.521 | 928 / 1.811 / 1.782 |
| almeno 4,5 giorni | 2.734 | 132 / 1.017 / 1.585 |

Su 7.850 HARP con almeno una riga entro ±60°; in 1.799 il picco cade oltre 40° di longitudine ovest. Un campione dopo il
picco è quindi **disponibile nel tempo**, soprattutto per flussi medi e alti; per un confronto con SFT resta da verificare il
gap effettivo (1,5–4,5 giorni), oltre a qualità, area comune e indipendenza per famiglia (precisazione di Codex). Le
mappe vanno scaricate (le coppie attuali sono state scelte al massimo di USFLUX). Prima di un protocollo vanno applicati gli
stessi filtri del campione SFT (area di C, qualità, famiglie, indipendenza dalle 72 HARP già usate).

## (b) Coppie e terne a 1–2 ore vicine al meridiano, per l'errore osservativo

Dai nomi dei file Br locali (`data/sharp/fits`, `fits_daily`, `fits_p3`; stessa serie hmi.sharp_cea_720s):

| Insieme | Numero |
|---|---|
| Coppie consecutive entro 2 h, fuori dal campione SFT | 802 in 761 HARP (Δt 1 h: 380; 2 h: 422) |
| di cui con \|LON\| del primo istante ≤ 10° / 20° / 30° | 540 / 597 / 648 |
| di cui con **entrambi** gli istanti entro ±10° / ±20° / ±30° | 535 / 593 / 645 (Codex) |
| Terne entro 2,5 h con passo ≥ 36 minuti | 2 |

Le coppie vengono soprattutto dall'incrocio fra il record primario vicino al meridiano (`fits`) e il record giornaliero
delle 12:00 (`fits_daily`): 503 coppie dopo l'esclusione delle 72 HARP (517 prima; gli altri incroci sono contati prima
dell'esclusione: 174 da `fits` con se stesso, 125 da `fits` e `fits_p3`). Correzione di Codex.

**Riconciliazione con l'inventario iniziale (Codex):** a parità di soglia ±10°, il passaggio è 124 → 535 → 540: 124 coppie
nelle 299 nominali iniziali con entrambi gli istanti entro ±10° (l'esclusione delle 72 HARP non lo cambia); 535 con i
file di oggi (l'aggiunta di `fits_daily` porta il bacino da 298 a 802 coppie); 540 usando il solo primo istante.

**Perché il rapporto C del 27/11 aveva coppie lontane dal meridiano:** allora le coppie vicine al meridiano appartenevano
al bacino osservativo SFT (1.020 HARP), escluso per intero per non contaminare il campione futuro; restavano 263 coppie,
82 selezionate, a 48° di mediana dal meridiano. Ora il campione SFT è fissato (72 HARP) e la verifica è chiusa: le coppie
vicine al meridiano delle altre HARP **si possono usare**, con un protocollo nuovo. Le terne richiedono uno scaricamento
(la serie ha cadenza 12 minuti; in locale ce ne sono solo 2).

## Conseguenze

- Errore osservativo: una stima con coppie vicine al meridiano è fattibile subito con i file locali (circa 540–600 coppie);
  per togliere l'evoluzione lineare servono terne, quindi uno scaricamento mirato.
- Previsione dopo il picco: fattibile in numero; richiede selezione, scaricamento e un protocollo congelato prima dei
  punteggi.
- Nessuna delle due è sul percorso critico (D3–D1, B1, verifica polare a più origini).
