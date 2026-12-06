# Evoluzione del tilt e del flusso nelle stesse regioni HMI

Bozza del 4 dicembre 2026 per revisione e congelamento. Sono noti BQ-D, A1–A4 e R1–R5. Il censimento usa unicamente disponibilità dei file e metadati.

## Domanda e misure

Quanto cambia l'associazione flusso–tilt quando le stesse HARP sono misurate vicino al meridiano e vicino al loro massimo di flusso osservato? Il riferimento è il contrasto di tilt a latitudine assoluta di 16° associato a una decade di flusso.

1. Per ogni HARP conserva il record primario BQ e il record di controllo P1 al massimo USFLUX osservato, se distinti e validi entrambi. Stima sulle stesse regioni un coefficiente del flusso per ciascun ruolo in un modello con indicatore del ruolo e interazione ruolo × flusso × sin(latitudine). Usa il flusso P1 della singola epoca e la stessa specifica per attività, ciclo ed emisfero in entrambi i ruoli. Riporta direttamente la differenza appaiata fra i due contrasti a 16°, con l'intervallo. Come sensibilità, usa USFLUX e un solo valore di flusso per regione, quello del record primario, per separare la variazione della risposta dalla variazione della misura di flusso.
2. Sfrutta anche le epoche aggiuntive per stimare di quanto varia il tilt al variare del flusso nella stessa HARP, con intercette per HARP. Centra il log-flusso entro HARP e usa una latitudine di riferimento per ciascuna regione. Usa il confronto appaiato per stimare la differenza fra ruoli e il modello longitudinale per stimare la variazione dentro la regione. Riporta insieme le due stime.
3. Deriva la distanza dal meridiano dai metadati e usa la stessa ricetta P1 per tutti i tilt. Prima di leggere i tilt, conta l'abbinamento fra fase osservata e longitudine, la copertura prima e dopo l'epoca di riferimento, e la leva in flusso. Proposta per la finestra principale: entrambi i record entro 40°, con 30° come sensibilità e controllo continuo della distanza dal meridiano. Se fase osservata e posizione sul disco hanno poco supporto in comune, riporta il contrasto fra record e qualifica la lettura fisica. Il massimo nel catalogo è un riferimento osservativo per la fase.

## Validazione da fissare prima dei fit

- Tutte le epoche di una HARP e le sue ricomparse restano insieme quando si stima l'incertezza. Fissare prima le assegnazioni di famiglia e dei blocchi di rotazioni, insieme a una regola per famiglie a cavallo dei blocchi.
- Con i soli metadati, fissare campione, controlli qualità, modello della dispersione e disegno sintetico. Verificare un nullo con dispersione dipendente dal flusso e un caso con dipendenza dalla posizione sul disco. Stimare la sensibilità sul campione appaiato effettivo e riportare la precisione della differenza.
- Un confronto penalizzato fra modelli con e senza interazione è interpretabile come verifica di selezione soltanto dopo la calibrazione sul disegno appaiato. La misura principale resta la differenza stimata in gradi con il suo intervallo.
- Confrontare con Will et al. 2024 e Schunker et al. 2020 esplicitando stadio osservato, latitudine comune, selezione sul disco e differenza fra tilt medio e pendenza di Joy. Per Sreedevi et al. 2024 e Nogueira et al. 2026 indicare misura di flusso, selezione e se il confronto usa classi o una pendenza continua.

## Censimento locale

Nei depositi fits e fits_p3 ci sono 5.833 record completi unici per le 2.485 HARP BQ. Per numero di epoche: 1 HARP con un record, 1.670 con due, 764 con tre, 50 con quattro. Delle 814 con almeno tre epoche, 127 hanno almeno tre record entro 40° dal meridiano e 80 entro 30°. Questi conteggi precedono controlli di qualità, selezione di coppie valide e verifica della copertura temporale. Nessun tilt letto per il censimento.
