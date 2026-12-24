# D3-R2 — diagnosi dei fit falliti di D1 di D3-R (solo record sintetici)

**Rev. 3, conclusa** (Claude, sessione autonoma del 24/12/2026; esiti di S4 e S4b ai §§ 4–4c; rev. 2 rev. 2 dopo il MODIFICO di Codex `reviews/AUTONOMA_20261224/RISPOSTA_CODEX_DIAGNOSI_R1.txt`; `reviews/AUTONOMA_20261224/COMPITO.md`, passo 1), da rivedere con
Codex fino ad ACCETTO. Punti della nota: come D3-R (§ 1, eq. 1–2; § 2, eq. 4; § 3, eq. 8 nelle due forme e τ; § 12): la
diagnosi riguarda solo il **metodo di fit** dell'estensione dichiarata D3-R (programma §§ 31, 33, 34.1), non i modelli.

**Perimetro.** Solo record sintetici di D1 (ricostruiti esattamente come in D1: `simulate_family` dal fit osservato di M1 già
in archivio, semi di D1 44_900_000 + r). Nessun fit osservato nuovo, nessun fit di M2, nessun Λ; il fit esplorativo di D3-R
non è stato eseguito (decisione di Gianluca del 23/12, 17:55). `scripts/eq8_d3_dynamo.py` importato senza modifiche.

## 1. Dati della diagnosi

- **D1 di D3-R** (`results/EQ8_D3/D1_REPLICATES.jsonl`, 200 repliche): 28 fit falliti (14%, limite 5%), 3 instabili (16, 21,
  101), 33 riserve. Nei 28 falliti **tutte le 8 partenze falliscono**; le partenze che L-BFGS-B dichiara convergenti ma con punto
  d'arrivo non ammissibile sono 8/8 in 20 repliche, 7/8 in 7, 5/8 in 1 (per le altre 10 partenze il campo aggregato lascia indeterminata la causa).
- **Diagnosi notturna** (`scripts/eq8_d3r2_diagnosi.py`, unità `bl-d3r2-diagnosi`, 23/12 18:33 – 24/12 03:34, 11 processi):
  11 repliche di D1 (fallite 3, 4, 32, 38, 49, 56, 69, 71; instabile 16; riuscite 0, 1), fit strumentato (esito di ogni
  partenza) con quattro varianti: **S0** metodo di D3-R; **S1** S0 più una partenza dal parametro generatore; **S2** S0 con
  successo rilassato (arresto anomalo accettato con punto ammissibile, violazione di ω ≤ 10⁻⁶ e verosimiglianza finita);
  **S3** 16 partenze di Sobol. Prodotti in `reviews/D3R2_DIAGNOSI_20261223/` (`DIAGNOSI_<r>.json`, `DIAGNOSI_RIEPILOGO.jsonl`).
- **Lettura** (`reviews/D3R2_DIAGNOSI_20261223/analisi_diagnosi.py` → `analisi_diagnosi.txt/.json`): per ogni partenza
  messaggio di L-BFGS-B, ammissibilità del punto d'arrivo con il dettaglio della regola congelata (divergenza, periodo dominante
  e sd di b nella corsa d'ammissibilità di 1300 anni a seme fisso), violazione di ω, log-verosimiglianza d'arrivo (−fun, finita
  se la violazione di ω è nulla) rispetto a quella al parametro generatore.

## 2. Esito per replica

Generatore (fit osservato di M1): ammissibile, periodo 20,8 anni, sd di b 5,17, regime «oscillazioni smorzate sostenute dal
rumore» (crescita del modo lineare −0,0034 anni⁻¹, q̂ = 0, τ_b = 30 al bordo).

