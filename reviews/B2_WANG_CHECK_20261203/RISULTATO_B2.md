# B2 — risultato (3 dicembre 2026, Claude)

Definizioni fissate prima del calcolo: `DEFINIZIONI_B2.md` (SHA-256 055fbf6b…). Codice: `b2_wang_check.py`.
Dati: valori per CR in `B2_POLAR_BANDS_BY_CR.csv` (CR 2290–2312, con l'impronta SHA-256 di ogni mappa); sintesi in `B2_RESULT.json`.
Stesso prodotto e stessa media di Wang 2026 (eq. 4). Nessun fit.

| Grandezza (G) | Previsto (Wang) | Osservato CR 2308 (T_OBS 5/3/2026) | Media CR 2307–2309 | Persistenza CR 2303 |
|---|---|---|---|---|
| Nord 60–75° | −0,72 ± 0,21 | **−0,65** (z = +0,34) | −0,78 (z = −0,29) | −1,32 |
| Sud 60–75° | +1,96 ± 0,21 | **+1,70** (z = −1,23) | +1,66 (z = −1,44) | +1,78 |

- Il campo netto medio sull'intera mappa, preso in valore assoluto e mediato su CR 2307–2309, vale 0,073 G. È l'analogo del σ_HMI di Wang, che dà 0,059 G.
- **Nord:** l'osservato cade entro 1σ dalla previsione. L'errore della previsione (0,07 G) è circa un decimo di quello della persistenza (0,68 G). Il calo del Nord fino a marzo 2026 previsto da Wang si osserva: da circa −1,8 G (CR 2297–2302) a −0,65 G (CR 2308).
- **Sud:** l'osservato è circa 1,2σ sotto la previsione. Qui la persistenza (+1,78) è più vicina dell'SFT (errore 0,07 contro 0,26 G).
- **Dopo marzo**, come descrizione:
  - il Nord oscilla fra −1,14 (CR 2310) e −0,59 G (CR 2312), senza una ripresa netta fino a giugno 2026, mentre Wang prevede una ripresa graduale;
  - il Sud sale a +1,8–1,9 G.
  Da verificare contro la curva di Wang, letta dalla figura, prima di concludere.

**Limiti:**
1. È una sola previsione puntuale per emisfero: non dice nulla sull'abilità del metodo in generale.
2. La versione v2 su arXiv è del 31/3/2026, dopo il mese bersaglio. La v1 (dicembre 2025) non è stata verificata localmente: va controllato che contenga lo stesso −0,72.
3. A marzo il polo Nord è il meno visibile dalla Terra (B0 ≈ −7°). Il riempimento polare delle mappe polfil pesa di più al Nord, ma entra sia nell'osservato sia nella condizione iniziale di Wang.
4. Il valore iniziale di Wang (circa −1,7 G a CR 2303) è letto da una figura. Su CR 2303 da sola misuriamo −1,32 G, mentre CR 2297–2302 danno da −1,8 a −2,1 G. Va chiarito se Wang usa una media mobile.
