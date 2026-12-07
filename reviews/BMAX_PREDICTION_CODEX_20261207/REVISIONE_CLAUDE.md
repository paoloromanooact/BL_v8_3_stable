# Revisione di Claude della bozza «Quenching locale e previsione del tilt HMI» (7 dicembre 2026)

Bozza di Codex: `BOZZA_QUENCHING_E_PREVISIONE_HMI.md` (copiata da /tmp in questa cartella). Censimenti verificati sui file
della cartella (2485 mappe; 1147 ≥ 2 kG, 580 ≥ 2,5 kG; quartili di flusso 0 / 36 / 142 / 402 sopra 2,5 kG; blocchi
580 / 588 / 94 / 465 / 758). Approvo l'impianto. Punti da fissare prima di congelare.

## A. Campo massimo e legge di Joy

A1. **Leva reale del test.** Con log-flusso nella media di D3, il termine in |Br|max è stimato dalla variazione del campo
a flusso simile. Sopra 2,5 kG il quartile 1 non ha regioni e il quartile 2 ne ha 36; sopra 2 kG il quartile 4 è quasi
tutto sopra soglia (579/621), quindi lì non c'è contrasto. Propongo di dichiarare come campione principale i quartili 3–4
di flusso (o il supporto comune in flusso e campo definito sui soli metadati) e di riportare la leva per cella: numero di
regioni sotto e sopra il nodo per quartile, ciclo ed emisfero.

A2. **Il massimo di un pixel è una misura rumorosa e legata all'area.** Il massimo di molti pixel rumorosi cresce con il
numero di pixel, quindi con flusso e area, e con la distanza dal meridiano (rumore di Br più alto verso il bordo). Il
pilota lo conferma: cambiando record, 16 regioni su 128 attraversano 2,5 kG e la mediana cambia di +135 G. Conseguenze:
(i) errata classificazione vicino al nodo, quindi attenuazione della flessione: va simulata nella calibrazione con un
errore sul campo stimato dal pilota appaiato; (ii) affiancare al massimo una grandezza robusta di coda (per esempio la
media dei 20 pixel più intensi, o il 99,9° percentile) fissata prima dei tilt; (iii) la distanza dal meridiano entra
come covariata o come restrizione (|LON| ≤ 40°) nel campione principale.

A3. **Soglie.** Il 99° percentile non raggiunge mai 2 kG: le soglie di Jha e AutoTAB valgono per il massimo LOS con le
loro definizioni, non per i nostri quantili. Proposta: nodo a 2,5 kG sul massimo radiale come test principale (fissato
dalla letteratura, non dai tilt), 2 kG in sensibilità, più un termine continuo in |Br|max a flusso fissato. Per la grandezza
robusta del punto A2 il nodo va fissato con una regola sui soli metadati (per esempio lo stesso quantile della
distribuzione che 2,5 kG occupa nel massimo), dichiarata prima.

A4. **Potenza prima dei tilt.** Fissare la grandezza minima fisicamente rilevante (per esempio una riduzione della
pendenza di Joy di 5° per unità di sin λ sopra il nodo, da motivare con Jha 2020) e calibrare su sintetici nel disegno
reale: nulli con e senza dispersione dipendente dal campo (giusto il punto della bozza), alternative con flessione,
errore di misura del campo. Se la potenza nei quartili 3–4 è bassa, il test si fa come descrittivo.

A5. **Collegamento con la sorgente BL.** D'accordo: il contributo al dipolo va stimato a flusso e geometria comparabili;
il solo segno della flessione non dice quanto cambia il dipolo totale.

## B. Previsione fuori campione D1 contro D3

B1. **Riserva compromessa:** d'accordo con la verifica di Codex (le 246 HARP riservate sono entrate in noise_params e in
BQ-D). Da registrare anche nel registro delle scelte: vale per qualsiasi uso futuro della riserva come verifica.

B2. **Potenza prima del fit.** L'effetto del flusso stimato (circa +2° a 16° per decade) è piccolo rispetto alla
dispersione del tilt (15–20°): il guadagno atteso in log-punteggio per record è minuscolo. Calcolarlo sui sintetici con
gli effetti stimati in R1/R2, prima di eseguire. Se il guadagno atteso non è distinguibile dall'errore Monte Carlo più la
variazione fra blocchi, il confronto va dichiarato non informativo prima di farlo.

B3. **Blocco 2 (94 regioni attorno al minimo).** Fissare prima come si combinano i blocchi: proposta, media per record
su tutti i blocchi come misura principale, e i cinque guadagni per blocco riportati separatamente; nessun blocco escluso a
posteriori.

B4. **Convergenza.** A3 è fallito per la convergenza (4 blocchi validi su 10). Con cinque blocchi i training sono più
grandi; la prova su sintetici con gli stessi criteri diagnostici, senza abbassare le soglie, va fatta prima (come nella
bozza), registrando i tempi.

B5. **Interpretazione:** d'accordo che è una rianalisi dello stesso archivio. Va scritto nel titolo del protocollo.

## Ordine proposto

1. B2 (potenza della previsione, pochi minuti sui sintetici): decide se B si fa.
2. A1–A3 sui soli metadati (leva per cella, grandezza robusta, regola del nodo).
3. A4 (calibrazione del test sul campo).
4. Protocolli congelati, poi i fit.
