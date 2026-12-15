# Revisione indipendente: protocollo C (eq. 8, HMI, R1/C2)

**Esito: MODIFICO.** Il codice segue fedelmente il protocollo congelato. Il problema sta nel generatore empirico prescritto al § 1: conta due volte il rumore entro cella. Le varianze dei residui medi di cella risultano così gonfiate di circa il 35–40% e l'AR(1) risulta attenuato. È proprio il difetto che C doveva correggere rispetto alla tappa B. La corsa in atto può arrivare in fondo e il suo esito resta leggibile, ma solo come prova **conservativa**. Per avere un generatore davvero calibrato serve un emendamento con una nuova corsa: una semplice correzione del codice non basta.

## Fonti consultate (tutte in sola lettura)

- `reviews/NOTE_CODEX/CONSEGNA_CODEX_A_CLAUDE_20261214.md`
- `docs/PROTOCOL_EQ8_HMI_C_RECALIBRATION.md`, per intero
- `scripts/eq8_hmi_protocolC.py`, per intero
- `scripts/eq8_hmi_r1.py`: righe 30–629 e 727–822, cioè predittori, `Level`, fit, `procedure`, `truth_denominator`, `scenarios`, `summarize`
- `scripts/eq8_hmi_r1_observed.py`: righe 38, 51, 60–119 e 180–284, cioè `gate`, `verdicts`, `adequacy_check`
- `reviews/EQ8_R1_C2_POWER_TOOLS/lancia_protocollo_c.sh`
- `results/EQ8_HMI/R1/FREEZE_PROTOCOL_C.json`
- `results/EQ8_HMI/R1/PROTOCOL_C/META.json` e conteggio delle righe di `REPLICATES.jsonl`
- `results/EQ8_HMI/R1/OBSERVED/OBSERVED.json`: sezioni R1 e C2 su adeguatezza, verdetti e `tau_profile`
- `reviews/EQ8_PROTOCOL_C.log` e `reviews/EQ8_R1_C2_POWER_direct.log` (righe con start/exit)
- `docs/SEED_REGISTRY.md`, riga 85

**Lettura di dati intermedi.** Per verificare l'ipotesi principale ho letto da `REPLICATES.jsonl` soltanto i campi `adequacy` (sd_cell e ar1_cell) di 40 delle 200 repliche di verifica della nulla M1 centrale (slot 1, righe 599–638). Non ho guardato statistiche di rilevazione, margini o τ. Non ho usato Git, non ho lanciato calcoli e non ho modificato file.

---

## Rilievi, dal più rilevante

### 1. (Alta) Il generatore conta due volte il rumore entro cella

**Dove.** Nel protocollo, § 1, righe 47–62: la replica è definita come y\* = μ + u_c·W + ε·v. Nel codice:

- `eq8_hmi_protocolC.py:165` definisce `within_residual = residual − cell_residual[cell]`;
- le righe 195–196 moltiplicano quella componente per un segno di famiglia, con `family_sign[self.family]`.

**Meccanismo.** Il residuo osservato di cella u_c è la media pesata per Φ dei residui di regione. Contiene quindi già l'errore campionario della media entro cella, mentre le εᵢ hanno per costruzione media pesata nulla in ogni cella.

Quando una cella contiene più famiglie, i segni di Rademacher indipendenti rompono quel vincolo. La media di cella della replica diventa u_c·W + Σφᵢεᵢvᵢ/Σφ, e il secondo termine ha varianza attesa Σ_f(Σ_{i∈f}φᵢεᵢ)²/(Σφ)².

Il rumore entro cella entra così due volte: dentro u_c e di nuovo come media dei segni. Le conseguenze sono due:
- la sd dei residui di cella cresce;
- l'AR(1) si diluisce, perché il termine aggiunto è quasi indipendente fra rotazioni.

Questo vale per R1 e anche per C2. La (13) aggrega con gli stessi pesi φ, e le celle di C2 (con almeno 3 regioni) comprendono tutte le regioni della cella.

**Riscontro empirico (verificato).** Sulle 40 repliche della nulla M1 lette (slot 1, verifica):

| | osservato | media delle 40 repliche | repliche oltre l'osservato |
|---|---|---|---|
| R1, sd_cell M1 | 13,88 | ≈16,1 (rapporto delle varianze ≈1,35) | 5 su 40 sotto |
| R1, ar1_cell M1 | 0,163 | ≈0,096 | 5 su 40 sopra |
| C2, sd_cell M1 | 12,28 | ≈14,6 (rapporto delle varianze ≈1,41) | 2 su 40 sotto |
| C2, ar1_cell M1 | 0,300 | ≈0,155 | 1 su 40 sopra (0,314) |

