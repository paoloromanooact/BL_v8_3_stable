# BQ-HMI — primo risultato osservativo (30 novembre 2026)

Nota breve per Paolo Romano e Alessandro Bonanno. Protocollo congelato prima della lettura dei tilt HMI (ricevuta
`docs/PROTOCOL_BQ_HMI_FREEZE.json`, commit 187d5d6). Domanda: sul campione HMI di T3 (2485 regioni, cicli 24–25), il
tilt dipende dall'attività (modello MQ, termine β·a·sin λ) oppure no (modello M0)?

## 1. Risultato

**Confronto gaussiano L1 (massima verosimiglianza, effetti casuali integrati):** M0 è favorito con tutte e tre le
penalità considerate.

| Penalità ln n | Δ BIC = BIC_MQ − BIC_M0 |
|---|---|
| CR (n = 221) | +4,05 |
| celle CR × emisfero (n = 394) | +4,63 |
| record (n = 2485) | +6,47 |

- Il termine di quenching migliora la log-verosimiglianza di 0,67 (2Δℓ = 1,35). La stima è β̂ = −2,78 ± 2,32.
- Ottimi confermati da 20 partenze; valori ricalcolati in modo indipendente con la covarianza densa.
- La penalità non ha una giustificazione formale per questo modello e la correlazione fra emisferi è quasi unitaria:
  il risultato è una **sensibilità euristica della penalizzazione**, non un BIC formale.

**Fit bayesiano L2 (residui t₄) sull'intero campione, MQ:** β = −2,44, intervallo credibile al 95 % [−5,88; +1,06],
P(β < 0) = 0,92. Diagnostica del campionamento superata (6/6) per MQ e M0.

**Lettura:** la stima di β va nella direzione attesa per il quenching, ma è compatibile con zero. Sui dati HMI il
quenching resta **inconclusivo**.

## 2. Limite del modello

