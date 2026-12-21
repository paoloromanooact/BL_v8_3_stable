# Eq. (8), test prospettico HMI — studio di orizzonte (CONGELATO il 21/12/2026, copia della bozza rev. 4)


**Congelato il 21/12/2026** con il via permanente di Gianluca (programma § 10, 15/12) dopo l'ACCETTO di Codex sulla rev. 3 (`RISPOSTA_ORIZZONTE_CODICE_R3.txt`) e sulla riserva dei semi (`RISPOSTA_ORIZZONTE_SEMI_R5.txt`). Studio solo sintetico: il congelamento osservativo del test prospettico resta a Gianluca. Ricevuta: `results/EQ8_PROSPECTIVE_HMI/HORIZON/FREEZE_HORIZON.json`.
Studio **solo sintetico**: nessuna risposta osservata viene letta. Le due forme dell'eq. (8), il § 7.1 della nota e τ.
Riferimenti:
- bozza del test prospettico `docs/PROTOCOL_EQ8_PROSPECTIVE_HMI_DRAFT.md` (REV. 2);
- specifica di Codex `reviews/REVISIONE_MUTUA_EQ8_20261220/SPECIFICA_ORIZZONTE_R2_CODEX.txt`;
- codice `scripts/eq8_prospective_horizon.py`, le cui costanti sono le regole di questo protocollo.

## REV. 2 (21/12) — MODIFICO di Codex sulla rev. 1 (`reviews/REVISIONE_MUTUA_EQ8_20261220/RISPOSTA_ORIZZONTE_CODICE_R1_DETTAGLIO.txt`)

Questa sezione prevale sul testo della rev. 1 che segue.

1. **AR(1) delle celle** (`cell_stats`, bloccante). La correlazione a ritardo 1 usa **tutte** le coppie di celle a distanza
   esatta di una CR nello stesso emisfero: Σ(a − m)(b − m)/√(Σ(a − m)² Σ(b − m)²), con m la media di tutte le medie di
   cella. Prima si usavano 57 coppie su 236, perché le celle N e S sono intercalate.
   - Con meno di 3 coppie o dispersione nulla le statistiche sono NaN: la replica è fuori involucro e non dà verdetto.
   - Centri, involucro e soglie si rigenerano con la statistica corretta.
2. **Calibrazione.** Il vincolo è (1 + primi attraversamenti fino a k)/(N + 1) ≤ 0,8 A_k, con N = 4095 e denominatore 4096.
   - La soglia è la (consentiti + 1)-esima statistica più alta fra le repliche non ancora attraversate.
   - Si attraversa solo con LR > soglia.
   - Provato anche con pareggi e righe fuori involucro.
