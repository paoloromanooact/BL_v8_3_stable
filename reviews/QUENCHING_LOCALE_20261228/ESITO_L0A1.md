# Esito di L0-A1 — diagnostica della cadenza (28/12/2026)

Stato: riconteggio indipendente di Codex **CONFERMO** (mediane, conteggi ed esclusioni coincidono; `codex/RISPOSTA_CODEX_L0A1_ESITO_R1.txt`);
lettura ACCETTO con due modifiche puntuali, applicate.

Protocollo congelato `docs/PROTOCOL_LOCAL_DQ_L0A1.md` (diagnostica post hoc dichiarata; ricevuta 0c884a7); codice
`scripts/local_dq_l0a1.py` (SHA-256 41fde8fd…, ACCETTO di Codex, commit 2531bf1); corsa del 28/12 ore 17:00, 34 s, solo metadati
orari. Prodotti: `results/LOCAL_DQ_L0A1/` (R_BY_HARP.csv, RESULT.json, ACCESS.json). D-L1 conserva l'esito formale «no».

## 1. Risultati (M = 44 ore valide su 49, almeno 12 finestre per HARP–ramo)

| Variabile, ramo | HARP con R | R mediana | R 10°–90° perc. | HARP con R < 0,5 | R < 0 | pendenza max relativa, mediana |
|---|---|---|---|---|---|---|
| USFLUX, crescita | 641 | 0,81 | 0,23 – 0,97 | 115 (18 %) | 34 | 64 %/giorno |
| USFLUX, decadimento | 1 300 | 0,69 | 0,20 – 0,88 | 304 (23 %) | 74 | 26 %/giorno |
| AREA_ACR, crescita | 644 | 0,87 | 0,33 – 0,98 | 95 (15 %) | 27 | 55 %/giorno |
| AREA_ACR, decadimento | 1 309 | 0,86 | 0,33 – 0,97 | 201 (15 %) | 67 | 24 %/giorno |

- Esclusioni USFLUX: crescita 1 813 «poche_finestre», 16 «nessuna_12TAI», 13 «den_non_positivo»; decadimento 1 124, 26, 33.
  Il ramo di crescita su disco è spesso troppo breve per 12 finestre di 48 ore.
- Per emisfero (USFLUX): crescita N 0,80 (299 HARP), S 0,82 (313); decadimento N 0,68 (648), S 0,69 (600).
- Senza HARP con t_max al bordo: crescita 0,82 (532), decadimento 0,68 (1 206).
- Sensibilità: M = 40 → crescita 0,85 (734 HARP), decadimento 0,72 (1 451); M = 46 → 3 e 7 HARP (le quattro ore segnalate delle
  06 e 18 TAI in due giorni rendono quasi impossibile M ≥ 46: atteso).

## 2. Lettura (descrittiva)

- La cadenza giornaliera alle 12:00 TAI coglie in mediana circa l'80 % (crescita) e il 70 % (decadimento) della pendenza massima su
  48 ore di USFLUX osservata su disco; per l'area circa l'85–87 %. In circa un quinto delle regioni con R disponibile (18 % in
  crescita, 23 % in decadimento per USFLUX) la cadenza giornaliera perde più di metà della pendenza massima su disco.
- R confronta finestre di 48 ore con inizi diversi: misura la perdita dovuta alla **fase di campionamento**, non l'attenuazione
  delle variazioni più brevi di 48 ore, che resta non misurata da L0-A1.
- La pendenza massima relativa su 48 ore è in mediana 64 %/giorno in crescita e 26 %/giorno in decadimento per USFLUX: termine di
  confronto per il realismo del generatore geometrico di L2 (L2 § 2, confronto descrittivo prima del congelamento).
- Il campione con R disponibile è selezionato (regioni con un tratto su disco abbastanza lungo nel ramo): a M = 44, per USFLUX, R è
  disponibile per 641 su 2 483 HARP in crescita (26 %) e 1 300 in decadimento (52 %).
- (Codex) R misura quanta pendenza direzionale massima su finestre di 48 ore si conserva fissandone l'inizio alle 12 TAI.
  L'attenuazione delle variazioni più brevi di 48 ore resta fuori dalla misura. Per il confronto descrittivo di realismo in L2 § 2,
  applicare alle sequenze sintetiche gli stessi criteri di campionamento e disponibilità di R.
