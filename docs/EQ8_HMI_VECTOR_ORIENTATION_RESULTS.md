# Equazione (8) — orientazione del campo azimutale nel ciclo 24

Il confronto locale del 12 dicembre 2026 trova il verso atteso di Bp in 7 degli 8 ritagli SHARP del ciclo 24 e in 4 delle 8 sinottiche abbinate. Nel ciclo 25 il conteggio è 6 su 8 in entrambi i prodotti, con due regioni discordanti fra ritaglio e sinottica.

## Segno emisferico e fondo magnetico

Nel [pilota vettoriale](EQ8_HMI_VECTOR_RESULTS.md), il campo azimutale medio mantiene il segno atteso per tutte le sette rotazioni della derivata in 0 centri su 20 nel ciclo 24 e in 20 su 20 nel ciclo 25. Il [controllo del fondo e dell'orientazione](PROTOCOL_EQ8_HMI_VECTOR_ORIENTATION.md) lascia il ciclo 24 a 0 su 20 in tutte le sei varianti, compresi il contributo attivo selezionato con |Br| ≥ 50 G e il campo dopo sottrazione del fondo debole. Nel ciclo 25 cinque varianti danno 20 su 20 e il solo fondo definito con |Br| ≤ 10 G dà 17 su 20. Questi conteggi riguardano il segno del campo medio nella finestra mobile.

## Confronto locale SHARP–sinottica

Il [protocollo](PROTOCOL_EQ8_HMI_VECTOR_BRIDGES.md) e la [ricevuta di congelamento](PROTOCOL_EQ8_HMI_VECTOR_BRIDGES_FREEZE.json) fissano due regioni P1 per ciascuna delle otto finestre, selezionate per flusso fra i passaggi entro 5° dal meridiano centrale. Per ogni regione si confronta il segno della mediana di Bp lungo lo stesso tratto fra i centroidi, usando undici punti fra il 20% e l'80% della loro separazione e richiedendo almeno nove valori finiti per mappa. I FITS Bp dei ritagli sono identificati dai metadati JSOC con HARPNUM e T_REC. Il runner usa la WCS del Br del medesimo record per i ritagli Bp e verifica le dimensioni della griglia.

| Ciclo | Entrambi nel verso atteso | Solo SHARP | Solo sinottica | Nessuno dei due |
|---|---:|---:|---:|---:|
| 24 | 4 | 3 | 0 | 1 |
| 25 | 5 | 1 | 1 | 1 |

Nel ciclo 24, le tre regioni in cui solo SHARP segue il verso atteso sono HARP 1321, 3563 e 4698. In ciascuna, la mediana sinottica ha modulo inferiore a 0,1 G. HARP 3686 ha segno opposto a quello atteso in entrambi i prodotti.

Le 16 regioni sono un campione descrittivo di regioni ad alto flusso. Il confronto combina la differenza di risoluzione e quella fra un ritaglio a un singolo istante e una mappa composta nel tempo. L'accordo locale nel ciclo 24 lascia aperto il problema dell'orientazione del campo medio emisferico e quindi della sua derivata. La soglia del pilota resta insoddisfatta. Questo controllo usa i soli dati magnetici e non produce una stima di τ o un nuovo test sull'efficienza Babcock–Leighton.

## Prodotti e riproduzione

I dati sono in [ORIENTATION](../results/EQ8_HMI/VECTOR/ORIENTATION/), inclusi il [CSV appaiato](../results/EQ8_HMI/VECTOR/ORIENTATION/SHARP_SYNOPTIC.csv), il [riepilogo del fondo](../results/EQ8_HMI/VECTOR/ORIENTATION/VECTOR_ORIENTATION.json) e i FITS locali SHARP con metadati in `SHARP_BP/`. Il CSV riporta l'impronta SHA-256 di ciascun FITS SHARP. Il riconteggio indipendente ha verificato le 16 coppie e il secondo run ha riprodotto il CSV byte per byte.

```bash
.venv/bin/python -B scripts/eq8_hmi_vector_bridge_check.py run \
  --data results/EQ8_HMI/VECTOR/ORIENTATION/SHARP_BP \
  --out /tmp/eq8_sharp_synoptic_recheck.csv
```

SHA-256 del CSV `2b93ef7942a3379923497ac28bb0479014a51bad5b2a96ad91f0d7c01434e3d2`.
