# Legge di Joy nei cicli 24 e 25 con HMI

Nota di preparazione del 4 dicembre 2026 per revisione. Nessun tilt letto, nessun fit né simulazione avviati. La stima Q1 già nota è +3,27° per unità di sin(latitudine), intervallo nominale al 95% da −6,40° a +12,94°.

## Campione

Il censimento con census.py riproduce le numerosità Q1 a partire dai metadati del disegno BQ. La fase usa i minimi e la convenzione di 11 anni di P2.

| Finestra | 24 N | 24 S | 25 N | 25 S | HARP | Famiglie |
|---|---:|---:|---:|---:|---:|---:|
| Tutta BQ | 677 | 581 | 609 | 618 | 2485 | 2149 |
| T2/Q1, stesso limite superiore di fase | 503 | 508 | 609 | 618 | 2238 | 1934 |
| Simmetrica, fase da 0,12892788 a 0,61999876 | 503 | 508 | 590 | 586 | 2187 | 1883 |

Nella finestra simmetrica ogni cella ciclo–emisfero contiene 73 CR con almeno un record. Le CR del Nord e del Sud possono sovrapporsi e le rotazioni successive sono correlate.

## Misura e validazione proposte

- Finestra simmetrica come principale per confrontare fasi equivalenti; finestra T2 come sensibilità e raccordo con Q1. Usare lo stesso modello in entrambe, per isolare la scelta della finestra.
- Modello BQ con rumore t₄ e pendenze distinte per ciclo ed emisfero. Contrasto primario con uguale peso per i due emisferi: [(k₂₅,N − k₂₄,N) + (k₂₅,S − k₂₄,S)]/2. Calcolare il contrasto sulle quantità congiunte per conservare le covarianze. Riportare anche gli effetti per emisfero e il contrasto in gradi di tilt a 16°. La pendenza BQ e la pendenza Q1 pesata col flusso sono misure diverse; documentare la differenza di definizione.
- Preferire un confronto appaiato delle specificazioni a pendenza comune e distinta fra cicli, nello stesso modello di rumore e sugli stessi record. Se si usa L1/BIC, documentare i problemi di penalizzazione con dati correlati e calibrare prima il criterio.
- La validazione Q1 originale ha fallito con persistenza AR(1) pari a 0,9: 4,57% di falsi verdetti contro 3,0% ammesso, e sottocopertura negli scenari con effetto. Usare quello scenario come primo test sintetico del nuovo metodo sul disegno simmetrico e includere un nullo con dispersione dipendente dal flusso. Fissare prima repliche, soglie, diagnostica e regola in caso di esito inconclusivo. Gli effetti già usati in Q1 erano −2,4° e −4,8° per unità di sin(latitudine).
- I draw archiviati dei quattro fit L2 standard/HN20 contengono psi, catena e iterazione. Le pendenze di cella erano marginalizzate. Gli archivi esaminati non contengono i draw congiunti delle pendenze, perciò non si può ottenere il nuovo contrasto per semplice sottrazione né applicare a posteriori la finestra simmetrica ai fit esistenti.
- Confrontare con Will et al. usando i due cicli HMI e finestre relative dichiarate. Il confronto fra 24 e 25 risponde a una differenza fra due cicli osservati con lo stesso strumento. La relazione con la forza del ciclo stimata da Jiao et al. su più cicli serve come riferimento esterno.
