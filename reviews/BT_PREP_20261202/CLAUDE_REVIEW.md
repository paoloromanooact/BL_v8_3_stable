# Revisione di Claude della proposta BT (2 dicembre 2026)

Sola lettura di testo e schema; nessun esito SFT letto. Controllo aritmetico: con errori gaussiani e scala 1 G, lo
scarto da 2 G a 1 G vale −0,5 − (−2) = +1,5 unità di log-punteggio, come scritto.

**Accordo:** usare le stesse 48 coppie per SFT e BT, con le regole BT chiuse prima di leggere qualunque esito delle 48;
un campione separato non è praticabile (1 e 5 candidati nelle celle da 1–3 giorni).

**Proposte per la scelta aperta (errore predittivo dallo sviluppo):**
1. **Scala per modello, stimata sui residui di sviluppo di quel modello** (una riga `raw` per coppia, 24 coppie):
   densità predittiva Student t con ν = n_dev − 1 e scala s_dev·√(1 + 1/n_dev) (prior non informativa sulla scala,
   parametro integrato). La verifica sulle 48 è fuori campione, quindi una scala ottimistica viene penalizzata lì;
   evita di scegliere quale modello «informa» una scala comune. La scala comune resta una sensibilità.
2. **Nessuna stratificazione della scala per intervallo** nel caso principale (circa 12 coppie di sviluppo per cella);
   la dipendenza dall'intervallo e dalla geometria entra nei controlli di adeguatezza, non nel punteggio.
3. **Punteggio marginale per coppia** come principale; incertezza della somma con ricampionamento per componente del
   grafo (le coppie collegate non sono indipendenti). La previsione congiunta per componente come sensibilità.
4. **Aggregazione non pesata** sul campione bilanciato come principale; i pesi N/n verso il bacino come sensibilità,
   con punteggi per coppia, strato e componente sempre salvati.
5. La scala si stima solo a sviluppo completo (24/24 coppie; oggi 10/24).
