**CONGELATO il 27/12/2026 alle 16:48, rev. 3** (Claude e Codex). Bozza di Claude; protocollo: Codex MODIFICO ai giri 1–2, **ACCETTO al giro 3** (`reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11A_PROTOCOLLO_R3.txt`); lettore `scripts/eq8_p11a.py`: revisione di Claude senza obiezioni bloccanti, Codex MODIFICO al giro 1 (3 punti applicati), **ACCETTO al giro 2** (`RISPOSTA_CODEX_P11A_CODICE_R2.txt`); selftest OK. Via permanente di Gianluca dopo l'ACCETTO di Codex. Dichiarato: una prova a secco completa sulle sole repliche sintetiche (nessuna risposta osservata) è stata eseguita prima del congelamento (sessione interattiva e, dopo le correzioni, `/tmp/claude-p11a/dry_r2`). Testo identico alla bozza rev. 3 (`docs/PROTOCOL_EQ8_P11A_DRAFT.md`), salvo questa intestazione. Non si modifica: una regola nuova richiede un nuovo protocollo.

# Protocollo P11a — effetto minimo rilevabile (MDE) e diagnostica di disegno sui soli predittori (bozza rev. 3, 27/12/2026)

**Stato:** bozza di Claude; rev. 1 → MODIFICO di Codex al giro 1 (`reviews/P11_DATI_FISSI_20261227/RISPOSTA_CODEX_P11A_PROTOCOLLO_R1.txt`,
8 punti, applicati nella rev. 2); rev. 2 → MODIFICO al giro 2 (2 punti, applicati nella rev. 3: limite B1 con la famiglia
congiunta; varianti del taglio MWO). Dopo ACCETTO: copia congelata `docs/PROTOCOL_EQ8_P11A.md`, ricevuta `results/EQ8_P11A/FREEZE_P11A.json`
(impronte di ingressi, lettore e testo), corsa a un processo, riconteggio indipendente di Codex dalle repliche originali e mio con script
separato.
**Programma:** P11 (`reviews/P11_DATI_FISSI_20261227/`; piano ACCETTO da Codex al giro 2; requisito di Gianluca
`REQUISITO_GIANLUCA_20261227.md`; la decisione sul § 16 `DECISIONE_GIANLUCA_P16_20261227.md` riguarda P11c–d, non P11a).
**Punti della nota:** § 3, eq. (8) nelle due forme e τ (eq. 2, 4, 17); § 7.1 test 1, eq. (18)–(19); § 9.7. P11a non stima nulla sul dato:
dice **quanto grande deve essere il termine dinamico perché ciascun disegno esistente lo rilevi** e quanta informazione su Ṫ² resta nei
predittori, per dimensionare P11b–c (analisi congiunta HMI 03 + Mount Wilson fino al 2009 o MDI di ARISE).
**Cecità e natura:** **riesame sintetico post hoc dichiarato**. Si leggono solo repliche sintetiche già prodotte (già viste nei riepiloghi
dei passi originari) e predittori con liste esplicite di colonne ammesse; nessuna risposta osservata (gli accessi chiusi di P10b e B1
restano chiusi). Il criterio comune P11 è nuovo; criteri, arresti ed esiti storici (O1–O3, specificità M3/M5, arresto numerico di P10b)
restano invariati e sono riportati accanto. **Nessuna nuova simulazione, nessun seme nuovo.**

## 1. Ingressi e controlli (impronte SHA-256 al congelamento; arresto se cambiano)

