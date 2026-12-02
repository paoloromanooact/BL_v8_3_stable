# BT — censimento prudenziale di un possibile bacino distinto

Corrispondenze per HARPNUM, famiglia P1e nota o sovrapposizione delle finestre T_OBS.
Le componenti si calcolano sull’intero bacino. Ogni sovrapposizione temporale basta a collegare due coppie,
anche a latitudini diverse. Questo filtro include tutti i collegamenti del grafo SFT e può scartare più coppie.
Non è stata fatta un’estrazione. Sono stati letti solo i CSV dei metadati.

| Cella | Bacino eleggibile | Fuori dalle 72 | Fuori dalle componenti delle 72 |
|---|---:|---:|---:|
| 1-3 / altro/ignoto | 19 | 1 | 1 |
| 1-3 / un NOAA | 23 | 5 | 5 |
| 3-4.5 / altro/ignoto | 157 | 139 | 113 |
| 3-4.5 / un NOAA | 173 | 155 | 135 |
| Totale | 372 | 300 | 254 |

Nel sottoinsieme prudenziale rimangono 194 componenti e 0 coppie con famiglia mancante.
I conteggi descrivono candidati da verificare. La cecità dipende anche da eventuali analisi precedenti.

## Conseguenza per il piano BT

Le celle da 1–3 giorni contano soltanto 1 e 5 candidati già sottraendo
le 72 coppie congelate. L'attuale bacino non consente una nuova verifica
con 12 coppie per cella come quella SFT. Un altro campione bilanciato
richiederebbe più dati o un disegno distinto dichiarato prima dell'estrazione.

Prima di aprire i risultati delle 48 riservate, il piano può fissare l'uso
congiunto dello stesso insieme per SFT e BT. In quel caso si usa lo sviluppo
per definire e stimare il modello d'errore e si chiudono le regole del ranking
BT prima di leggere qualunque esito delle 48 coppie. Se si decide dopo la
lettura SFT, l'analisi BT sullo stesso insieme va dichiarata non cieca.

Le colonne del runner SFT contengono già il dipolo assiale locale sul
dominio comune, in gauss: iniziale, osservato a t₁, persistenza, sola
rotazione e SFT di riferimento. HARPNUM collega le righe a tempi T_OBS e
split nel manifest del campione. Restano da fissare likelihood, scala
dell'errore e regole del punteggio. Il riferimento C a 1–2 ore informa le
differenze a breve intervallo; le varianze dei due istanti, la loro
covarianza e la discrepanza a 1–4,5 giorni richiedono altre ipotesi o dati.

Sono state verificate le impronte del bacino eleggibile contro la ricevuta
SFT e di SAMPLE.csv contro il META del campione.
