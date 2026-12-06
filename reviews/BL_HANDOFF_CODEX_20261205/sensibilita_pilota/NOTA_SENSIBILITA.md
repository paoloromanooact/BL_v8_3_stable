# Tilt HMI — sensibilità del contrasto dentro/tra regioni

5 dicembre 2026. Stesso estimatore e 999 ricampionamenti a cluster. Tutte le cifre sono in gradi di tilt a 16° per decade di flusso. Il valore P1 a ±40° riproduce il risultato calibrato già pubblicato nel deposito giornaliero. Le nuove differenze appaiate sono descrittive.

| Finestra e popolazione | Regioni | Epoche | P1, dentro meno tra | USFLUX, dentro meno tra |
|---|---:|---:|---:|---:|
| ±40° | 2.217 | 12.679 | +3,81 [ +1,30; +6,33 ] | +1,73 [ −0,33; +3,79 ] |
| ±50°, stesse regioni di ±40° | 2.217 | 15.664 | +1,65 [ −1,08; +4,38 ] | +0,03 [ −2,24; +2,31 ] |
| ±50°, tutte le regioni valide | 2.229 | 15.691 | +1,55 [ −1,03; +4,13 ] | −0,02 [ −2,24; +2,19 ] |

- **Effetto delle epoche periferiche.** Sulle stesse regioni, allargare la finestra da ±40° a ±50° cambia il contrasto di −2,17° [−4,01; −0,32] con P1 e −1,70° [−3,17; −0,22] con USFLUX. L'aggiunta delle altre 12 regioni sposta il contrasto P1 di altri −0,10°.
- **Effetto della misura del flusso.** A ±40° e sulle stesse epoche, il contrasto P1 supera quello USFLUX di +2,09° [+0,96; +3,21]. La differenza viene soprattutto dalla pendenza entro regione (5,47° con P1 e 3,51° con USFLUX). La componente tra regioni è più simile (1,65° e 1,78°).
- I risultati localizzano la sensibilità agli ingressi e alla selezione sul disco. Questo controllo non identifica se il cambiamento tra 40° e 50° derivi da geometria residua, evoluzione della regione oppure da entrambe.

Dettagli e intervalli appaiati in SENSIBILITA.json. Protocollo esplorativo e impronta nello stesso deposito.
