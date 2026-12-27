# Esito di P11a — effetto minimo rilevabile (MDE) e diagnostica di disegno (27/12/2026)

**Nota di aprile:** § 3, eq. (8) nelle due forme (ε_BL = f(T) contro ε_BL = f(T, τṪ)) e τ (eq. 2, 4, 17); § 7.1 test 1,
eq. (18) contro (19); § 9.7 (robustezza). **Natura:** riesame sintetico post hoc dichiarato delle repliche già prodotte da P10b,
A-T-V, A-L e B1; nessuna nuova simulazione, nessun seme nuovo, **nessuna risposta osservata** (gli accessi chiusi di P10b e B1
restano chiusi). Protocollo congelato `docs/PROTOCOL_EQ8_P11A.md` (rev. 3); ricevuta `results/EQ8_P11A/FREEZE_P11A.json`
(sha256 8d53547b…); corsa del 27/12 16:49 (36 s, unità `bl-p11a-corsa`); `RUN_RECEIPT_P11A.json` (sha256 3fe3abcc…).
**Riconteggi:** Claude con script separato `scripts/eq8_p11a_recount_claude.py` (0 differenze su famiglie, falsi positivi, limiti
simultanei, MDE di tutte le curve, soglie B1 per nodo e livello, diagnostica MWO a W = I); Codex indipendente **CONFERMO**
(108 righe NULLS, 466 righe MDE, 42 curve, 10 coppie di soglie B1, 6 disegni; `RISPOSTA_CODEX_P11A_RICONTEGGIO_R1.txt`).
**Testo:** Codex MODIFICO al giro 1 (`RISPOSTA_CODEX_P11A_ESITO_R1.txt`, punti 2–6 applicati).

Regola (§ 5): famiglia = disegno × proxy × livello × procedura; garanzia congiunta 95 % con Clopper–Pearson unilaterale a
α = 0,05/(m₀ + m₂); controllo del livello se il limite superiore simultaneo dei falsi positivi di Λ₂₁ è ≤ 5 % in tutte le nulle;
MDE80 = primo nodo (δ crescente, c = 0,10 primario) con limite inferiore simultaneo della potenza ≥ 0,80; nessuna interpolazione.
δ è la soppressione dinamica relativa fra i quartili di |Ṫ| al riferimento del disegno (§ 4).

## 1. Controllo del livello (falsi positivi di Λ₂₁ sulle nulle M0/M1)

| Famiglia | m₀ + m₂ | Peggior nulla | FP | Limite sup. simultaneo | Livello |
|---|---|---|---|---|---|
| P10b HMI 03 C2 (primario) | 9 + 34 | M1 c = 0,45 | 41/2000 | 3,21 % | controllato, ma **arresto storico** (controllo numerico P10b) |
| P10b HMI 03 R1 | 9 + 34 | M1 c = 0,10 famiglie | 49/2000 | 3,69 % | idem |
| P10b HMI 03 C2sp | 9 + 34 | M1 c = 0,10 persistente | 42/2000 | 3,27 % | idem |
| A-T-V 01b C2 / R1 | 7 + 54 | M1 c = 0,10 famiglie | 50 / 56 su 1000 | 7,55 / 8,26 % | **livello non dimostrato** |
| A-T-V 09 C2 / R1 | 7 + 54 | M1 c = 0,45 | 66 / 47 su 1000 | 9,43 / 7,19 % | **livello non dimostrato** |
| A-L resa polare (G1 + G2, confronto) | 10 + 108 | M1 c = 0,45 (G1) | 46/1000 | 7,23 % | **livello non dimostrato** |
| B1 MWO C2 nodo 4 (Λ derivata) | 2 + 16 | M0 | 6/200 | 8,06 % | **livello non dimostrato** |
| B1 MWO R1 nodo 4 | 2 + 4 | M1 | 7/100 | 15,56 % | **livello non dimostrato** |
| B1 varianti (blocchi, errore di T) e nodi periferici | 1 + 1…4 | M1 | 4–12/200 | 5,7–10,2 % | **livello non dimostrato**, verifiche insufficienti (per varianti e nodi periferici B1 è disponibile solo M1) |

Gli esiti «livello non dimostrato» di A-T-V e B1 erano attesi dal protocollo (§ 5) e sono un risultato del riesame: con la
garanzia simultanea sull'intera famiglia, le soglie storiche (quantile 95 % sulle nulle di calibrazione) non bastano a garantire
il 5 % in verifica. Sono curve **descrittive**, non decisionali.

## 2. MDE della forma dinamica, eq. (19) contro (18), c = 0,10

