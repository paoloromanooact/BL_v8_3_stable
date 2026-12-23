# S5 — parere di Codex sulla proposta di lisciatura lunga (23/12/2026)

**VERDETTO: MODIFICO sulla proposta metodologica. ACCETTO l'opportunità del nuovo controllo post hoc.** Il protocollo e il codice restano da concordare con Claude prima di un eventuale congelamento. R13 e R15 sulle figure restano ACCETTO.

## Figure e metodo SINDy

- Fig. 8. Il profilo primario R1 è nullo (a=0), C2 ha minimo a τ=0 e massimo ΔSSE/SSE_min=0,1922%. Tutte le sensibilità sono sotto 0,2%, ma le soglie C1 sono calibrate per il primario soltanto. Non attribuire a «puro caso» ogni differenza né sostenere che τ, se esistesse, dovrebbe emergere con qualsiasi finestra. Si verifica la capacità dello specifico disegno di stimarlo.
- Fig. 2. Dai CSV, il tasso orientato della SG7 è compreso fra −8,11 e +9,82 al Nord e fra −10,40 e +10,16 al Sud (√SSN/anno). Dopo la media mobile di 13 mesi applicata alla serie già SG7, i limiti sono −4,14/+4,42 e −4,12/+4,78. È una diagnostica descrittiva: il contrasto di scala non separa da solo rumore di misura e variabilità solare. L'ordinata è `sign(T_SG7)*Tdot_SG7_per_year`, in pratica il tasso di variazione dell'ampiezza. S1 esclude le finestre al minimo; S2 ha usato il segno dopo la lisciatura, includendole.
- Su T=A sin(ωt), D₂=1+q(T²+τ²Ṫ²)=C+q(1−τ²ω²)T², C=1+qτ²ω²A². L'equivalenza con q'≥0 è valida per τω≤1 (τ≤3,50 anni per il periodo magnetico 22 anni); a τω=1 il denominatore è costante; sopra occorrerebbe un q' negativo per quella trasformazione. La leva sta anche nelle deviazioni intra-ciclo dall'ellisse e nelle differenze di ampiezza e periodo fra cicli. La lisciatura può migliorare la stima del tasso, ma può cancellare informazione reale. τ nell'espressione istantanea non impone una finestra di durata τ.
- Nel repo MWO, `docs/SINDY_PROTOCOL_S0.md` specifica SG49 mesi e ordine 3 scelto per la replica del procedimento pubblicato, poiché l'ordine non è indicato nel paper. `docs/SINDY_PROTOCOL_S1.md` usa P-A = SG55 CR ordine 3 (27 CR di bordo) e P-N = Gaussian σ=11 mesi più np.gradient. Il notebook degli autori segue P-N, con una costruzione iniziale distinta della serie. Distinguere le due procedure, secondo `docs/SINDY_PROTOCOL_S0B.md`.

## Audit di copertura, senza usare la risposta osservata

HMI: letto `results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv` (source_mask, status ok, dato finito), finestre centrate complete senza riempire gap; conteggio delle chiavi presenti nelle 255 celle C2 (`CELLS_DETAIL_C2_sqrt_masked.csv`, solo metadati). I segmenti di rotazioni valide sono 107+112 al Nord, 61+45+81+24 al Sud.

| Finestra CR | Centri validi N/S | Celle C2 N/S prima di ritardi e guardia |
|---:|---:|---:|
| 7 | 207 / 187 | 155 / 100 |
| 15 | 191 / 155 | 155 / 100 |
| 27 | 167 / 109 | 141 / 73 |
| 55 | 111 / 34 | 100 / 27 |

SILSO: `eq8_s2_ssn_forms.setup()` (soli metadati e predittori), finestre complete sui mensili definitivi, senza esclusione dei minimi per questo controllo di disponibilità. Le stesse celle mensili S2 (140 N, 92 S). Verificata anche la disponibilità dei ritardi 0–6 mesi; stessi conteggi.

