# Collaudo polare sul ciclo 24, 11 dicembre 2026

Confronto principale senza sorgenti successive. Il ciclo 24 è di sviluppo.
Sono state prodotte 80 coppie origine-bersaglio, pari a 160 previsioni
per emisfero e orizzonte. Il ciclo 25 resta chiuso senza ricevuta.

| Orizzonte | Emisfero | Origini | MAE SFT (G) | MAE persistenza (G) |
|---|---|---:|---:|---:|
| 7 | N | 41 | 0.222 | 0.385 |
| 7 | S | 41 | 0.313 | 0.565 |
| 13 | N | 39 | 0.306 | 0.621 |
| 13 | S | 39 | 0.382 | 0.910 |

Verifiche numeriche fallite: 4/480.
Tutte le violazioni sono nel confronto fra 800 e 1600 celle. I controlli
temporali passano anche dimezzando il passo effettivo, perché i passi
richiesti di un giorno e mezzo giorno sono entrambi limitati dal solutore.
Le soglie congelate restano applicate.

| CR origine | Orizzonte | Emisfero | Scarto (G) | Tolleranza (G) |
|---|---:|---|---:|---:|
| 2106 | 7 | N | 0.000343 | 0.000215 |
| 2106 | 13 | N | 0.000157 | 0.000100 |
| 2139 | 7 | S | 0.000208 | 0.000100 |
| 2142 | 13 | S | 0.000103 | 0.000100 |

Prodotti in `cycle24/`. Il riepilogo è descrittivo di sviluppo.