| Disegno | MDE80 (primo / stabile) | MDE50 primo | Frequenza di rifiuto a δ nominale = 0,20 (limite inferiore CP simultaneo, dove riportato) | δ massimo verificato | Etichetta |
|---|---|---|---|---|---|
| HMI 03 C2 (P10b) | non raggiunto | non raggiunto | 17,0 % (14,5 %) | 0,50 | arresto storico, curva descrittiva |
| HMI 03 R1 (P10b) | non raggiunto | δ = 0,41 (τ = 5,0 a) | 31,9 % (28,8 %) | 0,50 | arresto storico |
| HMI 01b C2 (A-T-V) | non raggiunto | δ = 0,50 (τ = 5,7 a) | 23,7 % (19,6 %) | 0,72 | livello non dimostrato |
| HMI 01b R1 (A-T-V) | δ = 0,72 (τ = 10 a), stabilità incompleta | δ = 0,30 (τ = 3,6 a) | 39,9 % (35,1 %) | 0,72 | livello non dimostrato |
| HMI 09 C2 / R1 (A-T-V) | non raggiunto | — / δ = 0,87 (τ = 10 a), stabilità incompleta | 13,3 / 15,3 % | 0,87 | livello non dimostrato |
| A-L resa polare G1 / G2 | non raggiunto | non raggiunto | 17,3 % / 2,9 % (G2: contrasto non realizzato) | 0,58 | livello non dimostrato |
| MWO C2 nodo 4 (B1) | **δ = 0,49 (τ = 3,0 a)**, stabile, completa | δ = 0,30 (τ = 1,96 a) | 58,5 % (48,5 %) | 0,71 | livello non dimostrato |
| MWO R1 nodo 4 (B1) | δ = 0,30 (τ = 1,96 a), stabilità incompleta | δ = 0,20 (τ = 1,49 a) | 84 % (73,4 %) | 0,30 | livello non dimostrato |

A c = 0,10 e τ = 1 anno, le frequenze di rifiuto nelle curve di base con nodo disponibile sono al massimo del 22,5 %. A τ = 3 anni, δ vale 0,205 per HMI 03, 0,228 per HMI 01b, **0,509 per HMI 09**, 0,265 per A-L e 0,491 per MWO C2. Le frequenze sono 12,0–46,8 % per HMI, 20,4 % per A-L G1 e 96,5 % per MWO C2, dove il livello resta non dimostrato. Per A-L G2 il contrasto a 3 anni non è realizzato. MWO R1 non ha un nodo a 3 anni. La stessa τ produce un contrasto δ diverso nei vari disegni perché i quartili di |Ṫ| e T_* differiscono (§ 4).

**Lettura (neutra).** Nessuna famiglia fornisce un MDE80 decisionale. Per HMI 03 C2 il confronto fra ε_BL = f(T) ed ε_BL = f(T, τṪ) resta **non decidibile per potenza** sulla griglia verificata fino a δ = 0,50. Anche il criterio del 50 % resta irraggiunto. Per tutte le famiglie P10b resta inoltre l'**arresto storico** numerico, pur con livello controllato. Per A-T-V, A-L e B1 il **livello non è dimostrato**. Gli eventuali superamenti dell'80 % in queste famiglie sono descrittivi. A δ nominale = 0,20 la frequenza di rifiuto in HMI va dall'11,6 % al 39,9 % e la τ corrispondente varia da 1,43 a 2,95 anni secondo il proxy. Le τ delle eq. (2), (4) e (17) riportate qui sono valori imposti nelle prove sintetiche. La stima osservativa di τ resta aperta.

## 3. Diagnostica di disegno sui soli predittori (§ 6): quanta variazione di Ṫ² resta a pari T² e composizione

| Disegno | n celle C2 | Q/Q₀ | corr. pesata (T², Ṫ²) |
|---|---|---|---|
| HMI 03 (GLS, Σ di A) | 255 | 0,940 | −0,034 |
| HMI 01b | 254 | 0,936 | 0,053 |
| HMI 09 | 125 | 0,927 | 0,253 |
| MWO 1976–2012 (W = I) | 574 | 0,987 | 0,068 |
| MWO ≤ 2009, (i) principale e (ii) seconda | 519 | 0,986 | 0,062 |

Dopo la centratura per ciclo ed emisfero, la proiezione su T² e composizione conserva dal 92,7 % al 98,7 % della variazione pesata di Ṫ². La perdita per collinearità è contenuta nei disegni esaminati. I soli predittori non permettono di attribuire al rumore la potenza limitata. Con il taglio MWO al 2009, a pesi unitari, le celle scendono da 574 a 519 e Q diminuisce del 9,5 %. La quota Q/Q₀ varia poco, da 0,986645 a 0,986345. Le due varianti del taglio coincidono (l'ultima cella C2 ≤ 2009 è alla CR 2059, lontana dal bordo SG; riscontro di Codex). Per il confronto fra HMI e MWO si usa la quota adimensionale Q/Q₀. In HMI T è espresso in √G.

## 4. Conseguenze per P11b–c (dimensionamento)

P11b-1 applica i criteri prespecificati per scegliere un solo catalogo storico da affiancare a HMI 03. MWO fino al 2009 conserva il 90,4 % delle celle e una quota Q/Q₀ vicina a quella della serie intera. La scelta resta demandata a P11b-1.

P11b-3 calibra per ciascuna statistica una soglia unica pari al massimo dei quantili `higher` al 99 % delle nulle pertinenti. Ogni limite superiore Clopper–Pearson con coda 0,05/78 deve essere ≤ 5 %. L'esito del pilota vale per la sola griglia eseguita. P11c ripete la calibrazione definitiva.

A δ nominale = 0,20, le frequenze storiche di rifiuto sono 16,95 % per HMI 03 C2 e 58,5 % per MWO B1 C2 nodo 4 sulla serie intera. Da questi valori non si ricavano né limiti né previsioni per la potenza congiunta. P11b-3 la misura sulla griglia pilota e P11c la valuta con la procedura definitiva.