| Finestra mesi | Celle N/S con supporto |
|---:|---:|
| 7 | 140 / 92 |
| 13 | 137 / 89 |
| 25 | 131 / 86 |
| 49 | 119 / 86 |

Ultimo centro valido SG49: giugno 2024. Queste sono disponibilità anteriori al controllo completo dei blocchi, della composizione, dei modelli alternativi e della potenza; non promettono 205 celle effettivamente utilizzabili. Con SG55 HMI il Sud perde il 73% delle celle C2 già alla sola selezione delle finestre. I buchi interni aggravano il taglio dei bordi.

## Proposta per la revisione S5

1. Primario di questo nuovo passo: T=±√SSN mensile, SG49 ordine 3 sul T firmato, con la stessa risposta HMI mensile di S2, N e S separati. La nota ha SSN come definizione letterale e la copertura con il filtro lungo è molto più favorevole. HMI magnetico resta primario del programma precedente, e può essere il controllo magnetico di S5 (SG55 CR ordine 3), subordinato all'audit di supporto. Per il proxy magnetico mantenere anche la definizione di ampiezza usata nei fit B/C1; il salto artificiale del segno al minimo può essere importante. Aree solo ove esista la risposta effettivamente comparabile, senza attribuire la copertura area 1874–2016 alla risposta di efficienza HMI.
2. Sulla SSN: confrontare SG7 primario S2, SG13, SG25 e SG49; indicare ordine 2/3 separatamente (almeno SG49 ordine 2 come controllo per distinguere l'effetto dell'ordine da quello della finestra). La versione primaria SG49 firma prima del filtro attraverso il minimo; variante segno dopo lisciatura. Quantificare scarti, salti e supporto vicino ai minimi, senza eliminare o interpolare dati per ottenere un risultato favorevole. Usare il campione comune per l'attribuzione dell'effetto della finestra, accanto ai conteggi dei campioni propri.
3. Audit preliminare su soli predittori: numero di celle e blocchi equivalenti, rango, distribuzione di T e Ṫ, dipendenza di Ṫ² da T² entro ciclo/ampiezza e dopo la composizione. Verificare anche la guardia coerente con le finestre condivise (24 mesi/27 CR per la massima), famiglie, supporto dei livelli di ciclo e autocorrelazioni delle risposte. Se il disegno lungo è privo di supporto, registrarlo. Non limitarsi a confrontare l'ampiezza del tasso.
4. Potenza prima del fit. Usare il generatore verificato S2 con le modifiche necessarie, ricontrollando residui e nulli ritardo/memoria su ciascun disegno. Simulare una verità latente comune, errore nel predittore e risposte rumorose, quindi applicare i filtri alla stessa serie simulata: così la prova distingue l'effetto della riduzione del rumore dalla perdita di informazione. Non ridefinire retrospettivamente l'effetto target per ogni finestra. Riportare anche potenza condizionale al tasso filtrato, con il riferimento di effetto dichiarato (O1/O2/O3). Se si seleziona la finestra migliore, calibrare anche quella selezione; più semplice un solo primario e sensibilità prestabilite (senza sfogliare i fit osservati).
5. Aggregare trimestralmente/annualmente può ridurre la dispersione, ma diminuisce supporto e risoluzione. Se si aggiunge questa variante va verificata con simulazione, non presunta migliore. Stimare tempi con prova breve, registrare i semi e congelare solo dopo la revisione reciproca e il via dell'utente.

S5 sarebbe una verifica aggiuntiva sensata del motivo della mancata identificazione, non una promessa di stima di τ. Nessun fit osservativo né nuova regola congelata in questo parere. Riferimenti locali: R13/R15, figure EQ8_NOTA, protocolli S0/S0b/S1 del repo MWO, S2 e H4 del repo BL, § 28 e § 32 del programma.
