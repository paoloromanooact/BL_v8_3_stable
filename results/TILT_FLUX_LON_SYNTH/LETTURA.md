# 3a-a e 3a-b — esito e lettura (9 dicembre 2026, Claude; protocollo congelato 3a19f21, ricevuta 4125def)

Domanda: il calo del contrasto entro − fra regioni passando da ±40° a ±50° (archiviato: +3,81 → +1,65 sulle stesse 2.217
regioni, spostamento appaiato −2,17 [−4,01; −0,32]) può venire da una distorsione del tilt che dipende insieme da flusso e
longitudine? E un contrasto vero costante viene «attenuato» verso il bordo?

## 3a-a, prova sintetica (14 scenari × 500 repliche, tutti validi; `SCENARI.csv`, `META.json`)
- **Contrasto vero nullo:** nessuno scenario ancorato spiega insieme R1 (C40 ≥ 3,81) e R2 (Δ ≤ −2,17): P(entrambi) = 0/500
  in tutti. Le distorsioni positive riproducono il contrasto (FLw +1 e +½: 500 e 499/500; FLa +1: 255/500; FLa +½: 47/500)
  ma spostano il contrasto in su andando al bordo; quelle negative riproducono il calo (FLw −1 e −½: 500/500; FLa −1:
  35/500 = 7,0 %) ma rendono negativo il contrasto a ±40°. **Lettura fissata:** «una distorsione flusso × longitudine di
  queste forme e ampiezze non produce insieme il contrasto e il suo calo». N0: 3/500 per R1, 0/500 per R2.
- **Contrasto vero costante (T38, +3,81):** da solo non dà il calo (0/500; Δ medio −0,03, strutturale −0,04). Con le
  distorsioni negative la regola del §3.7 è soddisfatta: T38_FLw_m1 (P(Δ ≤ −2,17) = 100 %, spostamento appaiato −8,81) e
  T38_FLa_m1 (6,8 % ± 1,1 %, appaiato −1,15, quantile 97,5 % sotto zero). **Lettura fissata:** «il calo è compatibile con un
  contrasto vero costante attenuato verso il bordo da una distorsione di questa forma e ampiezza». Va riportato accanto
  (numeri, non una nuova regola): in questi due scenari il contrasto a ±40° non è più riprodotto (P(C40 ≥ 3,81) = 0 % e
  0,6 %; medie −11,6 e +0,08), quindi riproducono il calo ma non il contrasto osservato; P(entrambi) = 0 e 0,4 %.
- Le ampiezze a₁ (60,2 e 37,6 gradi per dex) sono una scala di sensibilità, non una stima. Nessuna attribuzione di causa.

## 3a-b, descrittivo per fasce sui dati (`results/TILT_CONTRAST_LON_BANDS/`)
- Pendenza entro regione per fascia di |LON| (regioni con ≥ 2 epoche nella fascia): **+7,15 a 0–20°, +3,53 a 20–40°,
  +2,04 a 40–50°**; leve 4,0 / 11,2 / 5,9; 2.202 regioni su 2.217 stanno in più fasce.
- Regioni con epoche a 40–50° (1.932): C_w +4,85 senza quelle epoche, +3,50 con; le altre 285 regioni restano a +7,66.
- Composizione del calo (valori archiviati): C_w scende da +5,47 a +4,08 e C_b sale da +1,65 a +2,43; tutti e due
  contribuiscono.
- **Limite:** nell'esempio sintetico del selftest, con contrasto vero costante, le stime per fascia variavano da 4,3 a 6,8
  per il solo rumore (vero 5,5): la decrescita osservata con la longitudine è descrittiva e da sola non isola una causa.

## In sintesi (prudente)
Nessuna distorsione flusso × longitudine delle forme e ampiezze provate produce insieme il contrasto e il suo calo; un
contrasto costante con distorsione negativa riproduce il calo solo perdendo il contrasto a ±40°. Sui dati la pendenza entro
regione diminuisce verso il bordo. Il risultato giornaliero calibrato (+3,81 a ±40°) non cambia; la causa del calo resta
aperta.
