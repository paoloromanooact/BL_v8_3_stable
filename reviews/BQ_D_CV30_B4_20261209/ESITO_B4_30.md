# B4 a 30 blocchi (risposte sintetiche): NON superato, 29/30 (9 dicembre 2026, 19:18)

Regola fissata prima: B4-30 passa solo con 30/30 coppie established. **Esito: 29/30.** La potenza a 30 blocchi non è
partita (condizione del lanciatore). Nessun tilt osservato letto.

**Blocco 24** (125 record di verifica, training 1.956): D1 e D3 `score_not_established`. Catene a posto (R̂ ≤ 1,004, ESS bulk
e tail ≥ 700); il punteggio SMC no: D1 ESS dei pesi 4,5 → 6,2 → 5,3 e MCSE 0,47 → 0,43 (checkpoint 240/320/400); D3 ESS dei
pesi 21,9 → 33,6 → 47,1 e MCSE 0,24 → 0,16. Gli altri 29 blocchi: ESS dei pesi minimo 107 (blocco 25 D1).

**Diagnosi (solo maschere del disegno):** i 125 record del blocco 24 stanno **tutti** dentro il blocco 16 del B4 a 20
blocchi, che era fallito allo stesso modo (ESS 4/18). I blocchi vicini (23 e 25), che coprono il resto del vecchio blocco
16, passano. Quindi il problema non è la grandezza del blocco ma pochi record in quel tratto di rotazioni che rendono
degeneri i pesi del punteggio (con la stessa risposta sintetica dei due collaudi). Dividere ancora i blocchi non lo risolve.

**Da decidere con Codex e Gianluca (nessuna corsa osservata intanto):**
1. diagnostica sintetica di quali record del blocco 24 dominano i pesi (contributo per record al log-peso, Pareto-k), sulla
   risposta sintetica;
2. revisione del metodo solo dove serve: più particelle o una proposta temperata per i blocchi con ESS dei pesi < 100,
   con un nuovo collaudo;
3. oppure dichiarare il confronto D3–D1 non eseguibile con questa macchina e fermarsi.
Il congelamento di D3–D1 di domani non è possibile (manca la potenza e il collaudo non è passato).
