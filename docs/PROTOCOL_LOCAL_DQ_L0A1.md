# Protocollo L0-A1 — diagnostica della cadenza (R con finestre che saltano le ore segnalate) — rev. 2 CONGELATA il 28/12/2026 (ACCETTO di Codex al giro 2)

Stato: **congelato** il 28/12/2026 (ricevuta `docs/PROTOCOL_LOCAL_DQ_L0A1_FREEZE.json`, ACCETTO di Codex `reviews/QUENCHING_LOCALE_20261228/codex/RISPOSTA_CODEX_L0A1_R2.txt`). Diagnostica **post hoc dichiarata**: nasce dall'esito di L0 (`reviews/QUENCHING_LOCALE_20261228/
ESITO_L0.md` § 3–4), dove R del § 9 di `docs/PROTOCOL_LOCAL_DQ_L0.md` è risultato non valutabile (3 HARP per ramo) perché le ore 06 e
18 TAI sono quasi sempre segnalate in QUALITY (0x10000, 0x10400) e nessuna finestra di 49 ore consecutive valide esiste. Codex
l'ha accettata come verifica eventuale (risposta TUI sull'esito L0): «stessa regola di ammissibilità per numeratore e denominatore,
gestione degli estremi e copertura minima per ramo, fissate prima del calcolo». Richiesta di Gianluca del 28/12: farla ora.
**Non cambia** l'esito formale di D-L1 («no») né L0. Nessuna grandezza BL viene letta (solo metadati orari).

## 1. Scopo
Misurare quanto la cadenza giornaliera alle 12:00 TAI appiattisce le pendenze massime su 48 ore di USFLUX e AREA_ACR su disco, per
regione e ramo. Usi: (a) lettura di un eventuale esito nullo alle giornaliere; (b) **termine di confronto per il realismo del
generatore geometrico di L2** (le sequenze sintetiche devono dare R e pendenze relative compatibili con quelli osservati);
(c) pianificazione dell'analisi a 3 ore.

## 2. Ingressi
Gli stessi di L0 § 1.3 e § 5: metadati orari (HARPNUM, T_REC, QUALITY, LON_FWT, USFLUX, AREA_ACR), HARP di `DAILY_SELECTION.csv`,
t_max (primo massimo orario valido di USFLUX a |LON| ≤ 60°), emisfero e HARP con t_max al bordo, ricalcolati con le funzioni di
`scripts/local_dq_l0.py` (importate, non modificate). Ora valida: QUALITY ∈ {0, 0x80}, USFLUX > 0, variabile finita.

## 3. Finestra ammissibile (stessa regola per numeratore e denominatore)
Finestra [s, s + 48 h] su ore intere, per HARP, ramo e variabile, ammissibile se:
1. gli **estremi** s e s + 48 h sono ore valide con |LON_FWT| ≤ 50°;
2. **nessuna ora** della finestra con un record nei metadati ha |LON_FWT| > 50° (la finestra sta tutta nel tratto su disco);
3. almeno **M = 44** delle 49 ore sono valide e a |LON| ≤ 50° (ammette le 4 ore segnalate delle 06 e 18 TAI in due giorni più una
   mancante);
4. ramo stretto come L0 § 5: crescita se s + 48 h < t_max, decadimento se s > t_max.
Pendenza direzionale: (X(s + 48 h) − X(s)) / 48 h, col segno invertito in decadimento. **Numeratore**: massimo sulle finestre
ammissibili con s alle 12:00 TAI; **denominatore**: massimo su tutte le finestre ammissibili. R = numeratore / denominatore.

## 4. Copertura minima e disponibilità
(Codex, giro 1) «Usare i record esatti a s e s+48 h, senza interpolazione. Un record oltre 50° esclude la finestra anche se QUALITY
lo scarta. Le ore mancanti o con longitudine non finita non contano fra le M valide. Dalle stesse finestre ammissibili ricavare il
massimo complessivo e quello con s alle 12 TAI. Richiedere almeno 12 finestre complessive, almeno una alle 12 TAI e denominatore
positivo.» Altrimenti R indisponibile con motivo (`poche_finestre`, `nessuna_12TAI`, `den_non_positivo`). Numeratore negativo non
escluso.

## 5. Prodotti
(Codex, giro 1) «A parità di pendenza massima scegliere la finestra con inizio più precoce. Riportare la pendenza relativa di quella
finestra come 100 × 24 h × pendenza / X(s), in %/giorno, solo se X(s) > 0. Riportare a parte il numero di R < 0, che indicano una
pendenza giornaliera di segno opposto alla direzione del ramo. D-L1 conserva l'esito formale “no”.»
`results/LOCAL_DQ_L0A1/`: `R_BY_HARP.csv` (HARP, emisfero, t_max al bordo, ramo, variabile, n finestre, n alle 12 TAI, numeratore,
denominatore, R, motivo; anche la pendenza massima relativa = denominatore / X(s) della finestra che lo realizza, in %/giorno);
`RESULT.json`: per ramo × variabile (e per emisfero): numero di HARP disponibili ed escluse per motivo, mediana di R (un voto per
HARP), quantili 10/25/50/75/90 di R e della pendenza massima relativa; varianti senza HARP al bordo; **sensibilità** M = 40 e M = 46.
`ACCESS.json` con file e colonne lette. Lettura **descrittiva**: «la cadenza giornaliera coglie in mediana una frazione R della
pendenza massima su 48 ore osservata su disco»; R < 0,5 si riporta come «la cadenza giornaliera perde più di metà della pendenza
massima su disco», senza conseguenze automatiche su D-L1.

## 6. Codice e revisione
`scripts/local_dq_l0a1.py` (nuovo; importa `local_dq_l0`), `--selftest` (serie oraria sintetica con ore 06/18 segnalate: finestra
ammessa con M = 44 e rifiutata con 3 ore mancanti in più; picco perso dal sottoinsieme alle 12 TAI → R < 1; finestra a cavallo di
t_max esclusa; finestra con un'ora a |LON| > 50° esclusa; stessa regola al numeratore e al denominatore). Nessun seme. Congelamento
dopo l'ACCETTO di Codex; codice rivisto da Codex prima della corsa; riconteggio di Codex sull'esito.
