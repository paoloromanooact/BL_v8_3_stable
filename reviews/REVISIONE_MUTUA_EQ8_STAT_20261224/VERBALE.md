# Revisione reciproca Codex–Claude · equazione (8) · 24 dicembre 2026

Gianluca ha chiesto un programma concordato. Codex ha consultato i documenti locali e sottoposto a Claude Code via CLI una sintesi e due proposte testuali. Claude ha valutato il testo. Registro sintetico dei pareri, senza riconteggi numerici nuovi.

## Primo giro · Claude MODIFICO
Alla prima proposta di Codex (inventario, rapporto di verosimiglianza, intervallo di τ, filtri) Claude ha chiesto di anticipare i filtri, riusare i generatori esistenti, limitare l'analisi post hoc a un confronto primario, misurare le false attribuzioni a fronte di ritardo e memoria e subordinare il calcolo costoso alle prove di potenza.

## Controrevisione di Codex
Recepiti ordine, costo, specificità e riuso. Tre rettifiche al parere di Claude: due sole ampiezze sotto M1 non garantiscono la validità su tutto il nullo, un test conservativo non va scartato perché scende sotto il 3% di falsi positivi, l'intervallo di τ richiede verifica della copertura dopo selezione. Correzione alla proposta iniziale di Codex: A-T e A-L sono già autorizzati e la sintesi unica è prevista. Distinguere il generatore di HMI 03 dalle calibrazioni per altri proxy.

## Secondo giro · Claude «ACCETTO» · Codex ACCETTO R2
Claude ha approvato R2 con tre osservazioni per il protocollo. Codex concorda sulle prime due e precisa la terza.

1. Dimensionare simulazioni e margine di calibrazione prima della corsa affinché la verifica simultanea del 5% sia raggiungibile. Verificare anche la fattibilità alla potenza obiettivo. Nessuna soglia scelta dai risultati.
2. Nella verifica con errore del predittore includere M1 forte, generare il proxy grezzo rumoroso e riapplicare entrambi i filtri in ogni replica. Controllare l'errore condiviso tra ampiezza e derivata.
3. Per la regione congiunta usare come candidato il rapporto 2[ sup log L − sup sui disturbi log L(a,b) ] a ogni coppia fissata, con assi e angolo. Λ21 da solo confronta due massimi e non fornisce questa superficie. La proiezione può essere conservativa. Le garanzie di calibrazione valgono solo per gli scenari verificati.

R2 concordata come programma. Per protocolli, codice, corse e riconteggi sono previsti passaggi distinti. Riferimenti: docs/PROGRAMMA_EQ8_NOTA_20261215.md §§ 5–6, 14, 28, 34, docs/PROTOCOL_EQ8_A_BAYES.md §§ 3–5, docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md, reviews/AUTONOMA_20261224_AT/COMPITO.md.
