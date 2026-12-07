# BQ-M — prima terna NOAA 11068 (8 maggio 2010): collaudo della misura comune

Descrittivo, un caso, fatto da Claude da solo (Codex senza token). Nessun nuovo tilt HMI o MDI misurato: quelli vengono dal
secondo campione MDI–HMI (`results/MDI_HMI_SECOND_SAMPLE/run_be1b49e`, slot 12); MWO misurato con
`scripts/mwo_pilot_tilt.measure` invariato sul FITS estratto da Codex (`m100508_1659_0fe1.fits`).

| Strumento | Record | Tilt | Flusso |
|---|---|---|---|
| HMI (LOS/μ, rif. del confronto B) | HARP 12, 16:00 TAI | 171,57° | 3,99·10²¹ Mx |
| MDI | TARP 13402, 16:00 TAI | 170,16° | 5,57·10²¹ Mx |
| MWO | 16:35:49 UTC (36 min dopo) | 162,31° | 5,5·10²⁰ Mx |

- Differenze assiali: MDI − HMI −1,40°; MWO − HMI −9,25°; MWO − MDI −7,85°.
- MWO vede circa il 14 % del flusso HMI (pilota MWO: mediana 16 %) con polarità molto sbilanciate (positivo/negativo 0,39;
  31 contro 71 pixel sopra 50 G): la risoluzione MWO (circa 13″×20″) diluisce la polarità più diffusa e sposta il
  baricentro. Lo scarto di 9° è sopra la mediana |d_ax| MWO–P1 del pilota (4,40°) ma dentro la sua coda.
- Il DPD non ha una riga per questa regione e giorno: la finestra MWO (±6° in latitudine, ±8° in longitudine) è centrata
  sul centro della regione HMI, non sul DPD come nel pilota. Effemeridi MWO entro le tolleranze (ΔCENLON 2,1°, ΔB0 0,0003°).

**Autorevisione.** (1) Le misure HMI e MDI sono riusate, non rifatte: stesse definizioni del secondo campione. (2) Il
centro della finestra cambia rispetto al pilota MWO: va dichiarato e, nelle altre 18 terne, va scelta una regola unica
(DPD se presente, altrimenti centro HMI) prima delle misure. (3) Lo sbilanciamento di polarità suggerisce un criterio
di ammissibilità MWO prefissato (per esempio rapporto dei flussi fra 0,5 e 2), da fissare nel protocollo BQ-M prima di
guardare le altre terne. (4) Un caso non dice nulla sulla deriva o sulla scala: serve l'insieme delle terne.
