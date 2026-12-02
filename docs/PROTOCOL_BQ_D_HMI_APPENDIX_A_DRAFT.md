# BQ-D su HMI — Appendice A prospettica: robustezza del risultato sul flusso (BOZZA, non congelata)

2 dicembre 2026, Claude, con l'impostazione di Codex. Integra il protocollo BQ-D congelato (ricevuta
`docs/PROTOCOL_BQ_D_HMI_FREEZE.json`, testo a 3baf351) **senza modificarlo**. Si congela con una ricevuta propria
(`docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_FREEZE.json`) prima di qualunque nuovo fit sui tilt osservati.

**Non cieca, dichiarato:** queste verifiche sono state progettate dopo aver visto il risultato L1 di BQ-D fase 1 sullo
stesso campione HMI (D3 favorito su D1 con tutte e tre le penalità, margine 0,23 alla penalità per numero di record;
β̂_ℓ = +9,48 ± 3,34 gradi per decade di flusso). Servono a dire se quell'associazione regge, non a cercarne altre.

## Domande

L'articolo pone due domande distinte, da tenere esplicite fin dalla bozza:
1. **L'associazione positiva fra flusso e pendenza di Joy regge** alla calibrazione sintetica (§5 del protocollo, già
   programmata), alle code (A1) e alla scelta della misura del flusso (A2)?
2. **L'associazione migliora la predizione** fuori campione (A3)?

## A1. Robustezza alle code (priorità diurna)

- **Modelli:** D1 e D3 di BQ-D, stessi record, stessa base, con likelihood L2 (residui t₄ con scala (ν−2)/ν, latenti λ).
- **Fit bayesiano sull'intero campione:** configurazione di BQ-HMI (quattro catene, riscaldamento 300, 3000 iterazioni,
  thinning 6); prior N(0, 10²) su β_a e β_ℓ; catene `default_rng(36_473_000 + 10·modello + catena)` (modello 0 = D1,
  1 = D3); controllo predittivo P2 come in BQ-HMI.
- **Prodotto:** β_ℓ (media, mediana, intervallo credibile al 95 %, P(β_ℓ > 0)); β_a in D1 e in D3 (stime condizionate
  a modelli diversi); diagnostica; stato di P2 per D1 e D3.
- **Lettura fissata ora:**
  - **regge alle code** se l'intervallo credibile al 95 % di β_ℓ in D3 esclude lo zero dal lato positivo;
  - **non regge** se lo comprende;
  - **direzione invertita** se lo esclude dal lato negativo;
  - un fallimento della diagnostica è un fallimento tecnico, non un esito;
  - se P2 segnala avvisi, l'esito porta lo stato «modello non adeguato», come in BQ-HMI.
- Niente BIC in L2 (non c'è massima verosimiglianza robusta): solo la lettura del posteriore di β_ℓ.

## A2. Robustezza alla misura del flusso

- **A2a, USFLUX:** il confronto L1 D3 contro D1 di BQ-D (stesso codice, stesse partenze, stesse penalità e stessa
  regola di lettura) con ℓ = log₁₀(USFLUX/10²¹ Mx) − mediana esatta, invece del flusso P1, sugli stessi 2485 record
  (USFLUX finito e positivo per tutti; correlazione con il flusso P1 in scala logaritmica 0,95, calcolata dai soli
  metadati). La dispersione σ_i resta funzione del flusso P1, come nel modello di base.
- **A2b, regioni non complesse:** il confronto L1 D3 contro D1 col flusso P1 sul sottocampione senza HARP complesse.
  **Definizione fissata ora:** complessa = HARP che contiene due o più regioni NOAA (NOAA_NUM ≥ 2 nel catalogo P1;
  541 record su 2485). Restano 1944 record (comprese le 465 HARP senza numero NOAA).
- **Lettura:** per ciascuno, «stesso esito» se D3 è favorito con tutte e tre le penalità e β̂_ℓ ha lo stesso segno;
  altrimenti si riporta la differenza. Gli intervalli GLS sono condizionati come in BQ-D.

## A3. Predizione fuori campione

- **Disegno:** D1 e D3 in L2 sugli stessi dieci blocchi, buffer 11 e maschere del confronto principale di BQ-HMI; SMC
  con 500 particelle (regola congelata di BQ-HMI); griglia di checkpoint 240/320/400; stesse soglie (ESS dei pesi
  ≥ 100, MCSE ≤ 0,1); semi da registrare prima.
- **Costo:** stimato sulle prime corse prima di impegnare notti; si parte solo se le corse entrano nella finestra
  18:00–09:00.
- **Lettura fissata ora:**
  - confronto solo sui blocchi stabiliti per entrambi i modelli: con 10 blocchi «completo», con 8–9 «parziale», sotto
    8 «non stabilito»;
  - somma delle differenze di log-punteggio D3 − D1 con il suo MCSE combinato;
  - «D3 prevede meglio» se la somma supera due volte il MCSE; «D1 prevede meglio» se è sotto meno due volte il MCSE;
    altrimenti «non distinti».
- **Codice da scrivere:** l'opzione del driver per la colonna del flusso (solo dopo la revisione di Codex).

## Ordine e calendario

1. A1: codice (nuovo file, nessuna modifica al codice congelato), selftest, poi fit (~30 minuti) dopo la ricevuta
   dell'appendice.
2. A2: i due fit L1 (~7 minuti ciascuno) dopo la ricevuta.
3. §5 del protocollo: notte 3→4 dicembre (già armata).
4. A3: dopo la stima del costo, in una notte BQ libera.

## Punti per la revisione di Codex

1. La definizione di regione complessa (NOAA_NUM ≥ 2) va bene, o serve una definizione magnetica?
2. In A2a la dispersione resta funzione del flusso P1: va bene, o va ricalcolata con USFLUX?
3. La regola di A3 (due MCSE) è adeguata?