- **Controllo predittivo a posteriori (P2):** due avvisi, uguali per MQ e M0, quindi stato «modello non adeguato».
  - **Persistenza:** i residui medi restano correlati fra CR consecutivi (circa 0,18 nei dati, circa 0 nelle repliche;
    p = 0,003).
  - **Code:** ci sono più valori estremi del previsto (2,2 % oltre tre scale contro l'1,3 % atteso; p ≈ 0,002).
- Le discrepanze restano anche senza il termine di quenching: aggiungerlo non le risolve.
- Per la regola congelata il confronto gaussiano L1 va letto con cautela: «P2 segnala una discrepanza nelle code sotto
  L2. Interpretare con cautela il confronto gaussiano L1».
- La stima di β è condizionata al modello senza variazione temporale della legge di Joy.

## 3. Sensibilità dell'analisi

- Con due soli cicli il confronto fra cicli è limitato. È un possibile limite, non la causa dimostrata dell'esito.
- Non sappiamo ancora con quale frequenza il disegno HMI rileverebbe un effetto di una data ampiezza.
  - **Studio di potenza L1:** β = 0; −1; −2,5; −5, con 20 repliche ciascuno, in coda nella notte del 30 novembre
    (specifica `docs/BQ_POWER_L1_SPEC_20261130.md`).
  - **Pacchetto sintetico P1:** darà un primo riferimento anche per il fit bayesiano.
- Prova di riferimento già fatta: con β = −5 sintetico sullo stesso disegno il confronto L1 rileva chiaramente MQ
  (2Δℓ = 17, β̂ = −4,7 ± 1,2).

## Prossimi passi

1. Studio di potenza e P1 nelle finestre 18:00–09:00; la curva si aggiunge a questa nota quando è pronta.
2. BQ-D sui soli dati HMI: dipendenza del tilt da variabili che distinguono regioni o emisferi nello stesso campione
   (flusso della regione, attività emisferica), con poche forme fissate prima dei fit.
3. Estensione multi-strumento (BQ-M): decisione separata, che richiede un protocollo di comparabilità dei cataloghi.

Prodotti: `reviews/BQ_HMI_OBSERVED_20261130/` (L1_BIC con i controlli densi, L2_MQ, L2_M0).

## Aggiunta (30 novembre, ~17:10): analisi descrittive non predefinite sugli stessi fit

Calcolate dopo il primo risultato, sui fit L1 congelati (`reviews/BQ_HMI_OBSERVED_20261130/joy_slopes_and_residuals.py`,
`JOY_SLOPES_AND_RESIDUALS.json`). Sono descrittive e non predefinite nel protocollo.

**Pendenze di Joy per ciclo ed emisfero** (M0, gradi per unità di sin λ; errori GLS condizionati ai parametri di
covarianza stimati, quindi un po' ottimistici):

| | Nord | Sud | Sud − Nord |
|---|---|---|---|
| Ciclo 24 | 23,0 ± 4,4 | 16,6 ± 4,0 | −6,5 ± 5,0 |
| Ciclo 25 | 27,9 ± 3,8 | 23,1 ± 3,7 | −4,8 ± 4,3 |
| 25 − 24 | +4,9 ± 5,8 | +6,5 ± 5,4 | |

Ciclo 25 più ripido e sud più piatto in entrambi i confronti, ma tutte le differenze sono entro circa 1,3 errori
standard: con i soli dati HMI nessuna è distinguibile da zero.

**Diagnosi dei residui** (M0, residui standardizzati con le parti condivise mediate su 200 estrazioni):
- persistenza debole e breve: correlazione fra CR consecutivi +0,16 nel nord, +0,03 nel sud (circa 185 coppie);
  oltre un CR il segno oscilla; nessuna correlazione nord–sud nella stessa rotazione;
- code concentrate nelle regioni con più flusso: frazione oltre tre scale 0 % nel terzile di flusso basso, 1,8 % nel
  medio, 2,3 % nell'alto; nessuna dipendenza dalla latitudine; 1,8 % nelle famiglie replicate contro 1,2 % nelle
  singole.

**Indicazione per il modello:** la legge della dispersione σ(Φ) sembra calare troppo con il flusso (sovrastima per le
regioni piccole, sottostima con tilt anomali per le grandi). È un candidato per BQ-D, da fissare prima dei nuovi fit,
dichiarando che nasce da questa esplorazione.

## Aggiunta (1° dicembre): sensibilità del disegno HMI per il confronto L1

Studio di potenza specificato prima della corsa (`docs/BQ_POWER_L1_SPEC_20261130.md`), eseguito nella notte del 30
novembre (`reviews/BQ_POWER_L1_20261130/`). Generatore del pilota (residui gaussiani) sul disegno HMI, 20 repliche per
ampiezza. Rilevazione = tutte e tre le Δ BIC < 0 e β̂ < 0.

| β vero | Rilevazioni | Frequenza | Intervallo di Clopper–Pearson al 95 % | Media di β̂ (DS) |
|---|---|---|---|---|
| 0 | 1/20 | 0,05 | [0,001; 0,25] | −0,16 (1,81) |
| −1 | 2/20 | 0,10 | [0,01; 0,32] | −1,71 (1,88) |
| −2,5 | 3/20 | 0,15 | [0,03; 0,38] | −2,63 (1,39) |
| −5 | 13/20 | 0,65 | [0,41; 0,85] | −5,02 (1,83) |

- A β = −2,5 tre ottimi non sono confermati; altrove tutti confermati.
- Le stime di β̂ sono centrate sul valore vero, con DS circa 1,4–1,9.
- **Lettura:** con questo generatore, questa regola e 20 repliche (prima stima), il confronto L1 sul solo disegno HMI
  rileva un quenching di ampiezza simile alla stima osservata (circa −2,5) in una minoranza dei casi, e uno di
  ampiezza −5 in circa due casi su tre.
- Il «non rilevato» di HMI è quindi poco informativo sugli effetti moderati. La curva misura la capacità di
  rilevazione sotto questo generatore e non autorizza a dire quanto sia debole un eventuale effetto reale.

## Aggiunta (2 dicembre): BQ-D fase 1 sui dati HMI — risultato preliminare

Protocollo BQ-D congelato prima della lettura (ricevuta `docs/PROTOCOL_BQ_D_HMI_FREEZE.json`, 99b3eb8). Risultato
**preliminare** fino alla verifica sintetica registrata del §5 (tasso di rilevazioni false sotto i nulli). La fase 2
resta chiusa fino al riconteggio del §5 secondo la regola congelata. La verifica sintetica ha la priorità nella prima
notte BQ libera dopo SFT (finestra 18:00–09:00).

| Confronto (Δ BIC = BIC_a − BIC_b) | N_CR | N_regioni | N_record |
|---|---|---|---|
| **D3 contro D1 (principale): il flusso a parità di attività** | −2,65 | −2,07 | −0,23 |
| D2 contro D0 (descrittivo) | −0,79 | −0,22 | +1,63 |
| D3 contro D2 (descrittivo) | +2,20 | +2,78 | +4,62 |

- **Lettura (formulazione concordata con Codex):** D3 supera il criterio osservativo predefinito con tutte e tre le
  penalità considerate. Con la penalità per numero di record, il margine è di soli 0,23 punti. A parità di attività
  emisferica, la pendenza della legge di Joy stimata aumenta di 9,48 ± 3,34 gradi per decade di flusso, nella
  direzione opposta al quenching locale. L'esito resta preliminare in attesa della verifica sintetica.
- **Avviso di fragilità:** il margine alla penalità per numero di record (−0,23) è quasi nullo.
- **Coefficiente dell'attività:** −4,47 ± 2,41 in D3 e −2,78 ± 2,32 in D1. È la differenza fra due stime condizionate
  a modelli diversi (attività e flusso hanno correlazione 0,26 nel campione), non una variazione di una stessa quantità.
- **Pavimento di dispersione (D6):** σ̂_a → 0, al bordo, senza guadagno. Il modello gaussiano L1 non lo sostiene; le
  code segnalate in L2 restano da trattare con la likelihood robusta.
- **Ottimi:** tutti confermati (da 5 a 14 partenze).
- Errori GLS condizionati ai parametri di covarianza stimati; «sensibilità euristica della penalizzazione».

## Aggiunta (2 dicembre, pomeriggio): appendice A, verifiche A1, A2a, A2b

Congelamento locale SHA-256 alle 11:19:58, fit alle 11:21–11:49, eseguiti da Codex dopo il via dell'utente; depositati
in `reviews/BQ_D_APPENDIX_A_LOCAL_FREEZE_20261202/` (220bda5). Verifiche **non cieche**, progettate dopo aver visto
la fase 1. Restano preliminari fino al §5.

| Verifica | Record | β_ℓ (gradi per decade di flusso) | Esito secondo la regola dell'appendice |
|---|---:|---|---|
| Riferimento: fase 1, L1 gaussiana | 2485 | +9,48 ± 3,34 | D3 favorito con tutte e tre le penalità (margine 0,23) |
| A1, L2 Student t₄ | 2485 | +5,56, IC 95 % [+0,64; +10,49], P(β_ℓ > 0) = 0,987 | «regge alle code»; P2 segnala persistenza (p 0,0025) e code (p 0,006): **modello non adeguato** |
| A2a, USFLUX al posto del flusso P1 | 2485 | +9,19 ± 2,85 | «stesso esito» (ΔBIC −4,80 / −4,22 / −2,38) |
| A2b, senza HARP con più numeri NOAA | 1944 | +6,95 ± 4,55 | «esito diverso»: D1 favorito con tutte e tre le penalità (ΔBIC +3,07 / +3,65 / +5,25) |

- **Lettura prudente:** la stima puntuale di β_ℓ è positiva in tutte le varianti (da +5,6 a +9,5). La rilevazione per
  selezione di modello non regge però all'esclusione delle 541 righe di HARP con più numeri NOAA: in quel sottocampione
  il confronto favorisce D1 e β_ℓ ha un'incertezza maggiore (circa 1,5 errori standard dallo zero). Con residui t₄ la stima
  scende a circa +5,6 e l'intervallo esclude lo zero di poco, sotto un modello che il controllo P2 giudica non adeguato.
- **Cosa non si può dire:** che l'associazione sia indipendente dalla costruzione delle patch SHARP. Le HARP con più
  numeri NOAA sono tipicamente grandi e possono unire regioni distinte nei baricentri pesati per il flusso; la
  differenza fra A2b e il riferimento non distingue fra un effetto fisico concentrato nelle regioni grandi e un effetto
  della definizione delle patch.
- **Prossimi passi:** §5 (falsi positivi, notte 3→4 dicembre, timer di Codex); A3 (predizione fuori campione, codice
  pronto, da congelare con il via dell'utente); confronto descrittivo A4 con Will 2024 e Sreedevi 2024
  (`docs/BQ_D_A4_LITERATURE_COMPARISON_NOTE.md`).

### Lettura di A2b dai soli metadati (2 dicembre, descrittiva, non predefinita)

Nessun tilt letto. Le 541 righe di HARP con più numeri NOAA sono concentrate ad alto flusso: 2 %, 7 %, 20 % e 58 %
delle righe nei quartili di ℓ dal più basso al più alto (mediana di ℓ +0,56 decadi contro −0,14 per le altre).
Escluderle riduce la deviazione standard di ℓ da 0,49 a 0,42 decadi e il campione da 2485 a 1944 righe. L'aumento
atteso dell'errore standard di β_ℓ è quindi di circa 1,18 × √(2485/1944) ≈ 1,33 (da 3,34 a circa 4,45), contro 4,55
osservato. L'aumento dell'incertezza in A2b è **compatibile con la perdita di leva sul flusso**. Il calo della stima
puntuale (da +9,48 a +6,95) sta dentro questa incertezza. Il contributo della definizione delle patch SHARP resta da
chiarire: A2b non lo separa da un effetto concentrato nelle regioni grandi.

## Aggiunta (2 dicembre, ~16:00): §5 di BQ-D, conteggio parziale già decisivo per G_floor

Repliche registrate salvate finora (finestra di pranzo di Codex; ricontate da Claude con la ricomputazione congelata
`bq_d_synth.recomputed`, tutte accettate): G_none 18, G_a 18, G_floor 17, G_l 18, G_l_small 17. Le 12 mancanti
riprendono nella notte 3→4 dicembre.

| Generatore | Flusso rilevato | Non conclusivi | Eventi (soglia ≤ 3 su 20 per i nulli) |
|---|---:|---:|---:|
| G_none | 0 | 1 | 1 |
| G_a | 0 | 1 | 1 |
| **G_floor** (pavimento di dispersione σ_a = 10°, nessun effetto del flusso sul tilt medio) | **1** (β̂_ℓ = +7,50) | **3** (β̂_ℓ +1,95, +0,83, +1,82) | **4: soglia superata** |
| G_l (β_ℓ = −5, potenza) | 9 | 1 | — |
| G_l_small (β_ℓ = −2,5, potenza) | 1 | 0 | — |

- Dettaglio dai fit salvati (Codex, ricontato): la replica 11 è una rilevazione falsa con ottimi confermati (D3 favorito
  con tutte e tre le penalità, β̂_ℓ = +7,5); nei tre non conclusivi i punteggi provvisori favoriscono D1, ma almeno un
  ottimo non è confermato, e il protocollo li conta prudenzialmente contro la soglia.
- Gli eventi non possono diminuire con le repliche mancanti: per G_floor la soglia del §5 è **già superata**. Per la
  regola congelata il confronto osservato D3 contro D1 **non si legge come rilevazione** e la fase 2 non si apre. Il
  riepilogo registrato e `phase2_decision` lo formalizzeranno dopo la notte 3→4.
- **Lettura prudente:** una dispersione del tilt che dipende dal flusso, senza effetto vero sul tilt medio, può
  produrre in L1 gaussiana una dipendenza positiva dal flusso; la rilevazione falsa ha β̂_ℓ = +7,5, dello stesso segno
  e ordine di grandezza della stima osservata (+9,48). La stima osservata di BQ-D resta un'associazione descrittiva,
  non una rilevazione.
- Nel fit osservato D6 aveva σ̂_a al bordo (0) senza guadagno: il dato non mostra un pavimento in L1, ma la verifica
  sintetica dice che il confronto L1 non è affidabile se un pavimento c'è.
- A1 (L2 con scala dipendente dal flusso) e A3 (predizione fuori campione in L2) restano informativi e separati da
  questa regola.

## Aggiunta (2 dicembre, ~15:10): A4, confronto di definizioni (descrittivo)

Ricevuta 0c677ea1 (16987ea), corsa 15:00, rapporto completo in `reviews/BQ_D_A4_OBSERVED_20261202/REPORT.md` (3614626).
- Definizioni di Will, ciclo 24: contrasto di tilt a 16° fra regioni grandi e piccole +1,34 ± 1,53, non distinguibile
  da zero; il contrasto implicito nel coefficiente BQ-D sugli stessi gruppi è +1,76 ± 0,62, compatibile e più preciso
  sotto il modello BQ-D (record e metodi diversi: la differenza di conclusione non si attribuisce al raggruppamento).
- Definizioni di Sreedevi: pendenza del rapporto delle medie +0,76 ± 0,97 °/10²² Mx (loro: 3,19 ± 0,75).
- Sul record al massimo di USFLUX il fit è inconclusivo: stima puntuale negativa (−3,0 ± 4,4) con ottimo non
  confermato; il cambio di segno è provvisorio.
- Insieme al §5 (G_floor) e ad A2b: l'associazione positiva fra flusso e pendenza di Joy **non è robusta**. C3 (ciclo 24)
  e S5 (cicli 24–25) restano confronti separati; l'emendamento che li allinea è in coda.

## Aggiunta (2 dicembre, 15:30): R1, errori robusti calibrati — dipendenza dal flusso rilevata

Rapporto `reviews/BQ_D_R1_OBSERVED_20261202/REPORT.md`. OLS con errori CR1 raggruppati per emisfero × 10 rotazioni,
test calibrato prima della ricevuta (G_floor 10/200, G_none 15/200). **β̂_ℓ = +8,32 ± 3,28 gradi per decade di flusso,
p = 0,015: dipendenza dal flusso rilevata con errori robusti, positiva** (direzione opposta al quenching locale).
Stabile fra le varianti di raggruppamento (p da 0,012 a 0,025); senza HARP multi-NOAA +7,38 ± 4,37 (p = 0,098).
Il coefficiente dell'attività nello stesso modello è −5,72 ± 2,59, descrittivo e non calibrato.
Restano aperti A3 (predizione), R2 (fase di emersione) e il record al massimo di USFLUX (A4).

## Aggiunta (2 dicembre, 16:30): R2, il flusso a parità di classe rispetto al massimo di flusso osservato

Rapporto `reviews/BQ_D_R2_OBSERVED_20261202/REPORT.md`. Wild cluster bootstrap calibrato (6/13/8 su 200 nei nulli).
**β̂_ℓ = +7,90 ± 3,44 (p = 0,025): l'associazione positiva resta rilevabile dopo l'aggiustamento per le classi rispetto al massimo di flusso osservato** (da +8,32 a +7,90; ruolo della fase fisica aperto); il modello di R1 con lo stesso bootstrap dà
p = 0,012. I coefficienti di fase sono poco precisi. **A 16°, un flusso dieci volte maggiore è associato a un tilt medio maggiore
di 2,18 ± 0,95°.**

## Aggiunta (2 dicembre, 17:10): BQ-HMI con pendenza di Joy variabile nel tempo (v HN20)

Rapporto `reviews/BQ_HMI_HN20_20261202/REPORT.md`. Diagnostica 9/9. Contrasto dell'attività a 16° fra il 25º e il 75º
percentile: **−0,65° [−1,63; +0,34]** con v, contro −0,64° [−1,55; +0,28] senza: stima invariata, intervallo più largo
dell'8 %. Il quenching resta non rilevato e la stima non dipende dalla variazione temporale della legge di Joy. Il
controllo predittivo segnala ancora persistenza e code: la variazione temporale non le spiega.

**Formulazione concordata (Codex, 2 dicembre):** «il quenching non è rilevato in nessuna delle due specificazioni e la
stima è stabile alla variante HN20». −1,63° è l'estremo inferiore dell'intervallo credibile del contrasto, non un limite
superiore all'effetto. La capacità di separare in generale attività e variazione temporale di Joy resta una domanda di
identificabilità; P2 continua a segnalare persistenza e code. Nessun emendamento BIC con HN20.

## Aggiunta (2 dicembre, sera): R3 e R5

- **R5** (`reviews/BQ_D_R5_OBSERVED_20261202/REPORT.md`): la dipendenza non è prodotta dalle regioni a basso flusso
  (Φ ≥ 3×10²¹: +11,6 ± 4,9, p = 0,024; ≥ 5×10²¹: +9,8 ± 4,0, p = 0,027) né da un offset di fase additivo (+7,7 ± 3,4,
  p = 0,034). Senza le HARP misurate dopo il massimo di flusso: +2,3 ± 4,4 (915 HARP, potenza bassa).
- **R3** (`reviews/BQ_D_R3_OBSERVED_20261202/REPORT.md`): sui record al massimo di flusso osservato la dipendenza è vicina a
  zero (−0,7 ± 4,3; L1 con 100 partenze −3,0 ± 4,4, ottimo confermato). Il confronto appaiato vicino al meridiano non ha
  potenza sufficiente.
- **Quadro:** la dipendenza positiva dal flusso è robusta a soglie di flusso e offset di fase, ma **dipende dal momento
  della misura** (meridiano centrale contro massimo di flusso). Va presentata con questa condizione.
