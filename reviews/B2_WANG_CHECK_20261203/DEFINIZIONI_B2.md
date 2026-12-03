# B2 — verifica a posteriori della previsione di Wang, Jiang & Luo 2026 (ApJ; arXiv:2512.17359v2)

Dichiarazione preventiva, 3 dicembre 2026, scritta PRIMA di leggere i valori osservati 2025-26.
Non è un protocollo congelato: verifica descrittiva, nessun fit, nessun parametro stimato. Richiesta dall'utente (3/12).

## Prodotto e misura (come Wang 2026, eq. 4)
- Dati: sinottiche HMI `hmi.synoptic_mr_polfil_720s.<CR>.Mr_polfil.fits` (Mx/cm² = G), stesso prodotto con poli riempiti usato da Wang.
- B_N(60–75) = media aritmetica dei pixel con latitudine del centro 60° ≤ λ ≤ 75° Nord, tutte le longitudini, pixel non finiti esclusi.
  La griglia è a passo costante in seno della latitudine: la media aritmetica è la media areale (Wang lo dichiara esplicitamente).
- Descrittivi a parte: B_N(60–90), B_S(60–75) e B_S(60–90); campo netto medio dell'intera mappa (analogo di σ_HMI di Wang).

## Bersaglio
- Previsione: Nord 60–75° = −0,72 ± 0,21 G a marzo 2026 (Tab. 1 e testo); condizione iniziale CR 2303; previsione CR 2303–2317.
- Sud 60–75° = +1,96 ± 0,21 G (stessa epoca), confronto secondario.
- CR bersaglio primaria: la CR con T_OBS più vicino al 2026-03-16 (centro di marzo). Secondario: media delle 3 CR più vicine (come σ_HMI di Wang).
- Esito riportato come differenza osservato − previsto e in unità di σ = 0,21 G; nessuna soglia di "successo" oltre a |z| ≤ 1 e ≤ 2 indicati come tali.

## Riferimento di persistenza
- Persistenza = valore osservato a CR 2303 (la condizione iniziale di Wang). Si riporta |oss − prev| contro |oss − persistenza|.

## Limiti dichiarati
- La versione v2 su arXiv è datata 31 marzo 2026, dopo il mese bersaglio; il valore −0,72 della v1 (dicembre 2025) non è verificato localmente.
- Le mappe polfil riempiono le regioni polari non osservate: Wang usa lo stesso prodotto, quindi il confronto è omogeneo, ma il riempimento entra in entrambe le parti.
- Una sola previsione puntuale: nessuna inferenza sull'abilità del metodo in generale.
