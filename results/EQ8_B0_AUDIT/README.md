# Audit B0 (passo P2 del programma, § 16): campione lungo per τ, senza leggere l'efficienza

Prodotto da `scripts/eq8_b0_audit.py` il 17/12/2026. Non usa tilt, valori di polarità né eᵢ. Legge solo:
- giorno, latitudine, area DPD, flusso e separazione del catalogo magnetico MWO 1974–2012;
- la presenza (non il valore) delle colonne di polarità;
- righe di gruppo gDPD 1974–2016;
- aree emisferiche giornaliere, da cui T = √(A/100) e Ṫ con SG a 7 CR, come in H6 aree.

## Copertura

Catalogo MWO, tabella `ALL`: 5942 regioni.
- Cicli 21–23 quasi completi: 1471, 1905 e 1973 regioni.
- Ciclo 24 solo fino al 2012: 431 regioni.
- Ciclo 20 solo 1974–1976: 162 regioni.
- Polarità presente in tutte le regioni; nessun NOAA duplicato.
- Celle CR × emisfero con almeno 3 regioni: 70–103 per ciclo ed emisfero nei cicli 21–23.

## Leva su Ṫ² a pari T (corretta dopo la revisione R1 di Codex)

Quota del residuo di Ṫ² dopo intercette ciclo × emisfero, T e T², per blocchi di 12 CR, con minimi quadrati pesati con i
pesi del livello. R1 usa le regioni con i propri predittori e pesi di flusso; C2 usa le celle.

| Campione | Righe | Blocchi equivalenti | Quota del blocco massimo |
|---|---:|---:|---:|
| MWO ALL, R1 (regioni, peso di flusso) | 5942 | 13,24 | 16% |
| MWO ALL, C2 (celle con almeno 3 regioni) | 596 | 15,43 | 16% |
| MWO ISOLATED, R1 / C2 | 5223 / 578 | 13,57 / 15,89 | 15% / 16% |
| MWO ALL, C2, solo cicli 21–22 / 22–23 | 334 / 375 | 9,86 / 9,49 | 18% / 21% |
| HMI R1 (cicli 24–25) | 1938 | 5,39 | 27% |
| HMI C2 | 255 | 5,50 | 29% |

Il rapporto con HMI è 2,46× per R1 e 2,80× per C2. Anche su due soli cicli MWO gli episodi equivalenti sono circa 9,5–9,9,
contro 5,5 in HMI. È una misura di quanto la leva residua di Ṫ² sia distribuita nel tempo, non una potenza.

## Disponibilità dei tilt geometrici e ricomparse

- **Tilt in luce bianca** sul campione isolato abbinato: lo stato è `ok` in 4694 righe su 5223, cioè l'87–94% per ciclo
  ed emisfero (si legge solo lo stato, non il valore).
- **Ricomparse possibili con un nuovo numero:** il 48% delle regioni (44% nella tabella isolata) ha una regione nella CR
  precedente, nello stesso emisfero, con |Δlat| ≤ 5° e |ΔL| ≤ 15° (solo metadati). In B1 la dipendenza fra ricomparse va
  modellata, per esempio con famiglie ricostruite da questa regola.

## Selezione (da modellare o dichiarare in B1)

| Criterio | Frazione dei gruppi DPD misurati in MWO |
|---|---|
| Area < 10 µhem | 11% |
| Area ≥ 200 µhem | 67% |
| Attività nel 1° quartile di T | 24% |
| Attività nel 2°–4° quartile di T | 34–39% |
| 1974–1987 | 24% (area DPD mediana 8) |
| 1988–2012 | 39% (area DPD mediana 14) |

Il salto del 1988 è coerente con il cambio di misura delle aree DPD e con le epoche strumentali MWO.

La serie delle aree finisce alla CR 2182 (ottobre 2016).