3. **Errore su T.** Una sola traiettoria d'errore, fissata dal seme 38 000 001: AR(1) 0,9 per emisfero sulla griglia CR,
   sd 5% di T_med. Passa per lo stesso filtro e la stessa interpolazione di R1: T0 + interp(SG7 ordine 0 dell'errore) e
   R7 + interp(SG7 ordine 1), alle posizioni x delle righe. Le posizioni x delle regioni nuove si spostano con la rotazione.
4. **Confine del ciclo 26: fisso per tutte le righe**, secondo il calendario di destinazione. È CR 2351 = 2223 + 128 (inizio
   del ciclo 25 nella serie mascherata, più lo spostamento). Righe nuove: 57 nel ciclo 25 (CR 2320–2350) e 929 nel 26.
5. **Calendario sintetico, esplicito.**
   - Dati: rotazioni che iniziano entro il 31/12/2034 (CR 2320–2426; la CR 2426 inizia il 13/12/2034 e finisce il
     09/01/2035).
   - Date delle verifiche: fine della rotazione «ultima CR dell'anno + 4», cioè tra aprile e maggio dell'anno successivo,
     dal 2028 al 2035. È uno scenario sintetico; il calendario operativo va concordato con Gianluca.
   - Le righe con mappa tardiva passano alla verifica successiva e le righe si ordinano per verifica effettiva: ogni
     verifica resta un blocco iniziale (prova 19).
6. **Disegno.** Ripartizione uniforme entro l'anno: lo stesso numero atteso per ogni CR dell'anno, intero con resto
   maggiore. Ogni riga nuova porta predittori, composizione e flusso della sua riga modello. Il risultato vale **condizionato
   al disegno e al seme**.
7. **Integrità.** `summarize()` non dichiara «calibrato» se manca o è duplicata una replica attesa, o se manca il controllo
   della griglia.
8. **Convergenza della griglia, sul disegno intero.** Si confrontano la griglia di A e quella doppia (nodi fini di A) su 8
   traiettorie, nel nodo centrale.
   - Requisito: |Δ log₁₀ LR₂₁| ≤ 0,05 a ogni verifica.
   - Prova breve del 21/12: 0,0016.
9. **Stress.** Per ciascuno si riportano la frazione fuori involucro e l'elenco dei nulli con Wilson superiore oltre il 4%
   («non robusto a …»). Si applicano con le soglie centrali, come verifica di trasferibilità.
10. **Prima di usare la potenza per una decisione osservativa** (non in questo studio sintetico), cioè prima del
    congelamento osservativo:
    - il controllo di adeguatezza del § 16(i) su blocchi HMI riservati: curtosi entro cella e autocorrelazione a 2 CR;
    - i prior propri del prospettico osservativo, con soglie ricalibrate per quella specifica.

    Il generatore E-b riusa parametri derivati da risposte storiche HMI: va dichiarato.
11. **Lettura.** La regola sulla potenza al 20% si interpreta solo dopo una verifica O1 superata. I quantili di τ sono
    descrittivi.
12. **Prove con esito atteso: 19 su 19.** Le nuove, rispetto alle 15 della rev. 1:
    - celle N/S intercalate;
    - NaN con statistiche mancanti;
    - pareggi e righe fuori involucro nella calibrazione;
    - mappa tardiva con riordino.
13. **Prova breve del 21/12.** 20 repliche per cella con tutti gli stress (`reviews/EQ8_HORIZON_SMOKE_20261221/`):
    - durata 4 min 23 s, picco 3,2 GB, integrità senza problemi;
    - corsa intera stimata in 10–15 minuti.

---

Testo della rev. 1 (superato dove la REV. 2 dispone diversamente):

## 1. Domanda

Con le regioni HMI nuove dalla CR 2320 (inizio 13/01/2027) alla fine del 2034, e otto verifiche annuali con spesa dell'α,
quanti anni servono perché il rapporto predittivo integrato della forma 2 (M2) sulla forma 1 (M1) rilevi un calo dinamico?
Il falso verdetto familiare va tenuto entro il 4% per O1.

## 2. Disegno (fisso, costruito una volta)

- **Storia.** Le righe R1 HMI, CR 2106–2309 (1938 regioni): solo predittori e composizione, colonne di risposta mai lette.
- **Futuro.** Per ogni CR 2320–2426 si prende un numero atteso di regioni dalle medie annue di Codex (2,71 · 1,32 · 0,98 ·
  3,99 · 10,80 · 17,40 · 18,71 · 18,15 per CR, dal 2027 al 2034).
  - I conteggi sono interi, con resto maggiore entro l'anno.
  - Le regioni si estraggono dalle righe storiche entro ±6 CR della rotazione modello CR − 128.
  - Dove la serie mascherata non ha righe, la finestra si allarga simmetricamente fino a ±26 CR. Oggi accade per 12
    regioni, con ±7–9.
  - Seme del disegno: 38 000 000.
  - Le famiglie modello diventano famiglie nuove. Il ciclo 24 del modello diventa il 25, il 25 diventa il 26.
  - Risultato: 986 regioni, di cui 929 nel ciclo 26.
- **Verifiche.** La verifica k comprende le righe degli anni fino al 2026 + k la cui mappa n + 4 è prodotta entro la data
  della verifica, cioè la fine della rotazione «ultima CR dell'anno + 4», verso maggio dell'anno successivo.
  - Le righe con mappa tardiva passano alla verifica successiva.
  - Regioni cumulate: 35, 53, 66, 122, 262, 488, 750 e 986.

## 3. Verosimiglianza e statistica (algebra e griglie del passo A, importate senza modifiche)

- **Covarianza.** Σ = s₀² (Φ/Φ_med)^{2q} I + v K_AR1(CR, emisfero) + w_fam F + w₂₆ H₂₆.
  - w_fam = v/2, come in A.
  - w₂₆ = v: è lo scarto d'intercetta del ciclo 26 per emisfero, cioè l'intercetta del ciclo 26 con incertezza fissata.
- **Composizione.** Quella del runner congelato; le righe del ciclo 26 usano le colonne del ciclo 25, compresa la pendenza
  di Joy.
- **Prior sulla composizione: piatto.** Tutte le colonne sono identificate dalla storia, quindi il rapporto predittivo
  p(nuovo | storia) è proprio e non dipende dalla costante del prior piatto.
- **Prior del modello:** quelli primari di A, cioè calo U(0; 0,5) e τ log-uniforme su [0,1; 5] anni.
  - Griglia: c = 0, 0,02, …, 0,50 e 27 nodi di log₁₀ τ, estremi compresi; G = 701 denominatori.
- **Statistica.** ℓ_m(k) = log Z_m(storia ∪ nuovo fino a k) − log Z_m(storia).
  - Statistica di O1: LR₂₁(k) = (ℓ₂ − ℓ₁)/ln 10. Si salva anche LR₁₀.
  - Calcolo: righe in ordine storia → futuro per CR, quindi ogni verifica è un blocco iniziale della fattorizzazione di
    Cholesky.
  - Precisione: il calcolo incrementale coincide con quello gaussiano diretto entro 5 × 10⁻¹³ (prova 5).

## 4. Generatore e rumore

- **Generatore.** È quello di E-b (`mean_signal`, `sigma_of`, `recentre`, `ar1_unit`, importati), sulla storia e sul futuro.
  - Componenti aggiunte: effetto di famiglia N(0, v/2) e scarto del ciclo 26 N(0, v) per emisfero.
  - Verità: `truth_denominator` del runner, sui predittori latenti.
  - Ogni replica rigenera anche la storia.
- **Nodi del rumore.** Ampiezza {0,75; 1; 1,33} × AR(1) di cella {0,05; 0,18; 0,35}; nodo centrale 4.
- **Statistiche di ogni replica, solo sulla storia.** Si calcolano i residui pesati di M1 al calo di riferimento del 10% e
  le medie di cella pesate per flusso (celle con almeno 3 regioni). Da queste: ln sd e AR(1) delle celle consecutive per
  emisfero.
- **Centri dei nodi.** Mediana di 200 repliche M1 generate in quel nodo.
- **Assegnazione.** Nodo più vicino, nello spazio standardizzato con la dispersione del nodo centrale; in parità vale
  l'indice minore.
- **Involucro, regola del testo (lezione di B1).** Per coordinata: quantile 2,5% (`lower`) del nodo con centro minimo e
  97,5% (`higher`) del nodo con centro massimo; parità all'indice minore; bordi inclusi.
  - Fuori involucro la replica è «non calibrata» e non dà verdetto.

## 5. Calibrazione, verifica, potenza

- **Nulli:** M0, M1, M3 (ritardo 3), M4 di sola crescita (δ = 0,2), M5 κ = 3 e M5 κ = 8.
  - Repliche: 4095 di calibrazione e 4096 di verifica indipendenti, per nullo, generate nel nodo centrale.
- **Soglie.** Comuni per verifica, sul nullo peggiore, con regola del primo attraversamento.
  - Vincolo: (1 + primi attraversamenti fino a k)/N ≤ 0,8 A_k, con A_k = 0,04 (k/8)².
  - Un pareggio non attraversa la soglia.
- **Calibrato** se per ogni nullo il limite superiore di Wilson al 95% del falso verdetto cumulato a otto anni è ≤ 0,04.
- **Potenza.** M2 con δ = 10, 20 e 30%, 2048 repliche ciascuno. Si riporta la frazione che attraversa entro la verifica
  k, per k = 1…8: è la curva di orizzonte.
- **Regola della REV. 2, punto 7.** Se il limite inferiore di Wilson della potenza a otto anni per δ = 20% è sotto 0,80,
  il test si congela come **monitoraggio descrittivo**, senza verdetto.
- **Stress, con le soglie centrali.** 1024 repliche per verità; si riportano falsi verdetti e potenza.
  - Fase ±13 CR: modello CR − 115 e CR − 141.
  - Selezione per flusso: escluse le regioni nuove sotto il 25° percentile del flusso storico.
  - Errore correlato su T prima della SG: AR(1) 0,9, sd = 5% di T_med, derivata SG a 7 CR.
  - Rumore vero nei nodi d'angolo 0 e 8.
  - Ogni stress con limite superiore di Wilson dei falsi verdetti a otto anni oltre 0,04 si dichiara «non robusto a …».
- **Leva.** Per ogni verifica: regioni nuove e dispersione di (1 anno · Ṫ)² a pari T fra le regioni nuove.
- **τ.** Quantili posteriori 5–50–95% all'ultima verifica, solo descrittivi.

## 6. Differenze dichiarate dalla specifica di Codex (da rivedere)

1. **Disegno futuro fisso**, con conteggi attesi realizzati una volta, invece di conteggi casuali per replica: il
   precalcolo richiede un disegno fisso. Fase e selezione sono coperte dagli stress.
2. **Prior piatto sulla composizione** identificata dalla storia. Il prior proprio vale solo per gli scarti del ciclo 26.
3. **Calibrazione e verifica generate nel nodo centrale.** La scelta del nodo è rifatta in ogni replica; i nodi d'angolo
   entrano come stress.
4. **Data della verifica a fine «ultima CR dell'anno + 4»**, verso maggio, invece di inizio anno: così ogni anno entra
   completo.
5. **O2, C2 e O3 restano fuori da questo studio.** Si aggiungono al completamento del protocollo osservativo. Qui τ si
   riporta solo come quantili.

## 7. Costo misurato

- Un nodo: 2,3 s di precalcolo e 131 MB.
- Una traiettoria completa: 16 ms su un core.
- Prova breve, 20 repliche per cella con tutti gli stress: 4 min 14 s, picco 2,3 GB.
- Corsa intera: circa 110 000 traiettorie, meno di 15 minuti con 14 processi.
- Semi: disegno 38 000 000 (fase t_error 38 000 001); repliche 38 100 000 + 1 000 000·fase + 20 000·verità + r, cioè
  38 100 000–46 299 999. Da registrare al congelamento.

## REV. 3 (21/12) — MODIFICO di Codex sulla rev. 2 (`reviews/REVISIONE_MUTUA_EQ8_20261220/RISPOSTA_ORIZZONTE_CODICE_R2.txt`)

1. **Integrità prima di tutto.** `summarize()` controlla l'integrità prima di calcolare soglie e tassi. Il controllo copre
   anche le 200 repliche di ciascuno dei nove centri. Con una replica mancante o duplicata il riepilogo dichiara solo i
   problemi, senza tassi.
2. **«Calibrato» solo nella corsa completa**, cioè senza `--limit`. La regola del monitoraggio descrittivo si legge solo a
   calibrazione O1 superata; altrimenti vale null.
3. **Valori non finiti.**
   - La convergenza della griglia fallisce con qualunque valore non finito.
   - La corsa si ferma se centri o involucro non sono finiti, o se una scala non è strettamente positiva (`check_grid`).
4. **Prove: 24 su 24.** Le nuove: cella di verifica assente, centri mancanti, corsa ridotta mai «calibrata», griglia non
   finita, griglia del rumore non valida.

## REV. 4 (21/12) — riserva dei semi (dopo l'ACCETTO di Codex sulla rev. 3)

La riserva della rev. 1 (38 000 000–46 299 999) si sovrapponeva a 40 000 000–43 600 000, già usata da
`scripts/hmi_followups.py` e `scripts/t3_mwo_analysis.py`. Nuovo schema delle repliche:
seme = 38 100 000 + 100 000·fase + 10 000·verità + r, con r < 4096.

Semi fissi:
- disegno: 38 000 000;
- errore su T: 38 000 001;
- convergenza della griglia: 38 099 000–38 099 007.

Riserva registrata: **38 000 000–38 999 999**, libera nei registri e negli script. Prova 13: tutti i semi sono distinti e
dentro la riserva. Nessun'altra regola cambia.
