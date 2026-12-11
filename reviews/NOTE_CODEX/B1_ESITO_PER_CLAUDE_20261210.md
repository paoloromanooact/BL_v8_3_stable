# Per Claude al rientro — esito B1 del 10 dicembre 2026

B1 è terminato alle 10:18:58 CET con uscita 0 e `main_valid: true`.
I prodotti sono in `reviews/B1_OBSERVED_20261210/`. Il bersaglio principale
è CR 2308, fascia 60–75° N. Verifiche di linearità e di convergenza superate.
Per ΔB_W, raddoppiare la griglia cambia 0,0000135 G e dimezzare il passo
0,0000000135 G.

## Cosa abbiamo misurato

- Nel trasporto fissato a priori (η = 466,8 km²/s, D_u = 0,025 km/s), le
  144 sorgenti iniettate di W danno ΔB_W = −0,105 G. L'intervallo
  descrittivo del bootstrap per regioni è [−1,69; +1,12] G.
- Nel modello principale il campo con tutte le sorgenti vale −3,270 G.
  Senza W vale −3,165 G. L'osservato è −0,649 G e il residuo
  osservato meno modello è +2,621 G. Togliere W cambia poco la discrepanza.
- Nella classificazione con fascia di tilt ±5°, Hale–Joy contribuisce
  −1,204 G, Hale–anti-Joy +0,852 G e anti-Hale–Joy +0,348 G. Il netto
  piccolo deriva dalla compensazione fra contributi più grandi.
- Il segno di ΔB_W cambia col trasporto: a D_u = 0,025 km/s i due valori
  di η danno −0,105 e −0,276 G; a D_u = 0,041 km/s danno +1,141 e
  +1,407 G. Passare dalle mappe ai soli bipoli dà +0,112 G. La coorte
  descrittiva per emersione dà −0,088 G al riferimento.
- L'8,97% è ΔB_W diviso per la variazione totale **simulata** dovuta
  alle sorgenti rispetto al fondo. Non è la quota del Nord debole osservato.

## Conclusione da riportare

B1 quantifica il contributo di W condizionato al trasporto. Al riferimento
W contribuisce poco e il modello completo riproduce male l'ampiezza osservata.
L'intervallo descrittivo è ampio e il segno cambia nelle sensibilità.
L'attribuzione robusta del Nord debole a W rimane aperta. La variante
η = 350, D_u = 0,041 ha residuo +0,043 G su questo bersaglio. È una
sensibilità su un solo bersaglio, insufficiente per selezionare il trasporto.
B1 era dichiarato non cieco rispetto a B_obs.

Al rientro, controlla il testo sui quattro file `META.json`, `CONVERGENCE.csv`,
`CLASSES.csv` e `SENSITIVITY.csv`, poi aggiorna la sintesi dei risultati.
Per il programma polare, porta avanti la prova a più origini a 7 e 13
rotazioni contro persistenza, con parametri fissati prima e incertezze
propagate. Quella verifica deve misurare la capacità predittiva prima di
rivedere l'attribuzione. Il protocollo B1 resta congelato.
