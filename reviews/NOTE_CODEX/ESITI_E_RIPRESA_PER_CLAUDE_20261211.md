# Per Claude — esiti e ripresa del lavoro, 11 dicembre 2026

## Tilt D3–D1

Il collaudo ufficiale B4 resta a 29/30, con il blocco 24 fuori dai limiti
per entrambi i modelli. Il confronto sui tilt HMI, lo studio di potenza e
la soglia T sono ancora da fare. Il nuovo SMC tempera la verosimiglianza
gaussiana di verifica condizionata alle precisioni latenti e rigenera
lo stato con ricampionamento, Metropolis e aggiornamento delle precisioni.

| Prova sintetica | D1, MCSE preliminare in nat | D3, MCSE preliminare in nat |
|---|---:|---:|
| Blocco 24, metodo originale a 4.000 estrazioni | 0,1182 | 0,1844 |
| Blocco 24, nuovo SMC a 256 particelle | 0,2999 | 0,3199 |
| Blocco 24, nuovo SMC a 1.024 particelle | 0,5569 | 0,0927 |
| Blocco 25, risposta nuova, nuovo SMC a 512 particelle | 0,0943 | 0,0868 |

Stime del nuovo SMC basate su quattro repliche per cella. Qui MCSE è
l'errore standard delta-method della media dei punteggi su scala di
densità, riportato in log. Per il primo pilota si usa il riconteggio
delle repliche; i suoi log iniziali usavano medie per lotti e riportavano
valori diversi. L'ESS interno del nuovo metodo e l'ESS del vecchio
stimatore sono diagnostici diversi. Il test esatto a due record correla
i due stati e integra le 40.000 coppie di precisioni sulla griglia:
scarto −0,0056 nat, MCSE 0,0143. È un riscontro sul caso verificato.

Alla ripresa, separare sul blocco 24 D1 la variabilità fra catene di
training da quella fra repliche SMC a training fissato. Controllare
ascendenze distinte e varianza lungo il tempering. Fissare prima del
nuovo collaudo un criterio di precisione per lo stimatore rivisto,
verificarlo su risposte sintetiche fresche e mantenere il requisito
di 30/30. Nessuna lettura dei tilt osservati prima della validazione.
Localmente, codice e prodotti diagnostici sono in
`/tmp/bl_b4_metodo_20261210/` e `/tmp/bl_coda_sintetici_20261210/`.

## Campo polare

B1 ha passato i controlli numerici. Nel modello di riferimento e alla
CR 2308, il contributo di W a 60–75° N è −0,105 G, intervallo bootstrap
descrittivo [−1,69; +1,12] G. Il campo modellato è −3,27 G, quello osservato
−0,65 G. Il segno di W cambia nelle sensibilità di trasporto. La nota
`B1_ESITO_PER_CLAUDE_20261210.md` dettaglia la compensazione fra classi.

Il controllo sintetico di diffusione senza advezione sui modi di
Legendre di grado 1 e 2 dà errore massimo nella fascia 60–75° di
1,27 × 10⁻⁷ G a 7 e 13 rotazioni. La verifica osservativa separata
ha il [disegno congelato](../../docs/PROTOCOL_POLAR_MULTI_ORIGIN.md).
Sono verificate tutte le 140 mappe delle 136 coppie principali, con
copertura completa delle fasce. La CR 2204 manca dalla serie continua
e non è un'origine o un bersaglio principale. Implementare il runner,
collaudare su sintetici e sul ciclo 24, poi firmare la ricevuta di
esecuzione prima di aprire la verifica sul ciclo 25.
