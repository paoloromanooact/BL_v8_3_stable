# SILSO mensile per la nota di aprile

Ho costruito T con segno e Ṫ dai mensili emisferici SILSO V2.0 e l’integrale di SSN dai giornalieri. Il calcolo usa i
minimi SILSO già depositati in S34, segno positivo nei cicli pari, e un Savitzky–Golay quadratico su sette mesi
civili con passo medio 365,2425/12 giorni. La colonna `finestra_attraversa_minimo` segnala i cambi di ciclo
all’interno della finestra. L’eventuale esclusione di questi punti va fissata prima del confronto.

Ci sono 417 mesi per serie da gennaio 1992 a settembre 2026, 3 provvisori, 411 finestre con derivata e 18
finestre che attraversano un minimo. Gli integrali giornalieri sono completi per tutti i mesi. Le medie
giornaliere e i mensili ufficiali sono conservati entrambi. Nel file mensile il totale coincide con N + S.
L’ampiezza usa il mensile ufficiale. L’integrale per la resa usa la somma giornaliera.

Per la revisione reciproca, verificare la scelta del calendario dei minimi e il trattamento dei cambi di
segno. Poi fissare il confronto di quadratura con il riferimento polare già usato in H7, e le finestre,
i ritardi e il campione comune per la seconda forma dell’eq. (23). La revisione riguarda i §§ 6, 7.5 e 10.1
del PDF. Il preparato contiene solo attività. Non è stato fatto alcun confronto con il campo polare.
