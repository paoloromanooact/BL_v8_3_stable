# Equazione (8), passi H1 e H7 — inversione polare per emisfero (test 4, previsione 4) e quadratura di T col dipolo polare (§ 6)

**Congelato il 16/12/2026** (ricevuta `results/EQ8_HMI/H1_H7_REVERSAL/FREEZE_H1_H7.json`) con il via permanente di
Gianluca (15/12: «sì, via permanente dopo l'ACCETTO di Codex»); revisioni di Codex: MODIFICO, MODIFICO, MODIFICO, ACCETTO al
quarto giro (`reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H1H7_R1..R4.txt`). Testo identico alla bozza rev. 4
(`docs/PROTOCOL_EQ8_H1_H7_REVERSAL_QUADRATURE_DRAFT.md`). Nessun seme (nessuna simulazione).

**BOZZA rev. 4** (Claude, sessione autonoma del 16/12/2026; rev. 2 recepisce i cinque punti del MODIFICO del primo giro di
Codex, `reviews/REVISIONE_MUTUA_EQ8_20261216/RISPOSTA_CODEX_H1H7_R1.txt`, compreso l'errore sul periodo di T con segno; rev. 3 i
tre punti del secondo giro, `RISPOSTA_CODEX_H1H7_R2.txt`; rev. 4 il punto del terzo, `RISPOSTA_CODEX_H1H7_R3.txt`), da rivedere con Codex prima del congelamento (via permanente di
Gianluca dopo l'ACCETTO di Codex). Passi H1 e H7 del programma `docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§ 9 riga H1, § 11
riga H7). Nota `docs/sharp_bl_diagnostics.pdf`:
- **§ 7.4 (test 4)**: «compare whether the hemisphere with the steeper local rise (larger |χ|) shows a lower BL efficiency
  or **delayed polar-field build-up**»; **§ 11, previsione 4**: differenze emisferiche nella velocità di salita →
  differenze di efficienza e/o del **tempo d'inversione**. L'efficienza emisferica è già in B (indecisa); H1 tratta il
  ramo «inversione e accumulo polare».
- **§ 6, eq. (15)**: T(t) = s(t)√SSN(t), s = ±1 per ciclo, con il segno scelto «so that T is approximately in quadrature
  with the polar dipole-like variable». Nel progetto √SSN è sostituita da √T_syn (variante A, scelta già dichiarata); H7
  verifica la quadratura con il momento polare HMI.

## 0. Stato e cecità

**Post hoc, descrittivo.** Il momento polare HMI di fascia (prodotto di C) è già stato visto in C e H2; WSO in C (controllo
descrittivo); T e |Ṫ| della variante A in A–C1. I tempi d'inversione del ciclo 24 sono pubblicati (per esempio Sun et
al. 2015: Nord ≈ 2012,9 con lunga permanenza vicino a zero, Sud ≈ 2014). Pochi eventi indipendenti (due cicli per due
emisferi, il 25 forse incompleto): **nessuna inferenza**, nessun intervallo; la variabilità si mostra con le sensibilità.
Nessuna SSN, nessun seme (nessuna simulazione).

## 1. Dati (impronte verificate prima della corsa)