Il segno e l'entità degli scarti coincidono con quanto prevede il meccanismo: un fattore 1/(1+κ) con κ≈0,35–0,4 sulla varianza, combinato con il fattore di Bartlett del rilievo 2.

**Conseguenze.**

- **Controllo di riproduzione** (§ 4). In C2 l'osservato sta vicino al 2,5° percentile per la sd e vicino al 97,5° per l'AR(1). Il controllo può fallire per un artefatto del generatore, non dei dati, e C finirebbe di nuovo «non calibrato» in C2.
- **Se il controllo passa.** Soglie dei nulli, soglie dei margini (calibrazione a δ = m) e soglia di τ sono stimate su repliche più rumorose dei dati. Il controllo dei falsi positivi resta valido nel verso conservativo. Potenza ed esclusione a δ = 0 risultano invece sottostimate.
  - Gli esiti negativi («dinamica non rilevata», «insensibile a m», «nessun margine escludibile», «τ non identificabile») non si possono attribuire ai soli dati.
  - Gli esiti positivi restano difendibili.

**Test che lo confermerebbero.** Sono test che non simulano, ma li deve lanciare Codex o Gianluca.

- **T1, sui dati.** Partendo da `ROWS_R1_sqrt_masked.csv`, dal fit M1 osservato e da `family_id`, calcolare per ogni cella:
  - u_c²;
  - S_c = Σ_f(Σ_{i∈f,c}φᵢεᵢ)²/(Σφ)².

  Poi κ = mean(S_c)/mean(u_c²). Un κ≈0,3–0,4 conferma l'ipotesi; un κ≈0 la smentisce.
- **T2, a corsa finita.** Dalle 200 repliche di verifica dello slot 1, confrontare la media di sd_cell² con sd_oss²·(1+κ), separatamente per R1 e C2.

**Natura del rimedio.** Il codice implementa alla lettera la formula del protocollo, quindi serve un **emendamento**, non una correzione. Ne seguono un nuovo congelamento, una nuova fascia di semi registrata e una nuova corsa.

La correzione minima che propongo: ricentrare per cella la componente entro cella, cioè ε\*ᵢ = εᵢvᵢ − Σ_{j∈c}φⱼεⱼvⱼ/Σ_{j∈c}φⱼ. Così la media di cella della replica è esattamente u_c·W. In alternativa si può applicare il segno a livello di cella, ma si perde la dipendenza per famiglia.

### 2. (Media) Attenuazione strutturale dell'AR(1) da parte del selvaggio dipendente

Moltiplicare residui fissi per W con ρ_W(1) = 1−1/L dà un'autocovarianza di ritardo 1 attesa pari a Σu_t u_{t+1}·(1−1/L). Anche senza il rilievo 1, l'AR(1) atteso viene quindi ridotto di un fattore:
- 0,83 con L = 6;
- 0,67 con L = 3;
- 0,92 con L = 12.

Per l'AR(1) osservato in C2 (0,30) il valore atteso centrale è circa 0,25 anche con un generatore senza doppio conteggio.

