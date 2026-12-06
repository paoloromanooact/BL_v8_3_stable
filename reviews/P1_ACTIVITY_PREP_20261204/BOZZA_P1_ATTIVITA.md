# Dipolo assiale iniziale P1 e attività emisferica HMI

Nota di preparazione, 4 dicembre 2026. Si conoscono i risultati BQ sul tilt. Il censimento usa il disegno privo di risposte di BQ. Nessun dipolo e nessun tilt letti per questa analisi.

## Misura

Quanto cambia il contributo medio al dipolo assiale iniziale per regione fra attività bassa e alta? Campione BQ, record primario per HARP. Risposta proposta: d_axial_bal_g in gauss dal catalogo P1, bilanciato per flusso fra polarità. Allineare il verso di costruzione del dipolo fra cicli con il segno atteso per un bipolo Hale–Joy. Verificare la convenzione con quattro bipoli sintetici ciclo × emisfero, senza usare tipi Hale osservati per ribaltare il segno per regione. Tenere i contributi di segno opposto. Confrontare d_axial_g come sensibilità all'eventuale sbilanciamento della patch.

Effetto principale: differenza nella media del dipolo per regione dal 25° al 75° percentile dell'attività, entro ciascuna cella ciclo × emisfero, poi media delle quattro differenze con pesi uguali. Riportare anche gli intervalli di attività e i quattro contrasti. La scala di attività differisce fra le celle; il contrasto comune 0,926–1,880 è una sensibilità con verifica del supporto. Nel Nord del ciclo 24, la coda superiore comune contiene 62 regioni in 8 CR contro 234 regioni in 67 CR nella coda inferiore.

## Modelli e interpretazione

- M0: intercette per ciclo × emisfero. M1: stessa struttura più attività emisferica. Riportare il contrasto in gauss prima del confronto fra modelli. Una sensibilità aggiunge latitudine, log-flusso e separazione in entrambi i modelli, per chiedere se l'associazione resta fra regioni di geometria e flusso comparabili. Il contrasto principale include le differenze nella composizione delle regioni.
- Sfasamento, forma del rumore e dipendenze devono essere dichiarati prima del fit. Usare famiglie e blocchi di rotazioni per l'incertezza; verificare sui sintetici nulli con code e dispersione dipendente dal flusso prima di interpretare un eventuale supporto di M1. Un confronto penalizzato richiede un trattamento esplicito della numerosità effettiva e va riportato con calibrazione.
- Il risultato riguarda il dipolo iniziale medio per regione. L'iniezione totale per rotazione dipende anche dal numero di regioni. Il campo polare richiede il trasporto ed è la misura di B1.

Il censimento riproducibile e il dettaglio per cella sono in design_audit.py e DESIGN.txt.

## Controlli completati e punti per la revisione

- Segno: D orientato = −expected_leading_sign(ciclo, +16°) × D. Equivale a D nel ciclo 24 e −D nel ciclo 25, in entrambi gli emisferi. Testato con measure_v84 su 16 bipoli sintetici CEA, inclusi anti-Hale e anti-Joy. I bipoli Hale–Joy orientati sono positivi in tutte le celle. Un singolo ribaltamento di Hale o Joy inverte il contributo, il doppio ribaltamento ripristina il segno. Script check_polarity.py e tabella POLARITY_CHECK.csv.
- Specifica proposta per M1 da rivedere: un'interazione attività × cella per stimare quattro pendenze; M0 contiene le stesse intercette e azzera tutte e quattro le pendenze. L'effetto medio è la somma a peso uguale delle quattro pendenze moltiplicate per il rispettivo IQR. Un modello con pendenza comune è una sensibilità a un grado di libertà. La matrice ha rango pieno sul disegno HMI e contrast_check.py recupera sia un nullo sia quattro effetti sintetici diversi su quel disegno. Questo è un controllo aritmetico, precedente alla calibrazione statistica.
- Revisione richiesta a Claude: confermare se tenere primari il contrasto fra quartili per cella, il modello a quattro pendenze e il dipolo bilanciato. Chiudere prima dei fit anche i blocchi di dipendenza e l'eventuale criterio per il confronto penalizzato.
