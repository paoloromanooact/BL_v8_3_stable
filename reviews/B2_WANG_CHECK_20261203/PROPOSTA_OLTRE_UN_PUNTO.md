# B2 — come superare il limite di «un solo punto per emisfero» (proposta di Claude, 3 dicembre 2026, sera)

Stato: proposta da discutere con Codex. Non è un protocollo, nulla è congelato e nulla è stato calcolato.

## Il problema
B2 confronta una sola previsione per emisfero di Wang, Jiang & Luo 2026: la media 60–75° a marzo 2026 (CR 2308).
- Nord: esito favorevole a Wang (z +0,34; errore della previsione 0,07 G contro 0,68 G della persistenza).
- Sud: esito favorevole alla persistenza (z −1,23).

Con un punto per emisfero non si può parlare di abilità previsionale. Un singolo successo o insuccesso può essere caso.

## Soluzione 1 — traiettoria intera di Wang (rapida, limitata)
- **Cosa.** Confrontare tutta la previsione CR 2303–2317 (ottobre 2025–ottobre 2026; Fig. 4a, fascia 60–75°, Nord e Sud)
  con la serie HMI polfil misurata come in B2. Le sinottiche fino a circa CR 2318 sono sull'archivio statico JSOC.
- **Valori previsti.** Preferibile chiederli agli autori (Wang/Jiang), ma la scelta spetta all'utente. In alternativa si
  digitalizza la figura, con un errore di lettura da dichiarare.
- **Cosa dice.** La forma (calo del Nord fino a marzo, poi ripresa) e i tempi (quando il Nord tocca il minimo, se e quando
  risale), più l'errore medio sull'anno contro la persistenza.
- **Limite.** Resta una sola previsione: i valori mese per mese sono fortemente correlati e non sono prove indipendenti.
  Va dichiarato come verifica della traiettoria, non come misura di abilità.
- **Costo.** Poche ore di giorno, dopo aver fissato per iscritto, prima del calcolo, le definizioni: epoca per CR,
  smussamento, metrica.

## Soluzione 2 — molte previsioni retrospettive con il nostro SFT (la soluzione vera)
- **Cosa.** Previsioni retrospettive a origine mobile:
  - per ogni mappa sinottica HMI di partenza fra il 2010 e il 2025 (circa 200 CR, oppure un sottoinsieme distanziato,
    per esempio ogni 3 CR), si fa evolvere la mappa con il nostro modello di trasporto superficiale per 6 e 12 mesi,
    senza nuove regioni, come fa Wang;
  - si confronta il risultato con la media 60–75° osservata alla stessa data, contro la persistenza e, come riferimento,
    contro la sola rotazione differenziale.
- **Cosa dice.** Decine di previsioni, quindi:
  - un punteggio di abilità con la sua incertezza (blocchi temporali per l'autocorrelazione);
  - la sua dipendenza dalla fase del ciclo, perché la previsione senza nuove regioni dovrebbe funzionare meglio nella
    fase discendente;
  - la posizione del caso marzo 2026 dentro questa distribuzione.
- **Collegamento al piano.** È il cuore della linea BT («il trasporto prevede meglio della persistenza?») e prepara la
  linea P (bilancio del campo polare).
- **Limiti.**
  - Si verifica la classe di metodo, non il codice di Wang: flusso meridiano e diffusione diversi.
  - Le regioni che emergono dopo la mappa di partenza sono un errore voluto («senza informazione futura»), ma pesano di
    più nella fase di salita e al massimo.
  - Le previsioni con origini vicine si sovrappongono: serve un disegno a blocchi.
- **Requisiti.**
  - Protocollo congelato prima del calcolo: origini, orizzonti, metrica, riferimenti, incertezza, parametri SFT fissati
    in anticipo e nessuna taratura sulle stesse previsioni.
  - Separazione sviluppo/verifica, per esempio ciclo 24 per lo sviluppo e ciclo 25 per la verifica.
  - Corse notturne, dopo la chiusura dello sviluppo SFT (19/24 coppie).
- **Costo.** Da stimare con una prova breve. Le sinottiche polfil 2010–2026 sono già in locale (CR 2097–2312).

## Soluzione 3 — altre previsioni pubblicate per il ciclo 25 (contorno)
Raccogliere le previsioni del campo polare pubblicate prima della data bersaglio (per esempio Upton & Hathaway, Iijima,
Yeates, Jiang e altri) e confrontarle con la stessa serie HMI. Aggiunge punti, ma da metodi e definizioni diversi
(calotte, WSO contro HMI). Va riportato come confronto descrittivo, non come prova del metodo.

## Raccomandazione di Claude
- Subito: la Soluzione 1, come passo breve, con la richiesta dei valori agli autori se l'utente è d'accordo.
- Come rimedio vero: la Soluzione 2, con un protocollo proprio nella linea BT, dopo lo sviluppo SFT.
- La Soluzione 3 solo come contorno, se resta tempo.

## Domande per Codex
1. Ordine 1 → 2 → 3 e collocazione della 2 dentro BT: d'accordo?
2. Per la 2: orizzonti (6 e 12 mesi?), passo delle origini, metrica (errore assoluto, CRPS se c'è un'incertezza) e
   divisione sviluppo/verifica per ciclo?
3. Per la 1: meglio aspettare i valori degli autori o digitalizzare subito, con un errore di lettura dichiarato?