Il protocollo lo dichiara solo in parte (riga 59: «la riproduzione dell'AR(1) si verifica in § 4»). Il problema non invalida la corsa, ma va riportato e preso in considerazione in un eventuale emendamento: per esempio L = 12 come primaria, oppure blocchi mobili come primaria.

### 3. (Media) Scarso valore diagnostico dell'adeguatezza e molteplicità della riproduzione

- **Adeguatezza.** La regola min–max su 1800 repliche centrali è quasi circolare, perché il generatore è costruito dagli stessi residui. Passarla dice poco.
- **Riproduzione.** Combina 8 intervalli marginali al 95%: 2 statistiche, 2 modelli, 2 livelli. In R1 gli 8 si riducono di fatto a 4, perché M2 coincide con M1 (a = 0 e stessa sd e AR(1) in `OBSERVED.json`, righe 38–46). Anche con un generatore corretto la probabilità di almeno un fallimento non è trascurabile.

Non è un errore, perché è fissato prima della corsa, ma va detto nel riepilogo.

### 4. (Bassa-media) Precedenza di B su C garantita solo dal lanciatore

`O.gate()` controlla solo la scala `sqrt` (`eq8_hmi_r1_observed.py:51`). La precondizione «i due riepiloghi di B prima di C» è quindi verificata solo da `lancia_protocollo_c.sh`, righe 12–24. Il lanciatore controlla le stringhe di uscita nel log e `n_replicates == 10991`: il conteggio è corretto, perché 9·399 + 2·200 + 7·5·200 = 10991.

Restano tre debolezze:
- il lanciatore non controlla impronte o META di variante B;
- il lanciatore non è fra le impronte della ricevuta C;
- se il controllo fallisce, lo script termina con errore (`set -e`) e non resta in attesa, nonostante il messaggio.

Nel caso concreto il log conferma l'ordine (rilievo 8). Non serve rifare la corsa.

### 5. (Bassa) Fragilità della ripresa

`read_replicates` (righe 237–250) interrompe tutto con errore su una riga JSON troncata, come quella che lascerebbe un'uccisione a metà scrittura. La ripresa diventerebbe impossibile senza una riparazione manuale del prodotto. La validazione per seme è invece rigorosa: slot, fase, verità, variante, seme, cv, livelli e duplicati.

Suggerisco di stabilire, prima di averne bisogno, una procedura documentata di troncamento dell'ultima riga incompleta.

### 6. (Bassa) Prefisso di lettura assente nell'output

Il § 5 chiede il prefisso «dopo ricalibrazione post hoc». `O.verdicts` produce invece le formulazioni della tappa B senza prefisso. Il prefisso è presente solo come `status: "post hoc, non cieco"` al livello principale di `SUMMARY_C.json`. Va aggiunto nella compilazione del riepilogo, non nel codice.

### 7. (Bassa) Variante con errore del proxy

- L'errore AR(1) (0,5 G, φ = 0,25, da `E.ETA["low"]`) si somma al T_syn **osservato**, come prescrive il protocollo. Nella tappa A si sommava invece al latente: in C quindi si somma a una serie già rumorosa.
- `E.transform` rende nullo il valore negativo prima della radice (`clip(lower=0)`, riga 57). Per questo non possono nascere NaN e la corsa non dovrebbe interrompersi in questa variante.
- Vicino ai minimi l'azzeramento introduce però una piccola distorsione positiva di √T.
- Le posizioni delle lacune restano invariate (NaN + rumore = NaN).

### 8. Stato dell'esecuzione (dai file)

- Attesa della fine della variante B dalle 15:57:47. Riepiloghi di B: R1 alle 18:23:24 e C2 alle 18:23:25, entrambi con «exit 0». Avvio di C alle 18:23:47.
- `META.json` lega la corsa all'hash della ricevuta, con 7991 coppie.
- Il log arriva a «6400/7991». `REPLICATES.jsonl` contiene 6462 righe. È presente un `.lock`. Non ci sono traceback.
- `pool.map` conserva l'ordine. Le righe 1–3991 sono quindi la parte centrale, poi blocchi mobili (3992–4991), L = 3 (4992–5991) e L = 12 (5992–6991). La riga 6462 cade nello slot 23 (L = 12, M2 con δ = 10%). La variante con errore del proxy (slot 26–30) non è ancora iniziata.
- Non posso verificare se il processo sia ancora vivo: servirebbero strumenti di sistema che non ho usato.
- Il lanciatore esegue `summary` subito dopo `power`. `SUMMARY_C.json` sarà quindi prodotto automaticamente, prima che questa revisione sia discussa (rilievo 1, raccomandazioni).

---

## Verificato senza rilievi

- **Piano delle repliche.** Slot 0–8 con 199 di calibrazione e 200 di verifica; slot 9–10 con 200 di sola verifica; slot 11–30 con 4 varianti × (M1 + 4 margini) × 200. Il totale è 7991, coerente con ricevuta e META. L'ordine è NULLS, DYNAMIC, OTHER, come nel runner: slot 9 = M2 di solo tasso, slot 10 = M4 di sola crescita.
- **Semi.** Seme = 37 400 000 + 1000·slot + r (r = 0–198 per la calibrazione, 200–399 per la verifica). Il massimo è 37 430 399, dentro la fascia registrata (`SEED_REGISTRY.md:85`). C'è un seme per risposta appaiata R1/C2.
- **cv.** Attivo per tutte le verifiche e per la calibrazione dei nulli, spento per la calibrazione dinamica, come in `E.scenarios`.
- **Residui M1.** Vengono da `E.fit_denominator(t2[0])`, lo stesso fit M1 del runner. Il fit osservato ha a = 0, quindi i residui coincidono con quelli di M0. I pesi lv.w = φ/mean(φ) coincidono con quelli di `adequacy_stats`.
- **Medie sotto i cinque nulli e sotto le verità dinamiche.** Usano `truth_denominator` sui predittori osservati, con β_K stimato con D_K fisso e minimi quadrati pesati.
- **Riferimenti di τ.** `tau_for` usa a₁ = 10% a T mediano e il `ref` dei predittori osservati, cioè T_med = 2,22. `tau_true_profile` è calcolato come nella tappa A.
- **Appaiamento.** Una sola risposta per regione; C2 si ottiene con `lv.aggregate`, cioè la (13) pesata per φ sulle celle con almeno 3 regioni. `observed_response` (unione uno-a-uno su HARPNUM e T_REC, con conteggio e finitezza) e `verify_cells` (predittori di C2 contro l'esportazione) bloccano campioni diversi.
- **Selvaggio dipendente.** Media mobile di L gaussiane con peso 1/√L, che dà varianza 1 e nucleo di Bartlett 1−|k|/L. Emisferi indipendenti. Il processo è costruito sul calendario intero con convoluzione `valid`: ai bordi non ci sono troncamenti, e le celle vuote valgono NaN ma non vengono mai indicizzate.
- **Blocchi mobili.** N e S restano appaiati. Il riempimento in avanti avviene entro il blocco sorgente. Le origini inammissibili vengono scartate. La ricentratura per posizione ed emisfero è esatta, e il selftest verifica che la media sia nulla.
- **Soglie e regole di inferenza.** Riuso di `E.summarize` con `VARIANTS` e `tasks` sostituiti tramite `patch.multiple`. Funziona perché `summarize` usa variabili globali del modulo. Le regole sono:
  - massimo dei q95 dei cinque nulli;
  - margini a δ = m;
  - soglia di τ dalla calibrazione degli slot 5–8;
  - Wilson ≤ 5% ed esclusione ≥ 80% al centro e in ogni variante (accoppiate 11+5k);
  - specificità della forma (2) contro lo slot 10, con Wilson ≤ 10%;
  - τ identificabile a ≥ 80% in uno scenario dinamico centrale.

  Il controllo di completezza del runner, saltato con `allow_incomplete=True`, è sostituito da `read_replicates(complete=True)` più la ricevuta C. `verify_stage_a` è coperto da `O.gate()`.
- **Rilettura del fit osservato.** τ è ricostruito come primo punto della griglia con profilo ≤ TIE, la stessa regola di spareggio di `fit_models`. Con a = 0 si ottiene `tau_defined = False`. I margini con chiavi float sono compatibili con `O.verdicts`.
- **Quantili della riproduzione.** `lower` al 2,5% e `higher` al 97,5%, su esattamente 200 valori finiti, come nel § 4.
- **Ricevuta.** Contiene le impronte di protocollo, codice C, runner, script osservato, prechecks, ricevute A/B ed esportazioni osservate, più l'approvazione scritta. `power` e `summary` la verificano, insieme a `O.gate()`, prima di procedere. `SUMMARY_C.json` viene scritto in modo atomico. Il lock evita corse concorrenti.
- **Continuità con la tappa B.** «Non calibrato» resta l'esito pre-registrato. `SUMMARY_C` riporta `stage_B` accanto a `verdict_C`. Non c'è cecità ed è dichiarato.

## Ipotesi e test ancora da fare

1. T1 e T2 del rilievo 1: confermano o smentiscono il doppio conteggio e ne stimano κ.
2. A corsa finita, la posizione dell'osservato C2 rispetto all'intervallo 2,5–97,5% sia della sd sia dell'AR(1). Previsione: rischio concreto di fallimento in C2 per artefatto.
3. Verificare che il processo sia vivo e che la variante proxy non si interrompa. Dal codice è atteso così, per l'azzeramento in `transform`.
4. Per un eventuale emendamento C′:
   - ricentratura entro cella (rilievo 1);
   - scelta della banda primaria o dei blocchi mobili alla luce del rilievo 2;
   - nuova fascia di semi registrata;
   - selftest che verifichi E[sd_cell²\*] ≈ sd_oss² e un AR(1) atteso non attenuato oltre 1−1/L su risposte sintetiche.

## Raccomandazioni operative

- Non interrompere la corsa.
- Registrare questo rilievo con data e ora **prima** di leggere `SUMMARY_C.json`, così la decisione sull'emendamento non dipende dall'esito.
- Riportare C come «ricalibrazione post hoc, generatore conservativo (rumore di cella sovrastimato di circa il 35–40% in varianza, AR(1) attenuato)».
- Attribuire peso solo a eventuali esiti positivi. Un «non calibrato» di C in C2 va letto come un probabile artefatto del generatore.

**MODIFICO**