| Disegno | File | Righe e repliche | Campi e selezione |
|---|---|---|---|
| P10b, HMI 03 | `results/EQ8_P10B/REPLICATES_P10B.jsonl`, `CALIBRATION_P10B.json`, `REPLICATES_META.json`, `FREEZE_P10B.json` | 77 800 righe: `kind="fixed"` 18 000 `cal` (k = 0) e 58 000 `ver` (k = 1); t = 0…8: 2000 per fase; t = 9, 10: 2000 `ver`; t = 11…46: 1000 `ver`. Le 1800 `kind="proxy"` (campi `l, j, r, resp`) restano fuori dall'MDE | `kind, t, k, r, seed`; livelli `C2` (primario), `R1`, `C2sp`; campi `lam21, lam10` |
| A-T-V, T da SSN 01b e aree 09 | `results/EQ8_ATV/REPLICATES_ATV.jsonl`, `CALIBRATION_ATV.json`, `FREEZE_ATV.json` | 244 000 righe = 2 proxy × 61 verità × 2 fasi × 1000 | `proxy` ∈ {`01b`, `09`}, `t, k, r, seed`; `C2, R1`; `lam21, lam10` (`lup, ltau` non usati) |
| A-L, resa polare secolare (confronto; fuori da L1) | **`results/EQ8_AL/REPLICATES_AL_FINE.jsonl`** (`fine_procedure = true`), `CALIBRATION_AL.json`, `REALIZATION_AL.json`, `FREEZE_AL.json` | 247 000 righe; `kind="truth"`: 59 verità × 2 generatori × 2 fasi × 1000 = 236 000; 9000 `mix` e 2000 `taud` fuori curva. Il file iniziale `REPLICATES_AL.jsonl` riusa gli stessi semi e non si usa | `kind, a, b, k, r, seed` (a = indice di verità, b = 0/1 per G1/G2); `d1.lam21, d1.lam10` |
| B1, Mount Wilson 1976–2012 | `results/EQ8_B1_MWO/REPLICATES_B1.jsonl`, `FREEZE_B1.json`, `SUMMARY_B1_C2.json`, `SUMMARY_B1_R1.json` | 24 319 righe C2: 16 119 `cal`, 8200 `ver`; R1 presente in 891 `cal` e 900 `ver` (già comprese); C2 199/200 repliche per scenario, R1 99/100 | `slot, phase, seed, node, truth, variant`; `[livello].sse.M0/M1/M2`; r ricavato dal seme e dallo slot come nel codice originale |

Si congelano anche i dizionari delle verità, i riferimenti (T_*, q₁, q₃ per disegno), le maschere e i riepiloghi sintetici usati.
Controlli prima della lettura: insieme esatto delle chiavi e corrispondenza col seme previsto dal codice originale (`eq8_p10b.py`,
`eq8_atv_lik.py`, `eq8_al_bayes.py`, `eq8_b1_mwo.py`); conteggi per (verità, fase, livello) uguali a quelli sopra; nessun duplicato;
finitezza dei campi richiesti da ciascuno scenario; Λ < −10⁻⁹ → arresto; discrepanze coi riepiloghi originali → arresto con elenco.

## 2. Statistiche e soglie

- **Primaria:** Λ₂₁ (forma 2 contro forma 1, nullo composito). **Secondaria separata:** Λ₁₀ (forma 1 contro M0), con verifica del livello
  solo su M0 e sue varianti.
- **Soglie congelate dei passi originari, mai ricalcolate**, lette a piena precisione dai JSON: P10b `[livello].c21/c10`; A-T-V
  `[proxy].levels[livello].thresholds`; A-L `thresholds` di `d1` (una soglia comune massimizzata sui due generatori). Valori di controllo
  di c₂₁: P10b C2/R1/C2sp 2,809512 / 3,769128 / 3,201955; 01b C2/R1 2,115079 / 2,619898; 09 C2/R1 2,082016 / 3,616543; A-L 9,286865.
  P10b usa il quantile 97,5 %, A-T-V e A-L il 95 %, tutti `higher` prima del massimo sulle nulle. Rifiuto solo se Λ > c (stretto).
- **Arresti storici:** P10b ha `numeric_check.stop = true` e la decisione C2 «potenza insufficiente»: la curva P10b si pubblica
  **descrittiva, con MDE decisionale sospeso per controllo numerico**, anche se passa il controllo del livello P11.
- **B1, statistica empirica derivata (post hoc, dichiarata):** ℓ = ln(SSE_M1/SSE_M2) e ℓ₀ = ln(SSE_M0/SSE_M1) dalle SSE del fit completo;
  tolleranza sul log-rapporto **prima** di moltiplicare: ℓ ∈ (−10⁻⁹, 0) → 0, ℓ < −10⁻⁹ oppure SSE non positiva o non finita → arresto.
  Λ₂₁^B1 = N ℓ, Λ₁₀^B1 = N ℓ₀, con N = 574 celle C2 e N = 5780 regioni R1 (dai soli metadati del disegno). Il profilo gaussiano è solo
  una motivazione: la calibrazione è empirica. Soglia per livello e nodo: c₂₁^B1 = massimo dei due quantili 95 % `higher` calcolati
  **separatamente** su M0 `cal` e M1 `cal` del nodo; c₁₀^B1 dal solo M0 `cal`. M3 e M5 misurano specificità. Il nodo generatore è noto
  e la soglia è condizionata a quel nodo (la procedura storica sceglie il nodo dalle statistiche della replica: dichiarato). O1 e O2
  storici restano separati.

## 3. Perimetro delle verifiche disponibili

- **P10b:** nulle t = 0…8 (M0, M1 a c ∈ {0,05; 0,10; 0,25; 0,45}, famiglie, persistenza) con 2000 `ver`; M2 a δ ∈ {0,1; 0,2; 0,3; 0,5}
  (c = 0,10) e reticolo (c, τ), sola derivata, M3, M5 con 1000–2000 `ver`.
