# Errore osservativo nella verifica SFT e in BT: che cosa sappiamo e che cosa manca (nota, 9 dicembre 2026)

Nota di Claude, chiesta dall'utente il 9/12 dopo il messaggio di Codex dello stesso giorno. Nessun calcolo nuovo e nessuna
regola cambiata: confronta grandezze già misurate e dice che cosa servirebbe per una stima vera. Fonti: protocollo SFT §7,
registro delle scelte voce 17 (`docs/SFT_OBSERVED_CHOICE_REGISTER.md`), rapporto C
(`docs/SFT_HMI_REPEATABILITY_C_REPORT_20261127.md`), protocollo BT §4, riepilogo della verifica
(`reviews/SFT_VERIFY_SUMMARY_20261209/SUMMARY.csv`).

## 1. Che cosa manca

L'errore della singola misura su C al tempo t (rumore dello strumento, preparazione della mappa, proiezione) separato
dall'evoluzione reale della regione. Il protocollo SFT (§7) prevedeva di stimarlo con la ripetibilità a breve intervallo;
la voce 17 del registro lo ha dichiarato **non stimato**, perché le coppie C hanno una copertura del disco molto diversa dal
campione SFT (distanza mediana dal meridiano 48,0° contro 0,17°).

## 2. Che cosa abbiamo: la ripetibilità C a 1–2 ore

82 coppie in 79 componenti (2010–2022), stessa impronta valida, mappa grezza (rapporto C del 27/11):

| Grandezza | Scarto centrato fra i due record | Nota |
|---|---|---|
| Momento di dipolo relativo ΔD/S_D | 0,0088 | uguale entro 1,5 h e fra 1,5 e 2 h |
| Separazione | 0,12° | |
| Flusso non firmato | 5,7 · 10²⁰ Mx | |
| Tilt (grezzo) | dispersione circolare 3,13°; mediana dei moduli 0,74°, 90° percentile 2,02° | solo pixel sorgente P1: 1,26°, 0,34°, 1,73° |

Perché non è un errore della singola mappa: (a) contiene evoluzione reale in 1–2 ore; (b) la differenza fra due mappe somma
gli errori di entrambe, e gli errori dei due record possono essere correlati (stessa preparazione, stessa geometria), quindi
convertirla in errore di una mappa richiede ipotesi; (c) a 48° dal meridiano proiezione e rumore sono maggiori che vicino al
centro del disco, dove sta il campione SFT. Per (a) e (c) la ripetibilità C tende a **sovrastimare** il rumore vicino al
meridiano; per (b) la direzione dipende dalla correlazione, che non è nota.

## 3. Confronto descrittivo delle scale

Errori mediani pesati della persistenza sulla verifica (48 coppie, 1–4,5 giorni, tipo raw) contro la ripetibilità C:

| Grandezza | Persistenza, verifica | Ripetibilità C | Rapporto indicativo |
|---|---|---|---|
| Flusso | 7,2 · 10²¹ Mx (positivo) | 5,7 · 10²⁰ Mx (non firmato, scarto) | circa 12, grandezze diverse |
| Separazione | 0,85° | 0,12° (scarto) | circa 7 |
| Tilt | 5,4° | 0,74° (mediana dei moduli); 3,13° (dispersione) | da circa 2 a circa 7 |

Le statistiche non sono omogenee (mediane di errori assoluti contro scarti centrati e dispersioni), quindi i rapporti sono
solo ordini di grandezza. **Lettura prudente:** per la separazione gli scarti a 1–4,5 giorni sono molto più grandi della
ripetibilità a 1–2 ore, che già include evoluzione: lì il rumore osservativo non sembra dominare. Per il flusso il rapporto
confronta flusso positivo e flusso non firmato, quindi da solo non sostiene la stessa conclusione (precisazione di Codex).
Per il tilt il margine è minore, perché la dispersione C ha code pesanti (con i soli pixel P1 scende a 1,26°).

## 4. Come entra l'errore osservativo nei confronti

- **BT (§4):** la densità di lavoro r = y(t₁) − T_m(y(t₀)) ~ t₄(0, s_m² Δt + Σ_num) assorbe l'errore osservativo nella scala
  s_m, stimata sullo sviluppo per ogni candidato; Σ_num contiene solo la discretizzazione. Non c'è un termine osservativo
  separato.
- **La misura a t₁ è comune a tutti i candidati** (lo stesso y(t₁) osservato), ma il suo errore può comunque cambiare il ΔS
  di una coppia: previsioni e scale predittive differiscono fra i modelli, quindi uno stesso spostamento dell'osservazione
  cambia i loro punteggi in misura diversa. L'effetto sul confronto resta da quantificare (precisazione di Codex, 9/12).
- **L'errore a t₀ entra in modo diverso:** la persistenza lo copia intero nella previsione, la sola rotazione lo sposta, il
  trasporto lo liscia con la diffusione. Questo può favorire il trasporto nelle grandezze sensibili al rumore a piccola scala
  (L² della mappa intera) e conta poco per baricentri e dipolo. È un motivo in più per la cautela su L² della sintesi
  (`docs/SINTESI_RISULTATI_20261209.md`, §2).
- **Riepilogo SFT:** confronta errori assoluti senza modello d'errore; il rumore a t₁ è comune, quello a t₀ agisce come sopra.

## 5. Che cosa servirebbe per una stima vera (da decidere; nessun protocollo scritto)

1. **Coppie o terne vicine al meridiano:** le 299 coppie nominali del bacino iniziale precedono le esclusioni; nei file locali
   di oggi, fuori dalle 72 HARP del campione SFT, ci sono 802 coppie entro due ore, 535 con entrambi gli istanti entro ±10°
   (`reviews/FEASIBILITY_COUNTS_20261209/CONTEGGI.md`); selezionarle per avere la copertura del campione SFT.
2. **Terne a 0, 1 e 2 ore:** la differenza seconda, x(t₀) − 2x(t₁) + x(t₂), toglie l'evoluzione lineare; con errori
   indipendenti, passi uguali e stessa varianza, la sua varianza vale sei volte quella del rumore della singola mappa. Serve verificare quante terne
   esistono e quanto pesa la correlazione fra record vicini.
3. Un protocollo proprio, congelato prima della misura, con le stesse osservabili su C del protocollo SFT; il risultato
   entrerebbe solo come descrizione (BT è già calcolato e non si ricalcola).

## 6. Che cosa scrivere oggi

L'errore osservativo della singola misura non è stimato. La ripetibilità a 1–2 ore, presa lontano dal meridiano, è molto
più piccola degli errori a 1–4,5 giorni per flussi e separazione e più vicina per il tilt. La misura a t₁ è comune a tutti i
candidati di BT, ma il suo effetto sul confronto resta da quantificare; l'errore a t₀ può favorire il trasporto nelle
grandezze sensibili alla piccola scala come L². I rapporti fra le scale sono ordini di grandezza (statistiche diverse).