| Replica | Esito D1 | Messaggio di L-BFGS-B (S0) | Miglior arrivo di S0 (i migliori di S1 e S3 sono vicini) | ℓ_arrivo − ℓ_gen | S1 | S2 | S3 |
|---|---|---|---|---|---|---|---|
| 3 | fallito | convergenza 8/8 | periodo 31,25 anni, sd_b 2,31 (non ammissibile) | +17,05 | no | no | no |
| 4 | fallito | convergenza 7/8, un limite d'iterazioni | divergente nella corsa d'ammissibilità (q = 0, τ_b = 30) | +12,74 | no | no | no |
| 38 | fallito | convergenza 8/8 | periodo 31,25, sd_b 2,29 | +13,22 | no | no | no |
| 32 | fallito | convergenza 8/8 (un limite d'iterazioni in S3) | divergente (q = 0, τ_b = 30, T_BL ≈ 0,5) | +18,25 | no | no | no |
| 49 | fallito | convergenza 8/8 | periodo 21,3, sd_b ≈ 40 (oltre 30) | +8,10 | no | no | no |
| 56 | fallito | convergenza 8/8 | periodo 20,0, sd_b 2,87 | +17,10 | no | no | no |
| 69 | fallito | convergenza 8/8 | periodo 21,7, sd_b 2,02 (σ = 0 al bordo) | +20,93 | no | no | no |
| 71 | fallito | convergenza 8/8 | periodo 20,0, sd_b 2,22 | +13,79 | no | no | no |
| 16 | instabile | 7/8 «ABNORMAL» in punti ammissibili | periodo 22,2, sd_b 5,5–13 | +23,72 | stabile | stabile | stabile |
| 0 | riuscito | convergenza | periodo 21,7, sd_b 10,6 | +9,06 | uguale | uguale | uguale |
| 1 | riuscito | convergenza | periodo 20,0, sd_b 3,77 | +11,94 | uguale | uguale | uguale |

(ℓ della replica 16: S0 −2732,019 con una sola partenza convergente; S2 −2731,888; S1 −2732,019 stabile; S3 −2731,854. Repliche
0 e 1: S1, S2, S3 coincidono con S0 entro 1,36·10⁻⁴ di log-verosimiglianza, massimo nella replica 1.)

## 3. Interpretazione

1. **Non è un problema di partenze.** Nelle repliche fallite tutte le partenze, anche quella dal parametro generatore
   (S1, ammissibile) e le 32 di S3, arrivano a **ottimi numerici candidati fuori dalla regione ammissibile** del protocollo (§ 1:
   nessuna divergenza, periodo dominante 16–30 anni, sd di b 3–30): in S0 63 arrivi su 64 hanno convergenza dichiarata da
   L-BFGS-B (un limite d'iterazioni nella 4) e 64/64 sono non ammissibili. Gli arrivi non coincidono sempre (nella 69 la partenza
   dal generatore arriva a periodo 20,0 e sd_b 2,20, il migliore di S0 a 21,74 e 2,02); i migliori arrivi delle tre strategie
   sono vicini (S3 migliora S0/S1 di 0,0455 in ℓ nella 69 e di 0,00115 nella 32) e stanno da 8,10 a 20,93 sopra il generatore. Nelle 200 repliche di D1 gli arrivi dichiarati convergenti e non
   ammissibili sono 214 su 224 partenze dei 28 falliti (8/8 in 20, 7/8 in 7, 5/8 in 1); per le altre 10 partenze il campo aggregato
   lascia indeterminata la causa. Che questi ottimi siano globali nel cubo non è stabilito. Il fit di D3-R controlla
   l'ammissibilità solo alle partenze e all'arrivo (scelta di D-L rev. 4, perché una penalità discontinua dentro l'obiettivo
   bloccava la ricerca lineare): quando il massimo libero cade fuori dalla regione, il fit fallisce per costruzione.
2. **Perché nel 14% dei record (ipotesi, non stabilita).** Il generatore è sotto soglia e vicino al bordo della regione (sd_b
   5,17, periodo 20,8): il massimo libero di record simulati dallo stesso generatore può cadere oltre il bordo (sd_b < 3,
   sd_b > 30, o crescita del modo lineare con q = 0, cioè divergenza nella corsa lunga). La causa fisica della frequenza
   osservata non è dimostrata dalla diagnosi.
3. **S1, S2, S3 non sono rimedi per i fit falliti**; S2 (e S1, S3) risolvono l'unico caso «instabile» diagnosticato (16), dove le
   partenze si fermano per la ricerca lineare in punti ammissibili vicini al migliore, senza cambiare i controlli.
4. **Rimedio coerente con la diagnosi (S4, provato a parte):** cercare il massimo della quasi-verosimiglianza **sul dominio
   ammissibile già congelato** (il protocollo richiede già un punto d'arrivo ammissibile) con una **ricerca penalizzata**: penalità
   esterna continua in sd_b, nulla dentro la regione ristretta dello 0,1% in sd di b, a gradino (0,1) per il periodo discreto,
   g = 10 per divergenza o sd_b non finita o nulla; il contributo d'ampiezza è limitato a 10 e con il gradino del periodo
   g arriva al più a 10,1; obiettivo di ricerca −ℓ + 10⁶ viol_ω² + 10⁶ g² (stessa forma e peso
   della penalità di ω). La **stima** resta il punto d'arrivo ammissibile (regola congelata, stesso seme) con la ℓ **grezza**
   più alta; successo con convergenza dichiarata o con l'arresto «ABNORMAL» della ricerca lineare (S2 ristretto), non con i limiti
   d'iterazioni. Dentro la regione ristretta l'obiettivo coincide con quello di D3-R; al bordo la penalità vale al più ≈ 1 unità
   di ℓ (con il margine dell'1% del primo tentativo ≈ 99 unità: scartato dopo Codex). Script `scripts/eq8_d3r2_diagnosi_s4.py`
   (rev. 2), unità `bl-d3r2-diagnosi-s4b` (il primo tentativo con margine 1%, partito prima della revisione di Codex, è stato
   fermato dopo 5 minuti), prodotti in `reviews/D3R2_DIAGNOSI_20261223/S4/`: **esito al § 4**.
5. **Criterio per procedere** (Codex, DIAGNOSI_R1): le 8 fallite recuperate e stabili, la 16 stabile, i controlli 0 e 1 stabili
   entro 0,5 di ℓ da S0; per ciascuna delle 8, ℓ grezza almeno pari, entro la tolleranza numerica, a quella del generatore
   (punto ammissibile noto). Riportare ℓ grezza, penalità, sd_b, periodo, violazione di ω e motivo d'arresto delle due migliori
   partenze. Il superamento sostiene il passo 2; la calibrazione resta da verificare nel nuovo D1, prima di D1b.

## 4. Esito di S4 (stesse 11 repliche, solo sintetici)

S4 rev. 2, unità `bl-d3r2-diagnosi-s4b`, 24/12 03:45–04:38, 11 processi (`reviews/D3R2_DIAGNOSI_20261223/S4/`,
`DIAGNOSI_S4_<r>.json`, `DIAGNOSI_S4_RIEPILOGO.jsonl`). ℓ grezze; Δ₁₂ = scarto fra le due migliori partenze convergenti.

| Replica | Esito D1 di D3-R | S4: esito | ℓ − ℓ_gen | Δ₁₂ | sd_b e periodo del migliore | arresto delle due migliori | partenze convergenti |
|---|---|---|---|---|---|---|---|
| 3 | fallito | recuperato, **instabile** | +15,90 | 3,36 | 3,003; 22,7 | convergenza; ABNORMAL | 9/10 |
| 4 | fallito | recuperato, **instabile** | +7,83 | 6,81 | 28,88; 21,3 | ABNORMAL; ABNORMAL | 10/10 |
| 32 | fallito | recuperato, stabile | +10,91 | 0,22 | 29,28; 21,7 | ABNORMAL; ABNORMAL | 6/6 |
| 38 | fallito | recuperato, **instabile** | +8,36 | 1,15 | 3,10; 26,3 | ABNORMAL; ABNORMAL | 9/10 |
| 49 | fallito | recuperato, stabile (riserva) | +2,43 | 0,31 | 29,91; 21,3 | ABNORMAL; ABNORMAL | 10/10 |
| 56 | fallito | recuperato, stabile | +17,03 | 0,01 | 3,003; 20,0 | convergenza; convergenza | 6/6 |
| 69 | fallito | recuperato, stabile | +16,57 | 0,31 | 3,003; 20,8 | convergenza; ABNORMAL | 5/6 |
| 71 | fallito | recuperato, **instabile** | +5,94 | 4,84 | 3,02; 20,0 | ABNORMAL; ABNORMAL | 10/10 |
| 16 | instabile | stabile | +23,67 | 0,11 | 9,10; 22,2 | ABNORMAL; ABNORMAL | 6/6 |
| 0 | riuscito | stabile, ℓ −2747,7623 (S0 −2747,7611: −0,0013) | +9,06 | 0,00 | 10,63; 21,7 | convergenza; convergenza | 5/6 |
| 1 | riuscito | stabile, ℓ −2783,2544 (S0 −2783,2545: +0,0001) | +11,94 | 0,00 | 3,77; 20,0 | convergenza; convergenza | 6/6 |

**Lettura.** (i) **8/8 recuperate** con punto ammissibile e ℓ grezza sopra quella del generatore (+2,4 … +17,0); i migliori
arrivi stanno sul bordo della regione (sd_b ≈ 3,003 o ≈ 29–30), come atteso per un massimo vincolato. (ii) **Solo 4/8 stabili**
(32, 49, 56, 69); 3, 4, 38, 71 hanno le due migliori partenze distanti 1,1–6,8 unità di ℓ. (iii) La 16 diventa stabile; i
controlli 0 e 1 restano entro 0,0013 di ℓ da S0. (iv) **Criterio per procedere non soddisfatto** (richiesto 8/8 stabili).
(v) Causa probabile: al secondo passaggio 67 partenze terminano con «ABNORMAL», 61 a zero iterazioni e 66 entro 30 (riconteggio
di Codex); la ricerca lineare incontra con ogni probabilità i gradini della penalità (periodo 0,1 → 10⁴ unità; divergenza 10 → 10⁸) e il peso 10⁶ rende rigido il bordo curvo sd_b = 3,003; il valore
`fun` restituito da scipy dopo un arresto «ABNORMAL» è quello dell'ultimo passo di prova rifiutato, non del punto restituito
(Codex: `fun` differisce dall'obiettivo ricalcolato in tutti i 65 arresti «ABNORMAL» verificabili, di 10⁸ nel migliore della 4 e
di 10⁴ nel migliore della 38, compatibili con i gradini di divergenza e di periodo; coincide nelle 17 convergenze; i record non
salvano il passo rifiutato, quindi la causa di ogni singolo arresto resta indeterminata). La stima usa la ℓ ricalcolata; dopo
Codex anche il controllo F < 10¹⁰/2 usa l'obiettivo ricalcolato nel punto restituito (S4b e `scripts/eq8_d3r2_dynamo.py`). Nelle repliche dove il vincolo attivo è
solo sd_b < 3 con periodo interno (56, 69) la ricerca converge e il fit è stabile.
(vi) Una proiezione su D1 (≈ 8% di instabili) non è utilizzabile: le 11 repliche sono un sottoinsieme scelto per la diagnosi
(Codex).

## 4b. S4b — unico ulteriore tentativo (deciso con Codex, `RISPOSTA_CODEX_S4_ESITO.txt`)

Variante b di `scripts/eq8_d3r2_diagnosi_s4.py`: peso 10⁴; margine 0,5% in sd_b (penalità al bordo originale ≈ 0,249; soglia
locale per l'argomento sull'equilibrio della violazione: pendenza < 99,75 in log sd_b); periodo fuori 16–30 a gradini crescenti
g += 0,01 + |log(P/P_bordo)| (31,25 anni → ≈ 25,8 unità); divergenza g = log(200/29,85) ≈ 1,90 (≈ 3,6·10⁴ unità; costo
convenzionale: 200 è una soglia istantanea su |b| e il simulatore si arresta anche a |a| ≥ 50); sd_b non finita o nulla g = 10;
successo, stima e stabilità come S4 rev. 2, con il controllo F < 10¹⁰/2 sull'obiettivo ricalcolato. **Regola fissata prima della
corsa:** si congela D3-R2 con il metodo S4b solo se S4b recupera 8/8 fallite **stabili** con ℓ grezza ≥ ℓ_gen, la 16 è stabile e
i controlli 0 e 1 sono stabili entro 0,5 di ℓ da S0; se manca un criterio, **nessun altro tentativo**: D3-R resta «non calibrato»
e D3 si chiude nel § 33 senza fit esplorativo. Esito: § 4c.


## 4c. Esito di S4b (24/12 04:42–05:50, 11 processi, `reviews/D3R2_DIAGNOSI_20261223/S4B/`)

| Replica | S4b: esito | ℓ − ℓ_gen | Δ₁₂ | sd_b e periodo del migliore | arresto delle due migliori | partenze convergenti | S4 rev. 2 (per confronto) |
|---|---|---|---|---|---|---|---|
| 3 | recuperato, **instabile** | +15,99 | 0,79 | 3,014; 22,7 | convergenza; convergenza | 4/10 | instabile, +15,90 |
| 4 | recuperato, stabile | +11,31 | 0,11 | 29,85; 21,7 | convergenza; convergenza | 6/6 | instabile, +7,83 |
| 32 | recuperato, stabile | +16,01 | 0,02 | 29,64; 21,7 | convergenza; convergenza | 6/6 | stabile, +10,91 |
| 38 | recuperato, **instabile** | +1,27 | 3,93 | 3,054; 20,8 | ABNORMAL; ABNORMAL | 4/10 | instabile, +8,36 |
| 49 | recuperato, stabile | +6,92 | 0,48 | 29,55; 21,3 | ABNORMAL; convergenza | 10/10 | stabile, +2,43 |
| 56 | recuperato, stabile | +17,05 | 0,02 | 3,015; 20,0 | convergenza; convergenza | 5/6 | stabile, +17,03 |
| 69 | recuperato, **instabile** | +18,48 | 1,23 | 3,019; 28,6 | convergenza; ABNORMAL | 7/10 | stabile, +16,57 |
| 71 | recuperato, **instabile** | +13,23 | 0,71 | 3,023; 20,0 | ABNORMAL; ABNORMAL | 8/10 | instabile, +5,94 |
| 16 | stabile | +23,67 | 0,03 | 12,22; 22,2 | convergenza; ABNORMAL | 5/6 | stabile |
| 0 | stabile, ℓ −2747,7611 (S0: −0,00003) | +9,06 | 0,00 | 10,63; 21,7 | convergenza; convergenza | 5/6 | stabile |
| 1 | stabile, ℓ −2783,2549 (S0: −0,00044) | +11,94 | 0,00 | 3,77; 20,0 | convergenza; convergenza | 5/6 | stabile |

**Lettura.** S4b recupera di nuovo 8/8 fallite con punto ammissibile e ℓ grezza sopra il generatore, con più convergenze dichiarate e
ℓ più alte di S4 in 7 casi su 8 (nella 38 più bassa), ma **le stabili sono ancora 4/8** (4, 32, 49, 56); 3 e 71 superano la
tolleranza di 0,5 di poco (0,79 e 0,71), 38 e 69 nettamente (3,93; 1,23; nella 69 i due migliori arrivi hanno periodo 28,6 e 20,8
anni). La 16 è stabile e i controlli 0 e 1 restano entro 0,0005 di ℓ da S0. **Il criterio fissato prima della corsa non è
soddisfatto: nessun altro tentativo, D3-R resta «non calibrato», D3-R2 non si congela, D3 si chiude nel § 33 del programma senza
fit esplorativo.**

## 5. Conclusione

La causa dei fit falliti di D1 di D3-R è identificata nei casi diagnosticati (massimi candidati fuori dalla regione ammissibile,
raggiunti da tutte le partenze provate); il rimedio coerente con il protocollo (ricerca penalizzata sul dominio ammissibile)
recupera i fit ma lascia instabili 4 delle 8 fallite esaminate in entrambe le forme provate. Un metodo che renda stabile il fit
vincolato (per esempio un ottimizzatore vincolato con gradienti esatti, o una diversa parametrizzazione del dominio) sarebbe un
nuovo protocollo e richiede una decisione di Gianluca.

## 6. Limiti

Undici repliche su 200 (8 delle 28 fallite); stessi record di D1, quindi la diagnosi non è indipendente dai fallimenti che
spiega. Il generatore resta il fit osservato di M1 (al bordo in τ_b, T_BL, q). Un fit vincolato con stima al bordo della regione
ammissibile è una stima legittima del modello del protocollo; nelle otto fallite esaminate le migliori stime S4b hanno sd_b fra
3,014 e 3,054 oppure fra 29,55 e 29,85. Il campione selezionato non consente di stabilire la distribuzione delle stime sull'intero
D1.
