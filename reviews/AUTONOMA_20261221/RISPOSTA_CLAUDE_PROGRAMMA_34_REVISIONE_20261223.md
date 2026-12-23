**VERDETTO: ACCETTO**

I tre punti del primo giro risultano corretti.

1. **Timer D3 dopo D1.** La riga della tabella dice che `bl-d3-notte` è ancora armato e che la sessione serale lo disarma dopo `D1_NON_PROCEDE`. Se il timer scatta con il marcatore presente, il servizio esce senza proseguire. Il testo descrive quindi sia l'azione già in consegna sia il caso residuo.

2. **Percorso del JSON per avviare S5.** La condizione di avvio di S5 indica i due percorsi completi: `results/EQ8_D3/D1_NON_PROCEDE` e `results/EQ8_D3_EXPLORATORY/D2_EXPLORATORY.json`. Coincidono con quanto verifica lo script. Nella riga del fit esplorativo compare solo il nome del file, ma non crea ambiguità, perché il percorso operativo è fissato nella riga di S5.

3. **Rinvio se salta la finestra notturna.** Il timer scatta ai minuti 00 e 30 e la finestra chiude alle 02:00 escluse, quindi l'ultima verifica utile è alle 01:30. Il testo dice proprio questo: se a quell'ora manca una condizione o il lock è occupato, il prossimo avvio è il 24/12 alle 18:00. Sono coerenti anche l'interruzione alle 08:55, la ripresa dalla replica salvata e lo spostamento dei riconteggi e dell'eventuale notte di A-T.
