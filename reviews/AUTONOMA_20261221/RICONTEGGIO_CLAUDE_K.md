# Riconteggio indipendente di Claude su K (Kodaikanal), 21/12 pomeriggio

Ricalcolati con codice proprio da `results/EQ8_K_KODAIKANAL/K_BLOCKS.csv` (SSE fuori blocco per T, χ, T + χ), con bootstrap
appaiato dei blocchi (2000 ricampionamenti, seme proprio 20261221):

| Configurazione | Blocchi | G₃ (registrato) | Intervallo mio [registrato] | G₃′ | Intervallo mio [registrato] |
|---|---|---|---|---|---|
| primario | 90 | +0,000480 (=) | [−0,00032; +0,00134] [−0,00033; +0,00132] | −0,000227 (=) | [−0,00076; +0,00026] [−0,00078; +0,00023] |
| Nord | 88 | +0,001456 (=) | [+0,00001; +0,00289] [+0,00007; +0,00291] | −0,000201 (=) | [−0,00149; +0,00101] |
| Sud | 88 | +0,000361 (=) | [−0,00111; +0,00190] | −0,000645 (=) | [−0,00105; −0,00036] |
| firmato | 90 | +0,000371 (=) | [−0,00028; +0,00100] | −0,000397 (=) | [−0,00094; +0,00013] |
| d sin α, area | 90 | −0,001371 (=) | [−0,00404; +0,00125] | −0,000497 (=) | [−0,00086; −0,00022] |
| senza ciclo 22 | 90 | +0,000481 (=) | [−0,00033; +0,00136] | −0,000227 (=) | [−0,00078; +0,00026] |

Stime puntuali identiche; intervalli uguali entro l'errore Monte Carlo. Le letture «indeciso» del primario e quelle delle
sensibilità coincidono. Il testo del programma § 26 è coerente con i numeri e con la lettura neutra (il G₃ del Nord, con
limite inferiore appena sopra lo zero, è riportato come sensibilità senza correzione per molteplicità).
Non ricalcolate da zero le pendenze parziali sull'intero campione (richiedono i dati grezzi del catalogo): verificate dal
riconteggio di Codex.

**Verdetto di Claude: CONFERMO.**
