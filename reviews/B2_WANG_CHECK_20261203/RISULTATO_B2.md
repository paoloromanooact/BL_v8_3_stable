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

**Limiti** (aggiornati la sera del 3/12; vedi `CORREZIONI_B2.md` e `CONTROLLI_POSTERIORI_B2.md`):
1. È una sola previsione puntuale per emisfero: non dice nulla sull'abilità del metodo in generale.
2. ~~v1 non verificata~~ **Superato.** La v1 (19/12/2025) contiene già −0,72 ± 0,21 e +1,96 ± 0,21 G per marzo 2026 (Tab. 1, p. 6): la previsione precede il mese bersaglio di circa tre mesi. La v2 è del **28/3/2026**, non del 31/3 (errore corretto in C1).
3. Riempimento polare: controllato a posteriori (sotto). Nella fascia 60–75° le mappe non riempite hanno pixel finiti ovunque (f_obs = 1) e l'esito non cambia.
4. Il valore iniziale di Wang (circa −1,7 G a CR 2303) è letto da una figura. Su CR 2303 da sola misuriamo −1,32 G, mentre CR 2297–2302 danno da −1,8 a −2,1 G. Resta da chiarire se Wang usa una media mobile. La sensibilità della persistenza è sotto.

## Controlli a posteriori (sera del 3/12; dichiarati in `CONTROLLI_POSTERIORI_B2.md` prima del calcolo)
Codice: `b2_posterior_checks.py`. Prodotti: `B2_POSTERIOR_CHECKS.json`, `B2_POSTERIOR_CHECKS_BY_CR.csv` (CR 2302–2310, fasce 60–75° e 60–70°), `B2_POSTERIOR_COPY_CHECK.csv` e `B2_POSTERIOR_INPUTS.csv` (SHA-256, DATE, N/S_EXTRAP di ogni mappa).
Le mappe non riempite e le polfil dell'archivio statico JSOC sono in `/storage/shared/gianluca/HMI_synoptic_Mr_unfilled/` (fuori dal repository).
L'esito principale resta quello preregistrato.

| CR 2308, fascia 60–75° (G) | Nord | Sud |
|---|---|---|
| polfil locale (esito principale) | −0,65 (z +0,34) | +1,70 (z −1,23) |
| Mr non riempita, pixel osservati | −0,66 (z +0,31) | +1,75 (z −1,00) |
| polfil dell'archivio statico JSOC | −0,65 | +1,65 |

| Errore della persistenza (G) | Nord | Sud |
|---|---|---|
| CR 2303 locale (principale) | 0,68 | 0,07 |
| CR 2303 JSOC del 2025-11-08 (plausibilmente quella disponibile a Wang) | 0,68 | 0,04 |
| media CR 2302–2304 (include CR 2304, posteriore all'inizializzazione) | 0,86 | 0,13 |
| *errore della previsione, per confronto* | *0,07* | *0,26* |

- **Riempimento polare.** Fino a 75° le mappe non riempite hanno dati osservati in tutti i pixel. La correzione polfil cambia solo leggermente i pixel tra 62° e 75°: al massimo 0,11 G sui valori mensili di questa finestra, 0,05 G al Sud a CR 2308. Non cambia il confronto.
- **Versioni.** Per il Nord la polfil locale coincide con quella dell'archivio statico JSOC da CR 2303 in poi; CR 2302 differisce di 0,14 G. Per il Sud le due versioni differiscono di 0,03–0,05 G fino a CR 2308: la polfil locale ha S_EXTRAP = 0, quella JSOC S_EXTRAP = 1. Le differenze sono piccole rispetto a σ = 0,21 G.
- **Persistenza.** Con qualunque variante, al Nord la previsione batte la persistenza di un fattore 10–12. Al Sud la persistenza resta più vicina.
- **Fascia 60–70°** (descrittiva, non confrontabile con Wang): Nord −0,36 G, Sud +1,53 G a CR 2308.
- **Lettura.** È una verifica a posteriori di una previsione pubblicata prima di marzo. Favorisce Wang al Nord e la persistenza al Sud, ed è robusta rispetto al riempimento polare, alla versione delle mappe e alla definizione di persistenza. Resta un solo punto per emisfero.
