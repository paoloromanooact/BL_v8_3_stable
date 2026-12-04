# Pilota SFT mappa–bipolo — emendamento A2 (numerico, memoria)

Stato: **congelato** (commit di congelamento, SHA di questo testo e impronte del codice nella ricevuta
`docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT_AMENDMENT_A2_FREEZE.json`); scritto da Claude il 4 dicembre 2026 dopo la revisione del codice di Codex
(`/tmp/bl_mapbip_a2_review_20261204/REVISIONE_PER_CLAUDE.md`). Emenda la sola implementazione delle misure effettive delle
sensibilità gaussiane (§5 del protocollo congelato `docs/PROTOCOL_SFT_MAP_BIPOLE_PILOT.md`, SHA 380b7982…), con l'A1
congelato (SHA d48ef719…) come genitore. Protocollo e A1 restano intatti. Non autorizza corse.

## 0. Perché (non cieco, dichiarato)

Le due corse osservate del 3 dicembre (18:00 e 18:33) sono state fermate per memoria dopo circa 14 minuti, prima di scrivere
qualsiasi prodotto: **nessun risultato osservativo** del pilota esiste né è stato letto, e nessuno viene accettato da quelle
corse. La diagnosi (`reviews/SFT_MAP_BIPOLE_MEMORY_DIAG_20261204/DIAGNOSI.md`) ha letto gli ingredienti a 100 G delle 72 HARP
del campione (σ ad area equivalente, separazioni, numero di celle) e, per la HARP 7511, le misure effettive della
sensibilità `B_gauss_area` (flussi, separazione, tilt) calcolate dal prototipo: nessun dipolo trasportato, nessun rapporto,
nessun prodotto del pilota.

Causa: le misure effettive del campo gaussiano sommato sono calcolate su una calotta comune intorno al punto medio (raggio
mezza separazione + 8 σ_max, passo σ_min/10, scelta di implementazione dichiarata nel runner). Con σ ad area equivalente di
0,01–0,03° per polarità di pochi pixel la calotta arriva a 187 milioni di celle (HARP 7511; 2303: 119 M; 380: 112 M;
6894: 40 M), a circa 180 byte per cella.

## 1. Che cosa cambia

- Solo la **quadratura diagnostica della calotta comune**: stesse celle (stessi assi, anelli, settori, aree sferiche
  esatte), stessa normalizzazione di ciascuna componente **sull'intera calotta prima della sovrapposizione**, calcolata a
  blocchi di anelli radiali (`BLOCK_CELLS` = 2 000 000) in **due passaggi**: (1) le due normalizzazioni; (2) il campo sommato
  e le somme delle misure di `field_measures` (flussi, D, vettori dei centroidi, momenti in sin λ, latitudine media).
  Funzione `sft_core.gaussian_bipole_effective`; `gaussian_bipole` resta invariata.
- Cambia solo l'ordine delle somme in virgola mobile.

## 2. Che cosa non cambia

Il deposito in s delle due componenti (calotte proprie di 8σ, passo σ/10), l'evoluzione SFT, i trasporti, i tempi, le
soglie, le rappresentazioni, le definizioni delle misure, la convergenza e i criteri dell'A1, il campione e la lettura.

## 3. Equivalenza e memoria (verifiche già eseguite, sintetiche)

- Selftest di `sft_core` (30/30): 7 casi (separati, sovrapposti come il caso di Codex, raccordo 0/360, larghezze diverse,
  polo, equatore, σ piccolo e separazione piccola) × 2 dimensioni di blocco (2 000 000 e 997, un anello per blocco):
  stesso stato, stesso leading, stesso numero di celle; differenze massime: flussi 8,9·10⁻¹⁶ Φ̄, D e D_bal 6,8·10⁻¹⁶ D_scale,
  angoli 6,5·10⁻¹⁰°. **Tolleranze fissate:** flussi ≤ 10⁻⁹ Φ̄, D e D_bal ≤ 10⁻¹² D_scale, angoli ≤ 10⁻⁸°.
- Controllo indipendente di Codex su 3 casi aggiuntivi (blocchi di 3277 celle): stesso numero di celle e leading, scarto
  angolare massimo 3,3·10⁻¹¹°.
- Memoria: caso sintetico di 15,8 M celle con picco tracciato 0,32 GB (sulla griglia intera ~3 GB); geometria della HARP
  7511 (187 M celle): 32,6 s e picco RSS 0,41 GB, contro ~34 GB stimati.

## 4. Provenienza e uscite

- Cartella di uscita dedicata `results/SFT_MAP_BIPOLE_PILOT_A2` (riconteggio in `results/SFT_MAP_BIPOLE_PILOT_A2_RECOUNT`).
- Ricevuta A2 con campi obbligatori, tutti SHA-256 espliciti (valori mancanti o malformati rifiutati prima di qualsiasi
  confronto): `sha256` (questo testo), `parent_sha256` e `parent_receipt_sha256` (A1 e sua ricevuta), `sft_core_sha256`,
  `runner_sha256` (`scripts/sft_map_bipole_pilot.py`), `recount_sha256` (`scripts/sft_map_bipole_pilot_recount.py`),
  `freeze_commit` (antenato del commit della corsa, contenente questo testo), `not_blind` (testo non vuoto).
- Il gate del runner verifica testo, nucleo e runner contro la ricevuta A2; il riconteggio verifica nucleo e runner al
  commit della corsa contro ricevuta e META, e la propria impronta contro `recount_sha256`. L'SHA del nucleo nella
  ricevuta A1 resta come storico ed è sostituito da quello dell'A2.
- Selftest del runner e del riconteggio sintetici, con i controlli della ricevuta A2 (campi mancanti, impronte malformate,
  genitore sbagliato, commit non antenato).