- **A-T-V:** per proxy e livello, nulle M0 e M1 (4 valori di c) e reticolo M2 (c ∈ {0,05; 0,10; 0,25; 0,45} × τ fino a 10 anni), 1000 `ver`.
- **A-L:** come A-L § 4, sotto G1 e G2. In G2 solo **23 dei 54 nodi M2** realizzano il contrasto dinamico e tutti i quattro nodi a
  δ = 0,20 lo mancano: si conservano δ nominale, `delta_hat`, `delta_hat_M0`, differenza e `realized_dyn`; le righe non realizzate si
  mostrano con motivo, senza riassegnarle a un altro δ.
- **B1, `ver`:** nodo 4, slot 0–8 (C2 200, R1 100): M0, M1, M3, M5 con κ = 3 e 8, M2 a c = 0,10 e δ ∈ {0,05; 0,10; 0,20; 0,30}; nodo 4,
  C2, slot 9–20: `M2tau` a c = 0,10 con τ ∈ {0,25; 0,5; 1; 2; 3; 5} anni e a c ∈ {0,05; 0,20} con τ ∈ {1; 3; 5} (curve per coordinate
  fisiche; per c = 0,05 e 0,20 manca una `ver` M1 corrispondente: potenza descrittiva); slot 21–22 (`M4_rise`, `M2_rate_only`) fuori
  curva; slot 23–32 (`boot=blocks`, `t_error=true`, ciascuno con M1 e i quattro δ): sensibilità con soglia centrale e verifica parziale
  del nullo segnalata; nodi 0, 2, 6, 8, slot 50–57: solo M1 e M2 a δ = 0,20; nodi 1, 3, 5, 7 senza `ver`. **Nessun MDE completo ai nodi
  periferici.**

## 4. Conversione δ ↔ τ

Con T_* il riferimento del disegno, q₁, q₃ i quartili di |Ṫ| e unità coerenti:
δ = c τ² (q₃² − q₁²) / (T_*² + c τ² q₃²),  τ² = δ T_*² / (c [(1 − δ) q₃² − q₁²]),
con c > 0 e denominatore positivo per l'inversione; M0 lascia τ indeterminato; sola derivata e `rate_only` a parte. Coordinate a piena
precisione dai manifest (non dai nomi arrotondati). Funzioni dei passi originari, importate senza modifiche:
- HMI 03, 01b, 09 e B1: riferimenti R1 del rispettivo disegno, tassi giornalieri, 365,25 giorni/anno; `eq8_atv_lik.delta_of/tau_days`,
  `eq8_a_bayes.delta_ab`, per B1 `a1_for`, `E.tau_for`, `E.reference`. Controllo: a c = 0,10, δ = 0,20 ↔ 2,9494 anni (03), 2,7514 (01b),
  1,4285 (09). L'iniezione avviene sulle regioni prima dell'aggregazione.
- A-L: `eq8_al_bayes.delta_of/tau_of`, `Tref`, tassi annui.
Si pubblicano distintamente i confronti **a δ locale uguale** e **a τ comune** sui nodi disponibili.

## 5. Criterio comune P11 per l'MDE

- **Famiglia:** disegno × proxy × livello × procedura con soglia comune (A-L: G1 e G2 insieme). Garanzia congiunta al 95 % con limiti
  Clopper–Pearson unilaterali a α = 0,05/(m₀ + m₂), con m₀ nulle verificate e m₂ nodi M2 previsti nella famiglia (tutti i c inclusi).
  Nessuna selezione del disegno migliore con garanzia globale implicita.
- **Controllo del livello:** limite superiore dei falsi positivi di Λ₂₁ ≤ 0,05 in tutte le nulle della famiglia. Se fallisce: curva
  pubblicata con etichetta **«livello non dimostrato»** (descrittiva). Nota: A-T-V ha massimi di 50, 56, 66 e 47 falsi positivi su 1000
  nelle quattro combinazioni proxy/livello; B1 nodo 4 C2 con la soglia derivata dà 6/200 sotto M0: con la famiglia centrale di base (2 nulle M0, M1 e 16 nodi M2
  degli slot 5–20, m₀ + m₂ = 18) il limite superiore è 8,06 %: l'esito atteso per
  entrambi è «livello non dimostrato», ed è un risultato del riesame.
- **Asse:** δ al riferimento del disegno a **c = 0,10** primario; c = 0,05, 0,25, 0,45 come sensibilità (B1: c = 0,05 e 0,20).
- **`MDE80_primo`:** il primo nodo verificato (δ crescente) con limite inferiore simultaneo della potenza ≥ 0,80. **`MDE80_stabile`:** il
  primo nodo da cui **tutti** i successivi verificabili passano; ricadute e buchi elencati; nodo successivo mancante → «stabilità
  incompleta». Stessa regola al 50 % (`MDE50_primo`, `MDE50_stabile`, orientativi). Nessuna interpolazione o estrapolazione.
