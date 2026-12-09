# Quenching con il campo locale — esito del fit unico (8 dicembre 2026, 9:10–9:14; lettura di Claude del 9/12)

Protocollo congelato `docs/PROTOCOL_BMAX_LOCAL_QUENCHING.md` (testo 934207e, ricevuta 76aa0ee, approvazione di Gianluca del
7/12); corsa automatica dal timer, HEAD baed158, cancelli superati, un solo fit. Prodotti: `RESULT.json`; log
`reviews/BMAX_LOCAL_FIT_20261207.log`.

## Fit principale (1.603 regioni, 788 sopra 2 kG; proxy radiale ispirata a Jha, nodo 2 kG)
- **R3 (calo lineare): non rilevato.** c = **+8,42 ± 3,36** gradi per unità di sin λ per kG; cambio di tilt a 16° fra 2 e
  3,5 kG **+3,48° ± 1,39°** (±1,96 SE: da +0,76° a +6,20°; intervallo non calibrato). LR lineare 6,25, ma con c > 0: la
  regola cerca un calo (c < 0).
- **R4 (forma libera): non rilevato.** LR congiunto 8,31, ma il cambio della pendenza a 3,5 kG è +2,55 (non negativo).
- R1 (flessione oltre il nodo, solo descrittivo): h = −18,5, LR 2,06; senza potenza per regola.
- Convergenza regolare; il diagnostico a 20 partenze dà gli stessi LR e lo stesso c: nessun cambio di verdetto.

## Sensibilità (descrittive, senza verdetto)
| Variante | n | c ± SE | cambio a 16°, 2→3,5 kG |
|---|---|---|---|
| nodo 2,5 kG | 1.301 | +6,12 ± 3,35 | +2,53° ± 1,38° |
| massimo grezzo, 2,5 kG | 1.121 | +10,91 ± 4,52 | +4,51° ± 1,87° |
| 99,9° percentile, 1,995 kG | 1.451 | +8,45 ± 4,07 | +3,50° ± 1,68° |
| + \|LON\| e log pixel | 1.603 | +8,68 ± 3,93 | +3,59° ± 1,62° |
| campione S intero | 2.485 | +7,03 ± 2,36 | +2,91° ± 0,98° |

Tutte le varianti hanno lo stesso segno del principale.

## Lettura (secondo le regole fissate)
- **Il quenching con il campo locale non è rilevato.** La regola fissata dice che un esito negativo non esclude effetti più
  piccoli di quello di Jha (potenza 21 % a metà effetto). Qui però la stima va nella direzione **opposta** al quenching: a
  flusso, latitudine, ciclo, emisfero e attività comparabili, la pendenza di Joy è più ripida, non più piatta, nelle regioni
  con campo locale più intenso, in tutte le varianti.
- La direzione positiva **non era un'ipotesi pre-registrata** (il test era unilaterale verso il calo): il segno positivo e il
  suo intervallo sono descrittivi; i falsi positivi di un test bilaterale non sono stati calibrati.
- Confronto con Jha et al. 2020 (calo di circa 15° della pendenza sopra circa 2 kG, LOS MDI/HMI): non riprodotto con questa
  proxy. La scala non è la stessa (Br rimappato di SHARP CEA contro LOS a disco intero, §2 del protocollo), quindi 2 kG non
  sono automaticamente equivalenti; è coerente con Qin et al. 2025, che non ritrovano l'effetto.
- Possibile lettura fisica da non affermare: campo locale e flusso sono correlati e il supporto confronta regioni a flusso
  simile, ma una dipendenza residua dal flusso (BQ-D: tilt crescente con il flusso) non è esclusa.
