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

## Leva su Ṫ² a pari T

Quota del residuo di Ṫ² dopo intercette ciclo × emisfero, T e T², per blocchi di 12 CR.

| Campione | Celle | Blocchi equivalenti | Quota del blocco massimo |
|---|---:|---:|---:|
| MWO ALL, celle pesate per numero di regioni | 785 | 12,7 | 17% |
| MWO ALL, celle con almeno 3 regioni | 596 | 15,4 | 16% |
| HMI R1 (cicli 24–25) | 303 | 5,4 | 32% |
| HMI C2 | 255 | 5,5 | 29% |

La leva indipendente su Ṫ è circa 2,5–2,8 volte quella di HMI ed è meno concentrata in un solo episodio. È una misura del
disegno, non una potenza: il rumore del tilt MWO (risoluzione 10–20″) non entra qui.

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