- **Etichette d'esito distinte:** «livello non dimostrato», «verifiche insufficienti», «arresto storico» (P10b), «80 % non raggiunto
  sulla griglia (δ massimo verificato = …)», «calibrato» (livello controllato e criterio verificato).
- **Uscite parallele:** per ogni nulla e alternativa conteggi, denominatori, Wilson bilaterale 95 %, Clopper–Pearson simultaneo; τ in
  anni corrispondente a ogni nodo; per O2 storico, accanto e non ricalcolati: A-T-V `o2_reject` alla posizione di δ₀ = 0,20 sotto M1
  (c = 0,10), B1 `excl_0.2` della tabella storica.

## 6. Diagnostica di disegno sui soli predittori (nessuna risposta letta)

- **Disegni:** HMI 03 C2 (celle di A/P10b), HMI 01b e 09 C2 (A-T-V), Mount Wilson C2 (B1) intero 1976–2012 e taglio ≤ 2009. A-L escluso
  (covarianza dipendente dal modello e risposta aggregata).
- **Matrice:** X = [C, T²] con le colonne originali di composizione C (senza duplicare l'intercetta), z = Ṫ² con stessi filtri e scale;
  Q₀ dalla proiezione sulle sole intercette ciclo × emisfero (stessa centratura anche per la correlazione pesata fra T² e Ṫ²).
- **Pesi:** HMI 03: `Data.cov(fixed_theta("hmi"))` di A (varianza regionale s₀²(Φ/Φ_med)^{2q}, AR(1) di cella per emisfero, famiglia
  w = v/2), C2 = A Σ_R1 Aᵀ con pesi di flusso; 01b e 09: maschere finite proprie di `version_data` e sottomatrice della covarianza C2 già
  aggregata; B1 C2: W = I (riproduce i pesi del fit). `GENERATOR_B1.npz` escluso (usa residui osservati).
- **Uscite:** Q = rᵀWr con r = z − X β̂_GLS, Q/n, Q₀ e quota Q/Q₀ («indisponibile» se Q₀ = 0), correlazione pesata, n, rango (tolleranza
  relativa 10⁻¹⁰ sui valori singolari; rango carente → arresto con elenco delle colonne), unità.
- **Taglio MWO ≤ 2009, due varianti:** (i) **principale:** regioni filtrate al 31/12/2009 **prima** di ricostruire le celle B1, con i
  predittori T e Ṫ **ricalcolati sulla serie troncata** (include l'effetto del bordo SG7); (ii) **seconda:** celle già aggregate della
  serie intera filtrate per epoca ≤ 31/12/2009, con i predittori della serie intera (isola il costo in numerosità a predittori invariati).
- Lettura: Q/Q₀ piccola = Ṫ² quasi colineare con T² e composizione (forme poco distinguibili a pari ampiezza); il costo in numerosità si
  legge da n e Q. Misura di disegno, non test.
- **Cecità:** caricamento limitato a liste esplicite di colonne ammesse (identificatori, composizione, flussi, T, Ṫ, epoche), anche per
  `eq8_a_bayes` (che nel percorso ordinario legge l'intero CSV C2): il lettore costruisce i dati senza leggere le colonne di risposta.

## 7. Uscite, codice, costo, revisione

- `results/EQ8_P11A/MDE_P11A.csv` (una riga per famiglia × nodo: disegno, proxy, livello, generatore/nodo, c, δ, τ_anni, n, rifiuti,
  potenza, Wilson, CP simultaneo, realizzato sì/no, etichetta), `NULLS_P11A.csv` (falsi positivi per nulla), `MDE_SUMMARY_P11A.json`
  (livello controllato, `MDE80_primo/stabile`, `MDE50_primo/stabile`, arresti storici, motivi), `DESIGN_P11A.csv` (§ 6),
  `B1_LAMBDA_P11A.json` (soglie per nodo e livello, verifiche), ricevuta con impronte.
- Lettore `scripts/eq8_p11a.py`: lettura in streaming, sola lettura, import senza modifiche dei moduli citati; selftest su un estratto
  sintetico con conteggi noti; costo atteso pochi minuti, un processo.
- Codex rivede questo protocollo e il codice fino ad ACCETTO; poi corsa, riconteggi indipendenti (Codex e Claude), testo per la tabella D
  rivisto da Codex. Il risultato alimenta P11b (rumore e catalogo da affiancare a HMI) e il dimensionamento di P11c.
