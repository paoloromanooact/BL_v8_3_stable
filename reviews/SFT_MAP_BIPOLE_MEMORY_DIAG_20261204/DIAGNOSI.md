# Mappa–bipolo: diagnosi della memoria (4 dicembre 2026, Claude, via dell'utente)

Passaggi isolati (unità `systemd-run --user`, MemoryMax 8 GB / 4 GB, swap 0, un thread), codice congelato importato in sola
lettura dal worktree `BL_wt_mapbip` (HEAD 2d5ca52): nessuna modifica, nessun prodotto del pilota, nessun gate invocato.

## Causa (confermata)
`sft_core.gaussian_bipole` calcola le misure effettive del campo sommato (richieste dal protocollo §5; la griglia è una scelta
di implementazione dichiarata) su una calotta comune di raggio mezza separazione + 8 σ_max con passo σ_min/10: celle ≈ 2π (R/passo)².
Con σ ad area equivalente, una polarità con pochissimi pixel sopra 100 G ha σ di 0,01–0,03°, quindi passo ≈ 0,001–0,003°.

| HARP | posizione nel campione (perm_rank) | σ_area +/− (°) | mezza separazione (°) | celle |
|---:|---:|---|---:|---:|
| 7511 | 43 | 0,012 / 0,771 | 0,36 | 186 897 672 |
| 2303 | 27 | 0,761 / 0,017 | 1,29 | 119 322 040 |
| 380 | 36 | 0,021 / 0,962 | 1,04 | 111 505 471 |
| 6894 | 107 | 0,667 / 0,027 | 1,43 | 40 211 820 |
| 10851 | 23 | 0,040 / 0,593 | 0,70 | 11 842 125 |

Memoria misurata (tracemalloc, `STAGE2`): **180 byte per cella**, costante da 0,28 a 4,4 milioni di celle. Quindi 7511 ≈ 34 GB,
2303 ≈ 21 GB, 380 ≈ 20 GB, 6894 ≈ 7 GB. La 2303 è la 28ª regione elaborata: supera i 14 GB e spiega la morte a circa 14 minuti
in entrambe le corse del 3/12. È una singola allocazione, non una perdita. Le calotte per componente (deposito) restano a circa
40 000 celle, e le gaussiane a 2° e 4° sotto 100 000. Tutte le 72 HARP del campione hanno ingredienti `ok` a 100 G
(`STAGE1_CELLS.csv`).

## Rimedio proposto (emendamento A2, da scrivere e rivedere prima del rilancio)
Quadratura a blocchi di anelli radiali **sulla stessa griglia** (stesse celle, aree, normalizzazione prima della sovrapposizione):
un primo passaggio per le normalizzazioni delle due componenti, un secondo per il campo sommato e le sue somme (flussi, D,
vettori dei centroidi, momenti in sin λ). Prototipo `blocked_bipole_proto.py` (non congelato):
- contro `gaussian_bipole` + `field_measures` su 6 casi sintetici (anche polo e raccordo 0/360): angoli entro 6·10⁻¹¹°,
  flussi entro ~10⁻¹¹ relativo, D e D_bal entro 10⁻¹⁶ · D_scale (`blocked_check2.py`); stesso leading;
- HARP 7511 (187 M celle): **32,6 s, picco RSS 0,41 GB**.
Cambia solo l'ordine delle somme. Tocca `sft_core.py` (SHA vincolato dall'A1) e il runner: serve emendamento, revisione Codex,
nuovo congelamento e ricevuta prima del rilancio. Nessun cambiamento di σ, passo, raggio o definizioni.

## Nota interpretativa (non è parte del rimedio)
σ_area di 0,01–0,03° descrive una polarità di uno o pochi pixel sopra soglia: la sensibilità `B_gauss_area` per queste
regioni è quasi un bipolo puntiforme. Si riporta come limite, senza cambiare la regola congelata.