- **Momento polare HMI** D_h(k): `results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv` (fascia 60–75°, convenzione del dipolo
  comune ai due emisferi: D cresce durante l'inversione del ciclo 24 e cala durante quella del 25), con la provenienza di
  H2 (impronta in `RUN_RECEIPT_C_TEST5.json`, ricevuta legata a `FREEZE_C_TEST5.json`).
- **WSO** (controllo): `wso_moments()` di `scripts/eq8_c_test5.py` (N e −S per CR, G; file con l'impronta fissata in C).
- **Attività** (variante A): `activity("unmasked")` di `scripts/eq8_c_test5.py`: T_h = SG₇(√max(T_syn, 0)) e |Ṫ_h| per CR
  (`results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv`, impronta fissata in C); per il totale T_tot = SG₇(√(T_syn,N + T_syn,S)).
- **Catalogo** `SOURCE_AND_JOY_BY_HARP.csv` solo per il confine fra cicli (regola di sovrapposizione di H2).
- Data di una CR frazionaria x (la mappa k è centrata in k + 0,5): JD = 2398140,2270 + 27,2752316·(x + 0,5).

## 2. H1 — inversione polare persistente e accumulo

**Serie.** x_h(k) = s_c · M_w(D_h)(k), con M_w la media centrata su w CR (**primario w = 13**, almeno 10 mappe valide:
toglie la modulazione annuale di B₀; sensibilità w = 7 con ≥ 5, cioè D̄ di C e H2, e w = 1, serie grezza). s_c = +1 nel
ciclo 24 e −1 nel 25, così l'inversione è sempre un passaggio di x da negativo a positivo. Le stesse regole si applicano
al totale D_tot = (D_N + D_S)/2 (serve alla quadratura di H7).

**Finestre di ricerca comuni** a N, S, totale e alle due sorgenti HMI e WSO (calcolate una volta, dalla serie HMI):
- ciclo 24: [2099, k_b − 1], k_b = max_h k*_h, con k*_h la CR di confine della regola di sovrapposizione di H2 (prima CR
  in cui la somma centrata su 7 CR di Φ del ciclo 25 supera quella del 24; attese N 2228, S 2216, quindi k_b = 2228);
- ciclo 25: [k_b, ultima CR con x HMI definita a w = 13].

**Inversione persistente** (persistenza **P = 13 CR primario**, sensibilità 7 e 26), tutta **dentro la finestra**:
k_r = prima CR con x(k_r) > 0, ultimo valore definito precedente ≤ 0, e x > 0 in tutte le CR definite di
[k_r, k_r + P − 1] ⊆ finestra, con almeno P − 1 definite. **Copertura minima:** almeno P valori definiti nella finestra.
Esiti, distinti:
- «ok»: t_r = zero interpolato linearmente fra l'ultimo valore definito prima di k_r e x(k_r), se le due CR distano al
  più **3 CR** (massimo buco interpolabile); altrimenti «ok (zero non interpolato)» con le due CR che racchiudono lo zero;
  si riportano sempre le CR che racchiudono lo zero (`k_before`, `k_r`);
- «invertita prima della copertura»: le prime P CR della finestra (tutte dentro la finestra) hanno almeno P − 1 valori
  definiti, tutti positivi (un solo valore positivo non basta);
- «indeterminata (fine dei dati)»: una candidata non smentita fino all'ultimo valore definito, che coincide con la fine dei
  dati, non può completare la persistenza (una candidata già smentita da un valore ≤ 0 non conta);
- «nessuna inversione confermata entro la chiusura della finestra»: una candidata non smentita arriva al termine di una
  finestra chiusa dal **confine fra cicli** (ciclo 24) senza completare la persistenza. Il motivo del limite è passato
  esplicitamente al classificatore: la finestra del ciclo 25 è chiusa dalla **fine della copertura comune** (HMI a
  w = 13), quindi lì una candidata non smentita resta «indeterminata (fine dei dati)» anche nelle serie (w = 7, 1, WSO) che
  proseguono oltre;
- «indeterminata (copertura insufficiente)»: meno di P valori definiti nella finestra, oppure una candidata senza copertura
  sufficiente e nessuna conferma successiva;
- «nessuna inversione con copertura sufficiente»; «nessun dato».
Accanto: tutti i passaggi per lo zero nella finestra (con le CR che li racchiudono) e la **separazione** fra il primo
passaggio verso l'alto e l'inversione persistente (separazione fra eventi, non permanenza vicino a zero); se il primo
passaggio verso l'alto attraversa un buco > 3 CR si conserva quell'intervallo e la separazione è «n.d.».

**Accumulo polare (§ 7.4, «delayed polar-field build-up»), al picco proprio.** x_max = primo massimo di x in
[k_r, fine della finestra] (a parità vale il primo; si riportano picco, CR del picco e copertura [k_r, ultima CR
definita]); t₅₀ = prima CR con x ≥ 0,5·x_max, interpolata linearmente fra valori definiti consecutivi; se già x(k_r) ≥
0,5·x_max, t₅₀ = k_r. Se x_max cade nelle ultime 6 CR del tratto effettivo (il minore fra il termine della finestra e
l'ultima CR definita: campo ancora in crescita), t₅₀ è «indeterminato». Si esportano `build_lo`, `build_hi`, Δt₅₀ in CR
e in anni e i conteggi concordi/discordi/pari/valutabili per sorgente, w e P (`concordance` nel riepilogo).
Si riportano t₅₀ − t_r e t₅₀ − inizio della finestra. Il termine della finestra è comune a HMI e WSO.

**Ritardi N − S** per ciclo: Δt_r = t_r,N − t_r,S e Δt₅₀ (in CR e anni), definiti solo se entrambi gli emisferi hanno un
valore numerico.

**Associazione con Ṫ (descrittiva, previsione 4).** Finestra precedente comune: dall'inizio della finestra di ricerca
fino a ⌊min t_r⌋ fra le inversioni **determinate** (una sola se l'altra non lo è; nessuna → «n.d.»), sulle sole CR in cui
T e |Ṫ| sono definiti **in entrambi** gli emisferi. Per ogni emisfero: media di |Ṫ_h| (include anche tratti di declino,
dichiarato), media di Ṫ_h con segno (salita netta) e media di T_h. Per ciclo: l'emisfero con |Ṫ| medio maggiore («pari»
se uguali) «inverte più tardi: sì / no / pari / n.d.» e lo stesso per t₅₀. Si riportano i conteggi concordi e discordi
**sui soli cicli valutabili**, senza inferenza.

**Controllo WSO.** Le stesse regole e le stesse finestre sulla serie WSO. Si riportano t_r, t₅₀ e Δt_r WSO accanto a HMI
(WSO misura oltre ±55°: controllo di tempi, non di ampiezze).

## 3. H7 — quadratura di T con segno col dipolo polare

**T con segno** (eq. 15, variante A): T̃_h(k) = s(k)·T_h(k), s = +1 per k < k*_h, −1 per k ≥ k*_h (confine magnetico
di H2 per emisfero; per il totale, la stessa regola sulla somma N + S di Φ, con T_tot = SG₇(√(T_syn,N + T_syn,S))).
Poiché s cambia segno a ogni ciclo, T̃ e il dipolo hanno il **periodo magnetico** nominale P_mag = 294 CR (22 anni,
nessuna stima del periodo): la quadratura corrisponde a uno sfasamento di 73,5 CR.

**Diagnostica primaria: fase inversione–massimo di attività**, per N, S e totale e per entrambi i cicli quando
valutabili: k_max = CR del primo massimo di T nella finestra del ciclo (si segnala «al bordo» se dista meno di 6 CR dal
bordo più restrittivo fra quello della finestra e quello della copertura valida di T; e «massimi multipli», se un altro massimo locale ≥ 90 % del primo dista almeno 13 CR); Δ_q = t_r − k_max in CR e
in gradi (360°·Δ_q/294). In un oscillatore in quadratura il dipolo passa per lo zero al massimo di T (Δ_q = 0).
**Regola di lettura fissata:** «approssimativamente in quadratura» se |Δ_q| ≤ 36,75 CR (entro 45° dalla quadratura) e il
massimo non è al bordo; «n.d.» se t_r o k_max mancano o il massimo è al bordo; altrimenti «non in quadratura secondo la
regola fissata». Con meno di un ciclo magnetico di HMI (≈ 221 CR) questa è la diagnostica più diretta.

**Controllo descrittivo: correlazione ritardata** r(L) = corr(T̃(k), D(k + L)) per L = −100…+100 CR sulle coppie definite
(almeno 100; r(L) e il numero di coppie salvati per ogni L in `H7_LAGGED.csv`); L*, r(L*), r(0), fase 360°·L*/294; L*
sul bordo della griglia si segnala. Nessuna regola su r(0) (poco affidabile su una finestra parziale); il segno di L*
dice se T̃ precede D con la convenzione s = +1 nel ciclo 24.

**Sensibilità H7** (ciascuna ricalcola le grandezze dichiarate): D con w = 7 e w = 1 (inversioni ricalcolate con la
stessa w); P = 7 e 26 (inversioni ricalcolate); WSO (inversioni WSO); T con maschera di sorgente (`activity("source_mask")`,
cambia T e T̃, non le inversioni); confine dei cicli spostato di ±13 CR (cambia solo T̃ nella correlazione). Si
riportano stabilità, cambi di segno di Δ_q ed esiti indeterminati.

## 4. Limiti dichiarati

Un solo ciclo completo (24) e uno in corso (25) per emisfero; fascia 60–75° ≠ calotta né dipolo assiale; WSO a risoluzione
grossolana; T magnetico al posto di √SSN; il confine dei cicli è una regola di flusso, non un minimo di SSN; T_h include la
coda del ciclo precedente; lettura descrittiva, senza inferenza su quenching o τ.

## 5. Codice, prodotti, ordine

- Script `scripts/eq8_h1_h7_reversal_quadrature.py`: `selftest` (sintetico: inversione nota con interpolazione, passaggio
  breve scartato dalla persistenza, esiti distinti compresi un solo valore positivo iniziale, candidata tardiva smentita,
  conferma non oltre la finestra, buco > 3 CR, serie vuota o costante; accumulo t₅₀ con picco proprio, campo in crescita,
  soglia già superata; **caso interamente sintetico con periodo 294 CR** in cui T̃ precede D di un quarto: L* ≈ 73,5,
  fase ≈ 90°, Δ_q ≈ 0 e lettura «in quadratura»; massimi multipli; conversione CR → data; JSON senza valori non finiti;
  ricevuta assente, ricevuta esclusiva, input alterato, tentativo interrotto e corsa conclusa rifiutati),
  `freeze --approval` (ricevuta atomica ed esclusiva), `run` (una corsa), `dryrun --out` (cartella nuova fuori da
  `results/`; momenti HMI e WSO sintetici; catalogo e attività osservati, lato predittore già visto; i file dei momenti
  osservati letti solo come byte per le impronte).
- Prodotti in `results/EQ8_HMI/H1_H7_REVERSAL/`: `H1_REVERSALS.csv` (una riga per sorgente × w × P × ciclo × serie, più
  N − S con l'associazione), `H1_ZERO_CROSSINGS.csv`, `H7_QUADRATURE.csv`, `H7_LAGGED.csv`, `H1_H7_SUMMARY.json` (JSON
  senza NaN), ricevuta di corsa. Costo: secondi.
- Ordine: revisione di Codex fino ad ACCETTO → congelamento → corsa → riconteggio di Codex → sezione nel programma e righe
  D (test 4 / previsione 4, ramo inversione e accumulo; § 6 quadratura) riviste da Codex.
