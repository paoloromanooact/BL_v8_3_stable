# SFT osservativo — rapporto tecnico sulle 24 coppie di sviluppo

5 dicembre 2026. Riconteggio dal deposito SFT_DEV_RUN_20261201 secondo lo schema del 30 novembre.

## Provenienza e copertura

Le 24 coppie sono complete. I file principali contengono 72 righe ciascuno, una per coppia e per ciascuna delle tre rappresentazioni. Tutte le righe hanno stato `ok`. Le 24 impronte dei JSON e le tre impronte dei CSV coincidono con META.json. I JSON concordano con il metadato su insieme, configurazione, ricevuta e campione.

- Configurazione SHA-256 `0cb7236114ef6d55212f6b265bfb0af1045b234f77541b0383493b7a1d0e74a3`
- Ricevuta SHA-256 `8c9e840342d0b88a3f0e7d672affa6eb772a9314fcbd8087e7da04c1cc018312`
- Metadato del campione SHA-256 `8db559e5b211f63e6036afb6e497f913b89401d63cf4b1b3c83fe6874d83d1d3`
- Runner SHA-256 registrato `ae1d5786da2b0dcd3c3bb93b26b4a32c3f869ecd9806ea2b147989428cffdac7`

INGRESSI.csv riporta le 144 impronte registrate dai job. Il riconteggio verifica le impronte dei prodotti. Le impronte degli ingressi, il riferimento Git e la provenienza del runner sono riportati solo nella misura documentata dai prodotti locali. Le mappe non sono state riaperte e i dati delle 48 coppie riservate non sono stati letti.

## Coerenza, bordo e convergenza

- La griglia a 0,06° coincide con la corsa principale in 72/72 casi secondo `same_as_main`.
- La prova del bordo passa in 72/72 casi alla tolleranza 10⁻⁶.
- Il confronto 0,06°–0,03° passa in 39/72 casi alla tolleranza 10⁻³. Gli scarti oltre soglia riguardano 14/24 regioni e sono concentrati nella geometria delle polarità. Il dipolo assiale e i flussi passano in tutti i casi valutabili.

| Campo | Passano | Oltre soglia | Misure indefinite |
|---|---:|---:|---:|
| raw | 14 | 10 | 8 |
| p1_source | 14 | 10 | 12 |
| balanced | 11 | 13 | 0 |

| Osservabile | raw | p1_source | balanced | Totale oltre soglia |
|---|---:|---:|---:|---:|
| D_g | 0 | 0 | 0 | 0 |
| phi_pos | 0 | 0 | 0 | 0 |
| phi_neg | 0 | 0 | 0 | 0 |
| phi_net | 0 | 0 | 0 | 0 |
| lon_pos | 2 | 1 | 2 | 5 |
| lat_pos | 0 | 0 | 0 | 0 |
| lon_neg | 3 | 0 | 3 | 6 |
| lat_neg | 2 | 2 | 1 | 5 |
| lat_mean | 0 | 0 | 0 | 0 |
| sep_deg | 6 | 2 | 5 | 13 |
| tilt_deg | 8 | 8 | 10 | 26 |
| L2 | 0 | 0 | 0 | 0 |

Il protocollo prescrive di riportare questi scarti e mantenere griglia, riquadro e criteri di inclusione fissati.

## Dominio e campo debole

Gli estremi sotto sono descrittivi. I valori per regione, le componenti del controllo del bordo e le misure del campo P1 osservato sono in DOMINIO_BORDO_CAMPO_DEBOLE.csv.

| Campo | Area C min–max (deg²) | Flusso iniziale fuori C min–max (Mx) | Pixel t₁ fuori riquadro max | Frazione max in fascia t₀ | Frazione max in fascia t₁ | Frazione max fuori riquadro t₁ |
|---|---:|---:|---:|---:|---:|---:|
| raw | 25.7–649 | 2.21e+21–2.36e+22 | 0 | 0 | 0.00524 | 2.73e-06 |
| p1_source | 25.7–649 | 7.34e+19–7.48e+21 | 0 | 0 | 0.00276 | 9.86e-07 |
| balanced | 25.7–649 | 2.18e+21–2.32e+22 | 0 | 0 | 0.00519 | 2.69e-06 |

Per p1_source la frazione di flusso unsigned associata al campo debole va da 0.0714 a 0.803 e ha mediana 0.235.

## Risorse e riprese

La somma delle durate salvate è 62.95 ore di processo, di cui 12.99 per la corsa principale. Sono tempi trascorsi per coppia, quindi il confronto con la stima di 38,5 ore-CPU è indicativo. Il picco RSS è 12.45 GiB (HARP 4580), a fronte degli 8 GiB stimati. I tempi delle corse interrotte sono esclusi da queste somme.

Il registro contiene 19 rinvii per tempo e 0 rinvii per memoria fra gli eventi riconosciuti. HARP 9220 è stata fermata alla scadenza del 2 dicembre alle 09:00 e rifatta. La coppia 9519 è stata completata il 5 dicembre alle 12:27. ESECUZIONE.csv riporta gli eventi per HARP.

## Passaggio alla verifica

Prima della corsa sulle 48 coppie resta da congelare il registro delle scelte e produrre la relativa ricevuta. I confronti predittivi di sviluppo sono esclusi da questo rapporto, come previsto dallo schema.
