# B1: sorgenti comuni fra l'origine e CR 2308

Il censimento usa solo ruolo del record, emisfero, CR, T_REC, rank, flag e nomi dei file. Il tempo finale è il T_OBS CR 2308 della tabella B2, senza leggere il campo osservato. t0 = 2024-05-06 11:50:08 TAI e t1 = 2026-03-05 17:24:37 TAI.

Tra t0 escluso e t1 incluso il catalogo ha 1.380 primari Nord/Sud, con Br, bitmap e keys locali in tutti i casi. La bozza §2 elenca 986 di questi: W Nord 303, Sud CR 2285–2295 325, P_a Nord 259, P_b Nord 99. Manca il CR 2284 (51, 25 N e 26 S), perché la scelta del fondo è passata a CR 2283. Mancano anche 343 primari Sud da CR 2296 a t1. Con la regola family_rank = 0 le due omissioni in totale valgono 372 primari.

Proposta per §2: le sorgenti comuni sono tutte le iniezioni ammissibili di entrambi gli emisferi con t0 < T_REC <= t1, escluse le HARP della coorte da attribuire W. Applicare la stessa regola sulle ricomparse a W e alle comuni, e usare lo stesso calendario e partizionamento numerico nelle due corse. Questo completa il campo totale simulato e il residuo contro HMI. Il contributo differenziale di W, per la linearità dichiarata, si misura comunque con la sola coorte W. Il criterio di ammissibilità delle mappe e i duplicati con l'iniziale restano verifiche distinte dalla mera esistenza dei file.

Artefatti: B1_SORGENTI_T0_T1_METADATI.csv e COPERTURA_SORGENTI_COMUNI.txt.
