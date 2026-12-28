# Esito di L0 — fattibilità del quenching dinamico locale (bozza di Claude, 28/12/2026, da rivedere con Codex)

Corsa: `scripts/local_dq_l0.py` (SHA-256 0d26d140…, commit 5b177bb, ACCETTO di Codex al giro 3), protocollo congelato
`docs/PROTOCOL_LOCAL_DQ_L0.md` (ricevuta 7c68c27). 28/12 15:44–15:49, 19 435 mappe misurate (17 976 giornaliere + 1 459 di
rumore), tutte valide, gate di congelamento pulito. Prodotti in `results/LOCAL_DQ_L0/`. Nessuna efficienza, tilt o separazione letti.

## 1. Rumore (§ 3)
Intercetta del semivariogramma ≈ 0 e negativa per entrambi i proxy (T: −2,1·10⁻⁴ ± 3,2·10⁻⁴; T′: −3,9·10⁻⁴ ± 2,2·10⁻⁴) → la
regola scatta: σ_ln = √γ(1 h) = **2,5 % per T (Bmax)**, 1,9 % per T′; scala alternativa 1,8 % e 1,3 %. Celle qualificate solo a
|LON| < 20° (cell0, 3, 6); 10 619 mappe giornaliere sulla scala globale (rumore oltre 20° non campionato a parte).
Limite: l'oscillazione orbitale a 12/24 h può spostare γ(h) in entrambi i sensi (nota di Codex, giro 1 del codice).

## 2. Tabella di fattibilità (T primario, scala primaria, conteggi primari: finestre interamente da un lato di t_max, HARP con t_max non al bordo)

| | N crescita | N decadimento | S crescita | S decadimento |
|---|---|---|---|---|
| finestre centrate | 1 450 | 3 525 | 1 588 | 3 340 |
| HARP con almeno una |Ṫ| > 2σ | 308 | 698 | 332 | 647 |
| **coppie di intensità / HARP distinte** | **548 / 207** | **1 275 / 491** | **607 / 222** | **1 171 / 461** |
| … a |ΔLON| ≤ 30° | 388 / 188 | 903 / 464 | 437 / 206 | 852 / 430 |
| … a |ΔLON| ≤ 15° | 220 / 160 | 499 / 356 | 255 / 175 | 483 / 350 |
| mediana |ΔLON| nelle coppie | 25,5° | 25,6° | 25,3° | 25,1° |
| mediana età nelle coppie (giorni) | 6,3 | 7,2 | 6,4 | 7,4 |

Fra rami (N; S): **coppie +v/−v 2 in 2 HARP; 4 in 3 HARP**; miste 14 in 11; 38 in 14.
Escluse: finestre a cavallo di t_max 411 (N), 459 (S); HARP con t_max al bordo 137 (N), 112 (S); 106 HARP equatoriali a parte.
Scala alternativa: più coppie (N crescita 730/230 … S decadimento 1 614/537). T′: intensità N 697/236 e 1 551/530, S 744/242 e
1 494/499; +v/−v 1 e 3 HARP.

## 3. Copertura (§ 9)
Frazione di copertura della variazione oraria su disco (|LON| ≤ 50° su ≤ 60°), mediana: USFLUX crescita 0,63, decadimento 0,82;
AREA_ACR 0,71 e 0,85.
**R è di fatto non valutabile**: disponibile per 3 HARP su 2 483 (9 920 righe «no_window»). Causa diagnosticata dopo la corsa:
nei metadati le ore delle 06 e delle 18 UT hanno quasi sempre QUALITY 0x10400 (o simili), escluse dal filtro {0, 0x80}; nessuna
finestra di 49 ore consecutive valide può esistere (2014: 188/223 HARP hanno 49 ore consecutive grezze, 0 dopo il filtro).
Il codice ha valutato la mediana sui 3 valori disponibili (R = 0,80 crescita, 0,67 decadimento), conforme alla lettera del § 9
(«mediana sui valori disponibili»), ma con 3 HARP la condizione non è informativa.

## 4. D-L1
Esito formale del codice: **«no»** (le 4 celle di intensità hanno 207–491 HARP, tutte ≥ 100; le mediane di R non sono < 0,5).
Lettura di Claude: la parte «intensità» del criterio è valutata solidamente; la parte «cadenza» (R) non lo è. Proposta:
riportare D-L1 come «no per il conteggio; cadenza non valutata (R su 3 HARP)», e decidere con Codex se aggiungere un
emendamento dichiarato L0-A1 (post hoc, prima di calcolarlo): R con finestre che saltano le ore escluse, p. es. ≥ 44 ore valide
su 49 e pendenza fra estremi validi entro ±1 h.

## 5. Lettura (descrittiva, senza efficienze)
- Il confronto **di intensità dentro lo stesso ramo** è fattibile in entrambi gli emisferi e in entrambi i rami: ≥ 200 HARP per
  cella in crescita e ≥ 460 in decadimento; anche a |ΔLON| ≤ 15° restano ≥ 160 HARP per cella.
- Il controllo **+v/−v** (stessa intensità di variazione con segno opposto a campo simile) è **praticamente assente** (≤ 3 HARP per
  emisfero): la simmetria si potrà verificare solo confrontando i cali stimati separatamente nei due rami (A5), non con coppie dirette.
- Fase e velocità non sono confuse per costruzione: le coppie di intensità sono tutte entro lo stesso ramo. Restano possibili le
  confusioni con la geometria di emersione dentro il ramo (scenario di L2).
- Le coppie stanno a ~25° di longitudine l'una dall'altra in mediana: il controllo LON, LON² di L1 entra dove sta il contrasto.
- Il potere reale si misura in L2.
